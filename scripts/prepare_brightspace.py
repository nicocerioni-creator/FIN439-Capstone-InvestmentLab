"""Prepare exact current attachments without inventing missing personal evidence.

Output is local and explicitly incomplete until recordings/transcripts/review exist.
"""
from datetime import datetime,timezone
import hashlib,json,shutil,subprocess
from pathlib import Path

root=Path(__file__).resolve().parents[1]
out=root/'local/brightspace-attachments'
out.mkdir(parents=True,exist_ok=True)
paths=['docs/decision-memo.md','docs/validation-and-ai-use.md','docs/launch-post.md','docs/submission-manifest.md',
       'docs/transcript-video-1.txt','docs/transcript-video-2.txt','docs/transcript-video-3.txt']
files=[]
for name in paths:
 src=root/name
 if src.exists():
  shutil.copy2(src,out/src.name)
  files.append({'source':name,'copied':True,'sha256':hashlib.sha256(src.read_bytes()).hexdigest()})
 else:files.append({'source':name,'copied':False,'status':'Missing actual transcript; no placeholder generated.'})
record={'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'status':'DRAFT / INCOMPLETE — verify personal evidence and final adoption before submission',
 'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),
 'files':files,'boundary':'No Brightspace upload/receipt or actual video accessibility is established by preparing attachments.'}
(out/'PACKAGE-STATUS.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
