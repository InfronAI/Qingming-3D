"""Boat, landing plank and unloading. Coordinates run from the foredeck at
negative Y to the top of the quay at y=0. One clock spans six shots. The
inboard end of the gangplank moves with the deck. Each foot samples the
height of the plank at its own position, including toe-off."""
from direction import *
from paint import *
import fleet, milieu as env, town, spring, stride, junk, bazaar, banks, travellers
from players import state, stepping, human, hold, point, hand

TIMES={'inlet':-12.,'rope':-5.,'plank':0.,'stack':6.,'tally':11.,'tables':17.}
START=TIMES.get(NAME,0.)
WH=H
B=3.876
LENGTH=13.16
DRAUGHT=B*0.245
WARP=texture(mat('打包麻绳','744b34'),(1,1,3),29,.39,.001)
FLAX_BAG=family('麻包','bc9764 c1a478 bfa57c d2ac76 a68a64',
        lambda key,c:texture(mat(key,c),(.66,1.3,1.3),24,.272,.001,2,True))
CLOTH=texture(mat('麻布棚','bba17e'),(1,7,1),13,.36,.0038)
TAR=texture(mat('桩脚','422e22'),(6,6,.8),9,.466,.0071)

def bob(t):
    return tr((-5.067+.036*sin(t*1.16+.13),-5.843+.107*cos(.81*t),
                .046*sin(t*1.949+.313)),rf(.008*sin(1.573*t),.016*cos(t*.8),-pi/2+.013*cos(t*.846)))
def foot(t):
    return bob(t)@V((-.602,5.067,DRAUGHT*1.13+.068))
TOP=V((0,.061,WH+.033))

def altitude(t,y):
    a=foot(t)
    u=clamp((y-a.y)/(TOP.y-a.y))
    return mix(a.z,TOP.z,u)-.072*sin(u*pi)-.032*smooth(y,.062,.221)

def boarding():
    section('32  跳板   ·   Flexible gangplank')
    ship=fleet.build_hull(LENGTH,B,'mat',5).out('靠埠 · 大篷船')
    follow(ship,lambda t:bob(t+START),every(2))
    g=Mesh()
    # Filler at the loading side, where the pole rests against the gunwale.
    g.box((-.463,5.073,DRAUGHT*1.13+.018),(.71,1.029,.042),FLAX[3])
    for j in range(4):
        for side in [-1,1]:
            x=side*.632
            y=.48+.758*j
            z=DRAUGHT*.416+DRAUGHT*.706*(y/(LENGTH*.5))**4
            g.ball((x,y,z+.281),(.522,.302,.281),FLAX_BAG[(j+side)%4],15,8)
    junk.coil(g,(.517,-5.16,DRAUGHT*1.13+.029),.308,6,.019,HEMP)
    g.out('舱中货色',parent=ship)
    def slats(t):
        t+=START
        g=Mesh()
        a=foot(t)
        d=(TOP-a).normalized()
        n=d.cross(Z).normalized()
        w=n.cross(d)
        def pt(u,x):
            return mix(a,TOP,u)+n*x-Z*(.072*sin(pi*u))
        for i in range(3):
            x=(i-1)*.307
            rows=[]
            for u in points(-.016,1.01,33):
                q=pt(u,x)
                rows.append([q+n*dx-w*dz for dx,dz in [(-.151,.073),(-.151,0),(.151,0),(.151,.073)]])
            g.rings(rows,TEAK[(i+3)%6],smooth=False)
        for u in points(.057,.949,12):
            p=pt(u,0)
            local_d=V((d.x,d.y,d.z-.044*cos(u*pi))).normalized()
            basis=axes(n,local_d,n.cross(local_d))
            g.box(p+w*.011,(.947,.075,.022),FLAX[0],basis)
            g.box(p-w*.118,(.951,.111,.09),HEART,basis)
            for sign in (-1,1):g.ball(p+n*sign*.409+w*.024,(.012,.012,.006),IRON,7,4)
        return g
    shape_sequence("踏板 · 活榫",None,every(3),slats)
    for i,(x,sy) in enumerate(((2.512,1),(-12.73,-1))):
        b=V((x,-.311,WH+.294))
        g=Mesh()
        g.tube((x,-.311,-.32),b+Z*.25,.15,POST[2],.138,18)
        g.tube((x,-.311,-.61),(x,-.311,.32),.158,TAR,n=18)
        g.tube(b+Z*.242,b+Z*.263,.124,FLAX[4],n=20)
        junk.lash(g,b-Z*.096,b+Z*.083,.145,HEMP,5,.021,8)
        g.hoop(b+Z*.163,Z,.141,.013,IRON,23)
        junk.coil(g,(x-.318,.497,WH+.033),.339,6,.021,HEMP)
        g.cord([b-X*.149,b+V((-.16,.235,-.018)),b+V((-.39,.411,-.223)),V((x-.544,.314,WH+.029))],.019,HEMP,7)
        g.out('系桩 · 壮缆',bevel=.001)
        def rope(t):
            t+=START
            p=bob(t)@V((-.057,sy*LENGTH*.4465,DRAUGHT*1.431))
            fall=.392+.243*cos(.81*t)-.062*sin(t*1.949)
            return [p]+[mix(p-X*.018,b-X*.13,u)-Z*(fall*4*u*(1-u)) for u in points(.01,1,35)]
        moving_cord('缆绳松紧',None,every(1),rope,.033,HEMP,12)
        a=(0,sy*LENGTH*.4465,DRAUGHT*1.398)
        g=Mesh()
        junk.lash(g,V(a)-Z*.043,V(a)+Z*.081,.086,WARP,4,.019,7)
        g.out("船头缆",parent=ship)
    return ship

def sack(g,i=0,fine=True):
    # Local X follows the warp. Pleated ends and a tied mouth ride on
    # two bands across the broad part of the bundle.
    n=30 if fine else 16
    def pos(x,a,d=0.):
        r=(1-.86*smooth(abs(x),.212,.494))*(1-.059*cos(x*7.7))
        for k in (-1,1):
            r-=.073*(1-smooth(abs(x-k*.227),.012,.061))
        fold=(.032+.04*smooth(abs(x),.19,.46))*cos(9*a+x*3+i)+.021*cos(5*a+x*9.78)
        return V((x,(.232*(1+fold)*r+d)*cos(a),(.221*(1+fold)*r+d)*sin(a)+.019*cos(x*8.9)))
    grid=[-.483,-.456,-.423,-.365,-.317,-.282,-0.245,-.221,-.198,-.173,-.115,-.052,0,.102,
          .179,.214,.228,.242,.27,.316,.363,.415,.454,.47]
    g.rings([[pos(x,a) for a in points(0,tau,n)[:-1]] for x in grid],FLAX_BAG[i%5])
    for k in (-1,1):
        for x in (k*.227-.013,k*.227+.013):
            g.cord([pos(x,a,.005) for a in points(0,tau,n)[:-1]],.013,WARP,6,closed=True)
    g.tube((.452,0,-.012),(.519,0,-.021),.048,FLAX_BAG[i%5],.103,12)
    g.hoop((.458,0,-.013),X,.052,.013,WARP,14)
    if fine:
        g.cord([pos(x,3.852,.002) for x in grid],.006,HEMP,6)
        for x in points(-.422,.368,38):
            g.cord([pos(x,a,.006) for a in (3.79,3.854,3.911)],.002,WARP,4)
    return g

def carrier_y(t):
    return curve([(-12,-5.377),(-2,-5.329),(-.704,-5.187),(0,-4.742),(6,.498),
                  (6.91,1.174),(7.38,1.32),(12.51,1.32),(13.11,1.07),(14.3,-.184),
                  (17.92,-4.341),(18.68,-4.96),(24.,-5.208)],t)[0]

def level(t):
    y=carrier_y(t)
    return altitude(t,y)

def body(t):
    y=carrier_y(t)
    a=pi/2-.231*smooth(t,6.84,7.63)-2.912*smooth(t,11.34,13.06)
    dx=.078*(1-smooth(t,-2.,0))+foot(t).x*(1-smooth(y,-4.823,.06))
    return tr((dx,y,altitude(t,y)),a)

def bundle(t):
    # Right shoulder, two-hand cradle, lowering, full release. At rest
    # the bundle's WORLD transform is fixed, independent of the turning man.
    a=carrier_y(t)
    q=a/.974+.321
    h,w,_,b=stride.rhythm(q)
    sway=1-smooth(t,6.741,7.5)
    rise=smooth(t,6.43,7.89)
    low=smooth(t,7.47,9.612)
    enter=1.-smooth(t,-4.61,-1.782)
    c=V((.181+.298*rise+.034*low,-.315-.038*sin(rise*pi)+.032*low,
        1.393-.339*rise-.827*low-.329*enter))
    clear=ramp(t,2.04,3.33,6.319,7.509)
    c+=V((-.049,-.048,-.032))*clear
    c.z+=sway*(h-.798+.023*b)
    c.y+=sway*.022*w/.028
    return body(t)@tr(c,rf(.091*(1-low),.299*(1-low)-.339*sin(pi*rise)-.194*enter,
                             .057+.049*b*sway-.179*low))

def porter_pose(t):
    y=carrier_y(t)
    q=y/.974+.321
    rising=smooth(t,-3.92,-1.76)
    go=ramp(t,-1.18,.4,6.53,7.51)
    backstep=ramp(t,12.49,13.36,17.72,18.98)
    u=go+backstep
    took=smooth(t,9.614,10.47)
    low=ramp(t,7.43,9.5,9.684,11.055)
    action=stepping(t,y+(1.32-y)*2*(t>12.49),span=.974,weight=u,running=False,
                    phase=.321,pitch=.109)
    handoffs=body(t).inverted()@bundle(min(t,9.62))
    for s in (-1,1):
        # The left hand holds the tied mouth, the other supports the belly.
        v=mix(V((.24,.152,-.145) if s>0 else (-.029,-.151,-.147)),V((.014,.199,.019) if s>0 else (-.092,-.212,-.023)),low)
        grip=handoffs@v
        dest=action['hands'][s][0]
        relax=V((.243+.267*low,.261*s,.763-.389*low))
        free=smooth(t,10.33,11.38)
        action['hands'][s]=hold(mix(grip,mix(relax,dest,free),took),
                    X) if START<11 else hand(mix(relax,dest,free))
    pitch=.309-.131*backstep+.886*low+.246*(1-rising)+.047*go*cos(q*tau)
    pitch=mix(pitch,.091,smooth(t,10.66,11.81))
    height=action['hips'][2]-.358*low
    action.update(hips=(-.055*low,action['hips'][1],height),
      lean=(-.051+.041*took,pitch,-.28*(1-took)+.026*sin(t)),
      nod=(.073*(1-took),.227+.571*low+.056*sin(q*tau),.168-.528*ramp(t,10.56,11.436,11.811,12.92)))
    for s in (-1,1):
        x,w,z,b=action['feet'][s]
        oy=(body(t)@V((x,w,0))).y
        up=altitude(t,oy)-altitude(t,y)
        tilt=atan2(altitude(t,oy+.09)-altitude(t,oy-.09),.18)
        action['feet'][s]=(x+.091*low*s,w+.054*s*low,z+up+.013*(1-smooth(y,-.37,.1)),b+tilt*(1 if t>12.7 else -1))
    return action

def unload():
    section("42  负包   ·   Unloading")
    fine=NAME in ('plank','stack','tally')
    s=1 if fine else 3
    a=human(4473,name="背包脚夫",dye=DYE[11],hat='scarf',role='deck',trim=DYE[7],beard=0,
            pose=lambda t:porter_pose(t+START),frames=every(s),fine=fine)
    follow(a,lambda t:body(t+START),every(s))
    o=sack(Mesh(),2,fine).out('卸下的麻包')
    follow(o,lambda t:bundle(min(9.62,t+START)),every(s))
    return a

def clerk():
    section("43  货垛   ·   On the pile")
    for i in range(8):
        x=1.483+1.124*(i//4)
        y=1.674+.47*(i%4)
        for k in range(1+(i%4>=2)):
            pos=(x-.123*k,y-.19*k,WH+.225+k*.423)
            sack(Mesh(),i+k,False).out("岸上的包",pos,r=(0,.008,.11*sin(2.31*i)))
    g=Mesh()
    bazaar.basket(g,(3.589,1.461,WH),.281,.317,-1,True,1)
    junk.coil(g,(3.597,2.438,WH+.026),.334,6,.023)
    g.out('草编、盘绳')
    def pose(t):
        t+=START
        show=.968*ramp(t,5.77,6.347,8.529,9.972)
        gesture=ramp(t,10.56,11.84,13.687,14.93)+.575*ramp(t,1.1,2.3,3.2,4.1)+show
        look=ramp(t,5.07,8.62,11.42,15.33)
        a=V((.274,-.273,.942))
        b=V((.593,-.334-.117*show,1.124+.068*sin(3.86*t)-.201*show-.094*ramp(t,8.47,8.874,9.147,9.715)))
        return state(t,dx=-.063,height=.688,lean=.261+.093*look,turn=-.101-.199*gesture,
              pitch=.097+.456*look-.312*gesture,yaw=-.101-.281*gesture,
              hands={-1:point(mix(a,b,gesture),V((1,-.418-.361*show,-.28-.594*show))),1:hand((.327,.184,.748))},
              feet={-1:(.316,-.159,0,.016),1:(.386,.231,0,.121)})
    seat=(2.38,2.421,WH+.415)
    human(4487,seat,-2.004,name="点货人",pose=pose,frames=every(2 if NAME in ('stack','tally') else 5),
        fine=NAME in ('tally','stack'),hat="cap",dye=DYE[0],role="street",beard=2)

