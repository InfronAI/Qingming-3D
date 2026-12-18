"""Frame-aligned edits of the finished stereo dialogue for the VSE.
The master has already been roomed, placed, and limited. Only ambience
between dry source limits is crossfaded. Adjacent pieces sum to each
original integer, including tails, down to the last bit on both channels.
"""
from edit6 import *
import numpy as np
import soundfile as sf
from editpaths6 import Desk
from captions6 import cues
import sys

PLAN=Desk('--story' in sys.argv)
CUTLIST=STORY if PLAN.story else LONG
DIR,INDEX=PLAN.units,PLAN.record
VOICES,EFFECTS,MASTER=PLAN.voices,PLAN.bed,PLAN.wav
SR=48000
B=SR//FPS

def labels():
    words=cues(CUTLIST)
    returns=[]
    for a,b in zip(words,words[1:]):
        t=round(a['end']*SR)
        u=round(b['start']*SR)
        demand(u>t,(a,b))
        # Overlap only in the gap between spoken lines. If the gap is
        # long, give the outgoing room up to 1 s to return to silence.
        length=min(3200,u-t)
        f=min((t+u-length)//2,t+SR)
        returns.append((f,f+length))
    return words,returns

def split():
    DIR.mkdir(exist_ok=True,parents=True)
    words,bounds=labels()
    clips=[]
    carry=None
    book=io.StringIO()
    writer=csv.writer(book)
    writer.writerow(['序号','角色','台词','标记','声轨','首帧','末帧','原声起始采样','原声采样数','片段起点','片段终点（不含）','环境声衔接采样数'])
    with sf.SoundFile(VOICES) as v:
        for i,l in enumerate(words):
            k=l['id']
            start,length=CUTLIST.soundmarks[k]
            line_in=bounds[i-1][0] if i else 0
            line_out=bounds[i][1] if i<len(bounds) else v.frames
            lo=line_in//B
            hi=(line_out+B-1)//B
            v.seek(lo*B)
            samples=(v.read((hi-lo)*B,dtype='int32')>>8)
            demand(samples.shape==((hi-lo)*B,2),k)
            pre=line_in-lo*B
            samples[:pre]=0
            samples[line_out-lo*B:]=0
            if carry is not None:samples[pre:pre+len(carry)]=carry
            if i < len(bounds):
                a,b=bounds[i]
                tail=samples[a-lo*B:b-lo*B]
                N=len(tail)
                window=(np.sin(np.linspace(0.,np.pi*.5,N))**2)[:,None]
                carry=np.rint(tail*window).astype('int32')
                tail-=carry
            else:N=0
            active=np.flatnonzero(samples.any(axis=1))
            demand(len(active)>0,k)
            first=min(start//B,lo+int(active[0]//B))
            last=max((start+length+B-1)//B,lo+int(active[-1]//B)+1)
            samples=samples[(first-lo)*B:(last-lo)*B]
            dest=DIR/(f'{i+1:02d}-'+k+'.wav')
            sf.write(dest,samples<<8,SR,subtype='PCM_24')
            entry=dict(id=k,n=i+1,role=l['role'],person=l['person'],text=l['zh'],first=first+1,
                       last=last,channel=3+i%2,at=start,samples=length,fade=N,
                       file=dest.name,sha256=sha(dest))
            clips.append(entry)
            writer.writerow([i+1,l['role'],l['zh'],k,entry['channel'],first+1,last,start,length,
                            tc(first),tc(last),N])
    info=dict(dialogue=sha(VOICES),bed=sha(EFFECTS),mix=sha(MASTER),clips=clips,
              starts=CUTLIST.t,chapters=CUTLIST.acts,frames=CUTLIST.frames,name=CUTLIST.name)
    report=verify(info)
    info.update(report)
    save(INDEX,info)
    publish(PLAN.csv,'\ufeff'+book.getvalue())
    print('Stereo clips',len(clips),report)

def verify(info):
    demand(sha(VOICES)==info['dialogue'] and sha(MASTER)==info['mix'] and sha(EFFECTS)==info['bed'],'Source hash')
    end=[0]*5
    paths=[]
    demand([l['id'] for l in info['clips']]==[l.key for l in CUTLIST.lines],'Missing line')
    for row in info['clips']:
        path=DIR/row['file']
        demand(sha(path)==row['sha256'],path)
        first=(row['first']-1)*B
        last=row['last']*B
        f=sf.info(path)
        demand(f.samplerate==SR and f.channels==2 and f.frames==last-first and f.subtype=='PCM_24',path)
        demand(first<=row['at'] and row['at']+row['samples']<=last,row)
        demand(first>=end[row['channel']],row)
        end[row['channel']]=last
        paths.append((first,last,path))
    with sf.SoundFile(VOICES) as v,sf.SoundFile(EFFECTS) as bed,sf.SoundFile(MASTER) as master:
        for track in (v,bed,master):
            demand((track.frames,track.samplerate,track.channels,track.subtype)==
                   (SR*CUTLIST.seconds,SR,2,'PCM_24'),track.name)
        for i in range(0,v.frames,SR):
            combined=np.zeros((SR,2),'int32')
            for a,b,file in paths:
                lo=max(i,a)
                hi=min(i+SR,b)
                if lo<hi:
                    combined[lo-i:hi-i]+=sf.read(file,start=lo-a,frames=hi-lo,dtype='int32')[0]>>8
            demand(np.array_equal(combined,v.read(SR,dtype='int32')>>8),('Null test failed',i))
            result=combined+(bed.read(SR,dtype='int32')>>8)
            demand(np.array_equal(result,master.read(SR,dtype='int32')>>8),('Mix mismatch',i))
    return dict(residual_lsb=0,samples=SR*CUTLIST.seconds,frame_samples=B)

if __name__=='__main__':
    if '--check' in sys.argv:print(verify(json.loads(INDEX.read_text())))
    else:split()
