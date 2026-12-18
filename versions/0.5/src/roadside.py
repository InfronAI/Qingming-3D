"""Left of Rainbow Bridge. The camera continues along the busy bank.
The shop has a striped flag and a narrow cailou. A turn from the upper
gallery returns us to the last visible bend of water, then to the road."""
from direction import *
from paint import *
import milieu as env, spring, town, fleet, banks, bazaar, country
import travellers as trv, trades, roadgear, wharf
from players import human, state, hand, hold, stepping, point
from kinetic import bob

ALONG={'landing':-6,'barrow':0,'inn':5,'balcony':11}
EDGE_Y=-5.662
BR=18.41
HOUSE=-6.281
WET=-20.64

def inside_curve(bridge=True):
    env.sea(-49,44,-36,-4,.273,9.472,.851)
    env.bank(EDGE_Y,1,H)
    env.bank(-35.498,-1,H)
    env.street(-57,63,-41.414,H,-1,False,False)
    env.street(-62,63,-51.284,H,-1,False,False,deep=True)
    env.brushline(-67,-55.412,H,27,4.877,-1)
    if bridge:
        env.bridge(BR,WET,n=21)
    r=Random(1169)
    for i,x in enumerate((-48,-39,-29.,-16.2,-3.,8.,26.,39.,49.)):
        if i%2==0:env.tree((x,-37.51,H),1.21,i+1)
        else:country.pollard(x,-37.135,i=51+i,sc=1.319,angle=i*1.583,wind=False)
    for i,(x,y,k,l,b,a) in enumerate((
        (-9.841,-8.182,'grain',11.231,2.929,1.462),(8.46,-8.613,'mat',7.128,2.441,1.814),
        (-34.861,-10.987,'cabin',13.141,3.459,1.187),(4.312,-32.546,'cabin',13.277,3.378,1.485),
        (-17.566,-32.003,'grain',9.549,2.882,1.561),(-30.67,-30.834,'mat',13.86,3.367,1.461))):
        o=fleet.build_hull(l,b,k,i).out("河湾泊船")
        bob(o,(x,y,0),a,i+.17*ALONG.get(NAME,0),1.057)
        env.extra((.078,l*.381,b*.245*1.13),1.846,.913,6151+i,True,i%2==1,o)
    env.ferry(4.623-ALONG.get(NAME,0)*.873,-17.17,.873,-1,1.56)
    o=env.freighter(lambda t:tr((7.48-.841*(t+ALONG.get(NAME,0)),-26.01,.024*sin(t*2.1)),
                              rf(.005*cos(t*1.26),.012*sin(t*1.022),pi/2-.068)),lowered=True)
    
def gallery():
    z=trades.porch(-15.824,8.598)
    section("26  看客  ·  At the rail")
    def posture(t):
        lean=smooth(t,.739,2.543)
        return state(t,lean=.176+.237*lean,yaw=-.438+.739*smooth(t,.486,2.688),height=.816-.039*lean,
                 pitch=.094+.257*lean,hands={s:hold((.452,s*.241,.896),(0,1,0)) for s in (-1,1)})
    human(6448,(-15.776,6.966,z),-pi/2,name="倚槛",dye=DYE[13],hat='cap',beard=2,
          role='robe',pose=posture,frames=every(2 if NAME=='balcony' else 5),fine=NAME=='balcony')
    env.extra((-18.485,7.316,z),-1.377,.952,6424,True)
    return z
    
def market():
    t=ALONG[NAME]
    light('day',fog=128.,start=8.,fill=1.038)
    if NAME in ('landing','balcony'):
        inside_curve()
    else:
        env.bank(EDGE_Y,1,H)
        env.sea(-28,28,-15,-4,.287,10.86,.74)
    section('14  桥市   ·   Turning inland')
    trades.block(-59.,58.,7.8,1,gap=[(-20.013,-1.473)],near=True)
    town.building(HOUSE,10.488,0,4.227,3.22,3,2,3,2)
    trades.entrance(HOUSE,4.82)
    z=gallery()
    for j,x in enumerate((-26.234,-20.431,3.187,12.044,24.68,31.617)):
        if j in (2,3):env.will(x,5.233,H,1.053,j,j+.2,.649)
        else:country.elm(x,6.761,i=76+j,sc=1.263,weight=.56)
    # Two uneven rows with the openings used by the pushers on both sides.
    for j,x in enumerate((-18.43,-14.471,-11.551,-.784,5.667,9.33,14.122,18.961,23.241,26.913)):
        trades.stand(x,4.612,(5,2,7,1,4,2,6,4,1,0)[j],j+11,j in (1,3,5,6,8,9),buyer=j%3!=2)
    for j,x in enumerate((-20.,-16.516,-13.099,10.364,13.58,23.245,28.172)):
        trades.stand(x,-3.817,(1,0,6,4,0,5,7)[j],j+23,j in (0,2,3,4,6),True)
    for j,(x,y,k) in enumerate(((-9.603,4.37,0),(-3.36,4.04,2),(-1.811,-4.861,1),(7.682,-4.259,0),(21.91,4.86,4))):
        banks.goods(x,y,.27*sin(j),k)
    # Sunken axles and the yoke line make the barrow read against the stalls.
    # We travel towards town, against the two carts heading out.
    roadgear.barrow((2.79+t*.913,.384,H),0,.913,6178,t,NAME in ('barrow','landing'),animal=1)
    roadgear.barrow((-8.45+t*.913,.293,H),0,.913,6182,t,NAME=='inn',animal=2)
    trades.crowd(-32,37,[(1.674,1),(-1.114,-1),(2.776,-1),(-2.071,1)],6340,
                 t0=t,spacing=4.83,load=True,omit=(6454,6667,6668,6669))
    env.extra((-5.281,4.038,H),-2.887,.953,6221,True)
    env.extra((-6.297,4.12,H),-.413,.915,6223,True)
    # Riders moving in the opposing stream keep to the far edge.
    env.extra((-9.057,3.53,H),-1.029,.945,6229)
    if NAME=='landing':
        trv.porter(6141,(12.387,-1.828,H),pi,.95,0,0,True)
    return z

def landing():
    market()
    camera(path((0,4.832,-17.69,11.388),(2.761,4.41,-13.527,8.414),(6,4.329,-9.028,5.389)),
        line((16.631,-4.797,4.572),(9.89,.094,3.029)),number(34.3,41.1),6.6)

def barrow():
    market()
    camera(line((4.822,-6.422,H+1.874),(7.337,-5.838,H+.966),.188),
        lambda t:(3.69+.913*t-.279*pan(t),.384,H+.853-.11*sin(pan(t)*pi)),number(35.4,32.1),4.97)
    
def inn():
    market()
    camera(path((0,.359,-8.917,4.378),(3.047,-2.576,-10.232,6.611),(6,-6.622,-9.463,8.188)),
           line((-4.67,4.724,4.419),(-6.49,4.989,5.739)),number(39.5,32.1),7.7)

def balcony():
    z=market()
    eye=path((0,-18.279,5.258,z+1.468),(1.49,-17.213,5.639,z+1.719),
                   (3.4,-16.634,4.93,z+2.817),(5,-15.28,1.719,z+4.634))
    def aim(t):
        u=smooth(t,1.107,4.367)
        target=V((-15.535,6.757,z+1.231))-eye(t)
        a=mix(atan2(target.y,target.x),-1.101,u)
        b=mix(atan2(-target.z,hypot(target.x,target.y)),.288,u)+.472*sin(pi*u)
        return eye(t)+V((cos(a)*cos(b),sin(a)*cos(b),-sin(b)))
    camera(eye,aim,number(39,31.2),5.65,focus=lambda t:mix((eye(t)-V((-15.776,6.816,z+1.132))).length,23.,smooth(t,1.7,4.531)))


def quay_curve(x):
    # A cylindrical turn flattened out straight at the end of the quay.
    return (.0132*x*x if x<0 else .0029*x*x) if x>-40 else 21.12-(x+40)*1.056

def curve_dir(x):
    return atan(.0264*max(-40,x) if x<0 else .0058*x)

def crescent():
    section("15  河湾  ·   Curved quay")
    env.sea(-44,34,-32,18,.237,18.94,.837)
    g=Mesh()
    xs=points(-80,60,267)
    r=Random(1837)
    def p(x,y,z):return V((x,quay_curve(x)+y,z))
    g.shell([[p(x,-.081,H),(x,101,H)] for x in xs],env.GRAIN)
    g.shell([[p(x,0,-.332),p(x,0,H-.003)] for x in xs],env.DRIFT,True)
    for j in range(4):
        for i in range(-54,46):
            x=(i+.5*(j%2))*1.283
            a=p(x,-.041,.432*j+.243)
            b=p(x+1.269,-.041,.432*j+.243)
            g.beam(a,b,.314,r.choice(STONE),.422)
    for i in range(-22,19):
        x=2.1*i
        center=p(x,-.468,H-.327)
        g.tube(center-Z*1.776,center,.137,POST[(i+1)%4],.109,n=10)
        for j in (.063,.102,.148):g.hoop(center-Z*j,Z,.115,.021,HEMP,13)
        for j in range(r.randrange(14,25)):
            q=center+V((r.uniform(-.52,.56),r.uniform(-.07,.227),-1.514))
            g.ball(q,(.178,.193,.208),r.choice(STONE),8,4)
        if i%4==1:country.weeds(g,center-Z*1.416,r,.401,.882,True,43)
    g.out("河砌与缆柱")
    env.bank(-39.449,-1,H)
    env.street(-82,43,-44.26,H,-1,False,False)
    for j,x in enumerate((-53.,-44.,-37.,-29.81,-22.01,-13.04,-4.643,4.621,14.033,23.112,33.7)):
        a=curve_dir(x)
        w=3.159 if j<4 else 3.512 if j<7 else 3.817
        if j!=4:
            town.building(x,quay_curve(x)+11.819, a,w,3.04,3,1+(j%4==3),j%7,1)
        if j in (2,3,5,6,9):
            y=quay_curve(x)+.031
            if j==6:env.will(x+1.327,y+2.562,H,1.082,3,-.78,.746)
            else:country.pollard(x,y+2.934,i=33+j,sc=1.487,angle=j)
        if j in (3,4,5,7,8):
            trades.stand(x-.073,quay_curve(x)+6.818,1+(j%6),j+31,j in (3,7))
    trades.block(-72.,19.,30,1,near=False)
    trades.block(-74.,-26.,47,1,near=False)
    for j in range(27):
        x=r.uniform(-56,28)
        env.tree((x,quay_curve(x)+r.uniform(15.36,22.44),H),r.uniform(1.,2.1),39+j)
    for j,x in enumerate((-31.,-27.,-22.128,-7.14,.76,5.181,12.27)):
        banks.goods(x,quay_curve(x)+1.267,curve_dir(x),j%5)
    for j,(x,d) in enumerate([(x,d) for d in [1,-1] for x in points(-36,24,12)]):
        v=r.uniform(.768,1.031)
        def loc(t):
            u=x+v*d*t*cos(curve_dir(x))
            a=curve_dir(u)
            return tr((u,quay_curve(u)+(3.639 if d==1 else 4.934),H),a+(pi if d<0 else 0))
        if j%3==0:
            trv.porter(6507+j,None,None,v,3.,j%3,False,.952,travel=loc)
        else:
            o=env.walker((x,0,0),0,v,6610+j,.945)
            o.animation_data_clear()
            follow(o,loc,every(3))
    for j,(x,y) in enumerate(((-18.539,2.171),(-20.129,2.053),(-24.211,1.148),(-10.5,.92),(-.328,1.94))):
        env.extra((x,quay_curve(x)+y,H),-1.01-.949*(j%2),.958,6500+j,j%2==1,j%4==0)

def craft_on_bend():
    for j,(x,k,l,b,a,depth) in enumerate((
        (12.457,'mat',10.129,2.721,1.492,2.914),(.341,'cabin',12.17,3.263,1.717,3.189),
        (-9.72,'mat',6.92,2.418,-1.999,2.933),(-18.981,'grain',10.678,2.877,1.276,3.877),
        (-28.27,'cabin',10.298,3.079,-2.241,3.763),(-35.83,'skiff',5.621,1.764,1.09,3.382),
        (-9.763,'grain',11.081,2.71,-1.984,7.106),(-27.916,'mat',9.778,2.419,.807,8.725),
        (-2.43,'skiff',5.482,1.684,.366,8.517),(-45.31,'grain',10.817,2.632,-2.184,6.362))):
        p=V((x,quay_curve(x)-depth,0))
        h=fleet.build_hull(l,b,k,j).out("湾泊 · "+fleet.NAMES[k])
        bob(h,p,a,3.15+j,.841)
        if j in (1,3,5,6):
            env.extra((.037,l*.386,b*.245*1.13),-1.651,.934,6620+j,j%2==0,True,h)
        if j in (6,7,8):continue
        for d in (-1,1):
            u=round((x-sin(a)*d*l*.537)/2.1)*2.1
            end=V((u,quay_curve(u)-.468,H-.454))
            def moor(t):
                w=tau*t/7.5+3.15+j
                c=p+V((.028*sin(w),.053*cos(w),.025*sin(2*w-.4)))*.841
                m=rf(.007*cos(2*w)*.841,.013*sin(w+.6)*.841,a+.004*sin(w))
                st=c+m@V((0,d*l*.4465,b*.346))
                toe=c+m@V((copysign1(a)*b*.271,d*l*.411,b*.38))
                return [st]+sag(toe,end,.119+.022*sin(w),12)
            moving_cord("系泊",None,every(4),moor,.024,LINE,n=7)
    env.ferry(-19.331,-13.47,1.193,1,1.62)

def copysign1(a):return 1 if sin(a)>=0 else -1

def bend():
    light('day',fog=112.,start=6.,fill=1.045)
    crescent()
    craft_on_bend()
    camera(path((0,5.011,-20.626,5.196),(3.,-.199,-18.344,8.254),(6,-5.219,-13.862,10.445)),
        path((0,-5.712,-5.381,1.479),(3,-12.126,-2.155,1.666),(6,-17.928,6.962,2.489)),
        number(34.2,38.7),6.9)


STREET_TIME={'canopy':-5.,'cartroad':0.,'crossroad':7.,'screen':13.,'footbridge':19.}
def benches():
    # Street dining under projecting roof. The diner on the back bench
    # reaches for his bowl, lifts it and replaces it on the table plank.
    section('42  屋檐  ·  At a table')
    g=Mesh()
    for j,x in enumerate((-13.273,-10.884,-8.492)):
        wharf.tea_table(g,x,5.963,served=j!=1)
    for x in (-14.57,-9.643,-7.412):
        g.tube((x,4.782,H),(x,4.782,H+3.392),.095,POST[2],.08,12)
        g.tube((x,4.11,H+2.985),(x,8.642,H+3.783),.096,POST[1],n=12)
        g.beam((x,4.782,H+2.408),(x,5.572,H+3.233),.103,FLAX[3])
        g.tube((x,4.782,H),(x,4.782,H+.218),.143,STONE[1],.109,10)
        for d in (-1,1):g.beam((x,4.782,H+2.438),(x+d*.657,4.782,H+3.011),.093,POST[2])
    for y in (4.404,4.798,6.713,8.113):
        g.box((-11.057,y,H+3.047+.192*(y-4.782)),(8.023,.136,.166),HEART)
    def pitch(y):return H+3.122+.192*(y-4.233)
    g.slab((-11.04,4.222,pitch(4.222)),(-11.04,8.689,pitch(8.689)),8.427,.109,TILE[1])
    for j,x in enumerate(points(-15.007,-6.893,49)):
        g.tube((x,4.121,pitch(4.121)+.088),(x,8.633,pitch(8.633)+.071),.073,town.GREY,n=8)
        g.tube((x,4.076,pitch(4.121)+.088),(x,4.122,pitch(4.121)+.088),.082,TILE[2],n=10)
    g.cord([(-14.612,4.751,H+2.874),(-12.923,4.752,H+2.662),(-9.718,4.751,H+2.871)],.014,LINE)
    for i in range(8):
        p=V((-14.412+.587*i,4.746,H+2.828-.134*sin(pi*i/8)))
        g.shell([[p+V((u,.016*sin(14*u),-.355*d-.096*sin(5.612*u))) for u in points(0,.543,9)]
                 for d in (0,1)],DYE[2] if i%2 else DYE[11],True)
    x,y=-10.884,5.963
    town.crock(g,(x+.287,y+.018,H+.837),.132,.315,town.VATS[0],n=24)
    bazaar.bowl(g,(x+.029,y-.133,H+.838),.144,.063,town.LINEN,n=22)
    for i in range(7):
        g.ball((x+.033+.069*cos(i),y-.136+.066*sin(i),H+.901+.019*cos(i*3.11)),
               (.04,.053,.038),DYE[7],12,6)
    for k in (-1,1):
        g.tube((x-.33+k*.009,y+.057,H+.849),(x-.214+k*.021,y-.264,H+.852),.009,BAMBOO,.004,9)
    g.out('檐下三桌',bevel=.0031)
    seat=V((x,y+.733,H))
    def lift(t):
        u=smooth(t,.787,2.26)-smooth(t,2.933,4.59)
        tip=ry(twist(t))@V((-.076,0,.063))
        lip=V((.139,-.016,1.161+.007*cos(2.4*t))) 
        return mix(V((.481,-.188,.837)),lip-tip,u)+Z*.016*sin(pi*u)
    def twist(t):return -.364*(smooth(t,2.125,2.652)-smooth(t,2.814,3.391))
    def dine(t):
        a=t+5+STREET_TIME[NAME]
        sip=ramp(a,.633,2.196,3.213,4.412)
        look=smooth(a,4.062,5.287)
        head=.296-.351*sip-.168*look
        invite=ramp(a,3.219,3.801,4.293,5.112)
        tease=ramp(a,3.837,4.343,4.579,5.116)
        reply=mix(V((.417,.236,.922)),V((.199,.528,1.091+.123*tease)),invite)
        return state(t,pitch=head,yaw=-.183+.727*look,lean=.199-.145*sip-.141*look,height=.546,turn=.249*invite,
           feet={s:(.296+.054*s,.221*s,0,.0,0,s*.182) for s in (-1,1)},
           hands={-1:hold(lift(a)+ry(twist(a))@V((.008,-.063,.038)),ry(twist(a))@Z),
                    1:hand(reply)})
    close=NAME=='canopy'
    ob=human(6745,seat,-pi/2,name='桌边饮茶',hat='hair',role='street',dye=DYE[12],beard=1,
             pose=dine,frames=every(1 if close else 6),fine=close)
    g=Mesh()
    bazaar.bowl(g,ORIGIN,.077,.063,town.JADE,n=26)
    cup=g.out('青盏',parent=ob)
    follow(cup,lambda t:tr(lift(t+5+STREET_TIME[NAME]),ry(twist(t+5+STREET_TIME[NAME]))),every(1 if close else 4))
    def surface(t):
        # Height measured in the room. Bound the nearly horizontal
        # meniscus by the tapered inside wall, even while the bowl tips.
        t+=5+STREET_TIME[NAME]
        u=twist(t)
        centre=.038-.004*smooth(t,2.38,3.152)
        g=Mesh()
        def patch(theta):
            sx=cos(theta)
            h=(centre+.0310*sin(u)*sx)/(cos(u)-.799*sin(u)*sx)
            r=.0310+.799*h
            return V((r*sx,r*sin(theta),h))
        edge=[patch(a) for a in points(0,tau,28)[:-1]]
        g.rings([[p-.004*Z for p in edge],edge],town.VATS[0])
        return g
    shape_sequence("盏中茶水",cup,every(2),surface)
    for j,u in enumerate((-13.273,-8.492)):
        def listen(t):
            a=t+5+STREET_TIME[NAME]
            gesture=ramp(a,-.167,.496,1.451,2.441) if j==1 else 0.
            wait=ramp(a,.871,1.303,1.881,2.253) if j==1 else 0.
            cheer=ramp(a,3.691,4.34,4.761,5.514) if j==1 else 0.
            q=mix(V((.378,-.192,.94+.027*cos(t*2.7))),V((.271,-.572,1.151-.079*wait)),gesture)
            q=mix(q,V((.292,-.124,1.151)),cheer)
            return state(t,height=.555,pitch=.157+.107*cos(t*1.681+j),yaw=.346*sin(t*.81+j*3),
                turn=-.298*gesture+.111*cheer,lean=.165+.043*cos(t*.972)-.183*cheer,
                feet={d:(.31,d*.203,0,0) for d in (-1,1)},
                hands={1:hand((.401,.193,.913)),-1:point(q,(.225,-1.,-.122-.256*wait)) if j==1 else hand(q)})
        human(6746+j,(u+.04,6.684,H),-pi/2,name="同席",hat='cap' if j else 'scarf',role="street",
              dye=DYE[j+1],pose=listen,frames=every(3 if close else 7),fine=close)
    env.extra((-7.862,5.204,H),2.377,.992,6751,True,False,None,close)
    env.extra((-6.44,5.387,H),-2.62,.943,6753,True)

def join_ground(water):
    g=Mesh()
    g.box((0,34.801,H-1.721),(211,85.602,3.44),env.GRAIN)
    if not water:g.box((0,-34.64,H-1.723),(213,54.1,3.44),env.GRAIN)
    else:
        for d in (-1,1):
            g.box((d*54.87,-47.603,H-1.73),(100.12,79.214,3.46),env.GRAIN)
        for j in range(4):
            for i,x in enumerate(points(-4.4,4.4,8)):
                g.box((x-.131*(j%2),-8.058,H-.421*j-.225),(1.073,.376,.414),STONE[i%5])
            for d in (-1,1):
                for i in range(28):
                    g.box((d*4.929,-8.449-1.139*i-.235*(j%2),H-.448*j-.225),(.426,1.107,.436),STONE[(j+i)%5])
    g.out('岔路口 · 路基')
    
def east_rows(time,wide):
    # Opening on the north side is a real lane, with four houses drawn
    # in depth on each side, then the roofs of another row running across.
    section("15  路旁   ·   A lane")
    env.street(-53,53,8.251,H,1,True,False,gap=((-16.178,-6.155),(-4.99,4.95)))
    env.street(-61,56,18.94,H,1,False,False,gap=((-7.351,7.351),))
    env.street(-68,69,44.167,H,1,False,False)
    town.building(-10.971,11.634,0,4.934,3.623,3,1,1,2)
    for d in (-1,1):
        for j in range(4):
            town.building(d*8.472,11.547+j*8.784,pi/2*d+pi,3.771,3.618,3,1+j%2,3+j,1 if j<2 else 0)
    env.brushline(-67,28.269,H,14,4.271,1)
    env.brushline(13.9,28.947,H,14,4.275,1)
    for j,x in enumerate((-39.89,-28.491,-21.901,-14.993,-5.81,5.062,11.17,21.517,33.11)):
        if j in (3,4,6):country.elm(x,4.841,H,58+j,1.376,True,.468)
        else:country.pollard(x,6.693,H,42+j,1.424,.914+j,False)
        if j%2==0:env.tree((x+2.727,15.694,H),1.529,j+5)
    benches()
    for j,x in enumerate((-29.2,-24.671,-19.228,-16.819,7.908,14.098,17.181,22.965,29.686)):
        trades.stand(x,5.912,(j+1)%7,44+j,j%3==1,buyer=j%3==0)
    if wide:
        for i,(x,y) in enumerate(((-10.602,-7.141),(-15.813,-7.124),(8.118,-7.371),(18.491,-6.09))):
            country.pollard(x,y,H,57+i,1.331,.211+i,False)
        env.street(-53,-9,-16.512,H,-1,False,False)
        env.street(10,50,-16.511,H,-1,False,False)
        env.brushline(-49.,-29.874,H,21,4.262,-1)
        for j,x in enumerate((-18.728,-15.571,11.213,14.768,21.829)):
            trades.stand(x,-5.817,j%6,56+j,j%2==0,True)
    for i in range(13):
        d=1 if i%2==1 else -1
        y=8.517+(i//2)*4.49
        env.walker((d*1.357+sin(i*2.43),y,H),pi/2*d,.752+.212*cos(i),6720+i,.947,carrying=i%3==1)
    for j,(x,y) in enumerate(((3.319,5.917),(2.278,6.299),(5.141,8.91),(-5.126,6.092),(-3.92,5.98))):
        env.extra((x,y,H),-.654+j*2.579,.986,6790+j,j%2==1,j%3==0)
    for j,x in enumerate((4.531,6.17,-3.962,-17.924,-25.374,19.127)):banks.goods(x,6.95 if j<3 else 4.472,.64+j,j%4)
    trades.crowd(-39,41,[(3.662,1)],6972,t0=time,spacing=4.372,load=True,omit=(6979,6980) if NAME=='canopy' else (6980,))
    trades.crowd(-28,39,[(4.596,-1)],7040,t0=time,spacing=5.741,load=False,omit=(7042,7043,7044,7045,7046))
    if time>=3:trades.crowd(-31,40,[(-4.412,1)],6920,t0=time-11,spacing=4.919,load=True)
    trv.porter(6843,(-16.967+(time+5)*.946,2.734,H),0,.946,time+5,1,NAME=='canopy',.978)
    trv.donkey(17,(27.52-time*.851,2.291,H),pi,height=.895,start=time,loaded=True)
    trv.drover(6767,(30.048-time*.851,2.344,H),pi,offset=time)

def wagons(time):
    p=V((-10.411,-4.627,H))
    yaw,v,k=.578,.789,-.0531
    route=roadgear.distance_route(p,yaw,v,k)
    start=route(time).translation
    radiant=yaw+v*time*k
    roadgear.wagon(7,start,radiant,v,k,time,True,NAME in ('cartroad','crossroad','screen'))
    if time>=6:
        # Opposing carter passes in the open lane.
        opposing=roadgear.distance_route((10.419,1.903,H),pi+.021,.704,-.007)
        roadgear.wagon(10,opposing(time-6).translation,pi+.021-.704*.007*(time-6),.704,-.007,time+2.08,False,NAME=='crossroad')

def corners(water=False,wide=True):
    time=STREET_TIME[NAME]
    join_ground(water)
    east_rows(time,wide)
    if time>=0:wagons(time)

def canopy():
    light('day',sun=(-14,-14,12.32),fog=113,fill=1.369,mirror=False)
    corners(False,False)
    camera(path((0,-13.683,1.297,3.671),(3.266,-11.731,2.757,3.211),(5,-10.806,2.848,3.103)),
           line((-10.809,5.999,H+1.146),(-10.712,6.364,H+1.119)),number(44.3,54.6),3.531)

def cartroad():
    light('day',sun=(-11.2,-8.6,12.83),fog=134,fill=1.061,mirror=False)
    corners(False,False)
    camera(path((0,1.522,-6.337,H+1.11),(3.17,-.477,-7.854,H+1.141),(7,-6.529,-9.088,H+1.721)),
           path((0,-4.496,-.969,H+1.19),(3.,-4.489,-1.314,H+1.144),(7,-3.162,-1.942,H+1.371)),
           number(52.731,31.3),5.41)

