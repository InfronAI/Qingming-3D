"""Conform from closed H.264 groups. The two cuts use precisely the same
picture packets. No decoder, transition effect or second image compression
is involved. The audio and timed text are separate streams.
"""
from edit6 import *
from captions6 import build
from mix6 import MASTER
from short6 import SHORT_WAVE,splice
import os,sys,heapq,shutil,hashlib,subprocess as sp,av,tempfile
from production import token
SOURCE=ARCHIVE/'output/Qingming.mp4'
PARENT_SHA='b5056c3018c771cabaa3f23a1893d6d156f236efebca78c165d95c61ac884b19'
BASE=Fraction(1,24000)
FF=['ffmpeg','-v','error','-y','-nostdin','-xerror']
LAB=WORK/'lab'
SUBS=[('zh','zho','简体中文'),('en','eng','English'),('cc','zho','中文 · 人物与音效')]
def signature(p):
    return hashlib.sha256(memoryview(p)).hexdigest()
def packets(source):
    return (p for p in source if p.dts is not None and p.size)

def encode_sound(cut):
    LAB.mkdir(exist_ok=True,parents=True)
    audio=MASTER if cut is LONG else SHORT_WAVE
    if cut is STORY:
        state=REVIEW/'story-sound.json'
        info=json.loads(state.read_text()) if state.is_file() else {}
        if not SHORT_WAVE.is_file() or info.get('source')!=sha(MASTER) or info.get('sha256')!=sha(SHORT_WAVE):splice()
    name=LAB/(cut.name+'-tracks.mp4')
    stamp=name.with_suffix('.json')
    inputs=[audio]+[cut.path(l+'.srt') for l,_,_ in SUBS]
    key=token([sha(path) for path in inputs]+[SUBS,320])
    if name.is_file() and stamp.is_file() and json.loads(stamp.read_text())==dict(key=key,sha256=sha(name)):return name
    extra=[]
    for j,(l,code,title) in enumerate(SUBS):
        extra+=['-map',str(j+1)+':s:0',f'-metadata:s:s:{j}','language='+code,
             f'-metadata:s:s:{j}','handler_name='+title,f'-disposition:s:{j}','0']
    tmp=name.with_suffix('.part.mp4')
    sp.run([*FF,*sum((['-i',str(p)] for p in inputs),[]),'-map','0:a:0','-metadata:s:a:0','language=zho',
            *extra,'-c:a','aac','-b:a','320k','-c:s','mov_text','-movie_timescale','24000',str(tmp)],check=True)
    with av.open(str(tmp)) as x:
        a,=x.streams.audio
        demand(a.duration==48000*cut.seconds and a.time_base==Fraction(1,48000),'Audio alignment')
        demand(len(x.streams.subtitles)==len(SUBS),'Missing timed text')
    tmp.replace(name)
    save(stamp,dict(key=key,sha256=sha(name)))
    return name

def check_stream(v,ref=None):
    demand(v.average_rate==FPS and v.time_base==BASE and v.codec_context.name=='h264',v)
    demand((v.width,v.height)==(WIDTH,HEIGHT),(v.width,v.height))
    if ref is not None:demand(ref.codec_context.extradata==v.codec_context.extradata,'H.264 configuration change')
def closed(p,index,tag):
    demand(p.dts==(index-2)*1000 and p.time_base==BASE and p.duration==1000,(tag,index,p.dts,p.duration))
    demand(p.pts%1000==0,(tag,p.pts))
def new_result(s):
    path=WORK/'shots'/(s.slug+'.mp4')
    probe=json.loads((REVIEW/'frames'/(s.slug+'.json')).read_text())
    acting=json.loads((REVIEW/'acting'/(s.slug+'.json')).read_text())
    demand(sha(s.path)==probe['recipe']['scene']==acting['sha256'],s.path)
    demand(sha(path)==probe['media']['sha256'],path)
    demand(probe['recipe']['cuts']==edits(s),s.slug)
    demand(len(probe['frames'])==s.count and probe['frames'][0][0]==START[s.slug]*FPS+1,s.slug)
    for key,h in acting['lines'].items():
        demand(sha(ROOT/'assets/actors/marks'/(key+'.json'))==h,'Changed performance '+key)
    return path

def images(cut,parent,stream,report):
    reference=parent.streams.video[0]
    check_stream(reference)
    demand(reference.frames==7200,'Parent length')
    master=packets(parent.demux(reference))
    for s in CUT:
        slug=s.slug
        added=slug in NEW
        if slug not in cut.order:
            demand(not added,slug)
            for i in range(s.count):
                closed(next(master),s.start*FPS+i,slug)
            continue
        reel=av.open(str(new_result(s))) if added else None
        try:
            if added:
                track=reel.streams.video[0]
                check_stream(track,reference)
                samples=packets(reel.demux(track))
                offset=0
            else:
                samples=master
                offset=s.start*FPS
            start=cut.t[slug]*FPS
            hashes=[None]*s.count
            keys=[]
            size=0
            for i in range(s.count):
                p=next(samples)
                closed(p,offset+i,slug)
                local=p.pts//1000-offset
                demand(0<=local<s.count and hashes[local] is None,('GOP crossed edit',slug,local))
                if i==0:demand(local==0 and p.is_keyframe,('Open cut',slug))
                if p.is_keyframe:keys.append(local)
                p.pts+=(start-offset)*1000
                p.dts+=(start-offset)*1000
                hashes[local]=signature(p)
                size+=p.size
                p.stream=stream
                yield p
            if added:
                demand(next(samples,None) is None and set(edits(s))<=set(keys),('Unexpected frames',slug))
            demand(all(hashes),slug)
            report.append(dict(scene=slug,source='0.6' if added else '0.5',first=start+1,count=s.count,
                bytes=size,sha256=hashes,keyframes=keys))
        finally:
            if reel:reel.close()
    demand(next(master,None) is None,'Extra parent frames')

def other(src,tracks,seconds):
    for p in packets(src.demux()):
        i=p.stream.index
        if i not in tracks or p.pts*p.time_base>=seconds:continue
        p.stream=tracks[i]
        yield p

def timed_text(path):
    # Default to a clean picture even on players which select the first
    # text stream unconditionally. Preserve all in-movie and timing flags.
    with path.open('r+b') as f:
        def boxes(a,b):
            while a+8<=b:
                f.seek(a)
                n=int.from_bytes(f.read(4),'big')
                kind=f.read(4)
                h=8
                if n==1:
                    n=int.from_bytes(f.read(8),'big')
                    h=16
                if not n:n=b-a
                demand(h<=n<=b-a,('Invalid MP4 box',a,b,n))
                yield kind,(a+h,a+n)
                a+=n
        moov=dict(boxes(0,path.stat().st_size))[b'moov']
        seen=0
        for kind,span in boxes(*moov):
            if kind!=b'trak':continue
            track=dict(boxes(*span))
            media=dict(boxes(*track[b'mdia']))
            f.seek(media[b'hdlr'][0]+8)
            if f.read(4)!=b'sbtl':continue
            address=track[b'tkhd'][0]+3
            f.seek(address)
            flag=f.read(1)[0]
            demand(flag in (2,3),flag)
            f.seek(address)
            f.write(bytes([flag&~1]))
            seen+=1
        demand(seen==len(SUBS),seen)

def assemble(cut,src,audio,target):
    report=[]
    opt=dict(movflags='+faststart+write_colr',video_track_timescale='24000',movie_timescale='24000')
    with av.open(str(src)) as base,av.open(str(audio)) as sound,av.open(str(target),'w',format='mp4',options=opt) as dest:
        dest.metadata.update(dict(title=cut.title,album='汴河 · 0.6',genre='Animation',comment=NOTE))
        dest.set_chapters(cut.chapters())
        video=dest.add_stream_from_template(base.streams.video[0])
        video.time_base=BASE
        video.metadata['language']='und'
        others={}
        for s in sound.streams:
            if s.type not in ('audio','subtitle'):continue
            t=dest.add_stream_from_template(s)
            t.time_base=s.time_base
            t.metadata.update(s.metadata)
            t.disposition=1 if s.type=='audio' else 0
            if s.type=='audio':t.metadata.update(dict(language='zho',handler_name='普通话 · 立体声'))
            others[s.index]=t
        events=heapq.merge(images(cut,base,video,report),other(sound,others,cut.seconds),key=lambda p:p.dts*p.time_base)
        for p in events:dest.mux(p)
    timed_text(target)
    return report

def verify(cut,path,report):
    expect=[h for s in report for h in s['sha256']]
    demand(len(expect)==cut.frames and len(report)==len(cut.scenes),'Frame ledger')
    seen=set()
    with av.open(str(path)) as x:
        v,=x.streams.video
        a,=x.streams.audio
        check_stream(v)
        demand(v.frames==cut.frames and v.duration==cut.frames*1000 and v.start_time==0,'Video clock')
        demand(a.time_base==Fraction(1,48000) and a.duration==cut.seconds*48000 and a.start_time==0,'Audio clock')
        demand(len(x.streams.subtitles)==len(SUBS),'Text streams')
        demand([round(y['start']*y['time_base']*FPS) for y in x.chapters()]==[y['start'] for y in cut.chapters()],'Chapters')
        for i,p in enumerate(packets(x.demux(v))):
            closed(p,i,'final')
            f=p.pts//1000
            demand(0<=f<cut.frames and f not in seen and expect[f]==signature(p),('Packet changed',f))
            seen.add(f)
    demand(len(seen)==cut.frames,'Missing picture samples')

def master(cut):
    demand(sha(SOURCE)==PARENT_SHA,'0.5 print changed')
    data=encode_sound(cut)
    demand(shutil.disk_usage(ROOT).free>(1_811_000_000 if cut is LONG else 981_000_000),'Insufficient free space')
    with tempfile.TemporaryDirectory(dir=LAB,prefix='assemble-') as home:
        dest=Path(home)/cut.movie.name
        report=assemble(cut,SOURCE,data,dest)
        verify(cut,dest,report)
        printed=dict(parent=PARENT_SHA,frames=cut.frames,seconds=cut.seconds,film=sha(dest),audio=sha(data),
            bytes=dest.stat().st_size,samples=report)
        save(REVIEW/(cut.name+'-packets.json'),printed)
        dest.replace(cut.movie)
    print('Verified',cut.movie,cut.frames,printed['bytes'],flush=True)
    return printed

if __name__=='__main__':
    build()
    for c in (STORY,LONG):
        if '--story' in sys.argv and c!=STORY:continue
        if '--long' in sys.argv and c!=LONG:continue
        if '--sound' in sys.argv:print(encode_sound(c),flush=True)
        else:master(c)
