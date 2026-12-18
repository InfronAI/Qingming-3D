"""One minute, before the answer. All movements play at original speed.
The final two beats repeat over a moving detail of the fish drum.
"""
import os,sys,subprocess as sp,tempfile,shutil
from edit6 import *
from captions6 import cues
from cut6 import SOURCE,PARENT_SHA,new_result
from phone6 import FF,LABELS,FLAGS,lettering
from lettering import jobs,text,rect
from mix6 import VOICES,EFFECTS,SR
import soundfile as sf
import numpy as np

TEASER=REVIEW/'One-Minute.mp4'
SCORE=[('ant',0,352),('pact',0,352),('lane',0,321),('bow',60,108),('listen',0,257)]
TITLE_FRAMES=50
N=sum(n for _,_,n in SCORE)
CLOCK=SR//FPS
WIDTH=1440
HEIGHT=720
demand(N+TITLE_FRAMES==60*FPS,N)

def script():
    lines=[]
    span=0
    for k,skip,n in SCORE:
        start=START[k]*FPS+skip
        for c in cues():
            if start<=c['in']<start+n:
                demand(c['out']<=start+n and c['start']>=start/FPS and c['end']<=(start+n)/FPS,c)
                lines.append(dict(c,**{'in':c['in']-start+span,'out':c['out']-start+span}))
        span+=n
    demand(len(lines)==18 and lines[-1]['id']=='onlycart','Preview script')
    return lines

def music(target):
    wave=np.zeros((60*SR,2),'f')
    # Across a picture edit, loan just a few frames of neighbouring
    # ambience. Never cross a syllable through the incoming picture.
    t=0
    d=3*CLOCK
    with sf.SoundFile(VOICES) as v,sf.SoundFile(EFFECTS) as m:
        for i,(slug,skip,n) in enumerate(SCORE):
            start=(START[slug]*FPS+skip)*CLOCK
            length=n*CLOCK
            a=d if i else 0
            b=d if i+1<len(SCORE) else TITLE_FRAMES*CLOCK
            v.seek(start)
            speech=v.read(length,dtype='float32')
            r=np.linspace(0,1,600,dtype='f')[:,None]
            speech[:len(r)]*=r
            speech[-len(r):]*=r[::-1]
            wave[t:t+length]+=speech
            m.seek(start-a)
            ambience=m.read(a+length+b,dtype='float32')
            fade=np.sin(np.linspace(0,np.pi*.5,2*d,dtype='f'))[:,None]
            if a:ambience[:2*d]*=fade
            if b==d:ambience[-2*d:]*=fade[::-1]
            wave[t-a:t+length+b]+=ambience
            t+=length
    from calls6 import signals
    s=NEW['pact']
    beats,_=signals(s)
    first=s.beats[0]*CLOCK
    from_frame=first-4*CLOCK
    count=39*CLOCK
    phrase=beats[from_frame:from_frame+count].copy()
    phrase[:960]*=np.linspace(0,1,960,dtype='f')[:,None]
    phrase[-3000:]*=np.linspace(1,0,3000,dtype='f')[:,None]
    wave[t+4*CLOCK:t+4*CLOCK+count]+=phrase*.933
    wave[:7200]*=np.linspace(0,1,7200,dtype='f')[:,None]
    wave[-26100:]*=np.linspace(1,0,26100,dtype='f')[:,None]
    wave*=min(1.,.786/max(.001,np.max(np.abs(wave))))
    sf.write(target,wave,SR,subtype='PCM_24')

def slates(home):
    cards=[]
    for i in range(3):
        p=home/f'card{i}.png'
        layers=[rect(0,0,720,720,'123a34'),rect(0,0,6,720,'b9442a'),
           text('清明上河图',367,230,37,'ddc9a2',tracking=11),
           text('第三声',369,405,136,'f9ead2',tracking=17),
           rect(199,507,100,1,'aa9977'),rect(429,507,100,1,'aa9977')]
        for j in range(3):
            x=322+j*42
            layers.extend([rect(x-10,497,20,20,'e88b57' if j<i else 'd2bb92',10),
               rect(x-7,500,14,14,'e88b57' if j<i else '123a34',7)])
        cards.append((p,720,720,layers))
    jobs(cards)
    # The three short holds turn on the first and second dots on their
    # own beats. The unanswered third spot stays hollow until the cut.
    return cards

def raw(file,at,count,filtergraph,pipe):
    args=[*FF,'-threads','2','-filter_threads','1','-ss',f'{max(0,at-.25)/FPS:.9f}','-i',str(file),
          '-an','-sn','-dn','-frames:v',str(count),'-vf',filtergraph,'-pix_fmt','yuv420p',
          '-threads:v','1','-f','rawvideo','pipe:1']
    with sp.Popen(args,stdout=sp.PIPE) as proc:
        shutil.copyfileobj(proc.stdout,pipe,1024*256)
        demand(proc.wait()==0,'Reading '+file.name)

def build():
    lines=script()
    demand(sha(SOURCE)==PARENT_SHA,'Source print')
    clips=[]
    for slug,skip,n in SCORE:
        if slug in NEW:
            clips.append((new_result(NEW[slug]),skip,n))
        else:
            clips.append((SOURCE,FILM[slug].start*FPS+skip,n))
    with tempfile.TemporaryDirectory(dir=WORK,prefix='minute-') as key:
        tmp=Path(key)
        cards=slates(tmp)
        wav=tmp/'Mix.wav'
        music(wav)
        mask=lettering(tmp,WIDTH,lines,1440)
        result=WORK/'lab'/TEASER.name
        top=HEIGHT-2*round(WIDTH*.0407)
        marks=[0]
        for slug,skip,n in SCORE:marks.append(marks[-1]+n)
        cmd=[*FF,'-filter_complex_threads','1','-threads','1','-f','rawvideo','-framerate','24','-video_size','1440x720',
             '-pix_fmt','yuv420p','-i','pipe:0','-threads','1','-f','concat','-safe','0','-i',str(mask),'-i',str(wav),
             '-filter_complex',('[0:v]setparams=range=limited:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709,setsar=1[pic];'
               '[1:v]scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1,format=yuva420p,fps=24[cc];'
               f'[pic][cc]overlay=0:{top}:format=yuv420:eof_action=pass,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709[film]'),
            '-map','[film]','-map','2:a:0','-c:v','libx264','-threads:v','2','-pix_fmt','yuv420p',
            '-profile:v','high','-level:v','4.0','-g','72','-keyint_min','1','-preset','fast','-crf','17.9',
            '-force_key_frames',','.join(f'{x/FPS:.7f}' for x in marks),
            '-fps_mode','passthrough','-x264-params','colorprim=bt709:transfer=iec61966-2-1:colormatrix=bt709','-c:a','aac','-b:a','256k',*LABELS,*FLAGS,
            '-metadata','title='+TITLE+' · 一分钟预告','-metadata','comment='+NOTE,'-metadata:s:a:0','language=zho',str(result)]
        with sp.Popen(cmd,stdin=sp.PIPE) as process:
            for path,start,n in clips:
                raw(path,start,n,'scale=1440:720:flags=lanczos+accurate_rnd:in_range=tv:out_range=tv,setsar=1,format=yuv420p',process.stdin)
            # Retain the native camera movement in the square crop of
            # the original drum close-up. Nothing is re-timed.
            with sp.Popen([*FF,'-threads','2','-i',str(clips[0][0]),'-threads','1','-i',str(cards[0][0]),
                    '-threads','1','-i',str(cards[1][0]),'-threads','1','-i',str(cards[2][0]),
                    '-filter_complex_threads','1','-filter_complex',
                    ('[0:v]crop=1080:1080:536:0,scale=720:720:flags=lanczos,pad=1440:720:0:0:black,setsar=1[fish];'
                     '[1:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p[s0];'
                     '[2:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p[s1];'
                     '[3:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p[s2];'
                     '[fish][s0]overlay=720:0[x];[x][s1]overlay=720:0:enable=gte(n\\,8)[y];'
                     '[y][s2]overlay=720:0:enable=gte(n\\,19),format=yuv420p[title]'),
                    '-map','[title]','-frames:v','50','-pix_fmt','yuv420p','-threads:v','1','-f','rawvideo','pipe:1'],stdout=sp.PIPE) as end:
                shutil.copyfileobj(end.stdout,process.stdin,1024*256)
                demand(end.wait()==0,'End card')
            process.stdin.close()
            demand(process.wait()==0,'Minute')
        info=verify(result)
        result.replace(TEASER)
        save(REVIEW/'minute.json',info)
        print('Preview',TEASER,info,flush=True)
def verify(path=TEASER):
    from media6 import probe,verify_ink
    data=probe(path,60,WIDTH,landmarks=[0,352,704,1025,1133,1390])
    data['ink']=verify_ink(path,WIDTH,script(),1440)
    data['order']=SCORE
    return data
if __name__=='__main__':build()
