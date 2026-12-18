"""S01, x=37,620 to 28,700. The brook sits in front of the caravan.
The pack train travels behind the crossing, not on it. Distant dwellings
appear through a second layer of trees. World Z=0 is water level."""
from direction import *
from paint import *
import outskirts as village, spring, milieu as env, travellers as trv, town
from players import state, hand, hold, human, stepping, point
import traffic
from bazaar import basket
import stride, caravan

MEADOW=family('土堤','927c50 a08b5f 89834d 978e57 8a774d',
              lambda k,c:texture(mat(k,c),(.51,2,1),2,.54,.022,4))
MUD=texture(mat('泥岸','736045'),(1,2,1),3,.54,.021,4)
PATH=texture(mat('黄土地','bc9965'),(1.28,3.51,1),1.87,.355,.007,4)
STALKS=family('荠草','a89656 b69d61 8c8944 99753c 726c39 747332 737637 5b6235')
BUDS=family('嫩芽','a5994c 879047 8c953e b4a355')
SAND=family('碎石','a98863 a5885c caaa7a 8a7658 c19e69')
U=spring.unit
GH=H
LINE_Y=3.8

def forks(g,seed,weight=1.,distant=False):
    """Deciduous crowns. Kinks persist across a fork. Younger branchlets
    carry the sparse ochre buds visible in the opening of the scroll."""
    r=Random(seed*1373+63)
    v=r.uniform
    def stem(p,d,i,rad,top=0):
        m=p+d*.43+U(v(0,tau))*d.length*v(.042,.16)
        tip=p+d
        g.cord([p,m,tip],[rad,rad*.84,rad*.56],r.choice(spring.RIND) if i>1 else spring.TWIG,6 if i>1 else 4)
        if i<=0:
            if r.random()<weight:
                spring.patch(g,tip,v(0,tau),v(.062,.166),r.randint(3,7),.164,BUDS)
            return
        l=d.length
        a=atan2(d.y,d.x)
        steer=(d.normalized()*.66+Z*.1+U(a+v(-1.61,1.61))*.427)
        stem(tip,steer.normalized()*l*v(.62,.89),i-1,rad*.602,top)
        for j in range(1+int(i>1 and r.random()<.84)):
            b=a+v(.49,2.02)*(-1 if j else 1)
            q=U(b)+Z*v(-.14,.98)
            stem(mix(m,tip,v(.18,.94)),q.normalized()*l*v(.411,.79),i-1,rad*.483)
    bend=U(v(0,tau))
    main=[Z*(-.39), Z*.26+bend*.12, Z*1.39+bend*.78, Z*2.33+bend*.773+U(seed)*.23,
          Z*3.37+bend*1.31, Z*4.31+bend*1.7, Z*5.21+bend*1.91]
    g.cord(main,[.616,.482,.323,.26,.186,.13,.071],BARK,14)
    for j in range(8):
        a=j*tau/8+.13*v(-1,1)
        d=U(a)
        g.cord([main[2],main[1]+d*.302,d*.829+Z*.051,d*1.336-Z*.357],[.178,.172,.136,.039],spring.RIND[j%3],7)
        p=main[2+j%4]
        if j%3==0:spring.spur(g,p,a,.484)
        l=v(1.39,2.38)
        stem(p,U(j*2.4+seed)*l+Z*v(.51,1.86),3 if distant else 4,v(.091,.151))
    stem(main[-1],bend*.33+Z*1.02,3 if distant else 4,.079)
    # Burls and vertical strips of lighter bark on the shaded side.
    for i in range(21):
        k=i%4
        a=i*2.397
        off=U(a)*[.445,.317,.255,.184][k]
        p=mix(main[k+1],main[k+2],v(0,.7))
        g.ball(p+off*.86,(.115,.102,v(.11,.338)),spring.RIND[i%3],6,4,(0,.279,a))

def elm(x,y,z=GH,i=1,sc=1.,wind=True,weight=.29):
    section('53  早春疏林   ·   Spring branches')
    g=Mesh()
    forks(g,i,weight,not wind)
    ob=g.out("疏林 · 榆",(x,y,z))
    ob.scale=(sc,)*3
    if wind:spring.gust(ob,i*.38,121+i%19)
    return ob

def pollard(x,y,z=GH,i=1,sc=1.,angle=0.,wind=True):
    section('53  截柳   ·   Willows')
    o=village.pollard(i).out("老柳 · 新枝",(x,y,z),r=(0,0,angle))
    o.scale=(sc,)*3
    if wind:spring.gust(o,i*.75,103+i%31)
    return o

def weeds(g,p,r,spread=.21,height=.166,dry=False,n=15):
    for k in range(n):
        v=U(2.391*k+p.x)
        q=p+v*spread*r.random()-Z*.028
        h=height*r.uniform(.5,1.33)
        t=U(r.uniform(0,tau))
        d=t.cross(Z)*(.088*h)
        a=q+v*h*r.uniform(.1,.48)+Z*h
        m=mix(a,q,.494)+Z*.036
        g.shard(q,m+d,a,m-d,r.choice(STALKS[:4] if dry else STALKS[2:]))
        if dry and r.random()<.13:
            g.tube(q,a+Z*h*.177,.005,STALKS[0],.003,4)
            g.ball(a+Z*h*.19,(.016,.016,h*.123),DYE[1],5,3)
            
def lane(x0,x1,y,z=GH,wide=2.5,side=0,dirt=True):
    section('13  阡陌   ·   Leaf litter and road')
    r=Random(288)
    g=Mesh()
    if dirt:
        xs=points(x0,x1,int((x1-x0)*1.83))
        g.shell([[(x,y+u*(wide*.5+.064*sin(.864*x)+.093*cos(1.44*x)),z+.002-.012*abs(u)**21)
                  for u in (-1,-.972,-.721,0,.73,.954,1)] for x in xs],PATH)
    for i in range(int((x1-x0)*12)):
        x=r.uniform(x0,x1)
        d=r.choice((-1,1)) if not side else side
        p=V((x,y+d*(wide/2+r.uniform(-.166,.64)),z))
        if i%3!=0:weeds(g,p,r,r.uniform(.088,.314),r.uniform(.064,.229),i%4==0)
        for j in range(4):
            a=r.uniform(.012,.066)
            q=p+U(r.uniform(0,tau))*r.random()**2
            g.ball(q,(a,a*.73,a*.371),r.choice(SAND),6,3,(.14,.04,1.18*j),False)
        if i%2==0:
            p.y=y+r.uniform(-wide*.48,wide*.48)
            d=U(i*2.4)*.035
            g.shard(p+Z*.006-d,p+Z*.006+Y*.021,p+Z*.012+d,p+Z*.006-Y*.022,r.choice(STALKS[:5]))
    g.out('车辙 · 近草')

def shore():
    section("11  野水   ·   Banks")
    env.sea(-29,26,-12,3,.173,2.82,.379)
    r=Random(6778)
    g=Mesh()
    for side in (-1,1):
        def bankpos(x,h):
            dx=(.613*sin(.428*x+1.3*side)+.233*sin(x*1.64)+.12*cos(x*3.4))
            b=.071 if side==1 else -6.42
            return V((x,b+side*(dx*(1-.38*h)+1.481*h),GH*h))
        xs=points(-68,68,490)
        for ha,hb,m in ((-.32,.027,env.DRIFT),(.027,.42,MUD),(.42,.88,MEADOW[0]),(.88,1,MEADOW[3])):
            g.shell([[bankpos(x,h) for h in (ha,hb)] for x in xs],m,True,side<0)
        g.shell([[bankpos(x,1),V((x,side*176,GH))] for x in xs],MEADOW[1],True,side<0)
        for i in range(182):
            x=r.uniform(-24,22)
            p=bankpos(x,r.uniform(.01,.99))-Z*.049
            w=r.uniform(.048,.352)
            if i%3:
                g.ball(p,(w*1.39,w,w*.568),r.choice(STONE),7,4,(.121,.172,r.uniform(-.27,.27)),False)
            if i%5:
                weeds(g,p+X*(w+.09),r,.17,r.uniform(.296,.641),i%3==2,23)
        for x in (-9.09,4.12,7.92,11.38,-16.469):
            p=bankpos(x,.128)
            for j in range(13):weeds(g,p+U(j*2.4)*r.uniform(.26,.74),r,.27,r.uniform(.36,.718),True,21)
    for i in range(59):
        x=r.uniform(-12.4,10.2)
        if abs(x-1.329)>1.8:
            p=V((x,-9.519+.517*sin(x*.974)+r.uniform(-.85,.61),GH))
            weeds(g,p,r,.33,r.uniform(.142,.326),i%2,n=24)
    g.out("曲岸 · 洲石")
    lane(-30,27,LINE_Y,GH,2.53)
    # A slender board crossing sits on driven timber piles with
    # split-bamboo lashings and neither parapets nor masonry arches.
    g=Mesh()
    for j in range(9):
        t=j/8
        y=-8.59+t*10.39
        z=GH+.399*sin(pi*t)-.137
        g.box((0,y,z-.208),(2.293,.209,.178),FLAX[j%5])
        for d in (-1,1):
            x=d*.867
            g.tube((x+d*.092,y-.08,-.581),(x,y,z-.181),.103,POST[j%4],.092,n=10)
            for h in (-.302,-.331,-.367):
                g.hoop((x,y,z+h),Z,.119,.02,HEMP,12)
            if j!=8:
                yn=y+10.39/8
                zn=GH+.399*sin(pi*(t+.125))-.137
                g.tube((x,y-.067,z-.115),(x,yn+.067,zn-.115),.109,TEAK[j%5],n=10)
                g.tube((0,y-.067,z-.109),(0,yn+.067,zn-.109),.104,TEAK[j%5],n=10)
                if j in (2,6):g.tube((x,y,.19),(x,yn,zn-.27),.064,POST[2],n=8)
    for j in range(59):
        t=(j+.5)/59
        y=-8.59+t*10.39
        z=GH+.399*sin(pi*t)-.084
        g.box((r.uniform(-.027,.027),y,z),(r.uniform(2.009,2.151),.17,.106),r.choice(FLAX),(.119*cos(pi*t),.002,0))
        if j%2==0:
            for d in [-1,1]:g.hoop((.851*d,y,z-.09),Y,.155,.016,HEMP,12)
    g.out("木板小桥",(-.28,0,.052),r=(0,0,.193),bevel=.004)


def village_sky():
    section('51  村舍   ·   Reed roofs')
    r=Random(1387)
    for j,x in enumerate((-24.5,-15.69,-8.73)):
        village.fieldhouse(x,(9.96,12.98,10.17)[j],(.066,-.313,.143)[j],(3.68,3.06,2.81)[j],2.167,2.47-.09*j)
    village.fence(-12.972,6.4,8.27,-1.636)
    village.fence(-27.953,6.18,6.917,-1.609)
    village.fence(-19.,6.56,2.112,-1.561)
    village.fence(-13.166,6.369,4.589,.087)
    g=Mesh()
    for ji,y in enumerate((8.2,10.6,13.17,15.96,19.65,22.75,25.96,29.21)):
        for x in points(-49.,52.,28):
            if -30<x<-3.3 and y<17:continue
            sx=x+(.17*ji)+.062*sin(x)
            h=.041*cos(.237*x+.912*y)
            g.box((sx,y,GH-.086+h),(3.66,2.31,.211),village.PLOTS[int(x/15+ji*.5)%5],(.018,.003,.011))
            kind=int((x+5.3)/9.9+ji/2)%3
            if kind==2:continue
            for a in range(6+kind):
                p=V((sx-1.47+.489*a,y,GH+.049+h))
                g.ball(p,(.191 if kind else .241,1.111,.066),r.choice(MEADOW),7,4,(0,.01,.017*ji))
                for j in range(5):
                    if r.random()<.28+.641*kind:weeds(g,p+Y*(j-2)*.36+Z*.038,r,.13,.088+.193*kind,n=8)
        for k in range(153):
            x=r.uniform(-19,28)
            if -30<x<-3.3 and y<17:continue
            weeds(g,V((x,y+1.206+r.uniform(.04,.18),GH)),r,.213,r.uniform(.089,.239),ji%2,n=11)
    for i in range(9):
        x=-10.68+.624*i
        p=V((x,7.342,GH))
        g.ball(p,(.36,.29,.246),STRAW[i%4],11,6)
        for j in (-1,1):
            g.hoop(p+X*j*.15,X,.286,.024,LINE,14)
    basket(g,(-20.147,6.306,GH),.336,.341)
    g.out('田地 · 村外')
    for i,(x,y,sc) in enumerate([(-18.62,8.44,1.18),(-20.89,7.96,1.12),(-13.735,6.788,.92),
        (-4.221,8.342,.93),(4.189,9.955,1.27),(12.525,7.017,1.16),(24.,11.321,1.25)]):
        if NAME=='hamlet' and i==2:x-=2.511;y+=.414
        elm(x,y,i=i+10,sc=sc,wind=i in (0,2,3))
    pollard(-6.347,6.941,GH,4,1.24,2.)
    for i in range(16):
        x=-40.+i*5.379
        y=r.uniform(20,42)
        if i%5==0:village.fieldhouse(x,y,-.09*i,3.51,2.6,2.316)
        if i%3==2:pollard(x,y-2,i=i,sc=1.15,angle=i,wind=False)
    for i in range(8):
        x=-13.4+4.14*i
        y=16.6+2.26*sin(i*1.2)
        if i%3==2:elm(x,y,i=i+43,sc=.96,wind=False)
        else:pollard(x,y,i=i+42,sc=.84+.27*r.random(),angle=i*2.5,wind=False)
    village.fence(-1.31,12.088,11.48,-1.236)
    env.brushline(-60,36,GH,31,4.11)
    env.brushline(-60,72,GH,27,5.55)
    for j,(x,y) in enumerate(((-11.72,7.13),(-12.127,6.562),(-21.271,7.017))):
        if NAME=='hamlet' and j==0:
            def guide(t):
                offer=ramp(t,2.067,2.86,4.763,5.711)
                a=mix(V((.256,.23,1.042)),V((.201,.612,1.411+.022*cos(4.46*t))),offer)
                return state(t,lean=.143-.069*offer,turn=.431*offer,yaw=-.128+.944*offer,
                    hands={-1:hand((.348,-.216,1.004+.046*cos(2.91*t))),1:point(a,(.226,.903,-.1-.392*(1.-offer)))})
            human(3331,(x,y,GH),-2.12,name='篱旁指路',scale=.934,hat='bun',beard=0,pose=guide,
                  frames=every(2),fine=True)
        else:
            if NAME=='hamlet' and j==1:x-=3.154;y+=1.322
            env.extra((x,y,GH),(-2.12,.833,-.913)[j],.934,3331+j,j==0,j==2)
    if NAME!='hamlet':
        env.walker((-13.028,5.876,GH),0,.766,3251,carrying=True)
        return
    def distance(t):
        return curve([(-.351,-.261),(0.,0.),(.956,.742),(1.672,1.035),(4.91,1.035),
                      (5.46,1.258),(6.4,1.983)],t)[0]
    def phase(t):return distance(t)/1.035+.544
    def ask(t):
        a,m=traffic.yoke_pose(phase(t))
        wait=ramp(t,1.082,1.672,4.91,5.44)
        g=stepping(t,distance(t),running=False,span=1.035,phase=.544,
              yaw=.738,turn=.054*wait,pitch=.012,
              hands={1:hold(a+m@V((.388,-.01,-.023)),m@V((1,0,-.121)))})
        for side,values in g['feet'].items():
            x,y,z,tilt=values
            g['feet'][side]=x,y,z*(1-wait),tilt*(1-wait)
        g['hands'][-1]=hand(mix(g['hands'][-1][0],V((.213,-.24,.891)),wait))
        return g
    walker=human(3251,hat='hair',role='walk',name='问路',pose=ask,frames=every(2),fine=True)
    traffic.baggage(walker,3251%14,every(2),phase,(3251//2)%3)
    move(walker,lambda t:(-13.828+distance(t),5.784,GH),1)
    
def procession(start,heroes=(),all=True):
    for i,(offset,dy,scale) in enumerate(((0,.036,.992),(2.303,.223,.951),(4.91,-.356,1.013),
                                           (7.204,-.021,.912),(9.688,.14,.976))):
        if not all and i not in heroes:continue
        x=4.773+offset-start*caravan.F
        trv.donkey(i,(x,LINE_Y+dy,GH+.003),height=scale,start=start,loaded=i!=3,full=i in heroes)
    if all:trv.drover(3360,(16.174-start*caravan.F,LINE_Y-.257,GH+.003),offset=start,fine=start==9)

def brook():
    light('dawn',sun=(11.8,4,8.98),fog=102.,start=8.,fill=1.104,gain=1.062)
    shore()
    village_sky()
    elm(-6.89,2.037,i=4,sc=1.143)
    elm(3.79,2.29,i=5,sc=1.278)
    elm(14.2,2.0,i=6,sc=1.037)
    elm(-8.37,-9.177,i=3,sc=1.306)
    pollard(12.797,-10.771,i=16,sc=1.248)
    procession(0)
    camera(path((0,6.271,-29.6,12.984),(4,2.345,-23.47,10.78),(9,-3.917,-16.253,7.472)),
           path((0,2.14,.744,GH+1.357),(4,1.18,1.14,GH+1.123),(9,-.61,2.69,GH+.793)),
           number(33.,38.62),8.,focus=line((5.3,3.6,GH+.484),(-1.,3.7,GH+.88)))
   
def train():
    light('breeze',sun=(9.1,-6,6.38),fog=82.,start=6.,fill=1.03)
    shore()
    village_sky()
    elm(-6.89,2.037,i=4,sc=1.143)
    elm(3.79,2.29,i=5,sc=1.278)
    elm(14.2,2.,i=6,sc=1.037)
    procession(9,(0,1,2,4))
    camera(line((-5.772,-9.322,GH+1.846),(-2.538,-4.172,GH+1.007),.22),
           line((1.344,LINE_Y,GH+1.034),(-3.812,LINE_Y,GH+.958)),number(43.6,37.4),5.6)
    
def hoof():
    light('breeze',sun=(9.1,-6,6.38),fog=82.,start=6.,fill=1.03,mirror=False)
    g=Mesh()
    g.box((0,10,GH-.41),(140,34,.82),MEADOW[1])
    g.out('土路')
    lane(-19,7,LINE_Y)
    village_sky()
    procession(15,(1,2,3),True)
    def x(t):return 4.773-(15+t)*caravan.F+4.91
    camera(lambda t:(x(t)-1.011+.246*t,LINE_Y-2.824,GH+.384+.151*t),
        lambda t:(x(t)-.24+.339*pan(t),LINE_Y-.342,GH+.386+.701*smooth(t,.65,4.78)),
        number(52,48),5.3,focus=lambda t:(x(t),LINE_Y-.526-.281*pan(t),GH+.64))

def hamlet():
    light('breeze',sun=(10.2,-3.61,7.12),fog=87.,fill=1.06)
    shore()
    village_sky()
    elm(-6.89,2.037,i=4,sc=1.143)
    elm(-14.117,2.15,i=11,sc=1.321)
    pollard(-19.837,1.98,i=12,sc=1.01)
    elm(-22.191,-9.211,i=22,sc=1.241)
    procession(20,(0,1))
    camera(path((0.,-9.909,2.771,GH+1.687),(2.172,-10.869,3.342,GH+1.802),
                (4.417,-11.576,3.704,GH+1.773),(6.,-11.998,3.452,GH+1.869)),
           path((0.,-12.858,6.272,GH+1.132),(1.931,-12.379,6.451,GH+1.21),
                (4.123,-12.227,6.512,GH+1.207),(6.,-12.,6.482,GH+1.137)),
           channel((0.,42.),(2.228,44.2),(4.418,45.73),(6.,39.1)),5.12)


def lane_set():
    section('50  柳路   ·   The second road')
    g=Mesh()
    g.box((0,0,GH-.411),(211,152,.822),MEADOW[3])
    g.out("柳堤")
    lane(-42,43,0,GH,4.12)
    r=Random(517)
    g=Mesh()
    for i in range(920):
        x,y=r.uniform(-32,34),r.uniform(2.15,22)*r.choice((-1,1))
        weeds(g,V((x,y,GH)),r,.466,r.uniform(.116,.418),i%4==1,20)
    g.out('春草')
    for j,x in enumerate((-31.324,-22.147,-13.164)):
        village.fieldhouse(x,9.364+.964*sin(j*4),-.033+.145*cos(j*3.9),3.469,2.167,2.431+.112*j)
    for j,x in enumerate((-24.,-7.72,22.22)):
        a=town.building(x,14.8+j,0,7.233,4.178,3,1,4,1)
        a.location.z=GH
    village.fence(-25.734,4.791,8.152,-1.687)
    village.fence(-14.026,4.412,7.656,-1.54)
    village.fence(-5.31,5.174,6.324,.19)
    village.fence(5.911,5.88,11.22,-1.74)
    for i,(x,y,sc) in enumerate([(-17,4.42,.992),(-5.304,4.732,1.179),(2.37,4.102,1.145),
            (6.061,5.131,1.34),(12.238,5.513,.985),(18.199,3.263,1.125),(25.,6.52,1.064)]):
        pollard(x,y,GH,i+23,sc,i*1.76)
    for i,(x,y,sc) in enumerate([(-28.136,5.23,1.147),(-9.217,8.87,1.12),
                          (-1.322,6.26,.91),(15.247,8.811,1.234),(23.711,4.27,1.16)]):
        elm(x,y,i=i+27,sc=sc,weight=.61)
    for i in range(10):
        x=-23.142+5.168*i
        if i%2:env.tree((x,18+r.random()*3,GH),1.22,i+8)
        else:pollard(x,16+r.random()*3,i=48+i,sc=1.31,angle=2.522*i,wind=False)
    env.brushline(-57,28,GH,31,4.01)
    env.brushline(-52,52,GH,25,4.61)
    env.walker((-17.38,3.72,GH),0,.692,4300,.913)
    env.extra((-8.21,3.36,GH),-2.,.933,i=4321)
    env.extra((-8.71,2.487,GH),1.08,.91,i=4211,trade=True)
    g=Mesh()
    basket(g,(-9.,2.885,GH),.295,.317,2,True,1)
    g.out('编筐')

def spring_party(start):
    sp=.889
    x=7.817-start*sp
    z=GH+.003
    y=.518
    trv.litter(3151,(x,y,z),pi,sp,start,True,NAME in ('sedan','retinue'))
    env.walker((x-3.26,-.189,z),pi,sp,3214,.984,hat="cap")
    trv.porter(3273,(x+3.876,y-.543,z),pi,sp,start,0,NAME=='retinue')
    env.walker((x+5.337,y+.516,z),pi,sp,3247,.962,hat='bun')
    _,ring=trv.donkey(19,(x+8.231,y+.147,z),pi,height=1.053,speed=sp,start=start,loaded=False,
                       full=NAME=='retinue',rider=True)
    trv.drover(3354,(x+10.263,y+.37,z),pi,sp,start,False,False)
    return x

def copse():
    light('haze',sun=(6.28,-5,8.331),power=1.131,fog=73.,start=6.,mirror=False)
    lane_set()
    spring_party(0)
    for i,(x,y) in enumerate(((2.431,-3.807),(8.462,-3.127),(10.199,-3.156),(16.94,-4.185))):
        pollard(x,y,GH,32+i,1.139+.16*sin(i*3.48),i*2.79)
    camera(path((0,13.962,-12.594,GH+5.218),(2.5,10.774,-11.58,GH+4.471),(6.,5.212,-10.989,GH+2.345)),
           path((0,9.465,-3.128,GH+4.413),(2.35,8.714,-2.68,GH+3.376),(6.,5.227,-.133,GH+1.931)),
           number(32,38),5.1,focus=line((10.,-3.25,GH+4.317),(3.238,.26,GH+1.363)))
    
def sedan():
    light('breeze',sun=(6.28,-5,8.331),power=1.07,fog=73.,start=5.,mirror=False)
    lane_set()
    x=spring_party(6)
    def cx(t):return x-.889*t
    camera(lambda t:(cx(t)+mix(-4.196,1.553,pan(t,.39)),-5.348-.93*sin(t*.459),GH+1.249+.887*pan(t)),
           lambda t:(cx(t)-.518+.787*pan(t),.473,GH+1.353+.046*sin(t)),
           number(42,39.5),4.2)

def retinue():
    light('breeze',sun=(6.28,-5,8.331),power=1.07,fog=73.,start=5.,mirror=False)
    lane_set()
    x=spring_party(13)
    camera(line((x+.366,-5.116,GH+1.286),(x-.309,-6.42,GH+2.539),.159),
           lambda t:(x+3.31+4.69*pan(t,.43)-.889*t,.519,GH+1.06+.452*pan(t)),
           number(46.1,43.7),6.)
    
def byway():
    light('breeze',sun=(5.83,-5.6,8.844),fog=96.,start=6.,mirror=False)
    lane_set()
    spring_party(19)
    z=GH+.004
    speed=.967
    for i in range(2):
        o,ring=trv.donkey(5+i,(-11.387-2.87*i,-1.175-.162*i,z),0,height=1.-.039*i,
                           speed=speed,loaded=False,rider=i==0,full=True)
        if i==0:trv.drover(3456,(-9.428,-1.235,z),0,speed,0.,True,False,ring)
    trv.drover(3467,(-16.151,-1.197,z),0,speed,1.,True)
    elm(-1.853,-4.382,i=65,sc=1.16)
    village.fieldhouse(-17.397,-6.744,.13,3.12,2.1,2.25)
    town.building(-22.65,-11.71,.009,6.05,4.29,3,1,1,1)
    camera(path((0,-8.436,-8.897,GH+2.631),(3.7,-10.188,-10.564,GH+5.117),(7,-11.784,-14.561,GH+10.411)),
           line((-9.373,-.007,GH+1.217),(-13.627,.273,GH+1.17)),number(44.5,33),7.2)

