"""Grade the 16 bit single-time exposures and record one seekable H.264
stream per set. Compression and colour tags match the existing negative.
"""
import hashlib, struct, subprocess as sp, sys
from pathlib import Path
from third import NEW, START, FPS, ARCHIVE
from production import save, demand
from take_print import read_frame, validate
import deliver as lab
import numpy as np

def encode(s,folder):
    path=folder/'image.mp4'
    starts=[round(t*FPS)/FPS for t in s.cuts]
    opts=lab.settings('web',path,s.seconds,starts)
    opts=opts[opts.index('-movflags'):opts.index('-c:a')]
    opts[opts.index('+faststart+write_colr')]='+write_colr'
    convert=lab.CONVERT+',format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709'
    args=[*lab.COMMON,'-xerror','-filter_threads','2','-threads:v','1',*lab.INPUT,
          '-vf',convert,'-map','0:v','-an',*opts,str(path)]
    records=[]
    with sp.Popen(args,stdin=sp.PIPE) as out:
        for i in range(s.count):
            data,raw=read_frame(sys.stdin.buffer)
            small=data[::12,::12,:]
            demand(np.std(small)>430,(s.slug,i,'blank'))
            records.append([START[s.slug]*FPS+i+1,raw,hashlib.sha256(data).hexdigest(),round(float(np.mean(small)/257),4)])
            out.stdin.write(memoryview(data).cast('B'))
        out.stdin.close()
        demand(out.wait()==0,'Image encoding failed')
    demand(not sys.stdin.buffer.read(1),'Extra frames')
    demand(len({r[1] for r in records})==s.count,'Repeated frames')
    media=validate(path,s,'h264')
    import av
    with av.open(str(path)) as file, av.open(str(ARCHIVE/"output/Qingming.mp4")) as source:
        v=file.streams.video[0]
        demand(v.codec_context.extradata==source.streams.video[0].codec_context.extradata,'Codec mismatch')
        keys=[p.pts//1000 for p in file.demux(v) if p.size and p.is_keyframe]
        demand({round(u*FPS) for u in starts}<=set(keys),keys)
    save(folder/'print.json',dict(media=media,frames=records,keyframes=keys))

if __name__=='__main__':encode(NEW[sys.argv[1]],Path(sys.argv[2]))
