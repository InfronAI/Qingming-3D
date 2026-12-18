"""Continuity tests independent of the Blender render workers.
A scene file is the authority for picture. The dry WAV and marks are the
authority for dialogue. There are 2,000 samples in each exposure.
"""
import sys,os,re,subprocess as sp,math,hashlib
from contextlib import ExitStack
import numpy as np
import soundfile as sf
from edit6 import *
from checklines import DRY
from captions6 import cues,identified,write,fx
from mix6 import PATHS,MASTER,EFFECTS,VOICES,OLD_PATHS
from short6 import SHORT_WAVE
from cut6 import PARENT_SHA,SOURCE,new_result,check_stream,closed,packets,signature,verify,encode_sound
import av

BLOCK=48000//FPS
def read(p):return json.loads(Path(p).read_text())

def scripts(c):
    name='story-shots' if c is STORY else 'shots'
    board=read(OUTPUT/(name+'.json'))
    demand(board==shot_table(c),name)
    demand(sum(s['duration'] for s in board)*FPS==c.frames,name)
    source=read(c.path('cues.json'))
    lines=cues(c)
    cc=identified(c,lines)
    demand(source=={'lines':lines,'cc':cc},'Subtitle source')
    for lang in ['zh','en','cc','who']:
        for ext in ['srt','vtt']:
            target=c.path(lang+'.'+ext)
            demand(target.read_text()==write(cc if lang=='cc' else lines,lang,ext=='vtt'),target)
    for q in lines:
        demand(abs(q['in']-q['start']*FPS)<1 and q['out']+1>=q['end']*FPS,q['id'])
        demand(q['out']-q['in']>=19,q['id'])
        visible=[x for x in cc if x.get('key')==q['id']]
        demand(visible and visible[0]['in']==q['in'] and all(x['cc'].endswith(q['who']) for x in visible),q)
        demand(all(x['out']==y['in'] for x,y in zip(visible,visible[1:])),q)
        demand(visible[-1]['out']+1>=q['end']*FPS,q)
    for a,b,label in fx(c):
        demand(any(label in note['cc'].splitlines() and note['in']==a for note in cc),label)
    edit=[line.split() for line in c.path('edl').read_text().splitlines() if line and line[0].isdigit()]
    pos=0
    for row in edit:
        a,b,d,e=(unstamp(t) for t in row[-4:])
        demand(0<=a<b<=LONG.frames and e-d==b-a and c.from_master(a)==d==pos and c.from_master(b-1)==e-1,row)
        pos=e
    demand(pos==c.frames and len(edit)==sum(len(s['cuts']) for s in board),'Edit decisions')
    return dict(frames=c.frames,shots=len(board),cameras=len(edit),lines=len(lines),cast=len({l.actor for l in c.lines}),
                new_lines=sum(l.key in {x.key for x in ADDED} for l in c.lines),chapters=len(c.acts),cc=len(cc))

def parent():
    demand(sha(SOURCE)==PARENT_SHA,'Source picture checksum')
    with av.open(str(SOURCE)) as container:
        video,=container.streams.video
        check_stream(video)
        groups=packets(container.demux(video))
        clocks=[]
        for s in FILM.values():
            pts=set()
            for j in range(s.count):
                p=next(groups)
                closed(p,s.start*FPS+j,s.slug)
                k=p.pts//1000
                if j==0:
                    demand(p.is_keyframe and k==s.start*FPS,('Open edit',s.slug))
                    clocks.append(k)
                pts.add(k)
            demand(pts==set(range(s.start*FPS,s.start*FPS+s.count)),s.slug)
        demand(next(groups,None) is None,'Old picture length')
    return dict(source=PARENT_SHA,frames=sum(x.count for x in FILM.values()),starts=clocks)

def acting(complete):
    signals={s['scene']:s['signals'] for s in read(REVIEW/'sound.json')['scenes']}
    names=set()
    faces=[]
    roles=set()
    shots=[]
    events=0
    for s in SCENES:
        k=s.slug
        cast=read(REVIEW/'acting'/(k+'.json'))
        block=read(REVIEW/'blocking'/(k+'.json'))
        demand(cast['sha256']==sha(s.path)==block['sha256'],k)
        demand(cast['first']==START[k]*FPS+1 and cast['cuts']==edits(s),k)
        demand(len(block['camera'])==block['frames']==cast['count']==s.count,k)
        demand(set(cast['lines'])==set(block['audible_face']),k)
        for act in cast['actors']:
            person=act['person']
            roles.add(person)
            takes=act['frames']
            demand(len(takes)==s.count and act['limits'][0]<.65,k)
            demand([r[0] for r in takes]==list(range(1,s.count+1)),k)
            for key in act['beats']:
                line=BY_ID[key]
                demand(person==line.actor and key not in names and scene_at(line.at)==s,key)
                demand(cast['lines'][key]==sha(DRY/'marks'/(key+'.json')),key)
                names.add(key)
                f,z=LONG.soundmarks[key]
                a=math.floor(f/BLOCK)-START[k]*FPS
                b=math.ceil((f+z)/BLOCK)-START[k]*FPS
                mouth,voice=block['audible_face'][key]
                demand(mouth>0 and voice>0 and 0<=a<b<=s.count,(key,a,b))
                demand(max(r[1] for r in takes[a:b])>.013,('No lip movement',key))
                faces.append((mouth,voice))
        demand([x['i'] for x in block['beats']]==list(s.beats),k)
        demand([x['i'] for x in block['whistles']]==list(s.whistles),k)
        for x in block['beats']:
            demand(abs(x['mm'])<=.2 and x['radius']<=.095 and x['in_frame'],(k,x))
        for x in block['whistles']:
            demand(x['visible'] and x['purse']>=.95,(k,x))
        clearance=min((row[2] for row in block['distances'] if row[0] not in s.beats),default=None)
        demand(clearance is None or clearance>1.0,(k,clearance))
        marks={m[4]:m for m in signals[k] if len(m)==6}
        demand([f for f in marks if marks[f][2]=='鱼纹鼓']==list(s.beats),k)
        demand([f for f in marks if marks[f][2] in ('口哨','漏气')]==list(s.whistles),k)
        for i,m in marks.items():
            demand(round(m[0]*FPS)==i and m[5]==(i+START[k]*FPS)*BLOCK,(k,m))
            events+=1
        if k=='sale':demand(marks[254][2]=='钱落案' and marks[258][2]=='钱弹起再落下',k)
        if k=='listen':demand(marks[152][2]=='车轴吱响',k)
        if complete:
            new_result(s)
            r=read(REVIEW/'frames'/(k+'.json'))
            recipe=r['recipe']
            demand(all(sha(ROOT/'src'/p)==h for p,h in recipe['source'].items()),'Renderer changed')
            demand(recipe['settings']==[2160,1080,2,4608,3584,1792,6,16],k)
            demand(r['previous_frame_weight']==r['shutter']==0,k)
            demand([z[0] for z in r['frames']]==[cast['first']+i for i in range(s.count)],k)
            for j in (1,2):demand(len({z[j] for z in r['frames']})==s.count,('Repeated frame',k))
        shots.append(dict(id=k,beat_frames=list(s.beats),whistle_or_air_frames=list(s.whistles),first=cast['first'],
                 frames=s.count,cameras=len(s.cuts),lines=list(cast['lines']),minimum_clearance_mm=clearance,
                 source=cast['sha256']))
    demand(names=={l.key for l in ADDED} and roles==set(ROLES),'New cast')
    return dict(scenes=shots,new_seconds=sum(s.seconds for s in SCENES),added_lines=len(names),
        beats=sum(len(s.beats) for s in SCENES),whistles_and_air=sum(len(s.whistles) for s in SCENES),
        sync_events=events,front_facing_mouth_frames=sum(m for m,_ in faces),speaking_frames=sum(v for _,v in faces),
        production_renders=complete)

def loudness(src):
    p=sp.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-i',str(src),'-map','0:a:0','-af',
             'ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True,text=True)
    stats=p.stderr.split('Summary:')[-1]
    parse=lambda name:float(re.search(r'\b'+name+r':\s+(-?\d+\.\d+)',stats).group(1))
    d=dict(lufs=parse('I'),range_lu=parse('LRA'),peak_dbtp=parse('Peak'))
    demand(-21<=d['lufs']<=-15 and d['peak_dbtp']<0,(src,d))
    return d

def voices():
    log=read(REVIEW/'voices.json')
    demand([l['key'] for l in log]==[l.key for l in LINES],'Voice list')
    prev=0
    for rec,l in zip(log,LINES):
        first,length=LONG.soundmarks[l.key]
        mark=place(l)
        dry=DRY/(l.key+'.wav')
        original=DRY/'takes'/rec['original']
        demand(sha(original)==mark['source']['hash'] and original.with_suffix('.json').exists(),l.key)
        demand(rec['dry']==sha(dry)==mark['recording'] and rec['first_sample']==first>=prev,l.key)
        demand(rec['samples']==sf.info(dry).frames==length and rec['text']==l.words and rec['who']==l.who,l.key)
        prev=first+length
    sound=read(REVIEW/'sound.json')
    for name,h in sound['outputs'].items():demand(sha(ROOT/name)==h,name)
    for p in OLD_PATHS:demand(sha(p)==sound['sources'][p.name],p.name)
    levels=read(REVIEW/'intelligibility.json')
    demand([v['key'] for v in levels]==[l.key for l in LINES],'Speech levels')
    minimum=min(q['margin'] for q in levels)
    mono=min(q['mono_margin'] for q in levels)
    demand(minimum>=9 and mono>=9,(minimum,mono))
    with ExitStack() as stack:
        mix,v,m=[stack.enter_context(sf.SoundFile(p)) for p in PATHS]
        for f in (mix,v,m):
            demand((f.samplerate,f.channels,f.frames,f.subtype)==(48000,2,SECONDS*48000,'PCM_24'),'PCM')
        for i in range(SECONDS):
            total=mix.read(48000,dtype='int32')
            summed=v.read(48000,dtype='int32').astype('int64')+m.read(48000,dtype='int32')
            demand(np.array_equal(total,summed),('Stem sum',i))
    short=read(REVIEW/'story-sound.json')
    demand(sha(MASTER)==short['source'] and sha(SHORT_WAVE)==short['sha256'],'Story audio')
    demand([[z['source_in'],z['source_out'],z['start']] for z in short['spans']]==STORY.spans,'Story map')
    if (REVIEW/'hearing.json').exists():
        heard=read(REVIEW/'hearing.json')
        if heard['source']==sha(MASTER):
            demand([q['key'] for q in heard['lines']]==[l.key for l in LINES],'Listening notes')
    return dict(lines=len(log),smallest_gap_s=min(q['gap'] for q in log),minimum_margin_db=minimum,
                minimum_mono_margin_db=mono,stem_error_lsb=0,stereo_samples=SECONDS*48000,
                full=loudness(MASTER),story=loudness(SHORT_WAVE))

def picture(cut):
    path=cut.movie
    ledger=read(REVIEW/(cut.name+'-packets.json'))
    demand(ledger['film']==sha(path) and ledger['parent']==PARENT_SHA and ledger['audio']==sha(encode_sound(cut)),path)
    verify(cut,path,ledger['samples'])
    source={s.slug:s for s in cut.scenes}
    # Re-read each original packet independently of the conform's output report.
    opened=[SOURCE]+[new_result(s) for s in SCENES]
    lookup={m['scene']:m for m in ledger['samples']}
    demand(list(lookup)==list(source),'Wrong order')
    for src in opened:
        with av.open(str(src)) as file:
            v,=file.streams.video
            wanted=file.demux(v)
            for s in (list(FILM.values()) if src==SOURCE else [NEW[src.stem]]):
                origin=s.start*FPS if src==SOURCE else 0
                actual=[None]*s.count
                for i in range(s.count):
                    p=next(wanted)
                    x=p.pts//1000-origin
                    demand(0<=x<s.count,(s.slug,x))
                    actual[x]=signature(p)
                if s.slug in lookup:
                    entry=lookup[s.slug]
                    demand(entry['sha256']==actual and entry['first']==cut.t[s.slug]*FPS+1,s.slug)
    return dict(bytes=ledger['bytes'],sha256=ledger['film'],frames=ledger['frames'],preserved_frames=sum(
        x['count'] for x in ledger['samples'] if x['source']=='0.5'))

def check(complete=True):
    result={'scripts':{c.name:scripts(c) for c in (LONG,STORY)}}
    print(result['scripts'],flush=True)
    result['acting']=acting(complete)
    print('New performances verified',result['acting']['sync_events'],'synchronized cues',flush=True)
    result['parent']=parent()
    print('Source sample boundaries verified',flush=True)
    result['voices']=voices()
    print(result['voices'],flush=True)
    if complete:
        result['packet_check']={c.name:picture(c) for c in (LONG,STORY)}
        print(result['packet_check'],flush=True)
    save((REVIEW/'continuity.json') if complete else (WORK/'lab'/'continuity.json'),result)
    return result
if __name__=='__main__':check('--draft' not in sys.argv)
