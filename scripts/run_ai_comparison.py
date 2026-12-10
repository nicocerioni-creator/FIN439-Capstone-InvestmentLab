"""Genuine same-prompt independent model-family calls via Purdue.

No model output is synthesized here. Failed calls remain failed and are not filled.
Run after setting the local Purdue key; excludes the key from every artifact.
"""
from datetime import datetime, timezone
import json
import argparse
from pathlib import Path
import sys
from dotenv import load_dotenv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.assistant import AIError,call_purdue,make_record,evidence_packet,build_prompt,list_models
from lab.storage import read_case,digest,write_case,ROOT
from lab.workflow import run_case

load_dotenv(ROOT/'.env',override=True)
# Different model developers and weights; same hosting/access route, disclosed.
models=[('qwen3:8b','Alibaba Qwen','qwen3-8b'),('gpt-oss:120b','OpenAI','gpt-oss')]
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='local/ai-comparison-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
parser.add_argument('--library',action='store_true',help='Use the current ten-company engineering example instead of the archived synthetic reference')
args=parser.parse_args()
if args.library:
    from reproduce_library import replay
    from lab.library_analysis import packet as library_packet
    case,result,_=replay()
    packet=library_packet(case,result)
else:
    case=read_case()
    result=run_case(case)
    packet=evidence_packet(case,result)
prompt=build_prompt(packet)
output=Path(args.output)
output.mkdir(parents=True,exist_ok=False)
(output/'exact-same-task-prompt.txt').write_text(prompt)
(output/'exact-evidence-packet.json').write_text(json.dumps(packet,indent=2)+'\n')
available=list_models()
summary=[]
for model,developer,slug in models:
    started=datetime.now(timezone.utc).isoformat()
    if model not in available:
        summary.append({'model':model,'status':'unavailable in account model listing','started_utc':started})
        continue
    try:
        raw=call_purdue(prompt,model)
        record=make_record(packet,prompt,raw,model,'Purdue live API')
        record.update({'model_developer':developer,'hosting_provider':'Purdue GenAI Studio','request_started_utc':started,
            'independence_boundary':'Fresh request with identical prompt and no access to the other response; different documented model developers/families. Same Purdue host; exact backend build not independently established.'})
        (output/(slug+'-genuine-record.json')).write_text(json.dumps(record,indent=2)+'\n')
        (output/(slug+'-raw-response.txt')).write_text(raw+'\n')
        summary.append({'model':model,'developer':developer,'status':'genuine API response','guard_accepted':record['validation']['accepted'],
                        'guard_errors':record['validation']['errors'],'raw_characters':len(raw),'recorded_at_utc':record['recorded_at_utc']})
        # The app restores the real evidence locally; no synthetic assistant response.
        if record['validation']['accepted'] and not args.library:
            write_case(record,ROOT/'local/ai-record-latest.json')
    except AIError as exc:
        summary.append({'model':model,'status':'API failure','error':str(exc),'started_utc':started})
    (output/'comparison-run-status.json').write_text(json.dumps({'same_prompt_hash':digest(prompt),'same_case_hash':result['case_hash'],'runs':summary},indent=2)+'\n')
    print(json.dumps(summary[-1]),flush=True)
