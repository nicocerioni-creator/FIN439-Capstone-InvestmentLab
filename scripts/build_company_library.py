"""Maintainer-only: normalize checked SEC report copies into the offline library.

Raw downloads stay ignored in local/source-downloads. Runtime needs no SEC API.
"""
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime, date, timezone
import hashlib
import json
import sys
from lxml import etree
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.sec_data import FIELDS
from lab.proforma import starting_assumptions, project
NS = {'x': 'http://www.xbrl.org/2003/instance'}
SOURCE = ROOT/'local/source-downloads'
DEST = ROOT/'cases/universe'
DEST.mkdir(exist_ok=True)
NAMES = {'AAPL':'Apple','NVDA':'NVIDIA','MSFT':'Microsoft','GOOGL':'Alphabet','AMZN':'Amazon','AVGO':'Broadcom','META':'Meta Platforms','LLY':'Eli Lilly','TSLA':'Tesla','MU':'Micron Technology'}
CIKS = dict(zip(NAMES, [320193,1045810,789019,1652044,1018724,1730168,1326801,59478,1318605,723125]))
SEC_ACCESSIONS = {
    'AAPL':['000032019325000079','000032019324000123','000032019323000106'],
    'NVDA':['000104581026000021','000104581025000023','000104581024000029'],
    'GOOGL':['000165204426000018','000165204425000014','000165204424000022'],
    'AMZN':['000101872426000004','000101872425000004','000101872424000008'],
    'META':['000162828026003942','000132680125000017','000132680124000012'],
}

def instance(ticker, index, metadata):
    path = SOURCE/ticker/f'{index}.zip'
    z = ZipFile(path)
    filename = next(n for n in z.namelist() if n.endswith('_htm.xml'))
    root = etree.fromstring(z.read(filename), parser=etree.XMLParser(resolve_entities=False, no_network=True))
    contexts = {c.get('id'): c for c in root.findall('x:context', NS)}
    units = {u.get('id'): ' '.join(u.itertext()).strip() for u in root.findall('x:unit', NS)}
    filing_date = datetime.strptime(metadata['FilingDate'], '%m/%d/%Y %H:%M:%S').date().isoformat()
    source_url = next(d['Url'] for d in metadata['DocumentList'] if d['DocumentType']=='XBRL')
    filing = {'form':'10-K','filed':filing_date,'report_file':filename,
              'source_url':metadata['company_host']+metadata['LinkToDetailPage'],
              'sec_url':f'https://www.sec.gov/Archives/edgar/data/{CIKS[ticker]}/{SEC_ACCESSIONS[ticker][index]}/{filename.replace("_htm.xml", ".htm")}',
              'download_url':source_url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
              'provider':'Company investor-relations copy of SEC XBRL filing'}
    facts = []
    for e in root:
        if not e.get('unitRef') or e.text is None: continue
        context = contexts.get(e.get('contextRef'))
        if context is None: continue
        period = {etree.QName(v).localname:v.text for v in context.find('x:period',NS)}
        end = period.get('instant', period.get('endDate'))
        start = period.get('startDate')
        if start and not 300 <= (date.fromisoformat(end)-date.fromisoformat(start)).days <= 400: continue
        try: raw = float(e.text)
        except ValueError: continue
        segment = context.find('.//x:segment',NS)
        facts.append({'tag':etree.QName(e).localname,'value':raw/1e6,'period_end':end,
                      'period_start':start, 'dimension':';'.join(x.text for x in segment) if segment is not None else '',
                      'context_id':e.get('contextRef'),'reported_value':raw,'reported_units':units[e.get('unitRef')],
                      'filed':filing_date,'source_url':source_url,'filing_url':filing['source_url'],
                      'sec_url':filing['sec_url'],'sha256':filing['sha256'],'source_file':filename,
                      'decimals':e.get('decimals'),'classification':'reported SEC fact'})
    return filing, facts


def derived(value, explanation, components):
    return {'value':value,'classification':'derived from SEC facts','derivation':explanation,'components':components,
            'source_url':components[0]['source_url'],'filed':max(c['filed'] for c in components)}


def from_xbrl(ticker):
    metadata = json.loads((SOURCE/ticker/'filings.json').read_text())
    filings, facts = [], []
    for i, m in enumerate(metadata):
        filing, fs = instance(ticker,i,m); filings.append(filing); facts.extend(fs)
    ends = sorted({f['period_end'] for f in facts if f['tag'] in FIELDS['revenue'] and not f['dimension']})[-3:]
    def lookup(tags, end, dimension=''):
        # Prefer latest filing, then tag precedence. Do not mix segment facts.
        for filed in sorted({f['filed'] for f in facts}, reverse=True):
            for tag in tags:
                got = [f for f in facts if f['filed']==filed and f['period_end']==end and f['tag']==tag and f['dimension']==dimension]
                if got:
                    # More precise numerical facts outrank rounded narrative versions.
                    got.sort(key=lambda f: int(f['decimals']) if f['decimals'] not in (None,'INF') else 100, reverse=True)
                    return got[0]
        return None
    history, ledger = [], []
    for end in ends:
        row = {'period_end':end}; sources = {}
        for field,tags in FIELDS.items():
            source = lookup(tags,end)
            if field=='capex' and source is None: source=lookup(['PaymentsToAcquireProductiveAssets'],end)
            if ticker=='NVDA' and field=='short_term_investments' and source is None:
                source=lookup(['MarketableSecuritiesAndEquitySecuritiesFVNI','AvailableForSaleSecuritiesDebtSecuritiesCurrent'],end)
            if field=='shares':
                # CommonStockMember is aggregate across classes; do not use a single class.
                source=source or lookup(['CommonStockSharesOutstanding'],end,'us-gaap:CommonStockMember')
            if field=='commercial_paper':
                if ticker=='AMZN':source=lookup(['ShortTermBorrowings'],end)
                if ticker=='NVDA' and source is None:
                    candidates=[f for f in facts if f['tag']=='CommercialPaper' and f['period_end']==end and f['value']==0]
                    source=candidates[0] if candidates else None
            sources[field]=source
        if sources['liabilities'] is None:
            a,e=sources['assets'],sources['equity'];sources['liabilities']=derived(a['value']-e['value'],'assets minus total equity',[a,e])
        if ticker=='META':
            total=lookup(['LongTermDebt'],end);long=sources['noncurrent_debt']
            sources['current_debt']=derived(total['value']-long['value'],'Total carrying amount of notes minus noncurrent notes',[total,long])
            sources['commercial_paper']=derived(0.,'No additional debt above total reported notes: total debt minus current and noncurrent notes',[total,sources['current_debt'],long])
        if ticker=='AMZN':
            d=lookup(['Depreciation'],end);am=lookup(['AmortizationOfIntangibleAssets'],end)
            sources['depreciation_amortization']=derived(d['value']+am['value'],'Property/equipment depreciation plus intangible amortization; excludes the cash-flow statement composite containing operating leases/content/other',[d,am])
        for field,source in sources.items():
            if source is None: raise ValueError(f'Missing {ticker} {end} {field}')
            row[field]=source['value'];ledger.append({'field':field,'period_end':end,'units':'million shares' if field=='shares' else 'USD million',**source})
        history.append(row)
    return {'ticker':ticker,'name':NAMES[ticker],'cik':CIKS[ticker],'company_type':'ordinary','history':history,'sources':ledger,'filings':filings}


def finish(company):
    previous_path=DEST/(company['ticker']+'.json')
    if previous_path.exists():
        previous=json.loads(previous_path.read_text())
        for key in ('prices','historical_performance'):
            if key in previous:company[key]=previous[key]
    company['financial_cutoff']='2026-10-30'
    company['units']='USD millions; shares in millions; prices in USD/share'
    company['assumptions']=starting_assumptions(company['history'])
    company['assumption_policy']='Editable teaching presets: growth uses annual revenue CAGR bounded to -10%..20%; operating margin, D&A/revenue and capex/revenue use the simple mean of three annual ratios; working-capital and tax ratios use latest annual facts, with tax bounded to 0%..100%; WACC 10%, terminal growth 2.5%, payout 0%. These are not SEC forecasts or analyst recommendations.'
    company['created_at_utc']=datetime.now(timezone.utc).isoformat()
    company['source_notes']=company.get('source_notes',[])+['Latest eligible filings are used for comparative periods, including restatements and split adjustments. Historical balance-sheet dates differ from valuation date.']
    try:
        r=project(company['history'],company['assumptions']);company['baseline_validation']={'computable':True,'checks':r['checks']}
    except ValueError as exc:company['baseline_validation']={'computable':False,'reason':str(exc)}
    (DEST/(company['ticker']+'.json')).write_text(json.dumps(company,indent=2,allow_nan=False)+'\n')
    print(company['ticker'],company['baseline_validation'])

if __name__=='__main__':
    for ticker in ['AAPL','NVDA','GOOGL','AMZN','META']:
        try:finish(from_xbrl(ticker))
        except Exception as exc:print(ticker,type(exc).__name__,str(exc))
