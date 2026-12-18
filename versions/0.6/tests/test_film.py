"""Fast local regression tests. No new renders, models or network."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from edit6 import *
from captions6 import cues,fx,identified
from quality6 import scripts
from checklines import place

class Feature(unittest.TestCase):
    def test_parent_order_and_first_frames(self):
        self.assertEqual([s for s in CUT if s.slug not in NEW],list(FILM.values()))
        self.assertEqual(sum(s.count for s in FILM.values()),7200)
        self.assertEqual([s for s in CUT if s.slug in NEW],SCENES)
        self.assertEqual(sum(s.count for s in SCENES),3600)
        for s in SCENES:
            anchor=FILM[s.after]
            self.assertEqual(START[s.slug],START[anchor.slug]+anchor.seconds)
        for c in (LONG,STORY):
            self.assertEqual(c.seconds*24,c.frames)
            self.assertEqual(c.chapters()[-1]['end'],c.frames)
            for s in c.scenes:
                f=START[s.slug]*FPS
                self.assertEqual(c.from_master(f),c.t[s.slug]*FPS)
                self.assertEqual(c.from_master(f+s.count-1),c.t[s.slug]*FPS+s.count-1)
                self.assertEqual(c.scene(c.t[s.slug]),s)
    def test_conform(self):
        self.assertEqual(scripts(LONG),dict(frames=10800,shots=63,cameras=155,lines=98,cast=38,new_lines=51,chapters=6,cc=127))
        self.assertEqual(scripts(STORY),dict(frames=5760,shots=26,cameras=92,lines=65,cast=14,new_lines=51,chapters=5,cc=93))
        self.assertEqual(len(ADDED),51)
        for c in (LONG,STORY):
            self.assertTrue(set(l.key for l in ADDED)<=set(c.soundmarks))
            self.assertEqual([s.slug for s in c.scenes if s.slug in NEW],list(NEW))
    def test_dialogue_clock(self):
        full={q['id']:q for q in cues(LONG)}
        for v in cues(STORY):
            ref=full[v['id']]
            for key in ['zh','role','person','en','who','shot']:
                self.assertEqual(v[key],ref[key])
            k=v['id']
            offset=START[v['shot']]-STORY.t[v['shot']]
            a,n=STORY.soundmarks[k]
            self.assertEqual((a+48000*offset,n),LONG.soundmarks[k])
            self.assertLessEqual(abs(a-v['in']*2000),2000)
            self.assertLessEqual(abs((v['out']-v['in'])-(ref['out']-ref['in'])),12)
    def test_cast_and_signal(self):
        self.assertEqual(len({v.actor for v in ADDED}),5)
        self.assertEqual(set(ROLES),{L,C,F,K,W})
        for k in ['rope','catch','three','voice','yes']:
            self.assertEqual(BY_ID[k].actor,C)
            self.assertEqual(BY_ID[k].who,'阿川')
        self.assertEqual(BY_ID['tiny'].actor,BY_ID['hawker'].actor)
        self.assertEqual(BY_ID['pardon'].actor,BY_ID['streets'].actor)
        self.assertEqual(BY_ID['fish'].actor,BY_ID['yourturn'].actor)
        for slug in ('pact','answer','sale'):
            s=NEW[slug]
            self.assertEqual(len(s.beats),2)
            self.assertLess(s.beats[-1],s.whistles[0])
        self.assertFalse(NEW['listen'].whistles)
        self.assertEqual(len(NEW['again'].beats),4)
        self.assertEqual(len(NEW['again'].whistles),2)
        for c in (STORY,LONG):
            labels=[s[2] for s in fx(c)]
            self.assertLess(labels.index('［像一声口哨］'),labels.index('［吱呀，吱呀……］'))
            self.assertIn('［噗，只有一股气］',labels)
            self.assertIn('［爹终于吹响了口哨］',labels)
    def test_marks(self):
        for l in LINES:
            m=place(l)
            self.assertEqual(m['actor'],l.actor)
            self.assertEqual(m['words'],l.words)
            self.assertEqual(sha(ROOT/'assets/actors'/(l.key+'.wav')),m['recording'])
            self.assertGreater(len(m['syllables']),0)
            self.assertEqual(LONG.soundmarks[l.key],(m['first_sample'],m['samples']))
    def test_lookup(self):
        for n in range(0,LONG.frames+1):
            self.assertEqual(unstamp(tc(n)),n)
            self.assertEqual(LONG.from_master(n),n if n<LONG.frames else None)
        self.assertIsNone(STORY.from_master(START['hoof']*FPS))
        self.assertIsNone(STORY.from_master(-1))
        self.assertEqual([STORY.from_master(i) for i in range(LONG.frames) if STORY.from_master(i) is not None],list(range(5760)))
    def test_wait_for_the_reply(self):
        for c in (STORY,LONG):
            cc=identified(c,cues(c))
            for a,b,sound in fx(c):
                self.assertIn(a,[q['in'] for q in cc if sound in q['cc'].splitlines()])
            sample=lambda k,n: next((q['cc'] for q in cc if q['in']<=c.t[k]*FPS+n<q['out']),"")
            self.assertEqual(sample('listen',151),'〔阿梨〕哥？')
            self.assertEqual(sample('listen',152),'［像一声口哨］')
            self.assertTrue(sample('listen',168).startswith('［吱呀'))
            self.assertNotIn('铜钱',sample('sale',253))
            self.assertIn('铜钱',sample('sale',254))
            self.assertEqual(sample('sale',288),'［咚，咚］')
            self.assertEqual(sample('sale',289),'［一声口哨］')
    def test_adjoining_subtitles(self):
        for c in [STORY,LONG]:
            for segments in [cues(c),identified(c,cues(c))]:
                for a,b in zip(segments,segments[1:]):
                    self.assertLess(a['in'],a['out'])
                    self.assertLessEqual(a['out'],b['in'])
                self.assertLess(segments[-1]['out'],c.frames)

if __name__=='__main__':unittest.main()
