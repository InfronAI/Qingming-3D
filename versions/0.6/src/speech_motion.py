"""Map the chosen takes, including breaths and laughs, onto the native
24 frame/s clock. Parameter values in [0,1], not absolute vertex locations.
Runs in Blender or plain Python. No recognizer needed at render time.
"""
from pathlib import Path
import json, math, numpy as np
from functools import lru_cache
from third import ADDED as LINES
from plan import ROOT,clamp,smooth,ramp,FPS

JAW={
 'mast':1.07,'rope':.96,'here':1.13,'catch':1.0,'furl':1.12,'down':1.13,
 'thanks':1.05,'farewell':.95,'brace':.96,'heave':1.09,'ho':1.08,
 'wheel':1.0,'safe':.68,'soft':.72,'hot':.79,'enjoy':.68,'done':.7,
}
def clock(line):
    rec=json.loads((ROOT/'assets/actors/marks'/f'{line.key}.json').read_text())
    assert rec['actor']==line.actor and rec['at']==line.at
    return rec

def vowel(ph):
    if 'a' in ph:
        return (1.,.04,.1) if not ph.endswith('ao') else (.93,.47,.07)
    if ph in ('yi','ji','qi','xi','li','di','ni','ti','mi','bi','pi','yi','ri','zi','ci','si','shi','chi','zhi'):
        return (.48,.02,.94)
    if ph.endswith(('u','ü','un','ong','ou','iu','uo','o')):
        return (.69,.96,.02)
    if 'ei' in ph or 'ui' in ph:
        return (.64,.2,.77)
    if ph.endswith(('ie','ian','in','ing')):
        return (.63,.03,.76)
    return .72,.14,.21

class Beat:
    def __init__(self,line):
        self.line=line
        self.rec=r=clock(line)
        self.at=r['first_sample']/48000.
        self.end=self.at+r['samples']/48000.
        self.hz=r['hz']
        vector=np.array(r['amplitude'],float)
        clipped=np.clip(vector/max(.01,np.percentile(vector,90)),0,1.24)**.66
        # Smoothing spans are comparable to the opening time of the jaw.
        n=round(self.hz*.05)
        window=np.hanning(n*2+1)
        self.env=np.convolve(clipped,window/window.sum(),mode='same')
        self.t=np.arange(len(vector))/self.hz
        glyphs=r['syllables']
        self.controls=[]
        last=-1.
        for i,u in enumerate(glyphs):
            a=u['at']
            b=(glyphs[i+1]['at'] if i+1<len(glyphs) else r['seconds'])
            # SenseVoice often locates the vowel rather than its preceding
            # consonant. Local energy and a short pre-roll pin the nucleus.
            lo=max(last+.065,a-.085,0)
            hi=max(lo+.025,min(b-.028,a+.185))
            valid=np.where((self.t>=lo)&(self.t<=hi))[0]
            if len(valid):
                pick=self.env[valid]-.98*abs(self.t[valid]-a-.045)
                nucleus=float(self.t[valid[np.argmax(pick)]])
            else:nucleus=lo
            self.controls.append((nucleus,u['pinyin'],*vowel(u['pinyin'])))
            last=nucleus
    def pose(self,t):
        u=t-self.at+.026
        if u<-.076 or u>self.end-self.at+.04:return (0,0,0,0,0)
        a=float(np.interp(u,self.t,self.env,left=0,right=0))
        z=float(np.interp(u+.05,self.t,self.env,left=0,right=0))
        amplitude=clamp(.92*a+.22*z)
        energy=smooth(amplitude,.038,.91)**.68
        open_,round_,wide_,mute,relief=.0,.0,.0,.0,.0
        for i,(centre,ph,jaw,purse,spread) in enumerate(self.controls):
            d=u-centre
            v=math.exp(-((d-.024)/.104)**2)
            wide_=max(wide_,spread*v)
            round_=max(round_,purse*v)
            open_=max(open_,jaw*v)
            if ph[0] in 'bpm':
                mute=max(mute,math.exp(-((d+.102)/.041)**2))
            if ph.endswith(('ai','ao','ou','ei','uo','ui')):
                relief=max(relief,math.exp(-((d-.154)/.084)**2))
            if ph.endswith(('ao','ou','uo')):
                round_=max(round_,.92*relief)
        # Let the tail follow the actual waveform for voiced glides,
        # voiced exhalations, lengthened final syllables and laughter.
        jaw=energy*(.372+.674*open_-.091*relief)*(1.-.948*mute)
        force=JAW.get(self.line.key,.86)
        return (clamp(force*jaw),clamp(round_*energy),clamp(wide_*energy),energy,mute)
    def frames(self,t0,last):
        return range(max(1,math.floor((self.at-t0-.26)*FPS)),min(last+1,math.ceil((self.end-t0+.23)*FPS)+1))
def speech(idx,t0,last):
    return [Beat(l) for l in LINES if l.actor==idx and l.at<t0+last/FPS+.06 and l.at+l.room+.21>=t0]
def control(beats,t):
    vals=[beat.pose(t) for beat in beats if beat.at-.19<t<beat.end+.12]
    if not vals:return 0.,0.,0.,0.,0.
    return tuple(max(d) for d in zip(*vals))
