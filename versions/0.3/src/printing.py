"""Single-exposure grading and mastering.

Read 12-bit planar RGB from FFV1. A complete pass must return the exact
encoder-input hashes recorded on set. Every image is graded independently.
Pass first-generation RGB to the H.264 and ProRes encoders in one operation.
"""
import cv2
import numpy as np
from pathlib import Path
from contextlib import contextmanager
import subprocess as sp
import hashlib, time, os
import deliver as lab
from production import WORK, REVIEW, OUTPUT, demand, save, publish, sha, token
from negatives import sequence, take
from story import LAST, LENGTH, FILM, ROOT, FPS, WIDTH, HEIGHT, RIVER, ACTS
from dailies import BYTES,balance,as16

cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)
WEB=OUTPUT/'Paper-Swallow.mp4'
CLEAN=OUTPUT/'Paper-Swallow-Clean.mp4'
MASTER=OUTPUT/'Paper-Swallow.mov'
TRACK=OUTPUT/'Paper-Swallow.wav'
FOLD=WORK/'post'
PLANES=3
SPACE='iec61966-2-1'


def local_path(file):
    return str(Path(file).relative_to(ROOT))


def ffmeta(path,base=False):
    if base:
        label='虹桥一霎'
        sections=[((RIVER[s.slug][0]-1)//FPS, RIVER[s.slug][1]//FPS, s.title)
                  for s in FILM.values() if s.bridge]
        note='清明上河图 · 桥市段 3D 动画 ｜ 船桨修复版'
    else:
        label='纸燕过虹桥'
        sections=[(a,ACTS[i+1][2] if i+1<len(ACTS) else LENGTH,z) for i,(z,e,a) in enumerate(ACTS)]
        note='清明上河图 · 汴河 ｜ 原创三维动画短片'
    info=[';FFMETADATA1','title='+label,'album=汴河 · 0.3','comment='+note,'genre=Animation']
    for j,(a,b,title) in enumerate(sections,1):
        info+=['[CHAPTER]',f'TIMEBASE=1/{FPS}',f'START={a*FPS}',f'END={b*FPS}',
               f'title={j:02}  '+lab.protect(title)]
    publish(path,'\n'.join(info)+'\n')
    return sections


def raw_images(take):
    doc=take.verify()
    chc=hashlib.sha256()
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads:v','3','-i',str(take.can),
         '-map','0:v:0','-an','-threads:v','1','-c:v','rawvideo','-pix_fmt','gbrp12le',
         '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    with sp.Popen(cmd,stdout=sp.PIPE,bufsize=1<<20) as child:
        try:
            for local in range(take.shot.count):
                blob=child.stdout.read(BYTES)
                demand(len(blob)==BYTES,(take.slug,local,len(blob)))
                chc.update(blob)
                yield local,np.frombuffer(blob,dtype='<u2').reshape((3,HEIGHT,WIDTH))
            demand(len(child.stdout.read(1))==0,'Excess frames: '+take.slug)
            child.stdout.close()
            demand(child.wait()==0,take.can)
            demand(chc.hexdigest()==doc['decoded_sha256'],'Decode checksum mismatch: '+take.slug)
        finally:
            if child.poll() is None:
                child.terminate()
                child.stdout.close()
                child.wait()


def grade(planes):
    g,b,r=planes
    colour=cv2.merge((b,g,r)).astype(np.float32)
    colour*=255.0/4095
    return as16(balance(colour))


def coding(mode,out,duration,keys,stream,title):
    args=lab.settings(mode,out,duration,keys,video=stream,transfer=SPACE)
    args[args.index('title=汴河短引 · 原声')]='title='+title
    return args


def command(track,meta,web,master,keys,duration,label):
    conv=lab.CONVERT
    mark='setparams=range=limited:color_primaries=bt709:color_trc='+SPACE+':colorspace=bt709'
    a=conv+',format=yuv420p,'+mark+'[web]'
    b=conv+',format=yuv422p10le,'+mark+'[master]'
    split='[0:v]split=2[a][b];[a]'+a+';[b]'+b if master else '[0:v]'+a
    cmd=[*lab.COMMON,'-xerror','-filter_complex_threads','2','-threads:v','1',*lab.INPUT,
         '-i',str(track),'-f','ffmetadata','-i',str(meta),'-filter_complex',split]
    cmd+=coding('web',web,duration,keys,'[web]',label)
    if master:
        cmd+=coding('mezz',master,duration,keys,'[master]',label)
    return cmd


@contextmanager
def encoder(*args):
    cmd=command(*args)
    with sp.Popen(cmd,stdin=sp.PIPE,bufsize=1<<20) as child:
        try:
            yield child.stdin
            child.stdin.close()
            if child.wait():raise sp.CalledProcessError(child.returncode,cmd)
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait()


def grade_key(negatives,audio,extra=None):
    pkg=['dailies.py','deliver.py','printing.py']
    return token(dict(modules=[sha(ROOT/'src'/m) for m in pkg],take=[n.verify()['sha256'] for n in negatives],
                      soundtrack=sha(audio),extra=extra))


def print_roll(base,web,master,track,overlay=None,policy=None,again=False):
    FOLD.mkdir(parents=True,exist_ok=True)
    web.parent.mkdir(exist_ok=True,parents=True)
    reels=sequence(base)
    duration=70 if base else LENGTH
    keys=[(n.shot.origin-1)//FPS if base else n.shot.start for n in reels]
    title='汴河短引 · 原声' if base else '三声为约 · 原声'
    record=REVIEW/('print-'+web.stem+'.json')
    meta=web.with_suffix('.ffmeta')
    chapters=ffmeta(meta,base)
    temp=FOLD/web.name
    big=FOLD/master.name if master else None
    key=grade_key(reels,track,(sha(meta),policy))
    print('Grade',web.name,key,flush=True)
    if not again and record.is_file() and web.is_file() and (not master or master.is_file()):
        import json
        doc=json.loads(record.read_text())
        if doc['key']==key and doc['web_sha256']==sha(web) and (not master or doc['master_sha256']==sha(master)):
            print('Print checked',web.name,flush=True)
            return doc
    t0=time.monotonic()
    frame=0
    log=[]
    with encoder(track,meta,temp,big,keys,duration,title) as stream:
        for neg,sec in zip(reels,keys,strict=True):
            demand(frame==round(FPS*sec),(neg.slug,sec,frame))
            print('PRINT',neg.slug,frame+1,flush=True)
            start=time.monotonic()
            digest=hashlib.sha256()
            for i,planes in raw_images(neg):
                image=grade(planes)
                if overlay is not None:
                    overlay(frame,image)
                data=memoryview(image).cast('B')
                digest.update(data)
                demand(stream.write(data)==BYTES,'Short input to encoder')
                frame+=1
                if not frame%120: print('FRAME',frame,round(time.monotonic()-t0,2),flush=True)
            log.append(dict(slug=neg.slug,head=sec*FPS+1,tail=frame,source=local_path(neg.meta),
                       grade_sha256=digest.hexdigest(),seconds=round(time.monotonic()-start,3)))
    demand(frame==duration*FPS,frame)
    for f in (temp,big):
        if f:
            probe=lab.probe(f)
            demand(int(probe['streams'][0]['nb_frames'])==frame,f)
            demand(len(probe['chapters'])==len(chapters),'Chapter count: '+f.name)
    temp.replace(web)
    if big: big.replace(master)
    result=dict(frames=frame,rate=FPS,key=key,web=local_path(web),master=local_path(master) if master else None,
               web_sha256=sha(web),master_sha256=sha(master) if master else None,
               seconds=duration,soundtrack=local_path(track),audio_sha256=sha(track),
               previous_frame_weight=0,grade='single-frame, display RGB',cuts=log)
    save(record,result)
    print('PRINTED',web.name,frame,round(time.monotonic()-t0,3),flush=True)
    return result


def restore(again=False):
    lab.check_sound()
    lab.captions()
    doc=print_roll(True,lab.MOVIE,lab.MASTER,lab.WAV,again=again)
    files=[dict(lab.structure(p),sound=lab.decode_sound(p)) for p in (lab.MOVIE,lab.MASTER)]
    save(REVIEW/'restored.json',dict(title='虹桥一霎',frames=doc['frames'],files=files))
    print('Verified',files,flush=True)
    return doc


if __name__=='__main__':
    import sys
    restore('--force' in sys.argv)

