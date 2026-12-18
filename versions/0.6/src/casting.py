"""Survey animated principals on the camera side of each handscroll scene.
All locations below are projections in 2160 × 1080. Blender Python.
"""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import ROOT, WIDTH, HEIGHT, FILM, FPS
from production import save

def cast(sc):
    return {int(a['person']): (a,h) for a in sc.objects if a.get('person') is not None
            for h in a.children if h.name.startswith('面 ·') and not h.hide_render}

def screen(cam, actor):
    m = cam.matrix_world.normalized().inverted()
    loc = actor.matrix_world
    point = loc @ V((.103,0.,-.061))
    u = m @ point
    if -u.z < .018:
        return None
    f = WIDTH * cam.data.lens/cam.data.sensor_width / -u.z
    forward = (loc.to_3x3() @ V((1,0,0))).normalized()
    facing = forward.dot((cam.matrix_world.translation - point).normalized())
    scale = (loc.to_3x3() @ V((0,1,0))).length
    at = (WIDTH/2 + f*u.x, HEIGHT/2 - f*u.y)
    return [int(round(x)) for x in (*at,f*.20*scale,100*facing)]

def survey(s):
    folder=ROOT/'work/casting'
    folder.mkdir(parents=True, exist_ok=True)
    sc=bpy.context.scene
    actors=cast(sc)
    series=[]
    for j in range(0,s.count,8):
        sc.frame_set(s.origin+j)
        group=[]
        for i, (a,h) in actors.items():
            r=screen(sc.camera,h)
            if not r: continue
            x,y,w,fr=r
            if -100<x<WIDTH+100 and -100<y<HEIGHT+100 and w>=12:
                group.append((i,a.name.split('  ·')[0], *r))
        group.sort(key=lambda a:-a[4])
        series.append(dict(t=round(s.start+j/FPS,3),group=group))
    out=folder/(s.slug+'.json')
    save(out,series)
    print('CAST',s.slug,len(actors),series[len(series)//2]['group'][:6],flush=True)
    if s.slug=='look':
        a,h=actors[59]
        print('HEAD',a.name,h.name,[c.name for c in h.children],h.rotation_mode,h.location[:],h.rotation_euler[:],len(h.data.vertices),[(m.name,tuple(round(t,2) for t in m.diffuse_color[:3])) for m in h.data.materials],flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for key in args or list(FILM):
        s=FILM[key]
        if Path(bpy.data.filepath)!=s.path:
            bpy.ops.wm.open_mainfile(filepath=str(s.path), load_ui=False)
        survey(s)

