"""Fetch keyless dated quotes and bounded historical statistics for the bundle."""
import sys,json,concurrent.futures,math
from pathlib import Path
from datetime import datetime,timezone
from statistics import stdev
import requests
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.market_data import fetch_prices
from zoneinfo import ZoneInfo

def history_stats(ticker):
    url='https://query1.finance.yahoo.com/v8/finance/chart/'+ticker
    start=int(datetime(2021,10,29,tzinfo=timezone.utc).timestamp());end=int(datetime(2026,10,31,tzinfo=timezone.utc).timestamp())
    r=requests.get(url,params={'period1':start,'period2':end,'interval':'1d','events':'div,splits'},headers={'User-Agent':'Mozilla/5.0'},timeout=25);r.raise_for_status()
    data=r.json()['chart']['result'][0]
    vals=data['indicators']['adjclose'][0]['adjclose'];points=[(datetime.fromtimestamp(t,ZoneInfo('America/New_York')).date().isoformat(),v) for t,v in zip(data['timestamp'],vals) if v and v>0]
    points=[p for p in points if p[0]<='2026-10-30'];a,b=points[0],points[-1]
    years=(datetime.fromisoformat(b[0])-datetime.fromisoformat(a[0])).days/365.25
    returns=[math.log(y[1]/x[1]) for x,y in zip(points,points[1:])]
    peak=points[0][1];dd=0
    for _,v in points:peak=max(peak,v);dd=min(dd,v/peak-1)
    return {'start_date':a[0],'end_date':b[0],'start_adjusted_close':a[1],'end_adjusted_close':b[1],
       'annualized_return':(b[1]/a[1])**(1/years)-1,'annualized_volatility':stdev(returns)*math.sqrt(252),
       'maximum_drawdown':dd,'observations':len(points),'source':'Yahoo Finance chart API; adjusted closes (vendor dividend/split adjustments)',
       'source_url':r.url,'retrieved_at_utc':datetime.now(timezone.utc).isoformat(),
       'limitation':'Retrospectively retrieved adjusted series ending at the cutoff. Historical performance is not a forecast; vendor adjustment revisions can occur.'}

def run(t):
    p=ROOT/'cases/universe'/f'{t}.json'
    data=json.loads(p.read_text()) if p.exists() else {'ticker':t}
    data['prices']=fetch_prices(t);data['historical_performance']=history_stats(t)
    if not p.exists():p=ROOT/'cases'/f'{t}-market.json'
    p.write_text(json.dumps(data,indent=2)+'\n')
    return t,data['prices']['historical']['price'],data['prices']['comparison']['price']
if __name__=='__main__':
    tickers=['AAPL','NVDA','MSFT','GOOGL','AMZN','AVGO','META','LLY','TSLA','MU','VOO','QQQ','SCHD']
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for v in ex.map(run,tickers):print(v,flush=True)
    manifest={'schema_version':1,'financial_cutoff':'2026-10-30','comparison_date':'2026-12-01',
       'selection_status':'Fixed ten-company teaching universe',
       'selection_note':'Ten selected large S&P 500 operating companies. Alphabet is represented once by GOOGL. Financial firms, insurers, REITs and funds are outside company valuation scope. This is a selected research basket, not an index replica.',
       'selection_sources':[{'title':'S&P 500 factsheet, October 30, 2026 (provider document hosted by TopForeignStocks)','url':'https://topforeignstocks.com/wp-content/uploads/2026/11/SP-500-Factsheet-Oct-31-2026.pdf'},
       {'title':'October 2026 portfolio holdings, Mirae Asset S&P 500 Top 50 ETF','url':'https://nsearchives.nseindia.com/corporate/MIRAEAMC_09112026160545_MonthlyPortfolio31102026.pdf'}],
       'companies':[{'ticker':t,'file':f'cases/universe/{t}.json'} for t in tickers[:10]]}
    (ROOT/'cases/sp500-universe.json').write_text(json.dumps(manifest,indent=2)+'\n')
