"""芝麻巷的人家. Articulated acting rigs for the child, boatman and kite maker.
All grips are expressed in actor space before the root transform. Reels, poles
and tools share their transforms with the hands that operate them.
"""
from direction import *
import stride
import figure as fig
from figure import human, hold, hand, point
import face
from paint import *
import papery as pp
import closeup
from closeup import pinch
closeup.install()
if NAME in ('rush','carry','pursuit','choice','spill','wind','launch','reel','runhome','return','embrace','together','find','strain','echo','loose'):
    import drape
    drape.install()

CHILD=.694
GRAND=.938
FATHER=1.
COAT=texture(mat('小满  ·  vermilion jacket','b53b24',.755),freq=43,contrast=.165,bump=.0006)
TRIM=texture(mat('小满  ·  butter braid','f5c36a',.68),freq=56,contrast=.145,bump=.00053)
PEACH=mat('小满  ·  warm cheeks','df916d',.712)
PEACH2=mat('小满  ·  rouge','db8263',.72)
SASH=mat('小满  ·  azure belt','275460',.76)
OWL=texture(mat('阿公  ·  moss','728163',.77),freq=42,contrast=.145,bump=.0006)
LEMON=mat('茉莉  ·  jasmine','ffe299',.66)
WHO={
  'girl':(915,CHILD,COAT,TRIM,'double',face.SKINS[2],0,'street'),
  'pa':(24,FATHER,DYE[0],DYE[7],'scarf',face.SKINS[0],2,'deck'),
  'pop':(946,GRAND,OWL,DYE[1],'hair',face.SKINS[0],3,'street'),
  'vendor':(964,1.,DYE[8],DYE[4],'bun',face.SKINS[1],0,'robe'),
}


def lift(x,t):
    return value(x,t)


def state(t,*,yaw=0.,pitch=.035,roll=0,lean=.02,sway=0.,turn=0.,
          height=.836,dx=0.,dy=0.,hands=None,feet=None,elbows=None,phase=0.,breath=1.):
    b=breath*sin(2.412*t+phase)
    return dict(hips=(dx,dy,height+.004*b),lean=(sway,lean+.009*b,turn),
                nod=(roll+.008*b,pitch+.014*b,yaw+.012*breath*cos(2.1*t+phase)),
                hands=hands or {},feet=feet or {},elbows=elbows or {})


def run_step(q,span,side):
    p=(q+(.5 if side<0 else 0))%1.
    contact=.402
    u=clamp((p-contact)/(1-contact))
    foot=span*(.5*contact-p+smooth(u))
    push=ramp(p,.23,.447,.53,.83)
    grade=.792*push-.221*(1-smooth(p,0,.135)+smooth(p,.881,1))
    up=.156*sin(pi*u)**1.41+.155*max(0,sin(grade))-.073*min(0,sin(grade))
    return foot,side*(.092+.01*cos(u*pi)),up,grade


def stepping(t,distance,*,running=True,span=None,weight=1.,phase=.18,pitch=-.16,yaw=.0,
             turn=0,reach=0.,hands=None,role='girl'):
    span=span or (1.572 if running else 1.06)
    q=phase+distance/span
    h,sway,a,b=stride.rhythm(q)
    if running:
        feet={s:run_step(q,span,s) for s in (-1,1)}
        h=.792-.044*sin(q*tau*2-.44)
        bend=.225
    else:
        feet=stride.pair(q,span)
        bend=.064
    w=weight
    for s in (-1,1):
        feet[s]=tuple(mix(a,b,w) for a,b in zip((.04*s,.128*s,0,0),feet[s]))
    arms={}
    for s in (-1,1):
        if hands and s in hands:arms[s]=hands[s]
        else:
            swing=-a*s*w
            p=(.122+.14*running*w+(.29 if running else .266)*swing,
               s*(.219+.076*w-.032*swing),.792+w*(.242 if running else .021)+(.251 if running else .078)*swing+.047*swing*swing)
            arms[s]=hand(p)
    return state(t,yaw=yaw,pitch=pitch+.022*w*a,roll=.036*w*b,lean=bend*w+.026+reach,
        turn=turn+.083*w*a,sway=.027*w*b,height=mix(.828,h,w),dx=.016*w,
        dy=w*sway,hands=arms,feet=feet,breath=.35)


def field(mesh,material):
    points=set()
    if material not in list(mesh.materials):return points
    idx=list(mesh.materials).index(material)
    for poly in mesh.polygons:
        if poly.material_index==idx:points.update(poly.vertices)
    return points


def dress(child,head):
    head.scale=(1.263,1.337,1.216)
    jacket=next(o for o in child.children if 'jacket' in o.name)
    mesh=jacket.data
    for i,m in enumerate(mesh.materials):
        if m.name.startswith('Sash'):mesh.materials[i]=SASH
    # A mother-of-pearl clasp on the sash, three brass drops and two stems
    # embroidered on the collar. Model the jewellery clear of the sculpt.
    g=Mesh()
    p=V((.149,-.079,.148))
    g.ball(p,(.01,.029,.027),BRASS,16,10)
    g.ball(p+X*.007,(.009,.017,.019),fig.JADE,16,8)
    for s in (-1,0,1):
        g.cord([p+Y*s*.011,p+V((.004,.016*s,-.023)),p+V((.011,.018*s,-.054+.014*abs(s)))],.0026,SASH)
        g.ball(p+V((.011,.018*s,-.056+.014*abs(s))),(.006,.006,.01),pp.LEAF,12,6)
    g.out('玉扣  ·  clasp',parent=jacket)
    g=Mesh()
    # Small arcing fringe, separate hair locks and red cords round the buns.
    for i in range(-5,6):
        y=i*.014
        top=face.face_point(y*.87,.113,.008)
        low=.061+.02*abs(i)/5+.01*sin(.68*i+.43)**2
        arr=[face.face_point(y*(.84+.16*u)+.007*sin(u*pi),mix(.114,low,u),.006+.002*sin(pi*u))
              for u in points(0,1,7)]
        g.cord(arr,[.014*(1-u**2)+.0011 for u in points(0,1,7)],face.HAIR,n=8)
    for side in (-1,1):
        a=V((-.062,.092*side,.137))
        g.hoop(a,(.1,-.04,.96),.057,.0086,pp.RED,24,7)
        for j in (-1,1):
            q=a+V((.029,.038*side,.011))
            g.cord([q,q+V((-.017,.021*side,.016)),q+V((-.034,.026*side,.007)),
                    q+V((-.056,.04*side,-.026)),q+V((-.066-.022*j,(.034+.015*j)*side,-.075-.021*j))],
                    (.0065,.008,.007,.007,.004),pp.RED2)
        b=a+V((.036,.032*side,.027))
        for n in range(6):
            v=V((.011*cos(tau*n/6),.013*cos(tau*n/6)*side,.017*sin(tau*n/6)))
            g.ball(b+v,(.011,.011,.012),LEMON,10,7)
        g.ball(b+V((.008,.008*side,.001)),(.011,.011,.011),pp.RUBY,12,9)
        g.cord([a+V((.008,.051*side,0)),a+V((.021,.054*side,-.04)),a+V((.024,.055*side,-.067))],.0016,BRASS)
        g.ball(a+V((.024,.055*side,-.067)),(.006,.006,.011),pp.CELADON,12,7)
    g.out('茉莉  ·  ribbons and jasmine',parent=head)
    # Adjust eyes and blush to the slightly different width of each cheek.
    rng=Random(48293+915)
    breadth=rng.uniform(.904,1.112)
    scale=rng.uniform(.953,1.063)
    chin=rng.uniform(-.007,.007)
    eyes=next(o for o in head.children if 'lids' in o.name)
    for v in eyes.data.vertices:
        x,y,z=v.co
        d=y-math_copysign(.0435*mix(breadth,1.,.6),y)
        v.co.y+=d*.235
        v.co.x-=d*math_copysign(.096,y)-.0003
        v.co.z=.004+(z-.004)*1.42
    g=Mesh()
    def at(y,z,r):
        p=face.face_point(y,z,r)
        p.y*=mix(breadth,1.,smooth(z,-.054,.059))
        p.z*=scale
        p.x+=chin*(1-smooth(z,-.117,-.034))
        return p
    for s in (-1,1):
        for i,(w,h,color) in enumerate([(.018,.008,PEACH),(.013,.0047,PEACH2)]):
            g.rings([[at(s*(.059+w*r*cos(a)),-.027+h*r*sin(a),.00048+i*.0003)
                      for a in points(0,tau,24)[:-1]] for r in (.001,.5,1)],color,False,True)
        for j in (-1,1):g.ball(at((.059+j*.004)*s,-.026,.0013),(.0011,.001,.0017),LEMON,8,5)
    g.out('胭脂  ·  cheek colour',parent=head)


def math_copysign(x,y):return -x if y<0 else x


def expression(head,feeling,blink=None,voice=None):
    if feeling is not None:
        m=head.data
        if not m.shape_keys:head.shape_key_add(name='静',from_mix=False)
        smile=head.shape_key_add(name='眉眼  ·  expression',from_mix=False)
        smile.slider_min=-1.
        lip=field(m,face.LIP)
        for i in lip:
            p=smile.data[i].co
            if -.079<p.z<-.046 and abs(p.y)<.03 and p.x>.077:
                p.z+=.0083*(p.y/.023)**2-.00092
                p.y*=1.073
        for i in field(m,face.HAIR)|field(m,face.SILVER):
            p=smile.data[i].co
            if .014<p.z<.048 and .012<abs(p.y)<.08 and p.x>.063:
                p.z+=.0035*((abs(p.y)-.036)/.03)-.0017
        for f in every(2):
            key(smile,f,value=value(feeling,seconds(f)))
        linear(m.shape_keys)
    if blink is not None:
        eyelid=next(o for o in head.children if 'lids' in o.name)
        eyelid.animation_data_clear()
        eyelid.scale=(1,1,1)
        eyelid.location=(0,0,0)
        for t in blink:
            for d,s in ((-3,1.),(-1,.31),(0,.083),(1,.151),(4,1.)):
                key(eyelid,round(t*FPS)+1+d,scale=(1.,1.,s),location=(0.,0.,.0038*(1-s)))
        linear(eyelid)
    if voice:
        # A short intake of breath or a call. The mouth opens into the
        # sculpted lip while the cheeks and head remain independently keyed.
        g=Mesh()
        g.ball(ORIGIN,(.0036,.016,.0092),face.BROW,16,8)
        mouth=g.out('唤声  ·  call',parent=head)
        pos=[head.data.vertices[i].co for i in field(head.data,face.LIP) if
             -.079<head.data.vertices[i].co.z<-.046 and abs(head.data.vertices[i].co.y)<.005]
        p=sum(pos,V())/len(pos) if pos else V((.10,0,-.062))
        for f in every(2):
            u=value(voice,seconds(f))
            key(mouth,f,scale=(.72*u,.51+u*.58,.008+u),location=p+V((.0014,0,-.004))*u)
        linear(mouth)


def actor(who,xyz,theta,pose,*,parent=None,moveby=None,feeling=None,blink=None,voice=None,step=3):
    idx,scale,dye,trim,hat,skin,beard,role=WHO[who]
    a=human(idx,xyz,theta,parent,name={'girl':'小满','pa':'船工  ·  爹','pop':'阿公','vendor':'卖果人'}[who],
           dye=dye,trim=trim,hat=hat,skin=skin,beard=beard,role=role,scale=scale,
           fine=True,frames=every(step),pose=pose)
    head=next(o for o in a.children if o.name.startswith('面 ·'))
    if who=='girl':dress(a,head)
    if who in ('girl','pop','pa'):
        # Relax the inner brow on the three family portraits.
        for i in field(head.data,face.HAIR)|field(head.data,face.SILVER):
            v=head.data.vertices[i].co
            if .014<v.z<.048 and .012<abs(v.y)<.08 and v.x>.063:
                v.z+=.0065*(1.-smooth(abs(v.y),.018,.071))
        if head.data.shape_keys:
            for block in head.data.shape_keys.key_blocks:
                for i in field(head.data,face.HAIR)|field(head.data,face.SILVER):
                    v=block.data[i].co
                    if .014<v.z<.048 and .012<abs(v.y)<.08 and v.x>.063:v.z+=.0065*(1.-smooth(abs(v.y),.018,.071))
    expression(head,feeling,blink,voice)
    if moveby:follow(a,moveby)
    return a


def palm(p,axis):return V(p),'loose',V(axis)


def tap(t,beats):
    v=0
    for at in beats:
        v+=ramp(t,at-.14,at,at+.035,at+.196)
    return min(1.,v)


def wheel_at(t,raise_by=0.,near=.0,phase=.0):
    y=.017*sin(2.43*t+phase)
    pos=V((.356+near+.011*cos(t*2.19+phase),y,1.012+.014*sin(t*2.41+phase)+raise_by))
    return tr(pos,rx(.051*sin(1.8*t+phase))@ry(-.062)@rz(.025*cos(2.6*t)))


def grip(m,taps=None):
    h={s:hold(m@V((0,s*.174,0)),m.to_3x3()@Y) for s in (-1,1)}
    if taps is not None:
        # The end of the index finger touches the top edge of the wooden cheek.
        axis=V((.853,.409,-.438)).normalized()
        offset=axis.to_track_quat('X','Z').to_matrix()@V((.087,.027,-.004))
        p=V((.011,-.095,.126+.096*(1-taps)))-offset
        h[-1]=point(m@p,m.to_3x3()@axis)
    return h


def reel(a,fn,spin=None):
    root=pp.wheel(a,spin)
    follow(root,fn)
    return root
