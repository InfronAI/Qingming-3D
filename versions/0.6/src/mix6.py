"""The print mix. The original 54 shots enter the premix
sample-for-sample, then all 98 lines receive a shared centre-channel
pass. Two 24-bit buses reconstruct the final mix exactly. Local dialogue stems stay editable.
"""
from pathlib import Path
import os,sys,json,math,shutil,tempfile
from contextlib import ExitStack
from scipy import signal
from scipy.ndimage import minimum_filter1d,gaussian_filter1d
import numpy as np
import soundfile as sf
from third import *
from production import demand,save,sha,REVIEW,OUTPUT,WORK
from checklines import place,DRY,chosen
from soundstage import room,inspect,edges
from audio.base import rms,db,SR,soften,ease,window,band
from calls6 import business,signals
from ballad6 import score
MASTER=OUTPUT/'Third-Note.wav'
SPLIT=OUTPUT/'stems'
VOICES=SPLIT/'Dialogue.wav'
EFFECTS=SPLIT/'Music-Effects.wav'
OLD=ARCHIVE/'output/stems'
FOREST=ARCHIVE.parent/'0.4/output/stems'
PATHS=(MASTER,VOICES,EFFECTS)
DIGIT=2**23
OLD_PATHS=(ARCHIVE/'output/Qingming.wav',OLD/'Dialogue.wav',OLD/'Music-Effects.wav')
LEVEL={
    'mine':.05,'try':.16,'ants':-.75,'tiny':-4.148,'tease':.174,
    'murmur':-4.26,'unsold':-4.04,'shout':.63,'danger':.341,'move':.428,
    'through':.21,'onlycart':-1.435,'wait':-1.421,'brother':-1.588,
    'yellow':.474,'quiet':.52,'hear':-2.317,'found':.23,'iheard':-.335,
    'hawker':.59,'same':.078,'reluctant':-.96,'missing':-1.213,'voice':-1.066,
    'air':.267,'call':.46,'yes':.47,
}
def ldb(x):
    return round(20*math.log10(max(1.e-7,rms(x))),3)
def read(path,at,n):
    x,r=sf.read(path,start=round(at*SR),frames=n,dtype='float32')
    demand(x.shape==(n,2) and r==SR,(path,at,n))
    return x

def location(s):
    # A fresh section of each appropriate atmosphere. Never insert the
    # wordless crowd cries from the first sound version into the dialogue.
    use={
        'ant':[(8,18.51,-34.2),(4,5.64,-44.4)],
        'pact':[(8,31.16,-34.8),(6,44.48,-41.7),(4,76.11,-42.6)],
        'buyer':[(4,62.86,-32.6),(6,68.13,-35.1),(8,23.18,-40.23)],
        'lane':[(6,111.03,-29.92),(4,133.73,-38.04),(8,123.519,-39.1),(9,196.374,-37.)],
        'listen':[(6,171.161,-31.65),(8,165.112,-39.41),(4,153.337,-36.1)],
        'other':[(6,189.35,-30.61),(8,196.343,-38.7),(9,212.41,-36.8)],
        'answer':[(6,205.777,-29.5),(8,225.61,-38.7),(4,174.848,-40.2),(9,239.32,-37.3)],
        'sale':[(6,250.24,-31.77),(8,263.52,-38.17),(9,250.0,-39.7)],
        'again':[(6,273.26,-33.4),(8,246.41,-37.8),(4,248.271,-44.71)]
    }
    n=s.seconds*SR
    out=np.zeros((n,2),dtype='f')
    for i,at,gain in use[s.slug]:
        x=read(next(FOREST.glob(f'{i:02d}-*.wav')),at,n)
        r=rms(x)
        # Keep the distance between the near and far banks, but avoid
        # lifting very quiet takes, including rests in a stem, into noise.
        if r<.00032:continue
        x*=min(2.97,db(gain)/r)
        if s.slug=='answer':
            t=np.arange(0,n,48)/SR
            reduction={6:24.5,9:23.9,8:4.1,4:2.8}[i]
            y=db(-reduction*window(t,4.549,7.816,11.963,15.37))
            x*=np.interp(np.arange(n),t*SR,y)[:,None].astype('f')
        out+=x
    return out

def pressure(mix):
    # Look ahead on both channels at 4x oversampling. Return to unity
    # slowly enough that the room stays in place between syllables.
    top=np.zeros(len(mix)//48,'f')
    for a in range(0,len(mix),SR):
        b=min(len(mix),a+SR)
        lo=max(0,a-48)
        hi=min(len(mix),b+48)
        x=signal.resample_poly(mix[lo:hi],4,1,axis=0)[(a-lo)*4:(b-lo)*4]
        top[a//48:b//48]=np.max(np.abs(x).reshape(-1,4*48*2),axis=1)
    gain=np.minimum(1.,db(-2.05)/np.maximum(top,.0001))
    def control(n,sigma,origin):
        return gaussian_filter1d(minimum_filter1d(gain,n,mode='nearest',origin=origin),sigma,mode='nearest')
    y=np.minimum(np.minimum(control(19,3.1,-1),control(123,19.2,47)),gain)
    return np.interp(np.arange(len(mix)),np.arange(len(top))*48+24,y).astype('f')[:,None]

def parts(s):
    n=s.seconds*SR
    sounds,points=signals(s)
    sleeves,steps=business(s)
    strings,notes=score(s)
    bed=location(s)
    voices=np.zeros((n,2),'f')
    talks=[]
    for l in ADDED:
        if scene_at(l.at)!=s:continue
        rec=place(l)
        start=rec['first_sample']-START[s.slug]*SR
        x,r=sf.read(DRY/(l.key+'.wav'))
        demand(r==SR and len(x)==rec['samples'],l.key)
        line=room(l,x).astype('f')*db(LEVEL.get(l.key,0.)-.3)
        count=min(len(line),n-start)
        voices[start:start+count]+=line[:count]
        talks.append((l,start,len(x),None))
    d=edges(0,n,talks)
    score_offset={'ant':7.12,'lane':7.27,'pact':6.94,'buyer':7.01,'listen':6.65,
                  'other':7.54,'answer':7.45,'sale':7.08,'again':6.74}[s.slug]
    bed=bed*db(-1.7*d)+strings*db(score_offset-2.87*d)+sleeves*db(1.65-.83*d)+sounds*db(.22)
    # At each splice borrow post-roll / pre-roll from the existing M&E.
    # The two streams at the actual edit have contiguous sample indices.
    pivot=FILM[s.after].end
    for side,length in ((0,.431),(1,.426)):
        size=round(SR*length)
        pos=0 if side==0 else n-size
        x=read(OLD/'Music-Effects.wav',pivot if not side else pivot-size/SR,size)
        theta=np.linspace(0.,math.pi/2,size,dtype='f')
        if side:theta=theta[::-1]
        part=slice(pos,pos+size)
        bed[part]=bed[part]*np.sin(theta[:,None])+x*np.cos(theta[:,None])
        y=read(OLD/'Dialogue.wav',pivot if not side else pivot-size/SR,size)
        # Only carry the sub-audible tail. A future line never speaks
        # until its actual first sample on the new timeline.
        if side:y[:-100]=0.
        else:y[256:]=0.
        width=100 if side else 256
        z=np.linspace(1,0,width,dtype='f')
        if side:y[-width:]*=z[::-1,None]
        else:y[:width]*=z[:,None]
        voices[part]+=y
    voices[-480:]*=np.linspace(1,0,480,dtype='f')[:,None]
    # Protect both the soft reply at the reunion and the half-whisper
    # to the departing cart. Broad ramps straddle whole breaths.
    duck=np.zeros(n//48,dtype='f')
    centres=np.arange(len(duck))/1000.
    for l,a,count,_ in talks:
        z=slice(a,a+count)
        deficit=max(0.,7.12-ldb(voices[z])+ldb(bed[z]))
        if deficit:
            t=a/SR
            out=(a+count)/SR
            curve=window(centres,max(0.,t-.38),t,out,min(s.seconds,out+.637))
            duck=np.maximum(duck,curve*deficit)
    bed*=np.interp(np.arange(n),48*np.arange(len(duck)),db(-duck)).astype('f')[:,None]
    ctrl=pressure(voices+bed)
    voices*=ctrl
    bed*=ctrl
    limits=[]
    for l,start,m,_ in talks:
        z=slice(start,start+m)
        speech=voices[z]
        bg=bed[z]
        limits.append(dict(key=l.key,dialogue=ldb(speech),bed=ldb(bg),
            margin=round(ldb(speech)-ldb(bg),2),db=LEVEL.get(l.key,0.)))
    record=dict(scene=s.slug,start=START[s.slug],seconds=s.seconds,signals=points,actions=steps,score=notes,
            lines=limits,overall=ldb(voices+bed),music_effects=ldb(bed),max_reduction_db=round(float(-20*np.log10(ctrl.min())),3))
    if s.slug=='answer':
        def measure(a,b):
            return ldb(bed[round(a*SR):round(b*SR)])
        record['before']=measure(2.,4.)
        record['hush']=measure(9.876,11.004)
        record['after']=measure(14.,17.25)
    print('MIX',s.slug,'level',record['overall'],'bed',record['music_effects'],'dB','lowest line',min(limits,key=lambda d:d['margin']),flush=True)
    return voices,bed,record

def fixed(data):
    q=np.rint(data*DIGIT)
    demand(np.isfinite(q).all() and np.max(np.abs(q))<DIGIT,'Clipping in stem')
    return q.astype('int32')<<8

def mix():
    chosen()
    SPLIT.mkdir(parents=True,exist_ok=True)
    WORK.mkdir(exist_ok=True)
    demand(shutil.disk_usage(ROOT).free>1_028_000_000,'Not enough space for print mix')
    records=[]
    with tempfile.TemporaryDirectory(dir=WORK,prefix='mix-') as stage:
        stage=Path(stage)
        saved=[stage/p.name for p in PATHS]
        with ExitStack() as stack:
            new=[stack.enter_context(sf.SoundFile(p,'w',SR,channels=2,subtype='PCM_24')) for p in saved]
            old=[stack.enter_context(sf.SoundFile(p)) for p in OLD_PATHS]
            for s in CUT:
                demand(all(f.tell()==START[s.slug]*SR for f in new),s.slug)
                n=s.seconds*SR
                if s.slug in NEW:
                    voice,bg,record=parts(s)
                    records.append(record)
                    a,b=fixed(voice),fixed(bg)
                    tracks=[a+b,a,b]
                    demand(np.max(np.abs(voice+bg))<.84,s.slug)
                    del voice,bg,a,b
                else:
                    demand(all(f.tell()==s.start*SR for f in old),s.slug)
                    tracks=[f.read(n,dtype='int32') for f in old]
                demand(all(len(x)==n for x in tracks) and np.array_equal(tracks[0],tracks[1]+tracks[2]),('Stem sum',s.slug))
                for x,f in zip(tracks,new):f.write(x)
                del tracks
            demand(all(f.tell()==f.frames for f in old),'Original tail')
        from presence6 import surround
        prints=[stage/('print-'+p.name) for p in saved]
        surround(saved,prints)
        for p,dst in zip(prints,PATHS):
            demand(sf.info(p).frames==SECONDS*SR,p)
            p.replace(dst)
    save(REVIEW/'sound.json',dict(hz=SR,channels=2,bits=24,samples=SECONDS*SR,
          cue_fields=['local_seconds','duration','event','gain_db','frame_0','film_sample_0'],
          scenes=records,scene_levels='pre-centre',final_margins='intelligibility.json',sources={f.name:sha(f) for f in OLD_PATHS},
          outputs={str(p.relative_to(ROOT)):sha(p) for p in PATHS}))
    inspect(MASTER)

if __name__=='__main__':mix()
