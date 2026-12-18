"""Photograph native animation at the previous release's full spatial settings."""
import sys,os,bpy,json,time,hashlib,shutil,struct
import subprocess as sp,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from production import ROOT,WORK,REVIEW,save,sha,demand
from ensemble import FILM,TRACKS,ROLL,media,recipe,complete,report
from rushes import Stage,PRODUCTION,STOP,FPS
def roll(keys):
    sc=bpy.context.scene
    shots=[FILM[k] for k in keys]
    path=Path(bpy.data.filepath)
    assert all(s.path==path for s in shots)
    assert not sc.render.use_motion_blur and sc['version']=='0.5'
    assert sha(path)==json.loads((REVIEW/'acting'/(path.stem+'.json')).read_text())['hash']
    ROLL.mkdir(parents=True,exist_ok=True)
    sc.frame_set(shots[0].origin)
    stage=None
    try:
        for s in shots:
            if complete(s):
                print('HAVE',s.slug,s.count,flush=True)
                continue
            if STOP.exists():raise RuntimeError('Render paused')
            demand(shutil.disk_usage(ROOT).free>3_000_000_000,'Low space')
            if not stage:stage=Stage(sc,PRODUCTION)
            tic=time.monotonic()
            stamp=recipe(s)
            print('BEGIN',s.slug,s.first,s.last,PRODUCTION,flush=True)
            with tempfile.TemporaryDirectory(dir=ROLL,prefix='loading-'+s.slug+'-') as tmp:
                folder=Path(tmp)
                frame=folder/'frame.png'
                args=[str(ROOT/'.venv/bin/python'),'-Bu',str(ROOT/'src/take_print.py'),s.slug,str(folder)]
                with sp.Popen(args,stdin=sp.PIPE) as writer:
                    for f in range(s.origin,s.origin+s.count):
                        if STOP.exists():raise RuntimeError('Render paused')
                        stage.expose(f,frame,16)
                        data=frame.read_bytes()
                        writer.stdin.write(struct.pack('<I',len(data)))
                        writer.stdin.write(data)
                    writer.stdin.close()
                    demand(writer.wait()==0,'Render worker failed')
                reportdata=json.loads((folder/'print.json').read_text())
                reportdata.update(recipe=stamp,settings=list(PRODUCTION),spatial_samples=PRODUCTION[2]**2*PRODUCTION[-1],
                  temporal_samples=1,previous_frame_weight=0,shutter=0,fps=FPS,global_first=s.first,
                  global_last=s.last,columns=['film_frame','png16_sha256','graded_rgb16_sha256','mean_code'],
                  elapsed=round(time.monotonic()-tic,3))
                demand(stamp==recipe(s),'Sources changed mid-render')
                for ext in TRACKS:(folder/('shot.'+ext)).replace(media(s,ext))
                save(report(s),reportdata)
                print('PRINTED',s.slug,s.count,reportdata['elapsed'],flush=True)
    finally:
        if stage:stage.close()
if __name__=='__main__':roll(sys.argv[sys.argv.index('--')+1:])
