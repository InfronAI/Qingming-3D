"""Spoken captions. Sound and native camera edits share the 24 fps clock.
Caption ends are exclusive. A cue cannot span the next speaker's entrance.
"""
from production import ROOT,WORK,OUTPUT,REVIEW,save,publish,demand,sha
from story import ACTS,FILM,LENGTH,LAST,FPS,at
from libretto import LINES
from speech_motion import clock
import json,io,csv,math
from fractions import Fraction
LANG={'zh':'zh','en':'en','who':'who'}
FAMILY=OUTPUT/'Qingming'
META=FAMILY.with_suffix('.ffmeta')
LABEL='清明上河图 · 汴河人声'
NOTE='北宋张择端《清明上河图》卷的三维演绎。对白为本片创作，普通话由 AI 合成。'
def stamp(i,sep='.'):
    ms=round(i*1000/FPS)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}{sep}{ms%1000:03}'
def minute(t):
    t=int(t)
    return f'{t//60:02}:{t%60:02}'
def cues():
    result=[]
    for i,line in enumerate(LINES):
        mark=clock(line)
        words=line.words
        start=mark['first_sample']/48000.
        stop=(mark['first_sample']+mark['samples'])/48000.
        begin=max(0,math.floor(line.at*FPS)-1)
        next_in=math.floor(LINES[i+1].at*FPS)-1 if i+1<len(LINES) else LAST
        end=min(next_in-1,max(begin+round(1.142*FPS),math.ceil(stop*FPS)+5))
        demand(end-begin>=19,line.key)
        if result:demand(begin>result[-1]['out'],line.key)
        shot=at((line.at+stop)*.5)
        result.append(dict(n=i+1,id=line.key,person=line.actor,role=line.who,**{'in':begin,'out':end},
            start=round(start,6),end=round(stop,6),at=line.at,zh=words,en=line.english,
            who='〔'+line.who+'〕'+words,shot=shot.slug,chapter=shot.chapter))
    return result

def render(seq,lang,vtt=False):
    out=['WEBVTT',''] if vtt else []
    for i,cue in enumerate(seq,1):
        a,b=(stamp(cue[k],'.' if vtt else ',') for k in ('in','out'))
        words=cue[lang]
        out.extend([str(i),a+' --> '+b,words,''])
    return '\n'.join(out)+'\n'

def chapters():
    ch=[]
    for j,(name,eng,t) in enumerate(ACTS):
        end=ACTS[j+1][2] if j+1<len(ACTS) else LENGTH
        ch.append(dict(id=j,start=t*FPS,end=end*FPS,time_base=Fraction(1,FPS),metadata={'title':f'{j+1:02d}  '+name}))
    return ch

def metadata():
    lines=[';FFMETADATA1','title='+LABEL,'album=汴河 · 0.5','comment='+NOTE,'genre=Animation']
    for c in chapters():
        lines.extend(['[CHAPTER]','TIMEBASE=1/24','START='+str(c['start']),'END='+str(c['end']),'title='+c['metadata']['title']])
    publish(META,'\n'.join(lines)+'\n')


def book(seq):
    notes=['# 清明上河图 · 汴河人声','','三维动画对白本　｜　五分钟　｜　普通话','',NOTE,'',
        '时间从成片第一帧算起。角色名称用来区分说话人。台词和应答的先后是动画里的安排。','']
    f=io.StringIO()
    fields=['编号','章','镜头','人物','台词','英文','说话起点（秒）','说话终点（秒）','首采样','采样数','字幕入帧（从零起）','字幕出帧（不含）','干声文件']
    cw=csv.writer(f)
    cw.writerow(fields)
    chapter=0
    for cue,line in zip(seq,LINES):
        record=clock(line)
        if cue['chapter']!=chapter:
            chapter=cue['chapter']
            name,_,t=ACTS[chapter-1]
            notes+=['## '+minute(t)+'　'+name,'','| 时间 | 人物 | 台词 |','| --- | --- | --- |']
        notes.append('| '+minute(cue['at'])+' | '+line.who+' | '+line.words+' |')
        if line==LINES[-1] or seq[cue['n']]['chapter']!=chapter:notes.append('')
        cw.writerow([cue['n'],chapter,cue['shot'],line.who,line.words,line.english,cue['start'],cue['end'],record['first_sample'],
                   record['samples'],cue['in'],cue['out'],'assets/actors/'+line.key+'.wav'])
    publish(OUTPUT/'Dialogue.md','\n'.join(notes))
    publish(OUTPUT/'Dialogue.csv','\ufeff'+f.getvalue())

def build():
    seq=cues()
    for lang in LANG:
        for fmt in ('srt','vtt'):
            publish(OUTPUT/f'Qingming.{lang}.{fmt}',render(seq,lang,fmt=='vtt'))
    save(REVIEW/'cues.json',seq)
    metadata()
    book(seq)
    import shot_register
    shot_register.build(seq)
    print(len(seq),'cues',sum(c['out']-c['in'] for c in seq)/FPS,'caption seconds')
if __name__=='__main__':build()

