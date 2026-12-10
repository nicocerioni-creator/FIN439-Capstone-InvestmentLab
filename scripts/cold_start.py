"""Fresh anonymous remote clone + new virtual environment, on the same host.

Caches and installed host prerequisites are reused. Not a fresh OS/container.
No local .env/credential files are copied into the clone.
"""
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
remote='https://github.com/nicocerioni-creator/FIN439-Capstone-InvestmentLab.git'
output=ROOT/'outputs/library'
work=Path(tempfile.mkdtemp(prefix='fin439-capstone-cold-'))
clone=work/'repository'
env=os.environ.copy()
for key in ('GENAI_API_KEY','GENAI_MODEL','PYTHONPATH','VIRTUAL_ENV'):env.pop(key,None)
env['PYTHONNOUSERSITE']='1'
env['GIT_TERMINAL_PROMPT']='0'
commands=[]
log=[]
record={'started_at_utc':datetime.now(timezone.utc).isoformat(),'host':platform.platform(),'host_python':sys.version,
 'isolation':'New ordinary anonymous remote clone and new venv; same macOS host, preinstalled Python, network and download caches reused. No fresh OS/container or Windows/Linux claim.',
 'local_secrets_copied':False,'commands':commands}


def run(args,cwd=ROOT):
    r=subprocess.run(args,cwd=cwd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    commands.append({'argv':[str(x) for x in args],'exit_code':r.returncode})
    log.append('$ '+' '.join(str(x) for x in args)+'\n'+r.stdout)
    if r.returncode:raise RuntimeError('Cold command failed: '+str(args[0]))
    return r.stdout


try:
    run(['git','-c','credential.helper=','clone',remote,str(clone)])
    record['clone_commit']=run(['git','rev-parse','HEAD'],clone).strip()
    py_host=sys.executable
    run([py_host,'-m','venv',str(work/'venv')])
    py=str(work/'venv/bin/python')
    run([py,'-m','pip','install','-r','requirements.lock.txt'],clone)
    record['pytest_summary']=run([py,'-m','pytest','-q'],clone).strip().splitlines()[-1]
    run([py,'scripts/reproduce_library.py','--output-dir','cold-output'],clone)
    original=json.loads((clone/'outputs/library/result.json').read_text())
    replay=json.loads((clone/'cold-output/result.json').read_text())
    record['exact_result_match']=original==replay
    if not record['exact_result_match']:raise RuntimeError('Reproduced result differs from committed reference.')
    record['required_files_present']=all((clone/f).is_file() for f in ('README.md','legacy/project1/engine.py','tests/test_library.py','requirements.lock.txt','docs/decision-memo.md','outputs/library/report.md'))
    if not record['required_files_present']:raise RuntimeError('Required cold files missing.')
    server=subprocess.Popen([py,'-m','streamlit','run','streamlit_app.py','--server.address','127.0.0.1','--server.port','8503'],cwd=clone,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        for attempt in range(100):
            try:
                with urllib.request.urlopen('http://127.0.0.1:8503/_stcore/health',timeout=2) as r:
                    record['health_status']=r.status
                break
            except Exception:time.sleep(.2)
        else:raise RuntimeError('Cold server did not reach healthy status.')
        with urllib.request.urlopen('http://127.0.0.1:8503/',timeout=10) as r:record['http_root_status']=r.status
    finally:
        server.terminate()
        try:server.wait(timeout=10)
        except subprocess.TimeoutExpired:server.kill()
    record['passed']=True
except Exception as exc:
    record['passed']=False
    record['failure']=str(exc)
finally:
    record['completed_at_utc']=datetime.now(timezone.utc).isoformat()
    (output/'cold-start.json').write_text(json.dumps(record,indent=2)+'\n')
    (output/'cold-start-log.txt').write_text('\n\n'.join(log))
print(json.dumps(record,indent=2))
if not record['passed']:raise SystemExit(1)
