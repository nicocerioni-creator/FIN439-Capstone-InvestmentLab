"""Reviewable aggregate three-statement projection and reverse corporate DCF.

History is reported SEC data; forecast ratios are explicit user assumptions.
December prices are never inputs to either historical valuation calculation.
"""
from copy import deepcopy
from datetime import date
from .valuation import dcf, number

ASSUMPTION_LABELS = {
    'revenue_growth': 'Annual revenue growth (%)',
    'operating_margin': 'Operating margin (%)',
    'tax_rate': 'Tax rate on positive pretax income (%)',
    'da_ratio': 'Depreciation and amortization / revenue (%)',
    'capex_ratio': 'Capital expenditures / revenue (%)',
    'noncash_current_assets_ratio': 'Operating noncash current assets / revenue (%)',
    'nondebt_current_liabilities_ratio': 'Operating nondebt current liabilities / revenue (%)',
    'wacc': 'WACC (%) — analyst assumption',
    'terminal_growth': 'Terminal growth (%) — analyst assumption',
    'payout_ratio': 'Dividend payout / positive net income (%)',
}
MODEL_FIELDS = ('revenue', 'operating_income', 'pretax_income', 'income_tax', 'net_income',
                'depreciation_amortization', 'capex', 'cash', 'short_term_investments',
                'current_assets', 'current_liabilities', 'assets', 'liabilities',
                'equity', 'current_debt', 'noncurrent_debt', 'commercial_paper', 'shares')


def _base(history):
    if len(history) != 3:
        raise ValueError('Three annual periods are required.')
    b = history[-1]
    for field in MODEL_FIELDS:
        number(b.get(field), 'Latest SEC '+field)
    if b['revenue'] <= 0 or b['shares'] <= 0:
        raise ValueError('Positive reported revenue and common shares are required.')
    if abs(b['assets']-b['liabilities']-b['equity']) > max(.01, b['assets']*1e-5):
        raise ValueError('Opening balance sheet does not reconcile. Check total equity including noncontrolling interests.')
    if b['current_assets'] < b['cash']+b['short_term_investments']-.01:
        raise ValueError('Cash and short-term investments exceed current assets; check the source mapping.')
    if b['current_liabilities'] < b['current_debt']+b['commercial_paper']-.01:
        raise ValueError('Current debt exceeds current liabilities; check the source mapping.')
    for key in ('cash', 'short_term_investments', 'current_debt', 'noncurrent_debt', 'capex', 'depreciation_amortization'):
        if b[key] < 0:
            raise ValueError(key+' must use a nonnegative reported balance/payment amount.')
    return b


def starting_assumptions(history):
    b = _base(history)
    first = history[0]
    years = (date.fromisoformat(b['period_end'])-date.fromisoformat(first['period_end'])).days/365.25
    growth = (b['revenue']/first['revenue'])**(1/years)-1 if first.get('revenue', 0) > 0 else 0
    tax = b['income_tax']/b['pretax_income'] if b['pretax_income'] > 0 else .21
    average_ratio = lambda field: sum(r[field]/r['revenue'] for r in history)/len(history)
    return {'revenue_growth': min(.20, max(-.10, growth)), 'operating_margin': average_ratio('operating_income'),
            'tax_rate': min(1., max(0., tax)), 'da_ratio': average_ratio('depreciation_amortization'),
            'capex_ratio': average_ratio('capex'),
            'noncash_current_assets_ratio': (b['current_assets']-b['cash']-b['short_term_investments'])/b['revenue'],
            'nondebt_current_liabilities_ratio': (b['current_liabilities']-b['current_debt']-b['commercial_paper'])/b['revenue'],
            'wacc': .10, 'terminal_growth': .025, 'payout_ratio': 0.,
            'years': 5, 'other_claims_million': b['equity']-b['common_equity'] if b.get('common_equity') is not None else 0.}


def project(history, assumptions, cutoff='2026-10-30'):
    b = _base(history)
    a = {k: number(assumptions[k], k) for k in ASSUMPTION_LABELS}
    years = assumptions['years']
    if isinstance(years, bool) or not isinstance(years, int) or not 3 <= years <= 10:
        raise ValueError('Use three to ten forecast years.')
    if not -.9 < a['revenue_growth'] <= 1 or not -1 <= a['operating_margin'] <= 1:
        raise ValueError('Revenue growth must be above -90% and at most 100%; margin must be between -100% and 100%.')
    for key in ('tax_rate', 'payout_ratio'):
        if not 0 <= a[key] <= 1:
            raise ValueError(key+' must be between zero and one.')
    for key in ('da_ratio', 'capex_ratio', 'noncash_current_assets_ratio', 'nondebt_current_liabilities_ratio'):
        if not 0 <= a[key] <= 5:
            raise ValueError(key+' must be between zero and five.')
    if not 0 <= a['terminal_growth'] < a['wacc'] <= 1:
        raise ValueError('Require zero ≤ terminal growth < WACC ≤ 100%.')
    other_claims = number(assumptions['other_claims_million'], 'other claims')
    end = date.fromisoformat(b['period_end'])
    cut = date.fromisoformat(cutoff)
    if end > cut or (cut-end).days > 550:
        raise ValueError('The annual baseline must precede the valuation date and be no more than 550 days old.')
    # An annual-only teaching model: forecast years are rolling 12-month
    # scenarios from the valuation date, not mislabeled fiscal-year estimates.
    first_fraction = 1.
    revenue = b['revenue']
    cash = b['cash']
    equity = b['equity']
    noncurrent_assets = b['assets']-b['current_assets']
    noncurrent_liabilities = b['liabilities']-b['current_liabilities']
    investments = b['short_term_investments']
    current_debt = b['current_debt']+b['commercial_paper']
    noncurrent_debt = b['noncurrent_debt']
    # All nonoperating income/expense is held at its latest reported aggregate.
    nonoperating = b['pretax_income']-b['operating_income']
    nwc = b['current_assets']-b['cash']-investments-(b['current_liabilities']-current_debt)
    rows = []
    for i in range(years):
        revenue *= 1+a['revenue_growth']
        operating = revenue*a['operating_margin']
        pretax = operating+nonoperating
        tax = max(0., pretax)*a['tax_rate']
        ni = pretax-tax
        da = revenue*a['da_ratio']
        capex = revenue*a['capex_ratio']
        operating_ca = revenue*a['noncash_current_assets_ratio']
        operating_cl = revenue*a['nondebt_current_liabilities_ratio']
        next_nwc = operating_ca-operating_cl
        delta_nwc = next_nwc-nwc
        cfo = ni+da-delta_nwc
        dividends = max(0., ni)*a['payout_ratio']
        cash += cfo-capex-dividends
        equity += ni-dividends
        noncurrent_assets += capex-da
        assets = cash+investments+operating_ca+noncurrent_assets
        liabilities = operating_cl+current_debt+noncurrent_liabilities
        fcff = operating*(1-a['tax_rate'])+da-capex-delta_nwc
        # Loss-making EBIT receives no assumed immediate tax refund.
        if operating < 0:
            fcff = operating+da-capex-delta_nwc
        rows.append({'year': i+1, 'revenue': revenue, 'operating_income': operating,
                     'nonoperating_income_expense': nonoperating, 'pretax_income': pretax,
                     'income_tax': tax, 'net_income': ni, 'depreciation_amortization': da,
                     'delta_nwc': delta_nwc, 'operating_cash_flow': cfo, 'capex': capex,
                     'dividends': dividends, 'change_cash': cfo-capex-dividends,
                     'cash': cash, 'short_term_investments': investments,
                     'operating_current_assets': operating_ca, 'noncurrent_assets': noncurrent_assets,
                     'assets': assets, 'operating_current_liabilities': operating_cl,
                     'current_debt': current_debt, 'noncurrent_liabilities': noncurrent_liabilities,
                     'liabilities': liabilities, 'equity': equity,
                     'balance_gap': assets-liabilities-equity, 'fcff': fcff,
                     'cash_funding_pass': cash >= 0, 'noncurrent_assets_pass': noncurrent_assets >= 0})
        nwc = next_nwc
    path = [r['fcff'] for r in rows]
    v = dcf(path, a['wacc'], a['terminal_growth'], path[-1]*(1+a['terminal_growth']),
            times=[first_fraction+i for i in range(years)], first_fraction=first_fraction)
    # Deduct commercial paper if the filing reports it, plus separately reviewed
    # preferred stock/NCI/other claims. No book equity is added to enterprise value.
    commercial = b.get('commercial_paper')
    if commercial is None:
        raise ValueError('Review commercial paper/other short-term borrowing. Enter a sourced zero if none is outstanding.')
    commercial = number(commercial, 'commercial paper')
    claims = current_debt+noncurrent_debt+other_claims-b['cash']-investments
    v.update(equity_value=v['enterprise_value']-claims,
             per_share=(v['enterprise_value']-claims)/b['shares'])
    checks = [
        {'check': 'Projected balance sheets reconcile', 'pass': all(abs(r['balance_gap']) < max(.01, abs(r['assets'])*1e-8) for r in rows)},
        {'check': 'Forecast cash stays nonnegative without new borrowing', 'pass': all(r['cash_funding_pass'] for r in rows)},
        {'check': 'Projected noncurrent assets stay nonnegative', 'pass': all(r['noncurrent_assets_pass'] for r in rows)},
    ]
    return {'statements': rows, 'valuation': v, 'checks': checks, 'all_checks_pass': all(r['pass'] for r in checks),
            'net_claims_million': claims, 'shares_million': b['shares'], 'wacc': a['wacc'],
            'terminal_growth': a['terminal_growth'], 'first_year_fraction': first_fraction,
            'limitations': [
                'Retrospective model built now using annual facts filed by the cutoff; later quarterly filings are not incorporated.',
                'Aggregate pro formas: debt, investments, nonoperating income/expense and other noncurrent liabilities stay constant; no acquisitions, FX, buybacks or new financing.',
                'All cash and short-term investments are treated as excess/nonoperating. Review operating cash needs and restricted cash separately.',
                'Forecast years are rolling 12-month scenarios from the valuation date, discounted at year end. Latest annual balances are carried forward without an interim bridge.',
                'Terminal cash flow grows the final FCFF; sustainable reinvestment and returns on capital require analyst review.',
                'WACC and terminal growth are assumptions, not SEC facts. No one-month trading-price forecast is claimed.',
            ]}


def reverse_dcf(history, assumptions, reference_price, cutoff='2026-10-30'):
    """Solve revenue growth only. All other inputs and the October price stay fixed.

    A scan detects absent/multiple brackets instead of claiming a unique solution
    for a potentially nonmonotonic reinvestment model.
    """
    price = number(reference_price, 'October reference price')
    if price <= 0:
        raise ValueError('A positive October closing price is required.')
    def value(growth):
        candidate = deepcopy(assumptions)
        candidate['revenue_growth'] = growth
        try:
            return project(history, candidate, cutoff)['valuation']['per_share']-price
        except (ValueError, OverflowError):
            return None
    grid = [-.5+i*.015 for i in range(101)]
    brackets = []
    points = [(g, value(g)) for g in grid]
    for (lo, flo), (hi, fhi) in zip(points, points[1:]):
        if flo is not None and fhi is not None and flo*fhi <= 0:
            brackets.append((lo, hi))
    if len(brackets) != 1:
        return {'status': 'no unique solution in the searched range', 'range': [-.5, 1.], 'brackets': len(brackets)}
    lo, hi = brackets[0]
    flo = value(lo)
    for _ in range(70):
        mid = (lo+hi)/2
        fmid = value(mid)
        if fmid is None:
            return {'status': 'invalid model inside solution bracket'}
        if abs(fmid) < 1e-8:
            lo = hi = mid
            break
        if flo*fmid <= 0:
            hi = mid
        else:
            lo, flo = mid, fmid
    solution = (lo+hi)/2
    candidate = deepcopy(assumptions)
    candidate['revenue_growth'] = solution
    result = project(history, candidate, cutoff)
    return {'status': 'solved', 'implied_revenue_growth': solution,
            'reproduced_price': result['valuation']['per_share'],
            'funding_checks_pass': result['all_checks_pass'],
            'meaning': 'Annual revenue growth implied by the October price, holding all other assumptions fixed; not a forecast.'}
