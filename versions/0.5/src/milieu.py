"""A connected neighbourhood beside the river. The quay, shops, steps and
bridge are built from the same timber modules as the original crossing.
+X follows the bank towards the bridge. Water Z=0. The jetty is level.
"""
from direction import *
from paint import *
import river, arch, town, fleet, spring, bazaar, junk, traffic, swallows, banks, players
from kinetic import bob

PORT=1.216
BRIDGE=32.
PIER=1.49
CID=1830
DRIFT=texture(mat('Wet retaining stone','514c39'),freq=4.4,contrast=.426,bump=.011)
HONEY=texture(mat('Old fir','906647'),stretch=(.52,10,8),freq=4,contrast=.44,bump=.0034)
GRAIN=texture(mat('Loess by the river','b99b71'),freq=2.09,contrast=.278,bump=.0063)
DEEP=mat('In the stall','29211e',.865)
FAR=mat('Behind the roofs','61705d',.84)


def sea(x0=-37,x1=54,y0=-4,y1=36,grid=.215,shift=0,strength=1.,events=()):
    """Quadrature harmonics on a broad sheet. External impulses
    can inject local radial waves at physical positions and known times."""
    section('20  汴水   •   River')
    xs=np.r_[-200.,x0-22.,np.arange(x0,x1,grid),x1+28.,200.]
    ys=np.r_[-136.,y0-12.,np.arange(y0,y1,grid),y1+16.,108.]
    if NAME=='footbridge' and events:
        # Concentrate resolution where the spectators are pointing, keeping
        # a single continuous surface and a shared, live reflected camera.
        xs=np.sort(np.unique(np.r_[xs[xs< -2.433],np.arange(-2.433,3.023,.042),xs[xs>=3.023]]))
        ys=np.sort(np.unique(np.r_[ys[ys< -18.549],np.arange(-18.549,-13.162,.042),ys[ys>=-13.162]]))
    x,y=np.meshgrid(xs,ys)
    nx,ny=len(xs),len(ys)
    z=.0016*np.sin(4.61*x-5.23*y+np.cos(1.731*y))
    v=np.stack([x,y,z],axis=-1).reshape(-1,3).astype('f')
    g=Mesh()
    g.part(v.tolist(),[(i,i+1,i+1+nx,i+nx) for i in range(nx*(ny-1)) if (i+1)%nx],
           river.surface_material(),True)
    o=g.out('汴河   ·   waves')
    o.shape_key_add(name='平水')
    S['offset']=float(shift)
    def channel(name,dz,fn):
        sk=o.shape_key_add(name=name,from_mix=False)
        sk.slider_min=-1.
        xyz=v.copy()
        xyz[:,2]+=dz.ravel()
        sk.data.foreach_set('co',xyz.ravel())
        for f in every(2):key(sk,f,value=float(fn(seconds(f))))
    for i,(kx,ky,amp,omega) in enumerate(river.HARMONICS):
        theta=(kx*y+ky*x+1.21*np.sin(.481*y+.512*x+1.89*i)+.42*np.sin(1.487*x-.67*y))
        env=amp*(.77+.24*np.sin(.78*x-.47*y+i))*strength
        for j,field in enumerate((np.sin(theta),np.cos(theta))):
            channel(f'水波 {i+1} / {j+1}',env*field,lambda t:cos((t+shift)*omega+j*pi/2))
    for i,(cx,cy,at,amp) in enumerate(events):
        rad=np.hypot(x-cx,y-cy)
        if NAME=='footbridge':
            for j,r in enumerate(np.arange(.03,2.45,.096)):
                field=amp*np.exp(-.653*r)*np.exp(-((rad-r)/.22)**2)*np.cos(18.7*(rad-r))
                channel(f'涟漪 {i+1} / {j+1}',field,lambda t:math_exp(-((t-at-r*1.151)/.103)**2))
            continue
        for j,r in enumerate(np.arange(.05,2.34,.147)):
            field=amp*np.exp(-1.68*r)*np.exp(-((rad-r)/.163)**2)*np.cos(16.5*(rad-r))
            channel(f'触水 {i+1} / {j+1}',field,lambda t:math_exp(-((t-at-r*.823)/.143)**2))
    linear(o.data.shape_keys)
    return o


def math_exp(x):return exp(max(-96,x))


def will(x,y,z,scale=1.,which=0,yaw=0,leaves=.83,wind=1.):
    section('53  柳荫   •   Willows')
    stem,spines=spring.willow(which,leaves)
    a=stem.out('河柳  ·  trunk',(x,y,z-.078),r=(0,.026*sin(which),yaw))
    b=spines.out('柳丝  ·  wind',parent=a)
    spring.gust(b,which*.738,max(42,int(123/wind)))
    a.scale=(scale,)*3
    return a


TREE={}
def tree(p,scale=1.,i=1,pink=False):
    spec=i%4,pink
    if spec not in TREE:
        o=spring.copse(spec[0],pink).out('花木  ·  flowering pear' if pink else '杂树  ·  grove')
        TREE[spec]=o
    else:o=duplicate(TREE[spec])
    o.location=p
    o.rotation_euler.z=2.39*i
    o.scale=(scale,)*3
    return o


def brushline(x,y,z,n=20,dx=5.2,side=1):
    rnd=Random(5637+side)
    section('54  远树   •   Haze')
    g=Mesh()
    for j in range(n):
        point=V((x+dx*j,y+rnd.uniform(-3.,3.),z))
        scale=rnd.uniform(.72,1.374)
        if j%3==1:tree(point,scale,j)
        else:
            for k in range(7):
                root=point+V((rnd.uniform(-2,2),rnd.uniform(-1.,1.),0))
                high=rnd.uniform(2.89,5.53)*scale
                c=root+V((rnd.uniform(-.86,.86),rnd.uniform(-.7,.7),high))
                g.tube(root,c,.21,spring.LIMB,.05,5)
                for l in (0,1,2):
                    a=c+V((cos(2.39*l),sin(2.39*l),rnd.uniform(-1.,.61)))
                    g.ball(a,(1.745*scale,1.51*scale,1.61*scale),rnd.choice(spring.MOTTLE),7,5)
                    spring.patch(g,a,1.31*k,2.49,31,.281,spring.MOTTLE)
    g.out('远林  ·  treetops')


def swallow(pathfn,index=0,size=1.,parent=None):
    section('59  真燕   •   Swallows')
    # Orient the beak from the tangent. Centripetal acceleration controls bank.
    def frame(t):
        p=V(pathfn(t));a=V(pathfn(t-.058));b=V(pathfn(t+.058))
        v=(b-a).normalized()
        if v.length<.1:v=Y
        right=v.cross(Z).normalized()
        if right.length<.1:right=X
        up=right.cross(v)
        acc=(b+a-2*p)/(.058*.058)
        roll=clamp(atan2(acc.dot(right),max(4.,9.81+acc.dot(up))),-.82,.82)
        return tr(p,axes(right,v,up)@ry(roll))
    o=shape_sequence('燕  ·  silk and feather',parent,FRAMES,lambda t:swallows.wings(t+.143*index,index))
    follow(o,frame)
    o.scale=(size,)*3
    return o


def street(x0,x1,y,z=PORT,face=1,near=True,labels=True,gap=(),deep=False):
    section('50  店肆   •   Street')
    rng=Random(4662+face+round(y*11))
    titles=['王家茶坊','李宅絲織','春醪','楊家腳店','香藥鋪','陳家菓子','張記','臨河客舍']
    tags=['茶湯','綢布','酒','','香料','瓜果','竹扇','']
    i=-1;x=x0
    while x<x1:
        i+=1
        w=(3.61,4.153,4.662,3.29)[(i+face)%4]
        x+=w+.72
        d=(3.18,3.892,4.241)[i%3]
        if any(a-w<x<b+w for a,b in gap):
            x+=w+.53
            continue
        sty=(i*7+3+int(y))%11
        levels=1+(i%5 in (1,4))
        fine=(2 if abs(x)<14 else 1) if near else 0
        if deep:fine=0
        j=(i+5*face)%len(titles)
        salon=town.building(x,y+face*(d+rng.uniform(-.29,.27)),0 if face==1 else pi,w,d,3,levels,sty,fine,
                            titles[j] if labels else '',tags[j] if labels and near else '')
        salon.location.z=z-.007
        x+=w+.6


def roomtone(t,i):
    return (.231*sin(1.76*t+i),.111+.13*sin(t*2.7+i*1.23))


def extra(p,angle=0,scale=1.,i=None,trade=False,straw=False,parent=None,fine=False):
    global CID
    CID+=1
    i=i or CID
    def action(t):
        yaw,pitch=roomtone(t,i)
        return players.state(t,yaw=yaw,pitch=pitch,lean=.142 if trade else .04,turn=.043*sin(1.26*t+i),
         hands={-1:players.hand((.38,-.22,1.012+.067*sin(2.91*t+i))),1:players.hand((.256,.23,1.042))} if trade else {})
    return players.human(i,p,angle,parent,scale=scale,hat='straw' if straw else None,
                         pose=action,frames=every(9),fine=fine,name='街坊')


def walker(p,yaw=0,speed=1.,i=None,scale=1.,carrying=False,parent=None,fine=False,hat=None):
    global CID
    CID+=1
    i=i or CID
    period=max(17,round(FPS*scale*1.049/speed))
    dl=period/FPS*speed/scale
    phase=i*.382%1
    dodge=NAME=='barrow' and i==6455
    def across(t):
        # Initially cuts in behind the donkey. Lead with the outside foot
        # before the near end of the axle reaches his hem.
        return -.588*smooth(t,.067,2.513)+.889*smooth(t,2.639,4.049)-.301*smooth(t,4.192,5.318)
    def stride(t):
        d=players.stepping(t,t*speed/scale,running=False,span=dl,phase=phase,yaw=.11*sin(i*2.31),pitch=.056)
        if dodge:
            q=phase+t*FPS/period
            for side,foot in d['feet'].items():
                u=(q+.5*(side<0))%1
                contact=t+(.2885-u)*period/FPS
                land=mix(across(contact),across(contact+period/FPS),smooth(u,.577,1.))
                x,y,z,tilt=foot
                d['feet'][side]=(x,y+(land-across(t))/scale,z,tilt)
            start=ramp(t,2.618,3.268,3.732,4.998)
            away=ramp(t,2.541,3.265,3.468,4.244)
            d['lean']=(-.179*away,.112-.273*start,-.219*start)
            d['hands'][1]=players.hand(mix(d['hands'][1][0],V((.229,.577,1.109+.13*away)),start))
            d['hands'][-1]=players.hand(mix(d['hands'][-1][0],V((.435,-.143,1.186+.138*away)),start))
        if carrying:
            a,m=traffic.yoke_pose(t*FPS/period+phase)
            d['hands'][1]=players.hold(a+m@V((.388,-.01,-.023)),m@V((1,0,-.121)))
        return d
    frames=every(1) if dodge else samples(1,period+1,3)
    a=players.human(i,p,yaw,parent,hat=hat,scale=scale,fine=fine or dodge,role='walk',frames=frames,
                    pose=stride,cycle=not dodge,name='往来  ·  passerby')
    if carrying:traffic.baggage(a,i%14,frames,lambda t:t*FPS/period+phase,(i//2)%3)
    if dodge:move(a,lambda t:V(p)+rz(yaw)@(X*(speed*t)+Y*across(t)),1)
    else:move(a,lambda t:V(p)+rz(yaw)@X*(speed*t),6)
    return a


def bridge(x=BRIDGE,y=15.15,n=23,stands=True):
    section('10  虹桥   •   Distant crossing')
    base=obj('桥心  ·  span',p=(x,y,0),r=(0,0,pi/2))
    prior=set(S.objects)
    arch.structure()
    # Meet the height of the stone abutments on both banks. This street
    # sits lower than the approach at the near end, hence the stair.
    g=Mesh()
    for sign in (-1,1):
        for j in range(7):
            run=10.91+(j+.5)*.889
            top=H-.061 if j>4 else .721+.22*j
            g.box((run*sign,0,top*.5-.12),(.889,8.691,top+.24),STONE[4])
            for s in (-1,1):
                for i in range(5):
                    g.box((run*sign,s*4.409,top*(i+.5)/5),(.881,.241,top/5-.009),STONE[(i+j+s)%6])
                g.box((run*sign,s*4.411,top+.029),(.89,.277,.063),STONE[1])
        x0=17.113*sign
        for j in range(5):
            y=sign*(.7+j*.801)
            g.tube((x0,y,-.32),(x0,y,1.466),.136,POST[1],.112,n=12)
        for i in range(8):
            y=(i-3.5)*1.143
            g.box((x0,y,.727),(.194,1.137,1.533),STONE[i%6])
    for j in range(6):
        run=17.093+(j+.5)*.329
        top=H-(j+.13)*(H-PORT)/6.
        g.box((-run,0,top-.147),(.342,8.471,.276),STONE[(j+1)%6])
        g.box((-run+.009,0,top-.015),(.376,8.488,.032),STONE[j%6])
    for s in (-1,1):
        g.slab((-17.11,s*4.18,H+.81),(-19.08,s*4.18,PORT+.817),.109,.087,CARMINE)
        for j in (0,3,6):
            h=H-(H-PORT)*j/6
            g.box((-17.11-j*.328,s*4.18,h+.381),(.121,.131,.932),POST[1])
            g.ball((-17.11-j*.328,s*4.18,h+.872),(.082,.086,.076),PINE)
    g.out('桥头石砌与踏跺  ·  abutments',bevel=.007)
    for i,s in enumerate((-1,1)):
        for u in (-9.067,9.067):
            bazaar.pole(u,s*4.39)
        if stands:
            for j,u in enumerate((-10.7,9.42)):
                bazaar.parasol((u,s*3.19,deck(u)),.91,2.49,(i+j)%3,n=16)
    section('45  桥上   •   Across the span')
    r=Random(559)
    for i in range(n):
        sign=(-1,1)[i%2]
        lane=(i//2)%3
        x0=-14.6+(i//6)*5.1+r.uniform(-.31,.31)
        traffic.walk(2230+i,x0+sign*(traffic.TAKE-D/2)*(.836+.036*lane),sign*(.58+lane*.93),sign,.836+.036*lane,
                     scale=r.uniform(.883,1.043),load=1 if i in (12,15) else None)
    for i in range(13):
        x0=-8.94+i*1.38+.38*sin(i*3.71)
        extra((x0,3.772,deck(x0)),pi/2-.16*sin(i),.82+.14*(i%3),2781+i,True,i%4==0)
    for o in set(S.objects)-prior:
        if not o.parent:o.parent=base
    return base


def barges(crowded=True):
    section('32  系泊   •   Moorings')
    data=[(-13.,3.16,9.14,2.61,'grain'),(14.9,3.6,10.22,2.82,'mat'),
          (6.48,26.2,9.69,2.63,'cabin'),(-13.,26.64,8.43,2.52,'grain')]
    if crowded:data.extend([(-25.,24.77,12.,3.236,'mat'),(17.,26.83,8.,2.1,'skiff'),(-24.,3.7,11.945,3.194,'cabin')])
    for i,(x,y,length,w,kind) in enumerate(data):
        o=fleet.build_hull(length,w,kind,i).out(f'系舟 {i}  ·  {kind}')
        bob(o,(x,y,0),pi/2*(-1 if i%2 else 1)+.051*cos(i),1.7*i,1.17)
        if i in (0,1,2,4):
            extra((.071,length*.403,w*.245*1.13),pi,.941,2280+i,True,i%2==1,o)


def ferry(x0=-26.,y=17.,speed=1.151,sign=1,offset=0.):
    section('32  渡口   •   Ferry')
    a=fleet.build_hull(6.92,1.86,'skiff',12).out('短渡  ·  ferry')
    follow(a,lambda t:tr((x0+sign*speed*t,y+.241*sin(t*.619+offset),.033*sin(t*2.16+offset)),
                         rf(.011*sin(t*2.04),.009*cos(t*1.98),-sign*pi/2+.034*sin(.9*t+offset))))
    extra((.13,.317,.19),.58,.94,2289,False,False,a)
    extra((-.21,1.07,.23),pi,.973,2292,True,False,a)
    # The sweep and its two moving grips are driven by the same pivot.
    def stick(t):
        w=2.46*t+offset
        d=V((.49+.19*cos(w),-.866,-.585+.192*sin(w))).normalized()
        return V((.556,-2.87,.875)),d
    g=Mesh()
    g.tube(-Z*1.231,Z*2.467,.036,PALE,.045,12,True)
    g.ball(Z*2.162,(.042,.12,.471),TEAK[0],14,6)
    o=g.out('短橹  ·  guiding scull',parent=a)
    follow(o,lambda t:tr(stick(t)[0],stick(t)[1].to_track_quat('Z','Y').to_matrix()))
    pos=V((-.17,-2.08,.278))
    def row(t):
        p,d=stick(t)
        return players.state(t,lean=.233+.122*cos(2.46*t+offset),yaw=-.35,
           hands={s:players.hold(rz(pi/2)@(p-d*(.9-s*.099)-pos),rz(pi/2)@d) for s in (-1,1)})
    players.human(2294,pos,-pi/2,a,hat='straw',role='deck',pose=row,frames=every(5),fine=False)
    return a


def bank(y=29.61,side=1,z=H):
    section('20  对岸   •   Far bank')
    g=Mesh()
    g.box((0,y+side*39,-2.5+z),(200,78,4.998),GRAIN)
    r=Random(1623+side)
    for j in range(4):
        length=1.213
        for i in range(-54,55):
            g.box((i*length+length*.5*(j%2),y+side*(.112+.042*j),z*(j+.5)/4),
                  (length-.018,.716,z/4-.0125),r.choice(STONE))
    for x in range(-49,51,2):
        g.tube((x,y-side*.533,-.27),(x,y-side*.533,z-.264),.126,POST[0],.092,9)
        g.hoop((x,y-side*.533,z-.461),Z,.094,.022,HEMP,10)
    for j in range(35):
        a=r.uniform(-40,40)
        for i in range(r.randint(4,18)):
            x=a+r.uniform(-.56,.56)
            pos=V((x,y-side*r.uniform(.313,.85),-.14))
            g.ball(pos,(.193,.244,r.uniform(.127,.328)),r.choice(STONE),7,4)
        for i in range(42):
            p=V((a+r.uniform(-.492,.456),y-side*r.uniform(.434,.79),-.116))
            b=p+spring.unit(2.39*i)*.194+Z*r.uniform(.44,.823)
            v=spring.unit(2.39*i+.73)*.021
            g.shard(p,mix(p,b,.59)+v,b,mix(p,b,.51)-v,r.choice(spring.REED))
    g.out('岸石与苇丛')
    return g


def far_side(wide=True,with_bridge=True,boats=True):
    bank()
    street(-52,55,36.4,H,1,False,True,gap=[(26,38)])
    if wide:
        street(-55,57,46.,H,1,False,False,deep=True)
        brushline(-55,52.4,H,23)
    for i,x in enumerate((-32,-18,-6.21,5.,18.94,41.)):
        if i%2==1 and wide:will(x,31.27,H,.971+.17*cos(i),i,1.23*i,leaves=.61)
        else:tree((x,31.8,H),1.12,i)
    for i in range(12 if wide else 4):
        x=-23+3.92*i
        walker((x,31.9+(-1)**i*.67,H),pi*(i%2),.76+i%3*.1,2341+i,scale=.92)
    if with_bridge:bridge(n=39 if wide else 18)
    if boats:barges(wide)


def landing(cargo=True,rail=False):
    section('22  柳浦   •   Jetty')
    g=Mesh()
    g.box((0,-21.55,PORT-1.002),(124,40,2.),GRAIN)
    for i in range(-48,49):
        g.box((1.19*i,-1.575,PORT-.658),(1.18,.422,1.293),STONE[i%6])
    g.box((0,-.011,PORT-.276),(96,2.916,.388),HEART)
    for i in range(-131,132):
        x=i*.356
        g.box((x,-.053,PORT-.054),(.351,3.099,.108),TEAK[i%6])
        for y in (-1.39,1.296):
            for dx in (-.129,.129):
                g.tube((x+dx,y,PORT-.009),(x+dx,y,PORT+.0016),.0094,IRON,n=8)
    g.box((0,1.459,PORT-.188),(93,.133,.157),FLAX[1])
    for i in range(-11,11):
        x=1.949+i*3.8
        h=PORT+.316
        g.tube((x,PIER,-1),(x,PIER,h),.128,POST[i%4],.119,n=16)
        g.tube((x,PIER,h),(x,PIER,h+.014),.116,FLAX[0],n=16)
        for at in (PORT+.17,PORT+.197,PORT+.225,.46,.491):
            g.hoop((x,PIER,at),Z,.127,.018,HEMP,21,6)
        g.tube((x,PIER,-.26),(x,PIER,.263),.131,WET,n=16)
        if rail and -3<i<2:
            g.tube((x,PIER,h),(x,PIER,PORT+.855),.087,POST[1],.073,n=12)
            g.ball((x,PIER,PORT+.87),(.096,.096,.078),PINE,12,7)
    if rail:
        for z in (.324,.776):
            g.box((.049,PIER,PORT+z),(11.42,.116,.099),CARMINE)
    g.out('木栈、系桩与铁钉',bevel=.0038)
    if cargo:
        produce=Mesh()
        for j,x in enumerate((-10.,-3.8,6.392,9.4,12.66)):
            for i in range(3):
                p=V((x+.302*(i%2),-1.171-i*.58,PORT))
                town.crock(produce,p,.271,.524+.049*i,town.VATS[(i+2*j)%6],tied=True)
            bazaar.chest(produce,(x-1.05,-1.811,PORT),.9,.66,.532)
            bazaar.basket(produce,(x-.91,-1.81,PORT+.531),.247,.275,0)
            junk.coil(produce,(x+.274,1.076,PORT+.017),.312,6,.02)
        produce.out('码头货物  ·  jars, crates and rope')


def near_side(wide=True,willow=True,footfall=True):
    street(-45 if wide else -20,24 if wide else 18,-8.68,PORT,-1,True,True)
    if wide:
        street(-41,43,-16.52,PORT,-1,False,False,deep=True)
        brushline(-51,-24.,PORT,19,side=-1)
    if willow:
        will(-2.21,-1.978,PORT,.934,2,.814,leaves=.934)
        will(7.91,-1.865,PORT,1.11,1,-.514,leaves=.856)
    for i,x in enumerate((-19.2,-13.71,-8.21,4.94,11.32,16.9)):
        tree((x,-4.64-.211*cos(i),PORT),.93+.136*cos(i),i,pink=(i==3))
    section('52  茶坊   •   Quay fair')
    for i,x in enumerate((-10.874,-4.729,1.954,8.51,13.42)):
        bazaar.parasol((x,-5.94,PORT),1.207,2.648,i%3)
        g=Mesh()
        for dx in (-.738,.738):
            for dy in (-.231,.231):
                g.box((x+dx,-5.14+dy,PORT+.414),(.064,.072,.828),POST[1])
        g.box((x,-5.14,PORT+.832),(1.719,.731,.085),FLAX[1])
        bazaar.wares(g,x,-5.14,PORT+.875,0 if i%2 else 2,1)
        g.out('茶桌  ·  roadside stall')
        extra((x+.446,-5.863,PORT),pi/2,.96,2390+i,True,i%3==1)
    if footfall:
        section('45  柳下行人')
        for i in range(10 if wide else 6):
            left=i%2==1
            x=-13+2.91*i
            walker((x,-3.694+.812*left,PORT),pi*left,.94+.13*sin(2*i),2468+i,
                   scale=.886+.095*(i%3),carrying=i%5==0)


def petals(region=(-4.,5.,-1.,2.),height=4.,n=31,wind=.322,offset=0.):
    """Fallen pear petals descend and tumble with the breeze."""
    section('54  风中的花   •   Pear blossom')
    rnd=Random(9843)
    g=Mesh()
    for j in range(5):
        a=tau*j/5
        u=spring.unit(a)
        v=spring.unit(a+pi/2)
        g.shard(ORIGIN,u*.0091+v*.006,u*.016+Z*.005,u*.011-v*.006,spring.BLOSSOM[j%4])
    g.ball((0,0,.001),(.004,.004,.003),DYE[5],7,4)
    stem=None
    for i in range(n):
        o=g.out('梨花  ·  blossom') if not stem else duplicate(stem)
        stem=o
        a=V((rnd.uniform(*region[:2]),rnd.uniform(*region[2:]),rnd.uniform(.26,height)+PORT))
        phase=rnd.uniform(-pi,pi);speed=rnd.uniform(.22,.56)
        def gust(t):
            t+=offset
            z=max(PORT+.026,a.z-t*speed)
            dt=min((a.z-.026-PORT)/speed,t)
            p=V((a.x+wind*dt+.159*sin(2.66*dt+phase),a.y+.16*cos(2.211*dt+phase),z+.06*sin(2.87*dt+phase)*smooth(z,PORT,PORT+.2)))
            return tr(p,rf(.45*sin(phase+dt*2),dt*2.43+phase,3.11*dt))
        follow(o,gust,every(4))
        o.scale=(rnd.uniform(.65,1.21),)*3


def frond(p,span=1.77,width=1.,n=7,direction=1):
    g=Mesh()
    for j in range(n):
        a=V(p)+V((width*j/max(1,n-1),.12*sin(j),.18*cos(j*1.91)))
        length=span*(.94+.14*cos(j*3.09))
        def stem(t):
            return a+V((direction*(-.12*t+.35*t*t),.114*cos(5*t+j),-length*t))
        g.cord([stem(t) for t in points(0,1,21)],[.009-.0064*t for t in points(0,1,21)],spring.TWIG,n=5)
        for k,t in enumerate(points(.04,1.,23)):
            spring.leaf(g,stem(t),j*.421+pi*(k%2)+.11*k,.158+.041*cos(k*2.11))
    o=g.out('前景柳梢  ·  fronds')
    spring.gust(o,.619,101)
    return o


def backwater():
    section('58  远埠  ·  Bend beyond the bridge')
    g=Mesh()
    g.box((102,19,-.289),(40,58,2.42),GRAIN,(0,0,.342))
    g.out('回汊  ·  distant bank')
    for i in range(11):
        y=-20.+7.13*i
        x=92.-.32*y
        o=town.building(x,y,-pi/2+.34,3.167,3.26,3,1+(i%4==0),i,0)
        o.location.z=.86
        tree((x-6.72,y,.86),1.27+.2*cos(i),i)
    for i in range(3):
        a=fleet.build_hull(9.03,2.61,('cabin','grain','mat')[i],i).out('远篷  ·  distant barges')
        bob(a,(51.72+7.43*i,9.11+i*5.4,0),-.42+i*.74,i)


def freighter(position,*,lowered=False,offset=0.,crew=True,rail=False):
    section('30  船舷  ·  River freighter')
    root=obj('汴河漕船  ·  freighter')
    junk.hull(root,True)
    junk.houses(root,True)
    junk.winches(root,True)
    junk.rudder(root)
    spar=junk.rig(root)
    if lowered:
        for o in list(root.children_recursive):
            if o.type=='MESH' and o.data.shape_keys:
                ks=o.data.shape_keys
                if ks.animation_data and not ks.use_relative:
                    f=next(f for f in ks.animation_data.action.fcurves if f.data_path=='eval_time')
                    a=f.evaluate(47*FPS+1)
                    ks.animation_data_clear()
                    ks.eval_time=a
        spar.animation_data_clear()
        spar.rotation_euler=(junk.tip_angle(47.),0,0)
    if rail:
        g=Mesh()
        for y in (3.471,5.53):
            g.box((-2.071,y,1.508),(.092,.104,.854),POST[1])
            g.box((-2.071,y,1.933),(.123,.121,.063),HEART)
            g.hoop((-2.071,y,1.888),Z,.071,.009,HEMP,14)
        g.box((-2.071,4.501,1.858),(.108,2.229,.107),TEAK[1])
        g.box((-2.071,4.501,1.521),(.08,2.079,.073),TEAK[3])
        g.out('扶手  ·  removable beech rail',parent=root,bevel=.008)
    if crew:
        section('32  甲板  ·  Sailors')
        extra((.574,3.798,junk.FORE),.622,.99,2514,True,False,root)
        extra((.336,6.577,junk.HEAD),1.831,.95,2511,False,True,root)
        extra((-.682,-7.16,junk.STERN),-.163,.934,2518,True,True,root)
    follow(root,position)
    return root
