"""Test the re-opened Blender project against the exact print length.
Blender's internal mixdown writer may flush the last audio block in full.
The frame-limited export and both movie prints have no extra samples.
"""
from edit6 import *
from editpaths6 import Desk
import sys
import numpy as np
import soundfile as sf

def check(draft=False):
    plan=Desk('--story' in sys.argv,draft)
    program=STORY if plan.story else LONG
    samples=program.seconds*48000
    test=plan.scratch
    with sf.SoundFile(plan.wav) as expect,sf.SoundFile(test) as mix:
        demand((expect.channels,expect.samplerate,expect.frames)==(2,48000,samples),'Reference')
        demand(mix.channels==2 and mix.samplerate==48000 and expect.frames<=mix.frames<expect.frames+1024,'Mixed sound')
        for at in range(0,expect.frames,48000):
            x=expect.read(48000,dtype='float32')
            y=mix.read(48000,dtype='float32')
            demand(np.array_equal(x,y),('Mismatch at second',at//48000,max(np.abs(x-y).ravel())))
        tail=mix.read(dtype='float32')
        maximum=float(np.max(np.abs(tail),initial=0.))
        demand(maximum<.00001,('Writer padding',maximum))
    curs=json.loads(plan.record.read_text())
    demand(curs['starts']==program.t and curs['frames']==program.frames and
           curs['chapters']==[list(pair) for pair in program.acts],program.name)
    demand(len(curs['clips'])==plan.lines and curs['mix']==sha(plan.wav),plan.label)
    report=dict(project=sha(plan.edit),audio=sha(plan.wav),video=sha(plan.movie),frames=program.frames,
        channels=2,hz=48000,source_samples=samples,clips=len(curs['clips']),
        pcm_error=0,internal_mixdown_padding=len(tail),padding_max=maximum,
        caption_tests={str(c):sha(plan.still(c)) for c in (5,6,7)})
    save(plan.report,report)
    test.unlink()
    print('Blender export matched exactly',report['source_samples'],'samples × 2 channels')
if __name__=='__main__':check('--draft' in sys.argv)
