"""Reviewed numeric transcriptions from SEC 10-K tables, with per-field citations.

No synthetic historical financials. Derived mappings are identified separately.
"""
from build_company_library import finish, NAMES, CIKS
from pathlib import Path
import hashlib

FLOW = ['revenue','operating_income','pretax_income','income_tax','net_income','depreciation_amortization','operating_cash_flow','capex']
BALANCE = ['cash','short_term_investments','current_assets','current_liabilities','assets','liabilities','equity','common_equity','current_debt','noncurrent_debt','commercial_paper','shares']

def make(ticker, dates, flows, balances, filings, notes, derivations=None):
    history=[];sources=[];derivations=derivations or {}
    for i,end in enumerate(dates):
        row={'period_end':end}
        for field in FLOW+BALANCE:
            value=(flows if field in FLOW else balances)[field][i]
            row[field]=float(value)
            filing=filings[1] if i==0 and field in BALANCE else filings[0]
            deriv=derivations.get(field)
            sources.append({'field':field,'period_end':end,'value':float(value),
                'units':'million shares' if field=='shares' else 'USD million',
                'source_url':filing['source_url'],'sec_url':filing['sec_url'],'filed':filing['filed'],
                'locator':filing['locator']+('; '+deriv if deriv else '; '+field.replace('_',' ')),
                'classification':'derived mapping of SEC facts' if deriv else 'reported SEC fact',
                **({'derivation':deriv} if deriv else {})})
        history.append(row)
    c={'ticker':ticker,'name':NAMES[ticker],'cik':CIKS[ticker],'company_type':'ordinary','history':history,'sources':sources,'filings':filings,'source_notes':notes}
    finish(c)

def filing(cik, accession, doc, filed, locator, copy=None):
    sec=f'https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{doc}'
    return {'form':'10-K','filed':filed,'source_url':copy or sec,'sec_url':sec,'locator':locator,'provider':'SEC filing' if not copy else 'Issuer annual-report copy of SEC filing'}

if __name__=='__main__':
 make('MSFT',['2024-06-30','2025-06-30','2026-06-30'],{
 'revenue':[245122,281724,331839],'operating_income':[109433,128528,155237],
 'pretax_income':[107787,123627,165934],'income_tax':[19651,21795,32185],'net_income':[88136,101832,133749],
 'depreciation_amortization':[15200+4800,22000+6000,34300+4700],
 'operating_cash_flow':[118548,136162,182935],'capex':[44477,64551,115948]},
 dict(zip(BALANCE,[[18315,30242,20935],[57228,64323,55908],[159734,191131,207710],[125286,141218,168825],
 [512163,619003,758376],[243686,275524,315989],[268477,343479,442387],[268477,343479,442387],
 [2249,2999,9227],[42688,40152,31067],[6693,0,0],[7434,7434,7427]])),[
 filing(789019,'000119312526323660','msft-20260630.htm','2026-07-29','Financial statements; Notes 6, 9 and 10', 'https://www.microsoft.com/investor/reports/ar26/index.html'),
 filing(789019,'000095017025100235','msft-20250630.htm','2025-07-30','Financial statements and debt note','https://www.microsoft.com/investor/reports/ar25/index.html'),
 filing(789019,'000095017024087843','msft-20240630.htm','2024-07-30','Financial statements','https://www.microsoft.com/investor/reports/ar24/index.html')],
 ['Depreciation and intangible amortization are summed from Notes 6 and 9, reported to one decimal billion; the mixed cash-flow line containing other items is not treated as pure D&A.'],
 {'depreciation_amortization':'Note 6 depreciation plus Note 9 intangible amortization; (15.2+4.8), (22.0+6.0), (34.3+4.7) billion for FY2024, FY2025, FY2026 respectively',
 'commercial_paper':'Short-term debt balance; FY2026 residual of total current liabilities less all separately listed components is zero (168825-42416-9227-14945-2534-72965-26738).'} )
 make('AVGO',['2023-10-29','2024-11-03','2025-11-02'],{
 'revenue':[35819,51574,63887],'operating_income':[16207,13463,25484],
 'pretax_income':[15097,9916,22729],'income_tax':[1015,3748,-397],'net_income':[14082,5895,23126],
 'depreciation_amortization':[1853+1394+502,6023+3244+593,6031+2031+574],
 'operating_cash_flow':[18085,19962,27537],'capex':[452,548,623]},
 dict(zip(BALANCE,[[14189,9348,16178],[0,0,0],[20847,19595,31573],[7405,16697,18514],
 [72861,165645,171092],[48873,97967,89800],[23988,67678,81292],[23988,67678,81292],
 [1608,1271,3152],[37621,66295,61984],[0,0,0],[4139,4686,4741]])),[
 filing(1730168,'000173016825000121','avgo-20251102.htm','2025-12-18','10-K pp. 47–50, debt note'),
 filing(1730168,'000173016824000139','avgo-20241103.htm','2024-12-20','10-K p. 51'),
 filing(1730168,'000173016823000096','avgo-20231029.htm','2023-12-15','10-K financial statements')],
 ['Share counts use the split-adjusted comparative figures. VMware acquisition materially reduces comparability across these years.',
 'No separately identified short-term investments are removed from operating current assets; any investments within other current assets remain operating in this aggregate model.',
 'Latest tax benefit seeds a zero forecast tax rate; review this before relying on the valuation.'],
 {'depreciation_amortization':'Income-statement acquisition-related amortization in cost of revenue plus operating expense, plus cash-flow depreciation; excludes amortization of operating right-of-use assets',
 'short_term_investments':'Residual after all current-asset balance-sheet line items; zero separately classified nonoperating investments; other current assets retained as operating',
 'commercial_paper':'Zero additional borrowing outside the combined current-debt line; do not double-count debt-note totals'})
 make('MU',['2024-08-29','2025-08-28','2026-09-03'],{
 'revenue':[25111,37378,133188],'operating_income':[1304,9770,99340],
 'pretax_income':[1240,9654,99671],'income_tax':[451,1124,14761],'net_income':[778,8539,84969],
 'depreciation_amortization':[7780,8352,9503], 'operating_cash_flow':[8507,17525,89675],'capex':[8386,15857,30712]},
 dict(zip(BALANCE,[[7041,9642,38364],[1065,665,5070],[24372,28841,91070],[9248,11454,27482],
 [69416,82798,195888],[24285,28633,57510],[45131,54165,138378],[45131,54165,138378],
 [431,560,491],[12966,14017,4688],[0,0,0],[1109,1122,1131]])),[
 filing(723125,'000072312526000023','mu-20260903.htm','2026-10-09','Consolidated operations, balance sheets and cash flows','https://d18rn0p25nwr6d.cloudfront.net/CIK-0000723125/2dd75f7b-a089-487e-8d0e-05743e645bc9.html'),
 filing(723125,'000072312525000028','mu-20250828.htm','2025-10-03','10-K p. 66'),
 filing(723125,'000072312524000027','mu-20240829.htm','2024-10-04','10-K financial statements')],
 ['Latest fiscal year has 53 weeks and unusually high reported revenue growth. Growth presets are capped at 20%; this is an analyst modeling convention, not a change to historical data.'],
 {'commercial_paper':'Zero additional borrowing outside the combined current-debt line; all short-term debt remains in current_debt'})
 make('TSLA',['2023-12-31','2024-12-31','2025-12-31'],{
 'revenue':[96773,97690,94827],'operating_income':[8891,7076,4355],
 'pretax_income':[9973,8990,5278],'income_tax':[-5001,1837,1423],'net_income':[14974,7153,3855],
 'depreciation_amortization':[4667,5368,6148], 'operating_cash_flow':[13256,14923,14747],'capex':[8899,11342,8527]},
 dict(zip(BALANCE,[[16398,16139,16513],[12696,20424,27546],[49616,58360,68642],[28748,28821,31714],
 [106618,122070,137806],[43009,48390,54941],[62634+733+242,72913+704+63,82137+670+58],[62634,72913,82137],
 [2373,2456,1640],[2857,5757,6736],[0,0,0],[3185,3216,3751]])),[
 filing(1318605,'000162828026003952','tsla-20251231.htm','2026-01-29','10-K pp. 49, 50, 53','https://ir.tesla.com/_flysystem/s3/sec/000162828026003952/tsla-20251231-gen.pdf'),
 filing(1318605,'000162828025003063','tsla-20241231.htm','2025-01-30','10-K p. 48','https://ir.tesla.com/_flysystem/s3/sec/000162828025003063/tsla-20241231-gen.pdf'),
 filing(1318605,'000162828024002390','tsla-20231231.htm','2024-01-29','10-K financial statements','https://ir.tesla.com/_flysystem/s3/sec/000162828024002390/tsla-20231231-gen.pdf')],
 ['Reported noncash charge includes depreciation, amortization and impairment; forecast use is an explicit approximation. Capex is reported net of sales, excluding finance leases.',
 'The normalized equity base includes redeemable and nonredeemable noncontrolling interests so the opening balance sheet balances. These amounts are deducted as other claims for common-share valuation.',
 'Common shares are actual year-end shares, not the annual weighted-average EPS denominator.'],
 {'equity':'Common equity plus noncontrolling interests plus redeemable noncontrolling interests (FY2025: 82137+670+58)',
 'commercial_paper':'Zero additional borrowing outside current debt and finance leases; combined debt classification prevents double counting'})
 make('LLY',['2023-12-31','2024-12-31','2025-12-31'],{
 'revenue':[34124,45043,65179],'operating_income':[6554-97,12680+219,25731+571],
 'pretax_income':[6554,12680,25731],'income_tax':[1314,2090,5091],'net_income':[5240,10590,20640],
 'depreciation_amortization':[1527,1767,1997], 'operating_cash_flow':[4240,8818,16813],'capex':[3448,5058,7841]},
 dict(zip(BALANCE,[[2818.6,3268,7268],[109.1,155,105],[25727,32740,55629],[27293.2,28376,35228],
 [64006.3,78715,112476],[27293.2+25849.4,78715-14272,112476-26535],[10863.7,14272,26535],[10771.9,14272-31,26535-22],
 [6904.5,5117,1635],[18320.8,28527,40868],[0,0,0],[949.781-.402-50,947.903-.365-50,944.8-50]])),[
 filing(59478,'000005947826000013','lly-20251231.htm','2026-02-12','10-K pp. 57, 59, 61; Notes 7 and 13'),
 filing(59478,'000005947825000067','lly-20241231.htm','2025-02-19','10-K pp. 60–61; Note 13'),
 filing(59478,'000005947824000065','lly-20231231.htm','2024-02-21','10-K financial statements')],
 ['Income-statement figures use the rounded comparative presentation in the latest filing. Fiscal 2023 balance sheet retains the earlier one-decimal-million precision.',
 'Operating income is calculated before the reported Other-net nonoperating line. Other equity is used as an approximate separate claim; its net presentation may combine minority interests and treasury items.',
 'Share denominator excludes the employee benefit trust shares. Latest annual issued shares are rounded to one decimal million.'],
 {'operating_income':'Income before tax plus Other-net expense (subtract when income): FY2023 6554-97, FY2024 12680+219, FY2025 25731+571',
 'liabilities':'Current plus noncurrent liabilities; equivalently total assets less total equity',
 'common_equity':'Latest presentations: total equity less other equity, treating net other equity as an approximate separate claim',
 'shares':'FY2023: (949781-402)/1000-50; FY2024: (947903-365)/1000-50, from the FY2024 equity statement; FY2025: rounded issued shares less 50 million employee benefit trust shares (Note 13); latest treasury-share detail is not separately disclosed',
 'commercial_paper':'Zero ADDITIONAL paper because current_debt already includes short-term borrowings and current maturities; not a claim that total commercial paper was zero'})
