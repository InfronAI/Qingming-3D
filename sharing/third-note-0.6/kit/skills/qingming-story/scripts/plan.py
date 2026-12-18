"""Export both clocks and the unrounded speech onsets. Python 3.9+."""
import argparse,csv,json,sys
from pathlib import Path
DEFAULT=Path(__file__).resolve().parent.parent/'assets/film.json'
def need(ok,msg):
    if not ok:raise ValueError(str(msg))
def tc(n):
    return f'{n//86400:02}:{n//1440%60:02}:{n//24%60:02}:{n%24:02}'
def csvout(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream)
        for row in rows:
            writer.writerow(["'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x for x in row])
def plan(db,out):
    need((db['fps'],db['hz'])==(24,48000),'本表采用 24 fps、48 kHz')
    scenes=db['scenes']
    ids=[s['id'] for s in scenes]
    order=db['story']
    need(ids and order and len(set(ids))==len(ids),'场次必须非空，场次代号不能重复')
    need([k for k in ids if k in order]==order,'故事版应是原顺序的子集')
    seen=set()
    for s in scenes:
        k=s['id'];cuts=s['cuts']
        need(isinstance(s['frames'],int) and cuts and cuts[0]==0 and sorted(set(cuts))==cuts and cuts[-1]<s['frames'] and all(type(f)==int for f in cuts),k)
        for e in s.get('events',[]):need(type(e['frame'])==int and e['frame']<s['frames'] and e['seconds']>0,(k,e))
        for l in s['lines']:
            need(l['id'] not in seen and l['text'].strip() and l['role'].strip() and l['samples']>0,(k,l['id']))
            seen.add(l['id'])
    exports={}
    starts={}
    for tag,choices in [('scroll',ids),('story',order)]:
        start=0;previous=0;roles=set();rows=[];dialogue=[];events=[];head={}
        for i,s in enumerate(scenes):
            k=s['id']
            if k not in choices:continue
            t=head[k]=start
            start+=s['frames']
            for j,(x,y) in enumerate(zip(s['cuts'],s['cuts'][1:]+[s['frames']])):
                rows.append([k,s['name'],j+1,x+1,y,tc(t+x),tc(t+y),s['note']])
            for l in s['lines']:
                a=t*2000+l['from_sample'];b=a+l['samples']
                need(a>=previous and (l['from_sample']>=0 or (i>0 and ids[i-1] in choices)),('台词重叠或剪掉句首',k,l['id']))
                need(b<=start*2000 or (i+1<len(ids) and ids[i+1] in choices),('剪掉句尾',k,l['id']))
                previous=b;roles.add(l['role'])
                dialogue.append([k,l['id'],l['role'],l['text'],tc(a//2000),a,l['samples'],l.get('delivery','')])
            for e in s.get('events',[]):
                f=e['frame']
                local=max(0,f)
                duration=min(s['frames']/24,f/24+e['seconds'])-local/24
                if duration>0:
                    events.append([k,e['name'],local+1,tc(t+local),(t+local)*2000,round(duration,6),max(0,-f)])
        starts[tag]=head
        exports[tag+'-shots']=[['场次','场名','机位段','场内首帧','场内末帧','全片入点','全片出点（不含）','动作']]+rows
        exports[tag+'-lines']=[['场次','录音','角色','台词','全片起始时码','全片起始采样','采样数','表演提示']]+dialogue
        exports[tag+'-sounds']=[['场次','动作','Blender帧','全片时码','全片起始采样','场内秒数','预滚帧数']]+events
        print(tag,tc(start),len(head),'场',len(rows),'机位段',len(dialogue),'句',len(roles),'个角色名')
    page=['# '+db['title'],'','场内帧从 1 开始。全片时码从 0 开始，最后两位为帧。','']
    for s in scenes:
        k=s['id']
        if not s['lines'] and not s.get('events'):continue
        page+=['## '+s['name']+'　'+k,'','　·　'.join(('故事版 ' if tag=='story' else '长卷版 ')+tc(starts[tag][k]) for tag in ('story','scroll') if k in starts[tag]),'',s['note'],'']
        points=[(l['from_sample']//2000,'**'+l['role']+'**　'+l['text']) for l in s['lines']]
        points+=[(max(0,e['frame']),'［'+('延续中的' if e['frame']<0 else '')+e['name']+'］') for e in s.get('events',[]) if e['name'] not in ('衣袖','脚步','麻绳','吸气','挥槌')]
        for f,v in sorted(points):page+=['第 '+str(f+1)+' 帧　'+v if f>=0 else '上场提前 '+str(-f)+' 帧入声　'+v,'']
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in exports.items():csvout(out/(name+'.csv'),rows)
    (out/'script.md').write_text('\n'.join(page),encoding='utf-8')
    print(out.resolve())
def main():
    a=argparse.ArgumentParser(description='导出长卷和故事版的精确镜头、对白及音效表')
    a.add_argument('--input',default=DEFAULT,type=Path)
    a.add_argument('--out',default=Path('plan-output'),type=Path)
    o=a.parse_args()
    plan(json.loads(o.input.read_text(encoding='utf-8')),o.out)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as e:sys.exit(str(e))
