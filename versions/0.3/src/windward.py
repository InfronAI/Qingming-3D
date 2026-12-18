"""A single rigged kite with separate spar flex, bridled line and silk strips.
The release, line run, snag and both ends of the broken thread share anchors.
"""
from direction import *
import milieu as env
import players as ac
from players import actor,state,hand,hold,point,pinch
from milieu import PORT,PIER
import papery as pp
from paint import *

MILK=mat('弦  ·  unwaxed silk','fff5c9',.653)
FLOSS=mat('断丝  ·  fibres','f9e3b0',.62)


def rig(frame,flutter=.053,stage='whole',drift=1.,phase=0.,name='纸燕'):
    k=pp.kite(name,stage,bridle=True)
    follow(k,frame)
    pp.ribbons(k,drift=drift,phase=phase)
    pp.billow(k,flutter,phase)
    return k


def contact(matrix,target,t):
    # Tangency on the circumferential winding, independent of the two
    # wooden cheeks rotating about Y. The lead itself drifts side-to-side.
    tangent=matrix.inverted()@target
    normal=tangent.cross(Y).normalized()
    return matrix@(normal*.082+Y*(.067*sin(t*3.879+.164)))


def lead(start,end,slack=.041,r=.0026,phase=0.,name='引线  ·  flying line'):
    def points_at(t):
        a,b=value(start,t),value(end,t)
        d=b-a
        side=d.cross(Z).normalized()
        return [mix(a,b,u)+sin(pi*u)*value(slack,t)*(side*.21*sin(t*5.47-u*6.25+phase)-Z)
                for u in points(0,1,33)]
    return moving_cord(name,None,FRAMES,points_at,r,MILK,8)


def quay(wide=True,front=True,back=True,*,bridge=True,floor=True,strength=1.,trees=True):
    if floor:env.landing()
    if front:
        env.sea(grid=.211 if wide else .293,shift=32.611,strength=strength)
        env.far_side(wide,bridge,boats=wide)
        if wide:env.backwater()
    if back:
        env.near_side(wide,willow=trees)
    if wide:env.petals((-14.68,15.636,-3.821,2.277),5.442,62,wind=.53*strength)
    section('70  放燕  ·  The flight')


def launch():
    light('day',sun=(4.3,-8,13.61),fill=1.061)
    quay(True,True,False,floor=False)
    env.landing(cargo=False)
    shift=X*(-14.136)
    env.ferry(-24.17,12.91,1.133,1,1.136)
    seat=V((-5.719,-.296,PORT))+shift
    maker=tr(seat,0,ac.GRAND)
    def flight(t):
        if t<2.136:
            u=smooth(t,.756,2.138)
            p=seat+V((.438+.136*u,.053*sin(t*2.647),1.097+.219*u+.026*sin(t*4.138)))
            return pp.flight(p,.046*sin(t*3.081),1.245+.135*u,-.057+.086*u)
        q=t-2.136
        u=smooth(t,2.136,3.751)
        p=seat+V((.574+q*(.064+.984*u),-.03+.089*sin(q*3.437)+.178*q,
                 1.336+.46*q*u+.273*q+.076*sin(q*3.74)))
        return pp.flight(p,.025+.186*sin(q*2.443),1.38-.352*u+.141*sin(q*2.186),.029+.371*u+.071*sin(q*2.876))
    rig(flight,phase=.226)
    def pop(t):
        unhand=smooth(t,2.021,2.917)
        u=ramp(t,.503,1.938,2.121,3.26)
        m=maker.inverted()@flight(min(t,2.136))
        h={}
        for s in (-1,1):
            aim=m@pp.wing(s,.371,.294,-.036)
            rest=V((.152+.093*sin(3.02*t+s),.235*s,.781+.066*cos(2.66*t+s)))
            pos=mix(aim,rest,unhand)+V((-.092,.159*s,.126))*sin(pi*unhand)
            h[s]=ac.palm(pos,(1,.13*s,.067-.788*unhand))
        return state(t,pitch=.216-.738*smooth(t,1.553,3.966),yaw=-.1+.314*sin(t*.917),
                     height=.808+.033*u,lean=.237+.141*u-.204*unhand,hands=h)
    actor('pop',seat,0,pop,feeling=.936,blink=[1.022,3.647],step=2)
    def dist(t):
        a=max(t-.584,0)
        return 1.587*(a-(1-exp(-2.28*a))/2.28)
    def base(t):return tr(shift+V((-3.566+dist(t),-.309-.183*smooth(t,1.,4.),PORT)),2.913*(1-smooth(t,.187,1.663)),ac.CHILD)
    def wheel(t):
        q=dist(t)*tau/(1.572*ac.CHILD)
        u=smooth(t,.166,1.668)
        return tr(( .378-.204*u+.019*sin(2.783*t),.267+.31*u,1.104+.124*u+.063*cos(q*2)*u),
                  rz(.241*u)@ry(.134+.213*cos(3.448*t)))
    def girl(t):
        run=smooth(t,.58,1.697)
        h={1:ac.grip(wheel(t))[-1]}
        return ac.stepping(t,dist(t)/ac.CHILD,weight=run,yaw=.18+.528*run-.911*ramp(t,2.418,3.17,4.25,5.546),
                     pitch=.124-.565*run,turn=.549*run,hands=h)
    a=actor('girl',base(0).translation,2.913,girl,moveby=base,feeling=.92,blink=[1.24,4.18],step=1)
    ac.reel(a,wheel,lambda t:dist(t)*6.101)
    def tip(t):return flight(t)@pp.BRIDLE
    lead(lambda t:contact(base(t)@wheel(t),tip(t),t),tip,lambda t:.21-.168*smooth(t,.57,2.269)+.041*sin(t*4.17),r=.0031)
    eye=path((0,-3.132,-4.351,2.252),(2.22,-2.821,-5.913,2.064),(4.22,-1.177,-7.141,2.474),(6.08,1.581,-8.111,3.081))
    def aim(t):
        k=flight(t).translation
        p=base(t).translation+Z*.739
        return mix(k,p,.489)-Z*(.184*smooth(t,2.,4.21))
    camera(lambda t:eye(t)+shift,aim,number(38.1,25.8),6.141)


def running(t):
    # The spool is parallel to the bank, held with the near handle.
    # The free hand counter-swings, with the reel clear of her jacket.
    t=t+(4 if NAME=="wind" else 0)
    speed=1.677
    d=t*speed+.073*sin(t*3.223)
    base=tr((-9.803+d,-.213-.053*sin(t*1.543),PORT),0,ac.CHILD)
    q=d*tau/(ac.CHILD*1.572)
    wheel=tr((.176+.077*sin(q),.578+.013*cos(q),1.199-.041*sin(q*2-.44)+.046*sin(t*2.419)),
             rz(.334+.136*sin(q))@rx(.111*cos(q-.32))@ry(.156*sin(q*2+.246)))
    return base,wheel,d


def dash(t):
    b,m,d=running(t)
    hand={1:ac.grip(m)[-1]}
    look=ramp(t,.51,1.393,2.767,3.889)
    return ac.stepping(t,d/ac.CHILD,yaw=.199+.884*look,pitch=-.223-.392*look,turn=.316+.271*look,hands=hand)


def cast_runner(orientation=0):
    a=actor('girl',running(0)[0].translation,0,dash,moveby=lambda t:running(t)[0],feeling=.819,blink=[.468,3.178],step=1)
    ac.reel(a,lambda t:running(t)[1],lambda t:10.08*t+.56*sin(3.493*t))
    return a


def liftoff(t):
    t=t+(4 if NAME=="wind" else 0)
    p=V((-15.214+.931*t,.292+.52*t+.239*sin(t*1.249),PORT+4.21+.371*t+.153*sin(t*3.41)))
    return pp.flight(p,.238*sin(2.79*t),1.496-.296*sin(t*1.947),.447+.147*sin(t*2.831))


def spool(t):
    a,m,_=running(t)
    return a@m


def tie_on():
    def tip(t):return liftoff(t)@pp.BRIDLE
    lead(lambda t:contact(spool(t),tip(t),t),tip,lambda t:.083+.036*sin(t*4.741),.0033)


def reel():
    light('day',sun=(6.,2.,8.),fill=1.156,mirror=False)
    quay(False,False,True,trees=False)
    cast_runner()
    tie_on()
    # A lightly damped track on the axle shows the grain of the twine.
    def anchor(t):
        p=spool(t).translation
        p.z=mix(PORT+.832,p.z,.871)
        return p
    def eye(t):return anchor(t)+line((-.824,.746,.192),(.801,.766,.159))(t)
    camera(eye,lambda t:anchor(t)+line((-.031,.012,.008),(.016,-.044,.013))(t),
           number(52.4,55.3),4.877,focus=anchor,roll=number(-.083,.052),limit=19)


def wind():
    light('day',sun=(7.,3.,10.),fill=1.074)
    quay(True,True,True,bridge=False)
    # Architecture beyond the upriver bend, reflected behind the flags.
    g=Mesh()
    g.box((-57,13,-.016),(21,43,2.221),GROUND)
    g.out('上游  ·  bend')
    for i in range(7):
        a=env.town.building(-51,-7.6+i*7.238,pi/2,3.633,3.87,3,1+i%2,i+1,0)
        a.location.z=.997
        env.tree((-46,-8.21+i*7.146,1.),1.177,i)
    cast_runner()
    rig(liftoff,phase=.85)
    tie_on()
    def eye(t):
        return running(t)[0].translation+path((0,2.033,1.36,.873),(1.891,2.869,1.81,.722),
              (3.885,4.219,2.912,.54),(5.143,5.12,3.251,.282))(t)
    def target(t):
        p=running(t)[0].translation
        u=pan(t)
        return p+V((-.19-.192*u,.207+1.278*u*u,.805+.833*u*u))
    camera(eye,target,number(44.,25.1),5.117,focus=lambda t:running(t)[0]@V((.12,.047,1.33)),roll=lambda t:.029*sin(2.627*t))


def aloft():
    light('day',sun=(5.37,-11.8,13.432),fog=121.,start=6.,fill=1.052)
    quay(True,True,True)
    env.ferry(-11.1,18.06,1.174,1,.822)
    env.ferry(23.91,21.88,.826,-1,.147)
    def flight(t):
        p=V((-6.343+2.611*t,4.637+.291*t+.713*sin(t*1.42),8.492+.536*t+.365*sin(t*2.169)))
        return pp.flight(p,.273*sin(t*2.464)+.087, .348-.817*pan(t)+.164*cos(t*1.343),.304-.382*pan(t)+.106*sin(t*3.817))
    rig(flight,phase=.362)
    lead(lambda t:V((11.274+.253*t,-.889,PORT+.792)),lambda t:flight(t)@pp.BRIDLE,.33,.0038)
    def bird(t):
        return flight(t).translation+path((-.35,-3.04,-1.378,-.927),(1.842,-.984,.139,.013),
           (3.119,-.578,.192,.643),(4.323,.477,.116,.951),(5.17,1.651,-.144,.579),(6.36,4.31,1.165,.824))(t)
    env.swallow(bird,2,1.228)
    def eye(t):
        return flight(t).translation+path((0,1.097,-2.028,-.653),(2.156,.148,-3.523,.052),
               (4.07,-2.34,-3.527,1.043),(6.1,-5.707,-3.34,1.631))(t)
    def aim(t):
        return flight(t).translation+V((-.078+.314*sin(t*1.243),.066,.008+.124*sin(t*.761)))
    camera(eye,aim,number(46.,37.),5.768,focus=lambda t:flight(t).translation,roll=lambda t:.067*sin(t*1.18-.245))


# The landing pole at x=9.549 has split at the grain, exposing a sliver
# just below the top wrap. Local +X is down the pier and +Y towards the river.
POST_P=V((9.549,PIER,PORT))
NOTCH=POST_P+V((.091,.091,1.263))
FETCH=V((11.392,-.402,PORT))
BEARING=2.339


def bollard():
    section('29  碎木  ·  Snag')
    g=Mesh()
    g.tube((0,0,.261),(0,0,1.368),.091,POST[1],.079,n=24)
    g.tube((0,0,1.368),(0,0,1.391),.081,BAMBOO,.075,n=24)
    for z in (.442,1.114):
        for j in range(4):
            g.hoop((0,0,z+.0191*j),(.017,-.038,1),.093,.0107,HEMP if j%2 else pp.TWINE,36,8)
    for u in (.61,.943,1.343):
        g.hoop((0,0,u),Z,.084 if u>1 else .088,.007,HEART,33)
    for i in range(19):
        r=Random(315+i)
        a=-1.557+.217*i
        d=V((cos(a),sin(a),0))
        g.cord([Z*z+d*(.0954-.012*z)+d.cross(Z)*.003*sin(z*41+i) for z in points(.739+r.random()*.38,1.367-.085*r.random(),13)],
               .0007,LINE if i%2 else TEAK[4])
    loc=NOTCH-POST_P
    right=V((.707,-.707,0))
    normal=V((.707,.707,0))
    p=loc-Z*.075-normal*.051
    for i in range(8):
        a=i/7-.5
        v=right*a*.057
        b=loc+v+normal*(.011+.019*a)-Z*(.016+.038*a*a)
        c=b+Z*(.031+.026*sin(i*3.613)**2)+normal*(.019+.008*cos(i*2.27))+right*(a*.006)
        g.cord([p+v,(p+v+b)*.5,b,c],
               [.0087,.009,.0068,.00083],PINE if i%3 else PALE,10)
    # One ragged strip of dark outer bark on the peeled edge.
    rows=[]
    for u in points(0,1,14):
        rows.append([mix(p,loc+normal*.033+Z*(.023+.011*sin(29*a)+.007*sin(17*a)),u)+
            right*a*.055+normal*(.008+.009*sin(pi*u)) for a in points(-.498,.498,15)])
    g.shell(rows,FLAX[1],True)
    g.out('系船木  ·  hawser post',POST_P)
    return NOTCH


def higher():
    light('day',sun=(5.,6.,11.),fill=1.148)
    quay(False,False,True,trees=False)
    bollard()
    def rise(t):return ramp(t,.44,1.877,2.431,3.621)
    def wheel(t):
        u=rise(t)
        return tr((.426+.071*u,.035*cos(3.14*t),1.076+.328*u+.055*sin(t*3.191)),ry(-.143*u)@rx(.13*sin(t*2.282)))
    def base(t):return tr(FETCH+Z*.048*rise(t),BEARING,ac.CHILD)
    def girl(t):
        u=rise(t)
        return state(t,lean=.147-.172*u,turn=.098*sin(t*1.516),pitch=-.662+.217*cos(t*2.102),
           yaw=-.167+.252*sin(1.449*t),roll=.071+.068*cos(t*2.36),height=.818+.037*u,
           hands=ac.grip(wheel(t)),feet={s:(.096*s,.14*s,-.003*u,.441*u) for s in (-1,1)})
    a=actor('girl',FETCH,BEARING,girl,moveby=base,feeling=number(.736,1),blink=[1.32,3.628],step=2)
    ac.reel(a,wheel,lambda t:6.18*t-2.139*sin(3.462*t))
    def tip(t):return V((8.108+1.33*sin(1.748*t),9.04+.892*t,11.21+.52*t))
    lead(lambda t:contact(base(t)@wheel(t),tip(t),t),tip,.131)
    eye=path((0,11.627,2.096,2.479),(2.31,10.216,1.672,2.339),(4.,9.572,.463,2.608))
    aim=lambda t:FETCH+V((-.162,.121,.917+.091*rise(t)))
    camera(eye,aim,number(50.,51.02),4.63,focus=lambda t:FETCH+V((-.138,.127,.983)))


def streamer(x,y,h):
    # A ribbed wine pennant. Reproject every vertex of its ink onto the
    # evolving fabric, including the folds that arrive after the first gust.
    section('55  酒幌  ·  Wine pennant')
    g=Mesh()
    g.tube((0,0,0),(0,0,h+.562),.085,POST[2],.044,n=15)
    g.tube((-1.609,0,h),(.324,0,h),.044,PALE,n=12)
    for z in (.351,h-.204,h+.12):
        env.junk.lash(g,(0,0,z),(0,0,z+.119),.078,HEMP,5,.0134)
    g.cord([(-1.521,0,h+.028),(0,0,h+.508),(.312,0,h+.016)],.014,LINE)
    for i in range(7):
        g.hoop((-.246-.191*i,0,h-.027),X,.077,.0098,LINE,16)
    for t in (-1.603,.326):g.ball((t,0,h),(.069,.073,.076),CARMINE,12,8)
    g.ball((0,0,h+.594),(.084,.087,.156),BRASS)
    root=g.out('竹杆  ·  wine shop',(x,y,PORT),r=(0,0,-2.937))
    pts,faces=env.banks.glyph('酒')
    def cloth(t):
        g=Mesh()
        def at(a,u,dz=0):
            attack=smooth(t-u*.387,.438,1.486)
            wave=6.119*u-6.861*t+1.533*a
            tilt=.115+.897*attack+.073*sin(wave)+.112*sin(4.39*t+.72*a)
            drag=u*(.066+.583*attack)+.076*sin(wave)*u
            return V((-.836+a-drag,
                 -u*1.92*sin(tilt)-dz*cos(tilt)+.047*sin(9*a-3.119*t)*u,
                 h-.101-u*1.92*cos(tilt)+dz*sin(tilt)+.037*sin(3.854*a-1.931*t)*u))
        for a,b,m in [(-.604,-.54,CARMINE),(-.54,-.497,pp.LEAF),(-.497,.497,pp.SEA),(.497,.54,pp.LEAF),(.54,.604,CARMINE)]:
            g.shell([[at(x,u) for x in points(a,b,21 if a<0<b else 2)] for u in points(0,1,27)],m,True,True)
        for a in (0,.893,.93,.982):
            g.shell([[at(x,u,.005) for x in points(-.603,.603,27)] for u in (a,a+.017)],pp.LEAF,True,True)
        g.part([at(x*.717,.467-z*.413,.025+.277*b) for x,z,b in pts],faces,pp.SILK)
        for i in range(10):
            x=-.543+.12*i
            tip=at(x,1.)
            g.cord([tip,at(x,1.077),at(x,1.126)+V((.023,-.036*sin(i+t*6.67),.038*cos(t*5.54+i)))],
                [.013,.024,.019],pp.RED2,8)
        return g
    shape_sequence('春酿  ·  wine',root,every(2),cloth)


def gust():
    light('breeze',sun=(1.2,8.3,7.358),fill=1.124,mirror=False)
    env.landing()
    env.near_side(False,willow=False)
    env.will(7.91,-1.865,PORT,1.11,1,-.514,leaves=1.,wind=2.531)
    env.will(-2.21,-1.978,PORT,.934,2,.814,leaves=.934,wind=2.16)
    env.petals((-.739,6.942,-3.96,.756),6.618,169,2.91)
    env.frond((6.22,.118,6.077),2.116,1.217,8)
    streamer(2.839,-1.921,3.37)
    eye=path((0,6.517,1.177,3.777),(1.464,5.964,1.394,3.724),(2.637,5.321,1.57,3.476),(4.118,4.552,1.837,3.761))
    aim=path((0,4.473,-1.141,3.884),(1.438,3.829,-1.217,3.912),
             (2.347,4.13,-1.026,4.116),(4.08,5.617,-.778,4.282))
    camera(eye,aim,number(39.,44.1),5.935,roll=lambda t:-.083*ramp(t,.468,1.926,2.171,4.226))


def gasp(t):
    return ramp(t,.64,1.419,1.666,2.657)+.876*ramp(t,2.666,3.466,3.713,4.719)


def resisting(t):
    step=smooth(t,1.097,2.427)
    return tr(FETCH+V((.186,-.262,0))*step,BEARING+.16*sin(t*1.67),ac.CHILD)


def brace(t):
    w=gasp(t)
    return tr((.334+.217*w,.039*sin(4.686*t),1.132+.157*w+.077*sin(2.224*t)),
               rz(.15*sin(t*3.295))@ry(-.28*w)@rx(.168*cos(t*5.017)))


def strain():
    light('breeze',sun=(6.17,6.,7.9),fill=1.101)
    quay(False,True,True,bridge=False,trees=False,strength=1.23)
    env.will(7.91,-1.865,PORT,1.11,1,-.514,leaves=.857,wind=2.516)
    env.petals((7.416,13.,-1.932,2.141),4.276,75,2.56)
    bollard()
    def girl(t):
        force=gasp(t)
        step=smooth(t,1.097,2.427)
        feet={}
        for s in (-1,1):
            walk=clamp((t-(1.06 if s>0 else 1.606))/.819)
            x=.042*s+.414*(step-smooth(walk))
            feet[s]=(x,s*.174,.106*sin(pi*walk),.263*sin(pi*walk))
        return state(t,pitch=-.677+.423*force+.161*step,lean=-.096+.267*force-.079*step,
          height=.817-.096*force,dx=.034*force,yaw=-.073+.18*cos(t*3.347),roll=-.082*sin(t*3.196),
          hands=ac.grip(brace(t)),feet=feet)
    actor1=actor('girl',FETCH,BEARING,girl,moveby=resisting,blink=[.978,2.154,3.264],step=1,
              feeling=number(.22,-.98),voice=lambda t:.77*gasp(t))
    ac.reel(actor1,brace,lambda t:3.434*t+1.037*sin(4.373*t))
    def point(t):
        u=smooth(t,.218,3.465)
        return NOTCH+V((.325*(1-u),-.258*(1-u),.921*(1-u)+.007*sin(t*21.4)))
    def top(t):return point(t)+V((-5.866,5.493,5.12+.433*sin(t*3.746)))
    lead(lambda t:contact(resisting(t)@brace(t),point(t),t),point,lambda t:.037-.031*gasp(t),.0035)
    lead(point,top,.037,.0035)
    eye=path((0,12.447,2.237,2.14),(1.989,11.936,2.672,2.031),
             (3.727,11.435,3.157,2.28),(5.12,10.514,2.873,2.394))
    aim=path((0,11.416,-.217,2.043),(1.816,11.472,-.536,1.926),(3.384,10.87,-.029,2.022),
             (4.37,10.127,.892,2.29),(5.039,9.799,1.351,2.431))
    camera(eye,aim,number(45.,42.),5.022,roll=lambda t:.039*sin(3.461*t))


BREAK=2.207
def snap():
    light('breeze',sun=(8.,4.79,6.2),fill=1.122)
    quay(False,False,True,trees=False)
    bollard()
    def data(t,s,u):
        loose=max(0,t-BREAK)
        def edge(t):
            if s>0:return contact(resisting(5.)@brace(5.),NOTCH,t)
            return NOTCH+V((-5.866,5.493,5.12))
        dest=edge(t)
        q=NOTCH+V((.004+.0035*sin(t*28.18),.004,.008+.0021*sin(t*18.247)))
        k=smooth(loose,0,.619)
        v=V((.88,-.661,-.266) if s>0 else (-.918,.81,.842))
        tip=q+v*(loose*.879+.09*k)+Z*(.209*sin(6.75*loose)-1.285*loose*loose*(s>0))
        p=mix(tip,dest,u)
        p.y+=sin(u*pi)*(.03*sin(6.74*t+9.17*u)+.058*k)
        p.z+=sin(pi*u)*(-.021-.062*k)
        p.z+=.071*smooth(loose,0,.11)*(1-u)**3*sin(loose*13.-31*u+s)
        return p
    for s in (-1,1):
        def fibre(t):
            g=Mesh()
            def strand(j,u):
                p=data(t,s,u)
                a=u*(184 if s>0 else 527)+tau*j/3.
                v=(.00116+.0034*ramp(t,1.175,2.177,2.441,2.805)*(1-smooth(u,0,.03)))
                return p+v*(V((.6,.82,0))*cos(a)+Z*sin(a))
            for j in range(3):
                g.cord([strand(j,u) for u in points(0,.19 if s>0 else .071,127)],.00145,FLOSS if j else pp.TWINE,7)
            g.cord([data(t,s,u) for u in points(.19 if s>0 else .071,1,34)],.00251,MILK,9)
            for i in range(11):
                air=smooth(t,1.469+i*.047,2.083+i*.012)
                p=strand(i%3,.0027*(i%5))
                axis=V((s*(.012+.013*sin(i*2.771)),-s*.014*cos(i*1.773),.027*sin(i*3.332)))
                g.cord([p,p+axis*.631*air+Z*.007*air,p+axis*air+X*.0005],[.00069,.00042,.000137],MILK,5)
            return g
        shape_sequence('绷断  ·  '+('wheel' if s>0 else 'silk'),None,FRAMES,fibre)
    def eye(t):
        return NOTCH+line((.476,.557,.165),(.273,.369,.078))(t)+V(( .119,.156,-.038))*smooth(t,2.178,2.946)
    def aim(t):return NOTCH+V((-.011,.005,.014))+V((.046,-.039,-.021))*smooth(t,2.23,2.96)
    camera(eye,aim,number(71.,68.5),6.78,focus=NOTCH,roll=number(.112,-.113),limit=17)


def loose_line(fn,distance=2.61,phase=0):
    def ends(t):
        a=fn(t)@pp.BRIDLE
        points=[a]
        for i in range(32):
            u=i/31
            jitter=sin(7.63*u-4.915*t+phase)
            v=V((-.379+.361*jitter,.36*cos(4.22*t-9.85*u),-.68+.332*jitter))
            points.append(points[-1]+v.normalized()*(distance/32))
        return points
    return moving_cord('断线  ·  loose string',None,every(2),ends,.0028,MILK,7)


def escape_path(t):
    p=path((-.5,3.179,8.493,8.223),(0,4.169,7.691,7.911),(.927,6.796,4.286,7.131),
       (1.767,9.911,1.479,7.816),(2.735,13.419,-.961,6.794),(3.846,16.759,-2.861,5.79),
       (4.544,19.621,-3.146,6.246),(5.433,22.684,-2.633,6.764))(t)
    yaw=.26+.862*sin(t*1.864)-1.75*smooth(t,1.913,3.481)
    flip=-tau*smooth(t,.394,2.568)+.117*cos(t*3.341)
    return pp.flight(p,-.433-.647*sin(t*2.815)+flip,yaw,.267+.52*sin(t*2.348))


def escape():
    light('breeze',sun=(3.27,-5.,7.),fill=1.092)
    quay(True,True,False,strength=1.389)
    env.street(-14,41,-9.156,PORT,-1,True,True)
    env.street(-12,51,-16.213,PORT,-1,False,False,deep=True)
    for i,x in enumerate((2.33,6.489,10.174,19.89,24.056,28.441)):
        env.tree((x,-6.93,PORT),.972+.08*sin(i),i+2,pink=i==3)
        env.bazaar.parasol((x+.79,-6.169,PORT),1.276,2.699,i%3)
        if i>1:env.extra((x+.63,-5.306,PORT),pi/2,.964,3061+i,True)
    for i in range(16):
        env.walker((5.149+1.977*i,-4.28+.964*(i%2),PORT),pi*(i%2),.946,3100+i)
    streamer(12.75,-1.119,3.517)
    streamer(17.297,-5.441,3.14)
    env.petals((12.142,25.221,-6.831,.728),7.226,157,wind=3.06)
    rig(escape_path,flutter=.071,drift=1.423,phase=2.447)
    loose_line(escape_path,2.49,3.1)
    eye=path((0,4.82,4.92,7.313),(.884,5.477,1.77,7.537),(1.821,7.158,-.479,8.516),
             (2.905,10.731,-1.627,7.89),(3.646,13.124,-1.728,6.608),(5.189,15.76,-.891,6.496))
    def target(t):return escape_path(t).translation+V((.057,.119,-.021+.093*sin(t*2.273)))
    camera(eye,target,number(47.,30.6),5.61,roll=lambda t:.151*sin(t*2.426))

