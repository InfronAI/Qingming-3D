"""Read files as delivered. Check AVC/AAC clocks, actual caption pixels,
all text and chapter samples, continuous decoding and the AAC downmix.
"""
import csv,struct,io,re,sys,subprocess as sp,tempfile,json,hashlib
import numpy as np
from PIL import Image
import soundfile as sf
import av
from edit6 import *
from mix6 import MASTER
from short6 import SHORT_WAVE
from captions6 import cues
from phone6 import EARLY,lettering
from cut6 import SUBS
from motion6 import cadence
from quality6 import loudness

def probe(path,seconds,w,cut=None,sub=False,landmarks=None):
    obj=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-show_format','-of','json',str(path)]))
    v,=[s for s in obj['streams'] if s['codec_type']=='video']
    a,=[s for s in obj['streams'] if s['codec_type']=='audio']
    demand(float(obj['format']['duration'])==seconds,(path,'container time'))
    for stream in [a,v]:
        demand(float(stream['start_time'])==0 and float(stream['duration'])==seconds,path.name)
    demand(a['sample_rate']=='48000' and a['channels']==2 and a['codec_name']=='aac' and
         a['time_base']=='1/48000' and a['tags']['language']=='zho',('Audio format',a))
    demand(int(v['nb_frames'])==seconds*FPS and v['codec_name']=='h264' and v['profile']=='High' and
         v['width']==w and v['height']==w//2 and v['avg_frame_rate']=='24/1' and v['time_base']=='1/24000',('Video',v))
    demand([v.get(k) for k in ('color_space','color_primaries','color_transfer','color_range','pix_fmt')]==
         ['bt709','bt709','iec61966-2-1','tv','yuv420p'],('Colour tags',path))
    chapters=cut.chapters() if cut else []
    for x,y in zip(chapters,obj['chapters'],strict=True):
        demand(x['start']==round(FPS*float(y['start_time'])) and x['end']==round(FPS*float(y['end_time'])) and
            y['tags']['title']==x['metadata']['title'],(path,x,y))
    actual=[s for s in obj['streams'] if s['codec_type']=='subtitle']
    expected=SUBS if sub else []
    for i,((k,lang,title),s) in enumerate(zip(expected,actual,strict=True)):
        demand(s['codec_name']=='mov_text' and s['disposition']['default']==0 and s['tags']['language']==lang and
               s['tags']['handler_name']==title,('Subtitle language',k,s))
        body=sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-map',f'0:s:{i}','-f','srt','-'],text=True)
        demand(body.strip()==cut.path(k+'.srt').read_text().strip(),('Timed text',path,k))
    if cut:
        want={cut.t[s.slug]*FPS+f for s in cut.scenes for f in edits(s)}
    else:want=set(landmarks or edits(NEW['pact']))
    with av.open(str(path)) as x:
        v0=x.streams.video[0]
        keys={p.pts//1000 for p in x.demux(v0) if p.is_keyframe and p.size}
        # A lossless conform keeps the parent GOPs intact. The source
        # has seek points on every scene but only some internal cuts.
        # Our new shots and the phone transcodes key every camera change.
        required=want
        if sub and cut:
            required={cut.t[s.slug]*FPS+f for s in cut.scenes
                      for f in (edits(s) if s.slug in NEW else [0])}
        if w!=960:demand(required<=keys,('Missing random access points',sorted(required-keys)))
    with path.open('rb') as f:
        boxes=[]
        pos=0
        while pos<path.stat().st_size:
            sz,tag=struct.unpack('>I4s',f.read(8))
            if sz==1:sz=struct.unpack('>Q',f.read(8))[0]
            demand(sz>7,tag)
            boxes.append(tag)
            pos+=sz
            f.seek(pos)
        demand(boxes.index(b'moov')<boxes.index(b'mdat') and pos==path.stat().st_size,path.name)
    return dict(file=path.name,sha256=sha(path),bytes=path.stat().st_size,width=w,height=w//2,frames=seconds*FPS,
                seconds=seconds,aac_hz=int(a['sample_rate']),chapters=len(chapters),
                captions=[l for l,_,_ in expected],keys=len(keys),cuts_on_keys=len(want & keys))

def audio_check(path,wav,seconds):
    sum_ref=sum_err=dot=power=0.
    correlations=[]
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:a:0',
        '-c:a','pcm_f32le','-f','f32le','pipe:1']
    with sf.SoundFile(wav) as x, sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for i in range(seconds):
            ref=x.read(48000,dtype='float64')
            signal=np.frombuffer(proc.stdout.read(48000*8),dtype='<f4').reshape(-1,2).astype('float64')
            demand(ref.shape==signal.shape==(48000,2),(path,i))
            p=float(np.sum(ref*ref));q=float(np.sum(signal*signal));v=float(np.sum(signal*ref))
            if p>1e-4:correlations.append((v/max(1e-16,math.sqrt(p*q)),i))
            sum_ref+=p
            power+=q
            dot+=v
            sum_err+=float(np.sum((signal-ref)**2))
        pad=len(proc.stdout.read())//8
        demand(proc.wait()==0 and 0<=pad<1024,(path,pad))
    snr=10*math.log10(sum_ref/max(sum_err,1.e-25))
    correlation=dot/math.sqrt(sum_ref*power)
    demand(snr>19. and correlation>.99 and min(correlations)[0]>.955,('Signal mismatch',path,snr,correlation,min(correlations)))
    return dict(samples=seconds*48000,decoded_snr_db=round(snr,3),correlation=round(correlation,7),
                worst_second=round(min(correlations)[0],7),decoded_encoder_padding=pad,levels=loudness(path))

def verify_ink(path,w,lines,frames):
    # Render the expected masks separately. At the final frame before,
    # first frame of, last frame of, and first frame after each subtitle
    # the shape must either be absent or have distinct fill and outline.
    seen=0
    top=w//2-2*round(w*.0407)
    observations={}
    tests=[]
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        folder=Path(temp)
        lettering(folder,w,lines,frames)
        masks=sorted(folder.glob('caption-*.png'))
        masks=[file for file in masks if np.asarray(Image.open(file))[:,:,3].max()>127]
        demand(len(masks)==len(lines),'Caption sheets')
        for c,p in zip(lines,masks):
            strip=np.asarray(Image.open(p))
            high=(strip[:,:,3]>=215)&(strip[:,:,1]>205)
            low=(strip[:,:,3]>=215)&(strip[:,:,1]<60)
            demand(np.sum(high)>15 and np.sum(low)>15,c['id'])
            light=np.nonzero(high.ravel())[0]
            dark=np.nonzero(low.ravel())[0]
            for f,on in [(c['in']-1,False),(c['in'],True),(c['out']-1,True),(c['out'],False)]:
                demand(0<=f<frames,(c,f))
                observations.setdefault(f,[]).append((c['id'],on,light,dark))
        with av.open(str(path)) as film:
            v=film.streams.video[0]
            v.thread_count=3
            for frame in film.decode(v):
                i=seen
                seen+=1
                demand(frame.pts*frame.time_base==Fraction(i,FPS),(path,i))
                if i not in observations:continue
                y=frame.planes[0]
                data=np.frombuffer(y,dtype=np.uint8).reshape(-1,y.line_size)[top:,:w].ravel()
                for key,on,light,dark in observations[i]:
                    contrast=float(np.mean(data[light])-np.mean(data[dark]))
                    demand(contrast>62 if on else contrast<45,('Caption edge',key,i,on,contrast))
                    tests.append([key,i,on,round(contrast,3)])
    demand(seen==frames and len(tests)==len(lines)*4,path.name)
    return dict(captions=len(lines),boundaries=len(tests),minimum_contrast=min(t[3] for t in tests if t[2]),
         maximum_background=max(t[3] for t in tests if not t[2]))

def sample():
    s=NEW['pact']
    a=START[s.slug]*FPS
    lines=[dict(c,**{'in':c['in']-a,'out':c['out']-a}) for c in cues() if c['shot']=='pact']
    data=probe(EARLY,s.seconds,1440)
    data['ink']=verify_ink(EARLY,1440,lines,s.count)
    print('Excerpt',data['ink'],flush=True)
    return data
def major(c,draft):
    src=WORK/'dailies'/c.movie.name if draft else c.movie
    track=MASTER if c is LONG else SHORT_WAVE
    raw=probe(src,c.seconds,960 if draft else 2160,c,True)
    raw['sound']=audio_check(src,track,c.seconds)
    print(c.name,raw['sound'],flush=True)
    report=(WORK/'ui' if draft else REVIEW)/(c.name+'-motion.json')
    if not draft or not report.exists() or json.loads(report.read_text())['sha256']!=raw['sha256']:
        cadence(c,src,report)
    raw['cadence']=sha(report)
    return raw
def mobile(c):
    src,w=(STORY_SHARE,1440) if c is STORY else (SHARE,1280)
    raw=probe(src,c.seconds,w,c)
    demand(src.stat().st_size<100_000_000,'Share size')
    raw['ink']=verify_ink(src,w,cues(c),c.frames)
    print(src.name,raw['ink'],flush=True)
    def fingerprint(file):
        h=hashlib.sha256()
        with av.open(str(file)) as f:
            a,=f.streams.audio
            for p in f.demux(a):
                if p.size:h.update(memoryview(p))
        return h.hexdigest()
    raw['audio_packets']=fingerprint(src)
    demand(raw['audio_packets']==fingerprint(c.movie),'Share audio mismatch')
    return raw
def screen(draft=False):
    from minute6 import verify as check_preview
    report=[sample(),check_preview()]
    for c in (STORY,LONG):
        report.append(major(c,draft))
        if not draft:report.append(mobile(c))
    save((WORK/'ui' if draft else REVIEW)/'cinema.json',report)
    return report
if __name__=='__main__':
    if '--excerpt' in sys.argv:print(sample())
    else:screen('--draft' in sys.argv)
