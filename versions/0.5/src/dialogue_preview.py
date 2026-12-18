"""A fast spatial proof of one or more consecutive scenes on the same stage."""
import os,sys,bpy,subprocess as sp,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from production import ROOT,REVIEW,OUTPUT,WORK,FPS,demand,sha,save
from story import FILM
from instant import Stage
TAG=['-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-color_range','tv','-chroma_sample_location','left']
CONVERT='scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709:sws_dither=ed'
def play(keys,label):
    takes=[FILM[key] for key in keys]
    sc=bpy.context.scene
    demand(all(s.path==Path(bpy.data.filepath) for s in takes),keys)
    demand(takes[-1].end-takes[0].start==sum(s.seconds for s in takes),keys)
    a,b=takes[0].start,takes[-1].end
    sc.frame_set(takes[0].origin)
    settings=tuple(map(int,os.getenv("RUSH",'1280,640,1,2112,1792,832,5,2').split(',')))
    stage=Stage(sc,settings)
    video=Path(os.getenv('DIALOGUE_PROXIES',str(REVIEW/'progress')))/(label+'.mp4')
    video.parent.mkdir(parents=True,exist_ok=True)
    tag=TAG.copy()
    tag[5]='iec61966-2-1'
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        frame=Path(tmp)/'proof.png'
        out=Path(tmp)/'rehearsal.mp4'
        args=['ffmpeg','-v','error','-y','-nostdin','-f','image2pipe','-threads','2','-framerate','24',
             '-vcodec','png','-i','pipe:0','-ss',str(a),'-t',str(b-a),'-i',str(OUTPUT/'Qingming.wav'),
             '-map','0:v','-map','1:a','-af',f'afade=in:d=0.076,afade=out:st={b-a-.147}:d=.145'.replace('d=.145','d=0.145'),
             '-vf',CONVERT+',format=yuv420p',*tag,'-c:v','libx264','-preset','fast','-threads','3','-crf','15',
             '-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=汴河人声 · 表演小样',str(out)]
        with sp.Popen(args,stdin=sp.PIPE) as enc:
            for s in takes:
                for f in range(s.origin,s.origin+s.count):
                    stage.expose(f,frame,8)
                    enc.stdin.write(frame.read_bytes())
            enc.stdin.close()
            demand(enc.wait()==0,'encoding')
        out.replace(video)
    stage.close()
    print('PROOF',video,sha(video),flush=True)
if __name__=='__main__':
    name,*keys=sys.argv[sys.argv.index('--')+1:]
    play(keys,name)
