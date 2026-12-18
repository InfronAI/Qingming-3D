"""Along the tea street, then at the bridgehead. The tea seller is in the
foreground as the girl carries her kite, and stays to help when its line snaps.
"""
from direction import *
import milieu as env
import players as ac
from players import actor,state,hand,hold,point,pinch
import papery as pp
from paint import *
import bazaar,town
from milieu import PORT,PIER
GOLD=pp.LEAF
ROAD=0.
ORANGE=texture(mat('金橘  ·  peel','fc8217',.568),freq=66,contrast=.261,bump=.00049)
CITRUS=mat('叶  ·  citrus','506438',.78)


def stall(x,y,j=0,trade=0,fg=False):
    d=1 if y>0 else -1
    g=Mesh()
    bazaar.parasol((x,y+.561*d,0),1.232+.12*sin(j*2.64),2.542+.17*cos(j*1.56),j%3,tilt=.066*sin(j*1.539))
    for s in (-1,1):
        for v in (-1,1):
            g.box((x+s*.741,y+.242*v,.386),(.091,.089,.772),POST[j%4])
        g.box((x,y+.245*s,.687),(1.615,.086,.115),TEAK[(j+1)%6])
        g.box((x+s*.749,y,.149),(.06,.628,.082),HEART)
        g.box((x,y+.235*s,.155),(1.57,.057,.042),POST[(j+2)%4])
    g.box((x,y,.792),(1.792,.729,.082),FLAX[j%6])
    g.box((x,y-.173*d,.84),(1.12,.37,.013),DYE[(j*5+2)%13])
    g.box((x,y-.362*d,.664),(1.12,.017,.36),DYE[(j*5+2)%13])
    for h in (.501,.525):
        g.box((x,y-.374*d,h),(1.121,.005,.008),DYE[7])
    bazaar.wares(g,x,y,.845,trade,d)
    if not fg:
        bazaar.chest(g,(x+1.133,y+.188*d,0),.536,.551,.691)
        bazaar.basket(g,(x+1.142,y+.191*d,.694),.231,.187,j%4)
        env.extra((x+.45,y+.69*d,0),-d*pi/2,.932+.063*cos(j),2853+j,True,j%3==1)
    g.out('果子与瓷器   ·   stall',bevel=0)


def market(full=True,front=True,hurrying=False):
    section('10  芝麻巷  ·  Tea street')
    g=Mesh()
    g.box((0,0,-.256),(116,57,.502),GROUND)
    for i in range(70):
        x=.733*(i-35.)
        for k in (-1,1):
            g.box((x,k*4.69,-.045),(.72,.375,.107),STONE[(i+k)%6])
            g.box((x+.083,k*4.186,-.055),(.718,.559,.124),STONE[(i+3*k)%6])
        for j in (-1,1):
            g.box((x,j*.862,-.033),(.733,.156,.067),TEAK[(i+2)%6])
    rng=Random(743)
    for i in range(875):
        x=rng.uniform(-13.,13.);y=rng.uniform(-4.,4.)
        g.ball((x,y,-.003),(rng.uniform(.013,.063),rng.uniform(.009,.029),.0057),
               STONE[i%6] if i%4 else STRAW[i%3],6,4)
    g.out('土路与车辙  ·  road')
    env.street(-26,26,5.13,0,1,True)
    if full:
        env.street(-22,28,-5.32,0,-1,True)
        env.street(-33,33,13.42,0,1,False,False,deep=True)
        for i in range(7):
            x=24.78+.256*i
            a=town.building(x,-20+i*6.89,-pi/2,3.102,3.57,3,1+(i%3==0),i,0)
            env.tree((x-5.231,-21.+i*6.92,0),1.31,i)
        for i in range(5):
            town.building(-22.12,-14+i*7.41,pi/2,3.62,3.42,3,1+i%2,i+2,0)
            env.tree((-17.964,-13+i*7.67,0),1.11,i+3)
        for x in (-30,35):
            town.building(x,0,pi/2 if x<0 else -pi/2,6.,4.71,3,2,2,0)
    for i,x in enumerate((-14.74,-9.755,-5.967,-1.872,3.274,7.264,12.93)):
        env.tree((x-1.557,3.995,0),.817+.167*sin(i*1.67),i,pink=i in (1,3))
        stall(x,2.974,i,(0,3,2,1,0,4,2)[i])
    if front:
        for j,x in enumerate((-11.036,-7.575,-4.101,.251,5.714,9.629,13.814)):
            stall(x,-3.55,j+8,(0,1,3,2,4,1,3)[j],True)
    section('44  行人  ·  Passers-by')
    for i in range(9):
        x=-15.+3.541*i
        env.walker((x,1.587,0),pi,.892+.171*sin(i*2.476),2911+i,.934+.077*sin(i*2.681),i%4==0)
    if full and not hurrying:
        for j in range(6):
            # Let this man pass before the tracking lens crosses his lane.
            # At the old spacing his sleeve covered the lens on frames 61–66.
            lead=1.84 if front and j==3 else 0.
            x=-15.91+4.915*j+lead
            env.walker((x,-1.989,0),0,1.05+.15*cos(j*4.13),2951+j,.951+.072*sin(j*2.226),j%5==0)
    env.petals((-8.48,8.3,-1.13,3.12),5.351,83,1.179 if hurrying else .514)
    section('70  小满  ·  Xiaoman')


def travel(start,startup,duration,speed):
    """Integrate a cubic ramp in speed from rest to a trot."""
    def distance(t):
        u=clamp((t-start)/startup)
        return speed*(startup*(u**3-.5*u**4)+max(0.,t-start-startup))
    return distance


def rush():
    light('day',sun=(-7,-8,11),mirror=False,fill=1.09)
    market(True,False)
    sky=path((-.9,-7.04,-.532,3.846),(.06,-3.252,-.658,2.92),(.86,.717,.67,3.291),(2.07,5.82,1.463,3.16),
             (3.441,11.202,.356,4.176),(5.781,23.176,-2.12,5.243))
    env.swallow(sky,1,1.099)
    env.swallow(lambda t:sky(t-.136)+V((.031,.639+.161*sin(2.316*t),.268)),2,1.14)
    dist=travel(1.167,.716,D,1.886)
    yaw=lambda t:-1.203+1.203*smooth(t,.561,1.779)
    def root(t):return tr((dist(t)-3.64,-.042,0),yaw(t),ac.CHILD)
    def wheel(t):
        v=smooth(t,1.228,1.863)
        q=dist(t)*tau/(ac.CHILD*1.572)
        return tr((.319+.132*v,.063*v*sin(q),1.092-.143*v+.048*v*cos(q*2+.81)),
                 rz(v*.102*sin(q+.629))@rx(.07*cos(3*t)))
    def girl(t):
        w=smooth(t,1.163,1.888)
        return ac.stepping(t,dist(t)/ac.CHILD,weight=w,yaw=.45+.318*sin(3.627*t)*(1-w)-w*.377,
                 pitch=-.439-.235*sin(2.762*t)*(1-w)+.279*w,hands=ac.grip(wheel(t)))
    a=actor('girl',root(0).translation,yaw(0),girl,moveby=root,feeling=number(.59,.951),blink=[1.45,3.739],step=1)
    ac.reel(a,wheel,lambda t:.21*sin(t*4.911))
    eye=path((0,-2.441,-1.915,.441),(1.195,-1.759,-2.431,.862),(2.46,-.968,-2.621,.761),
             (3.675,.156,-2.732,.531),(5,1.137,-3.159,.746))
    aim=path((0,-2.876,-.423,3.064),(.317,-2.722,.163,2.634),(.83,-3.384,.249,1.426),(1.247,-3.512,.123,.931),
             (2.118,-2.364,.087,.746),(3.147,-.313,.063,.618),
             (4.346,1.652,.151,.644),(5.12,2.114,.261,.714))
    camera(eye,aim,number(32.3,39.4),4.34,focus=lambda t:mix(sky(t),root(t)@Z*1.0,smooth(t,.127,.931)))


def carry():
    light('day',sun=(7,-7.2,16.3),mirror=False,fill=1.164)
    market(True,True)
    d=lambda t:.994*t+.104*sin(t*1.426)
    def base(t):return tr((d(t)-2.631,.167*cos(t*.981),0),-.057*sin(t*.961),ac.CHILD)
    def march(t):
        q=d(t)*tau/(ac.CHILD*1.098)
        p=V((.376+.021*cos(q),.0,.716-.021*cos(q*2-.396)+.04*sin(2.66*t)))
        return pp.flight(p,bank=.041*sin(q)+.244*sin(t*2.1),yaw=1.477+.123*sin(t*1.917),
                         elevation=.064+.121*sin(t*1.63))
    a=pp.kite(bridle=True)
    follow(a,lambda t:base(t)@Matrix.Scale(1./ac.CHILD,4)@march(t))
    pp.ribbons(a,'hang',.366,drift=.761)
    def girl(t):
        local=Matrix.Scale(1./ac.CHILD,4)@march(t)
        h={}
        for s in (-1,1):
            h[s]=pinch(local@pp.wing(s,.307,.276,-.038),local.to_3x3()@Y)
        return ac.stepping(t,d(t)/ac.CHILD,running=False,span=1.098,reach=.061,
                         pitch=-.099+.286*ramp(t,1.72,2.427,3.047,3.81),
                         yaw=.346*sin(2.396*t+.67),turn=.056,hands=h)
    actor('girl',base(0).translation,0,girl,moveby=base,feeling=.786,blink=[.824,3.921],step=1)
    eye=path((0,.216,-1.19,1.414),(2.138,1.684,-1.492,.967),(3.716,2.675,-2.343,.937),
              (5.07,3.438,-2.694,1.189))
    aim=lambda t:base(t)@V((.408,.016,1.201))
    camera(eye,aim,number(45.,40.),3.947,focus=lambda t:base(t)@V((.394,.005,1.216)))


def pursuit():
    light('breeze',sun=(6,-11,14.),mirror=False,fill=1.104)
    market(True,False,True)
    d=lambda t:1.973*t+.148*sin(t*2.51)
    dodge=lambda t:ramp(t,1.079,2.037,2.441,3.37)
    def track(t):return V((-5.157+d(t),-.573*dodge(t),0))
    def base(t):
        v=track(t+.092)-track(t-.092)
        return tr(track(t),atan2(v.y,v.x),ac.CHILD)
    def wheel(t):
        q=d(t)*tau/(ac.CHILD*1.572)
        return tr((.237+.181*cos(q),-.329-.106*dodge(t),.954+.17*cos(q)+.042*sin(t*3.158)),
                  rz(.72+.293*cos(q))@ry(-.156+.432*cos(q)))
    def girl(t):
        h={-1:ac.grip(wheel(t))[-1]}
        return ac.stepping(t,d(t)/ac.CHILD,pitch=-.575+.529*dodge(t),
                 yaw=.163*sin(2.27*t)-.71*dodge(t),turn=-.216*dodge(t),hands=h)
    a=actor('girl',track(0),0,girl,moveby=base,feeling=-.932,blink=[1.971,4.146],step=1)
    ac.reel(a,wheel,lambda t:.82*t)
    env.walker((1.617,.522,0),pi,1.038,2987,.947,True,hat='straw')
    k=pp.kite(bridle=True)
    flight=path((-.5,-5.031,1.037,3.07),(1.414,.267,.35,2.58),
                (3.459,6.363,-.125,3.975),(5.7,13.343,.884,4.52))
    follow(k,lambda t:pp.flight(flight(t),-1.066+.387*sin(t*3.143),.448+.231*cos(t*1.47),.32*sin(t*4.942)))
    pp.ribbons(k,drift=1.3)
    pp.billow(k)
    eye=path((0,-1.969,-3.162,1.33),(1.441,-.056,-3.52,1.131),
             (2.381,1.443,-3.226,.86),(3.818,3.365,-2.98,.818),(5.08,5.519,-2.645,.985))
    aim=lambda t:track(t)+V((.563,.024,1.725-1.089*smooth(t,.516,1.862)))
    camera(eye,aim,number(23.8,38.),4.809,focus=lambda t:track(t)+Z*.867,roll=lambda t:.056*sin(t*2.817))


# The two cuts share the exact last pose, basket placement and landing
# points. Let the tangerines rebound, spin and then roll to a stop.
CH=V((-.578,-.327,0.))
TH=.557
B0=tr(CH,TH,ac.CHILD)
SHOPKEEPER=V((.254,.512,0.))
VEND=tr(SHOPKEEPER,-1.871)
RAD=.048
STOP=B0@V((.551,-.157,0.))+Z*RAD
OFFER=B0@V((.735,-.053,1.237))
FRUITS=[STOP, V((-.153,-.837,RAD)),V((.621,-.662,RAD)),V((.984,-.373,RAD)),V((-.812,-.726,RAD)),V((1.042,-1.268,RAD))]
CRATE=V((.669,.077,.611))
def tangerine(g,p=ORIGIN,r=RAD,leaf=True):
    g.ball(p,(r,r,r*.974),ORANGE,24,14)
    q=p+Z*(r*.94)
    g.ball(q,(.009,.009,.004),CITRUS,10,6)
    g.tube(q,q+V((-.002,0,.009)),.0028,LINE,n=7)
    if leaf:
        g.ball(q+V((.014,.002,.006)),(.017,.0068,.0027),CITRUS,12,5,r=(0,-.382,.206))


def basket_pose(t):
    tip=ramp(t,.35,1.043,1.206,1.951)
    off=smooth(t,1.898,3.597)
    p=V((.137-.031*tip,.131-.045*tip,.915-.051*tip+.014*sin(t*4.24)))
    return tr(mix(p,CRATE,off)+Z*(.132*sin(pi*off)),rz(-.145+.156*off)@ry(-.077*tip)@rx(.966*tip))


def fruit_pose(i):
    # Six fruit on two courses. Open three lanes across the lip. Start the
    # back row after the nearest fruit has left its place. The orange she
    # picks up exits last, with the shortest run.
    at=(1.344,.934,1.152,1.269,.846,1.008)[i]
    x,y=((-.118,.069),(-.008,-.087),(.002,.082),(.123,.059),
         (-.127,-.073),(.11,-.082))[i]
    origin=V((x,y,.289+.004*sin(i*1.74)))
    side=(-.101,-.019,.032,.152,-.154,.126)[i]
    lip=V((side,-sqrt(.268**2-side**2),.277+.002*sin(i*4.71)))
    window=(.48,.29,.388,.461,.268,.304)[i]
    roll=(lip-origin).length*.44/RAD
    kick=min(10.7,2.*roll/window)
    def local(t):
        u=clamp((t-at+window)/window)
        q=u*u
        p=mix(origin,lip,q)
        p.z+=.009*sin(q*pi)
        return p,rx(roll*q)
    first=basket_pose(at)@lip
    duration=(1.498,1.903,2.136,2.314,2.462,2.734)[i]
    way=FRUITS[i]-first
    way.z=0
    axis=Z.cross(way).normalized()
    vz0=(-.739,-.647,-1.163,-1.219,-1.084,-1.371)[i]
    ground=(vz0+sqrt(vz0*vz0+19.62*(first.z-RAD)))/9.81
    # Constant velocity in the air. A tangential impulse transfers part
    # of this motion to spin on contact. Rolling friction brings each
    # fruit to its own mark. Successive bounces dissipate normal speed.
    friction=.763
    speed=1./(ground+friction*(duration-ground)*.5)
    def pos(t):
        u=t-at
        if u<0:
            p,r=local(t)
            return basket_pose(t)@tr(p,r)
        elapsed=min(u,ground)
        s=clamp((u-ground)/(duration-ground))
        after=s*(2.-s)*(1.-ground*speed)
        p=first+way*(elapsed*speed+after)
        spin=Matrix.Rotation(after*way.length/RAD,3,axis)
        orient=spin@basket_pose(at).to_3x3()@rx(roll+kick*elapsed)
        vz=vz0
        h=first.z-RAD
        for j in range(6):
            when=(vz+sqrt(vz*vz+19.62*h))/9.81
            if u<=when:
                h=max(0.,h+vz*u-4.905*u*u)
                break
            u-=when
            h=0.
            vz=.36*(9.81*when-vz)
        p.z=RAD+h
        return tr(p,orient)
    return pos



def produce(recovery=False):
    g=Mesh()
    bazaar.chest(g,(CRATE.x,CRATE.y,.0),.616,.541,CRATE.z-.011)
    g.out('果箱  ·  back to the stall')
    g=Mesh()
    bazaar.basket(g,(0,0,0),.247,.215)
    g.ball(V((0.,0.,.107)),(.179,.18,.091),ORANGE,20,10)
    for i in range(10):
        a=tau*i/10
        tangerine(g,V((.162*cos(a),.162*sin(a),.157+.013*cos(a*3))),.0485,i%2)
    for i in range(5):
        a=tau*i/5
        tangerine(g,V((.083*cos(a),.083*sin(a),.192)),.047,False)
    basket=g.out('竹篮  ·  woven basket')
    follow(basket,lambda t:basket_pose(4. if recovery else t))
    for i,stop in enumerate(FRUITS):
        if recovery and i==0:continue
        g=Mesh();tangerine(g,leaf=i%3==0)
        orange=g.out('橘子  ·  '+str(i+1))

        fall=fruit_pose(i)
        if recovery:world(orange,fall(4.))
        else:follow(orange,fall)
    return basket


def hands_basket(t):
    m=VEND.inverted()@basket_pose(t)
    return {s:hold(m@V((s*.231,.001,.174)),m.to_3x3()@Z) for s in (-1,1)}


def one_hand(t,bend=0,high=0):
    return tr(( .312+.017*bend,.287+.047*bend,.936-.389*bend+.094*high),
              rz(-.346+.061*sin(t*2.71))@ry(.332-.446*bend))


def spill():
    light('breeze',sun=(-6,-9,13.),mirror=False,fill=1.054)
    market(False,False)
    produce()
    def grocer(t):
        v=ramp(t,.275,.986,1.48,1.921)
        return state(t,turn=-.176+.798*smooth(t,2.,3.617),height=.831-.069*v-.07*smooth(t,2.717,3.461),
          lean=.17+.12*v+.348*smooth(t,2.573,3.589),yaw=-.328+.237*v,pitch=.396+.252*v,
          hands=hands_basket(t),feet={s:(.09*s,.173*s,.0,.0) for s in (-1,1)})
    actor('vendor',SHOPKEEPER,-1.871,grocer,blink=[1.021],step=2)
    def remaining(t):return travel(1.017,.872,4.,1.743)(D-t)
    def base(t):return tr(CH-X*remaining(t)-Y*.066*sin(pi*t/D),TH*smooth(t,2.373,3.587),ac.CHILD)
    def wheel(t):
        walk=smooth(D-t,1.018,1.885)
        q=-remaining(t)*tau/(ac.CHILD*1.572)
        p=V((.291+.175*cos(q),.255,.923+.122*cos(q)))
        return tr(mix(one_hand(t).translation,p,walk),rz(-.34+.075*cos(q)*walk)@ry(.331))
    def child(t):
        act=smooth(D-t,1.017,1.889)
        h={1:ac.grip(wheel(t))[1]}
        result=ac.stepping(t,-remaining(t)/ac.CHILD,weight=act,pitch=-.48+1.117*smooth(t,1.633,2.585),
                     yaw=.113,turn=.087,hands=h)
        return result
    childactor=actor('girl',base(0).translation,0,child,moveby=base,feeling=number(-.625,-.207),blink=[2.674],step=1)
    ac.reel(childactor,wheel,lambda t:-remaining(t))
    eye=path((0,-.936,-2.322,1.206),(.919,-.814,-1.757,.861),
        (1.793,-.647,-1.938,.215),(3.,-.173,-1.649,.189),(4.02,.214,-1.321,.234))
    aim=path((0,.073,.009,1.142),(.964,-.029,-.082,.854),(1.83,-.107,-.161,.331),
             (2.973,-.224,-.187,.161),(4.02,STOP.x-.09,STOP.y,.114))
    camera(eye,aim,number(43.9,51.9),6.,focus=aim,roll=lambda t:.033*sin(t*2.482))


def cup(centre,home,grip,opened,pitch,radius,angle=.33):
    # The palm normal rotates from above the orange to below as the child
    # stands up. On transfer the grocer closes on the other hemisphere.
    n=V((-cos(pitch),0.,sin(pitch)))
    x=V((sin(pitch)*sin(angle),-cos(angle),cos(pitch)*sin(angle)))
    if radius>.06:
        rot=rz(.377)
        n,x=rot@n,rot@x
    to=centre+n*(radius+.020+opened*.019)
    return mix(home,to,grip),'cup',(n,x,radius,opened)


def choice():
    import drape
    drape.install()
    light('breeze',sun=(-6,-9,13.),mirror=False,fill=1.054)
    market(False,False)
    produce(True)
    def bending(t):return ramp(t,0,.883,1.211,2.648)
    def exchange(t):
        receive=smooth(t,2.767,3.646)
        lift=smooth(t,1.163,2.436)
        p=mix(STOP,OFFER,lift)+V((-.046,.041,.034))*sin(pi*lift)
        return mix(p,V((.125,.276,1.036)),receive)+Z*.092*sin(pi*receive)
    g=Mesh();tangerine(g)
    prop=g.out('拾起  ·  one orange')
    landed=fruit_pose(0)(4.).to_3x3()
    follow(prop,lambda t:tr(exchange(t),ry(-.682*smooth(t,1.19,2.335))@rx(-.464*smooth(t,1.096,2.19)+.864*smooth(t,2.836,3.628))@landed))
    def wheel(t):return one_hand(t,bending(t),smooth(t,2.881,4.986))
    def child(t):
        b=bending(t);reach=ramp(t,.016,.845,2.753,3.635)
        placed=smooth(t,.982,2.518)
        p=B0.inverted()@exchange(t)
        opened=1.-ramp(t,.62,.995,2.524,2.919)
        take=cup(p,V((.156,-.291,.748)),reach,opened,.973-1.735*smooth(t,1.143,2.198),RAD/ac.CHILD,.493)
        h={1:ac.grip(wheel(t))[1],-1:take}
        lift=smooth(t,1.23,2.334)
        return state(t,height=.818-.383*b,dx=.088*placed+.026*b,
                     lean=.078+.977*b+.281*ramp(t,1.669,2.298,2.857,3.663),turn=-.093,
                     pitch=.537-.335*b-.814*lift-.327*smooth(t,3.75,4.584),yaw=.029-.577*smooth(t,3.67,4.899),
                     hands=h,elbows={-1:(-.03,-1.,-.3),1:(-.473,1.,-.016)})
    girl=actor('girl',CH,TH,child,feeling=channel((0,-.13),(2.412,.72),(3.451,.39),(4.871,.85)),blink=[1.748,3.839],step=1)
    ac.reel(girl,wheel)
    def grocer(t):
        bend=ramp(t,.832,2.25,2.935,3.977)
        wave=smooth(t,3.082,4.065)
        low=1.-smooth(t,.02,1.255)
        receive=smooth(t,1.845,2.53)
        right=VEND.inverted()@exchange(t)
        ready=mix(hands_basket(4.)[-1][0],V((.345,-.281,1.008)),smooth(t,.0,1.065))
        left=mix(V((.354,.385,.947)),V((-.097,.691,1.377)),wave)
        take=cup(right,ready,receive,1.-smooth(t,2.094,2.505),.738-.63*smooth(t,2.764,3.634),RAD,-.243)
        hands={-1:take,
               1:point(mix(left,hands_basket(4.)[1][0],low),mix(V((.565,.379,-.581)),V((-.218,.967,.16)),wave))}
        return state(t,lean=.171+.298*bend+.28*low,height=.822-.12*bend-.066*low,
          yaw=-.584+1.351*wave,pitch=.423+.13*bend-.79*wave,
          turn=.587*low-.374*bend+.619*wave,hands=hands,
          feet={s:(.09*s,.173*s,.0,.0) for s in (-1,1)})
    actor('vendor',SHOPKEEPER,-1.871,grocer,blink=[1.52,3.05],feeling=number(-.414,.763),step=1)
    eye=path((0,.417,-.914,.261),(1.119,.732,-.966,.248),
        (2.458,.751,-1.644,1.054),(3.92,.685,-2.819,1.236),(5,.619,-3.125,1.19))
    aim=path((0,STOP.x-.061,STOP.y,.094),(1.153,STOP.x-.057,STOP.y,.133),
          (2.445,-.134,-.063,.896),(3.337,-.128,.111,1.05),(4.52,.017,.133,1.169),(5,.216,.177,1.211))
    camera(eye,aim,number(49.8,43.),5.57,focus=aim)

