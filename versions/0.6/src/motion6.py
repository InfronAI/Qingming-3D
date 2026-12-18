"""Detect wrong media offsets, jumps, gaps, dark frames and freezes.
All times and positions in these diagnostic tables are zero-based frames.
"""
import sys
from edit6 import *
import av
import numpy as np

def cadence(cut,src,out):
    known={cut.t[s.slug]*FPS+f for s in cut.scenes for f in edits(s)}
    first={cut.t[s.slug]*FPS:s for s in cut.scenes}
    vals=[]; brightness=[]; still=[]; last=None;seq=[]
    i=0
    with av.open(str(src)) as c:
        v,=c.streams.video
        v.thread_count=3
        demand(v.frames==cut.frames and v.start_time==0,'Sample count')
        for frame in c.decode(v):
            demand(frame.pts*frame.time_base==Fraction(i,FPS),('Timing',i,frame.pts))
            if i in first:
                s=first[i];record=dict(id=s.slug,frame=i,diff=[],luma=[])
                seq.append(record)
                demand(frame.key_frame,('Not seekable',s.slug))
            img=frame.reformat(width=240,height=120,format='gray',interpolation='FAST_BILINEAR').to_ndarray().astype(np.float32)
            light=round(float(img.mean()),3)
            brightness.append(light)
            record['luma'].append(light)
            demand(np.std(img)>2,(src.name,s.slug,i,'Solid frame'))
            if last is not None:
                delta=round(float(np.mean(np.abs(last-img))),4)
                if i not in known:
                    vals.append((delta,s.slug,i-record['frame'],i))
                    if delta==0:still.append(i)
                record['diff'].append(delta)
            else:record['diff'].append(None)
            last=img
            i+=1
    demand(i==cut.frames,(i,cut.frames))
    demand(not still,('Possible hang',still[:20]))
    worst=sorted(vals,reverse=True)[:12]
    print(src.name,'frames',i,'edits',len(known),'luma',(min(brightness),max(brightness)),'largest step',worst[:5],flush=True)
    save(out,dict(sha256=sha(src),frames=i,shots=len(known),largest=worst,static=still,measured=seq))
    return worst

if __name__=='__main__':
    for c in [STORY,LONG]:
        if '--story' in sys.argv and c!=STORY:continue
        if '--long' in sys.argv and c!=LONG:continue
        if '--draft' in sys.argv:cadence(c,WORK/'dailies'/c.movie.name,WORK/'ui'/(c.name+'-motion.json'))
        else:cadence(c,c.movie,REVIEW/(c.name+'-motion.json'))
