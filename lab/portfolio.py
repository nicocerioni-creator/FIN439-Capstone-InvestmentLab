"""Project 2 custom-allocation checks adapted to security proposals.

No optimizer: screen exactly the user proposal, funded by an explicit existing asset.
Weights are decimals. Turnover and stress math are transparent, not backtest claims.
"""
from math import isfinite
from .valuation import number

OBJECTIVE = 'Evaluate a user-specified, explicitly funded long-only proposal; no return-target or Sharpe optimization.'


def weights_valid(weights):
    if not isinstance(weights, dict) or not weights:
        raise ValueError('A nonempty portfolio is required.')
    values = [number(x, 'portfolio weight') for x in weights.values()]
    if any(x < 0 or x > 1 for x in values) or abs(sum(values)-1) > 1e-8:
        raise ValueError('Long-only weights must each lie in [0,1] and sum to 100%.')


def transition_turnover(before, after):
    # Adapted from Project 2 analyze.metrics transition = sum|w-v|/2.
    return sum(abs(after.get(t, 0)-before.get(t, 0)) for t in set(before)|set(after))/2


def stress_loss(weights, shocks):
    missing = [t for t, w in weights.items() if w > 1e-10 and t not in shocks]
    if missing:
        raise ValueError('Missing adverse-scenario assumptions: '+', '.join(missing))
    total = 0
    for ticker, w in weights.items():
        if w <= 1e-10:
            continue
        shock = number(shocks[ticker], 'scenario shock')
        if not -1 <= shock <= 0:
            raise ValueError('Adverse scenario shocks must lie in [-100%,0%].')
        total += w*shock
    return -total


def evaluate(case, valuation):
    p, proposal, policy = case['portfolio'], case['proposal'], case['policy']
    current = dict(p['weights'])
    weights_valid(current)
    amount = number(proposal['amount'], 'proposed added weight')
    if amount <= 0 or amount > 1:
        raise ValueError('Proposed addition must be in (0,100%].')
    ticker, source = proposal['ticker'], proposal['source']
    errors, warnings = [], []
    if ticker == source or source not in current or current.get(source, 0)+1e-10 < amount:
        errors.append('Source of funds is missing, identical to candidate, or insufficient.')
    proposed = dict(current)
    if not errors:
        proposed[source] -= amount
        proposed[ticker] = proposed.get(ticker, 0)+amount
        weights_valid(proposed)
    else:
        proposed = None
    checks = []
    cap = policy.get('concentration_target', {}).get('weight')
    if cap is not None:
        target_policy = policy['concentration_target']
        if target_policy.get('confirmed') is not True or not target_policy.get('owner') or target_policy.get('classification') != 'analyst long-term target':
            raise ValueError('Personal concentration target requires explicit analyst owner, classification and confirmation.')
        cap = number(cap, 'personal position target')
        if not 0 < cap <= 1:
            raise ValueError('Position target must lie in (0,100%].')
        if current.get(ticker, 0) >= cap-1e-10:
            errors.append('Personal rule: candidate already at/above position target; no additional money permitted.')
        if proposed and proposed[ticker] > cap+1e-10:
            errors.append('Personal rule: proposed addition would exceed position target.')
        over = [t for t,w in current.items() if w > cap+1e-10]
        if over:
            warnings.append('Existing positions above the long-term target: '+', '.join(over)+'. Hold permitted; diversify new contributions. No immediate sale required.')
    for key in ('max_direct_stock_weight', 'min_cash_weight', 'max_equity_weight', 'turnover_budget', 'max_scenario_loss', 'minimum_margin_of_safety'):
        if key not in policy:
            raise ValueError('Missing policy: '+key)
        value = number(policy[key], key)
        if not 0 <= value <= 1:
            raise ValueError('Policy ratios must lie in [0,1].')
    if policy.get('classification') not in ('research preset', 'analyst mandate') or not policy.get('owner'):
        raise ValueError('Identify policy owner and classify research preset versus analyst mandate.')
    if policy['classification'] == 'analyst mandate' and not policy.get('confirmed_by_analyst'):
        raise ValueError('An analyst mandate requires explicit analyst confirmation.')
    warnings.append('ETF indirect stock exposures are unknown; direct-position limits do not establish total issuer exposure.')
    if policy['classification'] == 'research preset':
        warnings.append('Constraints are hypothetical research presets, not adopted account requirements.')
    if valuation.get('ticker') != ticker:
        errors.append('Shared-input contradiction: proposal ticker does not match valuation ticker.')
    if not valuation.get('admissible'):
        errors.append('Shared valuation input unavailable, invalid, stale, unverified or failed; candidate blocked.')
    if valuation.get('margin_of_safety') is None:
        errors.append('No usable positive equity valuation for margin-of-safety screening.')
    else:
        checks.append({'rule': 'Minimum margin of safety', 'pass': valuation['margin_of_safety'] >= policy['minimum_margin_of_safety'],
                       'actual': valuation['margin_of_safety'], 'limit': policy['minimum_margin_of_safety']})
    old_loss = stress_loss(current, p['shocks'])
    new_loss, turnover = None, None
    if proposed is not None:
        asset_types = p['asset_types']
        for asset, weight in proposed.items():
            if weight > 1e-10 and asset not in asset_types:
                raise ValueError('Missing asset classification: '+asset)
            if weight > 1e-10 and asset_types[asset] not in ('stock', 'equity ETF', 'bond ETF', 'bond', 'cash'):
                raise ValueError('Unrecognized asset classification: '+asset)
        if asset_types.get(ticker) != 'stock':
            errors.append('Candidate must have an explicit stock classification.')
        equity = sum(w for t, w in proposed.items() if asset_types.get(t) in ('stock', 'equity ETF'))
        largest_stock = max([w for t, w in proposed.items() if asset_types.get(t) == 'stock'] or [0])
        cash = sum(w for t, w in proposed.items() if asset_types.get(t) == 'cash')
        turnover = transition_turnover(current, proposed)
        used = number(p.get('turnover_used', 0), 'turnover already used')
        if not 0 <= used <= 1:
            raise ValueError('Used turnover must lie in [0,100%].')
        new_loss = stress_loss(proposed, p['shocks'])
        checks += [
            {'rule': 'Maximum direct stock position', 'pass': largest_stock <= policy['max_direct_stock_weight']+1e-10, 'actual': largest_stock, 'limit': policy['max_direct_stock_weight']},
            {'rule': 'Minimum cash', 'pass': cash+1e-10 >= policy['min_cash_weight'], 'actual': cash, 'limit': policy['min_cash_weight']},
            {'rule': 'Maximum equity allocation', 'pass': equity <= policy['max_equity_weight']+1e-10, 'actual': equity, 'limit': policy['max_equity_weight']},
            {'rule': 'One-way turnover budget including used', 'pass': used+turnover <= policy['turnover_budget']+1e-10, 'actual': used+turnover, 'limit': policy['turnover_budget']},
            {'rule': 'Adverse-scenario loss ceiling', 'pass': new_loss <= policy['max_scenario_loss']+1e-10, 'actual': new_loss, 'limit': policy['max_scenario_loss']},
        ]
    passed = not errors and all(r['pass'] for r in checks)
    synthetic = valuation.get('provenance', {}).get('data_type') == 'synthetic'
    signal = ('ELIGIBLE FOR HYPOTHETICAL RESEARCH' if passed else 'BLOCKED' if errors else 'WATCH / DO NOT ADD')
    if synthetic:
        warnings.append('Synthetic company inputs: this signal cannot support a real security purchase.')
    return {'signal': signal, 'eligible': passed, 'errors': errors, 'checks': checks, 'warnings': warnings,
            'before': current, 'proposed': proposed, 'one_way_turnover': turnover,
            'before_scenario_loss': old_loss, 'proposed_scenario_loss': new_loss,
            'scenario_definition': 'One simultaneous user-assumed shock; not VaR, probability, historical estimate or maximum possible loss.',
            'policy_classification': policy['classification'], 'policy_owner': policy['owner'], 'personal_concentration_target': policy.get('concentration_target'),
            'objective': OBJECTIVE, 'source': source, 'amount': amount,
            'valuation_consumed': {k: valuation.get(k) for k in ('ticker', 'fair_value', 'price', 'margin_of_safety', 'admissible')},
            'system_recommendation': 'DEFER for live decision use; analyst review, sourced current inputs, valid AI briefing and evidence remain required.'}


def contribution_check(weights, account_value, additions, cap=.30, asset_types=None):
    """Nicolas's no-additions-at-cap rule. Cash deposits, no sale assumed.

    Compliance arithmetic only; security valuation and suitability are separate.
    """
    weights_valid(weights)
    value = number(account_value, 'account value')
    cap = number(cap, 'position target')
    if value <= 0 or not 0 < cap <= 1:
        raise ValueError('Positive account value and position target required.')
    amounts = {t: number(x, 'proposed deposit amount') for t, x in additions.items()}
    if any(x < 0 for x in amounts.values()) or sum(amounts.values()) <= 0:
        raise ValueError('Deposit allocations must be nonnegative with a positive total.')
    total = sum(amounts.values())
    def subject_to_cap(ticker):
        return (asset_types or {}).get(ticker, 'stock') not in ('cash', 'bond')
    after = {t: (weights.get(t, 0)*value+amounts.get(t, 0))/(value+total) for t in set(weights)|set(amounts)}
    errors = []
    for ticker, amount in amounts.items():
        if amount <= 0 or not subject_to_cap(ticker):
            continue
        if weights.get(ticker, 0) >= cap-1e-10:
            errors.append(f'{ticker} already at/above {cap:.0%}; no new money permitted.')
        if after[ticker] > cap+1e-10:
            errors.append(f'{ticker} would exceed {cap:.0%} after this deposit.')
    return {'compliant': not errors, 'errors': errors, 'before': weights, 'after': after,
            'total_deposit': total, 'no_additions_to': [t for t,w in weights.items() if w >= cap-1e-10 and subject_to_cap(t)],
            'limitation': 'Contribution concentration check only. Does not approve a security, infer ETF look-through, or replace valuation/freshness checks.'}
