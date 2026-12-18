"""S01 x=17,100 and 4,800. Two different wooden entrances. The riverside
foot shop has a narrow openwork frame and striped curtain. The city shop
has three bays of coloured ribbons, pinned flowers and two shop boards."""
from direction import *
from paint import *
import town, banks, bazaar, spring, junk, milieu as env, travellers as trv
from players import human, state, hand, hold, stepping
from town import GOLD, JADE, VATS
from bazaar import bowl
from math import copysign

AZURE=texture(mat('青幌','264846'),freq=33,contrast=.184)
WINE=texture(mat('绛帛','963526'),freq=15,contrast=.186)
YELLOW=texture(mat('赭黄帛','d49847'),freq=28,contrast=.197)
HONEY=mat('金粉','e5b465',.42,.22)
MAGNOLIA=family('绢花','c88b52 f0c276 9f3832 aa4934 d68968 e8c689')

def flower(g,p,r,seed):
    # A tied, five-petalled silk rosette with a gilt centre.
    q=V(p)
    for i in range(5):
        a=i*tau/5+seed*.73
        h=V((cos(a),0,sin(a)))
        b=h.cross(Y)
        g.shard(q,q+h*.553*r+b*.341*r,q+h*r-Y*.21*r,q+h*.553*r-b*.341*r,MAGNOLIA[seed%6])
    g.ball(q-Y*.026,(r*.24,r*.133,r*.24),HONEY,7,4)

def striped(root,place,side,w=.624,length=2.52,tie=True):
    # Warp spaces are tied back at waist level. The broad free-hanging
    # sign next to the street uses the same fabric without the knot.
    def flag(t):
        g=Mesh()
        def p(u,v):
            neck=exp(-((v-.729)/.183)**2) if tie else 0.
            x=w*(u-.5)*(1.-.837*neck)
            x+=side*(.184*neck+.066*v if tie else .06*sin(t*3.2+4*v)*v)
            a=1.733*t+5.1*v+.34*u
            y=(.061 if tie else .191)*sin(a)*v+.027*sin(u*11*pi+.711*v)*(.5+v)
            z=-length*v+.061*v*sin(3*u+.14*a)
            return V((x,y,z))
        for j in range(7):
            g.shell([[p(u,v) for u in points(j/7,(j+1)/7,5)] for v in points(0,1,25)],
                 (AZURE if j%2==0 else DYE[7]) if not tie else (DYE[5] if j%2 else WINE),True)
        for u in (0,1):g.cord([p(u,v) for v in points(0,1,28)],.013,HEMP)
        for j in range(27):
            a=p(j/26,1.)
            g.tube(a,a-Z*.096+V((.02*sin(j),.021*cos(j),0)),.008,DYE[1],.003,5)
        if tie:
            pos=p(.5,.735)
            for k in (-1,1):g.hoop(pos+Z*.011*k,Z,.098,.014,HEMP,17)
            g.cord([pos,pos-Y*.151,pos-Y*.083-.526*Z],.018,LINE)
            g.tube(pos-Y*.083-.512*Z,pos-Y*.083-.722*Z,.026,WINE,.049)
        return g
    shape_sequence("缚帘" if tie else "青白酒幌",root,every(4),flag,location=place)

def entrance(x,y,large=False):
    section('17  彩楼欢门   ·   Decorated entrance')
    r=Random(427)
    w=3.366 if large else 1.974
    h=3.111
    g=Mesh()
    for s in (-1,1):
        for dy in (-.118,1.117):
            a=V((s*w,dy,0))
            g.lathe(a,[(.246,0),(.246,.196),(.174,.273),(.153,.302)],STONE[0],12)
            g.tube(a+Z*.212,a+Z*(h+.326),.124,CARMINE,.108,n=16)
            for k in (.361,1.049,2.143,2.731,2.81):
                g.tube(a+Z*k,a+Z*(k+.036),.126,HONEY,n=16)
            g.beam(a+Z*2.423,a+Z*2.973-X*.58*s,.083,FLAX[3])
        g.box((s*w,.51,2.926),(.189,2.116,.167),HEART)
        if large:
            g.tube((s*1.249,0,0),(s*1.249,0,3.211),.105,CARMINE,n=18)
        for k in range(4):
            z=2.792+.066*k
            g.box((s*w,.071,z),(.36+.121*k,.387+.083*k,.061),[CARMINE,GOLD,AZURE,VERMILION][k])
    upper=5.762 if large else 4.339
    for tier in (0,1):
        z=mix(h,upper,tier)
        width=w+.323+.16*tier
        front=-.219-.061*tier
        # A continuous colour frieze with rising corners on all four sides.
        for s in (-1,1):
            y0=front if s<0 else 1.302
            def rise(a):
                return .069*a**4+.293*abs(a)**12
            for dh,m in ((-.151,HEART),(-.092,YELLOW),(-.024,WINE),(.057,GOLD),(.121,AZURE),(.177,WINE)):
                g.cord([(u*width,y0,z+rise(u)+dh) for u in points(-1,1,39)],.043,m,7)
                g.cord([(s*width,y0+(1.302-front)*v,z+rise(1)+dh-.259*sin(pi*v)) for v in points(0,1,12)],.044,m,6)
            for i,u in enumerate(points(-1,1,int(width*17))):
                p=V((u*width,y0,z+rise(u)-.123))
                high=.237+.048*sin(u*17.86)
                g.tube(p,p-Z*high,.031,(WINE,YELLOW,DYE[1],AZURE)[(i//4)%4],.014,5)
            for u in points(-.971,.971,round(width*9)):
                p=V((u*width,y0,z+rise(u)+.146))
                g.tube(p,p+Z*.427,.017,BAMBOO,n=5)
                g.tube(p,p+V((.186,0,.427)),.012,HEMP,n=5)
                g.tube(p,p+V((-.186,0,.427)),.013,HEMP,n=5)
            for dh in (.268,.559):
                g.cord([(u*width,y0,z+rise(u)+dh) for u in points(-1,1,30)],.031,FLAX[2])
        for s in (-1,1):
            for y0 in (front,1.302):
                p=V((width*s,y0,z+.346))
                g.cord([p,p+V((.29*s,.018,.316)),p+V((.486*s,.058,.891))],[.062,.052,.016],HEART,7)
                g.ball(p+V((.486*s,.058,.891)),(.058,.058,.058),BRASS)
            g.tube((s*w,0,z),(s*w,1.35,z+.15),.072,TEAK[0],n=9)
        if large:
            for i,u in enumerate(points(-.956,.956,24)):
                flower(g,(u*width,front-.041,z+.414+rise(u)),.173 if i%2 else .127,i+tier)
    for i,u in enumerate(points(-1,1,8 if not large else 12)):
        high=upper+(2.874 if not large else 1.981)-.392*abs(u)+.451*(i%2==0)
        for y0 in (0.,1.029):
            p=V((u*w,y0,h+.045))
            g.tube(p,(u*w,y0,high),.044,BAMBOO,.019,9)
            g.ball((u*w,y0,high),(.043,.038,.048),BRASS,9,5)
            # Little pyramids of bamboo hoops atop the frame.
            for j in range(7):
                z=mix(upper+.582,high-.087,j/7)
                rad=(.306 if not large else .221)*(1-j*.116)
                g.hoop((u*w,y0,z),Z,rad,.017,FLAX[0] if j%2 else CARMINE,12,5)
                for k in range(4):
                    a=k*tau/4
                    q=V((u*w+rad*cos(a),y0+rad*sin(a),z))
                    g.tube(q,V((u*w,y0,high)),.009,HEMP,n=4)
                    if large and y0==0.:flower(g,q,.089,j+i+k)
        g.tube((u*w,0,upper+.218),(u*w,1.186,upper+.213),.03,BAMBOO,n=8)
        if i>0:
            for y0 in (0.,1.029):
                dx=2*w/(12 if large else 8)
                g.tube((u*w-dx,y0,h+.113),(u*w,y0,upper),.021,FLAX[0],n=6)
                g.tube((u*w,y0,h+.113),(u*w-dx,y0,upper),.019,FLAX[0],n=6)
    for k in range(4):
        z=mix(h,upper,(k+.5)/4)
        g.tube((-w,0,z),(w,0,z),.026,BAMBOO,n=8)
        if large:
            for j,v in enumerate(points(-w,w,14)):flower(g,(v,-.061,z),.106,j+k)
    if large:
        for s in [-1,1]:town.lamp(g,(s*2.29,-.194,2.749),.67)
        g.tube((0,-.203,3.538),(0,-.326,3.538),.463,town.LINEN,n=36)
        g.hoop((0,-.335,3.538),Y,.463,.032,CARMINE,40)
        for u in (-.242,0,.242):g.box((u,-.339,3.538),(.019,.015,.714),BAMBOO)
    o=g.out('正店 · 彩楼' if large else '脚店 · 彩楼',(x,y,H))
    for s in (-1,1):
        striped(o,((w-.347)*s,-.043,h-.193),s,.676,2.603)
        if large or s<0:
            q=(s*(w+.24),-.275,2.64)
            plaque(o,'正店' if large and s==-1 else ('香' if large else '脚店'),q)
    if not large:
        g=Mesh()
        g.tube((w,0,2.926),(w+2.566,-.113,4.671),.038,BAMBOO,n=8)
        g.tube((w+1.042,-.111,4.162),(w+2.726,-.111,4.247),.043,BAMBOO,n=9)
        g.tube((w+2.612,-.119,2.717),(w+2.612,-.113,4.671),.03,BAMBOO,n=8)
        g.cord([(w,0,6.471),(w+.667,-.022,5.176),(w+2.58,-.113,4.561)],.014,LINE)
        g.out("酒幌杆",parent=o)
        striped(o,(w+1.884,-.104,4.172),1,1.063,1.562,False)
    return o

def plaque(root,word,p,em=.502):
    g=Mesh()
    x,y,z=p
    g.box((x,y,z-.667),(.764,.086,1.416),HEART)
    g.box((x,y-.057,z-.667),(.667,.041,1.318),PAPER)
    for sign in (-1,1):
        g.tube((x+sign*.294,y,z+.049),(x+sign*.126,y,z+.438),.014,LINE)
        g.box((x+sign*.311,y-.079,z-.671),(.019,.034,1.276),WINE)
    g.out('幌牌 · '+word,parent=root,bevel=.005)
    for i,c in enumerate(word):
        town.text(root,c,(x,y-.101,z-(.384 if len(word)>1 else .62)-.581*i),em,INK)
    return root


def stand(x,y,trade,j,shade=True,reverse=False,fine=False,buyer=True):
    section("25  流动小摊    ·   Merchants")
    face=-1 if reverse else 1
    g=Mesh()
    for d in (-1,1):
        for s in (-1,1):
            g.box((x+s*.676,y+d*.257,H+.423),(.077,.064,.846),POST[j%4])
        g.box((x+d*.676,y,H+.423),(.051,.58,.052),HEART)
        g.box((x,y+d*.26,H+.662),(1.511,.053,.106),FLAX[(j+2)%5])
    for k in (-1,0,1):g.box((x,y+.219*k,H+.851),(1.867,.214,.057),FLAX[(j+k)%5])
    bazaar.wares(g,x,y,H+.88,trade,face)
    g.out("货案 · 器物")
    if shade:bazaar.parasol((x-.76,y+face*.467,H),1.461,2.821,j%4,n=24)
    env.extra((x+.267,y+face*.568,H),-face*1.646,.98,5487+j,True,j%4==3,None,fine)
    if buyer:env.extra((x-.317,y-face*.729,H),face*1.362,.955+.043*cos(j),5518+j,True,j%3==0,None,fine)

def crowd(x1,x2,lanes,seed=0,*,t0=0.,spacing=3.37,load=True,fine=False,omit=()):
    section("28  街市   ·   Foot traffic")
    r=Random(1001+seed)
    for j,(y,d) in enumerate(lanes):
        for k in range(1+int((x2-x1)/spacing)):
            i=seed+j*107+k
            v=.743+r.random()*.234
            x=x1+(k+.32*(j%2))*spacing+d*v*(t0-2.732)+r.uniform(-.375,.375)
            yaw=0 if d==1 else pi
            sc=r.uniform(.869,1.016)
            if i in omit:continue
            if load and i%4==2:trv.porter(i,(x,y,H),yaw,v,t0,i%3,fine,sc)
            else:env.walker((x,y,H),yaw,v,i,sc,fine=fine)

def block(x0,x1,y,face=1,*,gap=(),near=False):
    env.street(x0,x1,y,H,face,near,False,gap=gap)
    env.street(x0-12,x1+12,y+9.23*face,H,face,False,False,deep=True)
    env.brushline(x0,y+17.51*face,H,round((x1-x0)/4.56),4.56,face)
    
def porch(x,y,levels=2,wide=4.373,depth=3.451):
    # A projecting second storey with a wood gallery. Doorways remain
    # visible behind the poles and the covered passage.
    a=town.building(x,y+depth,0,wide,depth,3,levels,6,2)
    g=Mesh()
    ht=3.724
    for j in range(10):
        g.box((0,-.17-j*.216,ht-.106),(wide*2.063,.211,.207),FLAX[j%5])
    for x0 in points(-wide,wide,5):
        g.tube((x0,-1.97,0),(x0,-1.97,6.184),.103,POST[2],.088,14)
        for dz in (.34,2.486,3.331,4.531,5.883):g.hoop((x0,-1.97,dz),Z,.105,.014,BRONZE,15)
        g.box((x0,-1.131,3.444),(.143,2.612,.167),HEART)
        g.beam((x0,-1.899,2.576),(x0,-1.154,3.414),.108,FLAX[3])
        for s in (-1,1):
            for z in (2.603,5.312):
                g.beam((x0,-1.97,z),(x0+.489*s,-1.97,z+.559),.089,FLAX[3])
    for z in (ht+.116,ht+.671,ht+.84):
        g.box((0,-2.097,z),(2*wide+.423,.073,.077),FLAX[3] if z<ht+.7 else CARMINE)
    for i,u in enumerate(points(-wide,wide,int(wide*7))):
        g.box((u,-2.092,ht+.439),(.04,.04,.813),HEART)
        if i%2==0:g.box((u,-2.091,ht+.411),(.174,.061,.16),FLAX[2],(0,pi/4,0))
    g.slab((0,.05,6.36),(0,-2.722,5.737),wide*2+.615,.172,TILE[1])
    for x0 in points(-wide-.281,wide+.28,round(wide*11.44)):
        g.tube((x0,.07,6.466),(x0,-2.784,5.832),.062,town.GREY,n=8)
    g.out("楼栏 · 远眺",(x,y,H))
    return H+ht

