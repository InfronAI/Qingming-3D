"""At the four openings. The stone-lined cavity descends below the paving.
Loads, bails and fingers follow the same samples. Droplets leave the rim
with its instantaneous velocity and then fall in world space.
"""
from direction import *
from paint import *
from players import human, state, hand, hold, stepping, point
import town, junk, bazaar, spring, milieu as env

ROCK=family('井栏石','95846f 9d8972 8b7a66 867967 746855 c1b095',
            lambda k,c:texture(mat(k,c),(.4,1,1),17,.393,.006,3))
BASE=mat('井底','26302b')
WATER=mat('井水','456e68',.102,.157)
WET=mat('水迹','73634e',.384)
LUMEN=mat('水珠','b4c7b0',.132,.153)
MOSS=mat('青苔','535537',.839)
BAND=mat('箍铁','554535',.354,.324)
WILLOW=family('提梁木','956335 a47547 804f2c 996032 8a5a34 987049 b38456',wood)
COTTON=texture(mat('井索','87643b'),(1,1,6),21,.463,.002)
Glint=mat('浮光','95ad91',.213)
LIP=.421
HANDLE=.622
PX=-36.913
PY=5.091
FLOOR=H+.071
ZERO=V((PX,PY,FLOOR))
def staves(seed=0,full=False):
    g=Mesh()
    r=Random(3711+seed)
    n=18
    for j in range(n):
        a,b=j*tau/n+.005,(j+1)*tau/n-.005
        top=LIP+r.uniform(-.004,.005)
        def stave(z,rad):
            return [(m*cos(t),m*sin(t),z) for m,t in ((rad,a),(rad,b),(rad-.016,b),(rad-.016,a))]
        g.rings([stave(z,rad) for z,rad in ((.004,.183),(.119,.198),(.342,.216),(top,.218))],
                r.choice(WILLOW),True,False)
        g.ball((.218*cos(a+.121),.218*sin(a+.121),.348),(.004,.004,.004),HEART,7,4)
    for z,rad in ((.078,.201),(.174,.211),(.35,.223)):
        g.rings([[(m*cos(t),m*sin(t),h) for t in points(0,tau,36)[:-1]]
                   for h,m in ((z-.012,rad-.009),(z-.011,rad),(z+.011,rad),
                         (z+.012,rad-.009),(z-.012,rad-.009))],BAND,False,False)
    for s in (-1,1):
        g.box((0,.21*s,LIP+.004),(.083,.043,.179),WILLOW[3])
        g.tube((0,s*.177,LIP+.045),(0,s*.258,LIP+.045),.022,BAND,n=12)
        g.hoop((0,.246*s,LIP+.045),Y,.034,.012,HEART,16)
        g.cord([(0,.243*s,LIP+.031),(.002,.232*s,.539),(.002,.197*s,.589),
                 (0,.132*s,HANDLE),(0,.062*s,HANDLE)],.014,BAND,9)
    g.tube((0,-.123,HANDLE),(0,.123,HANDLE),.029,WILLOW[1],n=15)
    for i,y in enumerate((-.057,-.046,-.035,-.023,-.01,0,.012)):
        g.hoop((0,y,HANDLE),Y,.033,.006,HEMP,16)
    g.tube((0,0,.018),(0,0,.046),.172,HEART,n=31)
    if full:g.tube((0,0,LIP-.075),(0,0,LIP-.053),.196,WATER,n=31)
    return g
    
def paving():
    section("51  井台  ·  Four mouths")
    g=Mesh()
    r=Random(77328)
    for s in (-1,1):
        for h in (-1,1):
            x,y=s*.607,h*.607
            g.box((x,y,-2.718),(1.378,1.378,.141),BASE)
            g.tube((x,y,-2.451),(x,y,-2.419),.537,WATER,n=36)
            for j in range(14):
                a=-.154-.179*j
                for d in (-1,1):
                    g.box((x+d*.546,y,a),(.139,1.075,.173),MOSS if j>10 else ROCK[j%5])
                    g.box((x,y+d*.546,a),(1.173,.139,.173),MOSS if j>9 else ROCK[(j+2)%4])
            for j in range(14):
                a=pi/2*(j%4)
                inward=V((cos(a),sin(a),0))
                tangent=V((-sin(a),cos(a),0))
                center=V((x,y,-.42-.177*(j%3)))+inward*.476+tangent*r.uniform(-.37,.37)
                for k in range(6):
                    g.ball(center+tangent*.026*k-Z*.008*sin(k),(.005,.043,.009+.012*r.random()),
                           MOSS,9,4,(0,0,a))
    for x in (-1.215,0,1.215):
        g.box((x,0,-.069),(.227,2.664,.296),ROCK[2])
        for y in (-1.218,0,1.218):
            g.box((x,y,.075),(.217,.21,.021),ROCK[1])
            for p in (.044,-.044):g.ball((x+p,y,.087),(.011,.011,.004),BAND,9,5)
    for s in (-1,1):
        for y in (-1.216,0,1.216):
            g.box((s*.61,y,-.057),(.979,.219,.272),ROCK[3 if y>0 else 1])
        for j,y in enumerate(points(-2.283,2.235,11)):
            for k,x in enumerate((1.523,1.919,2.318)):
                g.box((s*x,y,-.137),(.386,.402,.273),r.choice(ROCK))
        for j,x in enumerate(points(-1.118,1.118,5)):
            for y in (1.525,1.917,2.304):
                g.box((x,s*y,-.126),(.438,.381,.252),r.choice(ROCK))
        for j in range(37):
            x=s*r.uniform(1.436,2.373)
            y=r.uniform(-1.918,1.641)
            rad=r.uniform(.011,.037)
            g.ball((x,y,-.001),(rad,rad*1.117,.0023),WET,10,4)
    # The shaft must remain open beneath the staves.
    g.out("井口石缝与台沿",ZERO,bevel=.004)
    for j,(x,y,a) in enumerate(((-1.763,.237,-.112),(-1.83,-.269,.721),(-1.736,-1.773,-.952),
               (1.764,.726,.971),(-2.144,1.119,.766),(-1.617,1.194,.186),(.468,1.942,.391),(2.175,1.87,.76))):
        staves(j,j in (0,1,6)).out("待用木桶",ZERO+V((x,y,.001)),r=(0,0,a))
    g=Mesh()
    for y in (.519,1.253):
        junk.coil(g,(2.182,y,.023),.202,7,.013,HEMP)
    for i in range(3):
        junk.coil(g,(-2.207,-.907,.022+.027*i),.194,6,.011,HEMP)
    g.out('收绳',ZERO)
    
def draw(i,p,angle,offset,primary):
    section('52  汲水   ·  Hand over hand')
    fine=NAME in ('well','pail')
    # Local +X looks into an opening. The dipper starts below the water
    # line; after the last stroke the carrier draws the bucket across the
    # stone lip, turns his body and settles it on a separate paving block.
    def current(t):return t+offset if primary else .742*(t+offset)-1.025
    def sweep(u):return smooth(u,5.859,8.422)
    def stroke(u):
        return sum(smooth(u,.083+.837*j,.861+.837*j) for j in range(6))
    def pose(t):
        u=current(t)
        a=stroke(u)
        q=sweep(u)
        air=ramp(u,3.512,4.592,8.,8.554)
        sway=sin(4.44*u)*air
        x=.799-.011*a-.734*q+.013*sway
        y=.014-.022*cos(2.967*u)+(.519 if primary else -.501)*q
        z=-2.217+.401*a+.057*sin(pi*q)-.1875*smooth(u,7.232,8.733)
        # The final plane is at z=0. Stop oscillations on contact.
        settled=smooth(u,8.321,8.744)
        return tr((mix(x,.0,settled),mix(y,.533 if primary else -.531,settled),z),
            rf(.013*sway,.033*sin(pi*q*2)+.012*sway,.316*q*(1 if primary else -1)))
    grip=V((0,-.026,HANDLE+.031))
    def guide(t,d):
        u=current(t)
        a=sweep(u)
        handoff=smooth(u,5.221,6.092)
        load=pose(t)@grip
        beat=pi*(u-.076)/.837
        # One palm rises through each stroke as the other slides back.
        high=1.017+.166*d*cos(beat)+.051*smooth(u,4.252,5.041)
        free=max(0,sin(beat)*d)
        fold=.016+.063*free
        during=V((.697+.022*sin(beat)-.062*free,d*fold,high))
        contact=load+V((-.012*d,.031*d,.179+.069*d))
        return mix(during,contact,handoff)
    def pull(t):
        u=current(t)
        q=sweep(u)
        beat=pi*(u-.076)/.837
        lean=(.493-.093*sin(beat))*(1-q)+.272*q
        relax=smooth(u,8.872,9.936)
        s=1 if primary else -1
        free=smooth(u,10.214,11.875)
        turn=ramp(u,12.014,13.477,15.02,17.526)
        def fingers(d):
            pause=V((.227+.043*cos(u*2.86),d*.261,.968+.037*sin(u*1.88)+.204*turn*(d==1)))
            return hold(mix(guide(t,d),pause,free),(-.078,.217*d,1))
        return state(t,height=.737+.022*sin(2*beat)*(1-q)+.037*relax+.047*free,
                   pitch=.62+.172*(1-q)-.479*relax-.152*turn,yaw=s*(.536*q+.057)-.241*relax+.619*turn,
                   lean=lean-.052*relax-.163*free,turn=s*.947*q-.83*s*free,sway=-.112*s*q*(1.-free),
                   dx=.106*(1-q),dy=.077*s*q,
                   hands={d:fingers(d) for d in (-1,1)},
                   feet={d:(d*.071+.032,d*.178,.0,0,0,d*.224) for d in (-1,1)})
    frames=every(1 if fine else 4)
    carrier=human(i,p,angle,name="井边汲水",role='street',hat='scarf' if primary else 'hair',
             dye=DYE[8 if primary else 13],beard=0 if primary else 1,pose=pull,frames=frames,fine=fine)
    bucket=staves(i).out("出井 · 木桶",parent=carrier,bevel=.0027)
    follow(bucket,pose,frames)
    def twine(t):
        # Contacts exchange order at the pass between the two hands.
        # Continuous three-dimensional curve through one upright grip
        # and the one lower down. The free end is led to the outside.
        a,b=guide(t,-1),guide(t,1)
        if a.z>b.z:a,b=b,a
        base=pose(t)@grip
        height=clamp((b.z-a.z)*12)
        mid=(a+b)*.5
        a=mix(mid-Z*.031,a,height)
        b=mix(mid+Z*.031,b,height)
        pts=sag(base,a,.008,8)+[mix(a,b,v) for v in (.257,.503,.75,1.)]
        u=current(t)
        bend=1 if primary else -1
        q=sweep(u)
        extent=.262+.074*smooth(u,.334,4.87)
        end=b+V((extent-.178*q,(.268+.061*q)*bend,-.543+.041*cos(u*3.624)))
        for j in range(1,11):
            a=j/10
            k=1-(1-a)**3
            pts.append(mix(b,end,k)+Z*((b.z-end.z)*(k-a*a)+.093*sin(pi*a)))
        release=smooth(u,10.292,10.953)
        if release>0:
            edge=[base,base+V((.067,.064*bend,-.009)),base+V((.168,.11*bend,-.092)),
                base+V((.228,.133*bend,-.22)),base+V((.247,.128*bend,-.493)),
                base+V((.219,.15*bend,-.618)),base+V((.113,.316*bend,-.638))]
            def settled(j):
                q=j*(len(edge)-1)/(len(pts)-1)
                k=min(len(edge)-2,int(q))
                return mix(edge[k],edge[k+1],q-k)
            pts=[mix(v,settled(j),release) for j,v in enumerate(pts)]
        return pts
    moving_cord('井索',carrier,frames,twine,.013,COTTON,n=8)
    def fill(t):
        g=Mesh()
        u=current(t)
        x,y,z=pose(t).translation
        power=ramp(u,3.732,4.411,8.722,9.73)
        def wave(a,r):
            h=.369+r*power*(.023*sin(a+4.781*u)+.009*cos(3*a-8.12*u))
            return V((x+.197*r*cos(a),y+.197*r*sin(a),z+h))
        g.rings([[wave(a,r) for a in points(0,tau,27)[:-1]] for r in (.00035,.31,.691,1.)],WATER,False)
        for j in range(5):
            a=1.341*j+.381*sin(u*4+j)
            pts=[wave(a+q*.7,.752+.083*cos(u*2+j))+Z*.002 for q in points(0,1,7)]
            g.cord(pts,.0016,Glint,5)
        return g
    shape_sequence('桶中水面',carrier,frames,fill)
    if not fine:return
    # Water carried up on the staves drips in staggered arcs.
    def drops(t):
        g=Mesh()
        r=Random(i+91)
        u=current(t)
        for j in range(49):
            when=4.25+.047*j+.099*r.random()
            age=u-when
            a=2.399*j
            start=t-age
            origin=pose(start)@V((.221*cos(a),.221*sin(a),r.uniform(.161,.421)))
            v=(pose(start+.008).translation-pose(start-.008).translation)/.016
            velocity=v+V((.119*cos(a),.119*sin(a),-.084))
            b=origin+age*velocity-Z*4.905*age*age
            floor=0.084 if b.x<.247 or abs(b.y)>.431 else -1.981
            show=age>0 and b.z>floor
            rad=r.uniform(.0038,.0094) if show else .0001
            if not show:b=V((.637,0,-1.77))
            g.ball(b,(rad,rad,rad*(1.+1.29*clamp(age*3))),LUMEN,7,4)
        return g
    shape_sequence('离桶水滴',carrier,frames,drops)

def people(offset):
    draw(8400,ZERO+V((1.612,-.628,.0)),pi,offset,True)
    draw(8401,ZERO+V((-.54,1.594,.0)),-pi/2,offset,False)
    g=Mesh()
    a=V((-2.078,-1.64,.0))
    g.tube(a,a+V((.396,.351,1.583)),.026,BAMBOO,.021,9)
    g.out("汲水扁担",ZERO)
    scale=.926
    base=V((-2.358,-1.743,0))
    staff=V((.396,.351,1.583))
    local=rz(-.713)
    def assist(t):
        u=t+offset
        lift=ramp(u,-.063,.756,2.968,4.222)
        extend=ramp(u,.831,1.672,2.784,4.08)
        nod=ramp(u,3.481,3.77,3.83,4.392)
        grip=local@(a+staff*(.587+.046*lift)-base)/scale
        open_hand=V((.254+.147*lift+.193*extend,.261-.032*lift,1.042+.164*lift-.112*extend))
        return state(t,yaw=-.214,pitch=.117+.241*nod,lean=.114+.146*lift+.046*nod,
            turn=-.201*extend,dy=.032*lift,hands={1:hand(open_hand),-1:hold(grip,local@staff)})
    near=NAME in ('well','pail')
    human(8420,ZERO+base,.713,scale=scale,name='等水人',pose=assist,frames=every(2 if near else 6),fine=near)

