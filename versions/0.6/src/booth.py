"""Trim chosen original takes, measure spoken syllables and keep dry solos.
Only this prep stage needs the local recognizer. Animation consumes a
plain JSON clock, so a new render needs no speech models.
"""
import argparse,sys,json,re,hashlib,math,subprocess as sp
from pathlib import Path
from fractions import Fraction
from difflib import SequenceMatcher
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from scipy.ndimage import uniform_filter1d,maximum_filter1d,gaussian_filter1d
from pypinyin import lazy_pinyin, Style
import sherpa_onnx as sr
from third import ADDED as LINES, BY_ID
from production import ROOT,WORK,REVIEW,save,sha,demand

T=WORK/'voice/takes'
CACHE=WORK/'voice/asr-notes'
DRY=ROOT/'assets/actors'
CLOCK=DRY/'marks'
ASR=WORK/'voice/asr'
SR=48000
RECOGNIZER=None
# choice, crop at seconds in raw take, small speed correction
CHOICES={
    "mine":0,"try":2,"tiny":2,"ants":0,"tease":0,
    "pardon":9,"late":3,"danger":8,"coil":4,"onlycart":6,"yellow":8,"missing":5,"yes":5,"air":7,
    "two":4,"crowd":2,"three":1,"wind":0,"againthen":2,
    "fish":2,"jump":1,"ask":0,"murmur":1,"unsold":0,
    "excuse":2,"shout":3,"move":0,
    "through":2,"brother":1,"wait":0,"wrong":0,"there":0,
    "quiet":0,"just":0,"hear":0,"found":0,"ran":2,"iheard":3,"ants2":2,"laugh":1,
    "hawker":0,"same":3,"streets":2,"coin":0,"reluctant":1,"voice":1,"give":0,"thanksqi":0,
    "yourturn":2,"retry":2,"call":1,
}
def syllables(s):
    return lazy_pinyin(re.sub(r"[^一-龥]","",s),style=Style.NORMAL)

def recognise(audio,rate):
    global RECOGNIZER
    if RECOGNIZER is None:
        RECOGNIZER=sr.OfflineRecognizer.from_sense_voice(model=str(ASR/"model.int8.onnx"),
            tokens=str(ASR/'tokens.txt'),num_threads=2,language="zh")
    s=RECOGNIZER.create_stream()
    spd=Fraction(16000,rate)
    x=resample_poly(audio,spd.numerator,spd.denominator).astype('f')
    pad=1920
    s.accept_waveform(16000,np.pad(x,(pad,3200)))
    RECOGNIZER.decode_stream(s)
    return dict(text=s.result.text,words=s.result.tokens,at=[round(v-pad/16000,4) for v in s.result.timestamps])

def scan(file):
    q=CACHE/(file.stem+'.json')
    stamp=sha(file)
    if not q.exists() or json.loads(q.read_text())['sha']!=stamp:
        x,s=sf.read(file,dtype="float32")
        doc=recognise(x,s)
        doc.update(sha=stamp,dur=round(len(x)/s,5))
        save(q,doc)
    return json.loads(q.read_text())

def transcribe():
    for line in LINES:
        files=sorted(T.glob(line.key+"-*.wav"))
        if not files:continue
        parts=[]
        for f in files:
            if not f.with_suffix('.json').exists(): continue
            info=json.loads(f.with_suffix('.json').read_text())
            if info["params"]["text"]!=line.text:continue
            rv=scan(f)
            exact=''.join(syllables(line.words))==''.join(syllables(rv['text']))
            parts.append(f.stem[-2:]+"/"+str(rv["dur"])+("✓" if exact else " "+rv["text"]))
        print(line.key, line.room, *parts,flush=True)

def voc(c):
    return [x for x in c if '\u4e00'<=x<='\u9fff']

def correlate(line,rec,duration):
    words=voc(line.words)
    units=syllables(''.join(words))
    obs=[];times=[]
    for token,time in zip(rec['words'],rec['at']):
        sub=syllables(token)
        for i,v in enumerate(sub):
            obs.append(v)
            times.append(max(.015,time+i*.13))
    pairs=SequenceMatcher(a=units,b=obs,autojunk=False)
    anchors={}
    if len(obs)==len(units):
        anchors=dict(enumerate(times))
    else:
        for match in pairs.get_matching_blocks():
            for j in range(match.size): anchors[match.a+j]=times[match.b+j]
    if not anchors: anchors[0]=.068
    start=max(.014,min(.10,duration*.065))
    a=[-1,*anchors.keys(),len(units)]
    b=[start-.11,*anchors.values(),duration-.04]
    marks=np.interp(np.arange(len(units)),a,b)
    if marks[0]>.26:marks[0]=start
    for i in range(len(marks)):
        marks[i]=max(.018 if i==0 else marks[i-1]+.065,min(marks[i],duration-.045))
    if marks[-1]>duration-.025:
        marks*=max(.25,(duration-.055)/marks[-1])
    return [dict(glyph=w,pinyin=ph,at=round(float(t),4)) for w,ph,t in zip(words,units,marks,strict=True)]

def spoken(file,rate=SR):
    x,s=sf.read(file,dtype='float64')
    if x.ndim>1:x=x.mean(axis=1)
    r=Fraction(rate,s)
    return resample_poly(x,r.numerator,r.denominator)

def envelope(x,hz=200):
    n=SR//hz
    return np.sqrt(np.mean(np.pad(x*x,(0,(-len(x))%n)).reshape(-1,n),axis=1)+1e-13)

def treat(x):
    x=sosfilt(butter(2,74,fs=SR,btype='highpass',output='sos'),x)
    # The 24 kHz booth tracks leave useful consonants in the 3–8 kHz band.
    focus=sosfilt(butter(2,(1450,4400),fs=SR,btype='bandpass',output='sos'),x)
    x+=.112*focus
    v=envelope(x)
    val=20*np.log10(v)
    top=np.percentile(val,92)
    comp=gaussian_filter1d(np.maximum(maximum_filter1d(val,5)-top+5,0)*.51,1.95)
    x*=np.interp(np.arange(len(x)),np.arange(len(v))*240+120,10**(-comp/20))
    v=envelope(x)
    rms=np.mean(v[v>np.max(v)*.062]**2)**.5
    x*=10**(-19.1/20)/rms
    x=.81*np.tanh(x/.81)
    for y,d in [(x,.009),(x[::-1],.021)]:
        n=round(d*SR)
        y[:n]*=np.sin(np.linspace(0,np.pi/2,n))**2
    return x

def one(line):
    c=CHOICES[line.key]
    take,cut,speed=(c,None,1.) if isinstance(c,int) else c
    source=T/f'{line.key}-{take:02d}.wav'
    if not source.exists():source=DRY/'takes'/source.name
    rec=json.loads(source.with_suffix('.json').read_text())
    demand(sha(source)==rec["hash"] and rec["params"]["text"]==line.text,source)
    audio=spoken(source)
    if cut:audio=audio[:round(cut*SR)]
    env=envelope(audio)
    on=np.where(env>max(np.percentile(env,89)*.032,np.max(env)*.009))[0]
    a=max(0,(on[0]-11)*240)
    b=min(len(audio),(on[-1]+14)*240)
    x=audio[a:b]
    # Tiny varispeed gives supporting characters distinct body and pitch.
    semitone=2**(line.pitch/12)
    ratio=Fraction(1/semitone).limit_denominator(360)
    x=resample_poly(x,ratio.numerator,ratio.denominator)
    factor=max(speed,len(x)/SR/(line.room+.045))
    if factor>1.00001:
        demand(factor<=1.184,('Long read',line.key,factor))
        # Pad the tail so WSOLA cannot drop the last off-glide.
        z=sp.run(['ffmpeg','-nostdin','-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','pipe:0',
             '-af',f'atempo={factor:.6f}','-f','f32le','pipe:1'],input=np.pad(x,(0,7200)).astype('<f').tobytes(),
             stdout=sp.PIPE,check=True)
        target=round(len(x)/factor)
        x=np.frombuffer(z.stdout,dtype='<f')[:target+3400].astype('d')
        e=envelope(x); stop=np.where(e>e.max()*.012)[0][-1]
        x=x[:min(len(x),int((stop+13)*240))]
    y=treat(x)
    dur=len(y)/SR
    demand(dur<=line.room+.16,(line.key,dur))
    dest=DRY/(line.key+'.wav')
    sf.write(dest,y,SR,subtype='PCM_24')
    y=spoken(dest)
    check=recognise(y,SR)
    curve=envelope(y)
    marks=correlate(line,check,dur)
    info=dict(source=rec,recording=sha(dest),key=line.key,actor=line.actor,
        words=line.words,at=line.at,first_sample=round((line.at-.046)*SR),samples=len(y),
        seconds=round(dur,6),trim=[int(a),int(b)],varispeed=semitone,stretch=factor,
        transcript=check,syllables=marks,amplitude=[round(v,6) for v in curve],hz=200)
    save(CLOCK/(line.key+'.json'),info)
    print('BOOTH',line.key,source.stem,round(dur,3),round(factor,3),line.words,check['text'],
        [z["at"] for z in marks],flush=True)
    return info

if __name__=='__main__':
    CLOCK.mkdir(exist_ok=True,parents=True)
    if '--scan' in sys.argv:transcribe()
    else:
        for key in sys.argv[1:] or list(CHOICES):one(BY_ID[key])

