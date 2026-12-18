"""Open-caption distribution copies and a short rehearsal of the signal.
CoreText shapes complete Chinese lines into transparent caption strips.
Their exact 24 Hz start frames are checked before they reach the encoder.
"""
from pathlib import Path
import subprocess as sp, tempfile, math, sys, json
from captions6 import LONG,STORY,SHARE,STORY_SHARE,cues,NEW,START,NOTE,TITLE,WORK,REVIEW,FPS,OUTPUT,publish,save,demand,sha,edits
from lettering import jobs,text,HEAVY
FF=['ffmpeg','-nostdin','-v','error','-xerror','-y']
LABELS=['-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1',
        '-color_range','tv','-chroma_sample_location','left']
FLAGS=['-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000']
EARLY=REVIEW/'First-Call.mp4'

def lettering(home,width,lines,frames):
    h=2*round(width*.04)
    cards=[]
    times=[]
    def put(a,b,word=''):
        if a>=b:return
        path=home/f'caption-{len(cards):03d}.png'
        layers=[]
        if word:
            opts=dict(face=HEAVY,tracking=width/1610.,maxWidth=.903*width)
            args=(word,width*.5,round(.049*width),.02765*width)
            layers=[text(*args,'20140e',outline='1e140ef7',stroke=-10.8,
                          shadow=[0,2,4,'120d09db'],**opts),
                    text(*args,'fff9ed',**opts)]
        cards.append((path,width,h,layers))
        times.append((a,b,path.name))
    pos=0
    for c in lines:
        a,b=c['in'],c['out']
        demand(pos<=a<b<=frames,c)
        put(pos,a)
        put(a,b,c['zh'])
        pos=b
    put(pos,frames)
    jobs(cards)
    index=['ffconcat version 1.0']
    for a,b,name in times:
        index.extend(['file '+name,'option framerate 24',f'duration {(b-a)/FPS:.9f}'])
    index.extend(['file '+times[-1][-1],'option framerate 24'])
    path=home/'captions.ffconcat'
    publish(path,'\n'.join(index)+'\n')
    check=json.loads(sp.check_output(['ffprobe','-v','error','-f','concat','-safe','0','-i',str(path),
                 '-show_entries','packet=pts','-of','json']))
    demand([p['pts'] for p in check['packets']]==[a for a,b,n in times]+[frames],'Caption exposure')
    return path

def setup(src,home,lines,width,frames,extra=None):
    playlist=lettering(home,width,lines,frames)
    base=[*FF,'-filter_complex_threads','2','-threads:v','3','-i',str(src),
          '-threads','1','-f','concat','-safe','0','-i',str(playlist)]
    common='flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,setsar=1,format=yuv420p'
    pos=width//2-2*round(width*.0407)
    graph=[f'[0:v]scale={width}:{width//2}:'+common+'[pic]',
       '[1:v]scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuva420p,fps=24[cc]',
       f'[pic][cc]overlay=0:{pos}:format=yuv420:eof_action=pass,format=yuv420p[out]']
    return [*base,*(extra or []),'-filter_complex',';'.join(graph),'-map','[out]','-c:v','libx264',
            '-threads:v','4','-profile:v','high','-level:v','4.0','-pix_fmt','yuv420p','-g','72',
            '-keyint_min','1','-fps_mode','passthrough','-x264-params','open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.82',*LABELS]

def verify(f,width,frames,chapters=0):
    doc=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(f)]))
    v,=[s for s in doc['streams'] if s['codec_type']=='video']
    a,=[s for s in doc['streams'] if s['codec_type']=='audio']
    demand((v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'])==(width,width//2,frames,'24/1'),v)
    demand(float(v['duration'])==frames/FPS and abs(float(a['duration'])-frames/FPS)<1/24000,'A/V duration')
    demand(len(doc.get('chapters',[]))==chapters,(f,chapters))
    sp.run([*FF,'-threads','3','-i',str(f),'-f','null','-'],check=True)
    return dict(sha256=sha(f),width=width,height=width//2,frames=frames,bytes=f.stat().st_size,chapters=chapters)

def excerpt():
    s=NEW['pact']
    width=1440
    wav=OUTPUT/'Third-Note.wav'
    src=WORK/'shots/pact.mp4'
    f=START['pact']*FPS
    lines=[dict(x,**{'in':x['in']-f,'out':x['out']-f}) for x in cues() if x['shot']=='pact']
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp=Path(folder)
        dest=tmp/EARLY.name
        command=setup(src,tmp,lines,width,s.count,['-ss',str(START['pact']),'-t','17','-i',str(wav)])
        sp.run([*command,'-map','2:a:0','-af','afade=t=in:d=0.12,afade=t=out:st=16.82:d=0.18',
                '-force_key_frames',','.join(f'{k/FPS:.7f}' for k in edits(s)),'-preset','fast','-crf','17.6','-c:a','aac','-b:a','256k','-metadata','title='+TITLE+' · 两声鼓，一声哨',
                '-metadata','comment='+NOTE,'-metadata:s:a:0','language=zho',*FLAGS,str(dest)],check=True)
        print(verify(dest,width,s.count))
        dest.replace(EARLY)

def mobile(cut,src,dest):
    width=1440 if cut is STORY else 1280
    kbps=2780 if cut is STORY else 1410
    joined=','.join(f'{cut.t[s.slug]+f/FPS:.7f}' for s in cut.scenes for f in edits(s))
    with tempfile.TemporaryDirectory(dir=WORK,prefix='print-') as folder:
        tmp=Path(folder)
        params=setup(src,tmp,cues(cut),width,cut.frames)+[
          '-force_key_frames',joined,'-preset','slow','-passlogfile',str(tmp/'rate')]
        path=tmp/dest.name
        for rate in [kbps,round(kbps*.944)]:
            flags=['-b:v',f'{rate}k','-maxrate:v','6000k','-bufsize:v','10300k']
            print('Pass 1',dest,rate,flush=True)
            sp.run([*params,*flags,'-pass','1','-an','-f','null','-'],check=True)
            print('Pass 2',dest,rate,flush=True)
            sp.run([*params,*flags,'-pass','2','-map','0:a:0','-c:a','copy','-map_metadata','0','-map_chapters','0',
              '-metadata','title='+cut.title+' · 中文字幕','-metadata','comment='+NOTE,*FLAGS,str(path)],check=True)
            if path.stat().st_size<100_000_000:break
        demand(path.stat().st_size<100_000_000,'Mobile delivery size')
        report=verify(path,width,cut.frames,len(cut.acts))
        save(REVIEW/(dest.stem+'.json'),report)
        path.replace(dest)
        print(report,flush=True)

if __name__=='__main__':
    if '--excerpt' in sys.argv:excerpt()
    elif '--story' in sys.argv:mobile(STORY,STORY.movie,STORY_SHARE)
    else:mobile(LONG,LONG.movie,SHARE)
