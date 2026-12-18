"""Both screening orders share the same native scenes and performances.
All program boundaries are integer seconds. Internal cuts are frame-based.
"""
from third import *
from production import OUTPUT,WORK,REVIEW,sha,demand,publish,save
from functools import lru_cache
from checklines import place
import csv,io,math,json

class Cut:
    def __init__(self,name,headline,scenes,acts):
        self.name=name
        self.title=headline
        self.scenes=scenes
        self.order={s.slug:i+1 for i,s in enumerate(scenes)}
        self.t={}
        self.spans=[]
        t=0
        for s in scenes:
            self.t[s.slug]=t
            a=START[s.slug]
            b=a+s.seconds
            if self.spans and self.spans[-1][1]==a:
                self.spans[-1][1]=b
            else:self.spans.append([a,b,t])
            t+=s.seconds
        self.seconds=t
        self.frames=t*FPS
        self.acts=acts
        self.lines=[]
        self.soundmarks={}
        for l in LINES:
            rec=place(l)
            for a,b,t in self.spans:
                if a<=l.at<b:
                    demand(rec['first_sample']>=a*48000 and rec['first_sample']+rec['samples']<=b*48000,('Partial line',l.key))
                    self.lines.append(replace(l,at=round(l.at+t-a,5)))
                    self.soundmarks[l.key]=rec['first_sample']+(t-a)*48000,rec['samples']
                    break
        self.family=OUTPUT/name
        self.movie=self.family.with_suffix('.mp4')
    def chapter(self,t):
        return max(i for i,(k,title) in enumerate(self.acts,1) if t>=self.t[k])
    def scene(self,t):
        return next(s for s in reversed(self.scenes) if self.t[s.slug]<=t)
    def chapters(self):
        changes=[self.t[k]*FPS for k,_ in self.acts]+[self.frames]
        return [dict(id=i,start=changes[i],end=changes[i+1],time_base=Fraction(1,FPS),
                    metadata=dict(title=f'{i+1:02d}  {title}')) for i,(_,title) in enumerate(self.acts)]
    def path(self,ext):
        return self.family.with_suffix('.'+ext)
    def from_master(self,frame):
        return next((frame+(t-a)*FPS for a,b,t in self.spans if a*FPS<=frame<b*FPS),None)

LONG=Cut('Third-Note',TITLE,CUT,CHAPTERS)
STORY=Cut('Third-Note-Story',TITLE+' · 故事版',
      [s for s in CUT if s.slug in NEW or s.slug in 'brook train tables reach street tower avenue'.split()
       or START['look']<=START[s.slug]<=START['relief']],
      [('brook','蚂蚁听见了'),('tables','一文钱'),('reach','把路让开'),('listen','第三声'),('tower','再来一回')])
SHARE=OUTPUT/'Third-Note-Share.mp4'
STORY_SHARE=OUTPUT/'Third-Note-Story-Share.mp4'
demand((LONG.frames,STORY.frames)==(10800,5760),'Edit length')

def tc(f):
    return f'{f//(3600*FPS):02}:{f//(60*FPS)%60:02}:{f//FPS%60:02}:{f%FPS:02}'
def unstamp(word):
    h,m,s,f=map(int,word.split(':'))
    return ((h*60+m)*60+s)*FPS+f
@lru_cache(None)
def parent_edits():
    path=ARCHIVE/'output/Camera-cuts.edl'
    return [unstamp(s.split()[-2]) for s in path.read_text().splitlines() if s and s[0].isdigit()]
def edits(s):
    if s.slug in NEW:return [round(c*FPS) for c in s.cuts]
    return [f-s.start*FPS for f in parent_edits() if s.start*FPS<=f<s.end*FPS]

def shot_table(cut):
    rows=[]
    for i,s in enumerate(cut.scenes,1):
        slug=s.slug
        sec=cut.t[slug]
        lines=[l for l in cut.lines if sec<=l.at<sec+s.seconds]
        rows.append(dict(n=i,id=slug,name=s.title,start=sec,duration=s.seconds,
           chapter=cut.chapter(sec),stop=sec+s.seconds,first=sec*FPS+1,last=(sec+s.seconds)*FPS,
           story=s.note,version='0.6' if slug in NEW else '0.5',lines=[l.key for l in lines],
           cuts=edits(s),master=START[slug]))
    return rows

def edit_files(cut):
    table=shot_table(cut)
    tone='长卷版' if cut is LONG else '故事版'
    key='shots' if cut is LONG else 'story-shots'
    save(OUTPUT/(key+'.json'),table)
    f=io.StringIO()
    w=csv.writer(f)
    w.writerow(['顺序','章','章节','场名','代号','首帧','尾帧','入点','出点（不含）','时长（秒）','内容','画面来源',
                '源文件','源入点','原片入点','场内切点（零起帧）','对白编号'])
    edl=['TITLE: THIRD NOTE '+cut.name.upper(),'FCM: NON-DROP FRAME','']
    num=0
    for s,row in zip(cut.scenes,table):
        key=s.slug
        origin=0 if key in NEW else s.start*FPS
        path='scenes/'+key+'.blend' if key in NEW else '../0.5/output/Qingming.mp4'
        pts=row['cuts']
        demand(pts and pts[0]==0 and sorted(set(pts))==pts,(key,pts))
        for a,b in zip(pts,pts[1:]+[s.count]):
            num+=1
            start=row['first']-1
            # Both edit lists reference the identical high-resolution
            # picture. The story EDL can be conformed without re-encoding.
            x=tc(START[key]*FPS+a);y=tc(START[key]*FPS+b)
            edl.extend([f'{num:03d}  THIRD    V     C        {x} {y} {tc(start+a)} {tc(start+b)}',
                '* FROM CLIP NAME: Third-Note.mp4',f'* COMMENT: {key} / {pts.index(a)+1:02d}',''])
        w.writerow([row['n'],row['chapter'],cut.acts[row['chapter']-1][1],s.title,key,row['first'],row['last'],
            tc(row['first']-1),tc(row['last']),s.seconds,s.note,row['version'],path,tc(origin),tc(START[key]*FPS),
            ' '.join(str(n) for n in pts),' '.join(row['lines'])])
    publish(OUTPUT/('shots.csv' if cut is LONG else 'story-shots.csv'),'\ufeff'+f.getvalue())
    publish(cut.path('edl'),'\r\n'.join(edl))
    meta=[';FFMETADATA1','title='+cut.title,'album=汴河 · 0.6','comment='+NOTE,'genre=Animation']
    for c in cut.chapters():
        meta.extend(['[CHAPTER]','TIMEBASE=1/24','START='+str(c['start']),'END='+str(c['end']),'title='+c['metadata']['title']])
    publish(cut.path('ffmeta'),'\n'.join(meta)+'\n')
    print(tone,len(table),'scenes',num,'camera shots',len(cut.lines),'lines',cut.frames,'frames')

if __name__=='__main__':
    for cut in [LONG,STORY]:edit_files(cut)
