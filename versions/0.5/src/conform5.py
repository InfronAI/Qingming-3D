"""Conform the 24 changed passages to the 300 s picture, on packet boundaries.
Image samples with their original closed GOPs are never decoded or filtered
during assembly. Program audio and caption tracks are independent.
"""
import os,sys,shutil,heapq,hashlib,json,tempfile
from pathlib import Path
import subprocess as sp
from fractions import Fraction
import av
from production import ROOT,WORK,OUTPUT,REVIEW,demand,save,sha,publish
from ensemble import *
from story import LAST,LENGTH
import subtext
BASE=Fraction(1,24000)
FF=['ffmpeg','-nostdin','-v','error','-y','-xerror']
LAB=WORK/'lab'
SOUND=LAB/'dialogue.mp4'
GEN={'title':subtext.LABEL,'album':'汴河 · 0.5','comment':subtext.NOTE,'genre':'Animation'}
def prepare_sound():
    LAB.mkdir(parents=True,exist_ok=True)
    subtext.build()
    inputs=[MIX,OUTPUT/'Qingming.zh.srt',OUTPUT/'Qingming.en.srt']
    meta=SOUND.with_suffix('.json')
    stamps=[sha(s) for s in inputs]
    if SOUND.exists() and meta.exists() and json.loads(meta.read_text())==dict(files=stamps,sha256=sha(SOUND)):return
    temp=SOUND.with_suffix('.part.mp4')
    print('Encoding stereo master and subtitles',flush=True)
    sp.run([*FF,*sum((['-i',str(i)] for i in inputs),[]),'-map','0:a:0','-map','1:s:0','-map','2:s:0',
          '-c:a','aac','-b:a','320k','-c:s','mov_text','-metadata:s:a:0','language=zho',
          '-metadata:s:s:0','language=zho','-metadata:s:s:1','language=eng',
          '-metadata:s:s:0','handler_name=简体中文','-metadata:s:s:1','handler_name=English',
          '-disposition:s:0','0','-disposition:s:1','0','-movie_timescale','24000',str(temp)],check=True)
    with av.open(str(temp)) as src:
        a,=src.streams.audio
        demand(a.duration==14400000 and a.time_base==Fraction(1,48000),a)
        demand(len(src.streams.subtitles)==2,'Caption tracks')
    temp.replace(SOUND)
    save(meta,dict(files=stamps,sha256=sha(SOUND)))
def verify_parent(ext):
    p=PARENT_PRINT if ext=='mp4' else PARENT_MASTER
    signatures={line[66:]:line[:64] for line in (PARENT/'output/SHA256SUMS').read_text().splitlines()}
    demand(sha(p)==signatures[p.name],('Changed source material',p))
    return p
def valid(packets):
    for p in packets:
        if p.dts is None or not p.size:continue
        yield p
def sig(p):
    return hashlib.sha256(memoryview(p)).hexdigest()
def vcheck(x,ext,ref=None):
    demand((x.width,x.height)==(WIDTH,HEIGHT) and x.time_base==BASE and x.average_rate==24,(x,x.time_base))
    demand(x.codec_context.name==TRACKS[ext],x)
    if ref is not None:
        demand(x.codec_context.extradata==ref.codec_context.extradata,'Codec configuration changed')
def stamp(p,index,clip,ext):
    delay=2 if ext=='mp4' else 0
    demand(p.time_base==BASE and p.duration==1000,(clip,index,p.time_base,p.duration))
    demand(p.dts==(index-delay)*1000,(clip,p.dts,index))
    demand(p.pts%1000==0,(clip,index,p.pts))
def images(parent,stream,ext,replace,log,shots):
    ref=parent.streams.video[0]
    vcheck(ref,ext)
    demand(ref.frames==LAST,ref.frames)
    source=valid(parent.demux(ref))
    for s in shots:
        count=s.count
        first=s.first-1
        switch=s.slug in replace
        alt=av.open(str(media(s,ext))) if switch else None
        try:
            if alt:
                avs=alt.streams.video[0]
                vcheck(avs,ext,ref)
                inserts=valid(alt.demux(avs))
            packet_bytes=0
            keys=[]
            pictures=[None]*count
            for i in range(count):
                p=next(source)
                stamp(p,first+i,s.slug,ext)
                demand(first*1000<=p.pts<(first+count)*1000,('Parent GOP crosses a cut',s.slug,p.pts))
                if not i:demand(p.is_keyframe and p.pts==first*1000,('Cut is not independently seekable',s.slug))
                if switch:
                    p=next(inserts)
                    stamp(p,i,s.slug,ext)
                    p.pts+=first*1000
                    p.dts+=first*1000
                pos=p.pts//1000-first
                demand(0<=pos<count and pictures[pos] is None,(s.slug,i,pos))
                if i==0:demand(p.is_keyframe and pos==0,s.slug)
                if p.is_keyframe:keys.append(pos)
                pictures[pos]=sig(p)
                packet_bytes+=p.size
                p.stream=stream
                yield p
            if alt:demand(next(inserts,None) is None,s.slug)
            demand(all(pictures),s.slug)
            log.append(dict(shot=s.slug,first=s.first,count=count,source='0.5' if switch else '0.4',
                keyframes=keys if ext=='mp4' else 'intra',bytes=packet_bytes,sha256=pictures))
        finally:
            if alt:alt.close()
    if shots[-1].last==LAST:demand(next(source,None) is None,'Unexpected tail')
def other(src,streams,till):
    for p in valid(src.demux()):
        i=p.stream.index
        if i not in streams:continue
        if p.pts*p.time_base>=till:continue
        if p.stream.codec_context.name=='pcm_s24le' and p.pts+p.duration>48000*till:
            # A truncated rehearsal may end inside a PCM buffer.
            n=48000*till-p.pts
            q=av.Packet(bytes(p)[:n*6])
            q.time_base=p.time_base
            q.pts=p.pts
            q.dts=p.dts
            q.duration=n
            p=q
        p.stream=streams[i]
        yield p
def optional_tracks(path):
    # The MOV muxer enables the first track of every media type, even
    # when its input disposition is zero. Clear track_enabled on 'sbtl'
    # only. Keep track_in_movie, the timed-text payload and all offsets.
    with open(path,'r+b') as f:
        def boxes(a,b):
            while a+8<=b:
                f.seek(a)
                n=int.from_bytes(f.read(4),'big')
                kind=f.read(4)
                size=8
                if n==1:
                    n=int.from_bytes(f.read(8),'big')
                    size=16
                if n==0:n=b-a
                demand(size<=n<=b-a,(a,b,n))
                yield kind,(a+size,a+n)
                a+=n
        moov=dict(boxes(0,path.stat().st_size))[b'moov']
        ids=[]
        for kind,span in boxes(*moov):
            if kind!=b'trak':continue
            track=dict(boxes(*span))
            hdlr=dict(boxes(*track[b'mdia']))[b'hdlr']
            f.seek(hdlr[0]+8)
            if f.read(4)!=b'sbtl':continue
            off=track[b'tkhd'][0]+3
            f.seek(off)
            flag=f.read(1)[0]
            demand(flag in (2,3),flag)
            ids.append(off)
        demand(len(ids)==2,ids)
        for off in ids:
            f.seek(off)
            f.write(bytes([2]))
def conform(parent,dest,sound,ext,replace,shots):
    log=[]
    flags='+faststart+write_colr'
    opts={'movflags':flags,'video_track_timescale':'24000','movie_timescale':'24000'}
    with av.open(str(parent)) as base, av.open(str(sound)) as studio, av.open(str(dest),'w',format=ext,options=opts) as out:
        out.metadata.update(GEN)
        chapters=subtext.chapters()
        end=shots[-1].end
        chapters=[dict(c,end=min(c['end'],end*FPS)) for c in chapters if c['start']<end*FPS]
        out.set_chapters(chapters)
        video=out.add_stream_from_template(base.streams.video[0])
        video.time_base=BASE
        video.metadata['language']='und'
        pins={}
        for s in studio.streams:
            if s.type not in ('audio','subtitle'):continue
            t=out.add_stream_from_template(s)
            t.time_base=s.time_base
            t.metadata.update(s.metadata)
            if s.type=='audio':
                t.metadata.update({'language':'zho','handler_name':'普通话 · 立体声'})
                t.disposition=1
            else:t.disposition=0
            pins[s.index]=t
        vid=images(base,video,ext,replace,log,shots)
        snd=other(studio,pins,end)
        for p in heapq.merge(vid,snd,key=lambda p:p.dts*p.time_base):
            out.mux(p)
    if ext=='mp4':optional_tracks(dest)
    return log
def audit(path,ext,log,frames=LAST):
    # Independent, second pass through the finished index. Compare by
    # presentation time, including the exact bytes of every oar frame.
    expected=[h for s in log for h in s['sha256']]
    demand(frames==len(expected),len(expected))
    done=set()
    with av.open(str(path)) as src:
        video,=src.streams.video
        vcheck(video,ext)
        demand(video.frames==frames and video.duration==frames*1000 and video.start_time==0,'Duration')
        demand([round(c['start']*c['time_base']*24) for c in src.chapters()]==
          [c['start'] for c in subtext.chapters() if c['start']<frames],src.chapters())
        if frames==LAST:
            a,=src.streams.audio
            demand(a.time_base==Fraction(1,48000) and a.duration==14400000 and a.start_time==0,(a,a.time_base,a.duration,a.start_time))
            demand(a.codec_context.name==('aac' if ext=='mp4' else 'pcm_s24le'),a.codec_context.name)
            demand(len(src.streams.subtitles)==(2 if ext=='mp4' else 0),src.streams)
            demand(not any(int(s.disposition)&1 for s in src.streams.subtitles),'Subtitle default')
        for i,p in enumerate(valid(src.demux(video))):
            stamp(p,i,'release',ext)
            n=p.pts//1000
            demand(n not in done and 0<=n<frames and expected[n]==sig(p),(i,n))
            done.add(n)
    demand(len(done)==frames,'Missing pictures')
def ready(ext,rehearse):
    parent=verify_parent(ext)
    replace={k for k in CHANGED if complete(FILM[k])}
    if not rehearse:demand(replace==set(CHANGED),('Waiting on prints',set(CHANGED)-replace))
    return parent,replace
def make(ext,rehearse=False):
    LAB.mkdir(parents=True,exist_ok=True)
    if ext=='mp4':prepare_sound()
    parent,replace=ready(ext,rehearse)
    shots=list(FILM.values())
    if rehearse and ext=='mov':shots=shots[:3]
    total=shots[-1].last
    dest=LAB/('try.'+ext) if rehearse else OUTPUT/('Qingming.'+ext)
    sound=SOUND if ext=='mp4' else MIX
    est=(parent.stat().st_size*total/LAST)*1.10+1_300_000_000
    demand(shutil.disk_usage(ROOT).free>est,('Free space required',round(est/1024**3,2)))
    with tempfile.TemporaryDirectory(dir=LAB) as temp:
        tmp=Path(temp)/dest.name
        print('Mux',dest.name,len(replace),'replacements',total,'pictures',flush=True)
        ledger=conform(parent,tmp,sound,ext,replace,shots)
        audit(tmp,ext,ledger,total)
        if ext=='mov' and not rehearse:
            aud=['ffmpeg','-v','error','-xerror','-i',str(tmp),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']
            raw=sp.check_output(aud)
            aud[5]=str(MIX)
            demand(raw==sp.check_output(aud),'PCM payload changed')
        tmp.replace(dest)
    doc=dict(picture_samples=total,time_base='1/24000',original=sha(parent),voice_track=sha(MIX),
      source_packets=sum(r['count'] for r in ledger if r['source']=='0.4'),
      new_packets=sum(r['count'] for r in ledger if r['source']=='0.5'),bytes=dest.stat().st_size,
      sha256=sha(dest),packets=ledger)
    save((LAB if rehearse else REVIEW)/('packets-'+ext+'.json'),doc)
    print('VERIFIED',dest,doc['bytes'],doc['sha256'])
if __name__=='__main__':
    for ext in (x for x in sys.argv[1:] if x in TRACKS):
        make(ext,'--test' in sys.argv)

