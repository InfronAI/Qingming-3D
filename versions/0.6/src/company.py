"""Prepare the dialogue scenes and expose the retakes serially."""
from __future__ import annotations
from pathlib import Path
import sys,json,os,shutil,subprocess as sp
from collections import OrderedDict
from ensemble import *
from libretto import LINES
from production import save

def run(*command):
    print('+',*(str(x) for x in command),flush=True)
    sp.run(command,cwd=ROOT,check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1',
        'VECLIB_MAXIMUM_THREADS':'1','OMP_NUM_THREADS':'1','STAGE':'world'})

def blender(name,source,*params):
    run(ROOT/'blend','-t','4',*([source] if source else []),'--python-exit-code','1',
        '-P','src/'+name+'.py','--',*params)

def selection(keys):
    if not keys:return CHANGED
    group={'banks':BANK,'lanes':LANES,'bridge':BOAT}
    shots={k for label in keys for k in group.get(label,[label])}
    demand(shots<=set(CHANGED),f'Unknown selection: {shots-set(CHANGED)}')
    return [k for k in CHANGED if k in shots]

def by_set(keys):
    paths=OrderedDict()
    for k in selection(keys):paths.setdefault(FILM[k].path,[]).append(k)
    return paths

def act(keys):
    STAGE.mkdir(exist_ok=True,parents=True)
    (ROOT/'scenes').mkdir(exist_ok=True,parents=True)
    for path,names in by_set(keys).items():
        name=names[0]
        if FILM[name].bridge:
            blender('build',None,STAGE/path.name)
        elif name in REBUILT:
            blender('tableau',None,name,'bake')
        else:
            demand(not (STAGE/path.name).exists(),'An unexpected set masks the parent film')
            demand((PARENT/'scenes'/path.name).is_file(),'Parent scene missing')
        blender('second_unit',None,name,'save')
    if not keys:verify_actors()

def verify_actors():
    # Validate every native file, voice cue and response. A J-cut or an
    # across-the-cut utterance can mark both adjacent camera set-ups.
    seen=set()
    people=set()
    sets=[]
    for path,names in by_set([]).items():
        d=json.loads((REVIEW/'acting'/(path.stem+'.json')).read_text())
        demand(path.is_file() and sha(path)==d['hash'],path)
        demand(d['version']=='0.5' and d['frames']==(d['end']-d['start'])*FPS,names)
        for item in d['actors']:
            people.add(item['person'])
            poses=item['frames']
            demand(len(poses)>=2 and all(b[0]>a[0] for a,b in zip(poses,poses[1:])),names)
            demand(all(1<=r[0]<=d['frames'] for r in poses),names)
            for key in item['beats']:
                line=next(l for l in LINES if l.key==key)
                demand(line.actor==item['person'],key)
                rec=json.loads((ROOT/'assets'/'actors'/'marks'/(key+'.json')).read_text())
                a=rec['first_sample']/48000.
                b=a+rec['samples']/48000.
                vals=[p[1] for p in poses if a-.085<=d['start']+(p[0]-1)/FPS<=b+.085]
                if vals and max(vals)>.125:seen.add(key)
        sets.append(dict(set=path.name,sha256=d['hash'],replacements=names,
          cast=[a['person'] for a in d['actors']],cues=[k for a in d['actors'] for k in a['beats']]))
    roles={l.actor for l in LINES}
    missing={l.key for l in LINES}-seen
    demand(not missing,('No jaw motion found in the speech interval',missing))
    demand(roles<=people,roles-people)
    info=dict(cues=len(seen),roles=len(roles),animated_people=len(people),native_sets=len(sets),
       recut_frames=sum(FILM[k].count for k in CHANGED),recut_shots=len(CHANGED),sets=sets)
    print({k:v for k,v in info.items() if k!='sets'},flush=True)
    return info

def expose(keys):
    for path,names in by_set(keys).items():
        need=[k for k in names if not complete(FILM[k])]
        if not need:continue
        print('FREE',round(shutil.disk_usage(ROOT).free/1024**3,2),'GiB',flush=True)
        blender('unit_roll',path,*need)
        demand(all(complete(FILM[k]) for k in need),need)

def progress():
    done=[k for k in CHANGED if complete(FILM[k])]
    n=sum(FILM[k].count for k in done)
    print(f'{n} / {sum(FILM[k].count for k in CHANGED)} new frames in {len(done)} shots')
    print('To render:',*(k for k in CHANGED if k not in done))

if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='act':act(args)
    elif cmd=='expose':expose(args)
    elif cmd=='audit':save(REVIEW/'acting'/'cast.json',verify_actors())
    elif cmd=='progress':progress()
    else:raise SystemExit('Use act, expose, audit or progress')

