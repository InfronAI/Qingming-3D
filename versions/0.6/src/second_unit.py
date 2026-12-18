"""Bake a dialogue performance from the corresponding world. Start Blender
without an existing project to avoid import-time objects on another set.
"""
from pathlib import Path
import bpy, sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from production import ROOT,WORK,REVIEW,demand,save,sha
from story import FILM,FPS
from casting import cast,screen
from libretto import LINES

def main():
    slug,mode,*frames=sys.argv[sys.argv.index('--')+1:]
    ref=FILM[slug]
    names=([s.slug for s in FILM.values() if s.bridge] if ref.bridge else [slug])
    t0=110 if ref.bridge else ref.start
    t1=180 if ref.bridge else ref.end
    source=WORK/'stage'/ref.path.name
    if not source.is_file():
        source=ROOT.parent/'0.4'/'scenes'/ref.path.name
    if mode.startswith('view'):source=ref.path
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    demand(sc.frame_end==(t1-t0)*FPS,source)
    print('SOURCE',source,len(sc.objects),flush=True)
    if not mode.startswith('view'):
        from articulation import direct
        from framing import set_lenses
        actors=direct(sc,t0)
        changes=set_lenses(sc,names)
        for line in LINES:
            if t0<=line.at<t1:
                sc.timeline_markers.new(line.who+'｜'+line.words,frame=round((line.at-t0)*FPS)+1)
        if 'save' in mode:
            sc.frame_set(1)
            path=ref.path
            tmp=WORK/'stage'/('keyed-'+path.name)
            demand(not sc.render.use_motion_blur,slug)
            demand(not list(bpy.utils.blend_paths(absolute=True,packed=False)),path)
            if not actors:raise ValueError('No acting in this shot')
            bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True)
            dest=REVIEW/'acting'/(path.stem+'.json')
            actors=sorted(actors,key=lambda a:a['person'])
            doc=dict(source=str(source.relative_to(ROOT.parent)),set=path.name,start=t0,end=t1,
              frames=sc.frame_end,version='0.5',hash=sha(tmp),camera_frames=changes,
              keys=['local_frame','jaw','round','wide','smile','yaw','pitch','energy'],actors=actors)
            tmp.replace(path)
            save(dest,doc)
            print('SAVED',path,changes,flush=True)
    if frames:
        from instant import Stage
        folder=WORK/'boards'
        folder.mkdir(exist_ok=True,parents=True)
        people=cast(sc)
        poses=tuple(map(int,os.getenv('PROOF','1080,540,1,2048,1536,768,5,2').split(',')))
        stage=Stage(sc,poses)
        for time in frames:
            f=round((float(time)-t0)*FPS)+1
            demand(1<=f<=sc.frame_end,time)
            dest=folder/(time+'.png')
            stage.expose(f,dest,8)
            print('BOARD',time,sc.camera.name,{i:screen(sc.camera,h) for i,(a,h) in people.items()
                  if h.data.shape_keys and h.data.shape_keys.key_blocks.get('颌 · speech') and screen(sc.camera,h) and 0<screen(sc.camera,h)[0]<2160},flush=True)
        stage.close()

if __name__=='__main__':main()
