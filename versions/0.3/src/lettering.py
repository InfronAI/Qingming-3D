"""Typeset titles for the edit and the comparison reels."""
from pathlib import Path
import subprocess as sp
import json
from plan import ROOT

PROGRAM=ROOT/'src/metal/Ink.mm'
TYPE=ROOT/'work/compiled/ink'
FONT=ROOT/'assets/Titles.otf'
SANS='PingFangSC-Medium'
HEAVY='PingFangSC-Semibold'
MONO='Menlo-Bold'


def text(words,x,y,size,color='fff4d9',anchor='middle',**styles):
    return dict(text=words,x=x,y=y,size=size,color=color,anchor=anchor,**styles)


def rect(x,y,w,h,color,radius=0):return dict(rect=[x,y,w,h],color=color,radius=radius)


def jobs(plates):
    TYPE.parent.mkdir(parents=True,exist_ok=True)
    if not TYPE.exists() or TYPE.stat().st_mtime<PROGRAM.stat().st_mtime:
        sp.run(['clang++','-O2','-fobjc-arc','-std=c++17',str(PROGRAM),'-o',str(TYPE),'-framework','Foundation',
                '-framework','CoreText','-framework','CoreGraphics','-framework','ImageIO'],check=True)
    request=[]
    for out,w,h,layers in plates:
        out.parent.mkdir(exist_ok=True,parents=True)
        request.append(dict(path=str(out),width=w,height=h,font=str(FONT if FONT.is_file() else ROOT/'.tools/font.otf'),layers=layers))
    sp.run([str(TYPE)],input=json.dumps(request,ensure_ascii=False).encode(),check=True)

