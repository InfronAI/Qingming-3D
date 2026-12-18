"""Foley made from the same gait and prop timings as the 38 new shots."""
from .timeline import *
from audio.instruments import wood, struck
from audio.work import thump, human_step, strain, scrape, rope
from plan import curve
from math import ceil

def metal(r, hz, snap=0.14):
    return struck(
        r,
        0.699,
        hz,
        [
            (1, 1, 1),
            (1.011, 0.416, 1.34),
            (2.13, 0.618, 1.71),
            (3.722, 0.48, 1.937),
            (5.14, 0.23, 2.513),
        ],
        7.41,
        (763, 9750),
        snap,
        0.012,
    )


def cloth(r, dur, stiffness=0.61):
    t = seconds(dur)
    wave = noise(r, t, 212, 1267) + noise(r, t, 965, 4290) * (0.55 + 0.414 * stiffness)
    v = wave * (0.663 + 0.194 * grain(r, t, 121.23) + 0.287 * grain(r, t, 19.37))
    # Short, irregular clicks of wrinkled silk or stiff paper.
    for a in r.uniform(0.02, dur * 0.98, max(2, int(dur * 63 * stiffness))):
        i = round(a * SR)
        q = t[: min(len(t) - i, 1200)]
        f = r.uniform(438.0, 4495.0)
        v[i : i + len(q)] += (
            np.sin(f * TAU * q)
            * np.exp(-q * r.uniform(179, 509))
            * r.uniform(0.44, 2.147)
            * stiffness
        )
    return window(t, 0, 0.14 * dur, 0.627 * dur, dur) * v


def beats(start, end, origin, period, phase=0.0):
    n=ceil((start-origin)/period+phase-1.e-9)
    while (u:=origin+(n-phase)*period) < end:
        yield u
        n+=1

def hoof(r,kind):
    """Dirt, paving and the broad muffled foot of the camel."""
    f,clack,heft,scruff={'donkey':(261.,.95,.87,.39),'ox':(184.,.559,1.12,.32),
                           'camel':(174.,.104,1.22,.74)}[kind]
    f*=r.uniform(.84,1.112)
    t=seconds(.347)
    thud=np.exp(-t*27.1)*(noise(r,t,87,234)+.491*np.sin(TAU*.56*f*t))
    horn=np.exp(-t*44.68)*(noise(r,t,413,3721)*.58+np.sin(TAU*f*t)*.673+
             .261*np.sin(TAU*(f*1.83)*t)+.31*np.sin(TAU*(f*3.13)*t))
    scuff=(noise(r,t,470,3580)+.346*noise(r,t,2901,7916))*(.773+.452*grain(r,t,47))
    return thud*heft+clack*horn+scruff*scuff*window(t,.016,.054,.089,.188)*.257

def passes(b,kind,base,start,end,period,offset,gap,gain,pan):
    r=b.rng
    title={'donkey':'驴蹄','camel':'驼足','ox':'牛蹄'}[kind]
    for side in (0.,.5):
        for fore in (0,1):
            for a in beats(start,end,base,period,offset+side+fore*gap):
                p=np.clip(pan(a)+.057*(fore*2-1)+.08*(side-.25),-.96,.96)
                k=gain(a)+r.uniform(-1.941,.8)+.961*fore
                b.add(a,hoof(r,kind),k,p,title)

def steps():
    b=Reel('steps',231031)
    r=b.rng
    train=[(0,-60),(5.38,-50),(8.781,-44),(9.47,-38.68),(14.892,-37),(15.22,-32.81),
           (19.884,-34.78),(20.361,-44),(24.96,-49),(27.,-67)]
    for i,h in enumerate((.992,.951,1.013,.912,.976)):
        passes(b,'donkey',0.,.57,26.95,h*32/24,i*.463*24/32,.252,
          lambda t:env(t,train)-3.855*abs(i-env(t,[(0,0),(12.7,1.363),(15.01,2),(20,2),(25,3.9)])),
          lambda t:.253*(i-2)-.391*np.tanh(.176*(t-15)))
    # The following drover, then the spring party coming through the trees.
    for a in beats(8.9,25.7,0.,.61,.418):human_step(b,a,.576,env(a,train)-9.61)
    passes(b,'donkey',26,30.8,51.97,1.053*.851/.889*32/24,19*.463*.75,.252,
      lambda t:env(t,[(31,-63),(38.5,-49),(40,-38.12),(44.264,-36.61),(45.23,-44),(52,-58)]),
      lambda t:.46-.78*ease(t,38,46))
    for origin,v,start,end,centre,amp in [(26,.889,26.21,51.87,35.594,-36.82),
            (258,.837,267.1,276.74,271.431,-38.3),(258.789,.837,268.562,279.016,274.,-40.12)]:
        for k in (-1,1):
            for a in beats(start,end,origin,.512/v,k*.1):
                w=amp-1.63*abs(a-centre)-r.uniform(0,2.215)
                human_step(b,a,-.23*k-.31*np.tanh((a-centre)*.39),w)
    for a in beats(32.,48.,26,round(1.074*24/.889)/48,2*3273*.413):
        human_step(b,a,-.231*np.tanh((a-41.)*.421),-37.-1.182*abs(a-41.037))
    # Invert the actual distance function on the gangway. The porter
    # stands for the transfer then turns. No steps play while he is still.
    keys=[(-12,-5.377),(-2,-5.329),(-.704,-5.187),(0,-4.742),(6,.498),
          (6.91,1.174),(7.38,1.32),(12.51,1.32),(13.11,1.07),(14.3,-.184),
          (17.92,-4.341),(18.68,-4.96),(24.,-5.208)]
    for a,z in ((-.827,7.264),(12.684,18.365)):
        times=np.linspace(a,z,701)
        loc=np.array([curve(keys,x)[0] for x in times])
        phase=(loc if a<0 else 2.64-loc)/.974+.321
        for q in np.arange(ceil(phase[0]*2)/2,phase[-1],.5):
            t=np.interp(q,phase,times)
            level=env(t,[(-1,-49),(.4,-35),(4,-33.22),(7.4,-36),(13,-39),(18.41,-54)])
            pan=.252*np.sin(.54*t)
            human_step(b,64+t,pan,level+r.uniform(-2.61,.91))
            if -.12<t<5.2 or 13.9<t<17.69:
                b.add(64+t,wood(r,r.uniform(157,242)),level-4.27,pan,'跳板')
    for a in np.arange(.5365,4.15,.5365):
        t=80.322+5.462*np.interp(a/4.231,ease(np.arange(1001)/1000,0,1),np.arange(1001)/1000)
        human_step(b,t,-.461+(t-81)*.183,-39.88+r.uniform(-1.647,1.02))
    for i,(period,offset) in enumerate([(24,0),(23,.107),(25,.227),(24,.381)]):
        for a in beats(97.45,109.85,110,period/48,2*offset):
            k=env(a,[(97,-57.13),(102.869,-47.2),(103.303,-37.84),(109.95,-39.524)])
            human_step(b,a,.38-.266*i,k+r.uniform(-2.208,1.013))
    # The handler is behind the wheel, screen left. Softer foot traffic
    # continues in the lane on the other side of the cart.
    for phase,length,p in [(.119,1.073,-.47),(.381,1.08,.23)]:
        for a in beats(181.797,196.677,186,.5*length/.913,phase*2):
            human_step(b,a,p+.149*np.tanh(.513*(a-188.6)),
               (-37.47 if p<0 else -45.15)-1.65*max(0,abs(a-188.417)-2.16)+r.uniform(-2,1))
    for i in (0,1):
        passes(b,'ox',213.,210.141,233.2,1.64,i*.389,.249,
          lambda t:env(t,[(210,-61),(213.21,-43),(217,-34.74),(220.17,-38.23),(224,-35.18),
                     (226.154,-43.84),(232,-51.17),(233.4,-63)])-i*1.719,
          lambda t:.236-.523*ease(t,212,226)-i*.321)
    for i,h in enumerate((1.,.972,.987,1.014)):
        passes(b,'camel',237,237.4,258.48,1.98*h,i*.312,.091,
          lambda t:env(t,[(237,-57),(244.9,-46.8),(245.26,-35.46),(250.87,-35.7),
                          (251.262,-38.23),(255.8,-36.4),(258.13,-54)])-3.1*abs(i-env(t,[(237,0),(245,.18),(251,1.3),(257,2.78)])),
          lambda t:.517*np.tanh(.313*(t-244.6-3.722*i)))
    # Small passing groups cross the foreground at the shops and canal.
    for start,stop,v,g,p in ((17.41,22.9,.491,-48,.64),(41.,47.1,.566,-46,-.562),
        (54.27,60.84,.576,-48,.589),(75.21,81.32,.43,-44,-.451),(83.,87.97,.539,-49,.53),
        (181.34,185.45,.377,-44,.79),(186.88,189.4,.422,-37.12,-.63),(192.3,196.6,.461,-41,.418),
        (198.4,201.3,.485,-44,.744),(204.21,207.91,.557,-46,.479),
        (222.2,226.9,.491,-43.8,.523),(231.7,236.46,.513,-38.58,-.461),
        (235.18,238.43,.412,-42,.238),(242.6,249.,.582,-43,.481),
        (250.64,256.47,.511,-42,-.351),(259.872,263.88,.488,-39.6,.774),
        (269.86,274.316,.502,-44,.373),(275.78,280.18,.551,-41.94,.58),
        (291.3,296.1,.432,-46,.518)):
        for t in beats(start,stop,start,v):
            u=(t-start)/(stop-start)
            human_step(b,t,p*(1-2*u),g-7*(1-np.sin(PI*u))+r.uniform(-2.464,.992))
    # Phase is shared with the two animals in roadgear.harness. The
    # visual edit cuts between them at t=191; both are on the street.
    for idx,height,start,stop,levels,stereo in [
        (16,.955,181.51,193.67,[(181.5,-61),(184.8,-47.7),(185.95,-43),(186.15,-35.94),
            (190.77,-35.63),(191.14,-46.09),(193.74,-63)],[(181.5,-.48),(185.88,-.51),(186.08,.37),(190.86,.46),(193.74,.86)]),
        (24,.923,188.28,197.89,[(188.28,-65),(190.90,-49.18),(191.08,-38.56),
            (192.84,-40.8),(195.68,-51.35),(198,-67)],[(188,-.79),(190.91,-.32),(191.26,.32),(194.46,.69),(198,.88)])]:
        passes(b,'donkey',186,start,stop,height*.851/.913*32/24,idx*.463*.75,.252,
            lambda t:env(t,levels), lambda t:env(t,stereo))
    return b.finish(lo=57,hi=8275)

def axle(b,start,end,speed,radius,origin,levels,pan):
    # Rolling rumble rises twice each turn. A rough board on the
    # wheel sounds in the same angular position on every revolution.
    r=b.rng
    period=TAU*radius/speed
    t=seconds(end-start)
    phase=TAU*(t+start-origin)/period
    low=noise(r,t,56,164)+.449*noise(r,t,151,498)
    grit=noise(r,t,531,2565)*np.abs(grain(r,t,49.776))*.232
    movement=(low+grit)*(.831+.136*np.cos(2.*phase)+.146*grain(r,t,12.47))
    bed=movement*window(t,0,.881,end-start-.873,end-start)
    b.insert(start,bed*db(env(start+t,levels)-3.2),np.interp(t,[0,t[-1]],pan))
    b.events.append([start,round(t[-1],4),'车轮滚动',max(y[1] for y in levels)])
    for a in beats(start,end,origin,period,.1721):
        p=np.interp(a,[start,end],pan)
        level=env(a,levels)
        b.add(a,wood(r,r.uniform(163,205),True),level,p,'轮缘')
        b.add(a+.121,strain(r,r.uniform(.25,.551),r.uniform(173,295)),level-3.631,p,'车轴吱响')
    for a in beats(start,end,origin,period*.197,.304):
        p=np.interp(a,[start,end],pan)
        b.add(a+r.uniform(-.04,.05),thump(r,True),env(a,levels)-r.uniform(3.11,9.52),p,'车辙')

def work():
    b=Reel('work',412726)
    r=b.rng
    # Willow switches, the paired baskets, pole strain and the litter.
    for i in range(24):
        t=r.uniform(7.41,24.77)
        p=r.uniform(-.63,.698)
        amp=-39.74-1.534*abs(t-17.23)
        b.add(t,cloth(r,r.uniform(.241,.694),.826),amp,p,'驮筐')
        if i%3==1:b.add(t+.118,wood(r,r.uniform(311,519)),amp-2.731,p,'竹篾')
    for origin,v,start,end,mid,amp in ((26,.889,28.5,46.5,35.82,-38.071),
                 (258,.837,267.432,279.469,272.473,-40.65),(258.789,.837,269,278.,274.5,-43.52)):
        for a in beats(start,end,origin,.512/v,-.307):
            level=amp-1.716*abs(a-mid)
            p=-.38*np.tanh(.291*(a-mid))
            b.add(a,cloth(r,r.uniform(.221,.491),.438),level+r.uniform(-4.167,1.062),p,'轿帘')
            if r.random()>.53:
                b.add(a+.1,strain(r,r.uniform(.2,.526),r.uniform(213,361)),level-2.123,p,'轿杆')
    # Slapping line, the moving edge of the gangway and a bundle which
    # comes to rest in world space at 01:13.612.
    for a,vol,p,d in ((53.118,-46,.341,.524),(56.735,-44,-.258,.66),(59.219,-38,-.351,.791),
                     (60.982,-35.497,-.114,.624),(62.121,-38,.228,1.062),(64.364,-43,.322,.631),
                     (88.376,-41,-.621,.746),(97.238,-41,.214,.78),(99.314,-40.52,-.464,1.27),
                     (102.573,-40,.466,.81),(105.539,-39.231,-.07,.637),(108.39,-40.9,-.167,.681),
                     (202.433,-41.48,.425,.733),(205.539,-42.593,-.18,.634)):
        rope(b,a,vol,p,d)
    for a,vol,p in ((62.626,-38.621,-.13),(65.617,-36.12,.063),(67.398,-38,-.227),
                   (69.429,-38.491,.211),(78.679,-45,.223),(87.867,-43.1,-.578),
                   (90.367,-39.2,-.451),(96.784,-40,-.441),(205.276,-43.21,.343)):
        b.add(a,strain(r,r.uniform(.371,.733),r.uniform(121,243)),vol,p,'木板受力')
    for a,d,w,p in ((62.71,.689,-42,.38),(70.514,.839,-37.72,.015),(71.296,.58,-36.713,.173),
                    (72.36,1.32,-35.41,.13),(73.592,.571,-34.12,.044),(74.39,.447,-40.67,.172),
                    (75.422,.718,-42.671,-.181),(77.9,.576,-42,.112),(82.464,.559,-42,.13),
                    (83.802,.39,-46,-.129),(85.116,.436,-40,.079)):
        b.add(a,cloth(r,d,.81),w,p,'麻布与衣袖')
    b.add(73.612,thump(r),-30.72,.041,'卸包落地')
    b.add(73.665,scrape(r,.374,118,1367),-35.833,.041,'麻袋相擦')
    for a in (76.41,77.416,79.248):
        b.add(a,cloth(r,.361),-40.367,-.169,'清点')
    for a in beats(91.532,97.762,92,TAU/2.713):
        for k in (-1,1):
            t=a+.68*k/2.713
            b.add(t,scrape(r,1.039,267,5169,62),-36.654+r.uniform(-1.15,.649),.122*k,'盘索')
        b.add(a+1.289,thump(r),-36.186,-.21,'绳落舱板')
        b.add(a+1.387,scrape(r,.529,296,4282),-38.642,-.12)
    for a in (103.064,104.615,106.362,107.819,109.218):
        b.add(a,cloth(r,.519,.73),-39.21+r.uniform(-2,1),r.uniform(-.29,.24),'肩襻')
    # Dishes. Upper partials ring for a fraction of a second after contact.
    for a,f,k,p in [(82.643,1471,-43,-.28),(84.323,1331,-42,.033),(85.874,1127,-36,.177),
      (85.903,1441,-39,.221),(181.815,1457,-45.73,-.285),(185.013,881,-45,.446),
      (192.684,1313,-44,-.391),(194.775,1190,-41.58,.401),(196.04,1487,-44,.489),
      (208.787,1222,-40.832,-.23),(212.59,1196,-36.167,-.092),(261.322,1488,-45,.431),
      (263.562,1102,-40.91,-.189),(264.352,812,-40,.136),(269.623,806,-35.686,.211),
      (276.894,1032,-44,.466),(279.367,1644,-43,-.114)]:
        b.add(a,metal(r,f,.114),k,p,'瓷器')
        b.add(a+.003,wood(r,r.uniform(171,294)),k-2.716,p,'桌案')
    for a,w,p in ((198.728,-43,-.24),(199.482,-48,-.172),(209.015,-42,.05),(211.54,-42,-.12),
                  (227.217,-41,-.081),(230.614,-40,.037),(264.357,-39,.174),(268.746,-42,.046)):
        b.add(a,cloth(r,.813,.426),w,p,'衣袖与帘')
    axle(b,181.63,196.782,.913,.532,186.,
         [(181,-58),(184,-44),(185.79,-42),(186.247,-36.56),(190.99,-35.12),
          (191.25,-39.92),(194.54,-45.11),(197,-57)],(-.37,.326))
    axle(b,210.14,234.53,.789,.894,213.,
         [(210,-62),(212.81,-49),(214.68,-42.21),(219.68,-36.275),(222.785,-40.01),
          (225.74,-38.12),(226.251,-37.611),(231.961,-36.81),(232.49,-48),(234.61,-61)],(-.453,.624))
    for i,h in enumerate((1.,.972,.987,1.014)):
        f=(776.,642.,923.,734.)[i]
        for a in beats(239.13,257.79,237,1.98*h,i*.312-.166):
            mid=244.316+4.058*i
            amp=-37.51-1.828*abs(a-mid)+r.uniform(-2.953,.53)
            if amp<-56 or r.random()<.187:continue
            p=.468*np.tanh((a-mid)*.217)
            b.add(a,metal(r,f*r.uniform(.992,1.007),.047),amp,p,'驼铃')
            b.add(a+r.uniform(.118,.209),metal(r,f*.992,.091),amp-r.uniform(4.789,8.421),p)
            b.add(a+.231,cloth(r,.741,.682),amp-3.81,p,'驼鞍')
    for speed,lag,gain,p in ((1.,0.,0.,-.158),(.742,1.025,-8.242,.547)):
        at=lambda u:281+(u+lag)/speed
        for j in range(6):
            a=at(.083+.837*j)
            b.add(a,scrape(r,.754/speed,218,3517,93),-36.341+gain+r.uniform(-2.119,.794),p,'汲水提索')
            b.add(a+.329/speed,strain(r,.163/speed,164.+19*j),-44.36+gain,p,'井沿')
            b.add(a+.654/speed,cloth(r,.251/speed,.351),-41.417+gain,p,'换手')
        for a,w in ((4.731,-40.53),(5.872,-37.8),(6.338,-42),(8.733,-31.611)):
            b.add(at(a),wood(r,r.uniform(133,186)),w+gain,p,'木桶')
        b.add(at(8.733),thump(r,True),-34.714+gain,p,'桶底触石')
        b.add(at(8.795),metal(r,645),-44.821+gain,p,'桶箍')
    return b.finish(lo=45,hi=10456)

