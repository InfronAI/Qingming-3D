"""Run inside a fresh Blender instance, one native set per new scene."""
import bpy, os, sys, json, time, math, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from third import ROOT, FPS, NEW, START, ADDED, WIDTH, HEIGHT
from production import save, sha, demand, WORK, REVIEW

def build(s,bake):
    import tableau
    scene,_=tableau.setup(s.slug)
    scene.name='第三声 · '+s.title
    scene.frame_end=s.count
    scene['version']='0.6'
    scene['in']=START[s.slug]*FPS+1
    scene['out']=scene['in']+s.count-1
    scene['script']=s.note
    # form and direction snapshot scene properties at import time.
    import lanterns,troupe,angles,roadplay
    assert troupe.END==s.count
    lanterns.set_dress()
    if s.slug in ('ant','pact','buyer'):getattr(roadplay,s.slug)()
    elif s.slug in ('sale','again'):
        import handover
        getattr(handover,s.slug)()
    else:
        import umbrellas
        getattr(umbrellas,s.slug)()
    actors=troupe.direct()
    for a in actors:print('ACTOR',a['name'],a['limits'],a['beats'],flush=True)
    angles.film(angles.CARDS[s.slug])
    lines=[l for l in ADDED if START[s.slug]<=l.at<START[s.slug]+s.seconds]
    demand(set(l.key for l in lines)==set(k for a in actors for k in a['beats']),s.slug)
    for l in lines:scene.timeline_markers.new(l.who+' · '+l.words,frame=1+round((l.at-START[s.slug])*FPS))
    for f in s.beats:scene.timeline_markers.new('鼓点',frame=f+1)
    for f in s.whistles:scene.timeline_markers.new('哨声',frame=f+1)
    scene.frame_set(1)
    if bake:
        for window in bpy.data.screens:
            for area in window.areas:
                if area.type=='VIEW_3D':
                    area.spaces.active.region_3d.view_perspective='CAMERA'
                    area.spaces.active.overlay.show_overlays=False
                    area.spaces.active.shading.color_type='MATERIAL'
                    area.spaces.active.clip_end=480
                    area.spaces.active.clip_start=.008
        temp=WORK/(s.slug+'-building.blend')
        demand(not list(bpy.utils.blend_paths(absolute=True,packed=False)),s.slug)
        bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
        info=dict(scene=s.slug,count=s.count,first=scene['in'],sha256=sha(temp),size=temp.stat().st_size,
                  lines={l.key:sha(ROOT/'assets/actors/marks'/(l.key+'.json')) for l in lines},actors=actors,
                  key=['local_frame','jaw','round','wide','smile','yaw','pitch','energy','whistle'],
                  objects=len(scene.objects),cuts=[round(t*FPS) for t in s.cuts])
        temp.replace(s.path)
        save(REVIEW/'acting'/(s.slug+'.json'),info)
    return scene

def proof(scene,s,args):
    from instant import Stage
    folder=WORK/'boards'/s.slug
    folder.mkdir(exist_ok=True,parents=True)
    points=[round(float(t)*FPS)+1 for t in args]
    if not args:
        edges=[round(t*FPS) for t in s.cuts]+[s.count]
        points=[a+1+int((b-a-1)*frac) for a,b in zip(edges,edges[1:]) for frac in (.05,.5,.95)]
    scene.frame_set(1)
    stage=Stage(scene,tuple(map(int,os.getenv('PROOF','864,432,1,2048,1536,768,5,2').split(','))))
    try:
        for f in points:
            demand(1<=f<=s.count,f)
            stage.expose(f,folder/f'{f:04d}.png',8)
    finally:stage.close()

if __name__=='__main__':
    slug,action,*times=sys.argv[sys.argv.index('--')+1:]
    s=NEW[slug]
    start=time.monotonic()
    if action=='view':
        bpy.ops.wm.open_mainfile(filepath=str(s.path),load_ui=False)
        scene=bpy.context.scene
    else:scene=build(s,'save' in action)
    if action!='save':proof(scene,s,times)
    print('FINISH',slug,round(time.monotonic()-start,2))
