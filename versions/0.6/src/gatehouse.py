"""Along the road toward the gate. A short wooden bridge on trestles in
the foreground and a gateway with a square lintel and an open watch room."""
from direction import *
from paint import *
from players import human, state, hand, hold, point, stepping
import country, travellers as trv, roadgear, trades, roadside, milieu as env
import town, junk, banks, bazaar, spring, stride

SMALL=-11.931
RAIL=SMALL-1.617
def bridgework():
    section('16  平桥   ·   Timber crossing')
    g=Mesh()
    r=Random(871)
    # Crossplanks bear on two rows of driven piles. The short flat
    # crossing is level with the road where it meets both earthen banks.
    for j,x in enumerate(points(-4.769,4.769,41)):
        g.box((x,SMALL,H-.081),(.2246,3.781,.158),FLAX[j%5])
        for d in (-1,1):
            for y in (.974,1.571):
                g.tube((x,SMALL+d*y,H-.012),(x,SMALL+d*y,H+.0007),.016,HEART,n=7)
    for off in (-1.612,-.949,0,.949,1.612):
        g.box((0,SMALL+off,H-.29),(9.916,.191,.263),HEART if abs(off)<1.1 else POST[0])
    for j,x in enumerate((-3.745,3.745)):
        g.box((x,SMALL,H-.513),(.278,4.256,.219),TEAK[j+1])
        for k,off in enumerate((-1.611,-.772,0,.772,1.611)):
            p=V((x,SMALL+off,H-.606))
            g.tube(p-Z*2.035,p,.138,POST[k%4],.121,11)
            for z in (.068,.091,.119,.142):
                g.hoop(p-Z*z,Z,.127,.018,LINE,14)
            g.hoop(p-Z*.796,Z,.137,.014,IRON,14)
            if k in (0,4):
                d=1 if x<0 else -1
                g.beam(p-Z*.779,p+X*d*.868+Z*.213,.119,FLAX[2])
                g.box(p+X*.13-Z*.429,(.128,1.452,.101),TEAK[j])
    for d in (-1,1):
        side=SMALL+d*1.617
        for j,x in enumerate(points(-4.802,4.802,8)):
            g.box((x,side,H+.289),(.106,.112,1.242),POST[2 if j%2 else 0])
            g.beam((x,side,H+.598),(x,side+d*.223,H-.01),.076,FLAX[3])
            g.box((x,side,H+.916),(.15,.151,.051),TEAK[3])
            g.box((x,side,H+.953),(.119,.121,.032),FLAX[1])
            g.tube((x,side,H+.945),(x,side,H+1.036),.047,HEART,.015,7)
        for z in (.103,.296,.463,.633,.833):
            g.box((0,side,H+z),(9.85,.063 if z<.8 else .081,.074),FLAX[3 if z<.8 else 0])
        for j in range(24):
            x=-4.79+.4*j
            g.box((x,side,H+.354),(.044,.044,.64),HEART)
        g.box((0,side+d*.166,H+.058),(9.85,.087,.104),ASHEN)
    g.out("横木与栏槛",bevel=.004)
    rings=((.332,-15.828,2.294,.043),(.332,-15.828,2.889,.026)) if NAME=='footbridge' else ()
    env.sea(-5.216,5.144,-32,-6,.144,32+roadside.STREET_TIME[NAME],.523 if rings else .664,events=rings)
    g=Mesh()
    for d in (-1,1):
        for j in range(56):
            x=d*r.uniform(3.721,4.556)
            y=r.uniform(-28.77,-8.47)
            g.ball((x,y,r.uniform(-.18,.036)),(.3,.36,.312),r.choice(STONE),9,4)
            country.weeds(g,V((x+.056*d,y,-.057)),r,.28,r.uniform(.55,1.26),j%2==0,29)
        for j in range(5):
            x=((10.791 if d<0 and j<2 else 6.62)+.572*cos(j))*d
            y=-15.411-4.251*j
            if j%2:country.elm(x,y,H,90+j+d,1.472,False,.355)
            else:country.pollard(x,y,H,107+j+d,1.151,1.274*j+d,False)
        env.tree((d*8.23,-41.6,H),1.668,112+d)
    g.out("水畔草石")
    g=Mesh()
    g.box((0,-44.411,H-.452),(13.71,4.413,.923),STONE[4])
    g.out("远桥")
    env.street(-39,37,-50.9,H,-1,False,False)
    env.brushline(-34,-59.8,H,19,4.062,-1)
    env.tree((13.871,-8.997,H),1.64,118)

ASHEN=roadgear.ASH[3]

def peers():
    # The five heads have different eyelines. None of the new scenes
    # assigns a cause or an outcome to what these people are watching.
    section('31  倚栏   ·   Above the water')
    near=NAME=='footbridge'
    offset=roadside.STREET_TIME[NAME]-19
    for j,(x,angle,hat,dye) in enumerate(((-1.724,.126,'cap',13),(-.926,.015,'bun',5),(.073,-.036,'scarf',1),
                                          (1.218,-.131,'hair',11),(2.022,-.186,'cap',9))):
        lean0=(.348,.12,.204,.46,.265)[j]
        def peer(t):
            u=t+offset
            sink=smooth(u,-2.71+.47*j,-.292+.637*j)
            yaw=(.284 if j<2 else -.362)+.247*sin(u*1.487+j*.713)
            lift=ramp(u,.123,1.306,3.502,4.943) if j==4 else 0
            if j==1:
                yaw+=.812*ramp(u,1.8,2.517,3.266,3.861)
            depth=lean0+.214*sink-.183*lift+.038*cos(1.63*t+j)
            def target(s):return V((.432+.021*cos(j)-s*.232*sin(angle),.232*s,.886))
            hands={s:hold(target(s),(.044,1,0)) for s in (-1,1)}
            if j==4:
                a=target(-1)
                guide=ramp(u,1.48,1.859,2.135,2.82)
                hands[-1]=point(mix(a,V((.651,-.191,.963+.124*guide)),lift),(.617,-.225,-.746+.427*guide))
            if j==1 and near:
                reach=ramp(u,3.141,3.769,4.271,5.311)
                hands[1]=point(mix(target(1),V((.636,.316,1.015)),reach),(.643,.283,-.717))
                depth+=.139*reach
            if j==2:
                hands[1]=hand((.413+.092*sin(u),.139,1.017+.041*cos(2.855*u)))
            return state(t,yaw=yaw,lean=depth,height=.819-.108*depth,pitch=.408+.241*sink-.251*lift,
                hands=hands,feet={d:(.071*d,.158*d,.0,0) for d in (-1,1)})
        human(7124+j,(x,RAIL+.439,H),-pi/2+angle,hat=hat,dye=DYE[dye],name="平桥看水",
              role="street",pose=peer,frames=every(2 if near else 5),fine=near,beard=(1,0,2,0,1)[j])
    t=roadside.STREET_TIME[NAME]-13.
    trv.porter(7140,(-4.633+t*.958,SMALL+.093,H),0,.958,t,1,near,.986)
    env.walker((7.943-.799*t,SMALL+1.112,H),pi,.799,7144,.912,fine=near)
    env.walker((-8.751+.918*t,SMALL-.128,H),0,.918,7146,.991,hat='scarf',fine=near)
    for j,(x,y) in enumerate(((6.552,-10.42),(7.324,-10.182),(-6.781,-10.48))):
        env.extra((x,y,H),2.766-3.076*j,.918,7162+j,True)

def little_bridge():
    light('day',sun=(-11.2,-8.6,12.83),fill=1.072,fog=126.,start=8.)
    roadside.corners(True)
    bridgework()
    peers()
    
def crossroad():
    little_bridge()
    camera(path((0,-2.093,-14.276,11.81),(3.147,-2.514,-12.941,9.362),(6,-2.993,-10.134,6.138)),
           line((-1.238,.721,H+.567),(2.536,-.537,H+1.219)),number(35.52,41.6),8.)
    
def screen():
    little_bridge()
    camera(path((0,-2.849,.577,H+1.663),(2.416,-2.099,-.392,H+2.513),
                (4.122,-1.59,-2.057,H+4.073),(6,-1.029,-4.941,H+4.824)),
           path((0,-.586,-1.62,H+1.562),(2.4,1.041,-5.351,H+1.027),
                (4.57,1.347,-10.83,H+1.098),(6,.974,-12.909,H+1.022)),number(35.,39.1),5.617)
    
def footbridge():
    little_bridge()
    camera(path((0,-4.281,-19.531,H+2.919),(2.281,-.488,-18.922,H+2.107),(5,3.331,-18.096,H+1.437)),
        line((-.821,RAIL+.141,H+1.129),(1.013,RAIL+.176,H+.965)),number(51.431,42.618),3.91)



import packtrain
from math import ceil
from mathutils import Matrix

# X is the road. The city lies to the left, beyond the negative-X portal.
ARCH=3.48
SOFFIT=7.62
PARAPET=9.534
PLATFORM=PARAPET+1.736
RAMPART=family("城砖","8f836b 897b64 938972 9c9179 988b76 8d826f 887b6d 857b6a",
        lambda k,c:texture(mat(k,c),(3,3,7),2,.391,.0057,3))
MORTAR=texture(mat("夯土","756b57"),(1,1,4),6,.328,.0163,3)
PALE=texture(mat("城墙压顶","b0a189"),(3,2,3),6,.213,.0068,3)
PANEL=texture(mat("门扇","503323"),(3,3,.26),13,.31,.0023,3,True)
LACQUER=family('城楼柱','6c3628 814636 94503a 703622',wood)
MALLOW=mat("旧朱栏","853f2c",.417)
PINE=mat("石绿彩","415b55")
IVORY=mat("粉地","d0b996")
ROSE=mat("淡赭","a46c4b")
CAPT=mat("梁上黛绿","354541")
HIDE=mat('门栓铁叶','3c3429',.411,.31)

def sides(z):return 6.462-z*.184
def faces(z):return 10.426-z*.216

def mase(g,x0,x1,y0,y1,z0,z1,lo,hi,col):
    # Sloped masonry, with the reveal kept plumb from threshold to lintel.
    g.rings([[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],
             [(lo[0],lo[1],z1),(hi[0],lo[1],z1),(hi[0],hi[1],z1),(lo[0],hi[1],z1)]],col,True,False)

def battlement():
    section('17  土城包砖   ·   Gate')
    g=Mesh()
    r=Random(16632)
    h=PARAPET
    w,d=sides(h),faces(h)
    ht=SOFFIT
    for side in (-1,1):
        a,b=sorted((side*ARCH,side*faces(0)))
        c,e=sorted((side*ARCH,side*faces(h)))
        mase(g,-sides(0),sides(0),a,b,0,h,(-w,c),(w,e),MORTAR)
    mase(g,-sides(ht),sides(ht),-ARCH-.03,ARCH+.03,ht,h,(-w,-ARCH-.03),(w,ARCH+.03),MORTAR)
    height=h/48
    for j in range(48):
        z=(j+.5)*height
        x=sides(z)
        y=faces(z)
        for sign in (-1,1):
            for span in ((-y,-ARCH),(ARCH,y)) if z<ht+.069 else ((-y,y),):
                a,b=span
                k=0
                while a<b-.008:
                    wid=r.uniform(.618,.861) if (k or j%2==0) else .336
                    b1=min(a+wid,b)
                    if b-b1<.227:b1=b
                    g.box((sign*(x+.009+r.uniform(-.003,.003)),(a+b1)*.5,z),
                         (.095,b1-a-.012,height*1.017-.009),r.choice(RAMPART),(0,-sign*atan(.184),0))
                    a=b1
                    k+=1
            # Brick returns on both ends of the tower platform.
            p=-x
            while p<x-.01:
                q=min(x,p+(.404 if j%2==1 and p==-x else r.uniform(.678,.815)))
                if x-q<.149:q=x
                g.box(((p+q)*.5,sign*(y+.011),z),(q-p-.012,.106,height*1.023-.009),
                           r.choice(RAMPART),(sign*atan(.216),0,0))
                p=q
            if z<ht-.025:
                blocks=round(x*2/.717)
                for k in range(blocks):
                    b=-x+(k+.5)*x*2/blocks
                    g.box((b,sign*(ARCH-.012),z),(x*2/blocks-.012,.116,height-.008),
                           r.choice(RAMPART))
    for j in range(38):
        x=-5.063+j*.274
        g.box((x,0,ht-.05),(.261,ARCH*2+.235,.121),TEAK[(j+1)%5])
    for x in (-4.912,-3.541,-1.739,.149,1.933,3.736,4.938):
        g.box((x,0,ht-.192),(.233,ARCH*2+.176,.367),HEART)
        for d0 in (-1,1):
            g.box((x,d0*(ARCH-.319),ht-.471),(.213,.608,.226),TEAK[3])
            g.beam((x,d0*(ARCH-.146),ht-1.239),(x,d0*(ARCH-.852),ht-.314),.169,HEART)
    for i in range(39):
        x=(i-19)*.347
        for j in range(9):
            y=(j-4)*.862+.122*(i%2)
            h0=.0018*cos(i*2.1+j*3.123)
            g.box((x,y,-.079+h0),(.341,.855,.156),r.choice(RAMPART))
    # Open timber doors. Each half is laid back into the depth of the gate.
    for s in (-1,1):
        for d0 in (-1,1):
            y=d0*(ARCH-.192)
            g.box((s*3.741,y,3.719),(.484,.39,7.44),POST[0])
            g.box((s*3.727,y,.529),(.587,.466,1.061),RAMPART[0])
            for j in range(14):
                u=.267+j*.243
                g.box((s*u,d0*(ARCH-.298),3.617),(.238,.243,7.141),PANEL if j%4 else HEART)
                for k in range(9):
                    z=.617+k*.774
                    if j%2==0:
                        g.ball((s*u,d0*(ARCH-.466),z),(.039,.031,.04),BRONZE,9,5)
                    if j==0:g.box((s*1.861,d0*(ARCH-.426),z),(3.588,.067,.111),HIDE)
            for u in (.238,3.536):
                g.box((s*u,d0*(ARCH-.439),3.599),(.187,.122,7.182),POST[2])
            g.hoop((s*.793,d0*(ARCH-.602),1.723),Y,.16,.021,BRONZE,20)
            g.ball((s*.794,d0*(ARCH-.511),1.897),(.146,.111,.115),BRONZE,16,8)
            g.box((s*4.902,d0*(ARCH-.019),3.608),(.324,.251,7.435),POST[2])
            g.box((s*4.903,d0*(ARCH-.019),.366),(.407,.383,.732),RAMPART[4])
            g.box((s*4.91,d0*(ARCH-.01),6.851),(.481,.322,.266),FLAX[2])
            # The outside moulding follows the battered wall.
            p=V((s*(sides(0)+.094),d0*(ARCH+.131),0))
            q=V((s*(sides(ht)+.094),d0*(ARCH+.131),ht))
            g.beam(p,q,.264,PALE,.349)
        # Just a slatted lintel over the opening, no speculative inscription.
        a=s*(sides(ht)+.162)
        g.box((a,0,ht+.077),(.358,7.997,.391),PALE)
        g.box((a-.019*s,0,ht+.933),(.278,8.095,.211),PALE)
        g.box((a,0,ht+.56),(.193,7.697,.638),HEART)
        for y in points(-3.692,3.692,58):
            g.box((a+.081*s,y,ht+.538),(.087,.045,.641),FLAX[2])
        for q in (.0,.92):
            g.box((a+s*.147,0,ht+q),(.166,8.084,.081),RAMPART[2])
        g.box((s*(w-.015),0,h-.081),(.191,2*d+.218,.166),TEAK[2])
    g.box((0,0,h-.008),(w*2+.289,d*2+.389,.159),PALE)
    g.out("城墙 · 石砌与门扇",(0,0,H),bevel=.0029)

def parapet(g,a,b,high=1.,n=5,posts=True,colour=MALLOW):
    a,b=V(a),V(b)
    for z in (.14,.646,.863):
        g.beam(a+Z*z*high,b+Z*z*high,.091 if z>.7 else .074,colour if z>.5 else FLAX[2],.077)
    for j,t in enumerate(points(0,1,n*3)):
        p=mix(a,b,t)
        if j%3==0:
            g.box(p+Z*.481*high,(.119,.127,.962*high),POST[2])
            g.box(p+Z*.941*high,(.156,.151,.057),FLAX[0])
            g.ball(p+Z*1.02*high,(.074,.074,.072),TEAK[1],9,5)
        elif posts:
            g.box(p+Z*.419*high,(.039,.038,.698*high),POST[2])

def approach():
    section("18  登城道   ·   Ramp")
    g=Mesh()
    r=Random(6138)
    h=PARAPET+.071
    last=-8.289
    foot=last-19.974
    deck=[]
    for j in range(55):
        y=mix(foot,last,(j+.5)/55)
        z=h*(j+1)/55
        g.box((-.01,y,z/2),(4.271,.384,z),RAMPART[j%7])
        g.box((-.01,y,z-.045),(4.337,.382,.084),r.choice(RAMPART))
        g.box((-.01,y-.174,z-.04),(4.371,.061,.06),PALE)
    for s in (-1,1):
        a=V((s*2.119,foot,.041))
        b=V((s*2.119,last,h+.123))
        parapet(g,a,b,.962,17)
        g.beam(a,b,.274,PALE,.216)
        for k in range(29):
            t=(k+.5)/29
            p=mix(a,b,t)
            g.box((p.x,p.y,p.z*.5),(.146,.682,p.z),r.choice(RAMPART))
    for d in (-1,1):
        parapet(g,(d*4.681,-8.396,h),(d*4.681,8.396,h),1.,13)
        parapet(g,(d*4.68,-8.393,h),(d*2.193,-8.393,h),.95,2)
    parapet(g,(-4.666,8.389,h),(4.666,8.389,h),.951,8)
    # A separate flight between the top walk and the raised gallery.
    for j in range(10):
        level=(PLATFORM-h)*(j+1)/10
        g.box((0,-8.202+j*.245,h+level*.5),(1.986,.251,level),POST[2])
        g.box((0,-8.205+j*.245,h+level-.039),(2.038,.251,.078),FLAX[j%5])
    for s in (-1,1):parapet(g,(s*.963,-8.221,h+.096),(s*.963,-5.907,PLATFORM),.896,4)
    for y in points(10.36,60.59,18):
        g.box((0,y,3.814),(7.964,3.349,7.621),MORTAR)
        g.box((0,y,7.692),(8.26,3.384,.221),PALE)
        for s in (-1,1):
            g.box((s*3.947,y,8.092),(.391,3.329,.668),RAMPART[0])
            for dx in (-1,0,1):
                g.box((s*3.947,y+dx*1.113,8.528),(.392,.658,.463),RAMPART[2])
    g.out('马道与登楼木阶',(0,0,H))


def brackets(g,p,facing,scale=1.,rich=True):
    # Layered blocks and short cantilevers. Advance towards the eaves,
    # alternating a transverse arm with an outward one.
    outward=V(facing)
    cross=Z.cross(outward)
    def q(a,b,c):return V(p)+(outward*a+cross*b+Z*c)*scale
    def block(a,b,c,w,d,h,col):
        g.box(q(a,b,c),V((w,d,h))*scale,col,(0,0,atan2(outward.y,outward.x)))
    block(0,0,.081,.314,.334,.184,HEART)
    block(0,0,.176,.376,.39,.058,IVORY)
    stages=3 if rich else 2
    for j in range(stages):
        x=.248*j
        y=.246+j*.127
        z=.243+j*.238
        g.beam(q(x-.181,0,z),q(x+.427,0,z+.038),.15*scale,LACQUER[2],.142*scale)
        g.beam(q(x,-y,z+.061),q(x,y,z+.061),.122*scale,LACQUER[0],.128*scale)
        for s in (-1,1):
            g.beam(q(x,s*(y-.079),z+.048),q(x,s*(y+.09),z+.162),.122*scale,ROSE,.11*scale)
            block(x,s*(y+.027),z+.183,.181,.187,.085,IVORY)
            block(x,s*(y+.027),z+.246,.193,.193,.057,PINE)
        block(x+.247,0,z+.154,.223,.212,.117,LACQUER[3])
        block(x+.247,0,z+.235,.256,.239,.054,IVORY)
        block(x+.437,0,z+.03,.07,.156,.141,CAPT)

def watchroom():
    section('18  城楼   ·   Gallery')
    g=Mesh()
    z=PLATFORM
    ground=PARAPET+.077
    eave=4.168
    def sidespec(d,j):
        if d: return V((j,5.937*d,0))
    g.box((0,0,ground+.613),(6.683,10.488,1.225),POST[0])
    for z0 in (.127,.386,.823,1.075):
        g.box((0,0,ground+z0),(6.8,10.61,.058),TEAK[4])
    for j in range(39):
        y=(j-19)*.297
        g.box((0,y,z-.1),(8.49,.296,.201),TEAK[j%5])
    for s in (-1,1):
        parapet(g,(4.102*s,-5.681,z),(4.102*s,5.681,z),.97,10)
        parapet(g,(4.102*s,-5.681,z),(1.044*s,-5.681,z),.97,3)
        for y in points(-5.13,5.13,10):
            brackets(g,(s*3.262,y,ground+.647),(s,0,0),.92,False)
        for x in points(-3.19,3.19,6):
            brackets(g,(x,s*5.161,ground+.671),(0,s,0),.846,False)
    parapet(g,(-4.102,5.681,z),(4.102,5.681,z),.97,7)
    for axis in (X,Y):
        side=Z.cross(axis)
        dist,w,bays=(2.833,4.671,5) if axis==X else (4.671,2.833,3)
        for s in (-1,1):
            d=axis*s
            def q(t,h,off=0.):return side*t+d*(dist+off)+Z*(z+h)
            def beam(t0,t1,h,w,m,off=0.,height=None):
                g.beam(q(t0,h,off),q(t1,h,off),w,m,height)
            for j in range(bays):
                a,b=-w+2*w*j/bays,-w+2*w*(j+1)/bays
                if j!=(bays//2):
                    beam(a+.041,b-.041,.547,.117,LACQUER[1],-.05,1.077)
                    beam(a+.041,b-.041,1.849,.071,env.DEEP,-.092,1.527)
                    for k,u in enumerate(points(a+.135,b-.135,14)):
                        g.box(q(u,1.891),(.049,.048,1.541),FLAX[(j+1)%4])
                        g.box(q(u,.546),(.044,.041,.811),HEART)
                    for h0 in (.134,1.101,1.261,2.502,2.611):
                        beam(a,b,h0,.123,LACQUER[1],.043,.093)
                else:
                    for k in (-1,1):
                        # Panel against the jamb on both sides of the opening.
                        p=q(k*.746,1.369,-.074)
                        g.box(p,(.314,.327,2.627),POST[2])
            for i,u in enumerate(points(-w,w,bays)):
                a=q(u,.0)
                g.tube(a,a+Z*3.084,.138,LACQUER[2],.125,14)
                g.tube(a,a+Z*.183,.177,PALE,.159,14)
                for k in (.317,2.612,2.798):
                    g.hoop(a+Z*k,Z,.139,.017,BRONZE,14)
                brackets(g,q(u,2.929),d,1.036,True)
                if i<bays:brackets(g,q(u+w/bays,2.999),d,.941,True)
            beam(-w-.219,w+.219,2.818,.271,LACQUER[2],.013,.276)
            for k in range(3):
                beam(-w-.211-.288*k,w+.211+.288*k,3.104+.267*k,.179,LACQUER[(k+2)%4],.239*k,.126)
            beam(-w-.935,w+.935,3.938,.271,TEAK[3],.839,.225)
            beam(-w-1.139,w+1.139,3.98,.161,PINE,1.222,.084)
            beam(-w-1.179,w+1.179,4.034,.147,IVORY,1.223,.045)
            for u in points(-w-1.677,w+1.677,round((2*w+3.347)*5.7)):
                a=.478*(abs(u)/(w+1.735))**4
                g.beam(q(u,4.432,.423),q(u,4.119+a,2.225),.088,FLAX[3],.123)
    g.box((0,0,z+4.128),(8.493,12.991,.119),HEART)
    g.out('平座与斗拱',(0,0,H))
    g=Mesh()
    town.roof(g,7.274,5.475,z+eave,3.099,5.382,1,2,.538)
    g.out("四面出檐 · 筒瓦",(0,0,H),r=(0,0,pi/2))
    env.extra((-.214,-4.391,H+z),-1.127,.985,7340,True)
    env.extra((3.448,-2.173,H+z),-.613,.991,7341)
    env.extra((.441,-5.119,H+z),-2.879,.936,7342,True)

def earth():
    g=Mesh()
    g.box((0,0,H-1.503),(220,184,3.),env.GRAIN)
    g.out("土路")
    battlement()
    approach()
    watchroom()

def tower():
    light('day',sun=(9,-9,14.61),fog=112.,start=14.,fill=1.068,mirror=False)
    border()
    camera(path((0,26.742,-26.125,H+19.346),(4.21,26.713,-18.671,H+11.729),
             (8,22.614,-8.757,H+4.151)),
           path((0,1.266,-2.512,H+10.573),(4.083,2.971,-1.496,H+6.304),(8,6.417,.081,H+2.831)),
           number(32.216,38.3),9.12)


TIMES={'tower':0.,'outside':8.,'inside':14.}
def roadside_houses():
    t=TIMES[NAME]
    section("21  城内外   ·   Two sides of a gate")
    r=Random(1611)
    # Seen through the long square opening. The continuation of this road
    # becomes the wine-shop set on the next cut.
    if NAME=='tower':
        for j,y in enumerate((21.416,32.49,44.2,55.14,66.,78.)):
            env.street(-97.,-8.84,y,H,1,False,False,deep=True)
            env.brushline(-91.,y+6.78,H,16,5.051,1)
        env.street(-97,-41,5.78,H,1,False,False,deep=True)
    for d in (-1,1):
        for s in (-1,1):
            high=d==1
            xx=sorted((10.28*s,68*s))
            gap=((14.621,33.194),) if s==1 and d<0 else ()
            env.street(*xx,d*(10.214 if s==1 else 8.361),H,d,False,False,gap=gap)
            if NAME!='outside':env.street(*xx,d*19.436,H,d,False,False,gap=gap,deep=True)
            env.brushline(min(xx)-4.78,d*27.556,H,16,4.24,d)
    for j,(x,y) in enumerate(((-56.,2.),(-62.,-1.46),(58.,-2.))):
        town.building(x,y,pi/2 if x<0 else -pi/2,5.291,3.649,3,2,5,0)
        env.tree((x-.908,y+5.428,H),1.641,91+j)
    for j,(x,y) in enumerate(((9.631,6.843),(21.045,7.021),(28.043,8.193),(40.019,-6.677),
                     (9.214,-12.419),(-8.236,-11.721),(-22.969,-6.207),(-32.96,6.917),
                     (-19.237,7.147),(-12.539,5.954),(-35.933,-5.963),(31.144,-7.491))):
        if j%3==2:country.elm(x,y,H,106+j,1.441,j%2==0,.491)
        else:country.pollard(x,y,H,113+j,1.472 if j==0 else 1.211,.341+j*.934,False)
    for i,(x,y) in enumerate(((5.547,-15.71),(7.463,-19.43),(5.113,-24.91),(8.618,-28.787),
                    (6.572,13.98),(7.713,18.431),(8.626,22.891),(7.323,28.731),(-8.327,27.834))):
        sc=1.966 if i>3 else 1.325
        if i in (0,5):country.elm(x,y,H,143+i,sc,False,.254)
        else:env.tree((x,y,H),sc,i+2)
    for j,x in enumerate((-37.47,-31.932,-26.282,-20.917,-17.63,-12.749,11.432,15.229,18.29,26.689,37.23)):
        y=(-5.129 if j in (1,4,9) else 5.012)
        trades.stand(x,y,1+(j%7),j+86,j in (2,3,4,8,9),y<0,buyer=j%3==0)
    g=Mesh()
    for j,(x,y) in enumerate(((7.824,4.216),(8.271,4.736),(-9.116,4.721),(-8.799,4.212),
                (-10.007,4.412),(-10.681,4.611),(-11.854,4.621),(-11.216,4.172))):
        for a in range(1+j%2):bazaar.basket(g,(x,y,H+.43*a),.274,.419,-1,True,(j+1)%3)
    g.out("路边列筐")
    for j,x in enumerate((-27.601,-25.019,-18.521,-14.893,8.109,12.713,21.423,24.546)):
        banks.goods(x,-4.93 if j%2==0 else 6.539,.542*j,j%5)
    for j,(x,y,a) in enumerate(((8.374,3.623,-1.047),(9.567,3.987,-1.823),(10.284,3.116,2.873),
                    (9.222,-4.192,2.785),(6.972,-3.224,-.243),(10.181,-5.652,1.132),
                    (13.471,3.021,.119),(14.829,3.441,-2.683),(-9.832,3.027,1.384),(-9.052,3.217,-2.869),
                    (-8.914,-3.381,.781),(-7.672,-3.08,2.791),(-12.973,-3.436,1.541))):
        env.extra((x,y,H),a,.916+.061*sin(j),7420+j,j%3!=0,j in (1,11),None,False)
    # Traffic keeps the space directly below the projecting loads clear.
    for j,x in enumerate((-34.318,-29.592,-25.81,-22.945,-18.351,-13.648,-7.412,-.87,7.428,19.743,26.141,30.421,36.48,42.513)):
        v=.837+.087*sin(j*2.121)
        y=-1.368-.189*sin(j*.756)
        if j==8:y=-.627
        if j in (6,7,8,9):continue
        p=(x-v*t,y,H)
        if j in (2,5,10,13):trv.porter(7482+j,p,pi,v,t,j%3,False,.977)
        else:env.walker(p,pi,v,7473+j,.952)
    for i in range(9):
        x=-46.67+i*3.312+.799*t
        if i%3==0:
            trv.porter(7510+i,(x,.779,H),0,.799,t,i%2,False,.931)
        else:
            env.walker((x,.821+sin(i*1.237)*.55,H),0,.799,7466+i,.937)
    for i in range(9):
        x=-18.221-i*3.161-.722*(t-14.)
        if x< -10.931:
            env.walker((x,2.762+.131*cos(i),H),pi,.722,7500+i,.971)
    if NAME=='outside':
        env.street(10.,49.,-16.974,H,-1,False,False,deep=True)
        for j,x in enumerate((14.951,18.216,21.392,24.559,28.796)):
            trades.stand(x,-8.131-.171*cos(j),j+1,239+j,j%2==0,True,buyer=False)
            if j%2:env.extra((x+.25,-6.417,H),-1.68,.931,7782+j,True)
    if NAME in ('inside','tower'):
        roadgear.barrow((-41.197+(t-14)*.903,-2.982,H),0,.903,7539,t,False)
        trv.litter(7591,(-36.571+(t-14)*.873,-2.697,H),0,.873,t,False,False)
        env.tree((-50.821,4.654,H),1.617,971)
    for i,(x,y,v) in enumerate(((29.312,3.27,.843),(34.892,2.921,.946),(42.874,2.94,.741))):
        env.walker((x-v*t,y,H),pi,v,7410+i,.941)



def caravan():
    start=TIMES[NAME]
    section("43  驮队出城  ·   Leaving town")
    v=.761
    # The foremost pair clear the gate before we cross the threshold
    # to see two more animals, as in the adjoining passages of the scroll.
    train=[]
    for j,(a,y,size) in enumerate(((.231,.673,1.),(-3.384,.756,.972),(-11.456,.701,.987),(-15.197,.648,1.014))):
        fine=NAME==('outside' if j<2 else 'inside')
        train.append(packtrain.camel(j,(a+v*start,y,H),speed=v,start=start,fine=fine,size=size))
    for j in (1,3):
        def rein(t):
            a=train[j][1](t,1)
            b=train[j-1][2](t,1)
            return sag(a,b,.176+.025*sin(4.318*(t+start)+j),13)
        moving_cord("牵驼短绳",None,every(2),rein,.015,LINE,7)
    for j,base in enumerate((2.791,-8.825)):
        def along(t):return V((base+v*(t+start),1.607,H))
        def lead(t):
            distance=(start+t)*v
            q=distance/1.024+.436+j*.151
            h,w,c,a=stride.rhythm(q)
            look=ramp(start+t,7.29+7*j,8.746+7*j,9.284+7*j,10.332+7*j)
            return stepping(t,distance,running=False,phase=.436+j*.151,span=1.024,
            pitch=.062-.067*look,yaw=-.362-1.018*look,turn=-.243*look,
            hands={-1:hold((.037+.047*c,-.318,h+.198+.041*a),(1,0,-.103))})
        ob=human(7529+j,hat='scarf' if j else 'hair',name="牵驼",dye=DYE[(j*3+8)%14],role='street',
           pose=lead,frames=every(2 if NAME!='tower' else 4),fine=NAME!='tower',beard=1)
        move(ob,along,2)
        def tether(t):
            a=train[j*2][1](t,1)
            b=along(t)+lead(t)['hands'][-1][0]
            return sag(a,b,.163+.036*sin(4.132*(t+start)+j),13)+[b+V((.062,-.011,-.069)),b+V((.086,0,-.317))]
        moving_cord("牵驼索",None,every(2),tether,.015,HEMP,7)
    # A porter's load at shoulder level. There is a narrow clear path
    # along the inside south jamb for the incoming stream.
    for j,(x,y,sp) in enumerate(((8.736,-.993,.927),(20.311,-1.067,.917),(-17.858,.353,-.761))):
        trv.porter(7543+j,(x-sp*start,y,H),pi if sp>0 else 0,abs(sp),start,j,
           NAME=='outside' and j<2 or NAME=='inside' and j==2,.937)
    x=13.487-.841*start
    fine=NAME=='outside'
    _,ring=trv.donkey(21,(x,-1.296,H),pi,height=.889,start=start,speed=.841,loaded=True,full=fine)
    trv.drover(7577,(x-1.876,-1.886,H),pi,speed=.841,offset=start,rod=False,
        fine=fine,lead=ring,scale=.953)
    trv.donkey(19,(x+3.229,-1.378,H),pi,height=.943,start=start,speed=.841,loaded=False,rider=True,full=fine)
    # Two people at the road edge pause by the packages.
    def sit(t):
        return state(t,pitch=.191+.117*cos(t*.81),lean=.332,yaw=.328*cos((t+start)*.66),
              height=.421,feet={d:(.24,.225*d,0,0) for d in (-1,1)},
              hands={d:hand((.463,.242*d,.671-.142*d)) for d in (-1,1)})
    human(7579,(7.069,-4.562,H),1.287,hat='scarf',name="歇脚",dye=DYE[3],role='street',
              pose=sit,frames=every(4),fine=NAME=='outside')

def border():
    earth()
    roadside_houses()
    caravan()

def outside():
    light('day',sun=(9,-9,14.61),fog=115.,start=9.,fill=1.371,mirror=False)
    border()
    camera(path((0,14.067,-4.298,H+1.394),(3.2,12.883,-5.421,H+1.571),(6,12.707,-6.166,H+1.964)),
        path((0,7.449,.682,H+1.774),(3.2,8.592,.641,H+1.497),(6,9.937,.57,H+1.334)),
        number(49.119,33.791),4.442)

def inside():
    light('day',sun=(9,-9,14.61),fog=117.,start=8.,fill=1.211,mirror=False)
    border()
    camera(path((0,2.499,-2.607,H+2.317),(2.492,.613,-2.714,H+2.281),
              (4.146,-2.499,-2.637,H+2.637),(7,-8.364,-2.383,H+3.539)),
        path((0,-3.317,.698,H+1.648),(2.491,-2.731,.797,H+1.641),
             (4.341,-7.879,.984,H+1.56),(7,-20.231,1.971,H+1.396)),number(34.916,37.575),4.886)

