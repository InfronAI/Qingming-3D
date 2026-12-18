"""Build the self-contained cinema page. No HTTP server or CDNs needed."""
import argparse
from html import escape
from pathlib import Path
from production import REVIEW, WORK, OUTPUT, ROOT, sha, demand, save
from folio import render_page, read
from story import FILM, ACTS, LAST, LENGTH, FPS, OFFSET
from margins import MARGINS
from contact_prints import frame,frames
from assembly import cues
from scrollbook import window,details,EDGE

INDEX=ROOT/'index.html'
COVER=REVIEW/'cover.jpg'
PREVIEW=ROOT/'.preview.html'
DATA=REVIEW/'screening.json'

def path(file):
    return str(file.relative_to(ROOT))

def props(draft=False):
    folder=WORK/'web' if draft else REVIEW
    shots=[]
    for name,s in FILM.items():
        view,action,fx=MARGINS[name]
        detail=REVIEW/'scroll'/(name+'.jpg')
        still=folder/'stills'/(name+'.jpg')
        for f in (still,detail):demand(f.is_file(),f)
        shots.append(dict(slug=s.slug,title=s.title,n=s.order,chapter=s.chapter,a=s.start,z=s.end,
              first=s.first,last=s.last,pick=frame(name),bridge=s.bridge,localFrame=s.origin,
              image=path(still),original=path(detail),box=window(s.slug),note=s.note,
              seen=view,move=action,sound=fx,scene=path(s.path)))
    acts=[dict(name=title,en=en,a=start,z=ACTS[k+1][2] if k+1<len(ACTS) else LENGTH,
          no=k+1,first=next(s.slug for s in FILM.values() if s.chapter==k+1))
          for k,(title,en,start) in enumerate(ACTS)]
    track=cues()
    return dict(shots=shots,acts=acts,length=LENGTH,last=LAST,fps=FPS,offset=OFFSET,
          tracks={k:v for k,v in track.items() if k!='chapters'},extent=EDGE,
          viewer='0.4',preview=draft)

def screen(draft=False):
    details()
    frames(draft)
    data=props(draft)
    folder=WORK/'web' if draft else REVIEW
    movie=REVIEW/'progress/to-bridge.mp4' if draft else OUTPUT/'Qingming.mp4'
    if draft and not movie.is_file():movie=OUTPUT/'Rainbow-Bridge.mp4'
    poster=folder/'cover.jpg'
    out=PREVIEW if draft else INDEX
    if not draft:
        demand(movie.is_file() and poster.is_file(),movie)
    def size(file):
        if not file.exists():return ''
        m=file.stat().st_size/1000000
        return f'{m/1000:.2f} GB' if m>=1000 else f'{m:.1f} MB'
    render_page('screening',out,data,movie=path(movie),poster=path(poster),folder=path(folder),
            big=size(OUTPUT/'Qingming.mov'),play=size(OUTPUT/'Qingming.mp4'),
            share=size(OUTPUT/'Qingming-Share.mp4'),paired=size(OUTPUT/'Qingming-Scroll.mp4'))
    if not draft:
        save(DATA,dict(page=sha(INDEX),movie=sha(movie),poster=sha(poster),source=sha(REVIEW/'scroll.json'),
             frames=LAST,stills=sha(REVIEW/'stills.json'),route='index.html#shot-hull',shots=len(data['shots'])))
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--draft',action='store_true')
    screen(p.parse_args().draft)

