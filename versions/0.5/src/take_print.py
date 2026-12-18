"""The colour and compression work for a shot. Plain Python process.
Each render sample goes to both encoders. No optical flow, averaging,
temporal noise reduction, post sharpening over time, or frame blending.
"""
import sys,subprocess as sp,tempfile,os,struct,json,hashlib,time
from pathlib import Path
import cv2,numpy as np
from production import ROOT,WORK,OUTPUT,REVIEW,demand,save,sha
from ensemble import FILM,FRESH,WIDTH,HEIGHT,FPS,TRACKS,ROLL,media
from dailies import balance,as16
import deliver as lab
cv2.setNumThreads(2)
cv2.ocl.setUseOpenCL(False)
SPACE='iec61966-2-1'
def encode(shot,mode,path):
    gop=[0,*FRESH.get(shot.slug,[])]
    opts=lab.settings('web' if mode=='mp4' else 'mezz',path,shot.seconds,gop,video='[render]',transfer=SPACE)
    begin=opts.index('-movflags')
    opt=opts[begin:]
    if '-c:a' in opt:opt=opt[:opt.index('-c:a')]+[str(path)]
    opt[opt.index('+faststart+write_colr')]='+write_colr'
    return ['-map','[web]' if mode=='mp4' else '[hq]','-an',*opt]
def launch(shot,folder):
    transform=lab.CONVERT
    tail=',setparams=range=limited:color_primaries=bt709:color_trc='+SPACE+':colorspace=bt709'
    graph='[0:v]split=2[x][y];[x]'+transform+',format=yuv420p'+tail+'[web];[y]'+transform+',format=yuv422p10le'+tail+'[hq]'
    return [*lab.COMMON,'-xerror','-filter_complex_threads','2','-threads:v','1',*lab.INPUT,'-filter_complex',graph,
        *encode(shot,'mp4',folder/'shot.mp4'),*encode(shot,'mov',folder/'shot.mov')]
def validate(f,shot,codec):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))
    v,=probe['streams']
    assert v['codec_name']==codec and v['time_base']=='1/24000' and v['avg_frame_rate']=='24/1',v
    assert int(v['nb_frames'])==shot.count and v['width']==WIDTH and v['height']==HEIGHT
    assert v['color_transfer']==SPACE and v['color_space']=='bt709' and v['color_range']=='tv'
    sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','3','-i',str(f),'-f','null','-'],check=True)
    return dict(sha256=sha(f),bytes=f.stat().st_size,codec=codec,frames=shot.count,pixel_format=v['pix_fmt'],colour=v['color_transfer'])
def read_frame(stream):
    n=struct.unpack('<I',stream.read(4))[0]
    data=stream.read(n)
    demand(len(data)==n and data[:8]==b'\x89PNG\r\n\x1a\n',n)
    a=cv2.imdecode(np.frombuffer(data,dtype='uint8'),cv2.IMREAD_UNCHANGED)
    demand(a.shape==(HEIGHT,WIDTH,3) and a.dtype==np.uint16,'PNG depth')
    # Same display-referred grade and working range as the parent negative.
    rgb=a.astype('f')*(255./65535.)
    plate=as16(balance(rgb))
    return plate,hashlib.sha256(data).hexdigest()
def printit(shot,folder):
    frames=[]
    args=launch(shot,folder)
    with sp.Popen(args,stdin=sp.PIPE) as enc:
        for i in range(shot.count):
            frame,sig=read_frame(sys.stdin.buffer)
            sample=frame[::12,::12,:]
            demand(np.std(sample)>431,('No detail',shot.slug,i))
            frames.append([i+shot.first,sig,hashlib.sha256(frame).hexdigest(),round(float(np.mean(sample)/257),4)])
            enc.stdin.write(memoryview(frame).cast('B'))
        enc.stdin.close()
        demand(enc.wait()==0,'Picture encoding')
    demand(not sys.stdin.buffer.read(1),'Extra frames')
    demand(len({r[1] for r in frames})==shot.count,'Duplicate exposures')
    formats={ext:validate(folder/('shot.'+ext),shot,codec) for ext,codec in TRACKS.items()}
    save(folder/'print.json',dict(formats=formats,records=frames))
if __name__=='__main__':printit(FILM[sys.argv[1]],Path(sys.argv[2]))
