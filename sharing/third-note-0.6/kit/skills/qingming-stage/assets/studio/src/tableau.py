"""Build one shot in a fresh Blender process. All delivered .blend files are
self-contained, with baked native deformation keys and no script handlers.
"""
import os,sys,bpy,json,time,hashlib,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from story import FILM,NEW,ROOT,FPS,WIDTH,HEIGHT

from story import CHAPTERS
CREW={s[0]:m for m,(_,_,scenes) in zip(
    ('country','wharf',None,'roadside','gatehouse','downtown'),CHAPTERS)
    if m for s in scenes}
assert set(NEW)==CREW.keys()

def setup(slug):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    shot=FILM.get(slug)
    scene.name=f'清明上河图  ·  {shot.order:02}  {shot.title}' if shot else slug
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
    scene['version']='0.5'
    if shot:
        scene['chapter']=shot.chapter
        scene['in']=shot.first
        scene['out']=shot.last
        scene['script']=shot.note
        scene.timeline_markers.new(shot.title,frame=1)
    return scene,shot


