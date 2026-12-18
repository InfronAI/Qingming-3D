"""Compare all the retained bridge actors in every insert with the source
performance on the corresponding frames, independent of the camera cut.
Blender's frame evaluation, not our pose functions, supplies these samples.
"""
import sys,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tableau import TIME_AT_BRIDGE
from story import FILM,ROOT,FPS
from production import save
import json


def read(file):
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    return bpy.context.scene


def bodies(scene):
    groups=[]
    for root in sorted((o for o in scene.objects if o.get('person') and o.get('person')!=915),key=lambda o:o.name):
        chain=[root]+sorted(root.children_recursive,key=lambda o:o.name)
        groups.append([obj.name for obj in chain if obj.type in ('EMPTY','MESH')])
    return groups


def observation(scene,names,f):
    scene.frame_set(f)
    a=np.asarray([scene.objects[n].matrix_world for n in names],np.float32)
    assert np.isfinite(a).all()
    return a


def inspect():
    out={}
    times={}
    s=read(ROOT/'scenes/Crossing.blend')
    ensemble=bodies(s)
    names=[n for g in ensemble for n in g]
    base={}
    for slug,offset in TIME_AT_BRIDGE.items():
        n=FILM[slug].count
        times[slug]=sorted({1,n,*range(2,n,11)})
        for f in times[slug]:
            k=f+offset*FPS
            if k not in base:base[k]=observation(s,names,k)
    for slug,offset in TIME_AT_BRIDGE.items():
        s=read(FILM[slug].path)
        assert bodies(s)==ensemble
        diffs=[]
        for f in times[slug]:
            actual=observation(s,names,f)
            target=base[f+offset*FPS]
            e=np.abs(target-actual).max((1,2))
            j=int(np.argmax(e))
            diffs.append((float(e[j]),f,names[j]))
        error,f,who=max(diffs)
        out[slug]=dict(offset=offset,count=len(ensemble),nodes=len(names),
              samples=times[slug],max_abs_error=error,worst=[f,who])
        print('MATCH',slug,len(ensemble),len(names),error,f,who,flush=True)
    save(ROOT/'review/bridge-poses.json',out)
    assert max(t['max_abs_error'] for t in out.values())<.001


if __name__=='__main__':inspect()

