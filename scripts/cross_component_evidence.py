"""Execute disclosed synthetic shared-input failures, separate from the locked run."""
from copy import deepcopy
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.storage import read_case
from lab.workflow import run_case

case=read_case()
baseline=run_case(case)
checks=[]
for name in ('stale reference price','invalid WACC-growth pairing','ticker contradiction'):
 changed=deepcopy(case)
 c=changed['companies']['MSFT']
 if name=='stale reference price':c['provenance']['price_as_of']='2020-01-01'
 elif name=='invalid WACC-growth pairing':c['inputs']['terminal_growth']=c['inputs']['wacc']
 else:c['ticker']='NVDA'
 after=run_case(changed)
 checks.append({'test':name,'fixture_type':'AI-authored synthetic failure fixture; not a human locked experiment',
  'expected':'Investment decision BLOCKED; no admitted shared valuation. Portfolio diagnostics may remain visible but are not executable.',
  'actual_signal':after['investment']['signal'],'shared_input_admissible':after['companies']['MSFT']['admissible'],
  'errors':after['companies']['MSFT']['errors']+after['investment']['errors'],
  'baseline_signal':baseline['investment']['signal'],
  'passed':after['investment']['signal']=='BLOCKED' and not after['investment']['eligible']})
record={'executed_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks}
Path('outputs/cross-component-tests.json').write_text(json.dumps(record,indent=2)+'\n')
for row in checks:print(row['test'],row['passed'],row['actual_signal'])
