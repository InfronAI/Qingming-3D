"""A separate miniature photo shoot for the offline screening room.
The cover is not an exposure in the 7,200-frame film.
"""
import os,sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tableau import setup,FPS,ROOT

S,_=setup('cover')
S.frame_end=18
from direction import *
from players import actor,state,grip,reel,CHILD
from windward import lead,contact
import papery as paper
import milieu as bank
from instant import Stage

theta=.277
view=V((cos(theta),sin(theta),0))
right=view.cross(Z)
wharf=V((.391,1.008,bank.PORT))
bearing=pi+theta-.568
base=tr(wharf,bearing,CHILD)


def scene():
    light('late',sun=(-9.12,3.032,5.69),fill=1.193,gain=1.06,power=1.13,fog=83.,start=8.)
    bank.sea(grid=.176,shift=15.91)
    bank.landing()
    bank.near_side(wide=False,willow=True,footfall=False)
    bank.far_side(True,True,False)
    bank.backwater()
    bank.ferry(20.8,7.14,1.237,-1,.127)
    bank.ferry(32.7,18.9,.79,1,1.27)
    bank.ferry(21.,24.,1.68,1,.512)
    bank.petals((-1.74,5.113,.114,3.157),3.73,23,.512,4.661)
    section('60  封面    •   On the spring breeze')
    def fraction(t):return clamp(t*FPS/(END-1))
    def spool(t):
        return tr((.351+.023*fraction(t),-.021,1.148+.076*fraction(t)),
                  rz(-.171)@ry(-.051)@rx(-.199-.161*fraction(t)))
    def waiting(t):
        return state(t,height=.846,lean=.022,turn=.064,yaw=-.132-.264*fraction(t),
                     roll=.159,pitch=-.192-.132*fraction(t),hands=grip(spool(t)))
    child=actor('girl',wharf,bearing,waiting,feeling=.998,step=1)
    reel(child,spool,lambda t:1.126*t)
    def kite(t):
        u=fraction(t)
        p=wharf-right*(1.108+.093*u)+view*(.431+.492*u)+Z*(1.216+.051*u)
        return paper.flight(p,.252-.458*u,-1.297-.161*u,.255)
    k=paper.kite(bridle=True)
    follow(k,kite)
    paper.ribbons(k,'flight',.666,phase=.619,drift=1.472,width=.024)
    paper.billow(k,.054)
    to=lambda t:kite(t)@paper.BRIDLE
    lead(lambda t:contact(base@spool(t),to(t),t),to,.071,r=.00327)
    def bird(t):
        return wharf+view*(3.28+t*1.67)+right*(-.035+.016*t)+Z*(2.196+.85*t)
    bank.swallow(bird,0,1.235)
    bank.swallow(lambda t:bird(t)-right*.317+view*.132+Z*.172,1,1.073)
    def aim(t):
        u=fraction(t)
        return wharf-right*(.516-.056*u)+Z*(.951+.049*u)
    def eye(t):
        u=fraction(t)
        return aim(t)-view*(2.427-.451*u)-Z*(.175+.206*u)
    camera(eye,aim,number(36.83,37.17),6.33,limit=11,focus=lambda t:wharf+Z*1.012)


def shoot(args):
    scene()
    final='print' in args
    base=ROOT/('review' if final else 'work/boards')
    options=tuple(map(int,os.environ.get('COVER','1152,576,1,2304,2048,1024,6,3').split(',')))
    samples=[int(f) for f in args if f.isdigit()] or [1,4,7,10,13,16,18]
    stage=Stage(S,options)
    for f in samples:
        path=base/('cover.png' if final else f'cover-{f:04}.png')
        stage.expose(f,path,16 if final else 8)
    stage.close()


if __name__=='__main__':shoot(sys.argv[sys.argv.index('--')+1:])
