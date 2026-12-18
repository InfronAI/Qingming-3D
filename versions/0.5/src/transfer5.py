"""24 fps phone and painting companion prints, with Chinese dialogue."""
from pathlib import Path
import sys,os,json,math,tempfile,hashlib,subprocess as sp
from subtext import cues,LABEL,NOTE
from ensemble import *
from story import ACTS,LENGTH,LAST
from lettering import jobs,text,rect,HEAVY,SANS
from production import save,publish
FF=['ffmpeg','-v','error','-nostdin','-y','-xerror']
from scrollbook import details
from companion import compose
from contact_prints import INK,IVORY,GOLD
PRINTS=WORK/'prints'
TAG=['-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-color_range','tv',
     '-chroma_sample_location','left']
from media5 import WEB,PHONE,BOOK,audio_id
def line_card(c,width,book):
    if c is None:return []
    if book:
        if not c:return [rect(0,0,width,111,INK)]
        a=c['role']
        return [rect(0,0,width,111,INK),text(a,49,66,min(37,170/len(a)),GOLD,'start',face=HEAVY,tracking=1.5),
             rect(237,31,2,44,'769488'),text(c['zh'],272,68,49,'fff8e4','start',face=HEAVY,tracking=1,maxWidth=770)]
    if not c:return []
    size=width*.0274
    return [text(c['zh'],width/2,round(width*.049),size,'221911',face=HEAVY,outline='211913f4',
           stroke=-10.2,tracking=1.,shadow=[0,2,5,'120d09d8']),
        text(c['zh'],width/2,round(width*.049),size,'fff9ea',face=HEAVY,tracking=1.)]
def captions(where,width,book,sequence,frames):
    where.mkdir(parents=True,exist_ok=True)
    height=112 if book else round(width*.08/2)*2
    spans=[]
    jobs_list=[]
    def add(c,a,b):
        if b<=a:return
        filename='c'+str(len(spans)).zfill(3)+'.png'
        jobs_list.append((where/filename,width,height,line_card(c,width,book)))
        spans.append((a,b,filename))
    prev=0
    prior=None
    for c in sequence:
        a,b=max(0,c['in']),min(frames,c['out'])
        if a>=b:continue
        demand(a>=prev,(a,b,prev))
        pad=None
        if book and prior and a-prev<18:pad={}
        add(pad,prev,a)
        add(c,a,b)
        prev=b
        prior=c
    add(None,prev,frames)
    jobs(jobs_list)
    path=where/'words.ffconcat'
    playlist=['ffconcat version 1.0']
    for a,b,f in spans:
        playlist.extend(['file '+f,'option framerate 24',f'duration {(b-a)/FPS:.9f}'])
    playlist.extend(['file '+spans[-1][-1],'option framerate 24'])
    publish(path,'\n'.join(playlist)+'\n')
    index=json.loads(sp.check_output(['ffprobe','-v','error','-f','concat','-safe','0','-i',str(path),
             '-show_entries','packet=pts','-of','json']))
    demand([p['pts'] for p in index['packets']]==[a for a,b,f in spans]+[frames],'Incorrect title exposure')
    return path
def chunks(seq,start,stop):
    return [dict(c,**{'in':max(0,c['in']-start),'out':min(stop,c['out'])-start})
         for c in seq if c['in']<stop and c['out']>start]
def inputs(src,place,book,items,seq,frames,width,seek=0):
    sub=captions(place/'lettering',width,book,seq,frames)
    args=[*FF,'-filter_complex_threads','2','-threads:v','3',*(['-ss',str(seek)] if seek else []),'-i',str(src)]
    def inp(p):return ['-threads','1','-f','concat','-safe','0','-i',str(p)]
    common='flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,setsar=1,format=yuv420p'
    if book:
        details()
        cards=compose(place,items)
        args.extend(inp(cards))
        filters=['[0:v]scale=1080:540:'+common+'[film]',
          '[1:v]scale=1080:1920:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,fps=24[plate]',
          '[plate][film]overlay=0:156:format=yuv420:shortest=1[image]']
        pos=820
        n=2
    else:
        filters=[f'[0:v]scale={width}:{width//2}:'+common+'[image]']
        pos=width//2-round(width*.078/2)*2
        n=1
    filters+=[f'[{n}:v]scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuva420p,fps=24[words]',
          f'[image][words]overlay=0:{pos}:format=yuv420:eof_action=pass,format=yuv420p[out]']
    return [*args,*inp(sub),'-filter_complex',';'.join(filters),'-map','[out]']
def encode(book=False,trial=False):
    print('Preparing',('vertical' if book else 'horizontal'),'print',flush=True)
    PRINTS.mkdir(exist_ok=True,parents=True)
    out=BOOK if book else PHONE
    w=1080 if book else 1440
    items=[FILM['counter']] if trial else list(FILM.values())
    src=(REVIEW/'progress/One-cup.mp4') if trial else WEB
    if trial:out=PRINTS/out.name
    a=items[0].start
    frames=(items[-1].end-a)*FPS
    seq=chunks(cues(),a*FPS,a*FPS+frames)
    if book:
        # Avoid flashing an annotation between the two halves of an exchange.
        changes=[(s.start-a)*FPS for s in items]+[frames]
        for j,c in enumerate(seq):
            limit=seq[j+1]['in'] if j+1<len(seq) else frames
            edge=min(f for f in changes if f>=c['out'])
            if edge-c['out']<=21:c['out']=min(edge,limit)
            if limit-c['out']<=11:c['out']=limit
    with tempfile.TemporaryDirectory(dir=PRINTS) as temp:
        place=Path(temp)
        opt=inputs(src,place,book,items,seq,frames,w)
        kbps=2190 if book else 2232
        cuts=','.join(str(s.start-a) for s in items)
        dest=place/out.name
        params=[*opt,'-c:v','libx264','-threads:v','4','-profile:v','high','-level:v','4.1' if book else '4.0',
           '-pix_fmt','yuv420p','-g','72','-keyint_min','1','-force_key_frames',cuts,'-fps_mode','passthrough',
           '-x264-params','open-gop=0:scenecut=0:aq-mode=3:aq-strength=0.82','-preset','medium' if book else 'slow',
           *TAG,'-passlogfile',str(place/'rate')]
        final=['-map','0:a:0','-c:a','copy','-map_metadata','0','-map_chapters','0',
           '-metadata','title='+LABEL+(' ｜ 画卷对照' if book else ' ｜ 中文字幕'),'-metadata','comment='+NOTE,
           '-movflags','+faststart+write_colr','-video_track_timescale','24000','-movie_timescale','24000',str(dest)]
        for iteration in range(2):
            print('Measuring motion at',kbps,'kbit/s',flush=True)
            rate=['-b:v',str(kbps)+'k','-maxrate:v','5700k','-bufsize:v','9600k']
            sp.run([*params,*rate,'-pass','1','-an','-f','null','-'],check=True)
            print('Compressing',out.name,flush=True)
            sp.run([*params,*rate,'-pass','2',*final],check=True)
            if dest.stat().st_size<100000000:break
            kbps=2103
        demand(dest.stat().st_size<100000000,'Distribution limit')
        result=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters','-show_streams',str(dest)]))
        v,=[x for x in result['streams'] if x['codec_type']=='video']
        demand((v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'])==(w,1920 if book else w//2,frames,'24/1'),v)
        demand(float(v['duration'])==frames/FPS,'Bad frame clock')
        if not trial:demand(len(result['chapters'])==6,'Chapter markers missing')
        sp.run([*FF,'-threads','4','-i',str(dest),'-f','null','-'],check=True)
        sig=audio_id(dest)
        demand(sig==audio_id(src),'AAC mismatch')
        dest.replace(out)
    if not trial:
        save(REVIEW/('portrait.json' if book else 'phone.json'),
          dict(source=sha(src),size=out.stat().st_size,sha256=sha(out),frames=frames,timed_dialogue=len(seq),
               audio_payload_sha256=sig,labels='zh-Hans',paired_images=len(items) if book else 0))
    print('VERIFIED',out,out.stat().st_size,flush=True)
if __name__=='__main__':
    encode('scroll' in sys.argv,'--trial' in sys.argv)

