"""Keyless daily closes with exact observation dates and retrieval provenance."""
import csv
from datetime import datetime, date, time, timedelta, timezone
from io import StringIO
from math import isfinite
from zoneinfo import ZoneInfo
import requests
from .sec_data import SourceError, validate_ticker, CUTOFF, COMPARISON


def _record(ticker, day, value, source, url, retrieved, currency='USD'):
    value = float(value)
    if not isfinite(value) or value <= 0:
        raise SourceError('Closing price must be a positive finite number.')
    return {'ticker': ticker, 'price': value, 'currency': currency, 'session_date': day,
            'session_close': datetime.combine(date.fromisoformat(day), time(16), ZoneInfo('America/New_York')).isoformat(),
            'price_type': 'regular-session Close, not dividend-adjusted Adj Close',
            'source': source, 'source_url': url, 'retrieved_at_utc': retrieved,
            'share_basis_note': 'Vendor Close may be split-adjusted. Verify price and common shares use the same split basis before adopting the valuation.'}


def fetch_prices(ticker):
    ticker = validate_ticker(ticker).replace('.', '-')
    start = int(datetime(2026, 10, 29, tzinfo=timezone.utc).timestamp())
    end = int(datetime(2026, 12, 3, tzinfo=timezone.utc).timestamp())
    url = 'https://query1.finance.yahoo.com/v8/finance/chart/'+ticker
    try:
        r = requests.get(url, params={'period1': start, 'period2': end, 'interval': '1d', 'events': 'div,splits'},
                         headers={'User-Agent': 'Mozilla/5.0 FIN439InvestmentLab educational research'},
                         timeout=(5, 20), allow_redirects=False)
        if r.status_code != 200:
            raise SourceError(f'Price download returned HTTP {r.status_code}. Upload a historical-price CSV instead.')
        payload = r.json()
        result = payload['chart']['result'][0]
        if result.get('meta', {}).get('currency') != 'USD':
            raise SourceError('This model supports USD-priced US securities only.')
        closes = result['indicators']['quote'][0]['close']
        stamp = datetime.now(timezone.utc).isoformat()
        rows = {}
        for ts, close in zip(result['timestamp'], closes):
            day = datetime.fromtimestamp(ts, ZoneInfo('America/New_York')).date().isoformat()
            if day in (CUTOFF, COMPARISON) and close is not None:
                rows[day] = _record(ticker, day, close, 'Yahoo Finance chart API', r.url, stamp)
        if set(rows) != {CUTOFF, COMPARISON}:
            raise SourceError('The exact October 30 and December 1 closing observations were not both returned. No nearest-day substitution was used.')
        return {'historical': rows[CUTOFF], 'comparison': rows[COMPARISON],
                'corporate_actions_in_download': result.get('events', {}),
                'comparison_is_holdout': True}
    except requests.RequestException:
        raise SourceError('Price download could not complete. Use the Yahoo website button and upload a historical-price CSV.') from None
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        if isinstance(exc, SourceError):
            raise
        raise SourceError('Price provider returned unusable data. Upload a historical-price CSV instead.') from None


def prices_from_csv(raw, ticker, source_url):
    ticker = validate_ticker(ticker)
    if not source_url.strip().startswith(('https://', 'http://')):
        raise SourceError('Supply the website URL from which the price CSV was downloaded.')
    try:
        data = list(csv.DictReader(StringIO(raw.decode('utf-8-sig'))))
        stamp = datetime.now(timezone.utc).isoformat()
        found = {}
        for row in data:
            normalized = {k.strip().lower(): v for k, v in row.items() if k}
            day = normalized.get('date', '').strip()[:10]
            if day not in (CUTOFF, COMPARISON):
                continue
            if day in found:
                raise SourceError('Duplicate closing-price rows for '+day+'. Review the CSV.')
            if 'close' not in normalized:
                raise SourceError('CSV must contain Date and Close columns. Adj Close is not a substitute.')
            found[day] = _record(ticker, day, normalized['close'], 'User-uploaded historical-price CSV', source_url, stamp)
        if set(found) != {CUTOFF, COMPARISON}:
            raise SourceError('CSV must contain Date and Close observations for both 2026-10-30 and 2026-12-01.')
        return {'historical': found[CUTOFF], 'comparison': found[COMPARISON],
                'comparison_is_holdout': True, 'corporate_actions_in_download': 'Not available in CSV; review split/share basis.'}
    except (UnicodeError, csv.Error, TypeError, ValueError) as exc:
        if isinstance(exc, SourceError):
            raise
        raise SourceError('Use a UTF-8 CSV with ISO dates (YYYY-MM-DD) and numeric Close prices.') from None
