"""Common postures and leg cycles. Actor +X faces forwards."""
from direction import *
import stride
from figure import human, hold, hand, point
import closeup
closeup.install()
import drape
drape.install()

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
             turn=0,reach=0.,hands=None,role='street'):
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


