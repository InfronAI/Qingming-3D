"""Carts and animals for the approaches, the junction and the city gate.
The signed distance of each wheel includes its offset from the turning
circle. Fetlocks follow the road in stance and swing in the air."""
from direction import *
from paint import *
from players import human, hold, hand, stepping
from figure import pole_joint
import caravan as pack, stride, junk, town, bazaar, travellers as trv
from math import copysign, exp

OX=family("牛毛","9d6b45 b08253 744934 b9966d 844f30",
          lambda k,c:texture(mat(k,c),(1,15,8),4,.231,.0013,2,True))
WOOL=family("驼绒","a1764e b48755 865c3c cb9b6a 70452e 5a392b",
            lambda k,c:texture(mat(k,c),(5,8,2),5,.34,.0023,3,True))
HORN=texture(mat("角质","b89969",.411),(2,2,8),14,.224,.001)
BLACKHORN=mat('角尖','392824',.32)
RAWHIDE=texture(mat('生牛皮','854125'),(1,3,3),9,.357,.002)
THATCH=family('车篷草帘','936d44 876443 ae8954 735134 88633e 9c7241',
              lambda k,c:texture(mat(k,c),(5,1,1),8,.52,.0047))
AXLE=texture(mat('车轴','4f3326'),(4,1,4),3,.229,.003)
ASH=family('榆木','aa7148 965d3b 7e5234 59351e',wood)
PAD=mat('皮革衬','472820')
PACKCLOTH=family('鞍袋','4b5c5a 943c24 693e31 977145 373c3f',
              lambda k,c:texture(mat(k,c),(.5,1,2),27,.302,.001))

def distance_route(p,yaw,v,k=0):
    def along(t):
        d=t*v
        h=yaw+k*d
        w=V(((sin(h)-sin(yaw))/k,(cos(yaw)-cos(h))/k,0)) if abs(k)>1.e-5 else rz(yaw)@X*d
        return tr(V(p)+w,h)
    return along

def wheel(root,side,y,r,v,phase=0.,n=18,cart=True):
    g=Mesh()
    # Irons wrap a segmented wooden felloe with a boss at every other spoke.
    for j in range(n):
        a=(j+.5)*tau/n
        pt=V((cos(a),0,sin(a)))
        g.slab(ORIGIN,pt*(r-.044),.041 if cart else .036,.047,ASH[j%4])
        u=j*tau/n
        w=(j+1)*tau/n
        g.beam(V((cos(u),0,sin(u)))*(r-.047),V((cos(w),0,sin(w)))*(r-.047),.072,ASH[(j+2)%3],.076)
        for s in (-1,1):
            b=pt*(r-.054)+Y*(s*.039)
            g.ball(b,(.012,.008,.012),IRON,8,4)
    for s in (-1,1):
        g.hoop((0,s*.024,0),Y,r-.027,.017,HEART,n*3)
        g.tube((0,0,0),(0,s*.169,0),.127,FLAX[2],.091,n=18)
        g.hoop((0,s*.111,0),Y,.107,.014,IRON,18)
        g.tube((0,s*.168,0),(0,s*.176,0),.063,HEART,n=14)
        g.tube((0,s*.175,0),(0,s*.183,0),.031,BRONZE,n=14)
    g.rings([[(cos(a)*rad,w,sin(a)*rad) for a in points(0,tau,n*4)[:-1]]
             for rad,w in ((r-.029,-.044),(r,-.042),(r,.042),(r-.029,.044),(r-.029,-.044))],IRON,False)
    ob=g.out("辋毂 · 木轮",(0,y*side,r),root)
    for f in (1,END):
        key(ob,f,rotation_euler=(0,phase+seconds(f)*v/r,0))
    linear(ob)
    return ob

def barrow(p,yaw,speed=.885,idx=5018,start=0,fine=True,animal=False):
    section('40  独轮车   ·   A single rolling wheel')
    root=place("独轮小车",distance_route(p,yaw,speed),step=3)
    r=.532
    wheel(root,0,0,r,speed,start*speed/r,16,False)
    # Both axle ends are carried by the same tilting frame.
    base=obj("车身 · 梁架",p=(0,0,r),parent=root)
    g=Mesh()
    g.tube((0,-.608,0),(0,.608,0),.061,HEART,n=15)
    for s in (-1,1):
        g.box((0,s*.208,.018),(1.879,.084,.136),ASH[0])
        g.box((0,s*.545,.018),(1.856,.085,.109),ASH[3])
        for j in range(9):
            x=(j-4)*.211
            g.box((x,s*.383,.106),(.203,.49,.055),TEAK[j%5])
        for x in (-.63,-.35,0,.35,.63):
            g.box((x,s*.159,.344),(.053,.044,.632),FLAX[2])
        g.box((0,s*.153,.623),(1.461,.066,.063),ASH[1])
        g.tube((-.742,s*.17,.616),(-.948,s*.211,.051),.042,FLAX[2])
        g.tube((.742,s*.17,.616),(.948,s*.211,.051),.042,FLAX[2])
        g.cord([(-1.823,s*.334,.314),(-1.324,s*.318,.249),(-.776,s*.383,.047)],
               (.034,.043,.051),ASH[2],8)
        g.tube((.674,s*.355,.041),(1.489,s*.246,.341),.042,FLAX[3],.031,8)
        for x in (-.614,.608):
            g.tube((x,s*.514,.02),(x-.23,s*.546,-.359),.033,ASH[2],n=7)
        for j in range(3):
            x=(j-1)*.558
            if s==1 and j==1:
                bazaar.basket(g,(x,s*.41,.144),.249,.372,-1,True,1)
            else:
                for k in range(1+int((j+s)%3==0)):
                    g.ball((x,s*.386,.326+.314*k),(.275,.224,.18),STRAW[(j+s+k)%4],12,8)
                for side in (-1,1):
                    g.cord([(x+.132*side,s*.644,.041),(x+.132*side,s*.616,.391),
                        (x+.132*side,s*.357,.611+.211*((j+s)%3==0)),(x+.132*side,s*.157,.617)],.013,LINE,6)
    for i in range(11):g.box(((i-5)*.134,0,.673),(.123,.369,.048),TEAK[i%5])
    for a in (-.737,0,.737):
        g.box((a,0,.705),(.089,.443,.043),HEART)
    if animal:
        wrap_load(base,animal)
        # Crossbar joining the two front rails. The traces run outside
        # the animal's haunches and the tail swings freely between them.
        g.tube((1.473,-.411,.337),(1.473,.411,.337),.032,ASH[1],n=12)
        for s in (-1,1):
            g.hoop((1.474,.344*s,.337),Y,.058,.011,IRON,18)
            for j in (-1,0,1):
                g.hoop((1.474,.246*s+.019*j,.337),Y,.041,.009,HEMP,18)
    g.out("木栏与驮包",parent=base,bevel=.0033)
    def pitch(t):return .012+.011*sin(4*pi*(t+start)*speed+.32)
    animate(base,every(2),lambda t:(None,(0,pitch(t),0)))
    def push(t):
        u=t+start
        s=t*speed
        grips={i:hold(ry(pitch(t))@V((-1.527,.331*i,.271))+V((1.897,0,r)),(1,0,-.156)) for i in (-1,1)}
        return stepping(t,s,phase=.119+start*speed/(1.073 if animal else 1.),span=1.073,running=False,hands=grips,pitch=.148,reach=.325)
    human(idx,(-1.897,0,0),parent=root,name="推车",role="tow",pose=push,frames=every(2 if fine else 3),
          hat='scarf' if animal!=2 else 'hair',dye=DYE[8 if animal!=2 else 10],fine=fine,beard=1)
    if animal:
        harness(p,yaw,speed,start,root,pitch,r,animal)
        return root
    def haul(t):
        q=(t+start)*speed/1.08+.381
        h,w,c,a=stride.rhythm(q)
        return stepping(t,t*speed,phase=.381+start*speed/1.08,span=1.08,running=False,
                pitch=.054+.248*cos(1.463*t),reach=.322,
                hands={s:hold((.021,s*.326,h+.074+.031*c),(1,0,.107)) for s in (-1,1)})
    human(idx+1,(1.989,0,0),parent=root,name="拉车",role="tow",pose=haul,frames=every(2 if fine else 3),
          hat='hair',dye=DYE[12],fine=fine)
    for s in (-1,1):
        def pull(t):
            a=ry(pitch(t))@V((1.391,s*.259,.306))+Z*r
            b=haul(t)['hands'][s][0]+1.989*X
            return sag(a,b,.013,8)+[b+X*.086-Z*.057,b+X*.114-Z*.19]
        moving_cord('曳车绳',root,every(2),pull,.019,HEMP)
    return root

def wrap_load(base,number):
    """Soft rain sheet tied down on both sides of the wheel.
    No symbols or conjectured identity of the cargo are added.
    """
    cloth=Mesh()
    m=texture(mat("苫布"+str(number),"bca37b" if number==1 else "9e8869",.89),
              stretch=(1,1.38,1.24),freq=26,contrast=.159,bump=.00089)
    def shape(x,u,trim=0.):
        a=abs(u)
        s=copysign(1,u)
        q=exp(-((x-.411)/.058)**2)+exp(-((x+.423)/.057)**2)
        fold=sin(x*24+number*.8+u*2.139)+.422*cos(x*37-3*u)
        ox=(.879+.014*fold*a)*x
        if a<=1:
            y=(.664-.009*q)*u
            z=.928+.013*cos(x*3.98+.35*u)+.009*fold-.034*a*a-.071*a**8-.031*q
        else:
            d=a-1
            y=s*(.664-.009*q+(.033+.016*fold-.029*q)*sin(d*pi)-.01*d)
            drop=(.429 if number==1 else .519)+.047*cos(7*x+s)+.037*cos(4*x+s)-.054*x**4
            z=.928+.013*cos(x*3.98+.35*u)+.009*fold-.105-.031*q-drop*d
        return V((ox,y+s*trim*min(1,a),z+trim*clamp(2-a)))
    xx=points(-1,1,58)
    uu=points(-2,2,48)
    cloth.shell([[shape(x,u) for u in uu] for x in xx],m,True,True)
    for s in (-1,1):
        side=s*1.914
        cloth.cord([shape(x,side,.005) for x in xx],.005,FLAX[2])
        cloth.cord([shape(x,s*2) for x in xx],.009,m)
        cloth.cord([shape(s,u) for u in uu],.008,m)
        edge=[shape(s,u) for u in points(-1,1,24)]
        hem=[v+V((.036*s*cos(k*pi/6),0,-.18-.064*cos(k*.514))) for k,v in enumerate(edge)]
        cloth.shell([edge,hem],m,True,s==1)
        cloth.cord(hem,.008,m)
    for x in (-.423,.411):
        tie=[shape(x,u,.015) for u in uu]
        for s in (-1,1):
            low=V((x*.88,s*.577,.029))
            knot=V((x*.88,s*.648,.182))
            cloth.cord([tie[0 if s<0 else -1],knot,low],.014,HEMP)
            cloth.hoop(knot,Y,.031,.009,HEMP,13)
            cloth.cord([knot,knot+V((-.046,.029*s,.018)),knot+V((-.068,.036*s,-.072))],.01,HEMP)
        cloth.cord(tie,.014,HEMP)
    cloth.out("苫布 · 双索",parent=base)

def harness(p,yaw,speed,start,root,pitch,radius,number):
    """Bridge market cart. 两股挽绳绕开后蹄，从车前横木连到胸带。
    Distances are measured in the wheel frame. Each cut shares the
    animal's absolute gait phase with the matching hoof beats.
    """
    h=.955 if number==1 else .923
    idx=16 if number==1 else 24
    lead=2.674
    initial=V(p)+rz(yaw)@X*lead
    animal,_=trv.donkey(idx,initial,yaw,height=h,speed=speed,start=start,loaded=False,full=True)
    animal.name="挽驴"+str(number)
    back=next(c for c in animal.children if c.name.startswith("鞍鞯"))
    horse=Mesh()
    ring=V((.37,.277,1.001))
    for s in (-1,1):
        eye=V((ring.x,ring.y*s,ring.z))
        horse.cord([(.219,0,1.339),(.278,.141*s,1.273),(.331,.222*s,1.168),eye,
                    (.531,.187*s,.984),(.604,.121*s,.973),(.624,0,.963)],
                   (.031,.034,.038,.044,.043,.045,.048),PAD,10)
        horse.cord([(.355,.247*s,1.115),(.378,.306*s,1.011),(.524,.229*s,.998),
                    (.626,.148*s,.973),(.657,0,.963)],.012,RAWHIDE,7)
        horse.cord([(-.215,.275*s,.968),(.007,.295*s,.987),eye],.021,RAWHIDE,8)
        horse.hoop(eye,Y,.052,.012,BRONZE,20)
        horse.ball(eye+V((.063,s*.029,.006)),(.014,.009,.014),BRONZE,8,6)
    horse.out("胸带 · 铜环",parent=back)
    for s in (-1,1):
        def draw(t):
            q=(start+t)*speed/(h*pack.F)+idx*.463
            # The first and last points lie on the inner edge of the
            # iron hoop and on the bronze harness ring respectively.
            a=ry(pitch(t))@V((1.524,.344*s,.337))+Z*radius
            b=X*lead+(pack.trunk_shift(q)+V((ring.x-.047,ring.y*s,ring.z)))*h
            sweep=sag(a,b,.016+.005*cos(q*4.31+s),17)
            return [u+Y*(s*.044*sin(pi*k/17)) for k,u in enumerate(sweep)]
        moving_cord('车挽索',root,FRAMES,draw,.0175,HEMP,8)
    root['lead_animal']=animal.name
    root['start_time']=start
    root['advance']=speed
    root['stride']=h*pack.F*pack.P/FPS
    root['yoke_x']=lead

def girth(g,sections,col,n=22):
    g.rings([[(x,w*cos(a),z+h*sin(a)) for a in points(0,tau,n)[:-1]]
             for x,z,w,h in sections],col)
def eye(g,p,s,size):
    for xyz,ratio,m in [((0,0,0),(.061,.016,.034),PAD),((.011,.009*s,0),(.029,.017,.024),pack.EYE),
                        ((.018,.0244*s,.009),(.005,.004,.005),PAPER)]:
        g.ball(V(p)+V(xyz)*size,V(ratio)*size,m,13,7)
    g.cord([V(p)+V(v)*size for v in [(-.051,.003*s,.009),(-.022,.014*s,.032),
                  (.011,.019*s,.034),(.068,0,.017)]],[.004,.008,.009,.004],BLACKHORN,6)
def gait(s,t,length,duration,camel):
    return (t/duration + .5*(s>0))%1

def walklegs(t,speed,phase,m,camel=False):
    # Walk for oxen, lateral pacing for a Bactrian camel. Heel
    # position is locked to the road through the full stance interval.
    g=Mesh()
    period=(1.98 if camel else 1.64)
    q=t/period+phase
    offset=motion(t,speed,phase,camel)
    for s in (-1,1):
        for fore in (-1,1):
            ph=(q+.5*(s>0)+(.091 if camel else .249)*(fore>0))%1.
            dx,dy,dz,tilt=stride.step(ph,speed*period,1)
            air=sin(pi*clamp((ph-.577)/.423))
            cx=(.646 if fore>0 else -.719) if camel else (.621 if fore>0 else -.638)
            hoof=V((cx+dx,s*(.204+.016*air),dz+.021*air))
            m0=ry(tilt)
            ank=hoof+m0@V((-.043,0,.153 if camel else .132))
            hip=offset+V((.553 if fore>0 else -.563,s*(.213 if camel else .181),1.389 if camel else 1.012))
            k=pole_joint(hip,ank,(1 if fore>0 else -1,.051*s,0),.66 if camel else .496,.65 if camel else .481)
            k.x+=(-.171 if fore>0 else .183)+(.031*fore*air)
            hock=V((k.x,k.y,k.z))
            thigh=mix(k,hip,.612)-X*.071*fore
            width=.955 if camel else 1.111
            def row(p,r,d):
                return [p+V((r*cos(a)*width,d*sin(a)*width,0)) for a in points(0,tau,13)[:-1]]
            sections=[row(ank,.058,.05),row(mix(ank,k,.211),.042,.039),row(mix(ank,k,.7),.051,.041),
              row(k,.073,.064),row(mix(k,thigh,.421),.098,.074),row(thigh,.139,.109),
              row(mix(thigh,hip,.714),.176,.147),row(hip,.173,.153),row(hip+Z*.122,.139,.109)]
            g.rings(sections[:3],WOOL[4] if camel else OX[2],False)
            g.rings(sections[2:],m,True)
            g.ball(ank,(.069,.061,.073),m,11,6)
            for d in (-1,1):
                def point0(z,x,rx,ry0):
                    return [hoof+m0@V((x+rx*cos(a),.041*d+ry0*sin(a),z)) for a in points(0,tau,11)[:-1]]
                g.rings([point0(.003,.037,.109,.041),point0(.026,.031,.115,.042),
                   point0(.073,-.005,.083,.038),point0(.139,-.034,.051,.021)],BLACKHORN if not camel else WOOL[5])
    return g

def motion(t,speed,phase,camel):
    beat=tau*(t/(1.98 if camel else 1.64)+phase)
    return V((.012*cos(2*beat+.42),(.052 if camel else .028)*sin(beat),
        (.034 if camel else .023)*cos(2*beat+.424)))

def tail(root,i,camel):
    def sweep(t):
        g=Mesh()
        high=1.67 if camel else 1.284
        x=-.82 if camel else -.79
        pts=[V((x-.154*sin(u*2.18),.176*sin(3.61*t+i-u*3.4)*u,high-u*(1.153 if camel else .963)))
              for u in points(0,1,24)]
        g.cord(pts,[.046-.026*u for u in points(0,1,24)],WOOL[2] if camel else OX[1],8)
        for j in range(8):
            g.cord([p+V((cos(j*.785),sin(j*.785),.031*sin(j)))*.038 for p in pts[-5:]]+
                [pts[-1]-Z*(.14+.042*cos(j))],[.021,.026,.022,.02,.014,.001],WOOL[5],6)
        return g
    shape_sequence("垂尾",root,every(3),sweep)


def oxhead(i,horn=True):
    g=Mesh()
    col=OX[i%5]
    girth(g,[(-.172,.001,.044,.081),(-.116,-.041,.176,.166),(-.041,-.053,.206,.207),
        (.085,-.107,.198,.204),(.173,-.143,.154,.178),(.284,-.192,.139,.156),
        (.333,-.257,.138,.114),(.414,-.271,.121,.063)],col)
    g.ball((.356,0,-.261),(.114,.178,.103),OX[3],18,11)
    g.ball((.403,0,-.252),(.087,.166,.069),PAD,18,11)
    g.ball((.281,0,-.326),(.158,.136,.072),OX[3],16,8)
    for s in [-1,1]:
        eye(g,(.114,s*.189,-.081),s,1.08)
        g.ball((.463,s*.092,-.232),(.027,.036,.021),BLACKHORN,11,6)
        g.cord([(.461,0,-.306),(.413,s*.123,-.318),(.335,s*.154,-.324),(.212,s*.129,-.299)],
            [.006,.007,.006,.003],BLACKHORN)
        if horn:
            hornpts=[(-.043,s*.126,.053),(-.035,s*.232,.099),(-.041,s*.347,.161),
                    (-.047,s*.433,.241),(-.016,s*.482,.332),(.066,s*.484,.448)]
            g.cord(hornpts[:-1],[.093,.083,.066,.047,.027],HORN,12)
            g.cord(hornpts[4:],[.027,.002],BLACKHORN,12)
        g.ball((-.122,s*.234,-.027),(.082,.164,.053),col,14,8,(s*.21,-.09,s*.42))
        g.ball((-.083,s*.274,-.025),(.062,.107,.036),PAD,14,7,(s*.17,-.11,s*.45))
        g.cord([(-.17,s*.091,.031),(-.021,s*.18,.047),(.126,s*.201,-.016),
                (.217,s*.151,-.166),(.249,s*.157,-.226)],.012,RAWHIDE,7)
        g.cord([(.193,0,-.011),(.238,s*.146,-.119),(.248,s*.161,-.243),(.216,0,-.341)],.015,LINE,8)
        g.hoop((.243,s*.164,-.203),Y,.038,.007,BRONZE,14)
    g.hoop((.394,0,-.342),Y,.061,.011,BRASS,18)
    for j in range(15):
        a=tau*j/15
        g.cord([(-.061,.059*cos(a),.141),(.043,.076*cos(a),.176+.011*sin(a)),(.142,.068*cos(a),.031+.02*sin(a))],
               (.027,.025,.004),WOOL[4],7)
    return g

def ox(parent,p,i,v,turn=0,phase=0,fine=True):
    root=obj('驾牛',p=p,parent=parent,r=(0,0,turn))
    col=OX[i%5]
    g=Mesh()
    girth(g,[(-.884,1.036,.068,.118),(-.791,1.038,.216,.249),(-.653,1.042,.311,.337),
        (-.371,1.024,.322,.346),(-.181,.971,.341,.345),(.081,.977,.371,.353),
        (.361,1.016,.358,.39),(.54,1.078,.339,.428),(.657,1.088,.292,.371),
        (.804,1.047,.236,.292),(.98,1.078,.178,.225),(1.081,1.099,.156,.137)],col,26)
    # Dewlap, a broad wooden yoke and the two rope eyes flanking the collar.
    g.ball((.827,0,.848),(.319,.134,.188),OX[3],19,9,(0,-.415,0))
    for s in (-1,1):
        g.cord([(.736,s*.025,1.367),(.791,s*.213,1.229),(.811,s*.258,1.05),(.838,s*.192,.904),
                (.867,s*.077,.728),(.861,0,.694)],.032,RAWHIDE,8)
        g.hoop((.813,s*.283,1.041),Y,.067,.013,BRONZE,16)
        g.cord([(.772,s*.216,1.385),(.713,s*.373,1.184),(.699,s*.422,.923),
                (.711,s*.334,.792)],(.04,.057,.05,.032),FLAX[1],8)
        g.hoop((.691,s*.414,.967),X,.066,.02,WARP,11)
        g.hoop((.691,s*.414,.931),X,.066,.02,WARP,11)
    g.cord([(.748,y,1.421-.183*abs(y)) for y in points(-.592,.592,27)],.053,FLAX[2],10)
    g.tube((.865,0,.728),(.887,0,.613),.012,WARP,n=7)
    g.lathe((.881,0,.543),[(.063,0),(.062,.016),(.047,.061),(.021,.096)],BRONZE,16)
    g.ball((.881,0,.539),(.019,.019,.021),BRASS,11,5)
    ob=g.out("牛身与轭",parent=root)
    drift=lambda t:motion(t,v,phase,False)
    move(ob,drift,2)
    hd=oxhead(i).out("牛首",parent=ob)
    def head(t):
        a=tau*(t/1.64+phase)
        return tr((1.059+.021*cos(2*a),.016*sin(a),1.087+.037*sin(2*a)),
                rf(.021*sin(a),.026+.099*cos(2*a+.41),.061*sin(a+.62)+.102*sin(t*.731+i)))
    follow(hd,head,every(2))
    shape_sequence("牛蹄 · 四拍",root,every(1 if fine else 2),lambda t:walklegs(t,v,phase,col))
    tail(ob,i,False)
    def space(t):return tr(p,turn)@tr(drift(t))
    return space,lambda t,s:space(t)@head(t)@V((.243,s*.164,-.203))
WARP=LINE

def covered(i):
    """Humped woven awning above the two large wheels, with a rear reed
    blind, six bindings, skirt fringe and spare beam below the floor."""
    r=Random(6013+i)
    g=Mesh()
    # Frame. The baggage deck is just above the hubs.
    for s in (-1,1):
        for k in (-1,1):
            g.box((s*1.248,k*.661,.501),(.094,.079,1.444),POST[2])
            g.box((s*1.248,k*.661,.319),(.113,.111,.041),BRONZE)
            g.box((s*1.248,k*.661,.831),(.113,.111,.077),HEART)
        g.box((0,s*.481,.123),(3.183,.174,.233),ASH[2])
        g.box((0,s*.687,.482),(2.821,.083,.122),HEART)
        g.box((0,s*.69,1.232),(2.721,.083,.106),HEART)
        g.box((0,s*.678,.783),(2.474,.046,.636),THATCH[(i+1)%4])
        for j in range(41):
            g.tube((1.21-j*.061,s*.714,.332),(1.21-j*.061,s*.714,1.226),.03,THATCH[(i+j*3)%5],n=5)
        for j in range(7):
            g.box(((j-3)*.427,s*.733,.82),(.067,.047,.987),POST[1])
        for j in range(28):
            y=-.63+.047*j
            g.tube((s*1.296,y,.387),(s*1.294,y,1.284),.022,THATCH[(i+j)%5],n=6)
        for h in (.461,.877,1.147):
            g.box((s*1.281,0,h),(.097,1.504,.062),HEART)
        g.tube((s*1.307,-.74,1.323),(s*1.307,.74,1.323),.089,STRAW[0],n=15)
        for y in (-.528,.517):
            g.hoop((s*1.307,y,1.323),Y,.098,.013,LINE,17)
    for j in range(13):g.box(((j-6)*.212,0,.286),(.209,1.532,.113),TEAK[j%5])
    for a in (-.821,-.439,.322,.647):g.box((a,0,-.143),(.091,1.481,.115),HEART)
    g.tube((0,-1.114,0),(0,1.114,0),.075,AXLE,n=16)
    def arch(x,a,k=0):
        fall=.246*smooth(abs(x),1.113,1.397)
        return V((x,(.801+k)*cos(a),1.245+(.693+k)*sin(a)-fall))
    for x in points(-1.486,1.486,9):
        g.cord([arch(x,a,-.067) for a in points(0,pi,24)],.055,HEART,8)
    g.shell([[arch(x,a) for a in points(0,pi,29)] for x in points(-1.49,1.49,28)],THATCH[i%5],True)
    for x in points(-1.494,1.494,67):
        g.cord([arch(x,a,.011) for a in points(0,pi,25)],.026,r.choice(THATCH),6)
        for d in (-1,1):
            a=arch(x,0 if d>0 else pi,.011)
            g.tube(a,a+V((r.uniform(-.031,.031),d*.014,-r.uniform(.217,.342))),.024,r.choice(THATCH),.015,5)
    for x in points(-1.511,1.511,7):
        g.cord([arch(x,a,.049) for a in points(0,pi,29)],.029,ASH[3],8)
    for a in (.336,.961,1.571,2.169,2.803):
        g.cord([arch(x,a,.047) for x in points(-1.573,1.573,34)],.023,LINE,7)
    if i%2:
        for d in (-1,1):
            h=.914
            for j in range(68):
                y=-.795+j*.0235
                u=.045*sin(2*pi*j/17)
                g.cord([(1.519*d,y,1.428),(1.573*d,y,1.245),(1.591*d,y+.01,h+u)],(.014,.015,.009),r.choice(THATCH),5)
                if j%3==0:g.tube((1.578*d,y,1.194),(1.601*d,y,h+u-.036),.009,STRAW[j%4],.004,5)
            g.tube((1.571*d,-.801,1.315),(1.571*d,.801,1.315),.032,ASH[2])
    else:
        for d in (-1,1):
            for j in range(12):
                x=-1.515+j*.213
                g.cord([arch(x+t*.667,a if d>0 else pi-a,.069) for t,a in zip(points(0,1,22),points(0,pi,22))],.014,LINE,6)
    for d in (-1,1):
        for x in (-.931,.842):
            g.cord([(x,d*.751,.688),(x-.279,d*.818,.861),(x-.538,d*.851,1.121)],.026,WARP,6)
        junk.lash(g,(-1.258,d*.663,.697),(-1.258,d*.663,.774),.081,HEMP,5,.011)
    return g

def wagon(i,p,yaw=pi,v=.761,k=.022,start=0,tandem=True,fine=True):
    section('41  牛车   ·   Covered cart')
    r=.894
    root=place("双轮车",distance_route(p,yaw,v,k),step=2)
    for s in (-1,1):
        wheel(root,s,.931,r,v*(1.-.931*s*k),start*v/r,20)
    driver,bridle=ox(root,(3.11,0,0),i,v*hypot(1,k*3.11),atan(3.11*k),start/1.64,fine)
    def tilt(t):
        h=(driver(t)@V((.704,0,.936))).z
        return atan2(.936-h,3.823)
    base=covered(i).out("苇篷车舆",(0,0,r),root)
    animate(base,every(2),lambda t:(None,(0,tilt(t),0)))
    for d in (-1,1):
        a=V((1.11,d*.533,.124))
        b=V((.723,d*.417,.923))
        def shaft(t):
            g=Mesh()
            st=ry(tilt(t))@a+Z*r
            end=driver(t)@b
            pts=[mix(st,end,u)+Y*(d*.073*sin(pi*u))+Z*.022*sin(pi*u) for u in points(0,1,14)]
            g.cord(pts,.055,FLAX[1],9)
            junk.lash(g,pts[-3],pts[-1],.062,HEMP,7,.013)
            g.hoop(pts[-1],Y,.061,.017,IRON,14)
            return g
        shape_sequence('车辕随步',root,every(2),shaft)
    if tandem:
        driver2,lead=ox(root,(5.753,.211,0),i+2,v*hypot(1-.211*k,k*5.753),
                        atan(5.753*k/(1.-.211*k)),start/1.64+.389,fine)
        for d in (-1,1):
            def trace(t):
                a=driver(t)@V((.748,d*.577,1.302))
                b=driver2(t)@V((.73,d*.429,1.017))
                return sag(a,b,.127+.026*sin(t*2+d),19)
            moving_cord("前牵",root,every(2),trace,.016,HEMP,7)
    else:
        lead=bridle
    # A foot driver on the near side of the yoke with the lead in hand.
    x=4.4 if tandem else 2.97
    y=1.03
    sp=v*hypot(1.-k*y,k*x)
    rad=atan(k*x/(1.-k*y))
    def steer(t):
        q=(t+start)*sp/1.059
        h,w,c,a=stride.rhythm(q)
        return stepping(t,sp*t,running=False,span=1.059,phase=sp*start/1.059,
              hands={-1:hold((.419,-.278,h+.207+.061*a),(1,0,-.133))},pitch=.063,yaw=-.353+.166*cos(q*tau))
    o=human(5300+i,(x,y,0),rad,root,hat='scarf',role='street',dye=DYE[(i+5)%14],
          name="牵车",pose=steer,frames=every(2 if fine else 3),fine=fine)
    def track(t):
        a=lead(t,1)
        b=V((x,y,0))+rz(rad)@steer(t)['hands'][-1][0]
        return sag(a,b,.221+.035*sin(t*3.526),17)+[b-.094*X-.061*Z,b-.131*X-.288*Z]
    moving_cord("牵牛索",root,every(2),track,.012,LINE)
    return root

