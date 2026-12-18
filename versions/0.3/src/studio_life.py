"""The paper shop. Workbench-scale sets, shot between open shutters.
Tools follow the same paths as their hands, right down to the tip of a brush.
"""
from direction import *
import milieu as env
import players as ac
from players import actor,state,hand,hold,point,pinch
import papery as pp
from paint import *
import town

TOP=.693
DESK=V((0,0,TOP))
MAT=texture(mat('青砚垫  ·  felt','656b57',.81),freq=86,contrast=.141,bump=.00038)
CEL=mat('青釉  ·  glaze','77aaa2',.32)
FELT=mat('檀色  ·  writing mat','b58a62',.76)
CER=mat('白瓷  ·  porcelain','fae7c3',.27)
INDIAN=mat('松烟  ·  wet ink','17131b',.24)
COTTON=mat('麻纸  ·  blank','f5dca8',.72)


def brush_pen(g,tip,axis,diam=.009,wet=True):
    p=V(tip)
    a=V(axis).normalized()
    def tube(z0,z1,r,m,r1=None):
        g.tube(p+z0*a,p+z1*a,r,m,r1 or r,n=18,smooth=True)
    # Sable point, brass ferrule, mottled bamboo, curved hanging loop.
    for i,(t,r) in enumerate([(.0,.064),(.006,.484),(.014,.931),(.021,1.12),(.03,.994),(.036,.84)]):
        if i:tube(t0,t,r0*diam,pp.JET if wet and i<4 else LINE,r*diam)
        t0,r0=t,r
    tube(.036,.056,diam*1.036,INK)
    tube(.056,.252,diam*.878,PALE,diam*.783)
    for start in (.038,.052,.185,.239):
        tube(start,start+.003,diam*1.068,BRASS)
    tube(.242,.261,.0081,INK,.0065)
    b=a.orthogonal().normalized()
    g.cord([p+a*(.261+.009*sin(u))+b*(.004*cos(u)) for u in points(0,pi,13)],.0014,LINE)


def saucer(g,x,y,color,r=.048):
    p=V((x,y,TOP))
    g.lathe(p,[(.45*r,0),(.61*r,.0),(.66*r,.006),(r,.021),(r,.026),(.94*r,.027),
               (.85*r,.022),(.56*r,.009),(.049*r,.009),(.049*r,.006),(.45*r,.006)],CER,n=32)
    g.tube(p+.009*Z,p+.019*Z,r*.6,color,r*.825,n=40,smooth=True)
    for h in (.013,.016):
        g.hoop(p+h*Z,Z,(h*.021+.0116)*r/.016,.0014,pp.SEA,32,6)


def thread(g,x,y,z,r,h,col):
    p=V((x,y,z))
    g.tube(p,p+h*Z,r*.534,PINE,n=20)
    g.tube(p+.107*h*Z,p+.886*h*Z,r*.798,col,n=24)
    for k in (0,.9):
        g.tube(p+k*h*Z,p+(k+.098)*h*Z,r,TEAK[2],n=24)
        g.hoop(p+(k+.041)*h*Z,Z,r,.006*h+ .0011,BRASS,24)
    for i in range(24):
        g.hoop(p+(.134+.03185*i)*h*Z,(.013*cos(i),.017*sin(i),1),r*.808,.017*h,col,24,5)
    g.tube(p+h*Z,p+(h+.0006)*Z,.213*r,HEART,n=16)


def rolls(g,p,n,v=False):
    p=V(p); d=Z if v else X
    m=[PAPER,DYE[7],pp.SUN,pp.SKY,pp.RUBY,FELT,COTTON,pp.CELADON]
    for i in range(n):
        q=p+Y*.091*(i%3)+(.09*X if v else Z*.083)*(i//3)+Y*.014*(i//3%2)
        b=q+d*(.415+.051*cos(i*3.8))
        g.tube(q,b,.046 if i%3 else .041,m[i%len(m)],n=21,smooth=True)
        for k in (.082,.34):
            for j in (0,.006):
                g.hoop(q+(k+j)*d,d,.045,.003,LINE,24,6)
        for h in (.039,.033,.025,.019):
            g.hoop(b,d,h,.0016,PINE,24,5)
        g.tube(b,b+d*.0018,.013,HEART,n=16)


def emblem(g,r,m,second):
    # Small silk medallion on the stock kites.
    g.tube((0,-.004,0),(0,-.007,0),r*.33,m,n=32)
    g.hoop((0,-.007,0),Y,r*.362,.004,pp.LEAF,36)
    for i in range(8):
        q=ry(i*pi/4)
        g.ball(q@V((0,-.009,.169*r)),(.049*r,.002,.097*r),second,12,6,r=q)
        g.ball(q@V((0,-.01,.414*r)),(.008,.004,.008),pp.LEAF,8,4)
    g.ball((0,-.013,0),(.072*r,.005,.072*r),pp.LEAF)


def stock(p,r,col,second,twist=0.,parent=None):
    g=Mesh()
    verts=[Z*r,-X*r*.83,-Z*r*1.41,X*r*.83,Z*r]
    for i,(a,b) in enumerate(zip(verts,verts[1:])):
        g.part([a,b,ORIGIN],[(0,1,2)],col if i%2 else second)
        for j,m in enumerate([pp.LEAF,pp.INDIGO]):
            g.cord([(.918-j*.033)*q-Y*.003 for q in (a,b)],.0056,m)
        g.cord([a,ORIGIN],.004,PALE)
        g.cord([a,b],.0061,pp.INDIGO)
    emblem(g,r,pp.INDIGO,pp.SILK)
    for s in (-1,1):
        c=verts[2]
        g.cord([c+V((s*.107*u+.028*sin(u*tau),.036*sin(5*u),-.43*u))
                for u in points(.0,1,23)],.0076,col)
    g.cord([Z*r,Z*(r+.52)],.0034,HEMP)
    a=g.out('柜上  ·  kite for sale',p,parent)
    follow(a,lambda t:tr(p,rz(twist+.084*sin(t*1.61+p[0]))@ry(.043*sin(t*1.91+p[0]))))
    return a


def bench(wide=True,still=False):
    light('room',(-3.2,-4.32,5.49),power=1.133,fill=1.15,gain=1.011,mirror=False)
    section('10  纸扎铺  ·  The kite shop')
    g=Mesh()
    for i in range(40):g.box((0,-4.8+i*.24,-.044),(14,.237,.088),FLAX[i%6])
    if wide:
        g.box((0,2.702,1.71),(8.,.239,3.42),LIME)
        for x in (-3.,-1.183,1.183,3.):
            g.box((x,2.414,1.654),(.15,.217,3.308),POST[2])
            for h in (.159,.241,2.292,2.456):
                g.box((x,2.403,h),(.184,.263,.034),CARMINE)
        for i in range(6):
            town.panel(g,(i-2.5)*.376,2.49,1.127,.376,2.222,PAPER,1)
        for h in (2.301,2.48,3.11):
            g.box((0,2.366,h),(6.65,.232,.141),HEART)
        # A run of open shelves with mounted rolls and balls of dyed silk.
        for s in (-1,1):
            x=2.117*s
            for z in (.16,.61,1.027,1.49,2.02):
                g.box((x,2.204,z),(1.712,.64,.063),POST[1])
            for d in (-.804,.804):
                g.box((x+d,2.203,1.037),(.063,.613,1.984),TEAK[4])
            for k in range(11):
                m=[pp.SUN,pp.SILK,pp.RED,DYE[6],pp.CELADON,DYE[5]][(k+s)%6]
                thread(g,x-.656+.133*k,2.12,.647,.061,.193+.052*cos(2.37*k),m)
                g.tube((x-.66+.13*k,2.252,1.085),(x-.66+.13*k,1.927,1.16),.058,m,n=16)
            for i in range(6):
                town.crock(g,(x-.602+.236*i,2.094,1.521),.101,.282+.069*sin(5*i),town.VATS[i])
            rolls(g,(x-.65,2.,.237),10)
            env.bazaar.chest(g,(x+.45,2.092,.194),.457,.393,.311)
            g.tube((s*2.424,-.198,0),(s*2.424,-.198,3.59),.115,CARMINE,n=20)
            g.box((s*3.197,1.571,1.72),(.155,2.276,3.44),LIME)
            town.lamp(g,(s*1.938,.116,2.478),.587)
        town.sign(None,'張記竹篾',(0.,1.969,2.644),.292)
        stock((-.95,1.852,1.793),.405,pp.SUN,pp.RUBY,-.118)
        stock((.837,1.792,1.677),.335,pp.SKY,pp.SEA,.236)
        stock((1.439,.424,1.899),.434,pp.SILK,pp.RED,-.363)
        stock((-1.468,.154,1.759),.375,pp.CELADON,pp.SUN,.226)
        env.petals((-2.51,2.61,-2.53,-.726),3.34,21,.636)
    g.out('花窗与货架  ·  painted shelves')
    g=Mesh()
    for i in (-1,1):
        for s in (-1,1):
            g.box((1.04*i,.333*s,.324),(.108,.093,.648),POST[3])
            g.box((1.04*i,.333*s,.108),(.127,.111,.054),HEART)
        g.box((0,.337*i,.55),(2.129,.094,.118),POST[1])
        g.box((0,.395*i,.56),(2.01,.028,.058),HEART)
        g.box((0,.416*i,.574),(2.018,.012,.007),PINE)
        g.box((1.04*i,0,.55),(.094,.703,.133),POST[1])
    for i in range(5):
        g.box((0,(i-2)*.184,TOP-.042),(2.541,.182,.084),FLAX[(i+3)%6])
    g.box((0,0,TOP+.002),(1.826,.842,.004),MAT)
    for d in (-.403,.403):g.box((0,d,TOP+.004),(1.79,.004,.001),DYE[1])
    g.out('长案  ·  workbench',bevel=.0017)
    g=Mesh()
    rng=Random(72)
    # Jar of brush handles, ends of bamboo, silk and porcelain.
    for s in (-1,1):
        x=s*1.11
        p=V((x,.31,TOP))
        g.lathe(p,[(.078,0),(.074,.02),(.081,.193),(.077,.204),(.069,.204),(.063,.016)],CEL,n=22)
        for k in (.032,.049,.191):
            g.hoop(p+k*Z,Z,.08,.0036,pp.SEA,26)
        for j in range(15):
            a=j*tau/15
            v=V((cos(a),sin(a),0))
            q=p+v*.026
            tip=q+Z*(.292+rng.random()*.177)+v*rng.uniform(.029,.083)
            g.tube(q,tip,.0066,BAMBOO if j%4 else LINE,n=9)
            g.tube(tip,tip+.019*Z,.0067,INK,n=9)
        for j in range(6):
            thread(g,x+.151*(j%2-.5),-.301+.149*(j//2),TOP,.058,.11+rng.random()*.06,
                   [pp.SILK,pp.SUN,pp.SEA,pp.RED2,pp.CELADON,pp.RED][(j*s)%6])
    for j,col in enumerate((pp.RUBY,pp.CELADON,pp.SUN,INDIAN)):
        saucer(g,-.818,.243-.135*j,col,.06)
    rolls(g,(.454,-.382,TOP+.053),4)
    for k in range(17):
        a=V((-1.+.118*rng.random(),-.37+rng.random()*.116,TOP+.009+.038*rng.random()))
        b=a+V((rng.uniform(.49,.79),rng.uniform(-.071,.031),0))
        g.tube(a,b,.0039,BAMBOO if k%3 else PALE,n=7)
    if still:
        for j in range(4):saucer(g,.839,.331-.118*j,[pp.LEAF,pp.RED,pp.CELADON,INDIAN][j])
    g.out('笔筒与颜料   ·   pigments and twine')
    section('70  纸扎匠   ·   Makers')


def shop():
    bench()
    xc=.376
    xp=-.424
    def bow(t,u):
        press=ramp(t,.735,2.436,4.106,5.746)
        p=V((xp,.244-.115*press,1.014+.179*press-.093*smooth(t,4.17,5.86)))
        w=.474-.086*press
        return p+V((u*w,-.041*press*u*u,.248*press*(1-u*u)+.041*u*sin(t*2.43)))
    def arc(t):
        g=Mesh()
        p=[bow(t,u) for u in points(-1,1,55)]
        g.cord(p,.0081,PALE,10)
        for i in (8,19,31,42):g.tube(p[i],p[i+1],.0099,BAMBOO,n=12)
        return g
    shape_sequence('试弓   ·   Bamboo',None,every(2),arc)
    base=tr((xp,.599,0),-pi/2,ac.GRAND)
    def maker(t):
        bend=ramp(t,.324,1.834,4.,5.22)
        h={s:hold(base.inverted()@bow(t,s*.86),base.to_3x3().inverted()@(bow(t,s*.86+.002)-bow(t,s*.86-.002))) for s in (-1,1)}
        return state(t,lean=.127+.134*bend,turn=.117*sin(1.613*t),yaw=.466-.75*bend+.968*smooth(t,4.,5.51),
                     pitch=.371+.111*sin(t*2.133),roll=-.098*bend,hands=h)
    actor('pop',(xp,.599,0),-pi/2,maker,feeling=number(.331,.721),blink=[1.046,4.312],step=2)
    def wheel(t):
        u=smooth(t,.417,1.935)
        return tr((.31+.176*u,.033+.048*u,1.165+.113*sin(pi*u)-.027*u),ry(.068*(1-u))@rx(-.039*(1-u)))
    def child(t):
        w=ramp(t,.26,1.933,3.492,5.41)
        h=ac.grip(wheel(t))
        for s in (-1,1):
            p,k,a=h[s]
            h[s]=hold(p+smooth(t,2.167,3.373)*V((-.188,.077*s,.071+.052*s*sin(t*3.14))),a)
        return state(t,pitch=.171+.456*ramp(t,.114,.995,1.86,2.993)-.42*ramp(t,2.47,3.241,4.17,5.76),
             yaw=-.711+.689*ramp(t,.328,1.19,1.91,2.83),turn=-.117,lean=.062+.234*w,
             roll=-.147*smooth(t,2.17,3.43),hands=h,height=.799+.048*ramp(t,1.95,2.71,3.604,4.616))
    a=actor('girl',(xc,.592,0),-pi/2,child,feeling=number(.126,.997),blink=[1.716,3.89],step=2)
    ac.reel(a,wheel,lambda t:1.13*smooth(t,0,2.741))
    eye=path((0,1.075,-4.331,1.713),(2.873,-.236,-3.22,1.502),(6,-1.196,-1.972,1.209))
    aim=path((0,0,.377,1.23),(2.186,.074,.303,1.088),(4.18,-.082,.214,1.154),(6.,-.179,.218,1.18))
    camera(eye,aim,number(38.4,47.),4.03,focus=(-.071,.174,1.123))


def ribs():
    bench(False)
    # Across the spine of the kite. The lashing follows an oblique plane
    # that clears both strips. The free length goes straight to the fingers.
    def centre(t):
        return tr((-.191,.213+.027*sin(t*1.77),.977+.059*sin(t*2.433)+.017*cos(t*4.263)),
               rz(-.163+.098*sin(2.621*t))@rx(.176-.095*cos(3.576*t))@ry(.043*sin(3.22*t)))
    root=place('十字接头   ·   cross joint',centre)
    g=Mesh()
    a=V((0,0,-.007))
    g.cord([a+V((x,-.203*x*x,-.254*x*x)) for x in points(-.614,.614,71)],.0071,PALE,16)
    g.cord([V((0,y,.005-.126*y*y)) for y in points(-.437,.214,45)],.0068,BAMBOO,16)
    for x in (-.346,-.213,.185,.327):
        p=V((x,-.203*x*x,-.254*x*x))+a
        g.hoop(p,(1,-.406*x,-.508*x),.0072,.0013,PINE)
    for y in (-.262,-.113,.073,.172):
        g.hoop((0,y,.005-.126*y*y),(0,1,-.252*y),.0069,.0014,PINE)
    for i in range(3):
        pts=[V((.01*cos(u),-.01*cos(u),.0143*sin(u)))+V((.0028,.0028,0))*(i-1) for u in points(0,tau,37)]
        g.cord(pts,.00155,pp.RED2,9,closed=False)
    g.out('篾条与底线  ·  crossbow',parent=root)
    def turns(t):return .66+3.39*mix(pan(t),smooth(t,.192,4.266),.87)
    def wrap(u):
        d=.00273*(u-2.12)
        return V((d-.0115*cos(u*tau),-d-.0115*cos(u*tau),.0156*sin(u*tau)))
    def knot(t):
        u=turns(t)
        pull=smooth(t,4.08,4.806)
        return V((-.119*cos(u*tau)-.056-.085*pull,
                -.127*cos(u*tau)-.003+.04*pull,.126*sin(u*tau)+.116*pull))
    def binding(t):
        n=turns(t)
        return [wrap(u) for u in points(0,n,132)]+[mix(wrap(n),knot(t),u)-Z*.004*sin(u*pi) for u in points(.071,1,13)]
    moving_cord('缠线  ·  binding',root,FRAMES,binding,.00194,pp.SILK,8)
    a=tr((-.187,.612,0),-pi/2,ac.GRAND)
    def maker(t):
        m=a.inverted()@centre(t)
        pin=m@knot(t)
        fingers={1:hold(m@V((.108,-.003,-.012)),m.to_3x3()@X),
                 -1:pinch(pin-.016*Z,Z)}
        return state(t,lean=.267+.084*sin(1.31*t),turn=.073*cos(2.441*t),yaw=-.099,pitch=.614,
              hands=fingers,elbows={-1:(-.33,-.82,-.66),1:(-.17,1.,-.73)})
    actor('pop',(-.187,.612,0),-pi/2,maker,step=1)
    def eye(t):
        v=line((.363,-.68,.381),(-.235,-.508,.041))(t)
        return centre(t).translation+v
    camera(eye,lambda t:centre(t).translation-X*.031,number(52.,63.),7.31,limit=19)


def brush():
    bench()
    p=V((-.046,-.057,TOP+.096))
    a=pp.kite(stage='draw',loops=False)
    a.location=p
    g=Mesh()
    for x in (-.179,.179):g.box((x,.027,TOP+.04),(.019,.23,.073),BAMBOO)
    saucer(g,-.272,.272,INDIAN,.067)
    saucer(g,-.436,.265,pp.RUBY,.063)
    saucer(g,-.574,.245,pp.SUN,.057)
    for j in range(2):
        brush_pen(g,(.426,.21+.041*j,TOP+.016),(.876,.037,.006),diam=.007,wet=False)
    g.out('松烟与笔架   ·   ink')
    at=pp.spot(*pp.ORBS[1],.009)
    hit=p+at
    g=Mesh()
    pp.eye(g,1)
    dot=g.out('点睛  ·  the second eye',parent=a)
    # Grow just the pigment from the contact point, with the film of
    # black ink always above the gently curved gold paper.
    for v in dot.data.vertices:v.co-=at
    dot.location=at
    for f in FRAMES:
        t=seconds(f)
        r=.003+.997*(.232*smooth(t,3.018,3.442)+.768*smooth(t,3.322,4.737))
        key(dot,f,scale=(r,r,r))
    linear(dot)
    def tip(t):
        ink=V((-.272,.272,TOP+.018))
        if t<=1.68:
            v=path((0,-.041,.062,.201),(.71,-.001,.006,-.003),(.947,.007,-.004,-.002),(1.26,-.011,.002,.028),(1.68,.016,.006,.145))(t)
            return ink+v
        if t<3.02:
            q=V((.016,.006,.145))+ink
            return mix(q,hit,smooth(t,1.68,3.02))+Z*.062*sin(pi*(t-1.68)/1.34)
        if t<=5.15:
            u=clamp((t-3.02)/2.13)
            v=.0075*sin(pi*u)**.85
            return hit+V((v*cos(u*tau*1.71),v*sin(u*tau*1.71),-.0018*sin(pi*u)))
        u=smooth(t,5.15,6.867)
        return hit+V((-.111*u,.132*u,.148*u+.058*sin(pi*u)))
    def pole(t):
        return V((-.259+.145*sin(2.276*t),.51+.231*sin(t*1.483+.944),1)).normalized()
    g=Mesh()
    brush_pen(g,ORIGIN,Z,diam=.0104)
    brush=g.out('毛笔  ·  sable')
    follow(brush,lambda t:tr(tip(t),pole(t).to_track_quat('Z','Y').to_matrix()))
    actor_p=(.068,.541,0)
    mat=tr(actor_p,-pi/2,ac.CHILD)
    def child(t):
        axis=(mat.to_3x3().inverted()@pole(t)).normalized()
        h=mat.inverted()@(tip(t)+pole(t)*.147)
        left=mat.inverted()@V((.224,.338,.762))
        return state(t,lean=.231+.218*ramp(t,1.566,3.208,5.225,6.587),pitch=.578+.111*sin(t*1.126)-.271*smooth(t,5.11,6.738),
          yaw=-.668+.571*smooth(t,1.61,2.593),turn=-.214+.29*smooth(t,.892,2.451),
          roll=-.091+.206*smooth(t,3.208,5.317),hands={-1:pinch(h,axis),1:hand(left)},elbows={-1:(-.33,-.884,-.156)})
    actor('girl',actor_p,-pi/2,child,feeling=channel((0,.33),(2.25,.024),(5.124,.166),(6.83,.997)),
               blink=[1.418,5.743],step=2)
    eye=path((0,-.614,-.875,1.175),(1.167,-.639,-.551,1.476),
        (2.88,-.175,-.339,1.441),(4.946,.09,-.151,1.294),(7.01,.206,-.502,1.433))
    aim=path((0,-.181,.299,.907),(1.043,-.231,.253,.761),(2.739,-.047,.155,.842),
             (4.984,-.018,.161,.805),(7,-.049,.027,.814))
    focus=lambda t:mix(tip(t),hit,smooth(t,2.,3.32))
    camera(eye,aim,number(59.1,66.4),5.81,focus=focus,roll=number(.125,-.112),limit=18)


def tails():
    bench(False)
    # Both tails pass through their paper eyelets. The right loop has
    # already been made. The left is drawn out at the tips of two hands.
    centre=V((.037,-.134,TOP+.092))
    base=tr(centre,pi)
    a=pp.kite(loops=False)
    world(a,base)
    g=Mesh()
    p0=pp.fork(1,.91,0,.009)
    target=base@p0
    pp.bow(g,pp.fork(-1,.91,0,.009))
    g.out('先系的一环  ·  first knot',parent=a)
    def part(t):
        u=smooth(t,.54,2.476)
        v=smooth(t,2.637,3.932)
        return u,v
    def cord(t,s,u):
        gather,pull=part(t)
        b=sin(pi*u)
        spread=.032+.024*gather+.011*pull
        e=.055*(1-gather)+.02*(1-pull)+.007
        return target+V((s*(spread*(1-cos(tau*u))*.5+.009*u),
            .021*sin(tau*u)-.012*b-.006*pull*b,
            b*(e+.006*s*sin(tau*u))+.007*sin(u*tau)))
    def bow(t):
        g=Mesh()
        u,v=part(t)
        for s in (-1,1):
            g.cord([cord(t,s,i) for i in points(.0,1,39)],.0057,pp.RED2,10)
        g.ball(target,(.017-.004*v,.013,.012),pp.RED,20,9)
        for i in (-1,0,1):g.hoop(target+X*.003*i,X,.012,.00151,pp.LEAF,16,6)
        return g
    shape_sequence('穿环  ·  second loop',None,every(2),bow)
    def flutter(t):
        g=Mesh()
        for s in (-1,1):
            p=base@pp.fork(s,.91,0,.009)
            u,v=part(t)
            def ribbon(l):
                w=.048*sin(l*8.3)+.081*s*l
                d=.033*sin(l*6.83-t*2.71)*sin(pi*l)
                return p+V((-s*(l*.564+w+d*.43),l*.067+.094*sin(l*tau)*sin(pi*l)+d,
                            -.084*smooth(l,0,.31)+.003*sin(17*l-t*1.77)+.051*(1-v)*sin(pi*l)**3*(s==1)))
            pts=[ribbon(l) for l in points(0,1,49)]
            pp.silk_strip(g,pts,[Y+.126*sin(j*.473)*Z for j in range(len(pts))],.0145)
        return g
    shape_sequence('丹缎落案  ·  ribbon on the desk',None,every(2),flutter)
    basegirl=V((target.x,.562,0))
    inv=tr(basegirl,-pi/2,ac.CHILD).inverted()
    def child(t):
        u,v=part(t)
        release=smooth(t,3.789,4.966)
        hands={}
        for s in (-1,1):
            pos=cord(t,s,.5)+V((.015*s+.095*release*s,.009+.057*release,.004+.064*release))
            pos+=V((s*.059,.016,.034))*(1-smooth(t,0,.59))
            hands[s]=pinch(inv@pos-Z*.014,Z)
        return state(t,pitch=.704,lean=.286+.075*u-.156*v,yaw=-.088+.116*v,hands=hands,elbows={s:(-.3,.97*s,-.21) for s in (-1,1)})
    actor('girl',basegirl,-pi/2,child,step=2)
    eye=path((0,-.622,-.238,1.294),(2.362,-.184,-.236,1.244),(5.,.282,-.453,1.516))
    camera(eye,lambda t:target+V((.032+.107*smooth(t,3.19,5.),-.016,.036-.03*smooth(t,2.5,4.61))),
           number(65.,52.1),6.24,focus=target,roll=number(-.07,.018),limit=18)


def reveal():
    bench()
    stand=V((-.272,.545,0))
    child=V((.329,.622,0))
    base=tr(stand,-pi/2,ac.GRAND)
    def pose(t):
        lift=smooth(t,.429,2.118)
        show=smooth(t,2.243,4.418)
        p=V((-.059-.25*lift+.155*show,.154+.025*sin(t*1.369),1.055+.305*lift-.207*show))
        return pp.flight(p,bank=-.081+.216*lift-.254*show,yaw=.113+.134*lift+.198*show,elevation=-.161+.175*lift-.197*show)
    a=pp.kite()
    follow(a,pose)
    def strips(t):
        g=Mesh()
        for s in (-1,1):
            m=pose(t)
            origin=m@pp.fork(s,.91,0,.009)
            p=[origin]
            dirs=[m.to_3x3()@X]
            for i in range(1,39):
                u=i/38
                bend=smooth(.758-p[-1].z,-.093,.043)
                d=V((s*.22+.179*sin(t*4.57+u*8.32+s),-.217-.877*bend,-1.+.941*bend))
                q=p[-1]+d.normalized()*.0197
                q.z=max(q.z,TOP+.012+.003*sin(7.384*u-2.57*t+s))
                if q.y<-.455:q.z-=.019*smooth(-q.y,.456,.55)
                p.append(q);dirs.append(V((1,.14*cos(i*.2+t),.12*sin(i*.35+t*2.91))))
            pp.silk_strip(g,p,dirs,.0163)
        return g
    shape_sequence('垂落  ·  red silk',None,every(2),strips)
    def pop(t):
        q=base.inverted()@pose(t)
        dirs={}
        for s in (-1,1):
            pos=q@pp.wing(s,.534,.39,-.041)
            dirs[s]=pinch(pos,q.to_3x3()@X*s)
        return state(t,lean=.216-.146*ramp(t,.04,1.575,2.418,3.542),turn=.054+.116*cos(1.4*t),
             yaw=.301+.416*smooth(t,2.,3.849),pitch=.336+.163*cos(t*1.488),hands=dirs)
    actor('pop',stand,-pi/2,pop,feeling=.99,blink=[.453,2.944],step=2)
    def girl(t):
        high=ramp(t,.924,2.318,3.264,4.343)
        k=smooth(t,2.762,4.157)
        return state(t,height=.794+.059*high,dy=.048*high,lean=.132-.111*high+.159*k,turn=-.416,
            yaw=-.476-.127*high,pitch=.07-.654*high,roll=.096+.107*sin(1.381*t),
            hands={1:hand((.219,.237,1.26+.082*high)),
                   -1:hand((.271+.194*k,-.297,1.067+.172*high+.225*k))})
    actor('girl',child,-pi/2,girl,feeling=number(.52,.999),blink=[.947,3.239],
          voice=lambda t:.794*ramp(t,1.53,1.817,2.172,2.594))
    eye=path((0,-.257,-1.335,1.234),(2.27,.411,-2.787,1.293),(5.02,1.456,-1.477,1.397))
    aim=path((0,-.04,.136,1.114),(2.249,.043,.274,1.214),(5.,.064,.297,1.111))
    camera(eye,aim,number(48.,50.),5.488)

