"""Independent file:// and macOS playback checks."""
import os,sys,subprocess as sp
from edit6 import *
TESTS=ROOT/'tests'
TEMP=WORK/'ui'

def native(draft=False):
    TEMP.mkdir(exist_ok=True,parents=True)
    tool=TEMP/'Playback6'
    swift=TESTS/'Playback.swift'
    if not tool.exists() or tool.stat().st_mtime<swift.stat().st_mtime:
        sp.run(['swiftc','-parse-as-library',str(swift),'-o',str(tool)],check=True)
    items=[]
    def add(file,w,seconds,chapters,points):
        items.append(dict(file=file.relative_to(ROOT).as_posix(),size=[w,w//2],
            seconds=seconds,chapters=chapters,silent=False,
            points=sorted({i for i in points|{1,seconds*FPS} if 0<i<=seconds*FPS})))
    for c,small,size in [(STORY,STORY_SHARE,1440),(LONG,SHARE,1280)]:
        chapters=[v['start']+1 for v in c.chapters()]
        points=set()
        for s in c.scenes:
            for cut in edits(s):
                f=c.t[s.slug]*FPS+cut
                points.update([f,f+1])
            if s.slug in NEW:
                for f in [*s.beats,*s.whistles]:points.add(c.t[s.slug]*FPS+f+1)
        if draft:
            add(WORK/'dailies'/c.movie.name,960,c.seconds,chapters,points)
        else:
            add(c.movie,2160,c.seconds,chapters,points)
            add(small,size,c.seconds,chapters,points)
    sample=NEW['pact']
    add(REVIEW/'First-Call.mp4',1440,17,[],{f+1 for f in edits(sample)+list(sample.beats)+list(sample.whistles)})
    add(REVIEW/'One-Minute.mp4',1440,60,[],{n+z for n in [352,704,1025,1133,1390] for z in (0,1)})
    plan=TEMP/'playback-plan.json'
    result=TEMP/'playback-result.json'
    save(plan,items)
    sp.run([str(tool),str(plan),str(result)],cwd=ROOT,check=True)
    rows=json.loads(result.read_text())
    for s,r in zip(items,rows,strict=True):
        demand(r['frames']==s['seconds']*FPS and r['file']==s['file'] and
               r['samples']==s['points'] and r['chapters']==s['chapters'],s['file'])
        r['sha256']=sha(ROOT/r['file'])
    save((TEMP if draft else REVIEW)/'native.json',rows)
    print('Native playback verified',sum(len(r['samples']) for r in rows),'positions')
def browsers(draft=False):
    names=['chromium','webkit']
    report={}
    for engine in names:
        run=sp.run(['node','tests/screen.cjs']+(['--draft'] if draft else []),env=dict(os.environ,BROWSER=engine),
            stdout=sp.PIPE,text=True,cwd=ROOT)
        print(run.stdout.strip(),flush=True)
        demand(run.returncode==0 and ' OK ' in run.stdout,engine)
        report[engine]=run.stdout.strip()
    files=[ROOT/('.preview.html' if draft else 'index.html'),TESTS/'screen.cjs',TESTS/'browser.cjs',*sorted((ROOT/'web').glob('*'))]
    files.extend(WORK/'dailies'/c.movie.name if draft else c.movie for c in (STORY,LONG))
    report['files']={str(f.relative_to(ROOT)):sha(f) for f in files if f.is_file()}
    save((TEMP if draft else REVIEW)/'browsers.json',report)
if __name__=='__main__':
    (browsers if '--web' in sys.argv else native)('--draft' in sys.argv)
