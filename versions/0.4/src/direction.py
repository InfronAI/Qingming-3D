"""Small-set cinematography. Positions in metres, times in shot-local seconds."""
from form import *
from kinetic import shape_sequence, moving_cord, axle
from math import atan, floor
from functools import lru_cache
import silk

X,Y,Z=V((1,0,0)), V((0,1,0)), V((0,0,1))
ORIGIN=V((0,0,0))
D=S.frame_end/FPS
END=S.frame_end
FRAMES=range(1,END+1)
NAME=S.get('shot','study')


def every(step=3):
    return samples(1,END,step)


def rx(a):return Matrix.Rotation(a,3,'X')
def ry(a):return Matrix.Rotation(a,3,'Y')
def rz(a):return Matrix.Rotation(a,3,'Z')
def rf(a,b,c):return Euler((a,b,c)).to_matrix()


def tr(p=(0,0,0),rot=None,scale=1.):
    m=Matrix.Translation(V(p))
    if rot is not None:
        if isinstance(rot,(int,float)):rot=rz(rot)
        elif isinstance(rot,tuple):rot=Euler(rot).to_matrix()
        m=m@rot.to_4x4()
    if scale!=1:m=m@Matrix.Scale(scale,4)
    return m


def world(o,m):
    p,r,s=m.decompose()
    o.location=p
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=r
    o.scale=s
    return o


def follow(o,matrix,frames=FRAMES,scaled=False,cycle=False):
    # Keep quaternion signs continuous when the subject passes through a half-turn.
    prev=None
    o.rotation_mode='QUATERNION'
    for f in frames:
        p,q,s=matrix(seconds(f)).decompose()
        if prev and q.dot(prev)<0:q.negate()
        prev=q
        if scaled:key(o,f,location=p,rotation_quaternion=q,scale=s)
        else:key(o,f,location=p,rotation_quaternion=q)
    linear(o,cycle)
    return o


def move(o,path,step=1):
    for f in every(step):key(o,f,location=path(seconds(f)))
    linear(o)
    return o


def place(name,path,parent=None,step=1):
    return follow(obj(name,parent=parent),path,every(step))


def blink_in(o,first=1,last=END):
    for f,show in [(first-1,False),(first,True),(last,True),(last+1,False)]:
        key(o,f,hide_viewport=not show,hide_render=not show)
    for c in o.animation_data.action.fcurves:
        if c.data_path.startswith('hide_'):
            for p in c.keyframe_points:p.interpolation='CONSTANT'


def pan(t,e=.54):
    return mix(t/D,smooth(t/D),e)


def line(a,b,e=.54):return lambda t:mix(V(a),V(b),pan(t,e))
def number(a,b,e=.54):return lambda t:mix(a,b,pan(t,e))
def path(*knots):return lambda t:V(curve(knots,t))
def channel(*knots):return lambda t:curve(knots,t)[0]
def value(fn,t):return fn(t) if callable(fn) else fn


def camera(eye,aim,mm=48,stop=5.6,focus=None,roll=0,limit=11,pool=0):
    section('00  机位与日色   •   Plate')
    d=bpy.data.cameras.new('镜头  ·  '+NAME)
    d.clip_start=.013
    d.clip_end=470.
    d.display_size=.18
    c=S.camera=obj('摄影机  ·  '+NAME,d)
    if stop:
        d.dof.use_dof=True
        d.dof.aperture_fstop=stop
        d.dof.aperture_blades=9
    if pool:c['pool']=pool
    c['limit']=limit
    def lens(t):
        p=V(value(eye,t))
        target=V(value(aim,t))
        ray=target-p
        assert ray.length>.04
        q=ray.to_track_quat('-Z','Y').to_matrix()@rz(value(roll,t))
        f=int(round(t*FPS))+1
        key(d,f,lens=value(mm,t))
        if focus is None:distance=ray.length
        else:
            v=value(focus,t)
            distance=v if isinstance(v,(int,float)) else (V(v)-p).dot(ray.normalized())
        key(d.dof,f,focus_distance=max(.06,distance))
        return tr(p,q)
    follow(c,lens)
    linear(d)
    return c


# Tint the actual world and sun as well as the offline fill. The .blend
# remains renderable in Cycles and the Metal pass reads the same key light.
SUNS={
    'day':((-18,-12,21),(1,.83,.63),5.1,(1.,1.,1.),(.97,.96,.85),1.0),
    'dawn':((14,7,6),(1,.66,.4),4.05,(.96,.91,1.03),(1.17,.947,.785),1.03),
    'amber':((-9,-6,4.1),(1,.61,.319),5.63,(1.07,.872,.685),(1.236,.939,.675),1.035),
    'room':((-6,-7,9),(1,.812,.55),4.46,(1.09,1.,.933),(1.089,.96,.81),1.092),
    'breeze':((-12,-10,12),(1,.87,.684),4.75,(.937,1.,1.04),(1.01,.959,.814),1.0),
    'haze':((-4,-5,7),(1,.874,.749),3.84,(.978,1.,1.11),(.95,.95,.91),1.0),
    'late':((-9,-6,6.02),(1,.72,.412),4.91,(1.025,.956,.91),(1.179,.965,.75),1.04),
    'dusk':((9,8,3.35),(1,.491,.217),5.88,(1.115,.80,.73),(1.48,.90,.564),1.072),
}


def light(mood='day',sun=None,*,power=1.,fill=1.,gain=1.,fog=155.,start=10.,mirror=True):
    silk.light()
    direction,color,strength,sky,fibre,ev=SUNS[mood]
    src=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
    src.rotation_euler=align(ORIGIN,sun or direction)
    src.data.color=color
    src.data.energy=strength*power
    src.data.angle=.128 if mood in ('room','haze','amber','dawn') else .102
    S['light']=mood
    S['skylight']=[x*fill for x in sky]
    S['horizon']=list(fibre)
    S['gain']=gain*ev
    S['mist_start']=float(start)
    S['mist_depth']=float(fog)
    S['reflection']=mirror
    S.world.mist_settings.start=start
    S.world.mist_settings.depth=fog
    S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8*fill
    bounce=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='AREA')
    bounce.data.energy=340.*fill
    S['bounce']=.6
    return src
