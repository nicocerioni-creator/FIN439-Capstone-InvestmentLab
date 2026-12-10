"""Ten-company research, a funded rebalance, and a bounded Purdue evidence packet.

Uses the inherited corporate DCF via proforma.project, and Project 2 weight,
turnover and stress arithmetic via lab.portfolio. No market orders are placed.
"""
from copy import deepcopy
from datetime import datetime, timezone
import math
from .portfolio import weights_valid, transition_turnover, stress_loss
from .proforma import project, reverse_dcf
from .storage import digest

ETFS=('VOO','QQQ','SCHD')
DEFAULT_POLICY={'max_stock_weight':.30,'turnover_budget':1.,'max_scenario_loss':.40,'minimum_margin_of_safety':-.5}


def margin_passes(actual, required):
    # Avoid rejecting the exact maximum buy price because of float roundoff.
    return actual >= required or math.isclose(actual, required, rel_tol=1e-12, abs_tol=1e-12)


def company_result(company, include_reverse=False):
    try:
        result=project(company['history'],company['assumptions'],'2026-10-30')
        fair=result['valuation']['per_share'];price=company['prices']['historical']['price']
        result.update(available=True,price=price,fair_value=fair,
                      margin_of_safety=1-price/fair if fair>0 else None,
                      upside=fair/price-1,admissible=result['all_checks_pass'] and fair>0)
        if include_reverse:result['reverse_dcf']=reverse_dcf(company['history'],company['assumptions'],price)
        return result
    except (ValueError,KeyError,OverflowError,ZeroDivisionError) as exc:
        return {'available':False,'admissible':False,'error':str(exc)}


def historical_state(state):
    """Only bounded October evidence enters the AI/hash; December never does."""
    return {'financial_cutoff':'2026-10-30',
       'companies':{t:{k:deepcopy(c[k]) for k in ('ticker','name','history','assumptions','assumption_policy','source_notes','filings')}|{'historical_quote':deepcopy(c['prices']['historical']), 'assumptions_recorded_at_utc':c.get('assumptions_authored_at_utc',c['created_at_utc'])} for t,c in state['companies'].items()},
       **{k:deepcopy(state[k]) for k in ('current_weights','target_weights','capital','horizon','etf_scenarios','stock_shock','etf_shock')},
       'policy':deepcopy(state.get('policy',DEFAULT_POLICY))}


def analyze(state):
    results={t:company_result(c) for t,c in state['companies'].items()}
    current=state['current_weights'];target=state['target_weights']
    allowed=set(results)|set(ETFS)|{'CASH'}
    errors=[]
    try:
        weights_valid(current);weights_valid(target)
        if (set(current)|set(target))-allowed:raise ValueError('Allocation contains a security outside the fixed library.')
        if not math.isfinite(state['capital']) or state['capital']<=0:raise ValueError('Portfolio value must be positive.')
        if not 1<=state['horizon']<=30:raise ValueError('Use a horizon from one to thirty years.')
    except (ValueError,TypeError) as exc: errors.append(str(exc))
    policy=state.get('policy',DEFAULT_POLICY)
    for k,v in policy.items():
        lower=-1. if k=='minimum_margin_of_safety' else 0.
        if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or not lower<=v<=1:
            errors.append('Minimum margin of safety must lie between -100% and 100%; other policy ratios must lie between 0% and 100%.')
    trades=[{'ticker':t,'current_weight':current.get(t,0),'target_weight':target.get(t,0),
             'change_weight':target.get(t,0)-current.get(t,0),
             'trade_value':(target.get(t,0)-current.get(t,0))*state['capital']} for t in sorted(allowed)]
    turnover=transition_turnover(current,target)
    shocks={t:(0 if t=='CASH' else state['etf_shock'] if t in ETFS else state['stock_shock']) for t in allowed}
    loss=stress_loss(target,shocks) if not errors else None
    checks=[]
    for t,r in results.items():
        if target.get(t,0)>current.get(t,0)+1e-9:
            if not r['admissible']:errors.append(t+': added allocation has no positive, financially consistent valuation.')
            else:checks.append({'check':t+' margin of safety','pass':margin_passes(r['margin_of_safety'],policy['minimum_margin_of_safety']),'actual':r['margin_of_safety'],'limit':policy['minimum_margin_of_safety']})
    checks.extend([
       {'check':'Largest direct stock position','pass':max([target.get(t,0) for t in results] or [0])<=policy['max_stock_weight']+1e-9,'actual':max([target.get(t,0) for t in results] or [0]),'limit':policy['max_stock_weight']},
       {'check':'One-way turnover','pass':turnover<=policy['turnover_budget']+1e-9,'actual':turnover,'limit':policy['turnover_budget']},
       {'check':'Assumed stress loss','pass':loss is not None and loss<=policy['max_scenario_loss']+1e-9,'actual':loss,'limit':policy['max_scenario_loss']}])
    signal='BLOCKED' if errors else 'PASSES RESEARCH SCREEN' if all(c['pass'] for c in checks) else 'REVIEW / SCREEN NOT MET'
    # Explicit scenario: current intrinsic value reached at the selected horizon.
    # No extrapolated price drift or implicit claim that intrinsic value grows.
    horizon=state['horizon'];growth=0.;scenario_issues=[]
    for t,w in target.items():
        if not w:continue
        if t=='CASH':multiple=1.
        elif t in ETFS:multiple=(1+state['etf_scenarios'][t])**horizon
        elif results[t]['admissible']:multiple=results[t]['fair_value']/results[t]['price']
        else:scenario_issues.append(t);continue
        growth+=w*multiple
    scenario_valid=not errors and not scenario_issues and growth>0
    return {'companies':results,'trades':trades,'turnover':turnover,'stress_loss':loss,
            'checks':checks,'errors':errors,'signal':signal,'case_hash':digest(historical_state(state)),
            'scenario_value':state['capital']*growth if scenario_valid else None,
            'scenario_annualized_return':growth**(1/horizon)-1 if scenario_valid else None,
            'scenario_limitation':'Illustrative buy-and-hold scenario: stocks reach TODAY’S model value at the selected horizon; ETF rates are editable assumptions; cash earns zero. Excludes stock dividends, taxes, fees and additional contributions. Not a forecast or probability estimate.'}


def packet(state,result):
    evidence={}
    for t,c in state['companies'].items():
        r=result['companies'][t]
        for field,unit,value in [('price','USD/share',c['prices']['historical']['price']),
                ('fair_value','USD/share',r.get('fair_value')),('margin_of_safety','ratio',r.get('margin_of_safety')),
                ('wacc','ratio',c['assumptions']['wacc']),('terminal_growth','ratio',c['assumptions']['terminal_growth'])]:
            if value is not None:
                evidence[f'{t}.{field}']={'value':value,'unit':unit,'data_type':'SEC-derived calculation with editable assumptions' if field!='price' else 'dated market quote',
                    'financial_period_end':c['history'][-1]['period_end'],'source_urls':[f['sec_url'] for f in c['filings']],
                    'assumptions_recorded_at_utc':c.get('assumptions_authored_at_utc',c['created_at_utc']),
                    'historical_quote':c['prices']['historical'],'admissible':r['admissible']}
        evidence[f'{t}.limitations']={'value':c['source_notes']+[c['assumption_policy']]+r.get('limitations',[]),'unit':'text','data_type':'model limitations'}
    for name,value,unit in [('current_weights',state['current_weights'],'allocation'),('target_weights',state['target_weights'],'allocation'),
             ('one_way_turnover',result['turnover'],'ratio'),('assumed_stress_loss',result['stress_loss'],'ratio'),
             ('scenario_annualized_return',result['scenario_annualized_return'],'ratio'),('horizon_years',state['horizon'],'years')]:
        if value is not None:evidence['portfolio.'+name]={'value':value,'unit':unit,'data_type':'analyst scenario, not prediction'}
    evidence['screen.signal']={'value':result['signal'],'unit':'status','data_type':'deterministic screen'}
    evidence['screen.errors']={'value':result['errors'],'unit':'list','data_type':'validation'}
    evidence['screen.checks']={'value':result['checks'],'unit':'list','data_type':'research preset checks'}
    evidence['portfolio.limitations']={'value':[result['scenario_limitation'],'ETF look-through issuer exposures are not modeled. Policy limits are editable research presets.','This is a retrospective annual-only analysis assembled after the historical cutoff, not a prediction locked before December.'], 'unit':'text','data_type':'limitations'}
    return {'case_hash':result['case_hash'],'decision_date':'2026-10-30','target':'Proposed portfolio allocation',
            'source_of_funds':'Sales of existing simulated holdings; fully invested weights must sum to one',
            'evidence':evidence}


def addition_price_checks(state, result):
    """Explain the existing margin-of-safety rule without changing the screen."""
    required = state.get('policy', DEFAULT_POLICY)['minimum_margin_of_safety']
    rows = []
    for ticker, company in state['companies'].items():
        if state['target_weights'].get(ticker, 0) <= state['current_weights'].get(ticker, 0)+1e-9:
            continue
        valuation = result['companies'][ticker]
        price = company['prices']['historical']['price']
        fair = valuation.get('fair_value')
        usable = valuation['admissible']
        ceiling = fair*(1-required) if usable else None
        passed = usable and margin_passes(valuation['margin_of_safety'],required)
        if not usable:
            explanation = f'{ticker}: no usable positive DCF value with passing financial checks. Review the company model before adding.'
        elif not passed and price > fair:
            explanation = (f'{ticker}: the October 30 price of ${price:,.2f} is ${price-fair:,.2f} '
                f'above the calculated DCF value of ${fair:,.2f}. It exceeds the price allowed by your buy rule. '
                f'Your {required:.0%} margin-of-safety rule requires a price of ${ceiling:,.2f} or less.')
        elif not passed:
            explanation = (f'{ticker}: the October 30 price of ${price:,.2f} is below the DCF value of ${fair:,.2f}, '
                f'but the discount is smaller than your required {required:.0%} margin of safety. '
                f'Your rule requires a price of ${ceiling:,.2f} or less.')
        else:
            explanation = (f'{ticker}: the October 30 price of ${price:,.2f} meets your '
                f'{required:.0%} margin-of-safety rule against a DCF value of ${fair:,.2f}. '
                f'The maximum price under this rule is ${ceiling:,.2f}.')
        if usable and required < 0:
            explanation += (f' This rule allows a price up to {-required:.0%} above DCF value; '
                'a pass does not mean the stock is priced below intrinsic value.')
        rows.append({'ticker':ticker,'october_price':price,'dcf_value':fair,
            'maximum_buy_price':ceiling,'dcf_upside':valuation.get('upside'),
            'passed':passed,'explanation':explanation})
    return rows
