"""Fetch public academic benchmark context; retain derived statistics only.

Not a backtest of the user's ETFs, contributions or withdrawals. No raw vendor
history is saved. This optional network command is separate from offline replay.
"""
from datetime import datetime,timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import requests

URL='https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html'

class Rows(HTMLParser):
    def __init__(self):super().__init__();self.rows=[];self.row=[];self.parts=None
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row=[]
        if tag in ('td','th'):self.parts=[]
    def handle_data(self,text):
        if self.parts is not None:self.parts.append(text)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.parts is not None:
            self.row.append(' '.join(''.join(self.parts).split()));self.parts=None
        if tag=='tr' and self.row:self.rows.append(self.row)

r=requests.get(URL,timeout=30);r.raise_for_status()
parser=Rows();parser.feed(r.text)
values={}
for row in parser.rows:
    if len(row)>=9 and row[0].strip().isdigit():
        year=int(row[0])
        try:values[year]=float(row[8].replace('$','').replace(',','').replace(' ',''))
        except ValueError:continue
start,end=1987,2025
if start not in values or end not in values:raise SystemExit('Expected cumulative total-return rows unavailable; no benchmark figure invented.')
cagr=(values[end]/values[start])**(1/(end-start))-1
values[1927]=100.0  # Source header: value of $100 at the start of 1928.
windows=[{'first_return_year':y-37,'last_return_year':y,'cagr':(values[y]/values[y-38])**(1/38)-1} for y in sorted(values) if y-38 in values]
minimum=min(windows,key=lambda x:x['cagr']);maximum=max(windows,key=lambda x:x['cagr'])
output={'observed_at_utc':datetime.now(timezone.utc).isoformat(),'source_url':URL,'source_update_label':'January 5, 2026',
 'benchmark':'S&P 500 including dividends, nominal; academic historical compilation',
 'first_return_year':1988,'last_return_year':2025,'years':38,'derived_cagr':cagr,
 'formula':'(cumulative total-return value at end 2025 / value at end 1987)^(1/38) - 1',
 'overlapping_38_year_windows':{'count':len(windows),'minimum':minimum,'maximum':maximum,'interpretation':'Heavily overlapping US history; not independent samples or future probabilities.'},
 'raw_series_redistributed':False,'limitation':'One historical benchmark window, before individual taxes/ETF costs. Not the user portfolio, phased-deposit backtest, forecast or goal-success probability. Source heading ends 2024 while its rows include 2025; row years explicitly checked.'}
Path('outputs/historical-context.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output,indent=2))
