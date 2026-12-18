"""Optional local voice tools. For new takes only, never run on playback.
The locked dry solos and amplitude/phoneme marks suffice for the film.
"""
import sys,hashlib,tempfile,subprocess as sp,tarfile,shutil,json,os
from pathlib import Path
from production import ROOT,WORK,sha,demand,save
HOME=WORK/'voice'
MANIFEST=json.loads((ROOT/'assets/actors/models.json').read_text())

def member(root,name):
    p=root/name
    demand(p.resolve().is_relative_to(root.resolve()),name)
    demand(not p.is_symlink(),name)
    return p

def fetch(url,path):
    path.parent.mkdir(exist_ok=True,parents=True)
    sp.run(['curl','-fsSL','--retry','3','--retry-all-errors','--proto','=https','--proto-redir','=https',
           '--connect-timeout','25','-o',str(path),url],check=True)

def matches(p,info):
    if not p.is_file() or p.stat().st_size!=info['size']:return False
    if 'lfs' in info:return sha(p)==info['lfs']['oid']
    return hashlib.sha1(b'blob %d\0'%info['size']+p.read_bytes()).hexdigest()==info['oid']

def files():
    return [x for x in MANIFEST['tree'] if x['type']=='file' and x['path']!='.gitattributes']

def voices(check=False):
    target=HOME/'ensemble'
    for rec in files():
        p=member(target,rec['path'])
        if matches(p,rec):continue
        demand(not check and not p.exists(),('Missing or modified checkpoint',p))
        print('Download',rec['path'],flush=True)
        with tempfile.TemporaryDirectory(dir=HOME) as folder:
            q=Path(folder)/p.name
            fetch('/'.join((MANIFEST['source'],'resolve',MANIFEST['revision'],rec['path'])),q)
            demand(matches(q,rec),('File validation failed',p))
            p.parent.mkdir(exist_ok=True,parents=True)
            q.replace(p)
    if not check:save(HOME/'tree.json',MANIFEST['tree'])
    print('Verified',MANIFEST['model'],MANIFEST['revision'])

def recognizer(check=False):
    spec=MANIFEST['alignment']
    dest=HOME/'asr'
    def ok(name):
        p=member(dest,name)
        return p.is_file() and p.stat().st_size==spec['files'][name]['bytes'] and sha(p)==spec['files'][name]['sha256']
    if not all(ok(k) for k in spec['files']):
        demand(not check,'Missing or modified alignment files')
        with tempfile.TemporaryDirectory(dir=HOME) as folder:
            tmp=Path(folder)
            archive=tmp/'model.tar.bz2'
            fetch(spec['url'],archive)
            with tarfile.open(archive,'r:bz2') as data:
                for i in data:
                    name=Path(i.name).name
                    if not i.isfile() or name not in spec['files'] or ok(name):continue
                    p=member(dest,name)
                    demand(not p.exists() and i.size==spec['files'][name]['bytes'],name)
                    q=member(tmp,name)
                    with data.extractfile(i) as r, q.open('wb') as w:shutil.copyfileobj(r,w)
                    demand(sha(q)==spec['files'][name]['sha256'],name)
                    p.parent.mkdir(exist_ok=True,parents=True)
                    q.replace(p)
    demand(all(ok(k) for k in spec['files']),'Alignment files incomplete')
    print('Verified alignment assets')
if __name__=='__main__':
    HOME.mkdir(exist_ok=True,parents=True)
    check='--check' in sys.argv
    if 'alignment' in sys.argv:recognizer(check)
    if 'speech' in sys.argv:voices(check)
    if not set(sys.argv[1:])&{'alignment','speech'}:raise SystemExit('Choose alignment or speech')

