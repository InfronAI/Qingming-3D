"""A fast 24 fps work print for timing and editorial review.
The final conform never reads this directory or depends on a draft.
"""
import os,sys,subprocess as sp,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from third import ROOT,NEW,FPS,START,ARCHIVE,MOVIE
from production import WORK,REVIEW,demand,save,publish,sha

DIR=WORK/'dailies'
OPTIONS=['-map','0:v:0','-an','-sn','-dn','-map_metadata','-1','-map_chapters','-1',
   '-c:v','libx264','-threads:v','3','-g','48','-sc_threshold','0','-crf','17','-pix_fmt','yuv420p',
   '-color_trc','iec61966-2-1','-colorspace','bt709','-color_primaries','bt709','-color_range','tv',
   '-preset','veryfast','-video_track_timescale','24000']
CMD=['ffmpeg','-nostdin','-y','-loglevel','error','-xerror','-filter_threads','2','-threads','2']

def low(s,dest):
    import bpy
    from instant import Stage
    with tempfile.TemporaryDirectory(dir=DIR) as tmp:
        png=Path(tmp)/'frame.png'
        scene=bpy.context.scene
        scene.frame_set(1)
        stage=Stage(scene,(960,480,1,2048,1536,768,5,2))
        try:
            process=[*CMD,'-framerate','24','-f','image2pipe','-vcodec','png','-i','pipe:0',
                '-vf','scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuv420p',
                *OPTIONS,str(dest)]
            with sp.Popen(process,stdin=sp.PIPE) as enc:
                for i in range(s.count):
                    stage.expose(i+1,png,8)
                    enc.stdin.write(png.read_bytes())
                enc.stdin.close()
                demand(enc.wait()==0,s.slug)
        finally:stage.close()

def sample(s):
    dest=DIR/(s.slug+'.mp4')
    meta=dest.with_suffix('.json')
    expected=sha(s.path) if s.slug in NEW else '0.5'
    if dest.is_file() and meta.is_file():
        obj=json.loads(meta.read_text())
        if obj.get('negative')==expected and obj.get('sha256')==sha(dest):return dest
    staged=dest.with_suffix('.part.mp4')
    src=None
    offset=0
    if s.slug not in NEW:
        src=ARCHIVE/'output/Qingming.mp4'
        offset=s.start
    else:
        plate=REVIEW/'frames'/(s.slug+'.json')
        clip=WORK/'shots'/(s.slug+'.mp4')
        if plate.exists() and clip.is_file():
            history=json.loads(plate.read_text())
            if history['recipe']['scene']==expected and history['media']['sha256']==sha(clip):src=clip
    print('Drafting',s.slug,src or s.path,flush=True)
    if src:
        sp.run([*CMD,'-ss',str(offset),'-i',str(src),'-t',str(s.seconds),
          '-vf','scale=960:480:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1',*OPTIONS,str(staged)],check=True)
    else:
        with (DIR/(s.slug+'.log')).open('w') as logfile:
            sp.run([str(ROOT/'blend'),'-t','3',str(s.path),'--python-exit-code','1','-P',str(Path(__file__).resolve()),
                '--','blender',s.slug,str(staged)],cwd=ROOT,stdout=logfile,stderr=sp.STDOUT,check=True)
    probe=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(staged)])
    demand(int(probe)==s.count,s.slug)
    staged.replace(dest)
    save(meta,dict(negative=expected,sha256=sha(dest)))
    return dest

def draft(reuse=False):
    from cut6 import LONG,STORY,encode_sound,timed_text
    from captions6 import build
    from phone6 import verify
    build()
    DIR.mkdir(parents=True,exist_ok=True)
    for cut in [STORY,LONG]:
        destination=DIR/cut.movie.name
        if reuse:
            demand(destination.is_file(),destination)
            for s in cut.scenes:
                note=json.loads((DIR/(s.slug+'.json')).read_text())
                expected=sha(s.path) if s.slug in NEW else '0.5'
                demand(note['negative']==expected,('Scenes changed, use ./make draft',s.slug))
            picture=['-i',str(destination)]
        else:
            samples=[sample(s) for s in cut.scenes]
            index=DIR/(cut.name+'.ffconcat')
            publish(index,'ffconcat version 1.0\n'+'\n'.join('file '+s.name for s in samples)+'\n')
            picture=['-f','concat','-safe','0','-i',str(index)]
        sound=encode_sound(cut)
        temp=DIR/'assembling.mp4'
        sp.run([*CMD,*picture,'-i',str(sound),'-i',str(cut.path('ffmeta')),
            '-map','0:v','-map','1:a','-map','1:s','-map_chapters','2','-map_metadata','2',
            '-metadata','title='+cut.title+' · 工作样片','-c','copy','-video_track_timescale','24000','-movie_timescale','24000',
            '-movflags','+faststart+write_colr',str(temp)],check=True)
        timed_text(temp)
        verify(temp,960,cut.frames,len(cut.acts))
        temp.replace(destination)
        print('Preview',destination,flush=True)
if __name__=='__main__':
    if 'bpy' in sys.modules:low(NEW[sys.argv[-2]],Path(sys.argv[-1]))
    else:draft('--recaption' in sys.argv)
