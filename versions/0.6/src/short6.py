"""Four-minute soundtrack. Dialogue onsets stay fixed to the shots.
At each omitted passage, borrow only music and room tone for a brief
equal-power crossfade, with no displacement of the edit or spoken text.
"""
import numpy as np
import soundfile as sf
import os
from edit6 import STORY,LONG,REVIEW,WORK,sha,save,demand
from mix6 import MASTER,VOICES,EFFECTS,SR,pressure,fixed,inspect
from audio.base import db,rms
from editpaths6 import Desk
DESK=Desk(True)
SHORT_WAVE=DESK.wav

def splice():
    SHORT_WAVE.parent.mkdir(parents=True,exist_ok=True)
    incoming=SHORT_WAVE.with_suffix('.part.wav')
    dialogue=DESK.voices.with_suffix('.part.wav')
    effects=DESK.bed.with_suffix('.part.wav')
    record=[]
    def track(p):return sf.SoundFile(p,'w',SR,2,subtype='PCM_24')
    with (sf.SoundFile(VOICES) as v, sf.SoundFile(EFFECTS) as m, track(incoming) as out,
          track(dialogue) as words, track(effects) as background):
        def get(track,start,frames):
            track.seek(start)
            x=track.read(frames,dtype='float32')
            demand(x.shape==(frames,2),start)
            return x
        def bridge(last,first):
            n=int(.227*SR)
            old=get(m,last*SR-n,2*n)
            new=get(m,first*SR-n,2*n)
            theta=np.linspace(0,np.pi/2,2*n,dtype='f')[:,None]
            mix=old*np.cos(theta)+new*np.sin(theta)
            return mix[:n],mix[n:]
        for i,(a,b,t) in enumerate(STORY.spans):
            demand(out.tell()==t*SR,(a,b,t))
            n=(b-a)*SR
            v0=get(v,a*SR,n)
            bg=get(m,a*SR,n)
            if i:
                pre,post=bridge(STORY.spans[i-1][1],a)
                bg[:len(post)]=post
                v0[:528]*=np.linspace(0,1,528,dtype='f')[:,None]
            if i+1<len(STORY.spans):
                pre,post=bridge(b,STORY.spans[i+1][0])
                bg[-len(pre):]=pre
                v0[-528:]*=np.linspace(1,0,528,dtype='f')[:,None]
            pair=bg+v0
            g=pressure(pair)
            # Give any one-bit rounding difference to the room, so that
            # the two buses add back to the already approved short mix.
            whole=fixed(g*pair)
            speech=fixed(g*v0)
            room=(whole>>8)-(speech>>8)
            demand(np.max(np.abs(room))<2**23,'Stem overload')
            out.write(whole)
            words.write(speech)
            background.write(room<<8)
            del whole,speech,room
            record.append(dict(start=t,source_in=a,source_out=b,samples=n,
                            peak=round(float(np.max(np.abs(g*pair))),5),gain=round(float(g.min()),5)))
        demand(out.tell()==words.tell()==background.tell()==STORY.seconds*SR,'Short print clock')
    incoming.replace(SHORT_WAVE)
    dialogue.replace(DESK.voices)
    effects.replace(DESK.bed)
    save(REVIEW/'story-sound.json',dict(source=sha(MASTER),sha256=sha(SHORT_WAVE),spans=record,
         voices=sha(DESK.voices),bed=sha(DESK.bed)))
    inspect(SHORT_WAVE)

if __name__=='__main__':splice()
