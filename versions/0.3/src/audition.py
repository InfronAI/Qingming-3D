from direction import *
import papery as pp

def birdtest():
    light('day',sun=(-1,-4,3))
    section('70  纸燕   •   Flight article')
    k=pp.kite(stage='patch',bridle=True)
    follow(k,lambda t:pp.flight((.05*sin(3*t),.043*sin(1.63*t),2+.048*sin(t*3)),.293*sin(t*2),.457*sin(t*2.36),.069+.19*sin(t*1.9)))
    pp.ribbons(k,length=.72)
    camera(line((-.1,-2.67,1.68),(.21,-2.38,1.91)),line((0,0,1.74),(0,0,1.935)),number(36,46),9)


def casttest():
    import players as act
    from paint import GROUND
    light('day',sun=(.65,-1.23,1.26))
    section('75  人物小样')
    g=Mesh()
    g.box((0,0,-.065),(16,16,.128),GROUND)
    g.out('ground')
    def pose(t):
        return act.state(t,pitch=-.16+.36*sin(1.62*t),yaw=.51*cos(2.14*t),hands=act.grip(act.wheel_at(t),act.tap(t,[1.,1.69,2.005])))
    a=act.actor('girl',(0,0,0),-pi/2,pose,blink=[1.5,3.94],feeling=lambda t:cos(tau*t*.48))
    act.reel(a,act.wheel_at,lambda t:1.75*t)
    act.actor('pa',(-.63,.192,0),-.915,lambda t:act.state(t,pitch=.5+.15*sin(t),yaw=-.111+.2*sin(t*1.9),turn=.12*cos(t)),feeling=.95)
    act.actor('pop',(.71,.13,0),-2.21,lambda t:act.state(t,pitch=.345+.13*cos(t),lean=.21,yaw=.23+.1*sin(t*1.91)),feeling=.47)
    camera(path((0,-1.53,-5.,1.36),(1.48,-.204,-1.315,.966),(2.82,.36,-1.262,1.159),(5.,1.354,-4.9,1.381)),path((0,0,0,1.013),(1.53,0,-.053,1.033),(2.66,.005,-.082,1.01),(5,0,0,1.101)),46,4.8)
