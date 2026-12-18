"""Build one shot in a fresh Blender process. All delivered .blend files are
self-contained, with baked native deformation keys and no script handlers.
"""
import os,sys,bpy,json,time,hashlib,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from story import FILM,NEW,ROOT,FPS,WIDTH,HEIGHT

SETS={
    'audition':'birdtest casttest',
    'foreshore':'skim willow knock promise sign echo runhome return embrace blue together home',
    'studio_life':'shop ribs brush tails reveal',
    'windward':'launch reel wind aloft higher gust strain snap escape',
    'bridgeviews':'caught find call listen loose purchase',
    'lanes':'rush carry pursuit spill choice',
    'passage':'scan fall spot rescue recognize patch sew answer',
}
CREW={s:m for m,slugs in SETS.items() for s in slugs.split()}
assert set(NEW)<=CREW.keys(),set(NEW)-CREW.keys()

TIME_AT_BRIDGE={'caught':0,'find':0,'call':17,'purchase':31,'listen':47,'loose':65}


def channels(action):
    # Blender slots can group the nod of a head and its mouth shape in
    # a single action. The legacy action.fcurves view only shows slot one.
    if len(action.layers):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    yield from bag.fcurves
    else:
        yield from action.fcurves


def crossing_plate(slug):
    # Match the time, weather, tidal ripples and passers-by of the adjacent
    # cuts. Translate every channel on the same clock, including the handles
    # on Bezier curves, and leave cycles on water and gait keys untouched.
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes/Crossing.blend'),load_ui=False)
    scene=bpy.context.scene
    scene.timeline_markers.clear()
    for cam in [o for o in scene.objects if o.type=='CAMERA']:
        bpy.data.objects.remove(cam,do_unlink=True)
    offset=TIME_AT_BRIDGE[slug]
    scene["offset"]=float(offset)
    if offset:
        import numpy as np
        for action in list(bpy.data.actions):
            for c in channels(action):
                pts=c.keyframe_points
                if not pts:continue
                a=np.empty((len(pts),2),np.float32)
                for prop in ('co','handle_left','handle_right'):
                    pts.foreach_get(prop,a.ravel())
                    a[:,0]-=offset*FPS
                    pts.foreach_set(prop,a.ravel())
                c.update()
    scene.frame_set(1)


def setup(slug):
    if slug in TIME_AT_BRIDGE:crossing_plate(slug)
    else:bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    shot=FILM.get(slug)
    scene.name=f'纸燕过虹桥  ·  {shot.order:02}  {shot.title}' if shot else slug
    scene.frame_start=1
    scene.frame_end=shot.count if shot else 120
    scene.render.fps=FPS
    scene.render.resolution_x=WIDTH
    scene.render.resolution_y=HEIGHT
    scene.render.resolution_percentage=100
    scene.render.engine='CYCLES'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='16'
    scene.render.use_motion_blur=False
    scene.render.motion_blur_shutter=0.
    scene.cycles.samples=32
    scene.cycles.max_bounces=4
    scene.cycles.use_denoising=True
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.unit_settings.system='METRIC'
    scene.render.filepath='//../work/individual/'+slug+'-'
    scene['shot']=slug
    scene['version']='0.3'
    if shot:
        scene['chapter']=shot.chapter
        scene['in']=shot.first
        scene['out']=shot.last
        scene['script']=shot.note
        scene.timeline_markers.new(shot.title,frame=1)
    return scene,shot


def publish(scene,shot):
    from figure import STATS
    path=shot.path
    tmp=ROOT/'work'/(path.stem+'-building.blend')
    for window in bpy.data.screens:
        for area in window.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.color_type='MATERIAL'
                area.spaces.active.clip_end=470
                area.spaces.active.clip_start=.012
    if not scene.camera: raise RuntimeError('Camera missing')
    scene.frame_set(1)
    links=list(bpy.utils.blend_paths(absolute=True,packed=False))
    if links:raise ValueError(links)
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True)
    with open(tmp,'rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
    record=dict(shot=shot.slug,name=scene.name,order=shot.order,frames=shot.count,
                objects=len(scene.objects),actors=len([o for o in scene.objects if o.get('person')]),
                meshes=len(bpy.data.meshes),vertices=sum(len(m.vertices) for m in bpy.data.meshes),
                deformations=len(bpy.data.shape_keys),limbs=STATS,external=links,sha256=sha)
    md=ROOT/'review/sets'/(shot.slug+'.json')
    md.parent.mkdir(exist_ok=True,parents=True)
    tmp.replace(path)
    md.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print('WROTE',path.name,record['actors'],record['vertices'],STATS,flush=True)


def proof(scene,slug,frames):
    from instant import Stage
    output=ROOT/'work/boards'
    output.mkdir(exist_ok=True,parents=True)
    settings=tuple(map(int,os.environ.get('PROOF','1152,576,1,2048,1536,768,6,3').split(',')))
    stage=Stage(scene,settings)
    frames=frames or [1,scene.frame_end//2,scene.frame_end]
    for f in frames:
        assert 1<=f<=scene.frame_end,f
        stage.expose(f,output/f'{slug}-{f:04d}.png',8)
    stage.close()


if __name__=='__main__':
    start=time.monotonic()
    slug,mode,*frames=sys.argv[sys.argv.index('--')+1:]
    scene,shot=setup(slug)
    module=importlib.import_module(CREW[slug])
    getattr(module,'homecoming' if slug=='return' else slug)()
    scene.frame_set(1)
    from figure import STATS
    print('STAGE',slug,len(scene.objects),'in',round(time.monotonic()-start,3),STATS,flush=True)
    if 'bake' in mode: publish(scene,shot)
    if 'proof' in mode:proof(scene,slug,list(map(int,frames)))
    print('DONE',slug,round(time.monotonic()-start,3),flush=True)
