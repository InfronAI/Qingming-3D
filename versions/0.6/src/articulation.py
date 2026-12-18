"""Native facial acting for the Song handscroll figures. Blender Python.

Keep the carved skull, hats and painting palette. Retire the first film's
painted mouth and wordless call shapes on the people recast in this film.
New geometry follows the same skull profile and the same per-actor variation.
"""
from face import *
from kinetic import shape_sequence
from blocking import NOTES
from speech_motion import speech,control
from casting import cast

CAVITY=mat('口腔 · aubergine','3e2024',.72)
UPPER=mat('上唇 · madder','964939',.64)
LOWER=mat('下唇 · clay','b8664e',.58)
INCISOR=mat('牙 · ivory','e3c7a6',.63)
TONGUE=mat('舌 · rose','9b4541',.68)
NECK=V((.006,0,.053))
COLLAR=V((.008,0,.614))

def geometry(idx,amount,purse,spread,smile):
    r=Random(48293+idx)
    breadth,length,chin=r.uniform(.904,1.112),r.uniform(.953,1.063),r.uniform(-.007,.007)
    # A slightly asymmetric smile. The lower lip and jaw take a larger
    # share of the motion. Curved patches taper at each commissure.
    w=.0212-.0060*purse+.0031*spread+.0035*smile+.0027*amount
    h=.00136+.0206*amount
    grid=points(-1,1,19)
    def point_on_skin(u,ratio,add):
        edge=max(.0001,1-u*u)
        y=w*u
        smile_z=(.00235+.0062*smile)*u*u+.00095*smile*u
        z=-.0602+smile_z+(.273-(1-ratio))*h*edge**.753
        if ratio>1:z+=.00325*(ratio-1)*edge**.534
        if ratio<0:z+=.0037*ratio*edge**.52
        x=face_point(y,z).x+add+.0015*purse*edge
        x+=chin*(1.-smooth(z,-.117,-.034))
        y*=mix(breadth,1.,smooth(z,-.054,.059))
        drop=jaw_factor((x,y,z*length),length)
        return (x-.0016*drop*amount,y,z*length-.0091*amount*drop)
    g=Mesh()
    def band(params,m):
        g.shell([[point_on_skin(u,d(u) if callable(d) else d,lift) for u in us] for d,lift,us in params],m,True)
    band([(v,.00298,grid) for v in (0.,.25,.5,.75,1.)],CAVITY)
    # Rounded vermilion edges, relief on the center of the upper lip.
    ratio=.0031/(.00325+h)
    band([(-ratio,.00105,grid),(-ratio*.5,.00496,grid),(.009,.00446,grid)],LOWER)
    band([(.993,.00461,grid),(1+ratio*.49,.00511,grid),
          (lambda u:1+ratio*(.72+.188*sin(pi*abs(u))**2),.00109,grid)],UPPER)
    cap=points(-.736,.736,15)
    pale=(.24+.124*spread)*(1.-.871*purse)*smooth(amount,.132,.447)
    band([(lambda u:1.-pale*(1-.242*abs(u)),.00327,cap),(1.,.00328,cap)],INCISOR)
    band([(.0,.00319,cap),(lambda u:.313*smooth(amount,.38,.877)*(1-u*u),.00322,cap)],TONGUE)
    return g

def jaw_factor(p,length):
    x,y,z=p
    return (1.-smooth(z/length,-.109,-.044))*smooth(x,-.044,.048)*(1.-.53*smooth(abs(y),.031,.103))

def vertex_groups(mesh):
    by_material={}
    for p in mesh.polygons:
        m=mesh.materials[p.material_index].name
        by_material.setdefault(m,set()).update(p.vertices)
    return by_material

def rig(head,idx):
    if head.data.users>1:head.data=head.data.copy()
    if head.data.shape_keys:head.shape_key_clear()
    mesh=head.data
    groups=vertex_groups(mesh)
    # Nose and inner ears share the terracotta material. Select by position.
    mouth=set()
    for m in ('Burnt sienna','Brown ink'):
        for j in groups.get(m,()):
            x,y,z=mesh.vertices[j].co
            if x>.079 and abs(y)<.033 and -.079<z<-.042:
                mouth.add(j)
    assert len(mouth)>=35,(idx,len(mouth),list(groups.keys()))
    for j in mouth:mesh.vertices[j].co.x-=.046
    mesh.update()
    head.shape_key_add(name='平静 · base',from_mix=False)
    jaw=head.shape_key_add(name='颌 · speech',from_mix=False)
    brow=head.shape_key_add(name='眉 · response',from_mix=False)
    rng=Random(48293+idx)
    rng.uniform(.904,1.112)
    length=rng.uniform(.953,1.063)
    for j,v in enumerate(mesh.vertices):
        f=jaw_factor(v.co,length)
        if f>0:
            p=jaw.data[j].co
            p.z-=.0091*f
            p.x-=.0016*f
    for j in groups.get('Black tea',set())|groups.get('Silver hair',set()):
        x,y,z=mesh.vertices[j].co
        if x>.069 and .013<abs(y)<.083 and .016<z<.057:
            p=brow.data[j].co
            p.z+=.0042+.0052*(.08-abs(y))/.08
            p.x+=.00027
    lids=next((ob for ob in head.children if ob.name.startswith('眨眼')),None)
    eyes=None
    if lids:
        if lids.data.users>1:lids.data=lids.data.copy()
        if lids.data.shape_keys:lids.shape_key_clear()
        m=lids.data
        gs=vertex_groups(m)
        lids.shape_key_add(name='瞳 · centre',from_mix=False)
        gaze=lids.shape_key_add(name='望 · lateral',from_mix=False)
        glance=lids.shape_key_add(name='望 · height',from_mix=False)
        gaze.slider_min=glance.slider_min=-1.
        for j in gs.get('Polished eye',set())|gs.get('Oyster white',set()):
            x,y,z=m.vertices[j].co
            if j not in gs.get('Polished eye',set()) and (x<.099 or z<.0042 or abs(y)>.046):
                continue
            p=gaze.data[j].co
            p.y+=.0033
            p.x-=(.00156 if y>0 else -.00156)
            glance.data[j].co.z+=.0019
        eyes=gaze,glance
    return jaw,brow,eyes

def action_frames(knots,begin,end):
    a=max(1,round((knots[0][0]-begin-.26)*FPS)+1)
    b=min(end,round((knots[-1][0]-begin+.26)*FPS)+1)
    return range(a,b+1)

def look(knots,t):
    for group in knots:
        a,b=group[0][0],group[-1][0]
        if a-.251<t<b+.251:
            k=ramp(t,a-.247,a,b,b+.247)
            p=curve(group,t)
            u=curve(group,t+.066)
            return (*p,k,(u[0]-p[0]),(u[1]-p[1]))
    return (0.,)*8

def channel(obj,attr):
    base=getattr(obj,attr).copy()
    curves=[]
    if obj.animation_data and obj.animation_data.action:
        curves=[c for c in obj.animation_data.action.fcurves if c.data_path==attr]
    def get(f):
        val=base.copy()
        for c in curves:val[c.array_index]=c.evaluate(f)
        return val
    return get

def person(root,head,idx,begin,end):
    beats=speech(idx,begin,end)
    notes=[n for n in NOTES.get(idx,[]) if n[-1][0]>begin-.3 and n[0][0]<begin+end/FPS+.26]
    if not beats and not notes:return None
    jacket=next(ob for ob in root.children if ob.name.startswith('交领与系带'))
    chest=channel(jacket,'location')
    body=channel(jacket,'rotation_euler')
    loc=channel(head,'location')
    angles=channel(head,'rotation_euler')
    # Resolve any old cycling head performance into the local time base.
    # Feet, carried loads, shoulders and contact animations remain independent.
    samples=[(f,loc(f),angles(f)) for f in range(1,end+1)]
    head.animation_data_clear()
    jaw,brow,eyes=rig(head,idx)
    express=set([1,end])
    for note in notes:express.update(action_frames(note,begin,end))
    for beat in beats:express.update(beat.frames(begin,end))
    stats=[]
    poses={}
    for f,position,original in samples:
        t=begin+seconds(f)
        yaw,pitch,roll,smile,attention,k,early_x,early_z=look(notes,t)
        a,purse,wide,energy,mute=control(beats,t)
        tilt=original.copy()
        phase=idx*.713
        vitality=sin(phase+t*2.62)
        tilt.z=mix(original.z,yaw+.012*vitality,k)
        tilt.y=mix(original.y,pitch+.012*sin(t*3.1+phase),k)
        tilt.x=mix(original.x,roll+.011*vitality,k)
        tilt.y-=.019*energy
        tilt.x+=.009*energy*sin(t*8.81+phase)
        # The upper edge of the collar leans with the torso. Pivot around
        # the top of the modelled neck, even on a steep forward lean.
        joint=chest(f)+body(f).to_matrix()@COLLAR
        head_position=mix(position,joint+tilt.to_matrix()@NECK,k)
        key(head,f,location=head_position,rotation_euler=tilt)
        if f in express:
            key(jaw,f,value=a)
            key(brow,f,value=clamp(k*attention+.221*energy+.086*smile))
            if eyes:
                key(eyes[0],f,value=clamp(k*(2.52*early_x+.432*yaw),-1.,1.))
                key(eyes[1],f,value=clamp(k*(-1.76*early_z-.77*pitch),-1.,1.))
            poses[f]=(a,purse,wide,k*smile)
            stats.append([f,*(round(float(x),5) for x in [a,purse,wide,k*smile,tilt.z,tilt.y,energy])])
    linear(head)
    linear(head.data.shape_keys)
    if eyes:linear(eyes[0].id_data)
    # One absolute mouth shape per sampled frame. No callback, audio driver,
    # frame-history or cache outside the saved .blend is needed on playback.
    def at(local):
        return geometry(idx,*poses[1+round(local*FPS)])
    lips=shape_sequence('言语 · %04d'%idx,head,sorted(express),at)
    lips['person_id']=idx
    lips['lines']=' / '.join(b.line.words for b in beats)
    print('ACT',idx,root.name,len(poses),lips['lines'],flush=True)
    return dict(person=idx,name=root.name,mouth=lips.name,beats=[b.line.key for b in beats],frames=stats)
def direct(scene,begin):
    section('99 人语   •   Visemes')
    castlist=cast(scene)
    items=[]
    for idx,(root,head) in sorted(castlist.items()):
        doc=person(root,head,idx,begin,scene.frame_end)
        if doc:items.append(doc)
    scene['actor_count']=len(items)
    scene['version']='0.5'
    scene.frame_set(1)
    return items
