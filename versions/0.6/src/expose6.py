"""Blender worker for a single full-resolution performance."""
import bpy, os,sys,struct,subprocess as sp,json,time,tempfile,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from third import NEW,ROOT,START,ADDED,FPS
from production import REVIEW,WORK,save,sha,demand
from rushes import PRODUCTION,Stage,STOP

def expose(s):
    sc=bpy.context.scene
    record=json.loads((REVIEW/'acting'/(s.slug+'.json')).read_text())
    demand(sc['shot']==s.slug and sc['version']=='0.6' and sc.frame_end==s.count,s.slug)
    demand(sha(s.path)==record['sha256'] and not sc.render.use_motion_blur,s.path)
    for name,digest in record['lines'].items():
        demand(sha(ROOT/'assets/actors/marks'/(name+'.json'))==digest,('new speech',name))
    output=WORK/'shots'
    output.mkdir(exist_ok=True,parents=True)
    path=output/(s.slug+'.mp4')
    log=REVIEW/'frames'/(s.slug+'.json')
    recipe=dict(scene=record['sha256'],settings=list(PRODUCTION),cuts=record['cuts'],
                source={p:sha(ROOT/'src'/p) for p in ('expose6.py','print6.py','instant.py','metal/Frame.mm',
                        'metal/River.metal','take_print.py','dailies.py','deliver.py')})
    if path.exists() and log.exists():
        current=json.loads(log.read_text())
        if current['recipe']==recipe and current['media']['sha256']==sha(path):
            print('Verified cached print',path)
            return
    demand(shutil.disk_usage(ROOT).free>1_600_000_000,'Free space')
    t0=time.monotonic()
    sc.frame_set(1)
    stage=Stage(sc,PRODUCTION)
    try:
        with tempfile.TemporaryDirectory(dir=output,prefix=s.slug+'-') as temp:
            folder=Path(temp)
            png=folder/'frame.png'
            with sp.Popen([str(ROOT/'.venv/bin/python'),'-Bu','src/print6.py',s.slug,str(folder)],stdin=sp.PIPE) as encoder:
                for f in range(1,s.count+1):
                    demand(not STOP.exists(),'Paused')
                    stage.expose(f,png,16)
                    data=png.read_bytes()
                    encoder.stdin.write(struct.pack('<I',len(data)))
                    encoder.stdin.write(data)
                encoder.stdin.close()
                demand(encoder.wait()==0,'Print failed')
            info=json.loads((folder/'print.json').read_text())
            info.update(recipe=recipe,elapsed=round(time.monotonic()-t0,2),previous_frame_weight=0,shutter=0,
                        columns=['frame','source_sha256','grade_sha256','mean_brightness'])
            demand(sha(s.path)==record['sha256'],'Set changed during render')
            (folder/'image.mp4').replace(path)
            save(log,info)
            print('VERIFIED',s.slug,s.count,info['elapsed'],flush=True)
    finally:
        stage.close()
if __name__=='__main__':expose(NEW[sys.argv[-1]])
