"""Dry masters live with this cut, including the 47 from the parent.
They retain their original sample marks. The conform applies the offsets.
"""
from third import *
from production import save,sha,demand,REVIEW
from speech_motion import Beat
import json,shutil
import soundfile as sf
import numpy as np
DRY=ROOT/'assets/actors'
def place(line):
    rec=json.loads((DRY/'marks'/(line.key+'.json')).read_text())
    assert line.actor==rec['actor'] and line.words==rec['words']
    shift=round((line.at-rec['at'])*48000)
    assert shift%2000==0
    rec['first_sample']+=shift
    rec['at']=line.at
    return rec

def chosen():
    records=[]
    end=0
    for line in LINES:
        mark=place(line)
        p=DRY/(line.key+'.wav')
        demand(sha(p)==mark['recording'],p)
        data,sr=sf.read(p)
        start=mark['first_sample']
        demand(data.ndim==1 and sr==48000 and len(data)==mark['samples'],p)
        gap=(start-end)/sr
        end=start+len(data)
        demand(-.025<gap and 0<=start<end<=SECONDS*sr,(p,gap))
        scene=scene_at(line.at)
        if line in ADDED:demand(end<=(START[scene.slug]+scene.seconds)*sr,p)
        mono=np.abs(data)
        demand(.13<max(mono)<.94 and max(mono[:8])<.025 and max(mono[-8:])<.025,p)
        take=mark['source']['hash']
        matches=[f for f in (DRY/'takes').glob(line.key+'-*.wav') if sha(f)==take]
        if not matches:
            for f in (ROOT/'work/voice/takes').glob(line.key+'-*.wav'):
                if sha(f)==take:
                    for x in (f,f.with_suffix('.json')):
                        dest=DRY/'takes'/x.name
                        demand(not dest.exists() or sha(dest)==sha(x),dest)
                        shutil.copy2(x,dest)
                    matches.append(f)
                    break
        demand(len(matches)==1,line.key)
        onset=round(start/sr+np.where(mono>mono.max()*.04)[0][0]/sr,4)
        records.append(dict(key=line.key,who=line.who,text=line.words,recognized=mark['transcript']['text'],
                first_sample=start,samples=len(data),gap=round(gap,5),peak=round(float(max(mono)),4),
                onset=onset,begin=round(line.at,5),seconds=mark['seconds'],scene=scene.slug,dry=sha(p),original=matches[0].name))
    save(REVIEW/'voices.json',records)
    return records
if __name__=='__main__':
    rec=chosen()
    print(len(rec),'lines',len(ADDED),'new',min(x['gap'] for x in rec),'minimum spacing')
    print('New:',len({l.actor for l in ADDED}),'actors')
    for k in rec:
        if k['key'] in {l.key for l in ADDED}:print(k['key'],k['text'],k['recognized'],k['gap'])
