"""Signed FCFF / WACC valuation adapted from Project 1.

No market fetch or implicit data filling. One company failing never creates a value.
"""
from datetime import date
from math import isfinite
from legacy.project1.engine import run as cohr_run, discounted_fcff
from .company_scope import scope_error


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError(f'{name}: a finite number is required.')
    return float(value)


def dcf(path, wacc, growth, terminal_fcff, times=None, first_fraction=1):
    if not path or len(path) > 30:
        raise ValueError('Supply 1–30 signed annual FCFF observations.')
    path = [number(x, 'FCFF') for x in path]
    wacc, growth = number(wacc, 'WACC'), number(growth, 'terminal growth')
    terminal_fcff = number(terminal_fcff, 'terminal FCFF')
    times = times if times is not None else list(range(1, len(path)+1))
    times = [number(t, 'discount time') for t in times]
    if len(times) != len(path) or any(t <= 0 for t in times) or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('Discount times must be positive, strictly increasing and match FCFF.')
    return discounted_fcff(path, wacc, growth, terminal_fcff, times, first_fraction)


def provenance(company, decision_date, max_age):
    errors = []
    p = company.get('provenance', {})
    for key in ('source', 'source_url', 'observed_on', 'available_on', 'price_as_of', 'financial_as_of', 'assumptions_as_of', 'data_type', 'terms', 'limitations'):
        if not p.get(key):
            errors.append(f'Missing provenance: {key}')
    if p.get('data_type') not in ('historical', 'synthetic', 'user-supplied'):
        errors.append('Unrecognized data classification.')
    try:
        decision = date.fromisoformat(decision_date)
        maximum = number(max_age, 'maximum data age')
        if maximum < 0:
            errors.append('Maximum data age must be nonnegative.')
        available = date.fromisoformat(p['available_on'])
        if available > decision:
            errors.append('Evidence availability follows decision date (look-ahead).')
        for field in ('price_as_of', 'assumptions_as_of'):
            stamp = date.fromisoformat(p[field])
            age = (decision-stamp).days
            if age < 0 or age > maximum:
                errors.append(f'{field} is future-dated or stale ({age} days; limit {maximum:g}).')
            if stamp > available:
                errors.append(f'{field} follows asserted availability.')
        if date.fromisoformat(p['financial_as_of']) > decision:
            errors.append('Financial period follows decision date.')
        date.fromisoformat(p['observed_on'])
    except (ValueError, KeyError, TypeError):
        errors.append('Invalid/missing ISO provenance or decision date.')
    if not p.get('verified'):
        errors.append('Source verification not confirmed; diagnostic only.')
    return errors


def value_company(ticker, company, decision_date, max_age):
    if not company:
        return {'ticker': ticker, 'available': False, 'admissible': False,
                'errors': ['No input record. Supply signed FCFF, WACC, terminal policy, equity bridge, common shares, reference price, dates and provenance.']}
    problem = scope_error(company)
    if problem:
        return {'ticker': ticker, 'available': False, 'admissible': False,
                'errors': [problem], 'provenance': company.get('provenance', {})}
    errors = provenance(company, decision_date, max_age)
    try:
        if company.get('ticker') != ticker:
            raise ValueError('Ticker and shared company record disagree.')
        if company.get('currency') != 'USD' or company.get('units') != 'millions':
            raise ValueError('Require USD millions and common shares in millions.')
        price = number(company.get('reference_price'), 'reference price')
        if price <= 0:
            raise ValueError('Reference price must be positive.')
        if company.get('engine') == 'cohr_project1':
            if ticker != 'COHR':
                raise ValueError('COHR pro forma cannot value a different company.')
            # The original hardcoded share/price/date convention remains explicit.
            if company['provenance']['assumptions_as_of'] != '2026-09-15':
                raise ValueError('COHR inherited engine is fixed at 2026-09-15; refresh the full model before relabeling it.')
            result = cohr_run(company.get('controls', {}))
            v = result['valuation']
            shares, net_claims = result['shares_million'], result['bridge']['net_claims']
            checks = result['checks']
            if not result['all_checks_pass']:
                errors.append('COHR accounting/funding checks failed; allocation blocked.')
            fcff = [r['fcff'] for r in result['statements']]
            wacc, growth = result['assumptions']['wacc'], result['assumptions']['terminal_growth']
            details = {'statements': result['statements'], 'checks': checks, 'bridge': result['bridge'],
                       'wacc_build': result['wacc_build'], 'limitations': result['limitations']}
        elif company.get('engine') == 'ordinary_proforma':
            from .proforma import project
            model = company['model']
            if model['cutoff'] != decision_date:
                raise ValueError('SEC model cutoff and decision date disagree; rebuild the historical analysis before changing dates.')
            result = project(model['history'], model['assumptions'], model['cutoff'])
            v = result['valuation']
            shares, net_claims = result['shares_million'], result['net_claims_million']
            fcff = [r['fcff'] for r in result['statements']]
            wacc, growth = result['wacc'], result['terminal_growth']
            if not result['all_checks_pass']:
                errors.append('SEC pro forma accounting/funding checks failed; allocation blocked.')
            details = {'checks': result['checks'], 'statements': result['statements'],
                       'limitations': result['limitations'], 'bridge': {'net_claims': net_claims}}
        elif company.get('engine') == 'signed_fcff':
            inputs = company['inputs']
            shares = number(inputs['shares_million'], 'common shares million')
            net_claims = number(inputs['net_claims_million'], 'net claims million')
            if shares <= 0:
                raise ValueError('Common shares must be positive.')
            fcff = inputs['fcff_million']
            wacc, growth = number(inputs['wacc'], 'WACC'), number(inputs['terminal_growth'], 'terminal growth')
            terminal_policy = inputs.get('terminal_policy')
            if terminal_policy != 'last_fcff_grows':
                raise ValueError('Define terminal_policy as last_fcff_grows (explicit sustainable FCFF assumption).')
            v = dcf(fcff, wacc, growth, fcff[-1]*(1+growth))
            v['equity_value'] = v['enterprise_value']-net_claims
            v['per_share'] = v['equity_value']/shares
            details = {'checks': [], 'limitations': ['Uploaded/synthetic forecast is not a reconciled three-statement model. Sustainable final FCFF is an explicit assumption.'],
                       'bridge': {'net_claims': net_claims}}
        else:
            raise ValueError('Unsupported valuation engine.')
        fair = v['per_share']
        return {'ticker': ticker, 'name': company.get('name', ticker), 'available': True,
                'admissible': not errors, 'errors': errors, 'provenance': company['provenance'],
                'price': price, 'fair_value': fair, 'valuation_gap': fair/price-1,
                'margin_of_safety': (fair-price)/fair if fair > 0 else None,
                'wacc': wacc, 'terminal_growth': growth, 'shares_million': shares,
                'net_claims_million': net_claims, 'fcff_million': fcff,
                'valuation': v, **details}
    except (ValueError, KeyError, TypeError, IndexError, OverflowError, ZeroDivisionError) as exc:
        return {'ticker': ticker, 'available': False, 'admissible': False,
                'errors': errors+[str(exc)], 'provenance': company.get('provenance', {})}


def sensitivity(ticker, company, decision_date, max_age):
    """Research grid; never used as a guaranteed return or probability interval."""
    from copy import deepcopy
    base = value_company(ticker, company, decision_date, max_age)
    if not base['available']:
        return []
    rows = []
    for w in (base['wacc']-.01, base['wacc'], base['wacc']+.01):
        for g in (max(0, base['terminal_growth']-.005), base['terminal_growth'], base['terminal_growth']+.005):
            c = deepcopy(company)
            if c['engine'] == 'cohr_project1':
                c.setdefault('controls', {}).update(wacc_pct=round(w*100, 6), terminal_growth_pct=round(g*100, 6))
            elif c['engine'] == 'ordinary_proforma':
                c['model']['assumptions'].update(wacc=w, terminal_growth=g)
            else:
                c['inputs'].update(wacc=w, terminal_growth=g)
            v = value_company(ticker, c, decision_date, max_age)
            rows.append({'wacc_percent': w*100, 'growth_percent': g*100,
                         'fair_value': v.get('fair_value'), 'admissible': v['admissible'],
                         'errors': v['errors']})
    return rows
