"""Fast full-length performance print. Not used as a source for final encodes."""
from company import selection,run,blender
from ensemble import *
from production import save,publish
from pathlib import Path
import subprocess as sp,os,sys,shutil
PROOFS=WORK/'proofs'
FF=['ffmpeg','-v','error','-y','-nostdin','-xerror']
TRIP=REVIEW/'progress/Workprint.mp4'
def assembled(keys):
    batches=[]
    for k in keys:
        if k in CHANGED:batches.append([k])
        elif batches and batches[-1][-1] not in CHANGED:
            batches[-1].append(k)
        else:batches.append([k])
    return batches
def render(names):
    PROOFS.mkdir(parents=True,exist_ok=True)
    os.environ['DIALOGUE_PROXIES']=str(PROOFS)
    os.environ['RUSH']='1280,640,1,2112,1792,896,5,2'
    for key in names:
        s=FILM[key]
        if complete(s):continue
        dst=PROOFS/(key+'.mp4')
        ref=dst.with_suffix('.json')
        sig=sha(s.path)
        if ref.exists() and dst.exists() and json.loads(ref.read_text())==dict(source=sig,file=sha(dst)):continue
        print('PLAY',s.order,key,flush=True)
        blender('dialogue_preview',s.path,key,key)
        save(ref,dict(source=sig,file=sha(dst)))
def proof(buffer=False):
    PROOFS.mkdir(parents=True,exist_ok=True)
    entries=['ffconcat version 1.0']
    for group in assembled(list(FILM)):
        s=FILM[group[0]]
        sec=sum(FILM[n].seconds for n in group)
        target=PROOFS/(s.slug+'.mp4')
        meta=target.with_suffix('.json')
        fresh=meta.exists() and target.exists() and json.loads(meta.read_text())==dict(source=sha(s.path),file=sha(target))
        if not fresh:
            if buffer and s.slug in CHANGED and not complete(s):continue
            print('CONFORM',group,flush=True)
            if s.slug in CHANGED:
                demand(complete(s),s.slug)
                source=media(s,'mp4')
                pos=0
            else:
                source=PARENT_PRINT
                pos=s.start
            sp.run([*FF,'-threads:v','3','-ss',str(pos),'-t',str(sec),'-i',str(source),'-map','0:v:0','-an','-map_chapters','-1',
                '-filter_threads','2','-vf','scale=1280:640:flags=lanczos+accurate_rnd,setsar=1,format=yuv420p',
                '-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-color_range','tv',
                '-c:v','libx264','-preset','fast','-threads','3','-crf','15',str(target)],check=True)
            save(meta,dict(source=sha(s.path),file=sha(target)))
        if buffer:continue
        # Use one stream layout and one time scale, excluding rehearsal audio.
        v=target.with_suffix('.video.mp4')
        sp.run([*FF,'-i',str(target),'-map','0:v:0','-map_chapters','-1','-an','-c:v','copy','-video_track_timescale','24000',str(v)],check=True)
        entries+=['file '+v.name,'duration '+str(sec)]
    if buffer:return
    manifest=PROOFS/'source.ffconcat'
    publish(manifest,'\n'.join(entries)+'\n')
    temp=PROOFS/'film.mp4'
    sp.run([*FF,'-f','concat','-safe','0','-i',str(manifest),'-i',str(MIX),'-map','0:v:0','-map','1:a:0','-map_chapters','-1',
       '-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart+write_colr',
       '-metadata','title=清明上河图 · 汴河人声 ｜ 走戏小样','-metadata:s:a','language=zho',str(temp)],check=True)
    p=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(temp)]))
    v,a=p['streams']
    demand(v['nb_frames']=='7200' and v['avg_frame_rate']=='24/1' and float(a['duration'])==300.,p)
    sp.run([*FF,'-threads','4','-i',str(temp),'-f','null','-'],check=True)
    TRIP.parent.mkdir(exist_ok=True,parents=True)
    temp.replace(TRIP)
    print('VERIFIED',TRIP,sha(TRIP),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='build':proof()
    elif sys.argv[1]=='prepare':proof(True)
    elif sys.argv[1]=='play':render(selection(sys.argv[2:]))
    else:raise SystemExit('Use play or build')

