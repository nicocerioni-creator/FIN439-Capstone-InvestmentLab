"""Phased funding arithmetic; no expected-return or retirement-sufficiency claim."""
import calendar
from datetime import date
from math import expm1, log1p
from .valuation import number


def future_value(start, monthly, years, annual_return):
    start, monthly, years, annual_return = (number(v, k) for v, k in zip((start, monthly, years, annual_return), ('starting balance', 'monthly contribution', 'years', 'annual return')))
    if min(start, monthly) < 0 or not 0 < years <= 100 or not -1 < annual_return <= 1:
        raise ValueError('Nonnegative funding, horizon (0,100] and annual scenario return (-100%,100%] required.')
    months = years*12
    rate = expm1(log1p(annual_return)/12)
    accumulation = (1+rate)**months
    return start*accumulation + monthly*((accumulation-1)/rate if abs(rate) > 1e-12 else months)


def contribution_schedule(goal):
    start, end = date.fromisoformat(goal['start_date']), date.fromisoformat(goal['target_date'])
    first = date.fromisoformat(goal['contribution_start'])
    if not start < end or (end-start).days/365.25 > 100 or first < start:
        raise ValueError('Require a future goal within one hundred years and contribution start on/after planning start.')
    phases = goal['phases']
    if not isinstance(phases, list) or not phases:
        raise ValueError('Supply at least one contribution phase.')
    values, bounds, elapsed = [], [], 0
    for i, phase in enumerate(phases):
        amount = number(phase['monthly_amount'], 'monthly phase contribution')
        months = phase.get('months')
        if amount < 0 or (months is None and i != len(phases)-1) or (months is not None and (isinstance(months, bool) or not isinstance(months, int) or months <= 0)):
            raise ValueError('Nonnegative contributions; positive integer phase months; only final phase may extend to goal.')
        elapsed += months or 1201
        bounds.append((elapsed, amount))
    for i in range(1200):
        absolute = first.year*12+first.month-1+i
        year, month = absolute//12, absolute%12+1
        payment = date(year, month, calendar.monthrange(year, month)[1])
        if payment > end:
            break
        if payment < start:
            continue
        amount = next((amount for boundary, amount in bounds if i < boundary), 0)
        values.append((payment, amount))
    return values


def phased_value(goal, annual_return, until=None):
    r = number(annual_return, 'net nominal return scenario')
    if not -1 < r <= 1:
        raise ValueError('Annual return scenario must lie in (-100%,100%].')
    start, end = date.fromisoformat(goal['start_date']), until or date.fromisoformat(goal['target_date'])
    balance = number(goal['starting_balance'], 'starting balance')
    if balance < 0:
        raise ValueError('Starting balance cannot be negative.')
    total = balance*(1+r)**((end-start).days/365.25)
    for payment, amount in contribution_schedule(goal):
        if payment <= end:
            total += amount*(1+r)**((end-payment).days/365.25)
    return total


def analyze_goal(goal):
    if not goal.get('funding_confirmed'):
        return {'status': 'needs personal inputs', 'message': 'Funding inputs require analyst confirmation; no personal goal feasibility conclusion.'}
    target = number(goal['target'], 'nominal target')
    inflation = number(goal.get('inflation', .025), 'inflation scenario')
    start, end = date.fromisoformat(goal['start_date']), date.fromisoformat(goal['target_date'])
    years = (end-start).days/365.25
    if target <= 0 or not 0 <= inflation <= .2:
        raise ValueError('Positive target and inflation scenario [0%,20%] required.')
    schedule = contribution_schedule(goal)
    rows = []
    for r in (0., .04, .07, .08, .10, .12):
        final = phased_value(goal, r)
        base = goal['starting_balance']*(1+r)**years
        contributions_fv = final-base
        scale = max(0, (target-base)/contributions_fv) if contributions_fv > 0 else None
        rows.append({'annual_net_nominal_return_scenario': r, 'final_nominal_balance': final,
                     'final_purchasing_power': final/(1+inflation)**years,
                     'contribution_schedule_multiplier_required': scale, 'target_met_in_this_path': final >= target})
    if phased_value(goal, 0) >= target:
        hurdle = 'No positive return required under these funding assumptions.'
    elif phased_value(goal, 1) < target:
        hurdle = 'Required annual return exceeds the 100% search bound; no feasibility claim.'
    else:
        lo, hi = 0., 1.
        for _ in range(100):
            mid = (lo+hi)/2
            if phased_value(goal, mid) < target:
                lo = mid
            else:
                hi = mid
        hurdle = hi
    paths = []
    checkpoints = [start]+[date(y,12,31) for y in range(start.year, end.year) if date(y,12,31) > start]+[end]
    for stamp in checkpoints:
        paths.append({'date': stamp.isoformat(), **{f'{r:.0%} scenario': phased_value(goal, r, stamp) for r in (.04, .07, .10, .12)}})
    return {'status': 'scenario arithmetic only', 'years': years, 'target': target, 'target_basis': 'nominal dollars',
            'total_nominal_deposits': sum(v for _,v in schedule), 'number_of_deposits': len(schedule),
            'contribution_phases': goal['phases'], 'first_deposit': schedule[0][0].isoformat() if schedule else None,
            'last_deposit': schedule[-1][0].isoformat() if schedule else None,
            'rows': rows, 'annual_paths': paths, 'required_annual_return': hurdle,
            'limitations': 'Constant net nominal return scenarios, monthly end-of-month deposits and actual-days/365.25 compounding. Future contribution raises are personal estimates. No historical portfolio backtest, taxes, stochastic returns, unemployment, withdrawal or sequence-of-returns sustainability model. A path missing the target does not prove all feasible portfolios fail.'}
