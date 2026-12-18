"""Extract the film's own illustrations. No generated/previs frames are
shipped. All numbers here are zero-based frame offsets within a scene.
"""
from edit6 import *
from captions6 import minute
from lettering import jobs,text,rect,MONO,SANS
import subprocess as sp,sys,tempfile,os
FF=['ffmpeg','-nostdin','-y','-v','error','-xerror','-filter_threads','2','-filter_complex_threads','2']
STILLS=dict(ant=206,pact=183,buyer=52,lane=309,listen=142,other=95,answer=381,sale=490,again=249)
PORTRAITS={L:('ant',213,.43,.386,.39),C:('ant',150,.55,.344,.364),
 K:('again',53,.448,.398,.37),F:('again',75,.505,.392,.38),W:('answer',164,.48,.395,.39)}
COVER=('ant',318)
def frame(src,slug,offset,output,width,crop=None):
    # Start just inside the preceding frame so FFmpeg returns exactly the
    # requested PTS, including non-terminating 1/24 values.
    moment=(STORY.t[slug]*FPS+offset-.25)/FPS
    filters=[]
    if crop:
        x,y,side=crop
        filters.append(f'crop=trunc(iw*{side}/2)*2:trunc(iw*{side}/2)*2:iw*{x}-ow/2:ih*{y}-oh/2')
    filters+=['scale='+str(width)+':-2:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc','setsar=1','format=yuvj444p']
    sp.run([*FF,'-ss',f'{moment:.8f}','-threads','2','-i',str(src),'-an','-sn','-dn','-vf',','.join(filters),
            '-frames:v','1','-q:v','2','-update','1',str(output)],check=True)
    demand(output.is_file() and output.stat().st_size>300,output)

def sheet(root):
    w,h=1728,1288
    pad=48
    stride=552
    layers=[rect(0,0,w,h,'f6f1e4'),rect(pad,47,6,64,'a13d29'),
        text('清明上河图',74,67,22,'4d645d','start',tracking=6),
        text('第三声',71,118,46,'1a322f','start',tracking=5),
        text('两声鼓，一声哨。',272,111,26,'66372a','start',tracking=2),
        text('故事版   04:00      /      长卷版   07:30',w-pad,105,22,'4d645d','end',face=SANS),
        rect(pad,h-74,w-pad*2,1,'b8ac93'),
        text('汴河    /    0.6',pad,h-33,20,'4d645d','start',face=SANS),
        text('每幅图下依次标出故事版和长卷版的起始时间',w-pad,h-33,19,'4d645d','end',face=SANS)]
    pics=[]
    for i,(slug,f) in enumerate(STILLS.items()):
        x=pad+(i%3)*stride
        y=152+352*(i//3)
        layers.extend([text('%02d'%(i+1),x,y+304,20,'a13d29','start',face=MONO),
          text(NEW[slug].title,x+45,y+305,28,'1a322f','start',maxWidth=303),
          text(minute(STORY.t[slug])+' / '+minute(LONG.t[slug]),x+528,y+303,20,'546860','end',face=MONO)])
        pics.append((root/'stills'/(slug+'.jpg'),x,y))
    with tempfile.TemporaryDirectory(dir=WORK) as home:
        base=Path(home)/'labels.png'
        jobs([(base,w,h,layers)])
        graph=['[0:v]format=rgb24[b0]']
        inputs=['-i',str(base)]
        for i,(p,x,y) in enumerate(pics,1):
            graph.extend([f'[{i}:v]scale=528:264:flags=lanczos,format=rgb24[s{i}]',
                        f'[b{i-1}][s{i}]overlay=x={x}:y={y}:format=rgb[b{i}]'])
            inputs.extend(['-threads','1','-i',str(p)])
        graph.append('[b9]scale=in_range=pc:out_range=pc:out_color_matrix=bt601,format=yuvj444p[out]')
        sp.run([*FF,*inputs,'-filter_complex',';'.join(graph),'-map','[out]','-q:v','2','-frames:v','1',
            '-update','1',str(root/'story.jpg')],check=True)

def gallery(draft=False):
    root=WORK/'ui' if draft else REVIEW
    src=WORK/'dailies'/STORY.movie.name if draft else STORY.movie
    if not draft:
        log=json.loads((REVIEW/(STORY.name+'-packets.json')).read_text())
        demand(sha(src)==log['film'],'Unverified film')
    target=root/'stills'
    target.mkdir(parents=True,exist_ok=True)
    frame(src,*COVER,root/'cover.jpg',960 if draft else 2160)
    for slug,f in STILLS.items():frame(src,slug,f,target/(slug+'.jpg'),768 if draft else 1080)
    for actor,(slug,f,*crop) in PORTRAITS.items():frame(src,slug,f,target/(str(actor)+'.jpg'),272,crop)
    sheet(root)
    print('Stills',root)
if __name__=='__main__':gallery('--draft' in sys.argv)
