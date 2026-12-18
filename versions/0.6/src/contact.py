"""Small contact frames for reviewing the camera move between the keys.
Run under Blender on a saved shot. This job never alters the production set.
"""
import sys,os,json,math,hashlib
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from instant import Stage
from story import ROOT,FILM
from mathutils import Vector

def inspect(scene,step=9):
    slug=scene['shot']
    shot=FILM[slug]
    dest=ROOT/'work/inspection'/slug
    dest.mkdir(exist_ok=True,parents=True)
    camera=scene.camera
    progress=[]
    last=None
    size=512
    stage=Stage(scene,(size,size//2,1,1024,768,384,4,1))
    for f in range(1,scene.frame_end+1):
        scene.frame_set(f)
        mat=camera.matrix_world
        view=mat.to_quaternion()
        pos=mat.translation
        ang=abs(math.degrees(view.rotation_difference(last[1]).angle)) if last else 0.
        ang=min(ang,abs(360-ang))
        speed=(pos-last[0]).length if last else 0.
        progress.append([f,round(ang,3),round(speed,4),round(camera.data.dof.focus_distance,3)])
        last=pos.copy(),view.copy()
        if f==scene.frame_end or f%step==1 or ang>2.251:
            stage.expose(f,dest/('%04d.png'%f))
    stage.close()
    v=json.loads((ROOT/'review/sets'/f'{slug}.json').read_text())
    (dest/'view.json').write_text(json.dumps(dict(scene=v['sha256'],data=progress)))
    print('CAMERA',slug, 'peak',max(n[1] for n in progress),'deg per frame',flush=True)

if __name__=='__main__':inspect(bpy.context.scene,int(os.getenv('PACE','9')))

