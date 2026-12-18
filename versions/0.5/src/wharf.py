"""S01 x=28,300 to 21,900. A diagonal gangway, paired heaps of bundles,
a riverside table, rows of moorings and the towrope above them."""
from direction import *
from paint import *
from players import hand, hold, human, state, stepping, point
import country, travellers as trv
import fleet, junk, banks, spring, milieu as env, bazaar, town, stride, landing as dock
from kinetic import bob
from landing import START
from bazaar import bowl
from town import crock, VATS, JADE
import math

def tea_table(g,x,y,z=H,rot=0,served=False):
    def p(a,b,c):return V((x,y,z))+rz(rot)@V((a,b,c))
    for s in (-1,1):
        for j in (-1,1):
            g.box(p(s*.54,j*.346,.387),(.081,.08,.774),POST[0],(0,0,rot))
            g.box(p(s*.496,j*.732,.213),(.132,.205,.41),POST[3],(0,0,rot))
        g.box(p(s*.54,0,.218),(.058,.683,.054),TEAK[0],(0,0,rot))
        g.box(p(0,s*.345,.68),(1.137,.067,.156),FLAX[2],(0,0,rot))
        g.box(p(0,s*.732,.419),(1.344,.247,.064),FLAX[2],(0,0,rot))
        g.box(p(0,s*.732,.186),(1.071,.062,.041),FLAX[3],(0,0,rot))
    for j in range(4):
        g.box(p(0,(j-1.5)*.227,.803),(1.357,.224,.065),FLAX[j+1],(0,0,rot))
    if served:
        for s in (-1,1):bowl(g,p(.22,.261*s,.836),.111,.069,JADE,24)
        crock(g,p(-.355,.13,.836),.112,.321,VATS[1],False,18)
        bowl(g,p(-.219,-.157,.836),.159,.039,town.LINEN)
        for i in range(6):
            g.ball(p(-.213+.085*cos(i),-.157+.075*sin(i),.911),(.041,.05,.038),DYE[7],11,6)

def tea_shed():
    section('14  河棚    ·   Shelter')
    g=Mesh()
    for x in (-9.067,-6.19,-3.323):
        for y in (2.123,5.912):
            g.tube((x,y,H),(x,y,H+2.976),.079,BAMBOO,.061,n=10)
            for j in (2.466,2.896):
                junk.lash(g,V((x,y,H+j)),V((x,y,H+j+.086)),.085,WARP,3,.016)
            g.tube((x,y,H+2.323),(x+.41*(1 if x<-6 else -1),y,H+2.917),.047,FLAX[1],n=9)
        g.tube((x,1.681,H+2.793),(x,6.388,H+3.151),.066,TEAK[2],n=10)
    for y in (1.694,2.155,3.947,5.909,6.381):
        z=H+2.865+.076*(y-1.71)
        g.tube((-9.572,y,z),(-2.932,y,z),.064,FLAX[0],n=9)
    for i in range(16):
        def pos(t,u):
            return V((-9.51+(i+u)*.41,1.697+4.59*t,H+2.957+.342*t-.108*sin(2*pi*t)**2+.026*cos(u*tau)))
        g.shell([[pos(t,u) for t in points(0,1,21)] for u in points(0,1,5)],dock.CLOTH,True)
        g.cord([pos(t,0)+Z*.008 for t in points(0,1,27)],.014,HEMP)
        if i%2==0:g.shell([[pos(.0,u)-Z*v*(.19+.049*sin(u*pi)) for u in points(0,1,7)] for v in (0,1)],DYE[7])
    for i,(x,y) in enumerate(((-4.71,3.692),(-7.62,3.692),(-1.754,4.548))):
        tea_table(g,x,y,served=i!=1)
    for i in range(4):crock(g,(-9.969+i*.419,5.628,H),.178,.45,VATS[i],True)
    g.out('棚下桌凳',bevel=.003)
    # A server walks the open aisle. The tray and the two hands use
    # the same angular frame, including the end of the deceleration.
    start=-10.964
    def walk(t):return 3.178*smooth(t,16.453,21.79)
    def dish(t):return V((.449,0,1.055+.013*sin(walk(t)*tau*2)-.167*smooth(t,21.122,21.874)))
    def serve(t):
        t+=START
        u=walk(t)
        return stepping(t,u,running=False,span=1.073,weight=ramp(t,16.325,17.122,20.967,21.579),
            pitch=.143+.177*smooth(t,21.,21.912),reach=.227*smooth(t,21.122,21.874),
            hands={s:hold(dish(t)+Y*.228*s,X) for s in (-1,1)})
    server=human(4602,hat='scarf',name='棚下端盘',role='street',dye=DYE[9],
        pose=serve,frames=every(2 if NAME=='tables' else 6),fine=NAME=='tables')
    def course(t):
        t+=START
        return tr((start+walk(t),1.673+.748*smooth(t,20.182,21.91),H),1.317*smooth(t,20.291,21.72))
    follow(server,course,every(3))
    g=Mesh()
    g.lathe(ORIGIN,[(.219,-.031),(.252,-.019),(.254,.023),(.238,.022),(.229,.003)],CARMINE,32)
    for k in (-1,1):
        bowl(g,(k*.105,0,.004),.09,.061,town.JADE,24)
        g.tube((k*.105,0,.05),(k*.105,0,.055),.069,VATS[1],n=26)
    tray=g.out('漆盘与两只盏',parent=server)
    move(tray,lambda t:dish(t+START),3)
    env.extra((-4.321,4.993,H),-1.84,.983,4513,True,False,None,NAME=='tables')
    if NAME=='tables':
        def wave(t):
            call=ramp(t,2.475,3.142,3.572,4.261)
            mark=ramp(t,3.64,4.31,4.932,5.362)
            swing=sin(11.57*t+.175)
            p=mix(V((.278,.237,.964)),V((.281,.367+.107*swing,1.681+.032*cos(t*11.57))),call)
            p=mix(p,V((.584,.204,.981)),mark)
            d=mix(V((.277,.311*swing,1.)),V((1.,.031,-.553)),clamp(1.-call))
            return state(t,lean=.104+.216*mark,turn=-.199*call,pitch=.046,yaw=-.44,
                        hands={1:(p,'loose',d),-1:hand((.38,-.23,.968))})
        human(4522,(-7.523,5.121,H),-1.319,scale=.993,hat='bun',name='棚下茶客',fine=True,pose=wave,frames=every(2))
    else:env.extra((-7.523,5.121,H),-1.319,.993,4522,True)

WARP=dock.WARP
def port_street(wide=True):
    section("14  堤铺    ·   Bankside")
    env.bank(0,1,H)
    env.street(-42 if wide else -23,38 if wide else 24,9.2,H,1,True,False)
    env.street(-54,56,18.,H,1,False,False,deep=True)
    env.brushline(-42,24,H,n=22,dx=4.21)
    for j,(x,y) in enumerate(((-24.,3.2),(-12.341,2.59),(6.713,1.561),(13.182,2.612),(26.,3.69))):
        if j in (1,2):env.will(x,y,H,.992+.13*sin(j),j,1.146*j,.68)
        else:country.pollard(x,y,H,58+j,.937+.171*sin(j),j)
    for j,(x,y,k) in enumerate(((-12.46,4.92,2),(-14.376,1.47,3),(5.146,1.468,2),(7.421,3.158,4),
                (8.661,4.141,3),(-4.317,7.839,0),(3.716,8.031,1),(-15.41,4.27,1))):
        banks.goods(x,y,.186*sin(j*2.411),k)
    for i in range(15):
        sign=1 if i%2 else -1
        x=-20.191+3.13*i
        v=.861+.064*(i%3)
        y=7.026+.478*sign
        env.walker((x+sign*v*(START-1),y,H),pi*(sign<0),v,4571+i,.898+.039*(i%4),carrying=i in (4,7,11))
    for j,(x,y) in enumerate(((-10.34,4.35),(-11.14,4.677),(-.389,5.459),(.611,5.257),
                            (5.283,3.461),(4.81,4.25),(11.23,1.88),(14.329,3.973))):
        ang=(2.749,-.219,-.133,2.976,2.091,-1.327,-1.07,-2.32)[j]
        env.extra((x,y,H),ang,.937+.038*(j%3),4545+j,j%2,j%3==1)
    tea_shed()

def boats(wide=True):
    section('32  停舟   ·   Between landings')
    spec=[(-18.781,-2.447,12.565,3.211,'cabin',1.53),(7.526,-3.439,9.171,2.771,'grain',-1.346),
          (17.626,-2.81,9.71,2.911,'mat',1.543),(-34.676,-3.173,15.322,3.311,'grain',1.601)]
    if wide:spec += [(26.272,-2.549,6.57,2.156,'skiff',1.439),(-46.552,-3.71,7.916,2.181,'mat',-1.232)]
    for j,(x,y,l,b,k,a) in enumerate(spec):
        o=fleet.build_hull(l,b,k,0 if j==1 else j).out('泊船 · '+k)
        bob(o,(x,y,0),a,j*1.61+START*.87,.97)
        env.extra((.11,l*.38,b*.245*1.13),pi*.817,.897,4611+j,True,j%2==0,o)

def place(whole=True):
    light('breeze',sun=(-7,-8,9.67),fog=107.,start=7.,fill=1.472 if NAME in ("plank","tables") else 1.054)
    env.sea(-35,30,-23,1,.181,START,.81)
    port_street(whole)
    dock.boarding()
    dock.clerk()
    dock.unload()
    boats(whole)
    if NAME in ('plank','stack','rope','tally'):
        env.bank(-32.46,-1,H)
        for j,p in enumerate(((21.,-19.8),(-16.,-28.74),(5.19,-29.69),(23.,-29.559))):
            a=fleet.build_hull(10.272,2.891,('grain','cabin','mat','grain')[j],j).out('对岸泊舟')
            bob(a,(*p,0),1.66-.23*j-.91*(j==0),j)
        env.ferry(18.772-.912*START,-13.32,.912,-1,1.163+START*2.46)
        # Bend of the waterway masks the ends of both banks.
        for sign in (-1,1):
            g=Mesh()
            g.box((sign*63.,-17,-.732),(31.,46.,4.),env.GRAIN,(0,0,.147*sign))
            g.out('河口沙洲')
            for k in range(8):
                env.tree((sign*(53.12+1.84*cos(k)),3.-k*5.12,1.268),1.19,k+9)
                town.building(sign*59.,5.-k*6.185,-pi/2*sign,2.984,3.02,3,1+(k%4==1),k,0).location.z=1.21
        env.street(-51,54,-39,H,-1,False,False)
        env.brushline(-50,-44,H,27,4.1)
        for j,x in enumerate((-28.,-14.,4.3,14.,26.)):
            env.tree((x,-34.13,H),1.317,j)

def inlet():
    place()
    env.ferry(-4.217,-10.048,1.051,-1,.522)
    env.frond((15.322,-14.518,11.487),2.639,3.399,15)
    env.frond((11.207,-15.113,10.698),1.764,3.98,19,-1)
    camera(path((0,16.853,-17.551,10.87),(3.7,10.772,-19.711,9.139),(7,4.333,-18.082,7.212)),
           line((-.186,1.322,2.366),(-1.776,-1.533,1.988)),number(30,33),7.)

def rope():
    place(False)
    def aim(t):
        return mix(V((2.489,-.322,H+.267)),dock.bob(t+START)@V((-.568,5.471,1.958)),smooth(t,.913,4.736))
    camera(line((4.542,-1.72,2.791),(3.988,-2.437,3.658)),aim,number(57,36),5.1)

def plank():
    place()
    def aim(t):
        p=dock.body(t).translation
        return p+V((.046,.051,1.031-.193*pan(t)))
    camera(line((-4.291,-2.179,2.351),(-4.311,-1.318,2.671)),aim,number(36,34),5.1)
    
def stack():
    place(False)
    def aim(t):
        return dock.body(START+t).translation+V((.215,.216,1.017-.307*ramp(t,.91,3.137,3.698,4.878)))
    camera(line((-3.778,3.578,3.295),(-3.354,3.625,3.313)),aim,number(37.67,32.3),4.8)
    
def tally():
    place(False)
    camera(line((4.619,-2.019,4.548),(4.913,-.779,4.11)),
           path((0,.964,1.462,2.778),(2.464,1.856,2.085,3.198),(6,2.041,2.353,3.334)),
           number(41,61),5.87)
    
def tables():
    place(False)
    camera(line((-6.416,-2.512,3.647),(-5.095,.617,3.438),.294),
           path((0.,-9.522,2.561,2.992),(1.791,-8.913,2.828,3.014),
                (3.871,-7.776,3.987,3.042),(5.,-7.594,3.956,2.997)),
           channel((0.,43.2),(2.,47.7),(3.961,51.7),(5.,48.1)),6.1)


# The route cuts inland from a strip of tied boats. By the end of 'pull'
# the four shoulders are in the same gait phase as frame 1 of Crossing.
def berth():
    section('42  船工理缆   ·   Paying out')
    b=3.411
    deck=b*.245*1.13
    def ride(t):
        s=t+({'moored':-6.,'rigging':0.,'cable':6.,'pull':11.}[NAME])
        return tr((4.633+.029*sin(s),-3.781+.083*cos(s*.771),.029*sin(2*s)),
                  rf(.011*cos(s*1.72),.008*sin(s),pi/2+.046+.009*cos(s*.87)))
    o=fleet.build_hull(13.41,b,'mat',4).out('篾篷大船')
    follow(o,ride,every(3))
    start={'moored':-6.,'rigging':0.,'cable':6.,'pull':11.}[NAME]
    p=V((-.216,5.664,deck))
    heading=pi+.747
    def palm(s,t):
        w=2.713*(t+start)
        lift=.5-.5*cos(w-.68*s)
        high=.603+.493*lift+.046*cos(w*.5)
        return V((.604+.097*sin(w+1.39*s),s*(.193+.074*lift),high))
    def tangent(t):return ((palm(1,t)-palm(-1,t)).normalized()+Y*.622).normalized()
    def work(t):
        w=2.713*(t+start)
        bend=.702+.196*cos(w)
        return state(t,height=.751-.066*cos(w),lean=bend,sway=.033*sin(w),pitch=.573+.219*cos(w),
            turn=.127*sin(w+.167),yaw=.139*sin(w),
            hands={s:hold(palm(s,t),tangent(t)) for s in (-1,1)},
            elbows={s:(-1,.727*s,-.69) for s in (-1,1)},
            feet={1:(.151,.136,0,0),-1:(-.112,-.137,0,-.03)})
    a=human(4632,p,heading,o,name="理绳人",hat='hair',beard=1,role='deck',dye=DYE[3],
            pose=work,frames=every(2),fine=NAME=='rigging')
    g=Mesh()
    junk.coil(g,(.493,-.335,.041),.244,5,.019,LINE)
    junk.coil(g,(.513,-.343,.092),.225,5,.019,LINE)
    junk.coil(g,(.561,.399,.026),.263,6,.019,HEMP)
    g.out('舱边缆圈',parent=a)
    def linework(t):
        w=2.713*(t+start)
        p1,p2=palm(-1,t),palm(1,t)
        src=V((.672,-.325,.112))
        axis=tangent(t)
        q=p1-axis*.081
        ctrl=q-axis*.195
        left=[mix(mix(src,ctrl,u),mix(ctrl,q,u),u) for u in points(0,1,17)]
        middle=[p1,p1+.078*axis]+[mix(p1+.078*axis,p2-.078*axis,u)-Z*.073*sin(pi*u)**2 for u in points(.05,.95,15)]+[p2-.078*axis,p2]
        arc=[V((.634+.061*sin(w)+.104*cos(ab),
                .413+.174*sin(ab),.109+.021*sin(2*ab+w))) for ab in points(1.571,6.282,29)]
        q=p2+.081*axis
        ctrl=q+axis*.168
        right=[mix(mix(q,ctrl,u),mix(ctrl,arc[0],u),u) for u in points(0,.951,17)]
        return left+middle+right+arc
    moving_cord('盘索 · 收放',a,every(1),linework,.022,HEMP,10)
    env.extra((.562,-5.429,deck),.785,.984,4633,True,True,o)
    return lambda t:ride(t)@tr(p,heading)

def towpath():
    import tow
    ts={'moored':-24.,'rigging':-18.,'cable':-12.,'pull':-7.}[NAME]
    def dt(t):return t+ts
    def vessel(t):
        s=dt(t)
        return tr((-6.831-tow.SPEED*s,-10.781+.087*sin(s*.62),.031*sin(s*1.729)),
           rf(.006*cos(s*.617),.011*sin(s*.87),pi/2+.024*cos(s*.419)))
    # Same covered hull and rig as the restored short.
    a=env.freighter(vessel,crew=True)
    section('43  堤上长纤   ·   Four shoulders')
    def position(i,t):
        p=tow.tracker(i,dt(t))[0]
        return V((-20.047-(p.y+34.911),.922+tow.VARY[i],H+.001))
    for i in range(4):
        traveller=human(101+i,angle=pi,name='牵纤',dye=DYE[(0,1,11,12)[i]],
               role='tow',beard=(2,1,0,1)[i],hat=('scarf','straw','hair','scarf')[i],
               pose=lambda t:tow.tracker(i,dt(t))[1],frames=every(2),fine=NAME in ('cable','pull'),emotion=1)
        move(traveller,lambda t:position(i,t),2)
        shape_sequence('肩襻',traveller,every(2),lambda t:tow.harness(i,dt(t)))
    def coupler(i,t):
        _,_,_,hook,grip=tow.tracker(i,dt(t))
        pos=position(i,t)
        return pos+rz(pi)@hook,pos+rz(pi)@grip
    def lead(t):
        peak=vessel(t)@V(spar(0,.955,.126,.113))
        end=coupler(0,t)[0]
        slack=.573+.134*sin(2.027*dt(t))-.323*smooth(dt(t),-10.,-6.04)
        out=[mix(peak,end,u)+V((0,.12*sin(1.11*dt(t)+u*3.4),-slack))*sin(pi*u)
               for u in points(0,1,49)]
        for i in range(4):
            hook,grip=coupler(i,t)
            out.append(grip)
            if i<3:out+=sag(grip,coupler(i+1,t)[0],.053,9)[1:]
        p=out[-1]
        out+=[p+V((-.036*u,-.061*sin(pi*u),-.312*u*u)) for u in points(.19,1,9)]
        return out
    moving_cord('长纤',None,every(1 if NAME=='pull' else 2),lead,.026,LINE,9)
    return vessel,lead,position

def canal():
    light('day',fog=109.,start=7.,fill=1.014)
    env.sea(-42,42,-23,2,.202,14+START,.923)
    env.bank(0,1,H)
    env.street(-53,54,7.741,H,1,True,False)
    env.street(-67,67,16.,H,1,False,False,deep=True)
    env.brushline(-63,28,H,27,5.)
    env.bank(-32.,-1,H)
    env.street(-55,55,-38,H,-1,False,False,deep=True)
    env.brushline(-63,-49,H,26,4.8)
    r=Random(231)
    for i,x in enumerate((-38.,-29.8,-14.041,-7.2,6.673,17.44,28.713,36.665)):
        if i in (1,2,5):env.will(x,2.556,H,1.182+.076*sin(i),i,2.644*i,.619)
        else:country.pollard(x,2.617,H,i,.927+.281*cos(i),i)
    for i in range(13):
        x=-37.09+5.997*i
        if abs(x+14.041)<1.:continue
        banks.goods(x,3.676,cos(i)*.42,i%5)
        env.extra((x+.733,4.779,H),-2.168,.907+.077*sin(i),4770+i,True,i%2)
        if not i%2:env.extra((x-.951,2.872,H),.356,.943,4802+i,True,i%3==0)
    for i in range(22):
        s=1 if i%2==0 else -1
        x=-33.12+3.097*i
        env.walker((x,5.921-.39*s,H),pi*(s==-1),.811+r.random()*.19,4818+i,.939,carrying=i%4==0)
    for j,(x,y,l,b,k) in enumerate(((-32.76,-3.062,12.374,3.167,'cabin'),(-21.04,-2.827,9.872,2.634,'mat'),
                (-9.343,-3.011,13.136,3.48,'grain'),(17.221,-3.561,11.173,3.592,'grain'),
                (28.942,-2.622,11.499,2.792,'cabin'),(4.6,-28.38,9.793,2.923,'grain'))):
        o=fleet.build_hull(l,b,k,j).out('汴河泊舟')
        bob(o,(x,y,0),pi/2-.088*cos(j),j*1.43,1.)
        env.extra((-.286,l*.398,b*.245*1.13),-1.934,.957,4912+j,True,j%3==1,o)
        # Mooring from the actual deck bollard to the edge of the quay.
        if j==5:continue
        q=V((x-l*.445,-.39,H-.125))
        g=Mesh()
        g.tube(q-Z*(H+.23),q+Z*.352,.124,POST[1],.105,n=11)
        junk.lash(g,q,q+Z*.139,.133,HEMP,5,.016)
        g.out('系船桩')
        def rope(t):
            a=tau*t/7.5+j*1.43
            base=V((x+.028*sin(a),y+.053*cos(a),.025*sin(2*a-.4)))
            matrix=rf(.007*cos(2*a),.013*sin(a+.6),pi/2-.088*cos(j)+.004*sin(a))
            return sag(base+matrix@V((0,l*.4465,b*.245*1.417)),q+Z*.054,.169+.038*cos(a),15)
        moving_cord("系缆",None,every(3),rope,.017,HEMP)
    return berth(),*towpath()

def moored():
    sailor,ship,lead,team=canal()
    camera(path((0,24.317,-8.078,5.317),(2.35,18.621,-8.116,4.693),(6,5.331,-9.832,4.434)),
           line((12.572,-2.771,1.831),(-1.54,-3.572,1.947)),number(42.1,34),6.1)
def rigging():
    sailor,ship,lead,team=canal()
    camera(lambda t:sailor(t)@line((2.572,-2.854,2.312),(2.439,-2.311,1.511))(t),
           lambda t:sailor(t)@V((.411,.019,  .676+.247*pan(t))),number(37,38.1),4.74)
def cable():
    sailor,ship,lead,team=canal()
    def eye(t):
        u=pan(t,.489)
        base=mix(ship(t)@V((-7.823,-3.18,9.421)),team(0,t)+V((9.782,-8.612,6.934)),u)
        # Swing around the river side of the mast as we follow the line.
        return base+V((-3.474,-2.861,1.452))*(sin(pi*u)**2)
    def target(t):
        u=pan(t,.637)
        return mix(ship(t)@V((0,1.773,10.172)),team(0,t)+V((.927,0,1.351)),u)
    camera(eye,target,number(33.5,32.8),6.5)
def pull():
    sailor,ship,lead,team=canal()
    camera(lambda t:team(2,t)+line((-8.32,-6.519,3.874),(.91,-10.81,7.665))(t),
           lambda t:team(2,t)+line((1.049,0,.93),(1.668,-1.278,1.871))(t),
           number(43.6,35),7.1)

