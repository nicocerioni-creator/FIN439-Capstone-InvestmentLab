"""Keyless SEC annual facts, strict filing cutoff, and explicit upload fallback.

No AI extraction, inferred zeros, PDF guessing or silently substituted filings.
"""
from datetime import date, datetime, timezone
import hashlib
import re
import requests
from .company_scope import scope_error

CUTOFF = '2026-10-30'
COMPARISON = '2026-12-01'
USER_AGENT = 'FIN439InvestmentLab/1.0 educational research https://github.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab'
# Alternatives are ordered by specificity. Missing values stay missing.
FIELDS = {
    'revenue': ('RevenueFromContractWithCustomerExcludingAssessedTax', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'Revenues', 'SalesRevenueNet'),
    'operating_income': ('OperatingIncomeLoss',),
    'pretax_income': ('IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest', 'IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments'),
    'income_tax': ('IncomeTaxExpenseBenefit',),
    'net_income': ('NetIncomeLoss', 'ProfitLoss'),
    'depreciation_amortization': ('DepreciationDepletionAndAmortization', 'DepreciationDepletionAndAmortizationPropertyPlantAndEquipment', 'DepreciationAmortizationAndAccretionNet', 'Depreciation'),
    'operating_cash_flow': ('NetCashProvidedByUsedInOperatingActivities',),
    'capex': ('PaymentsToAcquirePropertyPlantAndEquipment',),
    'cash': ('CashAndCashEquivalentsAtCarryingValue',),
    'short_term_investments': ('ShortTermInvestments', 'MarketableSecuritiesCurrent'),
    'current_assets': ('AssetsCurrent',),
    'current_liabilities': ('LiabilitiesCurrent',),
    'assets': ('Assets',),
    'liabilities': ('Liabilities',),
    'equity': ('StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest', 'StockholdersEquity'),
    'common_equity': ('StockholdersEquity',),
    'current_debt': ('LongTermDebtCurrent', 'LongTermDebtAndCapitalLeaseObligationsCurrent'),
    'noncurrent_debt': ('LongTermDebtNoncurrent', 'LongTermDebtAndFinanceLeaseObligationsNoncurrent'),
    'commercial_paper': ('CommercialPaper',),
    'shares': ('CommonStockSharesOutstanding',),
}
DURATION = set(list(FIELDS)[:8])
REQUIRED = tuple(k for k in FIELDS if k != 'common_equity')


class SourceError(ValueError):
    pass


def validate_ticker(ticker):
    ticker = ticker.strip().upper()
    if not re.fullmatch(r'[A-Z][A-Z0-9.\-]{0,11}', ticker):
        raise SourceError('Enter a US company ticker, such as MSFT, or its numeric SEC CIK.')
    return ticker


def cik_text(cik):
    value = str(cik).strip()
    if not value.isdigit() or not 0 < int(value) < 10**10:
        raise SourceError('Use the SEC company CIK: one to ten digits.')
    return value.zfill(10)


def source_links(cik):
    cik = cik_text(cik)
    return {
        'Company filings': 'https://www.sec.gov/edgar/browse/?CIK='+cik+'&owner=exclude',
        'SEC financial data JSON': 'https://data.sec.gov/api/xbrl/companyfacts/CIK'+cik+'.json',
        'SEC company details JSON': 'https://data.sec.gov/submissions/CIK'+cik+'.json',
    }


def _get(url):
    try:
        r = requests.get(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'},
                         timeout=(5, 25), allow_redirects=False)
        if r.status_code != 200:
            raise SourceError(f'SEC download returned HTTP {r.status_code}. Use the website buttons and upload the two SEC JSON files below. No replacement data was used.')
        result = r.json()
        if not isinstance(result, dict):
            raise SourceError('SEC returned an unexpected data format. Use the upload instructions.')
        return result
    except requests.RequestException:
        raise SourceError('SEC could not be reached. Use the website buttons and upload the two SEC JSON files below.') from None
    except ValueError as exc:
        if isinstance(exc, SourceError):
            raise
        raise SourceError('SEC did not return valid JSON. Use the upload instructions.') from None


def resolve_cik(query):
    if str(query).strip().isdigit():
        return cik_text(query)
    ticker = validate_ticker(query)
    for row in _get('https://www.sec.gov/files/company_tickers.json').values():
        if isinstance(row, dict) and row.get('ticker') == ticker:
            return cik_text(row['cik_str'])
    raise SourceError('Ticker not found in the SEC company directory. Look it up on SEC and enter the CIK.')


def fetch_company(cik):
    links = source_links(cik)
    return _get(links['SEC financial data JSON']), _get(links['SEC company details JSON'])


def _select(facts, field, period_end, cutoff, same_day_accessions=()):
    for tag in FIELDS[field]:
        unit = 'shares' if field == 'shares' else 'USD'
        rows = facts.get('facts', {}).get('us-gaap', {}).get(tag, {}).get('units', {}).get(unit, [])
        candidates = []
        for row in rows:
            if (row.get('form') not in ('10-K', '10-K/A') or row.get('end') != period_end
                    or not row.get('filed') or row['filed'] > cutoff or row['end'] > cutoff
                    or (row['filed'] == cutoff and row.get('accn') not in same_day_accessions)):
                continue
            if field in DURATION:
                if not row.get('start'):
                    continue
                days = (date.fromisoformat(row['end'])-date.fromisoformat(row['start'])).days
                if not 300 <= days <= 400:
                    continue
            elif row.get('start'):
                continue
            value = row.get('val')
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            candidates.append(row)
        if candidates:
            chosen = max(candidates, key=lambda r: (r['filed'], r.get('accn', '')))
            accn = chosen.get('accn', '')
            cik = str(int(facts['cik']))
            return {'value': chosen['val']/1e6, 'unit': 'million shares' if unit == 'shares' else 'USD million',
                    'original_value': chosen['val'], 'original_unit': unit, 'tag': 'us-gaap:'+tag,
                    'period_start': chosen.get('start'), 'period_end': period_end,
                    'filed': chosen['filed'], 'form': chosen['form'], 'accession': accn,
                    'source_url': f'https://www.sec.gov/Archives/edgar/data/{cik}/{accn.replace("-", "")}/{accn}-index.html'}
    return None


def extract_history(facts, submissions, cutoff=CUTOFF):
    """Latest three annual periods using only facts filed by the cutoff.

    A later restatement is deliberately excluded, even when its period is older.
    Fiscal years are selected by period end, not companyfacts FY/frame labels.
    """
    cutoff = date.fromisoformat(cutoff).isoformat()
    if not isinstance(facts, dict) or not isinstance(facts.get('facts'), dict):
        raise SourceError('Financial data file must be the SEC companyfacts JSON, not a PDF or HTML page.')
    if not isinstance(submissions, dict) or not isinstance(submissions.get('filings'), dict):
        raise SourceError('Company details file must be the SEC submissions JSON.')
    if cik_text(facts.get('cik', '')) != cik_text(submissions.get('cik', '')):
        raise SourceError('The two SEC files belong to different companies.')
    company = {'name': submissions.get('name', facts.get('entityName', '')), 'cik': cik_text(facts['cik']),
               'sic': submissions.get('sic', ''), 'sicDescription': submissions.get('sicDescription', ''),
               'company_type': 'ordinary' if submissions.get('sic') else 'unclassified',
               'tickers': submissions.get('tickers', []), 'analysis_cutoff': cutoff}
    problem = scope_error(company)
    if problem:
        raise SourceError(problem)
    # Facts carry filing dates, not publication times. Admit a same-day filing
    # only when the submissions record proves acceptance before the 4pm close.
    recent = submissions['filings'].get('recent', {})
    same_day_accessions = set()
    for accn, stamp in zip(recent.get('accessionNumber', []), recent.get('acceptanceDateTime', [])):
        try:
            accepted = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
            limit = datetime.fromisoformat(cutoff+'T16:00:00-04:00')
            if accepted.tzinfo and accepted <= limit:
                same_day_accessions.add(accn)
        except (ValueError, TypeError):
            continue
    ends = set()
    for tag in FIELDS['revenue']:
        for row in facts['facts'].get('us-gaap', {}).get(tag, {}).get('units', {}).get('USD', []):
            if (row.get('form') in ('10-K', '10-K/A') and row.get('filed', '9999') <= cutoff
                    and row.get('end', '9999') <= cutoff and row.get('start')
                    and (row['filed'] < cutoff or row.get('accn') in same_day_accessions)):
                days = (date.fromisoformat(row['end'])-date.fromisoformat(row['start'])).days
                if 300 <= days <= 400:
                    ends.add(row['end'])
    periods = sorted(ends)[-3:]
    if len(periods) != 3:
        raise SourceError('Three annual revenue periods filed by the cutoff were not found. No missing year was invented.')
    for a, b in zip(periods, periods[1:]):
        if not 300 <= (date.fromisoformat(b)-date.fromisoformat(a)).days <= 400:
            raise SourceError('Annual periods are not consecutive; this fiscal-calendar change needs manual review.')
    history = []
    ledger = []
    missing = []
    for end in periods:
        values = {'period_end': end}
        for field in FIELDS:
            fact = _select(facts, field, end, cutoff, same_day_accessions)
            values[field] = fact['value'] if fact else None
            if fact:
                ledger.append({'field': field, **fact})
            elif field in REQUIRED:
                missing.append(end+' / '+field)
        history.append(values)
    company.update(history=history, source_ledger=ledger, missing=missing,
                   retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
                   source_links=source_links(company['cik']),
                   metadata_note='Company identity/industry metadata retrieved now; financial values are filtered by filing date. Same-day filings require a proven acceptance time before the 4pm Eastern close. No December comparison enters these facts.')
    return company


def uploaded_fingerprint(raw):
    return hashlib.sha256(raw).hexdigest()
