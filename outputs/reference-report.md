# Investment Research & Portfolio Lab — executed reference

OpenAI Codex assisted with implementation, tests and documentation. This run is AI-assisted software validation, not the personal AI-off experiment.
Provisional analysis awaits Nicolas Cerioni’s review and adoption. Education, not investment advice.

Generated UTC: 2026-12-10T18:23:13.263166+00:00
Case: Personal investor research lab — reproducible demonstration
Decision date: 2026-12-10; input SHA256: `371cce33eccb88426c80afc1cc211535f6e57e066030bb01d87bb7c7263adc6a`.

**Research signal: ELIGIBLE FOR HYPOTHETICAL RESEARCH.** Proposed 4.0% addition to MSFT, funded from QQQ.
**System-use recommendation: DEFER for live decision use; analyst review, sourced current inputs, valid AI briefing and evidence remain required.**

## Company evidence

| Company | Classification | Reference price | FCFF value/share | Valuation gap | Margin of safety | Eligible input |
|---|---|---:|---:|---:|---:|---|
| COHR | historical | $271.17 | $75.60 | -72.12% | -258.68% | False |
| MSFT | synthetic | $160.00 | $210.26 | 31.41% | 23.90% | True |
| AAPL | synthetic | $220.00 | $79.08 | -64.06% | -178.21% | True |
| NVDA | synthetic | $100.00 | $30.42 | -69.58% | -228.76% | True |

Valuation gap = value / reference price − 1. Margin of safety = (value − price) / value for positive value. Neither is a guaranteed return.

## Material inputs and dates

### COHR

Validation: price_as_of is future-dated or stale (86 days; limit 30).; assumptions_as_of is future-dated or stale (86 days; limit 30).; Source verification not confirmed; diagnostic only.
Signed forecast FCFF ($m): [-435.46718839999835, 0.9347304862771812, 647.9119732003742, 1313.5851875467113, 1863.1866596278403]
WACC 11.80%; terminal growth 3.00%; terminal PV/EV 87.40%.
Common shares 195.832246m; net claims 1,968.402m.
Price date 2026-09-15; financial period 2026-06-30; assumption date 2026-09-15; asserted availability 2026-09-15; inspected/created 2026-12-10.
Source: Project 1 frozen research/model; FY2026 SEC 10-K; inherited market reference (https://www.sec.gov/Archives/edgar/data/820318/000082031826000020/iivi-20260630.htm).
Terms: Selected factual filing inputs retained; no raw vendor price series redistributed. Inherited single price has not been reverified for this capstone.
Limitations: Historical facts plus judgment forecasts, not current data. Revenue, cash capex and shares rechecked against filing on Dec 10; remaining inputs and market price inherited, not fully independently audited.

### MSFT

Validation: No deterministic input errors.
Signed forecast FCFF ($m): [80000, 88000, 96000, 104000, 112000]
WACC 9.00%; terminal growth 2.50%; terminal PV/EV 75.72%.
Common shares 7,400.000000m; net claims -40,000.000m.
Price date 2026-12-10; financial period 2026-12-10; assumption date 2026-12-10; asserted availability 2026-12-10; inspected/created 2026-12-10.
Source: Original synthetic software fixture authored with Codex; no company estimates or market quotes (cases/reference.json).
Terms: Original demo data; redistribution permitted by project author.
Limitations: Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence.

### AAPL

Validation: No deterministic input errors.
Signed forecast FCFF ($m): [90000, 92000, 94000, 96000, 98000]
WACC 9.50%; terminal growth 2.00%; terminal PV/EV 70.19%.
Common shares 15,000.000000m; net claims 20,000.000m.
Price date 2026-12-10; financial period 2026-12-10; assumption date 2026-12-10; asserted availability 2026-12-10; inspected/created 2026-12-10.
Source: Original synthetic software fixture authored with Codex; no company estimates or market quotes (cases/reference.json).
Terms: Original demo data; redistribution permitted by project author.
Limitations: Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence.

### NVDA

Validation: No deterministic input errors.
Signed forecast FCFF ($m): [45000, 55000, 63000, 70000, 76000]
WACC 12.00%; terminal growth 3.00%; terminal PV/EV 69.51%.
Common shares 24,000.000000m; net claims -20,000.000m.
Price date 2026-12-10; financial period 2026-12-10; assumption date 2026-12-10; asserted availability 2026-12-10; inspected/created 2026-12-10.
Source: Original synthetic software fixture authored with Codex; no company estimates or market quotes (cases/reference.json).
Terms: Original demo data; redistribution permitted by project author.
Limitations: Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence.

## Portfolio effects

Policy: research preset; owner: Codex-authored demonstration; analyst adoption pending.
Selection objective: Evaluate a user-specified, explicitly funded long-only proposal; no return-target or Sharpe optimization.

| Asset | Before | Proposed diagnostic |
|---|---:|---:|
| MSFT | 0.0% | 4.0% |
| QQQ | 30.0% | 26.0% |
| SCHD | 20.0% | 20.0% |
| VOO | 50.0% | 50.0% |

One-way turnover: 4.00%.
Assumed simultaneous loss: 33.00% → 33.00%. One simultaneous user-assumed shock; not VaR, probability, historical estimate or maximum possible loss.

| Rule | Observed | Limit | Result |
|---|---:|---:|---|
| Minimum margin of safety | 23.90% | 15.00% | PASS |
| Maximum direct stock position | 4.00% | 30.00% | PASS |
| Minimum cash | 0.00% | 0.00% | PASS |
| Maximum equity allocation | 100.00% | 100.00% | PASS |
| One-way turnover budget including used | 4.00% | 15.00% | PASS |
| Adverse-scenario loss ceiling | 33.00% | 40.00% | PASS |

- Existing positions above the long-term target: VOO. Hold permitted; diversify new contributions. No immediate sale required.
- ETF indirect stock exposures are unknown; direct-position limits do not establish total issuer exposure.
- Constraints are hypothetical research presets, not adopted account requirements.
- Synthetic company inputs: this signal cannot support a real security purchase.

## Personal planning and monitoring

{
  "status": "scenario arithmetic only",
  "years": 37.7056810403833,
  "target": 5000000.0,
  "target_basis": "nominal dollars",
  "total_nominal_deposits": 682000.0,
  "number_of_deposits": 446,
  "contribution_phases": [
    {
      "months": 60,
      "monthly_amount": 500
    },
    {
      "months": 120,
      "monthly_amount": 1000
    },
    {
      "months": null,
      "monthly_amount": 2000
    }
  ],
  "first_deposit": "2027-06-30",
  "last_deposit": "2064-07-31",
  "rows": [
    {
      "annual_net_nominal_return_scenario": 0.0,
      "final_nominal_balance": 687000.0,
      "final_purchasing_power": 270773.4566178349,
      "contribution_schedule_multiplier_required": 7.3240469208211145,
      "target_met_in_this_path": false
    },
    {
      "annual_net_nominal_return_scenario": 0.04,
      "final_nominal_balance": 1338552.5057198256,
      "final_purchasing_power": 527575.6751648055,
      "contribution_schedule_multiplier_required": 3.7809592097969746,
      "target_met_in_this_path": false
    },
    {
      "annual_net_nominal_return_scenario": 0.07,
      "final_nominal_balance": 2385885.116646028,
      "final_purchasing_power": 940370.2476379785,
      "contribution_schedule_multiplier_required": 2.1259107181450387,
      "target_met_in_this_path": false
    },
    {
      "annual_net_nominal_return_scenario": 0.08,
      "final_nominal_balance": 2931925.0776135228,
      "final_purchasing_power": 1155585.8628965465,
      "contribution_schedule_multiplier_required": 1.7279686988706526,
      "target_met_in_this_path": false
    },
    {
      "annual_net_nominal_return_scenario": 0.1,
      "final_nominal_balance": 4506870.3873017,
      "final_purchasing_power": 1776333.1489057376,
      "contribution_schedule_multiplier_required": 1.1140178268610135,
      "target_met_in_this_path": false
    },
    {
      "annual_net_nominal_return_scenario": 0.12,
      "final_nominal_balance": 7072453.362486132,
      "final_purchasing_power": 2787529.32129374,
      "contribution_schedule_multiplier_required": 0.691310827065709,
      "target_met_in_this_path": true
    }
  ],
  "annual_paths": [
    {
      "date": "2026-12-10",
      "4% scenario": 5000.0,
      "7% scenario": 5000.0,
      "10% scenario": 5000.0,
      "12% scenario": 5000.0
    },
    {
      "date": "2026-12-31",
      "4% scenario": 5011.287670346625,
      "7% scenario": 5019.488004655389,
      "10% scenario": 5027.474439431517,
      "12% scenario": 5032.6854587822445
    },
    {
      "date": "2027-12-31",
      "4% scenario": 8746.369274228322,
      "7% scenario": 8930.89632829802,
      "10% scenario": 9115.225885785801,
      "12% scenario": 9238.009355463671
    },
    {
      "date": "2028-12-31",
      "4% scenario": 15206.678781874689,
      "7% scenario": 15748.414044017281,
      "10% scenario": 16300.237021534387,
      "12% scenario": 16673.73861279324
    },
    {
      "date": "2029-12-31",
      "4% scenario": 21924.187870668055,
      "7% scenario": 23040.95140973171,
      "10% scenario": 24200.474718209793,
      "12% scenario": 24997.72675055386
    },
    {
      "date": "2030-12-31",
      "4% scenario": 28910.209779933637,
      "7% scenario": 30843.605043186195,
      "10% scenario": 32890.169282864284,
      "12% scenario": 34319.870325043405
    },
    {
      "date": "2031-12-31",
      "4% scenario": 36175.477526003095,
      "7% scenario": 39192.05780667725,
      "10% scenario": 42448.20975280638,
      "12% scenario": 44759.86127471523
    },
    {
      "date": "2032-12-31",
      "4% scenario": 47270.018834372815,
      "7% scenario": 51692.648477739254,
      "10% scenario": 56559.06065281279,
      "12% scenario": 60069.310848174384
    },
    {
      "date": "2033-12-31",
      "4% scenario": 61378.83284932894,
      "7% scenario": 67690.42992625396,
      "10% scenario": 74753.67549770106,
      "12% scenario": 79921.5857205131
    },
    {
      "date": "2034-12-31",
      "4% scenario": 76051.6055273249,
      "7% scenario": 84807.26338031686,
      "10% scenario": 94766.44622612376,
      "12% scenario": 102154.40892705365
    },
    {
      "date": "2035-12-31",
      "4% scenario": 91310.8794699771,
      "7% scenario": 103121.42703088517,
      "10% scenario": 116779.05796002566,
      "12% scenario": 127053.23945967031
    },
    {
      "date": "2036-12-31",
      "4% scenario": 107190.40713934903,
      "7% scenario": 122737.31197945993,
      "10% scenario": 141025.15843764922,
      "12% scenario": 154982.26653189817
    },
    {
      "date": "2037-12-31",
      "4% scenario": 123694.36379644937,
      "7% scenario": 143704.6995843628,
      "10% scenario": 167660.32198092568,
      "12% scenario": 186215.85059927937
    },
    {
      "date": "2038-12-31",
      "4% scenario": 140858.0179533778,
      "7% scenario": 166138.76537998128,
      "10% scenario": 196957.09060449412,
      "12% scenario": 221194.75136214693
    },
    {
      "date": "2039-12-31",
      "4% scenario": 158707.73909233318,
      "7% scenario": 190142.10416523155,
      "10% scenario": 229181.4338261284,
      "12% scenario": 260368.0814525712
    },
    {
      "date": "2040-12-31",
      "4% scenario": 177288.78631644926,
      "7% scenario": 215862.37342930786,
      "10% scenario": 264691.9722044284,
      "12% scenario": 304329.6398150597
    },
    {
      "date": "2041-12-31",
      "4% scenario": 196594.72109588308,
      "7% scenario": 243343.90095527587,
      "10% scenario": 303684.9430970149,
      "12% scenario": 353471.93424298655
    },
    {
      "date": "2042-12-31",
      "4% scenario": 223741.8942827421,
      "7% scenario": 279868.3594499685,
      "10% scenario": 353745.1425621685,
      "12% scenario": 415710.7125090876
    },
    {
      "date": "2043-12-31",
      "4% scenario": 257123.98944937153,
      "7% scenario": 324208.9919221337,
      "10% scenario": 414179.80757248786,
      "12% scenario": 490858.2355626428
    },
    {
      "date": "2044-12-31",
      "4% scenario": 291869.3743251447,
      "7% scenario": 371715.92888794886,
      "10% scenario": 480773.0656758304,
      "12% scenario": 575188.212935347
    },
    {
      "date": "2045-12-31",
      "4% scenario": 327974.6666733559,
      "7% scenario": 422481.340140539,
      "10% scenario": 553901.4077851817,
      "12% scenario": 669459.181559938
    },
    {
      "date": "2046-12-31",
      "4% scenario": 365523.1627082681,
      "7% scenario": 476797.8147363506,
      "10% scenario": 634337.336594924,
      "12% scenario": 775034.4767045865
    },
    {
      "date": "2047-12-31",
      "4% scenario": 404572.5502852016,
      "7% scenario": 534913.7511529376,
      "10% scenario": 722811.0864005891,
      "12% scenario": 893269.635497388
    },
    {
      "date": "2048-12-31",
      "4% scenario": 445228.2279053083,
      "7% scenario": 597201.345656781,
      "10% scenario": 820333.9209277157,
      "12% scenario": 1025993.8746384463
    },
    {
      "date": "2049-12-31",
      "4% scenario": 487463.5928406774,
      "7% scenario": 663739.5631993609,
      "10% scenario": 927393.9825077679,
      "12% scenario": 1174322.3592866212
    },
    {
      "date": "2050-12-31",
      "4% scenario": 531387.1932235272,
      "7% scenario": 734932.1589772133,
      "10% scenario": 1045152.36787828,
      "12% scenario": 1340437.376174278
    },
    {
      "date": "2051-12-31",
      "4% scenario": 577066.5113386781,
      "7% scenario": 811104.7088406862,
      "10% scenario": 1174678.141732813,
      "12% scenario": 1526471.763979412
    },
    {
      "date": "2052-12-31",
      "4% scenario": 624636.3955178492,
      "7% scenario": 892766.7302705531,
      "10% scenario": 1317484.9691019985,
      "12% scenario": 1735345.3109258849
    },
    {
      "date": "2053-12-31",
      "4% scenario": 674043.0783427273,
      "7% scenario": 979979.8793645541,
      "10% scenario": 1474224.461159105,
      "12% scenario": 1968734.3435906796
    },
    {
      "date": "2054-12-31",
      "4% scenario": 725424.6491179039,
      "7% scenario": 1073293.6274521037,
      "10% scenario": 1646626.6551802412,
      "12% scenario": 2230109.7846899726
    },
    {
      "date": "2055-12-31",
      "4% scenario": 778860.0482253939,
      "7% scenario": 1173134.7141758667,
      "10% scenario": 1836256.6974447216,
      "12% scenario": 2522827.5719390824
    },
    {
      "date": "2056-12-31",
      "4% scenario": 834518.5761332952,
      "7% scenario": 1280192.6571164015,
      "10% scenario": 2045363.8187339688,
      "12% scenario": 2851523.528967975
    },
    {
      "date": "2057-12-31",
      "4% scenario": 892314.6865776953,
      "7% scenario": 1394506.4239950292,
      "10% scenario": 2274838.96495253,
      "12% scenario": 3218756.9807091323
    },
    {
      "date": "2058-12-31",
      "4% scenario": 952421.0278565631,
      "7% scenario": 1516816.4902667312,
      "10% scenario": 2527245.1592190466,
      "12% scenario": 3630026.543547248
    },
    {
      "date": "2059-12-31",
      "4% scenario": 1014929.9447049944,
      "7% scenario": 1647682.2006694984,
      "10% scenario": 2804873.86086253,
      "12% scenario": 4090612.72521207
    },
    {
      "date": "2060-12-31",
      "4% scenario": 1080051.04171774,
      "7% scenario": 1788029.0161964905,
      "10% scenario": 3111051.242480139,
      "12% scenario": 4607851.5642675115
    },
    {
      "date": "2061-12-31",
      "4% scenario": 1147661.5958763384,
      "7% scenario": 1937866.1647357414,
      "10% scenario": 3447018.6599564855,
      "12% scenario": 5185691.800653276
    },
    {
      "date": "2062-12-31",
      "4% scenario": 1217974.6846129845,
      "7% scenario": 2098184.4891879205,
      "10% scenario": 3816558.7109822617,
      "12% scenario": 5832822.665997621
    },
    {
      "date": "2063-12-31",
      "4% scenario": 1291098.3338599687,
      "7% scenario": 2269717.1525208773,
      "10% scenario": 4223026.249822539,
      "12% scenario": 6557553.016207676
    },
    {
      "date": "2064-08-24",
      "4% scenario": 1338552.5057198256,
      "7% scenario": 2385885.116646028,
      "10% scenario": 4506870.3873017,
      "12% scenario": 7072453.362486132
    }
  ],
  "required_annual_return": 0.10468483363148375,
  "limitations": "Constant net nominal return scenarios, monthly end-of-month deposits and actual-days/365.25 compounding. Future contribution raises are personal estimates. No historical portfolio backtest, taxes, stochastic returns, unemployment, withdrawal or sequence-of-returns sustainability model. A path missing the target does not prove all feasible portfolios fail."
}

{
  "status": "UNAVAILABLE",
  "message": "No cash-flow-adjusted monthly account returns supplied; the personal calendar-year loss trigger cannot be evaluated."
}

No retirement withdrawal sustainability, tax, performance guarantee, ETF look-through, actual-trade or risk-probability claim is made.

## Exact replay inputs

```json
{
  "schema_version": 1,
  "name": "Personal investor research lab \u2014 reproducible demonstration",
  "decision_date": "2026-12-10",
  "selected": [
    "COHR",
    "MSFT",
    "AAPL",
    "NVDA"
  ],
  "companies": {
    "MSFT": {
      "ticker": "MSFT",
      "name": "Microsoft \u2014 synthetic example",
      "currency": "USD",
      "units": "millions",
      "engine": "signed_fcff",
      "reference_price": 160,
      "inputs": {
        "fcff_million": [
          80000,
          88000,
          96000,
          104000,
          112000
        ],
        "wacc": 0.09,
        "terminal_growth": 0.025,
        "shares_million": 7400,
        "net_claims_million": -40000,
        "terminal_policy": "last_fcff_grows"
      },
      "provenance": {
        "source": "Original synthetic software fixture authored with Codex; no company estimates or market quotes",
        "source_url": "cases/reference.json",
        "observed_on": "2026-12-10",
        "available_on": "2026-12-10",
        "price_as_of": "2026-12-10",
        "financial_as_of": "2026-12-10",
        "assumptions_as_of": "2026-12-10",
        "data_type": "synthetic",
        "verified": true,
        "terms": "Original demo data; redistribution permitted by project author.",
        "limitations": "Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence."
      }
    },
    "AAPL": {
      "ticker": "AAPL",
      "name": "Apple \u2014 synthetic example",
      "currency": "USD",
      "units": "millions",
      "engine": "signed_fcff",
      "reference_price": 220,
      "inputs": {
        "fcff_million": [
          90000,
          92000,
          94000,
          96000,
          98000
        ],
        "wacc": 0.095,
        "terminal_growth": 0.02,
        "shares_million": 15000,
        "net_claims_million": 20000,
        "terminal_policy": "last_fcff_grows"
      },
      "provenance": {
        "source": "Original synthetic software fixture authored with Codex; no company estimates or market quotes",
        "source_url": "cases/reference.json",
        "observed_on": "2026-12-10",
        "available_on": "2026-12-10",
        "price_as_of": "2026-12-10",
        "financial_as_of": "2026-12-10",
        "assumptions_as_of": "2026-12-10",
        "data_type": "synthetic",
        "verified": true,
        "terms": "Original demo data; redistribution permitted by project author.",
        "limitations": "Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence."
      }
    },
    "NVDA": {
      "ticker": "NVDA",
      "name": "NVIDIA \u2014 synthetic example",
      "currency": "USD",
      "units": "millions",
      "engine": "signed_fcff",
      "reference_price": 100,
      "inputs": {
        "fcff_million": [
          45000,
          55000,
          63000,
          70000,
          76000
        ],
        "wacc": 0.12,
        "terminal_growth": 0.03,
        "shares_million": 24000,
        "net_claims_million": -20000,
        "terminal_policy": "last_fcff_grows"
      },
      "provenance": {
        "source": "Original synthetic software fixture authored with Codex; no company estimates or market quotes",
        "source_url": "cases/reference.json",
        "observed_on": "2026-12-10",
        "available_on": "2026-12-10",
        "price_as_of": "2026-12-10",
        "financial_as_of": "2026-12-10",
        "assumptions_as_of": "2026-12-10",
        "data_type": "synthetic",
        "verified": true,
        "terms": "Original demo data; redistribution permitted by project author.",
        "limitations": "Every price, FCFF, discount rate, share count and net-claims input is synthetic. Not actual company financials or investment evidence."
      }
    },
    "COHR": {
      "ticker": "COHR",
      "name": "Coherent \u2014 inherited dated model",
      "engine": "cohr_project1",
      "currency": "USD",
      "units": "millions",
      "reference_price": 271.17,
      "controls": {},
      "provenance": {
        "source": "Project 1 frozen research/model; FY2026 SEC 10-K; inherited market reference",
        "source_url": "https://www.sec.gov/Archives/edgar/data/820318/000082031826000020/iivi-20260630.htm",
        "observed_on": "2026-12-10",
        "available_on": "2026-09-15",
        "price_as_of": "2026-09-15",
        "financial_as_of": "2026-06-30",
        "assumptions_as_of": "2026-09-15",
        "data_type": "historical",
        "verified": false,
        "terms": "Selected factual filing inputs retained; no raw vendor price series redistributed. Inherited single price has not been reverified for this capstone.",
        "limitations": "Historical facts plus judgment forecasts, not current data. Revenue, cash capex and shares rechecked against filing on Dec 10; remaining inputs and market price inherited, not fully independently audited."
      }
    }
  },
  "intended_user": "A student building a personal long-term brokerage account; target $5 million by August 2064. No guarantee or recommendation of a path.",
  "strategy": {
    "owner": "Nicolas Cerioni",
    "recorded_on": "2026-12-10",
    "rules": "Long-only individual stocks and ETFs; diversified growth; no borrowing/options. No additional money at or above thirty percent; existing overweight can dilute through diversified contributions.",
    "themes": [
      "nuclear energy",
      "space",
      "defense",
      "AI infrastructure",
      "technology",
      "healthcare",
      "robotics"
    ]
  },
  "portfolio": {
    "provenance": {
      "allocation": "Nicolas Cerioni user-reported holdings weights, supplied 2026-12-10; not broker-verified",
      "shocks": "Codex-authored hypothetical simultaneous losses on 2026-12-10; not historical returns or forecasts",
      "capital": "User-authorized publication of personal planning amounts; no account identifiers"
    },
    "weights": {
      "VOO": 0.5,
      "QQQ": 0.3,
      "SCHD": 0.2
    },
    "asset_types": {
      "VOO": "equity ETF",
      "QQQ": "equity ETF",
      "SCHD": "equity ETF",
      "BONDS": "bond",
      "CASH": "cash",
      "COHR": "stock",
      "MSFT": "stock",
      "AAPL": "stock",
      "NVDA": "stock"
    },
    "shocks": {
      "VOO": -0.3,
      "QQQ": -0.4,
      "SCHD": -0.3,
      "BONDS": -0.1,
      "CASH": 0.0,
      "COHR": -0.55,
      "MSFT": -0.4,
      "AAPL": -0.35,
      "NVDA": -0.6
    },
    "turnover_used": 0,
    "classification": "User-reported starting allocation; not independently verified brokerage holdings"
  },
  "proposal": {
    "ticker": "MSFT",
    "source": "QQQ",
    "amount": 0.04
  },
  "policy": {
    "owner": "Codex-authored demonstration; analyst adoption pending",
    "classification": "research preset",
    "confirmed_by_analyst": false,
    "max_direct_stock_weight": 0.3,
    "min_cash_weight": 0.0,
    "max_equity_weight": 1.0,
    "turnover_budget": 0.15,
    "max_scenario_loss": 0.4,
    "concentration_target": {
      "weight": 0.3,
      "owner": "Nicolas Cerioni",
      "classification": "analyst long-term target",
      "confirmed": true,
      "rule": "No additions when at or above target; existing overweight positions may remain while new money diversifies; additions below target must not cross it."
    },
    "minimum_margin_of_safety": 0.15,
    "max_data_age_days": 30
  },
  "goal": {
    "provenance": "Nicolas Cerioni supplied nominal target, starting balance and contribution estimates on 2026-12-10. June 2027 month-end start is the explicit implementation assumption after May graduation. Future pay raises are estimates, not guaranteed.",
    "target": 5000000,
    "target_date": "2064-08-24",
    "start_date": "2026-12-10",
    "starting_balance": 5000,
    "contribution_start": "2027-06-01",
    "phases": [
      {
        "months": 60,
        "monthly_amount": 500
      },
      {
        "months": 120,
        "monthly_amount": 1000
      },
      {
        "months": null,
        "monthly_amount": 2000
      }
    ],
    "funding_confirmed": true,
    "target_basis": "nominal dollars \u2014 analyst supplied target",
    "inflation": 0.025
  },
  "monitoring": {
    "rule_owner": "Nicolas Cerioni; instruction supplied Dec 10, 2026",
    "loss_review_threshold": -0.2,
    "year": 2026,
    "monthly_returns": [],
    "cash_flow_adjusted_confirmed": false
  }
}
```
