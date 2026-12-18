"""The boatman's point of view and the recovery of the red-tailed swallow.
Motion on board is solved in local coordinates. The kite floats in world
space first and the hook and silk share an anchor as soon as it is lifted.
"""
from direction import *
from mathutils import Quaternion
import milieu as env
import players as ac
from players import actor,state,hand,hold,point,pinch
from milieu import PORT,PIER
import papery as pp
import foreshore as shore
from paint import *


def scan():
    light('day',sun=(14.,-13.,13.8),gain=1.04)
    env.sea(grid=.247,shift=71.)
    env.far_side(False,False,False)
    env.ferry(3.71,22.63,1.02,-1,.412)
    env.brushline(-62.,45.,.7,28)
    env.street(-60,31,47.01,PORT,1,False,False,deep=True)
    def incoming(t):
        return tr((3.7+1.084*t,14.35+.046*sin(t*1.3),.014*sin(2.73*t)),
                  rz(-pi/2+.0039*cos(.78*t))@rx(.0034*sin(2.1*t))@ry(.0093*cos(1.34*t)))
    boat=env.freighter(incoming,crew=False)
    env.extra((-.852,-7.33,env.junk.STERN),1.124,.963,2612,True,True,boat)
    env.extra((.42,6.95,env.junk.HEAD),1.834,.943,2615,False,True,boat)
    env.extra((-.836,2.941,env.junk.FORE),.472,.971,2616,True,False,boat)
    env.extra((-.11,4.07,env.junk.FORE),1.79,.988,2619,True,True,boat)
    section('70  张望  ·  Sight of land')
    at=V((.34,5.147,env.junk.FORE))
    def head(t):
        w=smooth(t,.221,1.567)
        q=smooth(t,2.23,3.71)
        return .224-.551*w+.411*q-.075*sin(t*3.389),.047-.268*w+.116*q
    def watch(t):
        y,p=head(t)
        up=ramp(t,.643,1.76,4.311,5.177)
        loom=smooth(t,2.561,4.538)
        shade=V((.153,.0,1.504))+rz(y)@ry(p)@V((.085,-.077,.064))
        low=V((.296,-.296,.916+.153*loom))
        axis=mix(V((.49,.01,-.85)),rz(y)@V((.436,.91,.11)),up)
        return state(t,yaw=y,pitch=p,roll=-.054+.087*loom,lean=.191+.068*up,turn=.091-.219*up+.112*loom,
               hands={-1:ac.palm(mix(low,shade,up)+V((.107,-.173,.087))*sin(pi*up),axis),
                      1:hand((.128,.217,.756+.143*loom))},
               elbows={-1:(-.24,-.762,-.838+.976*up)},height=.808+.029*up,
               feet={1:(-.216,.181,0,0),-1:(.166,-.163,0,0)})
    actor('pa',at,pi/2,watch,parent=boat,feeling=channel((0,.08),(2,.46),(3.477,.83),(5,.742)),blink=[.641,2.849,4.384],step=1)
    eye=path((0,3.422,7.136,2.702),(1.87,2.199,7.359,3.047),
             (3.476,.869,7.118,3.342),(5.12,.393,6.647,3.721))
    def aim(t):
        return incoming(t)@(at+V((.094,.09,1.286+.166*smooth(t,1.475,4.81))))
    camera(lambda t:incoming(t)@eye(t),aim,number(44.,55.),4.334,
           focus=lambda t:incoming(t)@(at+V((.029,.194,1.476))),limit=16)


# This part of the river curves after the bridge. Clock zero is the cut
# away from the lantern. All three scenes sample the same paths and waves.
OFF={'fall':0.,'spot':5.,'rescue':9.,'recognize':15.}.get(NAME,0.)
TOUCH=3.947
SNARE=10.73
DELTA=V((1.703,4.654,env.junk.at(4.654)))
SHIFT=84.83
PICKUP=V((2.906,4.975,.0))
GLASS=mat('水滴  ·  daylight','cceadd',.18,.32)
SPARK=mat('飞沫  ·  flecks','fbedd4',.205,.19)
OPAL=mat('涟漪  ·  rings','8eb5a5',.366,.16)


def current(s):
    return tr((20.637+1.107*s,13.54+.064*sin(s*.613),.012*cos(2.671*s)),
              rz(-pi/2+.0064*sin(.686*s))@ry(.0044*cos(1.42*s))@rx(.0035*sin(1.58*s+.459)))


def swimmer(s):
    # Subtle heave of the wet wings. A roll, settling on the surface,
    # compensates the camber without submerging the head and the bow.
    p=current(SNARE)@PICKUP
    p+=V((.547*(s-SNARE),.063*sin((s-SNARE)*1.069),0))
    q=s-TOUCH
    p.z=.041+.011*cos(q*3.421)-.033*exp(-4.79*max(q,0))*sin(12.673*q)
    return tr(p,rz(.312+.215*cos(1.37*q)-.146*sin(2.269*q))@rx(-.006+.024*sin(q*3.711))@ry(.061+.028*sin(q*2.899)))


def glide(s):
    if s>=TOUCH:return swimmer(s)
    p=swimmer(TOUCH).translation
    pos=path((-.28,9.322,12.254,5.624),(.23,13.034,11.148,4.942),(.894,17.482,9.835,4.276),
             (1.74,23.047,9.053,2.706),(2.429,27.429,9.467,2.142),(3.073,30.967,10.014,1.843),
             (3.688,33.204,10.487,.721),(TOUCH,*p),(TOUCH+.4,p.x+.218,p.y+.02,.005))(s)
    yaw=channel((0,-.034),(.837,-1.178),(1.833,-1.996),(2.63,-1.392),(3.381,.163),(TOUCH,.527))(s)
    tilt=channel((0,.112),(.496,.126),(1.312,-.548),(2.211,-.423),(2.971,.194),(3.611,.524),(TOUCH,-.006))(s)
    bank=channel((0,-1.429),(.77,-.366),(1.833,-.636),(2.591,.307),(3.098,.297),(3.61,-.241),(TOUCH,.061))(s)
    return tr(pos,rz(yaw)@rx(tilt)@ry(bank))


def hook(s):
    # Centre of the mouth of the bronze crook. It slides under the bridle,
    # clears the water and is fed hand over hand up to the removable rail.
    a=current(s).inverted()@(swimmer(s)@pp.BRIDLE)
    b=current(SNARE).inverted()@(swimmer(SNARE)@pp.BRIDLE)
    if s<=SNARE:
        f=smooth(s,8.073,10.359)
        at=path((0,2.618,5.617,1.558),(6.,2.658,5.521,1.392),(7.282,2.611,5.506,1.314),
            (8.532,3.317,5.709,1.083),(9.416,3.387,5.317,.501),(10.36,2.839,4.914,.116))(s)
        off=path((8.07,.062,-.18,.47),(9.213,.191,-.052,.307),
                 (10.196,.201,-.126,-.013),(10.452,.113,-.043,-.064),(SNARE,0,0,0))(s)
        return mix(at,a+off,f)
    return path((SNARE,*b),(11.164,3.114,4.958,.415),(11.817,3.296,5.185,.863),
                (12.779,3.203,5.16,1.377),(13.419,2.876,4.909,1.638),
                (14.374,2.738,4.827,1.893),(15.148,2.682,4.886,1.98))(s)


def wet(s):
    if s<=SNARE:return glide(s)
    r=s-SNARE
    u=smooth(r,.052,1.941)
    q=swimmer(s).to_3x3().to_quaternion()
    m=rz(.31-.54*smooth(r,1.305,3.62)+.109*sin(r*3.726))@rx(1.126+.211*cos(r*3.27))@rz(-.118+.187*sin(4.264*r))
    return tr(current(s)@hook(s),q.slerp(m.to_quaternion(),u).to_matrix())@tr(-pp.BRIDLE)


def streamers(s):
    g=Mesh()
    m=wet(s)
    air=1.-smooth(s,TOUCH-.25,TOUCH+.249)
    lifting=smooth(s,SNARE+.27,SNARE+2.037)
    for j in (-1,1):
        p=m@pp.fork(j,.91,0,.009)
        r=[p]
        w=[m.to_3x3()@X]
        for i in range(1,32):
            u=i/31
            a=j*1.73-s*4.46+u*8.78
            b=j*.63-s*2.17+u*6.13
            flow=m.to_3x3()@V((j*.213+.38*sin(a),-1.,.073*cos(2*b)))
            ahead=V((-1.764,j*.382+.474*cos(a),-.362+.326*cos(b)))
            d=mix(flow,ahead,air*smooth(u,-.126,.499))
            d=mix(d,V((j*.123+.142*sin(a),-.092+.127*cos(b),-1.31)),lifting)
            nxt=r[-1]+d.normalized()*(.768/31)
            if nxt.z<.034 and s>3.42:
                diff=nxt-r[-1]
                target=.012+.009*cos(s*4.392-j+u*9.45)
                dz=mix(diff.z,target-r[-1].z,smooth(.034-nxt.z,0,.021))
                dz=clamp(dz,-diff.length*.992,diff.length*.992)
                flat=V((diff.x,diff.y,0)).normalized()
                nxt=r[-1]+Z*dz+flat*sqrt(max(0,diff.length_squared-dz*dz))
            w0=V((.722*cos(b),1.,.43*sin(a)))*air+w[0]*(1-air)
            w1=(w0-d*w0.dot(d)/d.length_squared).normalized()
            if w1.dot(w[-1])<0:w1.negate()
            w.append(w1)
            r.append(nxt)
        pp.silk_strip(g,r,w,.0195)
    return g


def trailing(s):
    m=wet(s)
    a=m@pp.BRIDLE
    r=[a]
    air=1.-smooth(s,2.6,4.09)
    for j in range(32):
        v=j/32.
        d=V((-.537-.178*sin(v*7.63-s*1.92),-.584+.258*sin(v*10.68-s*2.052),-1.348+.264*cos(v*9.3-s*2.18)))
        k=r[-1]+d.normalized()*(1.872/32)
        if k.z<.036:
            k.z=.013+.009*cos(3.013*s-v*7.924)
            side=V((-.537-.56*sin(v*9.3-s),-.922+.33*cos(v*6.66+s),0)).normalized()
            dz=max(0.,min(1.,(r[-1].z-k.z)/.0585))
            k=r[-1]+.0585*(side*sqrt(1-dz*dz)-dz*Z)
        r.append(k)
    return r


def bamboo(s):
    # Support point on shaft, then slide the grip down as the paper rises.
    p=hook(s)
    c=path((0,2.027,4.731,2.209),(5.,2.015,4.673,2.214),(7.4,2.077,4.693,2.081),
           (8.678,2.191,4.731,2.204),(9.34,2.256,4.611,2.073),
           (10.746,2.222,4.659,1.916),(11.619,2.24,4.662,2.086),
           (12.776,2.207,4.685,2.251),(13.676,2.211,4.616,2.213),
           (14.48,2.18,4.633,2.287),(15.2,2.214,4.608,2.328))(s)
    d=(c-p).normalized()
    # Place the inside of the U on the bridle. No angle decomposition at
    # the turn. The lateral vector is well defined for a vertical shaft.
    x=d.cross(Y).normalized()
    y=d.cross(x).normalized()
    m=Matrix((x,y,d)).transposed()
    return tr(p,m),c+.055*y,d


def retrieve(s):
    see=smooth(s,5.519,6.37)
    face=smooth(s,5.162,6.876)
    scoop=ramp(s,7.312,10.517,11.312,13.27)
    lift=smooth(s,12.441,15.15)
    m,c,up=bamboo(s)
    hands={}
    for j in (-1,1):
        q=.196-.066*lift+.046*sin((s-11.23)*5.121)*ramp(s,11.13,11.49,14.,14.326)
        hands[j]=hold(c-up*(j*q)-DELTA,up)
    return state(s,yaw=.794-.481*face+.214*scoop-.469*lift+.069*sin(s*2.15),
             pitch=.079+.743*see+.052*scoop-.453*lift,roll=-.06*face+.105*lift,
             height=.806-.107*scoop+.019*lift,lean=.164+.225*face+.36*scoop-.087*lift,
             turn=.42-.286*see+.041*sin(s*2.613),hands=hands,
             elbows={-1:(-.796,-1.,-.43),1:(-.361,1,-1.)},
             feet={1:(.103,.191,.014,0),-1:(-.189,-.196,-.01,.0)})


def boatman(root):
    section('71  捞燕  ·  Recovering the kite')
    # A rapid bend at the elbow as the gaff turns needs a fresh pose on
    # each exposure. Keep the wrist, grip and the bamboo on the same clock.
    actor('pa',DELTA,0,lambda t:retrieve(t+OFF),parent=root,step=1,
          blink=[s-OFF for s in (2.26,5.439,7.275,10.39,12.66,14.007) if OFF<s<OFF+D],
          feeling=lambda t:channel((0,.16),(5.481,.13),(7.1,-.486),(11.47,-.662),(14.21,.269))(t+OFF))
    g=Mesh()
    a=Y*.055
    g.tube(a,a+Z*2.672,.0197,BAMBOO,.023,14,True)
    for h in points(.092,2.622,8):
        g.hoop(a+Z*h,Z,.0218,.0036,PALE,16,6)
    g.tube(a-Z*.024,a+Z*.119,.024,BRONZE,n=14)
    g.hoop(a+Z*.137,Z,.024,.0056,HEMP,16,7)
    g.cord([Z*.052+a]+[Y*.055*cos(v)-Z*.028*sin(v) for v in points(0,pi,19)]+
           [-a+Z*.039,-a+Z*.086+Y*.022],.0115,BRONZE,n=11)
    g.ball(-a+Z*.086+Y*.022,(.013,.013,.017),BRASS,10)
    pole=g.out('竹篙  ·  gaff',parent=root)
    follow(pole,lambda t:bamboo(t+OFF)[0])
    return pole


def drops():
    def animate_drip(start,p,v,r,m,weight=1.):
        stop=(v.z+sqrt(max(.001,v.z*v.z+2*9.809*max(p.z,.008))))/9.809
        f0=max(1,1+int((start-OFF)*FPS+.999))
        f1=min(END,1+int((start-OFF+stop)*FPS))
        if f1<f0:return
        g=Mesh()
        g.ball(ORIGIN,(r,r,r*weight),m,8,5)
        o=g.out('水珠  ·  spray')
        def arc(t):
            q=t+OFF-start
            return p+v*q-Z*(4.905*q*q)
        if f0==f1:o.location=arc(seconds(f0))
        else:
            for f in range(f0,f1+1):key(o,f,location=arc(seconds(f)))
            linear(o)
        blink_in(o,f0,f1)
    gen=Random(7302)
    if NAME=='fall':
        for j in range(62):
            a=j*2.4
            d=V((cos(a),sin(a),0))
            p=swimmer(TOUCH).translation+d*gen.uniform(.205,.48)
            p.z=.004
            animate_drip(TOUCH+gen.uniform(-.048,.068),p,d*gen.uniform(.409,1.347)+Z*gen.uniform(.35,2.01),
                          gen.uniform(.0031,.015),OPAL if j%2 else SPARK,gen.uniform(.865,1.43))
    if NAME=='rescue':
        for j in range(77):
            start=SNARE+gen.uniform(.381,2.837)
            s=(-1)**j
            v=gen.random()
            if j%3==1:edge=pp.fork(s,1,0)
            elif s>0:edge=pp.wing(1,pp.rip(v),v)
            else:edge=pp.wing(-1,.161+.728*v,.013)
            p=wet(start)@edge
            if p.z<.047:continue
            v=V((gen.uniform(.232,1.223),gen.uniform(-.241,.231),gen.uniform(.061,.391)))
            animate_drip(start,p,v,gen.uniform(.0034,.0121),SPARK if j%4 else GLASS,1.67)


def riverbend():
    t0=swimmer(TOUCH).translation if NAME=='fall' else swimmer(SNARE).translation
    s0=TOUCH if NAME=='fall' else SNARE
    light('day',sun=(-9.47,-12.66,11.214),power=1.002,fog=128.,start=8.4,fill=1.043)
    wakes=[] if NAME=='spot' else [(t0.x,t0.y,s0-OFF,.062)]
    env.sea(x0=22.,x1=45.1,y0=4.38,y1=20.,grid=.071 if NAME!='spot' else .149,
            strength=.781,shift=SHIFT+OFF,events=wakes)
    env.far_side(False,False,False)
    if NAME=='fall':
        env.bridge(-6.,15.15,n=18)
        env.tree((3.6,31.46,PORT),1.373,3,True)
        env.will(27.112,32.457,PORT,1.22,4,1.66,leaves=.773)
    env.street(-32.,86.,45.2,PORT,1,False,False,deep=True)
    env.brushline(-44.,53.,.724,31)
    if NAME!='fall':
        env.street(55.,93.,36.4,PORT,1,False,False)
        env.tree((58.,31.93,PORT),1.283,5)
        env.will(67.3,33.136,PORT,1.153,6,1.935,leaves=.651)
    env.ferry(27.012-OFF*1.06,23.519,1.06,-1,OFF*.619+.42)
    boat=env.freighter(lambda t:current(OFF+t),lowered=True,crew=False)
    env.extra((-.671,2.534,env.junk.FORE),.621,.99,2514,True,False,boat)
    env.extra((-.858,-6.772,env.junk.STERN),2.334,.93,2511,False,False,boat)
    env.extra((.385,-7.293,env.junk.STERN),-.163,.934,2518,True,True,boat)
    boatman(boat)
    k=pp.kite('失翼',stage='torn',bridle=True)
    follow(k,lambda t:wet(OFF+t))
    shape_sequence('湿绸  ·  silk on the water',None,FRAMES,lambda t:streamers(OFF+t))
    moving_cord('断线  ·  broken thread',None,FRAMES,lambda t:trailing(OFF+t),.00234,pp.TWINE,8)
    drops()
    return boat


def fall():
    riverbend()
    def target(t):return wet(t).translation
    def eye(t):
        rel=path((0,1.953,-1.766,3.849),(.962,2.148,-2.39,2.584),
                 (2.167,1.774,-3.446,1.012),(3.647,.59,-2.62,.93),(4.173,.313,-2.467,1.477),(5.1,-.039,-2.063,1.406))
        return target(t)+rel(t)
    camera(eye,target,number(39.4,46.4),6.11,roll=channel((0,-.173),(1.469,.063),(3.319,-.066),(5.,.013)))


def spot():
    riverbend()
    # Lead with the drifting red tails and follow the actor's sight line
    # back up the gunwale. Only the lens focus changes ahead of the tilt.
    def eye(t):
        return current(OFF+t)@path((0,4.297,6.624,1.224),(.786,5.273,6.577,1.273),(1.34,6.399,6.487,1.504),
          (2.673,4.733,5.869,2.075),(4.078,3.595,5.182,2.178))(t)
    def view(t,delta=0):
        s=OFF+t
        p=wet(s).translation
        face=current(s)@(DELTA+V((.231,.054,1.271-.104*smooth(t,2.,4.))))
        return mix(p,face,smooth(t+delta,.431,2.394))
    camera(eye,view,channel((0,39.),(1.34,28.9),(3.61,47.6),(4.12,49.4)),4.54,focus=lambda t:view(t,.148),limit=15)


def rescue():
    riverbend()
    eye=path((0,4.644,6.224,1.037),(1.657,4.537,5.063,.63),
             (2.85,5.223,4.13,1.26),(4.206,6.252,3.103,2.057),
             (6.065,5.197,1.703,2.621))
    def target(t):
        s=OFF+t
        p=wet(s).translation
        m=current(s)@(DELTA+V((.199,-.014,1.342)))
        return mix(p,m,.033+.389*smooth(t,2.426,4.862))
    camera(lambda t:current(OFF+t)@eye(t),target,channel((0,42.),(1.723,36.2),(3.656,39.3),(6.,48.0)),6.207,limit=16)


def recognize():
    light('late',sun=(3.19,-7.16,6.318),gain=1.013)
    env.far_side(False,False,False)
    env.street(55.,83.,36.4,PORT,1,False,False)
    env.street(35.,79.,44.63,PORT,1,False,False,deep=True)
    env.tree((55.71,31.971,PORT),1.341,1,True)
    env.will(61.36,32.156,PORT,1.126,4,2.124)
    root=env.freighter(lambda t:current(t+OFF),lowered=True,crew=False)
    section('72  故物  ·  The double loop')
    p0=DELTA
    def swivel(t):
        p=path((0,.523,.119,1.219),(.913,.464,.074,1.257),(2.153,.42,.047,1.234),
             (3.561,.442,.159,1.011),(5.02,.486,.078,.938))(t)
        r=rz(pi/2-.33+.267*smooth(t,1.964,3.61))@rx(1.611+.121*sin(t*2.37)+.487*smooth(t,1.891,3.831))@rz(.142-.213*sin(t*1.439))
        return tr(p,r)
    def token(t):return swivel(t)@pp.fork(-1,.91,0,.009)
    def touch(t):
        m=swivel(t)
        contact=ramp(t,.164,.958,2.274,3.168)
        look=smooth(t,2.166,3.492)
        grip=m@pp.wing(1,.384,.053,-.013)
        target=token(t)+m.to_3x3()@V((-.036*cos(t*3.127)-.016,-.006,.018))
        axis=V((.703,.522,.182)).normalized()
        finger=target-axis.to_track_quat('X','Z').to_matrix()@V((.092,.027,-.004))
        right=mix(V((.241,-.289,.851)),finger,contact)
        return state(t,lean=.232-.107*look,height=.804+.027*look,
             turn=-.071+.229*look,pitch=.62+.158*contact-.302*look-.439*smooth(t,3.862,4.979),
             yaw=-.252+.796*look-.99*smooth(t,3.827,4.907),roll=-.092+.112*look,
             hands={1:hold(grip,m.to_3x3()@X),-1:point(right,axis)},
             elbows={1:(-.176,1,-.41),-1:(-.286,-1,-.47)})
    pa=actor('pa',p0,0,touch,parent=root,feeling=channel((0,-.39),(1.84,.117),(3.923,.856),(5.,.981)),
             blink=[1.19,2.758,4.71],step=1)
    k=pp.kite('双环结',stage='torn',parent=pa,bridle=True)
    follow(k,swivel)
    pp.ribbons(k,mode='hang',drift=.71,phase=.914,step=1)
    def matrix(t):return current(OFF+t)@tr(p0)
    def head(t):return V((.164,-.023,1.492))
    def aim(t):return matrix(t)@mix(token(t),head(t),smooth(t,1.914,3.579))
    def focus(t):return matrix(t)@mix(token(t),head(t),smooth(t,1.741,3.319))
    def eye(t):
        p=path((0,1.094,-.371,1.188),(1.031,.958,-.191,1.013),
           (1.998,1.073,-.135,1.147),(3.477,1.58,-.322,1.543),(5.026,1.87,-.641,1.375))
        return matrix(t)@p(t)
    camera(eye,aim,number(59.13,62.01),5.711,focus=focus,limit=19)


BENCH=.749
BLADE=mat('银白  ·  polished edge','ced1c4',.253,.78)
BROWN=mat('旧铁  ·  shears','42434b',.421,.586)
PATCH_LIGHT=mat('泛白  ·  warp','669592',.776)
SNIPS=(2.418,3.241,4.04)


def table():
    from studio_life import thread
    light('late',sun=(-3.41,-2.31,4.728),mirror=False,fill=1.111)
    section('73  船篷下  ·  Under the awning')
    g=Mesh()
    for i in range(17):
        g.box(((i-8)*.331,0,-.052),(.327,3.78,.104),TEAK[(i+2)%6])
    g.box((0.,-.347,BENCH/2-.036),(2.046,1.52,BENCH-.069),POST[2])
    for i in range(10):
        y=.327-.156*i
        g.box((0.,y,BENCH-.037),(2.16,.154,.074),TEAK[(i*5+1)%6])
        for j in (-1,1):
            x=.978*j
            g.tube((x,y,BENCH-.017),(x,y,BENCH+.0003),.0068,IRON,n=12)
    g.out('杉木板  ·  packing chest',bevel=.0016)
    g=Mesh()
    # The ship is tied up for the repair. The canvas bundle lies unfurled
    # on the lid alongside a spool, awl, strips of bamboo and bound parcels.
    for j in range(5):
        y=.172-.062*j
        a=V((.384,y,BENCH+.031))
        b=V((.833,y+.012*sin(j),BENCH+.031))
        g.tube(a,b,.031,DYE[(1,0,4,7,6)[j]],n=18)
        for h in (.062,.068,.327,.337):
            g.hoop(a+X*h,X,.031,.003,HEMP,15)
    for i in range(6):
        a=V((.273,-.41+.019*i,BENCH+.008))
        b=a+V((.429+.044*sin(i*4.76),.022*cos(i*.661),0.))
        g.beam(a,b,.009,PALE if i%2 else BAMBOO,.006)
    env.junk.coil(g,(.622,-.42,BENCH+.012),.134,5,.0136,HEMP)
    for i,(x,y,col) in enumerate(((.554,.261,pp.PEARL),(.609,.302,pp.RED),(.682,.255,pp.AZURE))):
        thread(g,x,y,BENCH,.036,.093-.014*(i%2),col)
    for y in (1.52,1.734):
        g.box((.32,y,.927),(4.379,.088,.087),POST[0])
        g.box((.32,y,.672),(4.379,.088,.087),POST[1])
    g.out('包袱与线轴  ·  deck supplies')


def cloth(s,t):
    # Fabric panel moves from the bundle to the scissors board. Both sides
    # use the same bias edge. The offcut peels away behind the steel blade.
    x=.212*s
    y=.077+.027*s-.031*s*s
    return V((x,y,.003+.002*cos(x*44.+y*11.)))


def stock_cloth(t):
    p=path((0,.316,.099,.061),(.66,.168,.127,.141),(1.434,.015,-.009,.006),(2.036,0.,0.,.004),(6.,0.,0.,.004))(t)
    p.z+=BENCH
    return tr(p,rz(.289*(1.-smooth(t,.398,1.884)))@ry(-.354*ramp(t,.03,.512,.926,1.446)))


def bias(s,t):
    return V((s*.212,.013*sin(s*pi*.886)-.005*s,.004+.00091*cos((s*7.13+t)*1.71)))


def fold(s,v,t,spare=False):
    a=bias(s,t)
    q=smooth(t,4.293,5.896)
    w=ramp(t,.01,.472,.947,1.559)
    if spare:
        drop=smooth(t,1.941+s*2.126,2.62+s*2.016)
        a.y-=v*(.159+.008*sin(s*4.361))+.068*drop
        a.x+=.022*drop*v
        a.z+=.0044*(1-cos(26*s+v*2.23))*v+.019*w*sin(s*pi+.762)*(1-v)
        return a
    a.y+=v*(.158*(1.-s**1.71)+.018)
    a.z+=v*(.0022*sin(9.141*s+v*2.489)+.0027)+.015*w*(1-s)*cos(7.1*s+3.0*v)
    a+=V((-.25*q,-.031*q,.102*q+sin(pi*q)*.063))
    a.z+=q*(.092*(.44-s)-.035*v+.012*sin(s*6.25+v*3.31))
    a.y+=q*.092*(s-.5)
    return a


def panel(t):
    g=Mesh()
    m=stock_cloth(t)
    for spare in (False,True):
        def point(s,v):return m@fold(s,v,t,spare)
        g.shell([[point(s,v) for s in points(0,1,38)] for v in points(0,1,15)],pp.AZURE,True,spare)
        for v in (.009,.983):
            g.cord([point(s,v) for s in points(0,1,38)],.00123,PATCH_LIGHT,7)
        for j in range(4):
            s=.012+.013*j
            g.cord([point(s,v) for v in points(0,1,23)],.00107,pp.SKY if j!=2 else DYE[0],7)
        for j in range(17):
            s=(j+.27)/17
            a=point(s,.0)
            g.cord([a,a+V((.001,.002*(1-2*spare),.0014)),a+V((.004,.003*(1-2*spare),.0001))],.00061,pp.SKY,5)
    return g


def snip(t):
    # Three short, overlapping advances. Each advance starts while the
    # blades are open, leaving the hinge on the cut that was just made.
    x=channel((0,-.267),(.813,-.242),(1.35,-.164),(1.988,-.06),
             (2.47,-.047),(2.941,.008),(3.268,.01),(3.883,.091),(4.166,.096),(5.145,-.164),(6.,-.298))(t)
    p=path((0,0,-.223,.107),(1.306,0,-.123,.087),(1.989,0,.002,.012),
           (2.81,0,.005,.01),(3.736,0,.008,.01),(4.115,0,.008,.012),
           (5.45,0,-.219,.072),(6.,0,-.276,.061))(t)
    p.x=x
    p.z+=BENCH
    return tr(p,rz(.318*(1.-smooth(t,1.334,2.244))+.139*smooth(t,3.171,4.672))@rx(.049*sin(t*7.91)))


def shears_angle(t):
    amount=sum(ramp(t,s-.317,s,s+.062,s+.424) for s in SNIPS)
    return (.246-.251*amount)*(.21+.79*ramp(t,.8,1.972,4.014,4.871))-.079*smooth(t,4.31,5.54)


def scissors(transform,rests=False):
    from bench import BOW_HEIGHT
    main=place('剪刀  ·  spring shears',transform)
    g=Mesh()
    g.tube(-Z*.008,Z*.008,.0093,BRASS,n=21)
    g.hoop(Z*.0076,Z,.0084,.0022,BROWN,26,7)
    g.ball(Z*.0087,(.006,.006,.002),BRONZE,16,6)
    g.out('剪轴  ·  rivet',parent=main)
    for j in (-1,1):
        g=Mesh()
        # Ground blade and bevel in warm steel. The loop moves with the
        # blade. Both glints remain on the same physical cutting edges.
        h=.0022*j
        def cross(u,v,e=0):
            return V((u*.127,j*(v*.0157*(1-u**1.948)-.0013),h+e*j))
        for a,b,q,m in ((0,.22,0.,BLADE),(.22,.82,.0024,BROWN),(.82,1.,.0023,IRON)):
            g.shell([[cross(u,a,q),cross(u,b,.0024 if b<.83 else .001)] for u in points(0,1,15)],m,True,j<0)
            g.shell([[cross(u,a,-.0004),cross(u,b,-.0004)] for u in points(0,1,15)],IRON,False,j>0)
        g.cord([cross(u,1.) for u in points(0,1,17)],.00173,IRON,7)
        g.cord([V((0,0,h)),V((-.023,.004*j,h)),V((-.048,-.009*j,h)),V((-.058,-.014*j,h+.004)),V((-.067,-.019*j,h+BOW_HEIGHT))],.0053,BROWN,11)
        g.cord([V((-.098+.032*cos(v),j*(-.022+.0183*sin(v)),h+BOW_HEIGHT)) for v in points(0,tau,41)],
               .0049,BRONZE,11,closed=True)
        for k in range(3):
            g.hoop((-.037-.004*k,-.005*j-.002*j*k,h),(1.,.361*j,0),.0057,.0014,BRASS,10)
        o=g.out('剪柄  ·  steel',parent=main)
        follow(o,lambda t:tr(ORIGIN,rz(j*(.067 if rests else shears_angle(t)))))
    return main



def patch():
    import bench
    table()
    knee=V((.023,.467,-.053))
    basis=tr(knee,-pi/2)
    k=pp.kite(stage='torn')
    world(k,tr((-.703,-.094,BENCH+.076),rz(.043)))
    pp.ribbons(k,'desk',.587,drift=.21)
    shape_sequence('青布  ·  cloth from the bundle',None,FRAMES,panel)
    scissors(snip)
    def work(t):
        def hem(u,v):return stock_cloth(t)@fold(u,v,t)
        edge=hem(.541,.977)
        lift=1.-smooth(t,.87,1.362)+smooth(t,4.317,4.658)
        a=bench.hem(basis,edge,hem(.551,.977)-edge,edge-hem(.541,.967),lift)
        b=bench.shears(basis,snip(t),shears_angle(t))
        holdt=ramp(t,1.433,2.44,4.121,5.312)
        return state(t,height=.744+.026*holdt,lean=.477+.152*holdt+.087*smooth(t,5.,6.),turn=-.135+.072*cos(2*t),
               pitch=.793-.081*sin(t*1.7),yaw=.13-.257*smooth(t,4.17,5.9),sway=.033*sin(t*3.61),
               hands={1:a,-1:b},
               elbows={1:(-.169,1,.059),-1:(-.19,-1,-.21)})
    actor('pa',knee,-pi/2,work,blink=[2.811],step=1)
    eye=path((0,-.129,-.871,1.543),(.791,.012,-.762,1.517),(1.432,.03,-.554,1.346),(2.547,.098,-.523,1.196),
          (4.066,.197,-.486,1.196),(4.912,.132,-.675,1.396),(6.03,-.331,-.647,1.77))
    target=path((0,.282,.122,.826),(.691,.215,.124,.913),(1.579,.067,.027,.79),(2.595,.012,.018,.762),
            (4.051,.121,.025,.767),(4.78,.017,.032,.818),(6.084,-.189,.018,.834))
    camera(eye,target,number(51.,59.4),8.811,limit=18)


# The last X in the middle of the seam is worked by hand, over and back.
# Both its diagonal stitches use the precise pattern printed on the later
# flight model. Nothing changes meshes as the needle enters the cloth.
def stitch_at(i,j,u):
    v=(i+.61)/11.57
    return pp.wing(1,pp.rip(v)+u*.017,v+j*.023*u,.003+.002*(1-u*u)+.001*(j>0))


def to_sew(t):
    return tr((-.463+.007*sin(3.941*t),-.095+.008*cos(t*2.671),.96+.018*sin(t*2.576)),
           rx(.064+.07*sin(t*2.336))@ry(.013*sin(2.234*t))@rz(-.12+.021*cos(2.661*t)))


def needle_pass(t,j):
    p=t-(j+1)*1.076
    m=to_sew(t)
    near=m@stitch_at(5,j,-1.)
    far=m@stitch_at(5,j,1.)
    # The pivot moves along the needle as the point emerges, turns over,
    # pushes back through the blue cloth and disappears below the frame.
    turn=smooth(p,.873,1.39)
    u=channel((-.019,-.059),(.419,.052),(.91,.136),(1.217,.109),
              (1.53,.052),(1.81,-.011),(1.965,-.077),(2.072,-.083),(2.263,-.082))(p)
    left=V((-.184,-.092,.983)).normalized()
    right=V((.304,-.047,-.952)).normalized()
    axis=Quaternion(Y,.285+(pi-.596)*turn).to_matrix()@Z
    axis=ry(-.487+.474*turn)@axis
    cut=mix(near,far,turn)
    tip=cut+(left*u if not turn else -right*u if turn==1 else
        mix(left,-right,turn)*u-X*.031*sin(pi*turn)-Y*.006*sin(pi*turn))
    eye=tip-axis*.063
    return p,tip,eye,axis


def needle_under(t):
    # Turn round the centre of the shaft beneath the patch. Keep the
    # whole 63 mm needle below the paper until the next stitch emerges.
    a,b=1.967,2.328
    if t<=a or t>=b:
        _,tip,_,axis=needle_pass(t,1 if t>=b else -1)
        return tr(tip,ry(atan2(axis.x,axis.z)))
    u=(t-a)/(b-a)
    r=.173
    if u<r:v=u*u/(2*r)
    elif u>1-r:v=1-r-(1-u)**2/(2*r)
    else:v=u-.5*r
    v/=1-r
    def centre(t,j):
        _,tip,_,axis=needle_pass(t,j)
        return tip-axis*.0315,atan2(axis.x,axis.z)
    p,alpha=centre(a,-1)
    q,beta=centre(b,1)
    c=mix(p,q,smooth(u,0.,1.))-Z*(.026*sin(pi*u))
    arc=ry(mix(alpha,beta,v))
    return tr(c+arc@(Z*.0315),arc)


def sew():
    import bench
    table()
    scissors(lambda t:tr((-.363,-.44,BENCH+.015),rz(.347)),True)
    k=pp.kite('新翅',stage='sewing')
    follow(k,to_sew)
    pp.ribbons(k,'desk',.6,drift=.241)
    g=Mesh()
    for i in range(11):
        if i==5:continue
        for j in (-1,1):
            g.cord([stitch_at(i,j,u) for u in points(-1,1,12)],.00135,pp.PEARL,8)
    g.out('已缝好的部分  ·  cross stitches',parent=k)
    g=Mesh()
    g.tube(-Z*.058,-Z*.006,.00119,BLADE,.00086,16,True)
    g.tube(-Z*.006,Z*.0004,.00086,BLADE,.00012,12,True)
    g.cord([V((.00134*cos(v),0,-.063+.0049*sin(v))) for v in points(0,tau,24)],.00061,BLADE,9,closed=True)
    a=g.out('针  ·  fine sewing needle')
    follow(a,needle_under)
    for j in (-1,1):
        def draw(t):
            p,tip,eye,d=needle_pass(t,j)
            m=to_sew(t)
            enter=m@stitch_at(5,j,-1.)
            exit=m@stitch_at(5,j,1.)
            u=smooth(p,1.751,1.992)
            length=max(.012,(enter-eye).length)
            # A slack loop goes taut just as the eye goes below the cloth.
            r=[]
            for v in points(0,1,34):
                past=sin(v*pi)
                stitch=m@stitch_at(5,j,v*2-1)
                loose=mix(enter,eye,v)
                loose+=past*(V((-.034,-.027,.041))+.013*X*sin(v*5.82+t*4.8))*ramp(p,.37,.826,1.504,2.101)
                loose.z=max(loose.z,stitch.z+.0001)
                r.append(mix(loose,stitch,u))
            return r
        strand=moving_cord('收紧  ·  draw through',None,FRAMES,draw,.00134,pp.PEARL,9)
        blink_in(strand,11 if j<0 else 63,END)
    knee=V((.017,.489,.0))
    basis=tr(knee,-pi/2)
    def repair(t):
        p,tip,eye,d=needle_pass(t,1 if t>=2.152 else -1)
        turn=smooth(p,.873,1.39)
        at=tip-d*mix(.024,.042,turn)
        reach=ramp(p,.103,.411,1.777,1.968)
        ready=V((-.074,.101,1.112+.033*sin(t*3.66)))
        right=mix(ready,at,reach)
        # At the second pull the needle goes into the bundle below.
        rest=smooth(t,4.277,4.91)
        right=mix(right,V((-.15,.066,1.054)),rest)
        def hem(u,v):return to_sew(t)@pp.wing(1,u,v,.003)
        edge=hem(.88,.983)
        l=bench.hem(basis,edge,hem(.89,.983)-edge,edge-hem(.88,.951),1.)
        r=bench.needle(basis,right,reach,.135+reach*.134*sin(pi*turn))
        return state(t,height=.831,lean=.362+.062*sin(t*3.014),yaw=-.011,
                     pitch=.544+.042*sin(3.941*t),
                     hands={1:l,-1:r},
                     elbows={1:(-.246,1,-.4),-1:(-.11,-1,-.041)})
    actor('pa',knee,-pi/2,repair,blink=[2.432],step=1)
    def centre(t):
        m=to_sew(t)
        p=m@stitch_at(5,1,0)
        p+=Z*(.031+.017*cos((t-1.153)*2.911))
        return mix(p,m@V((.304,.091,.029)),smooth(t,3.773,5.152))
    def eye(t):
        return centre(t)+path((0,-.041,-.287,.192),(1.18,.091,-.346,.275),
            (2.238,.18,-.311,.239),(3.541,.133,-.326,.292),(4.232,.061,-.459,.418),(5.098,-.016,-1.189,1.254))(t)
    camera(eye,centre,number(58.86,47.41),10.839,focus=lambda t:centre(t)-Z*.021,limit=23)


ANSWER=(2.127,2.833,3.102,5.126,5.833,6.102)


def docking(t):
    u=1-smooth(t,-1.91,6.994)
    m=shore.mooring(t)
    p=m.translation+V((3.571*u+.839*u*u,.576*u+.312*u*u,0))
    return tr(p,rz(.036*u)@m.to_3x3())


def answer():
    light('dusk',sun=(-3.74,-7.335,4.536),gain=1.024,power=.919,fill=1.136)
    env.sea(grid=.291,shift=103.48)
    env.far_side(False,False,False)
    env.landing()
    env.petals(region=(-3.3,3.899,-.572,1.64),height=4.42,n=29,wind=.289)
    env.street(26.4,37.9,36.4,PORT,1,False,False)
    env.brushline(-35.2,47.,PORT,19)
    root=env.freighter(docking,rail=True,lowered=True,crew=False)
    env.extra((-.67,-7.08,env.junk.STERN),-.183,.931,2518,True,True,root)
    env.extra((.721,6.89,env.junk.HEAD),1.834,.959,2511,False,True,root)
    section('75  回音  ·  Three taps')
    def parent(t):return docking(t)@tr(shore.BERTH,pi)
    def act(t):
        d=shore.father_knocks(t,ANSWER)
        roll,yaw,r=d['nod']
        d['nod']=(roll+.064*sin(t*2.14),.021+.644*(ramp(t,1.53,1.997,3.122,3.93)+ramp(t,4.41,4.945,6.006,6.724)),.411-.487*smooth(t,.83,2.01)-.662*smooth(t,3.34,4.783))
        return d
    actor('pa',shore.BERTH,pi,act,parent=root,feeling=channel((0,.338),(1.634,.639),(3.51,.977),(5.71,.719),(6.93,.913)),blink=[1.325,3.291,5.963],step=1)
    # The camera follows the boat to the exact post used in the memory.
    # A small focus pull takes the eye from his hand back to the jetty.
    def view(t):
        p=path((0,-4.947,-2.919,3.761),(1.331,-2.513,-.31,2.892),
                (2.766,-.801,.601,2.11),(4.236,-.263,.724,2.149),
                (5.793,.373,.977,2.152),(7.06,1.234,.687,2.529))
        return p(t)+X*docking(t).translation.x-X*4.794
    def aim(t):
        u=ramp(t,.822,2.234,3.114,4.019)+ramp(t,4.489,5.32,5.992,6.867)
        return parent(t)@mix(V((.137,-.046,1.435)),V((.358,-.109,.906)),u)
    camera(view,aim,number(44.,49.65),5.692,limit=16)

