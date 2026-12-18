"""Seal the verified working edition. No references are rewritten in the
parent project. All delivery signatures are relative to their own edition.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import sys,re
from edit6 import *
from cut6 import PARENT_SHA,SOURCE
from mix6 import OLD_PATHS,FOREST
from editpaths6 import Desk
from phone6 import EARLY
from theater6 import program,CAST
from quality6 import scripts
from production import EDITION

ENTRY=ROOT/'index.html'
def read(path):return json.loads(Path(path).read_text())
def rel(p):return p.relative_to(ROOT).as_posix()

class Files(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets=set()
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href') and v and not v.startswith('#'):
                link=urlsplit(v)
                demand(not link.scheme and not link.netloc,('Unexpected web asset',v))
                self.targets.add(unquote(link.path))

def links():
    page=ENTRY.read_text()
    encoded=page.split('window.SHOW=',1)[1].split('</script>',1)[0]
    screen=json.loads(encoded)
    demand(not screen['draft'] and screen['gallery']=='review' and screen['fps']==24,'Working print selected')
    demand('work/dailies/' not in page and '.preview.html' not in page and '@@' not in page,'Page placeholders')
    for key,c in [('story',STORY),('scroll',LONG)]:
        demand(screen[key]==program(c),('Programme changed',key))
    scanner=Files()
    scanner.feed(page)
    local={ROOT/x for x in scanner.targets}
    local.update(REVIEW/'stills'/(str(x)+'.jpg') for x in [*ROLES,*NEW])
    local.update(ROOT/'assets/actors'/(l.key+'.wav') for l in LINES)
    for note in (OUTPUT/'Dialogue.md',ROOT/'docs/workflow.md'):
        for path in re.findall(r'\]\(([^)]+)\)',note.read_text()):
            x=urlsplit(path)
            if not x.scheme and x.path:local.add(note.parent/unquote(x.path))
    for f in local:
        if f.name=='SHA256SUMS':continue  # written immediately after these checks
        demand(f.resolve().is_relative_to(ROOT.parents[1]) and f.is_file() and f.stat().st_size,('Missing link',f))
    return len(local)

def inputs():
    # The parent picture and three parent audio prints are immutable
    # inputs. No tools, model weights or transient renders are recorded.
    refs=[SOURCE,ARCHIVE/'output/Camera-cuts.edl',*OLD_PATHS]
    refs.extend(next(FOREST.glob(f'{n:02d}-*.wav')) for n in (4,6,8,9))
    return {str(p.relative_to(ROOT.parent)):sha(p) for p in refs}

def validate():
    continuity=read(REVIEW/'continuity.json')
    cinema=read(REVIEW/'cinema.json')
    player=read(REVIEW/'native.json')
    browser=read(REVIEW/'browsers.json')
    demand(set(browser)>={'files','chromium','webkit'},'Browser checks')
    demand(all(sha(ROOT/f)==h for f,h in browser['files'].items()),'Retest browser changes')
    demand(sha(SOURCE)==continuity['parent']['source']==PARENT_SHA and continuity['parent']['frames']==7200,'Source')
    files=[LONG.movie,STORY.movie,SHARE,STORY_SHARE,EARLY,REVIEW/'One-Minute.mp4']
    demand(len(cinema)==len(player)==len(files),'Deliverables')
    for out in files:
        report,=[r for r in cinema if r['file']==out.name]
        native,=[r for r in player if r['file']==rel(out)]
        demand(report['sha256']==native['sha256']==sha(out),out)
        demand(report['frames']==native['frames'] and report['chapters']==len(native['chapters']),out)
        if 'ink' in report:demand(report['ink']['boundaries']==4*report['ink']['captions'],out.name)
    for c,small in [(STORY,STORY_SHARE),(LONG,SHARE)]:
        demand(continuity['scripts'][c.name]==scripts(c),c.name)
        digest=sha(c.movie)
        demand(continuity['packet_check'][c.name]['sha256']==digest and
            read(REVIEW/(c.name+'-motion.json'))['sha256']==digest and
            read(REVIEW/(c.name+'-packets.json'))['film']==digest,c.name)
        demand(read(REVIEW/(small.stem+'.json'))['sha256']==sha(small),small)
    demand(continuity['packet_check'][LONG.name]['preserved_frames']==7200 and
           continuity['packet_check'][STORY.name]['preserved_frames']==2160,'Parent picture')
    for name,record in read(REVIEW/'interaction.json').items():
        demand(record['scene']==sha(NEW[name].path),name)
    for rec in continuity['acting']['scenes']:
        k=rec['id']
        demand(rec['source']==sha(NEW[k].path)==read(REVIEW/'frames'/(k+'.json'))['recipe']['scene'],k)
    for cut in (STORY,LONG):
        p=Desk(cut is STORY)
        desk=read(p.report)
        units=read(p.record)
        demand(desk['project']==sha(p.edit) and desk['video']==sha(p.movie) and
               desk['audio']==units['mix']==sha(p.wav),('Edit project',cut.name))
        demand(desk['pcm_error']==units['residual_lsb']==0 and desk['clips']==len(cut.lines)==p.lines and
               desk['source_samples']==units['samples']==cut.seconds*48000,('Sound review',cut.name))
        demand(units['bed']==sha(p.bed) and units['dialogue']==sha(p.voices),('Buses',cut.name))
        demand(units['starts']==cut.t and units['frames']==cut.frames and
               [x['id'] for x in units['clips']]==[l.key for l in cut.lines],('Edit points',cut.name))
        demand(p.csv.is_file() and p.csv.stat().st_size>800,p.csv)
        if p.story:
            r=read(REVIEW/'story-sound.json')
            demand((r['sha256'],r['voices'],r['bed'])==(units['mix'],units['dialogue'],units['bed']),'Story buses')
    for name,h in read(REVIEW/'sound.json')['outputs'].items():demand(sha(ROOT/name)==h,name)
    for p in [REVIEW/'cover.jpg',REVIEW/'story.jpg',OUTPUT/'Dialogue.csv']:
        demand(p.is_file() and p.stat().st_size>800,p)
    print('Verified',len(files),'movies,',links(),'linked files, two edit projects and all source records')

def visible(files):
    for p in sorted(set(files)):
        if p.is_symlink():continue
        if p.name in ('.DS_Store','SHA256SUMS') or '__pycache__' in p.parts or p.suffix in ('.pyc','.blend1'):continue
        if p.name.startswith('.') or not p.is_file():continue
        yield p

def write_hashes(base,target,paths):
    file_hashes={str(p.relative_to(base)):sha(p) for p in visible(paths)}
    publish(target,''.join(val+'  '+k+'\n' for k,val in file_hashes.items()))
    print(target.relative_to(ROOT),len(file_hashes))

def seal():
    demand(EDITION['state']=='work','Archived')
    validate()
    save(REVIEW/'locked-inputs.json',inputs())
    meta=dict(EDITION,description='头一回进城卖小鼓，阿梨和哥哥约好，走散了就敲两声，他会回一声口哨。虹桥上的船过去了，她却只听见一阵车轮响。',
       specs='故事版 04:00　·　长卷版 07:30　·　普通话对白',entry=rel(ENTRY),movie=rel(LONG.movie),poster='review/cover.jpg')
    write_hashes(OUTPUT,OUTPUT/'SHA256SUMS',OUTPUT.rglob('*'))
    save(ROOT/'version.json',meta)
    paths=[ENTRY,ROOT/'version.json']
    for item in meta['source']+['scenes','review']:
        p=ROOT/item
        if p.is_file():paths.append(p)
        else:paths.extend(p.rglob('*'))
    write_hashes(ROOT,REVIEW/'SHA256SUMS',paths)
    print('Manifest ready',meta['title'])
if __name__=='__main__':
    if '--check' in sys.argv:validate()
    else:seal()
