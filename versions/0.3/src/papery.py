"""A painted, bowed bamboo swallow. Paper, silk, bridle and crossbars occupy
separate surfaces. The outer primaries of one wing can unlace independently.
Coordinates are flat on the drawing table, with the beak towards +Y.
"""
from direction import *
from paint import *

INDIGO=texture(mat("玄青  ·  kingfisher ink","183141",.67),freq=68,contrast=.135,bump=.00019)
JET=mat("焦墨  ·  pupil","211a20",.4)
RUBY=texture(mat("朱砂  ·  breast","cd4020",.59),freq=69,contrast=.178,bump=.00023)
SUN=mat("藤黄  ·  apricot","ee9c36",.55)
LEAF=mat("泥金  ·  gilt","f1c064",.46,.20)
SILK=texture(mat("洒金  ·  silk white","ffe6ad",.64),freq=38,contrast=.152,bump=.00028)
PEARL=mat("粉白  ·  glint","fff1ce",.37)
CELADON=texture(mat("石绿  ·  feather","228384",.6),freq=48,contrast=.171,bump=.00022)
SEA=mat("头青  ·  rim","204d63",.65)
SKY=mat("石青  ·  lining","74b9ae",.62)
AZURE=texture(mat("补翅  ·  cotton","326574",.77),stretch=(1,4,1),freq=56,contrast=.238,bump=.00067)
RED=texture(mat("丹缎  ·  streamer","ce271c",.43),freq=41,contrast=.114,bump=.00027)
RED2=texture(mat("缟朱  ·  edge","f24f25",.47),freq=52,contrast=.116,bump=.00024)
TWINE=texture(mat("捻线  ·  twist","e6cf9e",.73),freq=85,contrast=.25,bump=.00055)
BRIDLE=V((0.,.005,.165))
ORBS=[(-.055,.227),(.055,.227)]
POS=1


def paper(x,y):
    return V((x,y,.009-.218*x*x-.055*y*y+.006*sin((y+.09)*10.)*(1-abs(x))))


def spot(x,y,offset=0):
    return paper(x,y)+Z*offset


def hem(g,p,r,m,n=7):g.cord(p,r,m,n=n)


def disk(g,center,dx,dy,m,z,n=32,ellipse=0.):
    x,y=center
    def rim(a,k):
        return spot(x+k*(dx*cos(a)*cos(ellipse)-dy*sin(a)*sin(ellipse)),
                   y+k*(dx*cos(a)*sin(ellipse)+dy*sin(a)*cos(ellipse)),z)
    rows=[[rim(a,t) for a in points(0,tau,n)[:-1]] for t in (.28,.55,.79,1)]
    g.rings(rows,m,False,True)
    g.part([spot(x,y,z),*rows[0]],[(0,i+1,(i+1)%n+1) for i in range(n)],m,True)


def arc(g,c,dx,dy,a,b,m,z,w):
    g.cord([spot(c[0]+dx*cos(t),c[1]+dy*sin(t),z) for t in points(a,b,24)],w,m,n=7)


def wing(s,u,v,lift=0):
    # A swept leading edge, seven scalloped feathers and a very narrow tip.
    top=.127+.295*u-.137*u*u+.032*sin(pi*u)
    low=-.107+.095*u+.296*u*u*u+.012*(sin(7*pi*u)**2)*max(0.,sin(u*pi))**.42
    y=mix(low,top,v)
    x=s*(.039+.591*u+.026*sin(pi*u)*(1-v))
    return spot(x,y,lift)


def rip(v):return .686+.111*v+.018*sin(5*pi*v)**3+.012*sin(18*pi*v)


def skin(g,s,a,b,v0,v1,m,lift=.0,nu=26,nv=5):
    rows=[]
    for v in points(v0,v1,nv):
        lo,hi=value(a,v),value(b,v)
        rows.append([wing(s,x,v,lift) for x in points(lo,hi,nu)])
    g.shell(rows,m,True,s<0)


def wing_part(g,s,stage,piece=False,fringe=True):
    if piece:
        cut0=rip
        cut1=1.
        patched=False
    else:
        cut0=0.
        cut1=rip if s==POS and stage in ('torn','patch','sewing','part') else 1.
        patched=s==POS and stage in ('patch','sewing')
    def band(a,b,m,z=0):
        skin(g,s,cut0,cut1,a,b,m,z,52,6)
    for a,b,m in [(0,.046,INDIGO),(.046,.081,LEAF),(.081,.38,SEA),(.38,.43,CELADON),
                  (.43,.485,SILK),(.485,.645,RUBY),(.645,.695,SUN),(.695,.81,SILK),
                  (.81,.925,INDIGO),(.925,.955,LEAF),(.955,1,INDIGO)]:
        band(a,b,m)
    for v in [0,.045,.42,.486,.695,.82,.925,1]:
        low,high=value(cut0,v),value(cut1,v)
        edge=[wing(s,u,v,.0009) for u in points(low,high,53)]
        hem(g,edge,.0025 if v in (0,1) else .00085,INDIGO if v in (0,1) else LEAF)
    for j in range(7):
        u=(j+.52)/7.4
        if (piece and u<.73) or (s==POS and stage in ('torn','patch','sewing','part') and not piece and u>.69):continue
        # Nested scallops follow the sweep of the bamboo. An ochre vein
        # inside each feather echoes the white stripe on a real swallow.
        def feather(v,k,wide,paint,z,mid):
            t=.5+.5*cos(pi*v)
            center=mid-.057*(1-t)
            y=paint[0]+(paint[1]-paint[0])*v
            half=wide*max(.014,sin(pi*v)**.57)
            return wing(s,center+half*k,y,z)
        for width,yr,tone,z in ((.053,(.088,.386),INDIGO,.0018),(.041,(.127,.377),SKY,.0023),
                              (.033,(.169,.39),SEA,.0028),(.012,(.193,.369),SILK,.0035)):
            g.shell([[feather(v,k,width,yr,z,u) for k in (-1,0,1)] for v in points(0,1,13)],tone,True,s<0)
        if u<.09:continue
        p=wing(s,u-.022,.567,.0011)
        r=.008*(1-.57*u)
        g.ball(p,(r,r,.0021),LEAF,12,5)
    if s==POS and (piece or stage in ('torn','patch','sewing','part')):
        if patched:
            skin(g,s,rip,1.,0,1,AZURE,.00085,21,70)
            for v in (0,.066,.901,.966,1):
                hem(g,[wing(s,q,v,.0025) for q in points(rip(v),1,20)],.002,SKY if v in (.066,.901) else INDIGO)
            hem(g,[wing(s,rip(v),v,.0018) for v in points(0,1,80)],.0028,SEA)
            if stage=='patch':stitches(g)
            for frac,m in [(.862,SKY),(.944,LEAF)]:
                for v in (.26,.48,.70):
                    c=wing(1,frac,v,.0026)
                    g.ball(c,(.0046,.0054,.0011),m,9,5)
        else:
            hem(g,[wing(s,rip(v),v,.0012) for v in points(0,1,80)],.00145,SILK)
            if fringe:
                for i in range(13):
                    v=(i+.5)/13
                    a=wing(s,rip(v),v,.0013)
                    b=a+V(((-1 if piece else 1)*(.003+.004*sin(i)**2),.003*cos(i*2.7),.003*sin(2*i)))
                    g.tube(a,b,.001,TWINE,.00025,5)


def stitches(g,count=11):
    for i in range(count):
        v=(i+.61)/11.57
        for j in (-1,1):
            hem(g,[wing(1,rip(v)+u*.017,v+j*.023*u,.003+.002*(1-u*u)+.001*(j>0))
                   for u in points(-1,1,6)],.00135,PEARL)


def eye(g,i,depth=.009,gaze=1):
    x,y=ORBS[i]
    disk(g,(x,y),.021,.023,JET,depth)
    disk(g,(x-.006,y+.008),.0064,.0067,PEARL,depth+.00056,16)
    disk(g,(x+.006,y-.011),.0028,.0039,SKY,depth+.00065,10)


def head(g,missing=False):
    for r,m,depth in ((.122,INDIGO,.0043),(.115,LEAF,.0049),(.111,INDIGO,.0054)):
        disk(g,(0.,.212),r,r*.89,m,depth,40)
    for j,(x,y) in enumerate(ORBS):
        s=2*j-1
        for radius,m,d in [(.045,SEA,.006),(.04,LEAF,.0067),(.035,SILK,.0075)]:
            disk(g,(x,y),radius,radius*.975,m,d,30)
        if j==0 or not missing:eye(g,j)
        arc(g,(x,y),.047,.046,.35,pi-.35,SKY,.0085,.0015)
        arc(g,(x,.212),.037,.042,pi+.39,tau-.39,RUBY,.0078,.0058)
        for n in (0,1,2):
            a=(.024+n*.013)*s
            hem(g,[spot(a,.182,.007),spot(a*1.26,.162,.006)],.0014,LEAF)
    tip=spot(0,.181,.022)
    for s in (-1,1):
        g.shard(spot(.026*s,.198,.008),spot(0,.219,.008),tip,spot(0,.158,.008),SUN if s>0 else LEAF)
    for r,m,z in ((.017,RUBY,.006),(.0098,LEAF,.007)):
        disk(g,(0,.28),r,r,m,z)
    # Swallow's throat, pearl breast and painted peony.
    for w,h,c,m,z in ((.114,.194,.002,INDIGO,.002),(.102,.172,.004,SUN,.0027),
                      (.098,.162,.003,RUBY,.0033),(.084,.126,-.018,SILK,.0038)):
        disk(g,(0,c),w,h,m,z,40)
    for i in range(8):
        a=tau*i/8+.17
        u,v=cos(a),sin(a)
        disk(g,(.034*u,.034*v-.016),.026,.0124,RUBY,.0042+i*.00008,16,a)
        disk(g,(.034*u,.034*v-.016),.019,.0055,SUN,.0051+i*.00008,12,a)
    for r,m,z in ((.021,INDIGO,.006),(.016,LEAF,.0065),(.01,RUBY,.007)):
        disk(g,(0,-.016),r,r,m,z)
    for i in (-1,1):
        arc(g,(.012*i,-.015),.058,.087,pi/2+i*.19,pi/2+i*2.75,SEA,.005,.0019)


def fork(s,u,v,lift=.0):
    w=.082*(1-u**1.31)+.003
    x=s*(.047+.147*u**1.73+w*v*.73)
    return spot(x,-.064-u*.352,lift)


def core(stage='whole'):
    g=Mesh()
    for s in (-1,1):
        wing_part(g,s,stage)
        for a,b,col in [(-1,-.87,INDIGO),(-.87,-.75,LEAF),(-.75,.74,SEA),(.74,.83,RUBY),(.83,1,INDIGO)]:
            g.shell([[fork(s,u,v) for v in (a,(a+b)/2,b)] for u in points(0,1,23)],col,True,s<0)
        for w,m,z,t in ((.59,SILK,.0013,.88),(.445,CELADON,.0019,.78),(.21,INDIGO,.0024,.68)):
            g.shell([[fork(s,u,k*w*max(0.,sin(u*pi/t))**.62,z) for k in (-1,0,1)]
                     for u in points(.01,t,23)],m,True,s<0)
        for v in (-1,1):hem(g,[fork(s,u,v,.0007) for u in points(0,1,26)],.0023,INDIGO)
    head(g,stage=='draw')
    return g


def framework(stage='whole'):
    g=Mesh()
    for s in (-1,1):
        stop=.696 if s==1 and stage in ('torn','part') else 1.
        hem(g,[wing(s,u,.86,-.006) for u in points(0,stop,32)],.0043,PALE)
        hem(g,[wing(s,u,.41,-.0064) for u in points(0,stop*.89,24)],.0028,BAMBOO)
        hem(g,[fork(s,u,0,-.005) for u in points(0,1,13)],.0039,BAMBOO)
        hem(g,[spot(.064*s*cos(v),.222+.078*sin(v),-.007) for v in points(-pi*.5,pi*.5,24)],.0031,PALE)
        g.cord([wing(s,.03,.86,-.004),spot(0,.13,-.006)],.003,BAMBOO)
    g.cord([spot(0,y,-.0075) for y in points(-.136,.305,24)],.0044,PALE)
    for y in (.133,-.031):
        for i in range(5):
            g.hoop(spot(0,y-.005+i*.0025,-.0061),(0,1,0),.0082,.00155,TWINE,n=12)
    return g


def bow(g,p):
    # The two red loops identify the lost kite on the boat.
    for s in (-1,1):
        g.cord([p+V((s*(.032-.032*cos(a)),.014*sin(a)+.007*(1-cos(a)),.002+.01*sin(a)))
                for a in points(0,tau,28)],.0056,RED2,n=8)
    g.ball(p,(.014,.011,.0096),RED,14,7)
    for i in (-1,0,1):g.hoop(p+X*i*.003,(1,0,0),.0107,.0015,LEAF,14,6)


def harness(g,loose=False):
    for s in (-1,1):
        g.cord([wing(s,.234,.788,.003),BRIDLE],.00137,TWINE)
    g.cord([spot(0,-.102,.005),BRIDLE],.00138,TWINE)
    g.ball(BRIDLE,(.005,.006,.005),RUBY,9,6)


def kite(name='纸燕',stage='whole',parent=None,bridle=False,loops=True,frame=True):
    root=obj(name+'  ·  swallow kite',parent=parent)
    root['wing']=stage
    mesh=core(stage)
    if loops:
        for s in (-1,1):bow(mesh,fork(s,.91,0,.009))
    mesh.out('设色  ·  paper and pigments',parent=root)
    if frame:framework(stage).out('竹弓  ·  spars',parent=root)
    if bridle:
        g=Mesh()
        harness(g)
        g.out('提线  ·  bridle',parent=root)
    return root


def silk_strip(g,nodes,dirs,width):
    for a,b,m in [(-1,-.818,RED2),(-.818,-.737,LEAF),(-.737,.744,RED),(.744,.811,LEAF),(.811,1,RED2)]:
        g.shell([[p+u*width*(.877+.12*sin(i*.21))*v for u in (a,b)]
                 for i,(p,v) in enumerate(zip(nodes,dirs))],m,True)
    a,b=nodes[-2],nodes[-1]
    d=dirs[-1]
    for s in (-1,1):
        g.part([b,b+s*d*width*.91,b+(b-a).normalized()*.047+s*d*width*.96],[(0,1,2)],RED)


def ribbons(k,mode='flight',length=.78,phase=0,drift=1.,width=.018,step=2):
    # Inextensible silk strips. Segment directions propagate from the root
    # with a travelling phase, and the cross-section twists in the airstream.
    def cloth(t):
        g=Mesh()
        for s in (-1,1):
            p=fork(s,.91,0,.009)
            r=[p]
            w=[X]
            for j in range(1,31):
                u=j/30
                a=phase+1.41*s+u*7.31-t*5.68
                b=-3.27*t+11.1*u-1.85*s+phase
                k=.12+.88*u**.61
                if mode=='desk':
                    d=V((s*.48+.47*sin(u*6+s)+.063*u*sin(a),-1,-.12*(1-min(1,u*8))))
                    tilt=.122*sin(a)
                elif mode=='hang':
                    d=V((s*.055+drift*k*.234*sin(a),-1,.07+.13*k*cos(b)))
                    tilt=.38*sin(a+.9)
                elif mode=='float':
                    d=V((s*.141+.26*sin(a),-1,.04*cos(b)))
                    tilt=.19*sin(a)
                else:
                    d=V((s*.191+drift*(.36*sin(b)+k*.54*sin(a)), -1, -.243+drift*.57*k*cos(b*.91)))
                    tilt=1.04*sin(a+.7)+.42*sin(b)
                d.normalize()
                pos=r[-1]+d*length/30
                if mode in ('desk','float'):pos.z=mix(p.z,.001,smooth(u,0,.14))+.0016*(1+cos(b))
                r.append(pos)
                wide=V((cos(tilt),0,sin(tilt)))
                wide=(wide-d*wide.dot(d)).normalized()
                w.append(wide)
            silk_strip(g,r,w,width)
        return g
    return shape_sequence('红绸  ·  twin tails',k,every(step),cloth)


def flight(xyz,bank=0,yaw=0,elevation=.24):
    return tr(xyz,rz(yaw)@rx(pi/2+elevation)@rz(bank))


def billow(k,strength=.048,phase=0):
    """Flex both wings on the crossbow. The central bridle sockets stay put."""
    for o in k.children:
        if o.type!='MESH' or 'twin tails' in o.name:continue
        mesh=o.data
        v=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',v.ravel())
        bend=np.clip((abs(v[:,0])-.20)/.43,0.,1.)**1.75
        if np.max(bend)<.001:continue
        o.shape_key_add(name='无风',from_mix=False)
        sk=o.shape_key_add(name='竹弓弯曲',from_mix=False)
        sk.slider_min=-1.
        v[:,2]+=strength*bend
        sk.data.foreach_set('co',v.ravel())
        for f in every(2):
            t=seconds(f)
            key(sk,f,value=.59*sin(t*5.5+phase)+.23*sin(t*13.6)+.156*cos(t*3.11))
        linear(mesh.shape_keys)


def wheel(parent,spin=None):
    """A child's reel. Its local Y axle fits between both hands."""
    root=obj('小满的线轮  ·  reel',parent=parent)
    g=Mesh()
    g.tube((0,-.249,0),(0,.249,0),.0234,PALE,n=24,smooth=True)
    for s in (-1,1):
        g.tube((0,s*.117,0),(0,s*.239,0),.028,FLAX[0],.027,n=18,smooth=True)
        for y in (.118,.224,.236):
            g.tube(Y*(y-.006)*s,Y*(y+.006)*s,.03,BRASS if y!=.224 else HEART,n=24)
        g.ball(Y*.249*s,(.029,.014,.029),BRONZE,16,9)
        g.ball(Y*.258*s,(.019,.012,.019),LEAF,14,7)
    g.out('握杆  ·  handles',parent=root)
    g=Mesh()
    g.tube((0,-.09,0),(0,.09,0),.061,HEART,n=32,smooth=True)
    for i in range(46):
        g.hoop(Y*(-.082+i*.00364),Y,.079+.0016*sin(i),.0026,TWINE if i%4 else PAPER,40,6)
    for i in range(5):
        line=[]
        for a in points(0,tau,64):
            radius=.076+.0065*ramp(a,0,.36,tau-.39,tau)
            line.append((cos(a)*radius,-.073+.144*i/5+.038*a/tau,sin(a)*radius))
        g.cord(line,.0019,SILK)
    for s in (-1,1):
        g.tube(Y*.083*s,Y*.106*s,.119,FLAX[1],.116,n=48)
        g.tube(Y*.089*s,Y*.097*s,.12,RUBY,n=48)
        for r in (.11,.045):
            g.hoop(Y*.107*s,Y,r,.003,LEAF,40,6)
        for i in range(6):
            a=i*tau/6
            p=V((.078*cos(a),s*.106,.078*sin(a)))
            g.ball(p,(.022,.005,.011),INDIGO,12,6,ry(-a))
            g.ball(p,(.014,.006,.0055),SUN,12,6,ry(-a))
        g.ball((.071,s*.111,0),(.012,.007,.012),BRASS,16,7)
    rotor=g.out('轮与线  ·  wheel',parent=root)
    if spin is not None:
        for f in FRAMES:key(rotor,f,rotation_euler=(0,spin(seconds(f)),0))
        linear(rotor)
    return root
