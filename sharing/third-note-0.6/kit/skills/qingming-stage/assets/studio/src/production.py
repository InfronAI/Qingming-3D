"""File helpers for the portable set, independent of the original archive."""
from pathlib import Path
import hashlib,json
from plan import ROOT
WORK=ROOT/'work'
REVIEW=ROOT/'review'
def demand(ok,msg):
    if not ok:raise ValueError(str(msg))
def save(file,data):
    file=Path(file)
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
