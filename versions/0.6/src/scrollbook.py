"""Reference details in the order of the film. S01 pixel coordinates
are measured on the uncropped public-domain handscroll, origin top left.
The reference reader never draws these images into the feature.
"""
from pathlib import Path
import subprocess as sp
from production import ROOT,REVIEW,sha,save,demand,token
from story import FILM,VIEW,ACTS
from folio import SHELF, read

SOURCE=SHELF/'images/song.jpg'
DETAIL=REVIEW/'scroll'
LOG=REVIEW/'scroll.json'
DIM=(38414,1800)
EDGE=(826,37594)  # between the two pale mounting strips
RAIL='route.jpg'
WIDTH=1440

def window(slug):
    x,y,w=VIEW[slug]
    w=round(w/4)*4
    h=w//2
    left=int(min(EDGE[1]-w,max(EDGE[0],2*round((x-w/2)/2))))
    top=int(min(DIM[1]-h,max(0,2*round((y-h/2)/2))))
    return [left,top,w,h]

def details(force=False):
    reference=read(SHELF/'images.json')[0]
    demand(reference['id']=='S01' and reference['sha256']==sha(SOURCE),'Source image')
    windows={name:window(name) for name in FILM}
    key=token([EDGE,windows,reference['sha256'],WIDTH,'ffmpeg-full-709-1'])
    prev=read(LOG) if LOG.is_file() else {}
    if not force and prev.get('key')==key and all((DETAIL/f).is_file() and sha(DETAIL/f)==s
                         for f,s in prev['files'].items()):return prev
    DETAIL.mkdir(parents=True,exist_ok=True)
    keys=list(FILM)
    for j in range(0,len(keys),18):
        slugs=keys[j:j+18]
        if j==0:slugs.append('route')
        graph=['[0:v]split='+str(len(slugs))+''.join(f'[v{i}]' for i in range(len(slugs)))]
        output=[]
        for i,name in enumerate(slugs):
            box=windows.get(name,[EDGE[0],0,EDGE[1]-EDGE[0],DIM[1]])
            w=3676 if name=='route' else min(WIDTH,box[2])
            h=180 if name=='route' else w//2
            crop=':'.join(map(str,[box[2],box[3],box[0],box[1]]))
            graph.append(f'[v{i}]crop={crop},scale={w}:{h}:flags=lanczos:in_range=pc:out_range=pc,setsar=1,format=yuvj444p[o{i}]')
            output+=['-map',f'[o{i}]','-frames:v','1','-threads:v','1','-q:v','2',DETAIL/(name+'.jpg')]
        sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-threads','2',
                '-filter_complex_threads','1','-i',SOURCE,'-filter_complex',';'.join(graph),*output],check=True)
        print('DETAILS',j,len(slugs),flush=True)
    hashes={name+'.jpg':sha(DETAIL/(name+'.jpg')) for name in [*keys,'route']}
    result=dict(key=key,source=reference,windows=windows,files=hashes)
    save(LOG,result)
    return result

if __name__=='__main__':details()

