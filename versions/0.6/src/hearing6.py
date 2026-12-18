"""Secondary spotter. Listen to each line in the centre fold-down.
The text itself and all cue points come from the locked takes. An ASR
near-match is an editorial flag, never an automatic script change.
"""
import os,sys
from pathlib import Path
import numpy as np
import soundfile as sf
from difflib import SequenceMatcher
from booth import recognise,syllables
from checklines import place
from third import LINES,ADDED,ROOT
from production import save,REVIEW,sha

def review(path):
    rec=[]
    with sf.SoundFile(path) as fp:
        assert fp.samplerate==48000 and fp.channels==2
        for i,l in enumerate(LINES):
            m=place(l)
            fp.seek(m['first_sample']-1200)
            y=fp.read(m['samples']+2400)
            listen=recognise(y.mean(axis=1),48000)
            src=syllables(l.words)
            got=syllables(listen['text'])
            raw=syllables(m['transcript']['text'])
            score=SequenceMatcher(None,src,got).ratio()
            hit=SequenceMatcher(None,raw,got).ratio()
            rec.append(dict(key=l.key,text=l.words,dry=m['transcript']['text'],heard=listen['text'],
                score=round(score,4),dry_match=round(hit,4),fresh=l in ADDED))
            if hit<1. or score<1.:
                print(l.key,l.words,m['transcript']['text'],listen['text'],round(score,2),round(hit,2),flush=True)
    print('Matches',sum(v['score']==1 for v in rec),len(rec),flush=True)
    save(REVIEW/'hearing.json',dict(source=sha(path),recognizer='SenseVoice · 普通话单声道复听',lines=rec))

if __name__=='__main__':review(ROOT/'output/Third-Note.wav')
