"""Run by build.py in the just generated Blender scene."""
import bpy,sys
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'src'))
n,engine=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene
sc.frame_set(int(n))
dest=root/(sc['shot']+'-'+n+'.png')
if engine=='cycles':
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.render.resolution_percentage=40
    sc.cycles.samples=4
    sc.cycles.max_bounces=3
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
else:
    from instant import Stage
    stage=Stage(sc,(2160,1080,2,4608,3584,1792,6,16))
    try:stage.expose(int(n),dest,16)
    finally:stage.close()
if not dest.is_file():raise RuntimeError(dest)
