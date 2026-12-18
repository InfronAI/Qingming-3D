"""A small, local audition of each exchange, using the matched dialogue stem.
Encoded separately to avoid inaccurate WAV seeking and to keep the replies
together. All timecodes below are referred to the same 48 kHz sample clock.
"""
from pathlib import Path
import json,subprocess as sp
from production import OUTPUT,REVIEW,WORK,ROOT,demand,sha,save
from subtext import cues,LABEL,NOTE
SOURCE=OUTPUT/'stems/Dialogue.wav'
DEST=OUTPUT/'voices'
LEDGER=REVIEW/'exchanges.json'
RATE=48000
BLOCKS=[
  ('驴队上路','easy'),('篱前问路','road willows'),('齐步抬轿','pace stride even'),
  ('脚夫卸货','where stack soft rest later'),('靠河这桌','cups window'),
  ('岸上应声','line heard'),('一齐使劲','heave ho'),
  ('隔水递绳','mast rope here catch'),('放桅绞绳','furl brace hold'),('过桥低头','down'),
  ('挥手道别','thanks farewell safe'),('小心车轮','wheel close'),('茶还烫着','rush hot'),
  ('平桥看水','watch ripple see'),('驼队借道','camel pass'),('店家斟茶','order serve enough enjoy'),
  ('街口让路','makeway letting'),('井边汲水','help lift place done'),
]
def plan():
    entries=cues()
    ids=[row['id'] for row in entries]
    demand([k for _,words in BLOCKS for k in words.split()]==ids,'Dialogue order')
    lines={c['id']:c for c in entries}
    events=[]
    for n,(title,words) in enumerate(BLOCKS,1):
        members=words.split()
        seq=[lines[x] for x in members]
        demand(len({s['chapter'] for s in seq})==1,title)
        a=round((seq[0]['start']-.133)*RATE)
        b=round((seq[-1]['end']+.43)*RATE)
        if events:demand(events[-1]['last']<=a,title)
        file=DEST/(f'{n:02}-'+members[0]+'.m4a')
        events.append(dict(n=n,name=title,file=str(file.relative_to(ROOT)),first=a,last=b,
          seconds=(b-a)/RATE,members=members,chapter=seq[0]['chapter'],
          entries=[[row['id'],round(row['start']-a/RATE,6),round(row['end']-a/RATE,6)] for row in seq]))
    return events

def build():
    DEST.mkdir(exist_ok=True,parents=True)
    info=plan()
    src=sha(SOURCE)
    recipe=sha(Path(__file__))
    old=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    if (old.get('recipe')==recipe and old.get('source')==src and old.get('set')==info
        and all((ROOT/r['file']).exists() and sha(ROOT/r['file'])==old['files'][r['file']] for r in info)):
        return info
    checks={}
    for e in info:
        dest=ROOT/e['file']
        tmp=WORK/(dest.stem+'-dialogue.m4a')
        n=e['last']-e['first']
        graph=(f"atrim=start_sample={e['first']}:end_sample={e['last']},asetpts=PTS-STARTPTS,"
               f"afade=in:ss=0:ns=576,afade=out:ss={n-4224}:ns=4224")
        sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-i',str(SOURCE),'-af',graph,
           '-map_metadata','-1','-map_chapters','-1','-c:a','aac','-b:a','288k','-ar','48000',
           '-metadata','title='+e['name'],'-metadata','album='+LABEL+' · 对白',
           '-metadata','track='+str(e['n'])+'/'+str(len(info)),'-metadata','comment='+NOTE,
           '-metadata:s:a:0','language=zho','-movflags','+faststart','-movie_timescale','48000',str(tmp)],check=True)
        v=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(tmp)]))['streams']
        demand(len(v)==1 and v[0]['duration_ts']==n and v[0]['channels']==2 and v[0]['time_base']=='1/48000',v)
        tmp.replace(dest)
        checks[e['file']]=sha(dest)
        print(e['name'],round(e['seconds'],3),flush=True)
    save(LEDGER,dict(source=src,recipe=recipe,set=info,files=checks))
    return info

if __name__=='__main__':build()

