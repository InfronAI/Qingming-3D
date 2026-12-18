"""Original or feature camera negative. A missing feature pass cannot fall
back silently to an older take that does not contain the child and kite.
"""
from functools import lru_cache
from dataclasses import dataclass
from pathlib import Path
import json
from story import ROOT,FILM,NEW,RIVER,FPS,LAST,HEIGHT,WIDTH,Shot
from production import sha,demand,save

COVERAGE=ROOT/'review/continuity.json'
BRIDGE=ROOT/'scenes/Crossing.blend'
STORY_BRIDGE=ROOT/'scenes/Continuity.blend'
CANS=ROOT/'work/negative'
SPECIAL=ROOT/'work/feature-negative'
TAKES=ROOT/'review/takes'
EXTRAS=ROOT/'review/feature-takes'
COMPLETE=ROOT/'review/negative.json'
PAUSE=ROOT/'work/pause-render'


def read(file):
    return json.loads(Path(file).read_text())


@lru_cache(None)
def extra_shots():
    return list(read(COVERAGE)['visible'])


@lru_cache(None)
def stream_id(file):
    return sha(file)


@dataclass(frozen=True)
class Negative:
    slug:str
    extra:bool=False

    @property
    def shot(self):return FILM[self.slug]
    @property
    def path(self):return STORY_BRIDGE if self.extra else self.shot.path
    @property
    def meta(self):return (EXTRAS if self.extra else TAKES)/(self.slug+'.json')
    @property
    def can(self):return (SPECIAL if self.extra else CANS)/(self.slug+'.mkv')
    @property
    def note(self):return read(self.meta)

    def verify(self,deep=True):
        data=self.note
        shot=self.shot
        style=data['source']
        demand(data['slug']==self.slug and data['first']==shot.origin and
               data['last']==shot.origin+shot.count-1 and data['frames']==shot.count, self.slug)
        demand(style['fps']==FPS and style['settings'][:2]==[WIDTH,HEIGHT], self.slug)
        demand(style['instantaneous'] and style['previous_frame_weight']==style['shutter']==0,self.slug)
        demand(style['spatial_samples']==64 and style['format']=='ffv1/gbrp12le',self.slug)
        demand(self.can.stat().st_size==data['bytes'],self.can)
        demand(style['file']==self.path.name,self.path)
        demand([r['frame'] for r in data['exposures']]==list(range(shot.origin,shot.origin+shot.count)),self.slug)
        demand(len(set(r['hash'] for r in data['exposures']))==shot.count,self.slug)
        if deep:
            demand(style['scene_sha256']==stream_id(self.path),f'{self.path.name} changed')
            demand(data['sha256']==stream_id(self.can),f'Damaged take {self.can}')
            for name,digest in style['render_sha256'].items():
                where=ROOT/'src'/('' if name.endswith('.py') else 'metal')/name
                demand(stream_id(where)==digest,f'{where} changed')
        return data


def take(slug,base=False):
    return Negative(slug,not base and FILM[slug].bridge and slug in extra_shots())


def sequence(base=False):
    return [take(k,base) for k in (RIVER if base else FILM)]


def validate():
    records={}
    for base in [True,False]:
        hashes=set()
        frames=0
        for neg in sequence(base):
            data=neg.verify()
            entry=neg.slug+('-story' if neg.extra else '')
            records[entry]=dict(slug=neg.slug,take=str(neg.meta.relative_to(ROOT)),
                path=str(neg.path.relative_to(ROOT)),frames=data['frames'],source_sha=data['source']['scene_sha256'],
                sha256=data['sha256'],pixels=data['decoded_sha256'])
            for f in data['exposures']:
                demand(f['hash'] not in hashes,'Repeated exposure '+entry)
                hashes.add(f['hash'])
                frames+=1
        demand(frames==(70*FPS if base else LAST),frames)
    save(COMPLETE,dict(rate=FPS,feature=LAST,short=70*FPS,distinct=len(hashes),takes=records))
    print('Validated',len(records),'takes,',len(hashes),'unique exposures in feature')

