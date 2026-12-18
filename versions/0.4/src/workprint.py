"""Audio and movement review before final single-frame grading.
Process the 12-bit camera rolls in one pass. Keep a single frame clock,
even when the source containers record their timestamps in milliseconds.
"""
import argparse, subprocess as sp
from story import ROOT, FPS, FILM
from production import WORK, REVIEW, OUTPUT, demand
from negatives import take

def preview(a=1,z=34,stem="river"):
    items=list(FILM.values())[a-1:z]
    start=items[0].start
    length=items[-1].end-start
    assert len(items)==z-a+1
    tmp=WORK/'qa'
    tmp.mkdir(parents=True,exist_ok=True)
    movie=tmp/(stem+'.mp4')
    index=tmp/(stem+'.ffconcat')
    args=['ffconcat version 1.0']
    for shot in items:
        take(shot.slug).verify(False)
        args.append("file '"+str(shot.can)+"'")
        args.append('duration '+str(shot.seconds))
    index.write_text('\n'.join(args)+'\n')
    keys=','.join(str(i.start-start) for i in items)
    call=['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads:v','2',
        '-safe','0','-f','concat','-i',index,'-ss',str(start),'-t',str(length),'-i',OUTPUT/'Qingming.wav',
        '-map','0:v:0','-map','1:a:0','-filter_threads','2','-vf',
        'settb=1/24,setpts=N,scale=1440:720:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1',
        '-fps_mode','passthrough','-c:v','libx264','-threads:v','3','-preset','veryfast',
        '-crf','16','-g','48','-force_key_frames',keys,'-color_trc','iec61966-2-1','-colorspace','bt709','-color_primaries','bt709',
        '-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=清明上河图 · 合声样片',movie]
    sp.run(call,check=True)
    from deliver import probe
    meta=probe(movie)
    demand(int(meta['streams'][0]['nb_frames'])==length*FPS,'frames')
    demand(all(float(s['duration'])==length for s in meta['streams']),'length')
    out=REVIEW/'progress'/movie.name
    out.parent.mkdir(exist_ok=True)
    movie.replace(out)
    print(out,length,FPS,length*FPS,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('first',type=int)
    p.add_argument('last',type=int)
    p.add_argument('name')
    a=p.parse_args()
    preview(a.first,a.last,a.name)

