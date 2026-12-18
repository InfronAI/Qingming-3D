"""Hip-to-knee panels for the two deep crouches.

The normal gait uses horizontal sections across the legs. In a squat, these
become degenerate as the thigh approaches horizontal, so the fabric follows
the long axis of the thigh instead. The seam at the belt doesn't move.
"""
from direction import *
import figure
normal=figure.skirt
seam=figure.leg


def crouch(g,body,knees,steps,h,length,dye,trim,idx,walk,fine=False):
    begin=len(g.verts)
    normal(g,body,knees,steps,h,length,dye,trim,idx,walk,fine)
    if not fine or length>.317:return
    weight=1.-smooth(h.z,.535,.749)
    if weight<=0:return
    centre=(knees[1]+knees[-1])*.5
    n=34
    angles=points(0,tau,n)[:-1]
    elev=clamp(atan2(centre.x-h.x,h.z-centre.z),-.06,1.21)
    for i,z in enumerate((-length,-length+.024,-length*.674,-length*.426,-length*.22,
                         0,.046,.091,.13,-length+.002,-length+.026)):
        a=clamp(-z/length)
        join=smooth(z,-.038,.123)
        span=mix(.093,(knees[1]-knees[-1]).length*.5,a)
        hip=h+V((.0,0,min(0,z)*.23))
        mid=mix(hip,centre,.869*a)
        pitch=elev*(.502+.31*a)
        fore=V((cos(pitch),0,sin(pitch)))
        for k,phi in enumerate(angles):
            s,c=sin(phi),cos(phi)
            fold=(.004+.005*a)*cos(11*phi+idx*.84-z*1.4)+(.003 if i>=9 else 0.)
            hem=mid+Y*(span*s/sqrt(.11+.89*s*s)+(.108+.021*a+fold)*s)
            hem+=fore*c*(.154+fold+.019*a)
            belt=h+body@V((.128*c,.166*s,z))
            j=begin+n*i+k
            g.verts[j]=mix(V(g.verts[j]),mix(hem,belt,join),weight)


def concealed(g,hip,ank,side,knee,pants,idx,skin,role,fine):
    # At toe-off the rounded top of the linen trousers must not break
    # through the jacket. Taper the hidden layers inside its envelope.
    i=len(g.verts)
    seam(g,hip,ank,side,knee,pants,idx,skin,role,fine)
    if not fine or idx!=915:return
    for j in range(i,len(g.verts)):
        p=V(g.verts[j])
        weight=smooth(p.z-hip.z,-.316,-.241)*smooth(hip.z,.498,.727)
        if weight==0:continue
        a,b=(hip,knee) if p.z>=knee.z else (knee,ank)
        u=clamp((a.z-p.z)/max(.061,a.z-b.z))
        centre=mix(a,b,u)
        centre.z=p.z
        g.verts[j]=mix(p,centre,.751*weight)


def install():
    figure.skirt=crouch
    figure.leg=concealed

