"""Forty-five seconds of exchanges and a self-contained 70 s bridge chapter."""
import json,math,os,sys,subprocess as sp,tempfile
from pathlib import Path
import numpy as np,soundfile as sf
from ensemble import *
from production import save,publish
from transfer5 import FF,WEB,TAG,captions,chunks,PRINTS
from subtext import cues,LABEL,NOTE
from lettering import jobs,text,rect,SANS,HEAVY
from contact_prints import FONT,IVORY,INK
from media5 import PREVIEW,BRIDGE,SEQUENCE
def clips():
    result=[]
    pos=0
    for a,n in SEQUENCE:
        for c in chunks(cues(),a,a+n):
            if c['out']-c['in']<6:continue
            result.append(dict(c,**{'in':c['in']+pos,'out':c['out']+pos}))
        pos+=n
    return result

def sound(path):
    # Stagger only the room tone and the music at picture edits.
    # Every voiced sample stays registered to the very same video frame.
    sr=48000
    clock=sr//FPS
    size=45*sr
    bed=np.zeros((size,2),'float64')
    line=np.zeros_like(bed)
    t=0
    with sf.SoundFile(OUTPUT/'stems/Music-Effects.wav') as f, sf.SoundFile(OUTPUT/'stems/Dialogue.wav') as v:
        for a,n in SEQUENCE:
            center=a*clock
            span=n*clock
            # Equal-power music handovers across 280 ms, room decay on voices.
            for track,stem,d,pre in ((f,bed,.153,.153),(v,line,.195,.081)):
                left=round(sr*pre) if t else 0
                right=round(sr*d) if t+span<size else 0
                track.seek(center-left)
                x=track.read(span+left+right)
                if stem is bed:
                    if left:x[:2*left]*=np.sin(np.arange(2*left)*np.pi/(4*left))[:,None]
                    if right:x[-2*right:]*=np.cos(np.arange(2*right)*np.pi/(4*right))[:,None]
                else:
                    if left:x[:left]*=np.sin(np.arange(left)*np.pi/(2*left))[:,None]**2
                    if right:x[-right:]*=np.cos(np.arange(right)*np.pi/(2*right))[:,None]**2
                stem[t-left:t+span+right]+=x
            t+=span
    mix=bed+line
    for x,time in ((mix,.26),(mix[::-1],.592)):
        n=round(sr*time)
        x[:n]*=np.sin(np.arange(n)*np.pi/(2*n))[:,None]**2
    mix*=min(1.,.769/max(.01,float(np.max(abs(mix)))))
    sf.write(path,mix,sr,subtype='PCM_24')

def screen(p,d,n=1080):
    opt=['ffprobe','-v','error','-show_streams','-of','json',str(p)]
    desc=json.loads(sp.check_output(opt))
    v=next(s for s in desc['streams'] if s['codec_type']=='video')
    a=next(s for s in desc['streams'] if s['codec_type']=='audio')
    demand(int(v['nb_frames'])==n and float(v['duration'])==float(a['duration'])==n/24,(v,a))
    sp.run([*FF,'-threads:v','3','-i',str(p),'-f','null','-'],check=True)
    p.replace(d)
    print('Verified',d,n,'frames',sha(d))

def trailer(src=WEB,trial=False):
    PRINTS.mkdir(exist_ok=True,parents=True)
    lines=clips()
    with tempfile.TemporaryDirectory(dir=PRINTS) as tmp:
        where=Path(tmp)
        w,h=(1280,640) if trial else (1728,864)
        sub=captions(where/'words',w,False,lines,1080)
        title=where/'title.png'
        W=w/1728
        layers=[
          rect(0,0,w,h,'091c19a0'),rect(w/2-160*W,h/2+68*W,320*W,2,'f1daaaac'),
          text('清明上河图',w/2,h/2+17*W,114*W,'fff4dd',face=FONT,tracking=15*W,shadow=[0,2,10,'0d150dc7']),
          text('汴  河  人  声',w/2,h/2+149*W,47*W,'f9dda4',face=FONT,tracking=10*W)]
        jobs([(title,w,h,layers)])
        track=where/'sound.wav'
        sound(track)
        args=[*FF,'-filter_complex_threads','3']
        edits=[]
        cuts=[]
        pos=0
        for j,(a,n) in enumerate(SEQUENCE):
            args+=['-threads:v','1','-ss',f'{a/24:.9f}','-t',f'{n/24+.03:.8f}','-i',str(src)]
            edits.append(f'[{j}:v]trim=end_frame={n},settb=1/24,setpts=N[x{j}]')
            cuts.append(str(pos/FPS))
            pos+=n
        i=len(SEQUENCE)
        args+=['-threads:v','1','-f','concat','-safe','0','-i',str(sub),'-threads:v','1','-loop','1','-framerate','24','-i',str(title),'-i',str(track)]
        edits.append(''.join(f'[x{j}]' for j in range(i))+f'concat=n={i}:v=1:a=0,settb=1/24,setpts=N,scale={w}:{h}:flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,format=yuv420p,setsar=1[film]')
        edits.extend([
         f'[{i}:v]scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuva420p,setsar=1,fps=24[words]',
         f'[{i+1}:v]trim=end_frame=60,format=rgba,fade=in:st=0:d=0.24:alpha=1,fade=out:st=2:d=0.45:alpha=1,scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuva420p[slate]',
         '[film][slate]overlay=0:0:format=yuv420:eof_action=pass[captioned]',
         f'[captioned][words]overlay=0:{h-round(w*.078/2)*2}:format=yuv420:eof_action=pass,fade=in:d=0.24,fade=out:st=44.54:d=0.45,format=yuv420p[out]'])
        tmpfile=where/PREVIEW.name
        sp.run([*args,'-filter_complex',';'.join(edits),'-map','[out]','-map',f'{i+2}:a:0',
         '-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-threads','4','-g','72','-force_key_frames',','.join(cuts),
         '-crf','15','-preset','fast' if trial else 'slow','-fps_mode','cfr','-r','24',*TAG,
         '-c:a','aac','-b:a','320k','-metadata:s:a','language=zho','-metadata','title='+LABEL+' · 四十五秒选段',
         '-metadata','comment='+NOTE,'-video_track_timescale','24000','-movflags','+faststart+write_colr',str(tmpfile)],check=True)
        screen(tmpfile,REVIEW/'progress'/PREVIEW.name if trial else PREVIEW)
    if not trial:save(REVIEW/'excerpt.json',dict(source=sha(WEB),file=sha(PREVIEW),frames=1080,edits=SEQUENCE,cues=lines))


def river():
    """The full minute ten, including all quiet stretches around the calls."""
    from transfer5 import inputs
    items=[s for s in FILM.values() if s.bridge]
    begin=items[0].start
    n=sum(s.count for s in items)
    seq=chunks(cues(),begin*24,begin*24+n)
    demand((begin,n,len(seq))==(110,1680,11),'Bridge timing')
    PRINTS.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=PRINTS) as tmp:
        where=Path(tmp)
        out=where/BRIDGE.name
        opts=inputs(WEB,where,False,items,seq,n,1920,begin)
        demand(opts[-2:]==['-map','[out]'],'Unexpected graph output')
        sp.run([*opts[:-2],'-ss',str(begin),'-t','70','-i',str(MIX),'-t','70',*opts[-2:],'-map','2:a:0','-map_metadata','-1',
           '-map_chapters','-1','-c:v','libx264','-threads:v','4','-crf','15','-preset','slow','-g','72',
           '-force_key_frames',','.join(str(s.start-begin) for s in items),'-fps_mode','passthrough',*TAG,
           '-af','afade=in:d=0.096,afade=out:st=69.721:d=0.277','-c:a','aac','-b:a','320k',
           '-metadata:s:a:0','language=zho','-metadata','title=虹桥一霎 · 汴河人声','-metadata','comment='+NOTE,
           '-video_track_timescale','24000','-movflags','+faststart+write_colr',str(out)],check=True)
        screen(out,BRIDGE,n)
    ledger=json.loads((REVIEW/'packets-mp4.json').read_text())
    data=[s for s in ledger['packets'] if FILM[s['shot']].bridge]
    demand(len(data)==len(items) and ledger['sha256']==sha(WEB),'Wrong cut')
    save(REVIEW/'bridge.json',dict(video=sha(BRIDGE),audio=sha(MIX),frames=n,
         first=items[0].first,last=items[-1].last,source=token(data)))
if __name__=='__main__':
    if '--trial' in sys.argv:trailer(REVIEW/'progress/Workprint.mp4',True)
    elif 'bridge' in sys.argv:river()
    else:trailer()

