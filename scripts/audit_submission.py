"""Technical source/evidence audit. Missing human evidence is reported honestly."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.storage import read_case,digest
from lab.workflow import run_case

REQUIRED=['README.md','requirements.txt','requirements.lock.txt','.env.example','streamlit_app.py',
 'lab/valuation.py','lab/portfolio.py','lab/assistant.py','tests/test_finance.py','tests/test_ai.py','tests/test_app.py',
 'legacy/project1/engine.py','legacy/project1/proforma.py','cases/reference.json','outputs/reference-report.md',
 'outputs/reference-result.json','docs/decision-memo.md','docs/validation-and-ai-use.md','docs/launch-post.md','docs/submission-manifest.md']


def audit():
    errors=[]
    for name in REQUIRED:
        if not Path(name).is_file() or Path(name).stat().st_size==0:errors.append('Missing/empty '+name)
    tracked=subprocess.check_output(['git','ls-files','--cached'],text=True).splitlines()
    if not tracked:errors.append('No tracked files; stage the intended source before audit.')
    for name in tracked:
        if name in ('.env','.streamlit/secrets.toml') or name.startswith(('originals/','.venv/','local/')) or name.endswith(('.mp4','.mov')):
            errors.append('Forbidden tracked file: '+name)
        p=Path(name)
        if not p.exists():continue
        if p.stat().st_size>3000000:errors.append('Unexpected large file: '+name)
        if p.suffix.lower() in ('.png','.jpg','.pdf'):continue
        text=p.read_text(errors='ignore')
        patterns=[r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9]{30,}',r'github_pat_[A-Za-z0-9_]{40,}',r'sk-[A-Za-z0-9_-]{30,}']
        if any(re.search(pattern,text) for pattern in patterns):errors.append('Possible credential pattern in '+name)
    reference=read_case()
    saved=json.loads(Path('outputs/reference-result.json').read_text())
    actual=run_case(reference)
    for key,value in actual.items():
        if saved.get(key)!=value:errors.append('Executed output mismatch: '+key)
    if digest(reference) not in Path('outputs/reference-report.md').read_text():errors.append('Report hash does not match reference.')
    count=len(Path('docs/launch-post.md').read_text().split())
    if not 700<=count<=950:errors.append('Launch post outside approximate 800-word bound: '+str(count))
    human={name:Path(name).is_file() for name in ['docs/transcript-video-1.txt','docs/transcript-video-2.txt','docs/transcript-video-3.txt']}
    result={'technical_audit_passed':not errors,'errors':errors,'tracked_files':len(tracked),'launch_words':count,
      'human_transcript_files_present':human,'human_evidence_boundary':'File presence does not verify genuine recording, AI challenge, independent providers, analyst adoption or AI-off authorship. See working checklist.'}
    print(json.dumps(result,indent=2))
    if errors:raise SystemExit(1)
    return result


if __name__=='__main__':audit()
