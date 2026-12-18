"""Final dialogue pass, including the passers-by. Use just enough centre
reinforcement to preserve consonants in a mono fold-down. A broad dip in
the band occupied by speech leaves the bass of the cart and river intact.
"""
from pathlib import Path
from contextlib import ExitStack
import json,sys
import numpy as np
import soundfile as sf
from scipy.signal import sosfiltfilt,butter
from production import REVIEW,WORK,ROOT,save,demand
from third import LINES,SECONDS,ADDED
from audio.base import db,rms,SR,window
from checklines import place,DRY

def bp(x,lo,hi):
    return sosfiltfilt(butter(2,(lo,hi),'bandpass',fs=SR,output='sos'),x,axis=0).astype('f')
def loud(x):
    return 20.*np.log10(rms(x))
def mid(x):
    return .5*(x[:,0]+x[:,1])
def surround(paths,print_files):
    from mix6 import pressure,fixed
    metadata=[]
    # Read events by sample address, not shot: several calls continue
    # over a cut to the person answering them.
    bounds=[]
    drop=np.zeros(SECONDS*1000,'f')
    colour=np.zeros_like(drop)
    with sf.SoundFile(paths[1]) as va,sf.SoundFile(paths[2]) as bg:
        for l in LINES:
            m=place(l)
            a=m['first_sample']
            n=m['samples']
            va.seek(a)
            bg.seek(a)
            spoken=mid(va.read(n,dtype='float32'))
            music=mid(bg.read(n,dtype='float32'))
            solo=sf.read(DRY/(l.key+'.wav'),dtype='float32')[0]
            ratio=rms(spoken)/rms(solo)
            fill=.36 if l.key not in ('hear','hot','ripple') else .13
            if l.key in ('yourturn','air','rope','wheel'):fill=.51
            v=spoken*(1.-fill)+solo*ratio*fill
            v+=.168*bp(v,920,4910)
            opened=music-.422*bp(music,471,4760)
            target=11.2 if l.key not in ('air','yourturn','rope','coil','wheel') else 13.07
            loss=max(1.95,target-loud(v)+loud(opened))
            if l.key=='hear':loss=.41
            bounds.append((a,n,ratio,fill,l))
            f=a/SR
            g=(a+n)/SR
            lo=max(0,int(1000*f)-401)
            hi=min(len(drop),int(1000*g)+707)
            t=np.arange(lo,hi)/1000.
            fade=window(t,f-.373,f-.025,g+.037,g+.647)
            drop[lo:hi]=np.maximum(drop[lo:hi],loss*fade)
            colour[lo:hi]=np.maximum(colour[lo:hi],fade)
    with ExitStack() as stack:
        src=[stack.enter_context(sf.SoundFile(p)) for p in paths[1:]]
        dst=[stack.enter_context(sf.SoundFile(p,'w',SR,channels=2,subtype='PCM_24')) for p in print_files]
        for i in range(0,SECONDS*SR,10*SR):
            a=max(i-SR,0)
            b=min(SECONDS*SR,i+11*SR)
            for f in src:f.seek(a)
            voice,music=(f.read(b-a,dtype='float32') for f in src)
            for start,n,ratio,fill,l in bounds:
                if start>=b or start+n<=a:continue
                lo=max(start,a)
                hi=min(b,start+n)
                solo=sf.read(DRY/(l.key+'.wav'),start=lo-start,frames=hi-lo,dtype='float32')[0]
                target=voice[lo-a:hi-a]
                # A 20 ms taper preserves the room return of each line.
                u=np.arange(lo-start,hi-start)
                amount=window(u,0,960,n-1248,n)*fill
                target+=amount[:,None]*(ratio*solo[:,None]-target)
            voice+=.168*bp(voice,920,4910)
            x=np.arange(a,b)
            y=np.arange(a//48,b//48+1)
            soft=np.interp(x,y*48,np.take(colour,y,mode='clip')).astype('f')[:,None]
            trim=np.interp(x,y*48,np.take(drop,y,mode='clip')).astype('f')[:,None]
            music-=.422*soft*bp(music,471,4760)
            music*=db(-trim)
            ctrl=pressure(voice+music)
            portion=slice(i-a,min(i+10*SR,b)-a)
            v=fixed((voice*ctrl)[portion])
            m=fixed((music*ctrl)[portion])
            demand(np.max(np.abs(v.astype('int64')+m))<2**31,'Sum overflow')
            for layer,writer in zip((v+m,v,m),dst):writer.write(layer)
    with sf.SoundFile(print_files[1]) as va,sf.SoundFile(print_files[2]) as bg:
        for a,n,ratio,fill,line in bounds:
            for f in [va,bg]:f.seek(a)
            v=va.read(n,dtype='float32')
            m=bg.read(n,dtype='float32')
            metadata.append(dict(key=line.key,centre=fill,gain=round(ratio,6),fresh=line in ADDED,
                dialogue=round(loud(v),3),bed=round(loud(m),3),margin=round(loud(v)-loud(m),3),
                mono_margin=round(loud(mid(v))-loud(mid(m)),3)))
    print('Lowest speech margin',min(metadata,key=lambda x:x['margin']),flush=True)
    save(REVIEW/'intelligibility.json',metadata)

if __name__=='__main__':
    from mix6 import PATHS
    into=[WORK/('test-'+p.name) for p in PATHS]
    surround(PATHS,into)
