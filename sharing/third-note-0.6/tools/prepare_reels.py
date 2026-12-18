"""Maintainer export for 0.6. Only the local film, its stems and cue sheets are read."""
from pathlib import Path
import json, hashlib, shutil, os, subprocess as sp, tempfile, sys
root=Path(__file__).resolve().parents[1]
src=root.parents[1]/'versions/0.6'
lab=src/'work/reproduce'
out=root/'reels'
def read(f):return json.loads(f.read_text(encoding='utf8'))
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def run(*args):
    sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-filter_threads','2',*map(str,args)],check=True)
def verify(f,want):
    result=read_probe(f)
    assert len(result)==1, f
    v=result[0]
    assert int(v['nb_frames'])==24*want and v['avg_frame_rate']=='24/1' and float(v['duration'])==want, (f,v['nb_frames'],want)
    assert v['width']==1280 and v['height']==640 and v['color_space']=='bt709',v
def read_probe(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
def video():
    shots=read(src/'output/shots.json')
    assert len(shots)==63 and shots[-1]['stop']==450 and all(s['start']==int(s['start']) for s in shots)
    times=','.join(str(s['start']) for s in shots[1:])
    keys=','.join(f"{s['start']+f/24:.8f}" for s in shots for f in s['cuts'])
    dest=out/'pictures'
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=lab,prefix='press-') as d:
        d=Path(d)
        primary=src/'output/Third-Note.mp4'
        cfg=['-threads:v','2','-i',primary,'-map','0:v:0','-an','-sn','-dn','-map_chapters','-1','-map_metadata','-1',
        '-vf','scale=1280:640:flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,setsar=1,format=yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-color_range','tv',
        '-c:v','libx264','-preset','slow','-threads:v','4','-b:v','1230k','-maxrate:v','4200k','-bufsize:v','8000k',
        '-keyint_min','1','-g','72','-profile:v','high','-level:v','4.0',
        '-force_key_frames',keys,'-x264-params','open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.82','-passlogfile',d/'rate']
        print('First pass', flush=True)
        run(*cfg,'-pass','1','-f','null','-')
        print('Second pass', flush=True)
        run(*cfg,'-pass','2','-f','segment','-segment_format','mp4','-segment_times',times,
            '-segment_time_delta','0.0208','-segment_format_options','movflags=+faststart+write_colr:video_track_timescale=24000:movie_timescale=24000',
            '-reset_timestamps','1',d/'%03d.mp4')
        assert len(list(d.glob('*.mp4')))==len(shots)
        print('Check exposures', flush=True)
        for i,s in enumerate(shots):
            f=d/f'{i:03d}.mp4'
            verify(f,s['duration'])
        for i,s in enumerate(shots):(d/f'{i:03d}.mp4').replace(dest/(s['id']+'.mp4'))
def sound():
    dest=out/'sound'
    dest.mkdir(exist_ok=True,parents=True)
    for name,prefix,duration in [('story','Story-',240),('scroll','',450)]:
        for label,short,bitrate in [('Dialogue','voices','128k'),('Music-Effects','room','144k')]:
            path=src/'output/stems'/(prefix+label+'.wav')
            new=dest/(name+'-'+short+'.m4a')
            tmp=lab/new.name
            run('-i',path,'-vn','-map_metadata','-1','-c:a','aac','-ar','48000','-ac','2','-b:a',bitrate,'-movflags','+faststart',tmp)
            a,=read_probe(tmp)
            assert int(a['duration_ts'])==duration*48000 and a['sample_rate']=='48000'
            tmp.replace(new)
            print(new.name,new.stat().st_size,flush=True)
if __name__=='__main__':
    lab.mkdir(exist_ok=True)
    if '--audio' not in sys.argv:video()
    if '--picture' not in sys.argv:sound()
    print('Ready')
