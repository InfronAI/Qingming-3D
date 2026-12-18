"""0.5 dialogue rebalance on the 48 kHz V4 timeline.
Small IRs in metres/time approximate direct, reflected and scattered sound
for the listener's position in each scene. Work in sample coordinates.
"""
from pathlib import Path
import json, sys, os, subprocess as sp, argparse, zlib
import math
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
from libretto import LINES,BRIDGE_LINES
from production import ROOT,WORK,OUTPUT,REVIEW,sha,save,demand

SR=48000
DRY=ROOT/'assets/actors'
SOURCE=ROOT.parent/'0.4'/'output'/'stems'
PREVIEW=REVIEW/'progress'
STEMS=OUTPUT/'stems'
WORKMIX=WORK/'mix'
# Gain, high frequency cut-off, reflection delay, reflected depth, RT60
ROOMS={
 'rail':    ( .0, 8300, .032, .206,.68),
 'river':   (-.2, 7650, .046, .248,.82),
 'wood':    ( .1, 7100, .019, .386,.86),
 'deck':    ( .1,10000, .020, .146,.46),
 'quay':    (-.2, 9240, .026, .180,.54),
 'far':     (-2., 6090, .053, .350,.90),
 'lane':    (-1., 8140, .024, .126,.52),
 'shelter': (-.3, 9300, .017, .220,.59),
 'country': (-.4, 9570, .033, .096,.41),
 'street':  (-.9, 8400, .026, .200,.67),
 'near':    (-.65,10300,.012, .084,.42),
 'well':    (-.3, 9660, .016, .184,.54),
 'store':   (-.3, 9460, .015, .205,.56),
}
ADJUST={'mast':-.3,'here':.6,'hold':1.,'down':1.1,'thanks':-.15,'safe':-1.5,
    'farewell':-.68,'soft':-1.65,'rope':-.1}
# Channel no -> duck in dB under dialogue. Channel 07 in the earlier film
# contained nonverbal calls. Retire them completely before adding voices.
DUCK={1:7.6,2:7.9,3:5.6,4:2.9,5:2.4,6:4.5,8:2.,9:2.3,10:4.8}
def scale(db):return 10.**(db/20.)
def low(x,freq):return sosfilt(butter(2, freq,fs=SR,output='sos'),x)
def room(line,x):
    db,hz,wall,depth,decay=ROOMS[line.space]
    x=low(x,hz)
    rng=np.random.default_rng(zlib.crc32(line.key.encode('ascii')))
    duration=round(SR*(decay+.14))
    times=np.arange(duration)/SR
    # Shared early returns and diffuse, independent late scattering.
    anchor=low(rng.normal(size=duration),4350)
    sound=[]
    pan=line.pan
    for side in [-1,1]:
        # A few samples of interaural delay at off-axis positions, in
        # addition to amplitude panning. Keep compatibility with mono.
        itd=round(max(0,-side*pan)*.00032*SR)
        dry=np.zeros(duration)
        dry[itd]=math.sqrt(1.+side*.76*pan)
        ir=np.zeros(duration)
        for i,(u,g) in enumerate([(1,.63),(1.52,-.38),(2.41,.32),(3.3,.17)]):
            sec=u*wall+side*(.0011 if i%2 else -.00132)*(1.+.33*pan)
            ir[round(SR*sec)]=g
        tail=(.67*low(rng.normal(size=duration),3640)+.33*anchor)
        tail*=np.minimum(1,np.maximum((times-wall*1.4)/.018,0))*np.exp(-6.91*times/decay)
        ir=low(ir,5440)+.57*tail/np.linalg.norm(tail)
        sound.append(fftconvolve(x,dry+depth*ir))
    out=np.stack(sound,axis=-1)
    return out*scale(db+ADJUST.get(line.key,0)+.6)

def prepare(lines):
    events=[]
    for line in lines:
        info=json.loads((DRY/'marks'/(line.key+'.json')).read_text())
        p=DRY/(line.key+'.wav')
        demand(info['actor']==line.actor and line.at==info['at'] and info['words']==line.words and sha(p)==info['recording'],line.key)
        x,r=sf.read(p)
        demand(r==SR and len(x)==info['samples'],line.key)
        events.append((line,info['first_sample'],len(x),room(line,x).astype('f')))
    return sorted(events,key=lambda a:a[1])

def contour(t,a,b):
    f=np.minimum(np.clip((t-a+.38)/.32,0,1),np.clip((b+.765-t)/.705,0,1))
    return f*f*(3.-2*f)
def edges(frame,cnt,events):
    p=(frame+np.arange(-20,cnt+52,48))/SR
    h=np.zeros_like(p)
    for _,start,n,_ in events:
        if start<frame+cnt+SR and start+n>frame-SR:
            h=np.maximum(h,contour(p,start/SR,(start+n)/SR))
    return np.interp(np.arange(cnt),p*SR-frame,h)[:,None].astype('f')
# Trim only the bed under brief calls in noisier parts of the river and
# the street. A single smooth envelope across the two hauling responses
# prevents the water pumping when a partner takes over.
ROOM_FOR_WORDS={
 'where':.94,'soft':1.78,'heard':2.53,'heave':2.43,'ho':1.65,
 'catch':1.82,'furl':.87,'wheel':.75,'close':1.97,'watch':.6,
 'see':2.36,'pass':2.76,'makeway':.48,'letting':.83
}
def emphasis(frame,cnt,events):
    p=(frame+np.arange(-24,cnt+56,48))/SR
    h=np.zeros_like(p)
    for line,start,n,_ in events:
        extra=ROOM_FOR_WORDS.get(line.key)
        if extra and start<frame+cnt+SR and start+n>frame-SR:
            h=np.maximum(h,extra*contour(p,(start/SR)-.11,(start+n)/SR+.08))
    return np.interp(np.arange(cnt),p*SR-frame,h)[:,None].astype('f')
def porcelain():
    """The unglazed foot slides, stops, then the customer lifts the cup."""
    rng=np.random.default_rng(1781)
    t=np.arange(int(1.74*SR))/SR
    def noise(f):
        y=sosfilt(butter(2,f,btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))
        return y/y.std()
    tau=2*np.pi
    s=np.clip((t-.043)/1.034,0,1)
    friction=4*s*(1-s)
    jitter=np.interp(t,t[::700],rng.uniform(.21,1.,len(t[::700])))
    y=friction*jitter*(.009*noise((121,487))+.0056*noise((722,1533))+.0022*noise((2320,4813)))
    for at,a in ((.029,.011),(1.07,.012),(1.312,.010)):
        u=np.maximum(0,t-at)
        onset=np.minimum(1,u/.0023)
        y+=a*onset*(.83*np.exp(-u*22)*np.sin(tau*u*628)+.94*np.exp(-u*13)*np.sin(tau*u*1791)
              +.38*np.exp(-u*27)*np.sin(tau*u*2889)+.78*np.exp(-u*135)*noise((834,5038)))
    pan=-.086+.31*s*s*(3-2*s)
    return np.stack([y*(1-pan),y*(1+pan)],axis=-1).astype('f')
def trickle():
    """Spout, short free fall and a rising resonance from the filling bowl."""
    rng=np.random.default_rng(1416)
    t=np.arange(round(2.378*SR))/SR
    tau=2*np.pi
    def noise(f):
        y=sosfilt(butter(2,f,btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))
        return y/y.std()
    def air(u):
        rise=np.clip(u/.139,0,1)
        fall=np.clip((1.824-u)/.232,0,1)
        return np.sqrt(rise*fall)
    z=t-.223
    p=np.clip(z/1.788,0,1)
    y=air(t)*(.0027*noise((220,710))+.0015*noise((1516,3351)))
    # Very short individual bubble resonances with a longer, rising air column.
    y+=air(z)*(.0037*noise((685,1899))+.0025*noise((2300,6052)))
    y+=.0048*air(z)*np.sin(tau/SR*np.cumsum(779+496*p**1.6+noise((10,68))*56))*noise((13,118))
    def bubble(q,f,g,d):
        a=round(q*SR)
        u=t[:min(len(t)-a,round(6*d*SR))]
        y[a:a+len(u)]+=g*np.minimum(1,u/.0011)*np.exp(-u/d)*np.sin(tau*f*u*(1+u*(1.73+2.2*rng.random())))
    for i in range(382):
        q=.23+1.774*rng.random()
        f=(918+397*p[round(q*SR)])*rng.lognormal(0,.484)
        bubble(q,f,rng.uniform(.005,.023)*air(q-.223),rng.uniform(.004,.017))
    for q,f,a in [(.197,517,.022),(.328,802,.019),(.692,550,.014),(.745,462,.013),
                  (1.114,637,.02),(1.769,654,.021),(1.923,925,.019),(2.009,1310,.024),(2.132,1672,.019)]:
        bubble(q,f,a,.022)
    # Uneven fine stream. Mild slap reflected back from the wall behind.
    y*=np.interp(t,t[::1200],rng.uniform(.74,1.16,len(t[::1200])))
    return np.stack([y+.19*np.roll(y,827),y+.14*np.roll(y,1042)],axis=-1).astype('f')
CUP=porcelain()
POUR=1.317*trickle()
def bed(frame,cnt,events):
    h=edges(frame,cnt,events)
    timed=frame<292*SR and frame+cnt>264*SR
    if timed:
        t=(frame+np.arange(cnt))/SR
        trim=(22.6*contour(t,265.63,268.47)+5.4*contour(t,281.07,290.81))[:,None].astype('f')
    mix=np.zeros((cnt,2),'f')
    for i,db in DUCK.items():
        p,=SOURCE.glob(f'{i:02d}-*.wav')
        x,r=sf.read(p,start=frame,frames=cnt,dtype='float32')
        demand(r==SR and x.shape==mix.shape,p)
        loss=trim if timed and i==4 else np.minimum(1.6,.32*trim) if timed and i in (5,10) else 0.
        mix+=x*scale(-db*h-loss)
    for at,fx in ((268.048,CUP),(265.996,POUR)):
        s=round(at*SR)-frame
        a=max(0,s)
        b=min(cnt,s+len(fx))
        if a<b:mix[a:b]+=fx[a-s:b-s]
    return mix*scale(-emphasis(frame,cnt,events))
def cues(frame,cnt,events):
    vocal=np.zeros((cnt,2),'f')
    for line,start,n,y in events:
        a=max(start-frame,0)
        b=min(start+len(y)-frame,cnt)
        if a<b:
            s=a+frame-start
            vocal[a:b]+=y[s:s+b-a]
    return vocal
def mixdowns(sec,dur,events,dest,split=False,level=-.3,record_gain=None):
    # Adjacent chunks overlap in the side chain only. Look-ahead applied to
    # both print stems so their sum reconstructs the exact dialogue mix.
    begins,end=round(sec*SR),round((sec+dur)*SR)
    dest.parent.mkdir(exist_ok=True,parents=True)
    if split:STEMS.mkdir(exist_ok=True,parents=True)
    paths=[dest]
    if split:paths+=[STEMS/'Dialogue.wav',STEMS/'Music-Effects.wav']
    files=[sf.SoundFile(p.with_suffix('.part.wav'),'w',SR,channels=2,subtype='PCM_24') for p in paths]
    peak=0
    maxlim=0
    for i in range(begins,end,6*SR):
        a=max(0,i-SR//4);b=min(300*SR,min(end,i+6*SR)+SR//4)
        off=i-a
        span=min(end-i,6*SR)
        vox=cues(a,b-a,events)
        bg=bed(a,b-a,events)
        pair=vox+bg
        # Estimate intersample peaks at 4x. 1-ms bins, lookahead and soft recovery.
        n=48
        pad=(-len(pair))%n
        p=np.pad(pair,((0,pad),(0,0)))
        over=resample_poly(p,4,1,axis=0)
        hi=np.max(np.abs(over).reshape(-1,4*n*2),axis=1)*scale(level)
        att=np.minimum(1.,scale(-2.05)/np.maximum(hi,.0001))
        arm=minimum_filter1d(att,25,mode='nearest',origin=1)
        hold=gaussian_filter1d(arm,4.1,mode='nearest')
        tail=minimum_filter1d(att,115,mode='nearest',origin=45)
        sm=gaussian_filter1d(tail,19.,mode='nearest')
        ctrl=np.minimum(hold,sm)
        g=(scale(level)*np.interp(np.arange(len(pair)),n*np.arange(len(ctrl))+.5*n,ctrl)).astype('f')[:,None]
        select=slice(off,off+span)
        if record_gain is not None:record_gain[i:i+span]=g[select]
        for data,f in zip([pair,vox,bg],files):f.write((data*g)[select])
        peak=max(peak,float(np.max(np.abs((pair*g)[select]))))
        maxlim=max(maxlim,-20*math.log10(float(ctrl.min())))
        print(f'mix {(i+span)/SR:.2f}s | peak {20*math.log10(max(.00001,peak)):.2f} dBFS | max reduction {maxlim:.2f}',flush=True)
    for f,p in zip(files,paths):
        f.close()
        os.replace(p.with_suffix('.part.wav'),p)
        demand(sf.info(p).frames==end-begins,p)
    if split:align_stems(*paths)
    return paths

def align_stems(mixed,voices,back):
    # The muxed mix stays fixed. Correct the two-bit rounding residue
    # of independent float-to-PCM quantization in M&E, to enable a null test.
    temp=back.with_suffix('.aligned.wav')
    error=0
    with sf.SoundFile(mixed) as main,sf.SoundFile(voices) as vox,sf.SoundFile(back) as old:
        demand(main.frames==vox.frames==old.frames,'Track length')
        with sf.SoundFile(temp,'w',SR,channels=2,subtype='PCM_24') as out:
            for _ in range(0,main.frames,65536):
                m,v,x=(f.read(65536,dtype='int32').astype('int64') for f in (main,vox,old))
                diff=m-v
                error=max(error,int(np.max(np.abs(diff-x)))>>8)
                demand(error<=2 and np.min(diff)>=-2**31 and np.max(diff)<2**31,'Unexpected stem difference')
                out.write(diff.astype('int32'))
    if error:os.replace(temp,back)
    else:temp.unlink()
    print('Reconciled 24-bit stems, maximum correction',error,'LSB',flush=True)
def inspect(path):
    raw=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
    print(raw.split('Summary:')[-1].strip())
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--bridge',action='store_true')
    ap.add_argument('--level',type=float,default=-.3)
    args=ap.parse_args()
    if args.bridge:
        target=PREVIEW/'Bridge-preview.wav'
        mixdowns(127.,45.,prepare(BRIDGE_LINES),target,level=args.level)
    else:
        target=OUTPUT/'Qingming.wav'
        mixdowns(0.,300.,prepare(LINES),target,True,level=args.level)
    inspect(target)
if __name__=='__main__':main()
