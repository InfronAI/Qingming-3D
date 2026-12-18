"""Clean speech, English, identified speakers and a sound-aware reading.
All starts and exclusive outs are integer frames of the selected cut.
"""
import math,csv,io
from edit6 import *

def minute(t):
    n=int(t)
    return f'{n//60:02d}:{n%60:02d}'

def cues(cut=LONG):
    out=[]
    for i,l in enumerate(cut.lines):
        sample,n=cut.soundmarks[l.key]
        z=sample/48000.
        end=(sample+n)/48000.
        a=max(0,math.floor(l.at*FPS)-1)
        stop=math.floor(cut.lines[i+1].at*FPS)-2 if i+1<len(cut.lines) else cut.frames
        b=min(stop,max(a+round(1.18*FPS),math.ceil(end*FPS)+4))
        demand(b-a>=19 and (not out or out[-1]['out']<a),(l.key,a,b))
        out.append(dict(n=i+1,id=l.key,person=l.actor,role=l.who,**{'in':a,'out':b},
          start=round(z,6),end=round(end,6),at=l.at,zh=l.words,en=l.english,
          who='〔'+l.who+'〕'+l.words,shot=cut.scene(l.at).slug,chapter=cut.chapter(l.at)))
    return out

def fx(cut):
    result=[]
    def add(slug,frame,b,zh):
        if slug not in cut.t:return
        a=cut.t[slug]*FPS+frame
        result.append((a,a+b,'［'+zh+'］'))
    # The named calls begin on their actual contact or whistle frames.
    for s in SCENES:
        if s.slug not in cut.t:continue
        for f in s.beats[::2]:
            add(s.slug,f,27 if s.slug!='buyer' else 23,'咚，咚' if len(s.beats)>1 else '小鼓响了一下')
        for i,f in enumerate(s.whistles):
            if s.slug=='again':
                text='噗，只有一股气' if not i else '爹终于吹响了口哨'
            elif s.slug=='answer':text='街那头传来一声口哨'
            elif s.slug=='other':text='车声里夹着一声口哨'
            elif s.slug=='sale':text='一声口哨'
            else:text='阿川吹了一声口哨'
            add(s.slug,f,26,text)
    for item in [
        ('brook',18,60,'鸟鸣，水声，几下拨弦'),('ant',285,23,'三个轻快的音符'),
        ('train',84,36,'驴铃声和蹄声'),('inlet',18,52,'木船拍水，渐近人声'),
        ('buyer',258,23,'车轮声由远而近'),('reach',10,56,'橹入水，鼓声渐紧'),
        ('lane',306,28,'急促的脚步远去'),('coil',11,36,'绳索掠过水面'),
        ('step',7,39,'木架和缆绳吱呀作响'),('belly',18,46,'桥洞里的回声'),
        ('listen',152,16,'像一声口哨'),('listen',168,36,'吱呀，吱呀……'),('answer',191,22,'四周静了下来'),
        ('sale',254,19,'叮，铜钱落案'),('avenue',35,70,'脚步渐远，弦音收住')]:add(*item)
    return sorted(result)

def identified(cut,lines):
    # An effect gets its own onset. If an actor is still speaking, keep
    # their line on the bottom row and bring the sound in above them.
    # Never reveal a reply, the coin or the squeak before it is heard.
    by_key={line['id']:line for line in lines}
    events=[{'in':x['in'],'out':x['out'],'cc':x['who'],'key':x['id']} for x in lines]
    events.extend({'in':a,'out':b,'cc':label} for a,b,label in fx(cut))
    seq=[]
    for event in sorted(events,key=lambda e:e['in']):
        a=event['in']
        if seq and seq[-1]['out']>a:
            prev=seq[-1]
            if 'key' in prev and 'key' not in event:
                talk=by_key[prev['key']]
                if talk['end']*FPS>a+1:
                    event['cc']+='\n'+talk['who']
                    event['key']=talk['id']
                    event['out']=max(event['out'],prev['out'])
            prev['out']=a
        seq.append(event)
    for c in seq:
        demand(0<=c['in']<=c['out']-15 and c['out']<=cut.frames and c['cc'].count('\n')<2,c)
    return seq

def write(seq,lang,vtt):
    def timecode(frame):
        ms=round(1000*frame/FPS)
        return f'{ms//3_600_000:02}:{ms//60_000%60:02}:{ms//1000%60:02}'+('.' if vtt else ',')+f'{ms%1000:03}'
    rows=['WEBVTT',''] if vtt else []
    for i,q in enumerate(seq,1):
        value=q[lang]
        if lang=='en' and len(value)>39:
            places=[p for p,c in enumerate(value) if c==' ']
            p=min(places,key=lambda j:abs(j-len(value)/2)-(5 if value[j-1] in ('.','!','?',',') else 0))
            value=value[:p]+'\n'+value[p+1:]
        rows.extend([str(i),timecode(q['in'])+' --> '+timecode(q['out']),value,''])
    return '\n'.join(rows)+'\n'

def book(full,short):
    lines=['# '+TITLE,'','阿梨头一回进城卖鼓。走散了，她敲两下，哥哥就吹一声口哨。','',
        '[长卷版](Third-Note.mp4)　·　[四分钟故事版](Third-Note-Story.mp4)　·　[分场选看](../index.html)','',
        '## 出场人物','',
        '**阿梨**　穿青衫、扎双髻，自己做了一面画着红鱼的小鼓。','',
        '**阿川**　阿梨的哥哥，黄衫白头巾，臂上盘着一捆麻绳。','',
        '**小七和爹**　在河边赶车的父子。小七一眼就认得那条鱼。','',
        '**茶婶**　红伞下的摊主。她记住了一个穿黄衫的年轻人。','',
        '下文按长卷版的出场顺序排列。括号内为故事版时间。','']
    file=io.StringIO()
    writer=csv.writer(file)
    writer.writerow(['编号','章','场','角色','台词','英文','长卷入点','长卷出点（不含）','故事入点','故事出点（不含）',
        '起始采样','采样数','台词编号','录音文件'])
    alt={v['id']:v for v in short}
    for s in CUT:
        group=[q for q in full if q['shot']==s.slug]
        if not group and s.slug not in NEW:continue
        extra='　（故事版 '+minute(STORY.t[s.slug])+'）' if s.slug in STORY.t else ''
        lines.extend(['## '+minute(START[s.slug])+'　'+s.title+extra,'',s.note,''])
        entries=[]
        for q in group:
            key=q['id']
            r=alt.get(key)
            writer.writerow([q['n'],q['chapter'],s.title,q['role'],q['zh'],q['en'],tc(q['in']),tc(q['out']),
              tc(r['in']) if r else '',tc(r['out']) if r else '',*LONG.soundmarks[key],key,'../assets/actors/'+key+'.wav'])
            entries.append((q['in'],'**'+q['role']+'**　'+q['zh']))
        for f,g,label in fx(LONG):
            if s.slug in NEW and START[s.slug]*FPS<=f<(START[s.slug]+s.seconds)*FPS:
                entries.append((f,'*'+label+'*'))
        for t,text in sorted(entries):lines.extend([text,''])
    lines.extend(['---','',NOTE,''])
    publish(OUTPUT/'Dialogue.md','\n'.join(lines))
    publish(OUTPUT/'Dialogue.csv','\ufeff'+file.getvalue())

def build():
    for c in (LONG,STORY):
        seq=cues(c)
        cc=identified(c,seq)
        for key in ('zh','en','who','cc'):
            for ext in ('srt','vtt'):
                publish(c.path(key+'.'+ext),write(cc if key=='cc' else seq,key,ext=='vtt'))
        save(c.path('cues.json'),dict(lines=seq,cc=cc))
        edit_files(c)
    book(cues(LONG),cues(STORY))
if __name__=='__main__':build()
