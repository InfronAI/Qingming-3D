"""Conform the 54 shots without burn-ins, retiming or replacement angles.
Picture and sound of the 70-second insert have an independent set of
checksums from the restored short. Its working copy stays read-only.
"""
import argparse, csv, io
from production import ROOT, REVIEW, WORK, OUTPUT, sha, demand, save, publish, active, exclusive
from negatives import read, sequence, COMPLETE, validate
from story import FILM, NEW, RIVER, FPS, LENGTH, LAST, ACTS, OFFSET, ENGLISH
from margins import MARGINS
from scrollbook import window
from printing import WEB, MASTER, TRACK, print_roll, ffmeta
from score import SCORE, STEMS, SR, original
import deliver as lab

OUTPUTS=(WEB,MASTER)
META=REVIEW/'conform.json'
CAPS=OUTPUT/'captions'

def tc(f):
    return f'{f//(FPS*3600):02d}:{(f//(FPS*60))%60:02d}:{(f//FPS)%60:02d}:{f%FPS:02d}'

def cue_time(f,sep='.'):
    ms=round(f*1000/FPS)
    return f'{ms//3600000:02d}:{(ms//60000)%60:02d}:{(ms//1000)%60:02d}{sep}{ms%1000:03d}'

def cues():
    tracks={name:[] for name in ['zh-Hans','en','zh-Hans.cc','chapters']}
    for i,(zh,en,t) in enumerate(ACTS):
        end=ACTS[i+1][2] if i+1<len(ACTS) else LENGTH
        tracks['chapters'].append([t*FPS,end*FPS,f'{i+1:02d}　{zh}'])
    for s in FILM.values():
        a=s.first-1+7
        z=s.last-6
        if s.order==1:a+=12
        if s.order==len(FILM):z-=35
        tracks['zh-Hans'].append([a,z,s.note])
        tracks['en'].append([a,z,ENGLISH[s.slug]])
        tracks['zh-Hans.cc'].append([a,z,'［'+MARGINS[s.slug][2]+'］\n'+s.note])
    return tracks

def captions():
    files={}
    for lang,track in cues().items():
        for fmt in ('vtt','srt'):
            if fmt=='srt' and lang=='chapters':continue
            dest=CAPS/f'Qingming.{lang}.{fmt}'
            separator=',' if fmt=='srt' else '.'
            lines=[] if fmt=='srt' else ['WEBVTT','']
            prev=0
            for n,(a,z,text) in enumerate(track,1):
                demand(prev<=a<z<=LAST and z-a>FPS and text, (lang,n,text))
                lines.extend([str(n),cue_time(a,separator)+' --> '+cue_time(z,separator),text,''])
                prev=z
            publish(dest,'\n'.join(lines)+'\n')
            files[dest.name]=sha(dest)
    return files

def edit_lists():
    from folio import text_shots
    evidence={s['slug']:s['refs'] for s in text_shots()}
    buf=io.StringIO()
    writer=csv.writer(buf)
    writer.writerow(['镜','章','章节','镜头','代号','起帧','末帧','入点','出点（不含）','时长（秒）',
                     '场景','场景起帧','场景末帧','动作','画面可见','动画补足','声音',
                     '画卷来源','局部左上 X','局部左上 Y','像素宽','像素高','参考编号'])
    lines=['TITLE: QINGMING 0.4','FCM: NON-DROP FRAME','']
    cuts=[]
    for s in FILM.values():
        a,z=tc(s.first-1),tc(s.last)
        view,action,fx=MARGINS[s.slug]
        x,y,w,h=window(s.slug)
        name=ACTS[s.chapter-1][0]
        refs=list(dict.fromkeys(['S01']+evidence[s.slug]))
        writer.writerow([s.order,s.chapter,name,s.title,s.slug,s.first,s.last,a,z,s.seconds,s.path.name,
            s.origin,s.origin+s.count-1,s.note,view,action,fx,'宋本 S01',x,y,w,h,' '.join(refs)])
        lines.extend([f'{s.order:03d}  QINGMING V     C        {a} {z} {a} {z}',
                      '* FROM CLIP NAME: Qingming.mov','* COMMENT: '+s.slug,''])
        cuts.append(dict(index=s.order,name=s.title,slug=s.slug,chapter=s.chapter,start=s.first,end=s.last,
                        in_point=a,out_point=z,scene=s.path.name,local_frame=s.origin,seconds=s.seconds,
                        action=s.note,visible=view,added=action,sound=fx,reference=refs,region=[x,y,w,h]))
    publish(OUTPUT/'shots.csv','\ufeff'+buf.getvalue())
    publish(OUTPUT/'Qingming.edl','\r\n'.join(lines)+'\r\n')
    save(REVIEW/'feature-cut.json',cuts)
    ffmeta(OUTPUT/'Qingming.ffmeta')
    return captions()

def check_audio():
    score=read(SCORE)
    demand(score['mix_sha256']==sha(TRACK) and score['frames']==LAST,'Mix has changed')
    demand(score['samples']==LENGTH*SR and score['rate']==SR,'Audio length')
    demand(len(score['tracks'])==10 and score['sum_residual_max']<2e-6,'Stems')
    for s in score['tracks']:
        path=STEMS/s['file']
        demand(sha(path)==s['sha256'],path)
    original()
    return score

def short_print():
    info=read(REVIEW/'print-Rainbow-Bridge.json')
    for name,p in (('web',lab.MOVIE),('master',lab.MASTER),('audio',lab.WAV)):
        demand(sha(p)==info[name+'_sha256'],p)
    demand(info['frames']==70*FPS and info['previous_frame_weight']==0,'Bridge timing')
    demand([k['slug'] for k in info['cuts']]==list(RIVER),'Bridge angles')
    return info

def same_bridge(long,short):
    centre=[r for r in long['cuts'] if r['slug'] in RIVER]
    demand(len(centre)==16 and centre==long['cuts'][18:34],'Missing bridge cut')
    for x,y in zip(centre,short['cuts'],strict=True):
        demand(x['slug']==y['slug'] and x['head']==y['head']+OFFSET*FPS and
               x['tail']==y['tail']+OFFSET*FPS and x['grade_sha256']==y['grade_sha256'],
               'Bridge exposure mismatch '+x['slug'])
    return dict(first=centre[0]['head'],last=centre[-1]['tail'],frames=70*FPS,
                shots=16,identical_graded_inputs=True)

def conform(force=False,rolling=False):
    active()
    if not rolling:validate()
    score=check_audio()
    short=short_print()
    subs=edit_lists()
    print('CONFORM',len(FILM),'cuts,',len(ACTS),'chapters',flush=True)
    first=print_roll(False,WEB,MASTER,TRACK,again=force,rolling=rolling)
    if rolling:validate()
    demand(first['audio_sha256']==score['mix_sha256'],'Mix changed during conform')
    match=same_bridge(first,short)
    save(META,dict(frames=LAST,seconds=LENGTH,rate=FPS,shots=len(FILM),new=len(NEW),
              chapters=ACTS,bridge=match,captions=subs,source=sha(COMPLETE),score=sha(SCORE),
              movies={WEB.name:first['web_sha256'],MASTER.name:first['master_sha256']},
              screening=WEB.name,master=MASTER.name))
    print('CONFORM',LAST,'frames, bridge',match,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',nargs='?',choices=['output','lists','again','rolling'],default='output')
    a=p.parse_args()
    with exclusive('conform'):
        if a.mode=='lists':edit_lists()
        else:conform(a.mode=='again',a.mode=='rolling')

