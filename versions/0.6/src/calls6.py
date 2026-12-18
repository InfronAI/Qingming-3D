"""Effects for Third Note. Discrete onsets are on the same integer clock
as the native objects. All sounds and impulse responses are synthesized.
"""
import math,zlib
import numpy as np
from scipy import signal
from audio.base import (SR,TAU,Bus,db,rms,strongest,grain,seconds,band,soften,noise,ease,window,
                        freqphase,env,echo_ir,unit)
from audio.instruments import wood,bell,silk,pipe,bow
from audio.work import scrape,strain,thump,human_step,rope
from third import FPS,START
from production import demand

class Layer(Bus):
    def __init__(self,s,label):
        self.name=label
        self.seed=zlib.crc32((s.slug+'/'+label).encode())
        self.rng=np.random.default_rng(self.seed)
        self.scene=s
        self.events=[]
        self.panorama=np.zeros((s.seconds*SR,2),'f')

    def insert(self,start,samples,pan):
        v=samples.astype('f')
        for channel,side in enumerate((-1,1)):
            a=round(start*SR)
            if np.isscalar(pan):a+=round(max(0.,-side*pan)*.00038*SR)
            lo=max(0,a)
            hi=min(len(self.panorama),a+len(v))
            if hi<=lo:continue
            src=slice(lo-a,hi-a)
            value=pan if np.isscalar(pan) else pan[src]
            self.panorama[lo:hi,channel]+=v[src]*np.sqrt(.5+.48*side*value)

    def event(self,f,y,gain,pan,label):
        demand(type(f)==int,(self.scene.slug,label))
        # The direct component arrives at exactly one of the 2,000-sample
        # boundaries. Interaural delay is confined to the opposite ear.
        self.add(f/FPS,y,gain,pan)
        self.events.append([f/FPS,len(y)/SR,label,gain,f,(START[self.scene.slug]*FPS+f)*(SR//FPS)])
    def render(self,rt,wet):
        self.wash(rt,wet)
        self.filter(58,14200)
        return self.panorama

def membrane(r,hard,scale):
    # A skin mode and its neighbour are split by the two drumheads.
    # The instantaneous pitch drops with the tension after each strike.
    t=seconds(.897)
    base=(232.18+1.58*r.normal())*scale
    pitch=base*(1+.178*np.exp(-t*53)+.023*np.exp(-t*12))
    ph=freqphase(pitch)
    y=np.zeros_like(t)
    for ratio,amp,rate in ((1,1,9.81),(1.034,.28,13.9),(1.593,.58,14.6),
                    (2.143,.28,16.6),(2.303,.273,21.5),(2.674,.123,26.3),
                    (3.154,.122,29.),(4.04,.061*hard,26.5),(6.485,.053*hard,45.)):
        y+=amp*np.sin(ratio*ph+r.uniform(-.67,.67))*np.exp(-t*rate)
    # Felt on hide, a little sound from the shallow wooden shell.
    knock=.347*noise(r,t,301,893)*np.exp(-t*111)
    knock+=.223*hard*noise(r,t,1200,6580)*np.exp(-t*246)
    knock+=.451*np.sin(166*TAU*t)*np.exp(-t*34)
    knock+=.153*np.sin(928*TAU*t)*np.exp(-t*88)
    return soften(.74*y+knock,.00126,.045)

def whistle(r,dad=False,miss=False):
    # One continuous exhalation with a slide and a slightly falling tip.
    # On the failed attempt the jet never locks to the mouth resonance.
    length=.588 if dad else .551
    t=seconds(length)
    u=t/length
    wind=.623*noise(r,t,942,2241)+.227*noise(r,t,3500,9200)+.102*noise(r,t,443,831)
    if miss:
        wind=wind*(.36+.059*grain(r,t,42))+.137*noise(r,t,181,436)
        sputter=np.sin(TAU*91*t+2*np.sin(13*t))*.19*np.exp(-t*6)
        wheeze=window(t,.168,.183,.221,.26)*.105*np.sin(TAU*(731*t-131*t*t))
        return window(u,0,.074,.47,.96)*(.83*wind+sputter+wheeze)
    f0=env(u,[(0,882),(.063,993),(.171,1146),(.226,1154),(.297,1233),(.369,1321),
              (.543,1328),(.714,1317),(.807,1301),(.921,1214),(1,1067)])
    vib=np.sin(TAU*(5.794*t+.071*np.sin(8.41*t)))
    f0*=1+.0053*vib*ease(t,.164,.325)+.00123*grain(r,t,89)
    f0*=(.893 if dad else 1.)*r.uniform(.986,1.011)
    if dad:f0*=1.-.071*ease(u,.6,.987)+.013*grain(r,t,20)
    ph=freqphase(f0)
    tone=np.sin(ph)+.053*np.sin(2*ph+.71)+.012*np.sin(3*ph+1.13)
    tone*=window(u,.034,.148,.768,.973)*(1+.029*grain(r,t,29)+.043*vib)
    air=(.057+.189*np.exp(-t*19)+.071*ease(u,.74,.957))*wind
    return window(u,0,.061,.882,1)*(tone+air)

def rim(r):
    t=seconds(.662)
    y=.257*noise(r,t,975,12533)*np.exp(-t*251)
    for hz,a,decay in ((962,.53,62),(2131,.49,45),(3541,.38,25.4),(3576,.246,18.92),
                       (5903,.17,23),(9531,.08,42)):
        y+=a*np.sin(TAU*hz*t+r.uniform(-.19,.19))*np.exp(-t*decay)
    y+=.572*np.sin(TAU*292*t)*np.exp(-36*t)
    return y

def signals(s):
    b=Layer(s,'暗号')
    r=b.rng
    name=s.slug
    for i,f in enumerate(s.beats):
        hard,gain,pan={
            'pact':(1.,-18.3,-.12),'buyer':(.93,-21.4,-.14),'lane':(1.4,-17.94,-.33),
            'listen':(.86,-18.4,-.23),'answer':(1.19,-18.23,-.19),
            'sale':(.79,-19.5,-.29),'again':(1.22,-18.67,-.31)
        }[name]
        b.add(f/FPS-.156,scrape(r,.151,443,4251,19),gain-20,pan,'挥槌')
        depth=.987 if i%2 else 1.008
        b.event(f,membrane(r,hard,depth),gain-.76*(i%2),pan,'鱼纹鼓')
    for i,f in enumerate(s.whistles):
        dad=name=='again'
        miss=dad and i==0
        level,pan={'pact':(-22.,.232),'other':(-23.,.16),'answer':(-21.98,.45),
                   'sale':(-22.8,-.279),'again':(-23.54,.246)}[name]
        b.add(f/FPS-.221,scrape(r,.204,467,4793,7),-40.4,pan,'吸气')
        b.event(f,whistle(r,dad,miss),-24.5 if miss else level,pan,'漏气' if miss else '口哨')
    if name=='sale':
        b.event(254,rim(r),-25.61,.101,'钱落案')
        b.event(258,.7*rim(r)[::2],-29.9,.029,'钱弹起再落下')
        b.add(10.792,scrape(r,.341,771,5123,36),-38.5,(.089,-.069),'铜钱贴着木纹滑动')
    if name=='listen':
        # Start with the same upward gesture as the call. It breaks
        # into an axle rasp, and moves past the girl, left to right.
        t=seconds(.548)
        ph=freqphase(764+345*ease(t,.013,.157)-522*ease(t,.157,.476)+33*grain(r,t,57))
        y=np.sin(ph)+.867*np.sin(2.02*ph)+.31*np.sin(3.12*ph)
        y*=window(t,0,.063,.339,.546)*(.417+.146*grain(r,t,41))
        y+=strain(r,.548,482)*ease(t,.107,.214)
        b.event(152,y,-25.1,(-.568,-.073),'车轴吱响')
    return b.render(.652 if name!='answer' else .961,-17.81 if name!='answer' else -13.93),b.events

def rolling(b,start,qty,level,pan0,pan1):
    r=b.rng
    t=seconds(qty)
    x=.431*noise(r,t,54,166)+noise(r,t,216,395)*.301+noise(r,t,712,2309)*.049
    x*=(.74+.16*grain(r,t,38)+.22*np.cos(TAU*4.8*t))
    x*=window(t,0,qty*.26,qty*.781,qty)
    b.add(start,x,level,(pan0,pan1),'独轮车')
    for u in np.arange(.213,qty-.218,.211):
        p=pan0+(pan1-pan0)*u/qty
        gain=level+r.uniform(-5.9,-2.7)+6.4*math.log10(max(.123,math.sin(math.pi*u/qty)))
        b.add(start+float(u),wood(r,r.uniform(137,216)),gain,p)
        b.add(start+float(u)+.019,thump(r),gain-1.1,p)
    for u in np.arange(.56,qty-.62,1.669):
        p=pan0+(pan1-pan0)*u/qty
        b.add(start+float(u),strain(r,.238,524),level-4.67,p,'车辐')

def business(s):
    b=Layer(s,'动作')
    r=b.rng
    name=s.slug
    def step(t,pan,level):human_step(b,t,pan,level)
    def cloth(t,pan,level=-39.5,d=.391):
        b.add(t,scrape(r,d,379,5421,37),level,pan,'衣袖')
    if name=='ant':
        cloth(.653,-.437)
        rope(b,4.756,-39.2,.28,.457)
        cloth(7.118,-.356,-37.1,.524)
        cloth(9.028,-.26)
        cloth(10.126,.28,-38.2,.53)
        cloth(12.653,-.132,-37.2,.454)
    if name=='pact':
        for i in range(10):
            t=.165+i*.487
            step(t,-.308,-34.7+r.uniform(-2,1))
            step(t+.179,.323,-32.64+r.uniform(-2,1))
        rope(b,.274,-38.6,.323,.325)
        rope(b,4.061,-40.6,.323,.568)
        for t,p in ((5.733,-.36),(8.717,.27),(11.153,.31),(15.308,.29)):cloth(t,p)
    if name=='buyer':
        cloth(.524,.391)
        cloth(3.09,-.212)
        rolling(b,8.389,7.64,-32.25,-.78,.964)
        b.add(11.066,strain(r,.486,712),-32.2,.43,'车来了')
        for t in np.arange(13.641,16.85,.483):
            step(t,.36+(t-13.6)*.15,-32.-2.1*(t-13.6))
            if t>14:step(t+.19,.22+(t-14)*.18,-34.6-2.1*(t-14))
    if name=='lane':
        for t,p in ((.15,.212),(1.737,.116),(3.088,.186),(4.985,.236),(6.742,-.441),(10.592,.17)):
            cloth(t,p,-35.2)
        rope(b,1.293,-34,.158,.56)
        rope(b,5.336,-33,.257,.719)
        for i in range(4):
            step(9.37+.18*i,.269+.069*i,-31.56)
            step(10.153+.184*i,.314+.063*i,-30.19)
        rope(b,10.717,-33,.187,.633)
        for i in range(8):
            step(11.434+i*.324,.039+i*.115,-27.57-i*.972)
    if name=='listen':
        cloth(.172,.23)
        cloth(3.03,-.29)
        rolling(b,4.645,5.661,-26.41,-.884,.911)
        for i in range(9):
            step(5.01+i*.579,-.72+.188*i,-34.42)
        cloth(9.567,-.176,-37.8,.59)
        cloth(11.803,-.273,-36.9,.63)
    if name=='other':
        rolling(b,-1.45,3.99,-31.64,-.43,.911)
        for i in range(3):step(.013+.365*i,.52-.22*i,-32.642)
        cloth(1.892,.217,-37.6,.731)
        for i in range(6):step(4.373+.529*i,-.842+.086*i,-35.521)
        cloth(7.616,-.302,-35.9)
        step(9.363,.357,-33.3)
    if name=='answer':
        cloth(2.31,-.24)
        cloth(3.47,.16,-38.7,.733)
        cloth(5.277,.246,-39,.677)
        cloth(7.985,-.183,-43.3,.665)
        cloth(11.848,.544,-35.3,.559)
        for i in range(6):
            step(12.131+i*.369,.836-.138*i,-31.75+.931*i)
        step(14.235,.156,-30.1)
        cloth(14.684,.21,-35.41,.807)
        for t in (15.517,16.03):
            b.add(t,thump(r),-41.,-.19,'轻拍肩膀')
            cloth(t,-.113,-39.08,.216)
        cloth(18.695,-.091,-41.02,.47)
    if name=='sale':
        for i in range(11):
            u=.829-.046*i
            step(3.593+i*.385,u,-35.87+.281*i)
            if i<8:step(3.919+i*.495,u,-32.8+.164*i)
        cloth(9.298,.302,-36.18)
        cloth(13.159,-.142,-38.4,.756)
        cloth(19.336,-.281,-36.78,.81)
        for t in (20.535,21.557):
            b.add(t,wood(r,517),-38.76,.011,'木柄换手')
            cloth(t-.171,.014,-36.26,.529)
        cloth(22.214,.223,-37.883,.555)
    if name=='again':
        cloth(1.196,-.381)
        cloth(3.852,.328,-37.6)
        cloth(5.69,.23)
        cloth(8.023,-.447)
        cloth(11.323,.322)
        for i in range(6):
            step(12.273+i*.473,-.584+.093*i,-34.14)
            if i<3:step(12.516+i*.451,.36,-36.715)
    return b.render(.528,-18.8),b.events
