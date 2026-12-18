"""Prepare *only* the creative inputs of the public kit, never a whole workspace."""
from pathlib import Path
import ast, json, shutil, hashlib, wave, os, sys
from prepare_reels import src,root,read,digest

kit = root/'kit'
skills=kit/'skills'
board=skills/'qingming-story/assets'
stage=skills/'qingming-stage/assets/studio'
cut=skills/'qingming-cut/assets'
def dump(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def take(a,b):
    b.parent.mkdir(exist_ok=True,parents=True)
    assert a.is_file() and not a.is_symlink(),a
    shutil.copyfile(a,b)
def sound_slice(path,a,n,out=None):
    with wave.open(str(path),'r') as s:
        assert (s.getnchannels(),s.getframerate(),s.getsampwidth())==(2,48000,3)
        s.setpos(a)
        raw=s.readframes(n)
        assert len(raw)==n*6
        if out:
            with wave.open(str(out),'wb') as w:
                w.setparams(s.getparams())
                w.writeframes(raw)
        return hashlib.sha256(raw).hexdigest()
def studio():
    modules=set()
    minimal={'production','tableau'}
    def dep(name):
        if name in modules or name in minimal: return
        script=src/'src'/(name+'.py')
        if not script.is_file():return
        modules.add(name)
        for t in ast.walk(ast.parse(script.read_bytes())):
            if isinstance(t,ast.ImportFrom):dep(str(t.module))
            if isinstance(t,ast.Import):
                for alias in t.names:dep(alias.name)
    for n in ('play','contact6','handcheck6','story','figure'):dep(n)
    for n in sorted(modules):take(src/'src'/(n+'.py'),stage/'src'/(n+'.py'))
    table=(src/'src/tableau.py').read_text(encoding='utf8').split('def publish(')[0]
    (stage/'src/tableau.py').write_text(table,encoding='utf8')
    take(root/'tools/portable_production.py',stage/'src/production.py')
    for x in ['production.json','edit.json','assets/Signs.otf','assets/letters.txt','assets/Tablet.otf','assets/FONT-NOTICE.txt','assets/OFL.txt','src/metal/Frame.mm','src/metal/River.metal']:
        take(src/x,stage/x)
    v=read(src/'version.json')
    dump(stage/'version.json',{k:v[k] for k in ('id','title','state','schema')})
    scenes={s['id']:s for s in read(src/'output/shots.json') if s['version']=='0.6'}
    marks=[key for s in scenes.values() for key in s['lines']]
    assert len(marks)==51
    for k in marks:
        name='assets/actors/marks/'+k+'.json'
        take(src/name,stage/name)
    pat={s['id']:{'frames':s['last']-s['first']+1,'first':s['first'],'cuts':s['cuts'],'keys':s['lines'],'name':s['name']} for s in scenes.values()}
    dump(stage/'scenes.json',pat)
    mix=read(src/'review/sound.json')
    dump(stage/'review/sound.json',{'scenes':[{k:s[k] for k in ('scene','signals','actions')} for s in mix['scenes']]})
    print('Native modules',len(modules)+2,'voice marks',len(marks))
def editorial():
    whole=read(src/'output/shots.json')
    short=read(src/'output/story-shots.json')
    full=read(src/'output/Third-Note.cues.json')
    lean=read(src/'output/Third-Note-Story.cues.json')
    desk={s['id']:s for s in read(src/'review/editing.json')['clips']}
    quick={s['id']:s for s in read(src/'review/story-editing.json')['clips']}
    changes={f['scene']:f for f in read(src/'review/sound.json')['scenes']}
    lookup={s['id']:s['start'] for s in short}
    per={}
    for l in full['lines']:
        detail=read(src/'assets/actors/marks'/(l['id']+'.json'))
        per[l['id']]={'id':l['id'],'role':l['role'],'text':l['zh'],'english':l['en'],'syllables':detail['syllables']}
        if l['shot'] in changes:
            per[l['id']]['delivery']=detail['source']['params'].get('instruct','')
        assert desk[l['id']]['at']==round(l['start']*48000)
    assert len(per)==98
    scenes=[]
    for s in whole:
        line_data=[]
        for k in s['lines']:
            line={**per[k],'from_sample':desk[k]['at']-s['start']*48000,'samples':desk[k]['samples']}
            if k in quick:assert line['from_sample']==quick[k]['at']-lookup[s['id']]*48000
            line_data.append(line)
        fx=[]
        if s['id'] in changes:
            for r in changes[s['id']]['signals']+changes[s['id']]['actions']:
                fx.append({'frame':r[4] if len(r)>4 else round(r[0]*24),'name':r[2],'seconds':r[1]})
        scenes.append(dict(id=s['id'],name=s['name'],note=s['story'],edition=s['version'],chapter=s['chapter'],
                       frames=s['duration']*24,cuts=s['cuts'],lines=line_data,events=sorted(fx,key=lambda e:e['frame'])))
    db=dict(title='清明上河图 · 第三声',edition='0.6',fps=24,hz=48000,scenes=scenes,story=[s['id'] for s in short])
    dump(board/'film.json',db)
    take(src/'output/Dialogue.md',board/'speeches.md')
    p=board/'speeches.md'
    p.write_text('\n'.join(t for t in p.read_text(encoding='utf8').splitlines() if not t.startswith('[长卷版]'))+'\n',encoding='utf8')
    s=next(t for t in whole if t['id']=='pact')
    t=s['start']*24
    micro=next(r for r in scenes if r['id']=='pact')
    n=micro['frames']
    take(src/'work/shots/pact.mp4',cut/'picture.mp4')
    for key in s['lines']:
        take(src/'work/units'/desk[key]['file'],cut/(key+'.wav'))
    five=[]
    for key in s['lines']:
        l=next(row for row in full['lines'] if row['id']==key)
        five.append(dict(id=key,role=l['role'],start=l['in']-t,stop=l['out']-t,zh=l['zh'],en=l['en'],
                        clip_frame=desk[key]['first']-1-t,first_sample=desk[key]['at']-t*2000,samples=desk[key]['samples']))
    cc=[dict(start=c['in']-t,stop=c['out']-t,**({'id':c['key']} if 'key'in c else {'text':c['cc']}))
        for c in full['cc'] if t<=c['in']<t+n]
    sound_slice(src/'output/stems/Music-Effects.wav',t*2000,n*2000,cut/'room.wav')
    ref=sound_slice(src/'output/Third-Note.wav',t*2000,n*2000)
    dh=sound_slice(src/'output/stems/Dialogue.wav',t*2000,n*2000)
    dump(cut/'take.json',dict(title='第三声 · 两声鼓，一声哨',frames=n,fps=24,hz=48000,cuts=s['cuts'],
        lines=five,cc=cc,events=micro['events'],mix_pcm_sha256=ref,dialogue_pcm_sha256=dh))
    take(src/'review/First-Call.mp4',kit/'watch/first-call.mp4')
    for x in ('cover','story'):take(src/'review'/(x+'.jpg'),kit/'watch'/(x+'.jpg'))
    for x in ('9102','92','9110','9113','9126'):
        take(src/'review/stills'/(x+'.jpg'),kit/'watch'/(x+'.jpg'))
    for g,spec in [('story',short),('scroll',whole)]:
        lead='Third-Note-Story' if g=='story' else 'Third-Note'
        for ext in ('zh.srt','en.srt','cc.srt','ffmeta'):
            take(src/'output'/(lead+'.'+ext),root/'reels/captions'/(g+'.'+ext))
    dump(root/'reels/order.json',{'scenes':[{k:s[k] for k in ['id','name','frames','cuts']} for s in scenes],
                'story':db['story'],'scroll':[s['id'] for s in scenes]})
    print('Script lines',len(per),'demo',n,'master fragment',ref)
if __name__=='__main__':
    studio()
    editorial()
