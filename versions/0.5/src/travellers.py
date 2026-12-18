"""Road traffic. Heights are measured at the road. The feet use the exact
distance travelled by the root. Loads, shafts and riders follow the body,
never a screen-space animation. +X is forwards, Y is the animal's left."""
from direction import *
from paint import *
import milieu as env
import caravan as pack
import spring, stride, traffic
from figure import human, hand, hold, point
from players import state, stepping
from bazaar import basket

COATS=[pack.FUR]+[texture(mat('驴毛 '+str(i),col),(1,12,7),3.61,.226,.001,2,True)
    for i,col in enumerate(('705445','ad9380','54433a','846a5d'))]
FUEL=family("杂货","3e342d 4a3c37 584b41 332f2e 514033")
PLAIT=texture(mat('篾筐底','6b5038'),(1,1,4),14,.4,.002)

def hamper(side,index,full=True):
    # Split bamboo, alternating under and over the upright ribs.
    g=Mesh()
    rand=Random(index*37+side*87)
    def pos(a,h,delta=0.):
        c=cos(a)
        s=sin(a)
        return V(((.276+.04*h+delta)*(1 if c>0 else -1)*abs(c)**.59,
                  (.158+.03*h+delta)*(1 if s>0 else -1)*abs(s)**.61,.461*h))
    n=48 if full else 24
    g.rings([[pos(a,h,-.012) for a in points(0,tau,n)[:-1]]
              for h in (0,.33,.8,1,.978)],PLAIT)
    for j in range(24):
        a=j*tau/24
        g.tube(pos(a,0),pos(a,1),.0093,STRAW[(j+1)%3],n=5)
    for j in range(17 if full else 9):
        h=(j+.5)/(17 if full else 9)
        g.cord([pos(a,h,.005+.006*cos(12*a+pi*j)) for a in points(0,tau,n)[:-1]],
               .012 if full else .016,STRAW[(j*3)%4],5,closed=True)
    for h in (.011,.176,.79,1):
        g.cord([pos(a,h,.012) for a in points(0,tau,n)[:-1]],.017,LINE if h<.995 else BAMBOO,6,closed=True)
    for j in range(32 if full else 17):
        px=rand.uniform(-.258,.258)
        py=rand.uniform(-.11,.11)
        g.ball((px,py,.455+.083*(1-abs(px)/.27)+rand.uniform(-.013,.036)),
           (rand.uniform(.04,.082),.042,rand.uniform(.047,.096)),rand.choice(FUEL),
           6,4,(rand.uniform(-1,1),rand.uniform(-1,1),rand.uniform(-1,1)),False)
    for x in (-.205,.205):
        g.cord([(x,-side*.34,.526),(x,-side*.17,.545),(x,0,.605),
                (x,side*.162,.498),(x,side*.181,.331),(x,side*.164,.023),
                (x,side*.121,-.015),(x,-side*.116,-.015),(x,-side*.179,.012),
                (x,-side*.187,.429)],.013,HEMP,7)
    return g

def walk_path(p,yaw,speed):
    return lambda t:tr(V(p)+(rz(yaw)@X)*speed*t,yaw)

def donkey(index,p,yaw=pi,*,height=1.,speed=pack.F,start=0.,loaded=True,full=False,travel=None,rider=False):
    section('24  驮畜   •   Pack train')
    route=travel or walk_path(p,yaw,speed)
    root=place('驮驴 · '+str(index),route,step=3)
    root.scale=(height,)*3
    rate=speed/(height*pack.F)
    dt=start*rate+index*.463
    # Non-integral cycles are evaluated in local film time without
    # rounding the stride length or translating the contact hoof.
    time=lambda t:t*rate+dt
    sample=every(1 if full else 2)
    prev=pack.FUR
    pack.FUR=COATS[index%len(COATS)]
    saddle=pack.body().out("鞍鞯",parent=root)
    head=pack.poll(saddle)
    animate(saddle,sample,lambda t:(pack.trunk_shift(time(t)),None))
    def neck(t):
        p,e=pack.nod(time(t))
        e.z+=.153*sin(1.367*(start+t)+index)
        e.y+=.073*cos(2.117*(start+t)+index)
        return p,e
    animate(head,sample,neck)
    shape_sequence("四蹄 · 踏地",root,sample,lambda t:pack.legset(time(t)))
    pack.FUR=prev
    shape_sequence("扫尾",saddle,every(3),lambda t:pack.tail(time(t)))
    if loaded:
        for d in (-1,1):
            hamper_ob=hamper(d,index,full).out('竹篓',parent=saddle)
            animate(hamper_ob,every(2),lambda t:((0,d*.461,.762+.009*sin(time(t)*9.42+d*.55)),
                                        (d*.024*cos(time(t)*4.71),.021*sin(time(t)*9.42),0)))
    def ring(t,s):
        return pack.trunk_shift(time(t))+neck(t)[0]+neck(t)[1].to_matrix()@V((.212,.103*s,-.185))
    if rider:
        seated(saddle,index,time,neck,full)
    return root,lambda t,s:(route(t)@(ring(t,s)*height))

def seated(saddle,i,time,neck,full):
    g=Mesh()
    g.ball((0,0,1.274),(.267,.205,.088),pack.LITTER,18,9)
    g.ball((-.17,0,1.329),(.064,.21,.093),HEART,12,8,(0,-.164,0))
    for s in (-1,1):
        g.cord([(-.167,s*.158,1.265),(.082,s*.236,1.139),(.23,s*.343,.863)],.022,pack.JAC,7)
        g.hoop((.23,s*.344,.772),Y,.101,.012,BRONZE,16)
    g.out("鞍座",parent=saddle)
    def seat(t):
        a=time(t)*tau*FPS/pack.P
        return state(t,pitch=.084+.049*sin(a*2),lean=.037+.045*cos(a*2),
            yaw=.369*sin(.93*t+i),height=1.421,dx=-.072,dy=.012*cos(a),
            feet={s:(.157,s*.358,.684,.075,0,s*.318) for s in (-1,1)},
            hands={s:hold((.319,s*.123,1.567+.036*sin(a*2)),(1,0,-.42)) for s in (-1,1)})
    rider=human(3200+i,parent=saddle,name="骑驴",role='street',hat='cap' if i!=5 else 'straw',scale=1.,dye=DYE[10 if i!=5 else 4],
                pose=seat,frames=every(2),fine=full)
    for s in (-1,1):
        def rein(t):
            a=neck(t)[0]+neck(t)[1].to_matrix()@V((.212,s*.103,-.185))
            b=seat(t)['hands'][s][0]
            return [mix(a,b,u)+V((0,s*.071,-.109))*sin(u*pi) for u in points(0,1,16)]
        moving_cord("马缰",saddle,every(2),rein,.009,pack.JAC,6)
    return rider

def drover(i,p,yaw=pi,speed=pack.F,offset=0.,fine=False,rod=True,lead=None,scale=1.):
    section('25  赶脚  ·  Drover')
    def action(t):
        q=(t+offset)*speed/(scale*1.04)+.209
        h,w,a,b=stride.rhythm(q)
        handpos=V((.218+.092*a,-.29,h+.203+.075*b))
        d=V((.773,.084,.676-.143*a)).normalized()
        return stepping(t,(t+offset)*speed/scale,running=False,phase=.209,span=1.04,
            pitch=.103+.097*sin(.91*t),yaw=-.29+.197*sin(1.21*t+i),hands={
            -1:hold(handpos,d)} if rod else ({-1:hold((.044,-.351,h+.11),(-1,0,0))} if lead else None))
    body=human(i,p,yaw,hat="straw" if rod else "scarf",name="赶脚人",scale=scale,dye=DYE[8 if rod else (3 if i==3354 else 6)],
        role='street',beard=1,pose=action,frames=every(2 if fine else 3),fine=fine)
    pt=lambda t:V(p)+rz(yaw)@X*speed*t
    move(body,pt,3)
    if rod:
        g=Mesh()
        g.tube((0,0,-.48),(0,0,1.08),.017,BAMBOO,.009,8)
        for z in (-.491,.94,.971):
            g.tube((0,0,z),(0,0,z+.021),.018,LINE,n=7)
        g.cord([(0,0,.984),(.101,-.086,.986),(.168,-.113,.767),(.19,-.121,.516)],.009,HEMP)
        stick=g.out('赶脚竹杖',parent=body)
        def matrix(t):
            a,_,d=action(t)['hands'][-1]
            return tr(a,align(ORIGIN,d).to_matrix())
        follow(stick,matrix)
    if lead:
        def rope(t):
            a=lead(t,-1)
            b=pt(t)+rz(yaw)@(action(t)['hands'][-1][0]*scale)
            return sag(a,b,.18+.031*sin(t*4),14)+[b+V((0,.02,-.23))]
        moving_cord('牵驴索',None,every(2),rope,.012,LINE,6)
    return body


def litter(idx,p,yaw,speed=.887,start=0,decorated=False,fine=True,travel=None):
    """Two bearers. The poles sit at the same shoulder sockets held by the
    fingers. Mean height supports the carriage, the difference pitches it."""
    section('26  肩舆  ·  On the poles')
    forward=travel or walk_path(p,yaw,speed)
    def pace(t):
        if NAME!='sedan' or idx!=3151:return t
        # Shorten the stride without sliding planted feet. The carried
        # frame and both shoulder sockets share one distance function.
        return t-.237*ramp(t,1.764,3.419,4.926,6.939)
    root=place('抬轿',lambda t:forward(pace(t)),step=2)
    half=1.386
    def pose(k,t):
        phase=(pace(t)+start)*speed/1.024+.05*k*(1.-ramp(t,1.882,3.563,5.386,6.996) if NAME=='sedan' else 1.)
        h,w,a,b=stride.rhythm(phase)
        grips={s:hold((.378,s*.219+.61*w,h+.518),(1,0,-.041)) for s in (-1,1)}
        return dict(hips=(0,w*.61,h),feet=stride.pair(phase,1.024),
            hands=grips,lean=(.017*b,.143-.034*a,.007*a),
            elbows={s:(-.48,.32*s,-1) for s in (-1,1)},
            nod=(.028*a,.127+.041*a,.089*sin((start+t)*1.2+idx+k)))
    def bearing(k,t):
        x,y,z=pose(k,t)['hips']
        return V((k*half+.025,y,z+.524))
    for k in (-1,1):
        human(idx+(k>0),(half*k,0,0),parent=root,hat="scarf" if k>0 else 'cap',
            name="舆夫",role="street",pose=lambda t:pose(k,t),frames=every(2 if fine else 3),fine=fine,
            dye=DYE[(idx+4*k)%14],beard=0 if k<0 else 1)
    for d in [-1,1]:
        def shaft(t):
            a,b=bearing(-1,t),bearing(1,t)
            return [mix(a,b,u)+V((0,d*(.219+.16*ramp(u,.114,.297,.703,.886)),
                     -.046*ramp(u,.112,.387,.613,.888))) for u in points(-.197,1.196,43)]
        moving_cord('轿杠',root,every(2),shaft,.035,FLAX[2],9)
        for k in [-1,1]:
            def band(t):
                a,b=bearing(-1,t),bearing(1,t)
                u=.5+k*.154
                return [mix(a,b,u)+V((0,d*.38,.002)),mix(a,b,u)+V((0,d*.362,-.15)),
                        mix(a,b,u)+V((0,d*.321,-.551))]
            moving_cord('轿杠吊带',root,every(2),band,.033,HEART,7)
    sedan=pack.chair().out('篾帘 · 小轿',parent=root)
    def bob(t):
        a,b=bearing(-1,t),bearing(1,t)
        return (anchor(a,b)-Z*.136,(.024*sin(5.34*(start+t)+idx),
             -atan2(b.z-a.z,2*half),atan2(b.y-a.y,2*half)))
    animate(sedan,every(2),bob)
    g=Mesh()
    for k in (-1,1):
        for d in (-1,1):
            for h in (-.41,-.39,-.36,.106,.136,.156):
                g.hoop((k*.429,d*.354,h),Z,.069,.014,HEMP,16)
            g.ball((k*.45,d*.367,.593),(.039,.03,.045),BRONZE)
    g.out('绳结',parent=sedan)
    if decorated:
        g=Mesh()
        r=Random(594)
        for i in range(27):
            a=i*2.4
            base=V((.417*cos(a),.382*sin(a),.49))
            drift=spring.unit(a)
            high=r.uniform(.61,.912)
            stem=[base,base+Z*.306,base+drift*.121+Z*(high*.77),base+drift*.233+Z*high]
            g.cord(stem,(.014,.012,.009,.004),spring.TWIG,6)
            for j in range(4):
                q=mix(stem[2],stem[3],(j+.3)/4)+spring.unit(a+j*2.48)*.081
                g.tube(stem[2],q,.006,spring.RIND[1],.002,5)
                spring.patch(g,q,a+j,.108,9,.206,spring.WILLOW)
                if (j+7*i)%4==0:spring.patch(g,q+Z*.033,a+j,.044,6,.422,spring.BLOSSOM)
        for u in (-1,1):
            g.cord([(u*.46,-.418,.646),(u*.529,0,.771),(u*.46,.418,.646)],.019,pack.JAC,8)
        ob=g.out('轿上柳条',parent=sedan)
        spring.gust(ob,.188,110)
    return root

def porter(i,p,yaw,v,start=0,style=0,fine=False,scale=1.,travel=None):
    n=round(1.074*FPS*scale/v)
    dur=n/FPS
    dist=v*dur/scale
    ph=i*.413+start/dur
    yielding=i==7544 and NAME=='outside'
    def sidestep(t):
        return -.731+1.141*smooth(t,.912,3.518)-.41*smooth(t,3.872,5.937)
    frames=every(1) if yielding else samples(1,1+n,2 if fine else 3)
    def strain(t):
        q=t/dur+ph
        a,b=traffic.yoke_pose(q)
        grips={1:hold(a+b@V((.391,-.008,-.014)),b@V((1,0,-.084)))}
        pose=stepping(t,t*v/scale,phase=ph,span=dist,running=False,pitch=.16,
                    reach=.031,yaw=.018-.099*sin(q*tau),hands=grips)
        if yielding:
            for side,(x,y,z,r) in pose['feet'].items():
                u=(q+.5*(side<0))%1
                at=t+(.2885-u)*dur
                mark=mix(sidestep(at),sidestep(at+dur),smooth(u,.577,1.))
                pose['feet'][side]=(x,y+(mark-sidestep(t))/scale,z,r)
            yield_to=ramp(t,2.19,2.941,3.782,4.838)
            invite=smooth(t,2.8,3.807)
            q=V((.344-.394*invite,-.433-.201*invite,1.337-.178*invite))
            pose['hands'][-1]=hand(mix(pose['hands'][-1][0],q,yield_to))
        return pose
    ob=human(i,name='挑担',scale=scale,hat="cap" if i%2 else "scarf",role='walk',dye=DYE[(i*3+1)%14],
            frames=frames,cycle=not yielding,pose=strain,fine=fine)
    traffic.baggage(ob,i%14,frames,lambda t:t/dur+ph,style)
    if yielding:
        travel=lambda t:tr(V(p)+rz(yaw)@V((v*t,sidestep(t),0.)),yaw)
    follow(ob,travel or walk_path(p,yaw,v),every(2))
    return ob

