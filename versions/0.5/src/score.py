"""《汴河行》. Bake new sound layers at 48 kHz. The unbroken 70 s
recording and its stems are supplied by the restored bridge film.
The only overlap is room tone under its two fades.
"""
from pathlib import Path
import importlib,sys,subprocess as sp,os,time,gc,json,hashlib
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy import signal
from production import ROOT,REVIEW,WORK,OUTPUT,sha,token,demand,save
from story import FILM,FPS,LENGTH,OFFSET
from scoreparts.timeline import N,SR,db
from audio.mix import measured

DIR=WORK/'score'
MASTER=OUTPUT/'Qingming.wav'
STEMS=OUTPUT/'stems'
SCORE=REVIEW/'score.json'
TRACKS={
  'strings':('拨弦','airbook','silk'),
  'winds':('箫笛与弓弦','airbook','wind'),
  'pulse':('鼓板','airbook','pulse'),
  'water':('汴水与汲水','ambience','water'),
  'work':('船缆、木轮与器物','foley','timber'),
  'market':('人群','ambience','fair'),
  'calls':('远近呼声','ambience','calls'),
  'breeze':('风与飞鸟','ambience','air'),
  'steps':('蹄步、木底与脚步','foley',None),
  'spaces':('房檐、城门与水面反射','ambience','echo'),
}
CODE=ROOT/'src'
PARTS=CODE/'scoreparts'

def original():
    result=json.loads((REVIEW/'sound.json').read_text())
    for item in result['tracks']:
        demand(sha(OUTPUT/'audio'/item['file'])==item['sha256'],item['name'])
    demand(sha(OUTPUT/'Rainbow-Bridge.wav')==result['mix_sha256'],'Bridge mix')
    return result

def part(name,force=False):
    title,lib,source=TRACKS[name]
    DIR.mkdir(parents=True,exist_ok=True)
    paths=[CODE/'story.py',PARTS/'timeline.py',PARTS/(lib+'.py')]
    paths+=list(sorted((CODE/'audio').glob('*.py')))
    feeds=[]
    if name=='spaces':
        for send in ('steps','market','work','calls'):
            feeds.append(part(send)['sha256'])
    key=token([name,title,[sha(f) for f in paths],SR,N,feeds])
    ledger=DIR/(name+'.json')
    sound=DIR/(name+'.wav')
    if not force and ledger.is_file() and sound.is_file():
        doc=json.loads(ledger.read_text())
        if doc['key']==key and sha(sound)==doc['sha256']:return doc
    module=importlib.import_module('scoreparts.'+lib)
    start=time.monotonic()
    print('SCORE',name, title,flush=True)
    b=getattr(module,name)()
    demand(b.panorama.shape==(N,2) and np.isfinite(b.panorama).all(),name)
    demand(np.max(np.abs(b.panorama))>.0001,'No sound '+name)
    # Keep the many seconds on either side for tails, never a musical
    # note across the centre cut. Room tone fills the short film fades.
    h=SR*OFFSET
    end=h+70*SR
    margins={'water':(.81,1.21),'breeze':(.79,1.34),'market':(.28,1.17),'spaces':(.42,.81)}
    a,b0=margins.get(name,(.0,.0))
    i=h+round(a*SR);j=end-round(b0*SR)
    sh=round((a+.65)*SR)
    se=round((b0+.65)*SR)
    b.panorama[i-sh:i]*=np.cos(np.linspace(0,np.pi/2,sh))[:,None]**2
    b.panorama[i:j]=0.
    b.panorama[j:j+se]*=np.sin(np.linspace(0,np.pi/2,se))[:,None]**2
    sf.write(sound,b.panorama,SR,subtype='FLOAT')
    events=sorted(b.events)
    for cue in events:demand(-1<cue[0]<LENGTH and cue[1]>=0.,cue)
    doc=dict(name=name,title=title,key=key,sha256=sha(sound),events=events,source=source)
    save(ledger,doc)
    print('STEM',name,len(events),round(time.monotonic()-start,2),flush=True)
    return doc

from audio.mix import limit,write
from story import ACTS,at

# Faders are relative to the isolated cue levels. The bridge master
# already includes its own automation and gets unity gain throughout.
MIX={'strings':-.1,'winds':-.7,'pulse':.57,'water':.32,'work':-.43,
     'steps':-.27,'calls':-.43,'market':.21,'breeze':.12,'spaces':.68}
RIDE=[(0.,-.73),(9.,0.),(14.991,.17),(19.74,-1.),(22.71,-.23),(26.48,.14),
     (31.,.32),(39.,-.71),(46.,-.29),(52.,.628),(59.,-.21),(64.,.17),(68.,.4),
     (73.61,-.61),(76.21,.04),(86.,.13),(93.,.5),(98.1,.07),(102.8,.49),
     (108.,.71),(109.3,1.14),(109.88,4.41),(110.12,8.22),(110.34,12.22),(110.529,13.34),(110.91,0.),
     (177.,.31),(179.16,8.64),(179.32,8.31),(179.63,4.12),(180.25,1.26),(181.41,.5),(186.,-.36),
     (192.,-.42),(197.,.37),(203.55,.13),(207.72,.28),(208.75,3.16),(210.81,4.154),(212.19,3.273),(212.98,.831),(213.59,-.42),(222.,0.),
     (231.,.53),(236.52,.61),(238.1,-.42),(244.923,.41),(247.,.3),(255.62,.37),
     (260.,-.26),(264.,.32),(265.66,1.334),(269.04,1.231),(270.,.05),(276.64,.34),(280.74,.94),
     (284.,1.84),(288.84,1.13),(291.43,.48),(295.26,.04),(298.,-.365),(300.,-2.16)]

def decibels(x):
    return round(float(20*np.log10(max(1e-12,float(x)))),4)

def levels(audio):
    result=[]
    for s in FILM.values():
        y=audio[s.start*SR:s.end*SR]
        peak=np.max(np.abs(y))
        z=y.reshape((-1,SR//2,2))
        mean=np.mean(z*z,axis=(1,2))
        result.append(dict(slug=s.slug,title=s.title,time=s.start,peak=decibels(peak),
            rms=decibels(np.mean(mean)**.5),floor=decibels(np.min(mean)**.5),
            high=decibels(np.max(mean)**.5)))
    return result

def signal_at(file,expected=N):
    y,sr=sf.read(file,dtype='float32',always_2d=True)
    demand(sr==SR and y.shape==(expected,2) and np.isfinite(y).all(),file)
    return y

def joint_gain(raw,trim):
    g=np.empty(len(raw),'f')
    chunk=SR*9
    margin=SR
    scalar=float(db(trim))
    for a in range(0,len(raw),chunk):
        h=max(0,a-margin)
        z=min(len(raw),a+chunk)
        b=min(len(raw),z+margin)
        g[a:z]=limit(raw[h:b]*scalar,-2.55)[a-h:z-h]*scalar
    return g

def master(force=False):
    STEMS.mkdir(exist_ok=True,parents=True)
    base=original()
    inputs={name:part(name,force) for name in TRACKS}
    files={i['name']:OUTPUT/'audio'/i['file'] for i in base['tracks']}
    key=token([sha(Path(__file__)),
               base['mix_sha256'],[row['key'] for row in inputs.values()],MIX,RIDE])
    if not force and MASTER.is_file() and SCORE.is_file():
        info=json.loads(SCORE.read_text())
        if info['key']==key and info['mix_sha256']==sha(MASTER) and all(
            (STEMS/f['file']).exists() and sha(STEMS/f['file'])==f['sha256'] for f in info['tracks']):
            print('Verified',MASTER,info['measure'],flush=True)
            return info
    print('MIX 10',flush=True)
    home=slice(OFFSET*SR,(OFFSET+70)*SR)
    exact=slice((OFFSET+1)*SR,(OFFSET+68)*SR)
    spine=signal_at(OUTPUT/'Rainbow-Bridge.wav',70*SR)
    raw=np.zeros((N,2),'f')
    for name in TRACKS:
        raw+=signal_at(DIR/(name+'.wav'))*float(db(MIX[name]))
    ride=np.zeros(N,'f')
    for i in range(0,N,SR*4):
        t=np.arange(i,min(i+SR*4,N))/SR
        ride[i:i+len(t)]=db(np.interp(t,*zip(*RIDE)))
    raw*=ride[:,None]
    demand(float(np.max(abs(raw[exact])))==0.,'原声内有误入的新轨')
    write(DIR/'sum.wav',raw,'FLOAT')
    loud=measured(DIR/'sum.wav')
    print('INPUT',loud,flush=True)
    trim=-17.5-loud['i']
    for _ in range(4):
        gain=joint_gain(raw,trim)
        y=raw*gain[:,None]
        y[home]+=spine
        demand(np.max(np.abs(y))<.99,'削波')
        write(MASTER,y)
        del y
        sound=measured(MASTER)
        print('MIX',round(trim,3),sound,flush=True)
        if sound['tp']>-1.77:
            trim-=sound['tp']+2.
        elif abs(sound['i']+17.5)>.13:
            trim+=(-17.5-sound['i'])*1.284
        else:
            break
    demand(-17.9<=sound['i']<=-17.1 and sound['tp']<=-1.57,sound)
    del raw
    check=signal_at(MASTER)
    demand(np.array_equal(check[exact],spine[SR:-2*SR]),'过桥段原声改变')
    energy=levels(check)
    reduction=round(float(trim)-decibels(np.min(gain)),4)
    gain*=ride
    del ride
    events={}
    out=[]
    for i,(name,(title,_,source)) in enumerate(TRACKS.items(),1):
        stem=signal_at(DIR/(name+'.wav'))
        stem*=float(db(MIX[name]))
        stem*=gain[:,None]
        cues=[c for c in inputs[name]['events'] if c[0]<OFFSET+1. or c[0]>=OFFSET+68.]
        if source:
            stem[home]+=signal_at(files[source],70*SR)
            cues+=[[round(t+OFFSET,5),*x] for t,*x in base['events'].get(source,[])]
        events[name]=sorted(cues)
        file=STEMS/f'{i:02d}-{name}.wav'
        peak=np.max(np.abs(stem))
        demand(peak<.997,'分轨削波 '+name)
        write(file,stem)
        del stem
        check-=signal_at(file)
        out.append(dict(name=name,title=title,file=file.name,sha256=sha(file),
                        peak_dbfs=decibels(peak),bridge_stem=source,new_events=len(inputs[name]['events'])))
    err=float(np.max(abs(check)))
    del check
    demand(err<=2.e-6,err)
    report=dict(name='汴河行',key=key,frames=LENGTH*FPS,fps=FPS,rate=SR,samples=N,
              layout='stereo',format='PCM_24',mix_sha256=sha(MASTER),measure=sound,raw=loud,
              linear_trim_db=trim,peak_reduction_db=reduction,sum_residual_max=err,tracks=out,
              exact_original_interval=[OFFSET+1,OFFSET+68],original_mix=base['mix_sha256'],
              cues=events,shots=energy)
    save(SCORE,report)
    print('DONE',MASTER,err,reduction,flush=True)
    return report

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('tracks',nargs='*')
    p.add_argument('--force',action='store_true')
    a=p.parse_args()
    if a.tracks:
        for k in a.tracks:part(k,a.force)
    else:master(a.force)

