"""Calendar-year account return monitoring; no balance-change shortcut."""
from .valuation import number


def monitor(settings):
    returns = settings.get('monthly_returns', [])
    if not returns:
        return {'status': 'UNAVAILABLE', 'message': 'No cash-flow-adjusted monthly account returns supplied; the personal calendar-year loss trigger cannot be evaluated.'}
    if not settings.get('cash_flow_adjusted_confirmed'):
        raise ValueError('Confirm returns already adjust for external deposits/withdrawals; raw balance changes are insufficient.')
    year = settings['year']
    months = [r['month'] for r in returns]
    if months != list(range(1, len(months)+1)) or len(months) > 12:
        raise ValueError('Supply consecutive months starting January for one calendar year.')
    growth = 1.
    for row in returns:
        r = number(row['return'], 'monthly account return')
        if r < -1:
            raise ValueError('Account return cannot fall below minus one hundred percent.')
        growth *= 1+r
    ytd = growth-1
    return {'status': 'REVIEW REALLOCATION' if ytd < -.20 else 'NO TRIGGER', 'calendar_year': year,
            'months_observed': len(months), 'calendar_ytd_return': ytd,
            'message': 'Loss greater than twenty percent triggers human review; no automatic liquidation. Partial year shown as year to date; not a full-year result.'}
