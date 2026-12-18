"""The first and last chapters share one jetty. Morning and evening use
the same blocking, willow and mooring posts, with a reversed point of view."""
from direction import *
import milieu as env
import players as ac
from players import actor, state, hand, hold, point
from milieu import PORT, PIER
import papery as pp
from paint import *


def skim():
    light('dawn',sun=(16,4,6.34),fog=139.,start=7.,gain=1.073)
    env.sea(grid=.141,shift=12.44,events=[(-10.73,11.26,1.09,.025)])
    env.far_side()
    env.landing()
    env.near_side()
    env.ferry(-3,20.78,1.26,-1)
    env.backwater()
    env.ferry(30.6,17.62,.996,-1,.68)
    flight=path((-.6,-20.14,10.811,1.724),(0,-16.83,11.17,.728),
                (1.083,-10.76,11.26,.106),(1.77,-7.01,10.957,.45),
                (2.63,-2.14,10.52,1.525),(3.54,2.98,10.037,2.658),
                (4.5,8.46,10.811,3.716),(5.25,12.49,11.391,4.188),
                (6.1,16.412,11.11,5.034),(6.6,19.177,11.37,5.55))
    env.swallow(flight,0,1.107)
    env.swallow(lambda t:flight(t-.234)+V((.212,1.627-.846*sin(t*1.619),.387+.171*cos(3.83*t))),1)
    eye=path((0,-18.674,10.478,1.417),(1.126,-12.984,10.51,.641),
             (2.38,-7.028,10.276,.681),(3.91,.074,9.932,1.145),
             (5.267,5.41,9.258,2.181),(6.05,8.534,8.291,3.139))
    def aim(t):
        p=flight(t)
        return p+V((.086,.114+.704*smooth(t,1.26,3.05),-.056+.508*smooth(t,1.6,3.38)))
    camera(eye,aim,number(34,29.3),7.7,focus=flight,roll=lambda t:.036*sin(t*1.287-.56))


def small_gesture(t,hold=False):
    return ac.wheel_at(t,raise_by=.096+.03*sin(t*1.15),near=-.009,phase=1.35)


def willow():
    light('dawn',sun=(7,8,5.67),power=1.21,fill=1.05)
    env.sea(grid=.263,shift=17.4)
    env.landing()
    env.near_side()
    env.petals(n=32)
    env.frond((-2.28,3.15,4.38),1.976,1.)
    section('70  等候  ·  On the bank')
    def pose(t):
        watch=smooth(t,1.1,2.65)
        down=smooth(t,4.03,5.85)
        return state(t,pitch=-.199+.168*watch+.476*down,yaw=.331-.818*watch+.473*down,
           roll=-.091*(1-down)+.037*sin(t*2.),turn=.163-.344*watch+.224*down,lean=.055+.072*down,
           hands=ac.grip(small_gesture(t)),height=.831+.019*ramp(t,1.5,2.,3.88,5.4))
    a=actor('girl',(.149,.912,PORT),1.245,pose,feeling=channel((0,.552),(2.15,.217),(4.38,-.24),(6,.18)),blink=[1.38,4.61])
    ac.reel(a,small_gesture,lambda t:.34*sin(t*1.7))
    eye=path((0,-2.614,4.713,2.982),(2.15,-.772,4.381,2.528),(4.9,.926,3.43,2.312),(6.04,1.481,3.062,2.2))
    camera(eye,line((.65,.665,PORT+.722),(.221,.941,PORT+.921)),number(45.,55.),3.56,
           focus=(.165,.989,PORT+1.005))


GIRL_TAPS=(.623,1.343,1.604,2.674,3.335,3.611)
HEAR=(.681,1.394,1.676)


def tapping(t,beats=GIRL_TAPS):
    return ac.wheel_at(t,.092+.011*ac.tap(t,beats),phase=1.35)


def beats_at(t,beats=GIRL_TAPS):
    return state(t,pitch=.387+.057*cos(t*3.1),lean=.093,yaw=-.046,
                 hands=ac.grip(tapping(t,beats),ac.tap(t,beats)),
                 elbows={-1:(-.5,-1.1,.077)})


def knock():
    light('dawn',sun=(7,8,5.67),power=1.19,fill=1.05)
    env.landing()
    env.street(-14,13,-8.68,PORT,-1,False,True)
    section('70  三声  ·  Call')
    a=actor('girl',(.149,.912,PORT),1.245,beats_at,feeling=.31,blink=[.43],step=1)
    ac.reel(a,tapping,lambda t:.068*sin(3*t)+.081*ac.tap(t,GIRL_TAPS))
    base=tr((.149,.912,PORT),1.245,ac.CHILD)
    eye=line(base@V((1.467,-.411,1.527)),base@V((1.124,-.559,1.283)))
    target=lambda t:base@V((.344,-.03-.061*pan(t),1.224))
    camera(eye,target,number(49.,45.),5.7,focus=lambda t:base@V((.371,-.089,1.186)),limit=14)

BOARD_Y=4.69
BERTH=V((-1.684,BOARD_Y,env.junk.at(BOARD_Y)))
GIRL_W=V((-.027,1.129,PORT))
PLEDGE=(1.071,1.769,2.054,3.486,4.199,4.489)


def mooring(t):
    return tr((4.794+.016*sin(1.46*t),3.976+.017*cos(t*1.57),.015*sin(2.09*t)),
              rf(.0022*cos(2.6*t),.003*sin(t*2.41),pi/2+.0034*sin(t)))


def memory():
    light('amber',sun=(-2.23,-.786,1.91),gain=1.167,fill=1.12,mirror=False)
    env.sea(grid=.285,shift=19.34)
    env.landing()
    env.street(-21,23,-8.046,PORT,-1,False,False)
    env.will(7.91,-1.865,PORT,1.11,1,-.514,leaves=.71)
    env.far_side(False,False,False)
    # An end-on view of the wharf, with a wooded bend behind the jetty.
    env.backwater()
    g=Mesh()
    for j in range(8):
        x=21.84+3.32*j
        g.box((x,-.024,PORT-.126),(3.346,3.121,.237),TEAK[j%6])
    for j in range(4):
        y=-5.2+6.73*j
        a=env.town.building(45.346-.32*y,y,-pi/2+.34,3.16,3.47,3,1+(j==2),j,0)
        a.location.z=.92
        env.tree((39.6-.32*y,y,1.),1.55+.253*cos(j),j)
    g.box((46,7.,-.394),(11,37,2.72),GROUND,(0,0,.34))
    g.out('河湾与埠头  ·  end of the jetty')
    env.tree((15.8,-2.489,PORT),1.46,2,True)
    env.extra((8.994,-.753,PORT),1.27,.96,2871,True)
    env.walker((17.7,.675,PORT),pi,.954,2872,.93,True)
    env.bazaar.parasol((10.39,-1.974,PORT),1.163,2.396,1)
    env.petals(region=(-3.64,2.21,-.1,3.),n=16,height=3.491)
    boat=env.freighter(mooring,rail=True)
    section('70  说好  ·  Before leaving')
    return boat


def father_knocks(t,beats,signalling=False):
    hit=ac.tap(t,beats)
    # The rail top and the knuckles share the same boat-local basis.
    palm=V((.385,-.212,1.9115-BERTH.z+.134*(1-hit)+.031))
    h={-1:hold(palm,Y),1:hold((.382,.236,1.851-BERTH.z),Y)}
    return state(t,height=.787-.025*hit,lean=.266+.082*hit,
       pitch=.265+.364*ramp(t,.213,.894,2.09,2.63)+.176*ramp(t,3.04,3.278,4.571,4.91),
       yaw=.174-.317*smooth(t,1.92,2.91)+.194*smooth(t,4.576,5.69),turn=-.07+.024*sin(3.24*t),
       hands=h,feet={-1:(.136,-.192,0.,0.),1:(-.126,.171,.006,0.)})


def promise():
    boat=memory()
    actor('pa',BERTH,pi,lambda t:father_knocks(t,PLEDGE),parent=boat,
         feeling=channel((0,.04),(2.08,.33),(3.,.98),(4.45,.59),(5.9,.928)),blink=[.63,4.749],step=2)
    def wheel(t):return ac.wheel_at(t,.035,.046)
    def child(t):
        return state(t,pitch=-.411+.684*ramp(t,.25,.82,2.122,2.66),yaw=-.261+.119*cos(1.85*t),lean=.074,
                     height=.825+.031*ramp(t,2.15,2.67,3.16,3.48),hands=ac.grip(wheel(t)))
    a=actor('girl',GIRL_W,pi/2,child,blink=[2.37],feeling=number(.29,.88))
    ac.reel(a,wheel)
    eye=path((0,-1.19,1.395,2.051),(2.37,-1.759,1.429,2.188),
             (4.3,-3.433,.864,2.175),(6.05,-4.16,.16,2.266))
    target=path((0,-.095,1.937,1.977),(2.13,-.02,1.911,2.018),(3.97,.03,1.82,2.283),(6.04,.069,1.739,2.176))
    camera(eye,target,number(45,40),5.68)


def sign():
    boat=memory()
    def girl_root(t):return tr(GIRL_W,pi/2,ac.CHILD)
    def dad_root(t):return mooring(t)@tr(BERTH,pi)
    def present(t):
        # The single length of silk comes across the gap, dwells while two
        # palms touch it, and then travels back with the smaller hand.
        p=path((0,-.159,2.002,2.218),(.649,-.164,1.847,2.303),(1.568,-.158,1.532,2.127),
               (2.43,-.158,1.532,2.127),(3.617,-.166,1.393,2.091),(5,-.127,1.387,2.003))(t)
        return tr(p,rz(.19+.25*sin(t*2.03))@rx(.087*sin(t*4.2)))
    def dad(t):
        lift=smooth(t,2.4,3.51)
        axis=mix(V((.99,.027,-.095)),V((.66,.134,.788)),lift).normalized()
        q=axis.to_track_quat('X','Z').to_matrix()
        p=dad_root(t).inverted()@(present(t)@V((.017,.002,.004)))
        p=p-q@V((.033,.039,-.021))
        p=mix(p,V((.568,-.219,1.502+.088*lift)),lift)
        a=p,'offer',axis*(1+smooth(t,2.318,2.766))
        return state(t,lean=.216+.274*ramp(t,.063,1.37,2.629,3.87),height=.81-.056*ramp(t,.25,1.52,2.519,3.711),
          yaw=-.19+.291*lift,pitch=.471-.929*lift,turn=.038-.103*lift,
          hands={-1:a,1:hold((.384,.24,.806),Y)},elbows={-1:(0,-.97,-.45)})
    def girl(t):
        act=smooth(t,.47,1.74)
        p=girl_root(t).inverted()@(present(t)@V((-.027,-.003,-.017)))
        p=mix(V((.163,.204,.997)),p,act)
        return state(t,lean=.051+.118*act,pitch=-.318+.477*ramp(t,.566,1.55,2.414,3.696)-.301*smooth(t,3.261,4.342),
              yaw=-.107+.209*act,turn=.093*act,roll=.084*sin(t*1.6),hands={1:ac.pinch(p,Z),-1:hand((.156,-.222,.79))})
    actor('pa',BERTH,pi,dad,parent=boat,feeling=.847,blink=[2.26],voice=lambda t:.664*ramp(t,.982,1.232,1.51,1.834)+.521*ramp(t,2.762,3.09,3.247,3.551),step=2)
    actor('girl',GIRL_W,pi/2,girl,feeling=.75,blink=[2.832],step=2)
    token=place('红绸  ·  promise',present)
    g=Mesh()
    pp.bow(g,ORIGIN)
    g.out('双环结',parent=token)
    def tails(t):
        g=Mesh()
        for s in (-1,1):
            pts=[];dirs=[]
            for u in points(0.,1.,27):
                pts.append(V((s*.047*u+.053*u*sin(6.71*u-4.89*t+s),s*.047*u+.093*u*sin(5.9*u-3.71*t),-.379*u)))
                dirs.append(V((.514+.245*sin(4*u-4*t),.909,.014)))
            pp.silk_strip(g,pts,dirs,.015)
        return g
    shape_sequence('绸带  ·  gift',token,every(2),tails)
    eye=path((0,-1.253,1.532,2.484),(1.929,-1.629,1.38,2.213),(3.163,-2.229,1.194,2.355),(5.08,-2.926,.591,2.134))
    target=path((0,-.16,1.927,2.174),(1.783,-.112,1.595,2.091),(2.49,-.101,1.612,2.102),
                (3.712,-.01,1.771,2.373),(5.026,.019,1.82,2.352))
    camera(eye,target,number(49.,39.),6.66)

# Last light. The child approaches from the far end of the same landing.
HEARD=(.689,1.398,1.677)
SPRINT=1.966
START=V((-14.63,.163,PORT))
FATHER_AT=V((.742,.19,PORT))
RUN_END=V((.383,.044,PORT))


def evening(*,back=True,front=False,full=False,dock=True,ship=False):
    light('dusk',sun=(-4.3,-6.59,4.56),power=1.024,gain=1.052,fill=1.138,fog=146.,start=5.3)
    if dock:env.landing()
    if back:env.near_side(wide=full,willow=True,footfall=True)
    if front:
        env.sea(grid=.184 if full else .28,shift=121.)
        env.far_side(full,full,boats=False)
        if full:env.backwater()
    if ship:env.freighter(mooring,lowered=True,rail=True,crew=False)
    section('77  夕阳下  ·  Together')


def winding_off(t):
    return .5*SPRINT*max(t-4.,0)**2


def close_wheel(t):
    m=ac.wheel_at(t,.054+.047*smooth(t,1.72,2.491),.057,.813)
    k=smooth(t,3.232,4.682)
    grip=m@V((0,.174,0))
    aim=travelling(t-5.)
    other=aim@V((0,.174,0))
    # The crank drops under its own weight as the right hand lets go.
    # Pivot around the same handle through the whole half-turn.
    r=m.to_3x3().to_quaternion().slerp((aim.to_3x3()@rx(-pi)).to_quaternion(),k).to_matrix()@rx(pi*k)
    return tr(mix(grip,other,k),r)@tr(-Y*.174)


def wind_up(t):
    fall=smooth(t,.681,1.471)
    return 5.42*(min(t,.74)+.33*ramp(t,.74,1.351,5.41,5.6))+.053*sin(t*5.337)*(1-fall)


def echo():
    evening(front=False,full=True)
    env.will(-16.62,-1.849,PORT,.984,4,2.466,.894)
    env.petals((-17.1,-12.91,-1.815,1.851),4.31,32,.312,1.207)
    env.frond((-15.49,2.85,4.035),1.981,.927)
    def base(t):return tr(START+X*winding_off(t),1.036*(1.-smooth(t,2.461,4.147)),ac.CHILD)
    def pause(t):
        look=smooth(t,.947,2.261)
        turn=smooth(t,2.474,4.143)
        run=smooth(t,4.,4.81)
        w=close_wheel(t)
        swap=smooth(t,3.242,4.66)
        hands={1:hold(w@V((0,.174,0)),w.to_3x3()@Y)}
        if t<4.999:
            p=mix(w@V((0,-.174,0)),V((.437,-.239,1.071)),smooth(t,3.049,3.694))
            hands[-1]=hold(p,Y)
        return ac.stepping(t,winding_off(t)/ac.CHILD,weight=run*.86+.247*ramp(t,2.356,3.063,3.572,4.14),
              pitch=.639-.777*look-.134*sin(turn*pi),yaw=-.067-.859*look+.991*turn+.032*cos(t*3.037),
              turn=-.268*look+.328*turn,reach=.088*(1.-look),hands=hands)
    a=actor('girl',START,1.036,pause,moveby=base,feeling=channel((0,-.902),(1.592,-.581),(3.152,.537),(4.933,1.0)),
            blink=[.53,1.769,3.662],voice=lambda t:.57*ramp(t,1.639,1.942,2.218,2.892),step=1)
    ac.reel(a,close_wheel,wind_up)
    def loose(t):
        p=base(t)@close_wheel(t)
        length=.39-.29*smooth(t,-.2,1.13)
        return [p@V((.075+.128*u*length*sin(u*5.041-3.743*t),.03*u*cos(6.37*u-4.617*t),
             -.012-u*length)) for u in points(0,1,23)]
    moving_cord('断头  ·  loose end',None,FRAMES,loose,.00213,pp.SILK,7)
    eye=path((0,.848,.842,1.077),(.781,1.023,1.029,.868),
             (1.979,1.481,1.124,.962),(3.798,1.67,.951,1.046),(5.083,2.571,1.319,.918))
    def aim(t):
        near=base(t)@close_wheel(t).translation
        face=base(t)@V((.056,-.064,1.453-.175*smooth(t,3.711,5.031)))
        return mix(near,face,smooth(t,.621,1.868))
    camera(lambda t:START+eye(t),aim,channel((0,55.21),(1.96,68.24),(3.512,79.3),(5.,55.)),4.54,limit=16)


def dash(s):
    return START+V((SPRINT*(.5+s),.046*sin(s*1.377),0.))


def travelling(t,weight=1.,metres=None):
    q=(t*SPRINT if metres==None else metres)*tau/(1.572*ac.CHILD)
    return tr((.238+.141*sin(q)*weight,.527+.044*cos(q)*weight,1.009+.063*weight+.068*weight*cos(q*2-.39)),
             rz(.227-.087*cos(q))@ry(.068+.079*cos(4.68*t))@rx(pi))


def runhome():
    evening(full=True,front=False)
    env.will(-16.62,-1.849,PORT,.984,4,2.466,.894)
    env.petals((-16.75,-2.97,-2.34,1.484),4.633,87,.344,3.392)
    def wheel(t):return travelling(t)
    def base(t):return tr(dash(t),.015*cos(t*1.377),ac.CHILD)
    def hurry(t):
        return ac.stepping(t,(t+.5)*SPRINT/ac.CHILD,pitch=-.093-.314*ramp(t,.913,1.964,2.646,4.013),
             yaw=.117+.381*ramp(t,1.23,1.98,2.66,3.784),hands={1:ac.grip(wheel(t))[1]})
    a=actor('girl',dash(0),.015,hurry,moveby=base,feeling=.986,blink=[1.728,3.736],
            voice=lambda t:.824*ramp(t,.57,.852,1.294,1.667),step=1)
    ac.reel(a,wheel,lambda t:.822+.193*sin(t*5.676))
    def eye(t):
        return dash(t)+path((0,2.618,2.052,.764),(1.471,.54,3.209,.554),
            (3.764,-1.61,3.93,.893),(5.1,-2.738,3.989,1.474))(t)
    def target(t):
        return dash(t)+V((.166+.411*smooth(t,1.572,4.846),0,.634+.046*pan(t)))
    def focus(t):return dash(t)+Z*.735
    camera(eye,target,number(36.92,45.24),4.73,focus=focus,roll=lambda t:-.022*cos(t*1.471))


# The last approach starts on the cut from the travelling shot. It stops
# momentarily when he raises the kite, then carries on through the embrace.
REUNION=6. if NAME=='embrace' else 0.
CONTACT=6.972
HOIST=pp.fork(1,.438,0,-.011)


def child_at(s):
    x=channel((0,dash(5.).x),(.762,-2.842),(1.53,-2.679),(3.51,-2.635),(4.718,-2.126),
           (5.592,-1.048),(6.543,.021),(CONTACT,RUN_END.x),(7.24,.367),(8.15,.376),(11.145,.366),(12.07,.328))(s)
    return V((x,.199-.171*smooth(s,3.12,CONTACT)-.048*collide(s)+.008*sin(3.667*s)*ramp(s,6.516,7.22,9.616,11.824),PORT))


def lean_in(s):
    return smooth(s,3.61,5.74)


def collide(s):
    return ramp(s,6.447,7.177,10.427,12.11)


def father_frame(s):
    return tr(FATHER_AT,pi)


def present_to_child(s):
    # Grip on the bamboo lower fork. The paper is brought to eye level,
    # then lifted over his shoulder as she rushes into his open arm.
    p=path((0,.222,-.327,.824),(.864,.476,-.11,1.049),(1.81,.542,-.317,1.189),
           (2.878,.557,-.375,1.138),(3.972,.333,-.464,1.138),
           (5.152,.057,-.598,.984),(6.197,-.003,-.574,1.022),
           (7.085,-.115,-.443,1.207),(8.441,-.097,-.402,1.241),
           (10.363,-.07,-.417,1.216),(12.117,.173,-.561,1.132))(s)
    yaw=channel((0,-2.226),(1.13,-1.256),(3.03,-1.058),(5.113,-.793),(7.169,-.312),(10.341,-.214),(12.12,-.799))(s)
    k=channel((0,-.59),(1.47,.033),(2.716,-.098),(4.511,.244),(6.519,.078),
            (7.291,-.034),(8.17,.138),(11.26,.226),(12.,.396))(s)
    return pp.flight(father_frame(s)@p,k+.047*sin(3.61*s),yaw,-.149+.092*cos(2.13*s))@tr(-HOIST)


def greeting(s):
    settle=lean_in(s)
    hug=collide(s)
    brace=ramp(s,3.23,4.564,4.978,5.823)
    rock=sin(3.187*s)*hug
    catch=smooth(s,5.033,7.083)
    pitch=.31-.188*settle+.327*hug+.044*rock
    y=.066-.16*settle+.438*hug
    k=father_frame(s).inverted()@present_to_child(s)
    right=hold(k@HOIST,k.to_3x3()@Y)
    left=path((0,.086,.259,.808),(.913,.384,.241,1.026),
              (1.864,.517,.147,1.176),(2.81,.52,.143,1.187),
              (3.83,.421,.353,1.134),(5.379,.48,.542,.917),
              (6.326,.503,.482,.898),(6.986,.541,.327,.799),
              (7.338,.46,.113,.803),(9.616,.451,.123,.789),(11.127,.464,.154,.863),
              (12.044,.51,.403,.912))(s)
    pat=sin(7.01*s)*ramp(s,7.421,8.091,8.864,9.567)
    left=mix(left,k@pp.wing(1,.313,.069,-.024),ramp(s,.63,1.613,2.879,3.876))
    left.y+=.123*hug
    left.x+=.091*hug+.014*pat
    left.z+=.038*pat
    # Let the nearer arm pass below her sleeve. Start this arc after
    # the cut from the approach and end with a pat between the blades.
    gather=smooth(s,6.011,6.528) if NAME=='embrace' else 0.
    lower=.89*gather+.55*ramp(s,6.691,6.901,7.074,7.286)
    left.z-=gather*(.178-.105*hug)
    left.x-=gather*.043*hug
    palm=ac.palm(left,(.892-.971*hug,-.217-.324*hug,-.27+.387*settle+.659*hug))
    feet={1:(-.14-.226*settle,.202,.054*settle,1.143*settle),-1:(.121+.134*brace+.129*settle,-.22,.08*brace,.113*brace)}
    return state(s,yaw=y,pitch=pitch,roll=.049+.128*hug,
             lean=.135+.129*settle+.322*brace+.076*catch+.037*rock,
             sway=.041*settle+.128*hug,turn=.16-.362*settle+.319*hug,
             height=.805-.334*settle-.026*catch+.023*rock,dx=-.031*settle+.008*rock,
             hands={1:palm,-1:right},feet=feet,
             elbows={1:(-.414+.64*hug,1.,-.249+.147*hug-lower),-1:(-.42,-1,-.21)})


def running_weight(s):
    return (1.-smooth(s,.0,1.014))+ramp(s,3.69,4.914,6.403,7.101)


def girl_frame(s):return tr(child_at(s),.074+.314*collide(s),ac.CHILD)


def last_wheel(s):
    d=child_at(s).x-dash(0.).x
    w=travelling(5+s,running_weight(s),d)
    hug=ramp(s,5.663,6.859,10.783,12.163)
    turn=rz(.221+.392*hug)@ry(-.23*hug)@rx(pi-.316*hug)
    p=mix(w.translation,V((.071,.571,.928)),hug)
    return tr(p,turn)


def run_into(s):
    w=running_weight(s)
    hug=collide(s)
    at=girl_frame(s)
    q=(child_at(s).x-dash(0.).x)/ac.CHILD
    reach=smooth(s,5.731,6.712)
    aim=path((5.66,.304,-.209,1.051),(6.503,.559,-.281,1.324),
             (6.981,.438,-.296,1.423),(7.68,.379,-.197,1.361),
             (9.472,.361,-.193,1.363),(10.806,.393,-.261,1.35),
             (12.071,.278,-.217,1.066))(s)
    r=ac.stepping(s,q,weight=w,phase=.18,turn=.121*hug,reach=.023+.124*hug,
             pitch=-.29+.187*w+.408*hug,yaw=.045+.358*hug,
             hands={1:ac.grip(last_wheel(s))[1]})
    swing=r['hands'][-1][0]
    palm=mix(swing,aim,reach)
    arc=smooth(s,6.004,6.694)
    if arc:
        from mathutils import Euler
        # Follow the rotated shoulder through the rocking motion. She
        # raises her free hand before he closes his arm, then lets go
        # above the cuff as they turn to look at the repaired wing.
        dad=greeting(s)
        shoulder=father_frame(s)@(V(dad['hips'])+Euler(dad['lean']).to_matrix()@V((.004,.183,.428)))
        # The shoulder rolls forward twice beneath her palm. Let the
        # contact travel a few millimetres around the cap of his sleeve.
        roll=channel((7.24,-.0047),(7.49,-.0046),(7.935,-.0007),
                     (8.288,-.0008),(8.69,.0014),(8.911,-.0009),
                     (9.219,-.0039),(9.62,-.003),(10.393,.0011),
                     (10.758,-.0017),(10.942,-.0033),(11.311,.0))(s)
        contact=V((.064,-.071,.076))
        rest=at.inverted()@(shoulder+contact+contact.normalized()*(roll-.00265))
        palm.z+=.246*ramp(s,6.004,6.396,6.488,6.901)
        palm=mix(palm,rest,ramp(s,6.634,7.276,10.873,12.035))
        palm.z+=.38*smooth(s,10.966,12.036)
        palm.y-=.082*smooth(s,11.176,12.063)
        palm.x-=.146*smooth(s,11.13,11.977)
        palm.y-=.056*smooth(s,11.246,11.956)
        palm.z-=.253*smooth(s,11.517,12.021)
    r['hands'][-1]=ac.palm(palm,(.84,-.16+.416*hug,.15+.134*reach-.62*arc+.221*smooth(s,11.13,11.88)))
    r['elbows']={-1:(-.174,-1,-.248+.837*arc-.629*smooth(s,11.212,12.02)),1:(-.32,1,-.64)}
    if hug:
        h=V(r['hips'])
        h.z+=.042*hug+.019*sin(3.187*s)*hug
        h.y-=.021*hug
        r['hips']=h
        r['nod']=(.044-.27*hug,.128*hug-.223*(1.-hug),.185+.532*hug)
        r['feet']={j:(u+.04*hug*j,y,z+.076*hug,.471*hug+a) for j,(u,y,z,a) in r['feet'].items()}
    return r


def ribbon_in_arm(s):
    g=Mesh()
    m=present_to_child(s)
    father=father_frame(s)
    h=collide(s)
    for j in (-1,1):
        a=m@pp.fork(j,.91,0,.009)
        p=[a]
        widths=[m.to_3x3()@X]
        for i in range(1,36):
            u=i/35.
            gust=sin(7.354*u-4.62*s+j*1.29)
            drift=cos(9.634*u-3.027*s-j*.9)
            v=V((.18*j+.274*gust,-.042+.127*drift,-1.))
            if j==1:
                # After the lift the silk swings over the shoulder and
                # falls on the far side. It keeps its length throughout.
                lay=V((-.271+.081*gust+.17*smooth(u,.49,.74),-.896+.801*smooth(u,.461,.823)-.106*drift,-.184-1.354*smooth(u,.27,.594)))
                v=mix(v,lay,h)
            d=v.normalized()
            p.append(p[-1]+d*(.749/35.))
            wide=V((1.,-.353+.357*drift,.213*gust))
            widths.append((wide-d*d.dot(wide)).normalized())
        pp.silk_strip(g,p,widths,.0189)
    return g


def family():
    off=REUNION
    evening(back=False,front=True,ship=True)
    env.petals((-4.,4.,-2.,2.761),4.421,42,.334,.422+off)
    env.backwater()
    env.will(-4.517,-2.644,PORT,.934,2,.814,.934)
    env.street(-20,20,-8.68,PORT,-1,False,True)
    env.bazaar.parasol((1.954,-5.94,PORT),1.221,2.648,2)
    env.tree((4.918,-4.63,PORT),1.13,3,True)
    section('78  相拥  ·  The embrace')
    def cues(times):return [s-off for s in times if off<s<off+D]
    dad=actor('pa',FATHER_AT,pi,lambda t:greeting(t+off),feeling=lambda t:.876+.114*cos(t*2.61),
          blink=cues([.847,3.323,5.735,7.106,7.437,10.684]),step=1,
          voice=lambda t:.705*ramp(t+off,.312,.569,.863,1.381)+.413*ramp(t+off,4.287,4.581,5.113,5.614))
    a=actor('girl',child_at(off),0,lambda t:run_into(t+off),moveby=lambda t:girl_frame(t+off),
         feeling=lambda t:.672+.283*smooth(t+off,2.,3.93),blink=cues([1.181,3.484,5.729,7.123,7.484,11.227]),
         voice=lambda t:.946*ramp(t+off,3.74,3.873,4.45,4.82)+.866*ramp(t+off,5.628,5.841,6.214,6.671),step=1)
    # A sustained eye close at contact. Re-open just before their heads
    # separate. Blink keys elsewhere are kept in the approach.
    if off>0:
        for i,person in enumerate((dad,a)):
            lids=next(o for o in person.children_recursive if 'lids' in o.name)
            lids.animation_data_clear()
            for t,u in ((0.,1.),(.804+.077*i,1.),(1.061+.077*i,.056),(3.691+.154*i,.065),(4.12+.146*i,1.),(6.,1.)):
                key(lids,round(FPS*t)+1,scale=(1.,1.,u),location=(0.,0.,.0038*(1-u)))
            linear(lids)
    ac.reel(a,lambda t:last_wheel(t+off))
    k=pp.kite('修好',stage='patch',bridle=True)
    follow(k,lambda t:present_to_child(t+off))
    shape_sequence('拂肩  ·  silk',None,FRAMES,lambda t:ribbon_in_arm(t+off))


def homecoming():
    family()
    eye=path((0,-1.095,-1.813,PORT+1.094),(1.633,-1.223,-1.731,PORT+1.16),
             (3.176,-1.775,-1.878,PORT+1.577),(4.654,-1.934,-2.971,PORT+1.426),
             (6.113,-.313,-3.791,PORT+1.075))
    target=path((0,.664,.13,PORT+1.233),(1.581,.364,.324,PORT+1.422),
          (2.912,.236,.145,PORT+1.328),(4.296,-.332,.063,PORT+.973),
          (5.31,-.554,.129,PORT+.869),(6.13,-.064,.071,PORT+.949))
    camera(eye,target,channel((0,44.),(1.973,45.4),(3.862,35.),(5.19,31.1),(6.08,39.)),5.81,limit=16)


def embrace():
    family()
    eye=path((0,.08,-2.777,PORT+1.097),(.976,.171,-2.379,PORT+.906),
             (2.451,.931,-1.586,PORT+1.002),(4.318,1.639,-1.082,PORT+1.168),
             (6.064,2.282,-1.391,PORT+1.312))
    target=path((0,.247,.125,PORT+.989),(.761,.541,.105,PORT+.977),
             (2.462,.561,.1,PORT+1.022),(4.07,.554,.106,PORT+1.011),
             (6.137,.522,.23,PORT+1.053))
    camera(eye,target,number(44.,58.81),4.441,limit=18)



def blue():
    evening(back=False)
    env.near_side(False,True,False)
    env.petals((-2.62,2.849,-2.,.66),3.771,23,.27)
    a0=V((-.293,.058,PORT))
    f0=V((.734,.154,PORT))
    m=tr(a0,.191,ac.CHILD)
    b=tr(f0,pi)
    def k(t):
        tilt=smooth(t,1.659,3.47)
        p=V((.454-.037*tilt,.114+.017*tilt,PORT+.866-.157*tilt+.012*cos(3.881*t)))
        return tr(p,rz(pi+.127-.129*tilt)@rx(.731-.139*tilt)@rz(.079*sin(2.219*t)))
    def brush(t):
        v=.281+.39*smooth(t,.312,1.854)
        return k(t)@pp.wing(1,pp.rip(v)+.007,v,.012)
    def child(t):
        raise_head=smooth(t,1.592,2.837)
        q=V((.812,-.356,-.163)).normalized()
        r=q.to_track_quat('X','Z').to_matrix()
        p=m.inverted()@brush(t)-r@V((.092,-.027,-.004))
        u=ramp(t,.032,.635,1.671,2.89)
        wrist=mix(V((.223,.239,.939)),p,u)
        return state(t,lean=.213-.161*raise_head,pitch=.241-.497*raise_head,yaw=-.185+.046*sin(t*2.684),
             turn=.036+.089*u,roll=-.067-.073*raise_head,
             hands={1:point(wrist,q),-1:ac.grip(wheel(t))[-1]},
             elbows={1:(-.126,.667,-1.624)})
    def wheel(t):return tr((.051,-.379,.776+.051*sin(t*2.891)),ry(-.413)@rx(2.916))
    def parent(t):
        r=b.inverted()@k(t)
        d=greeting(11.678)
        d['hands']={-1:hold(r@pp.wing(-1,.137,.314,-.034),r.to_3x3()@X),1:hold(r@pp.fork(1,.464,0,-.019),r.to_3x3()@Y)}
        d['lean']=(.076,.226,.006)
        d['nod']=(.121,.379+.173*sin(t*1.74)-.236*smooth(t,1.647,2.866),.146)
        return d
    body=pp.kite('青布',stage='patch')
    follow(body,k)
    pp.ribbons(body,'hang',length=.647,phase=.852,drift=.441,step=1)
    a=actor('girl',a0,.191,child,feeling=number(.39,.975),blink=[1.753],step=1)
    ac.reel(a,wheel)
    actor('pa',f0,pi,parent,feeling=.984,blink=[2.922],step=1)
    eye=path((0,.278,.601,PORT+1.357),(.921,.189,.628,PORT+1.301),
             (1.679,.224,.822,PORT+1.242),(2.899,.414,1.334,PORT+1.097),
             (4.05,.668,1.891,PORT+1.228))
    def target(t):
        close=brush(t)
        aim=a0+V((.057,.024,1.033))
        return mix(close,aim,smooth(t,1.56,3.015))+X*.237*smooth(t,2.725,4.183)
    def focus(t):
        child=a0+V((.092,.036,1.046))
        return mix(brush(t),child,smooth(t,1.535,2.453))
    camera(eye,target,number(58.39,52.139),7.81,focus=focus,limit=17)



# The final two shots pivot about the reel. A child's two hands hold the
# inner handles. The father's palms go around them and then open away.
BANK=V((-5.983,.259,PORT))
ANGLE=1.043
INFRONT=V((.308,-.109,0.))


def shared_spool(t):
    up=smooth(t,.616,3.371)
    rest=ramp(t,3.381,4.073,4.277,4.852)
    p=V((.321+.091*up,.017*cos(3.72*t),1.072+.249*up+.042*sin(3.117*t)-.079*rest))
    # She brings the axle up to meet his hands. Clear the broad upper
    # sleeves on both sides before she leans into the flying line.
    p.z+=.11*ramp(t,-.172,.742,1.545,2.411)
    return tr(p,rx(.082*cos(t*2.714))@ry(-.037-.151*up)@rz(-.029+.086*sin(t*3.141)))


def launch_home():
    from windward import contact,lead
    over=6. if NAME=='home' else 0.
    parent=tr(BANK,ANGLE)
    child=parent@tr(INFRONT,rz(-.118))
    child=child@tr(scale=ac.CHILD)
    def spool(t):return shared_spool(t+over)
    def mate(t):
        s=t+over
        tense=smooth(s,.521,2.188)
        look=ramp(s,2.916,3.513,4.138,5.161)
        return state(s,pitch=.071-.573*tense+.163*look+.057*sin(s*2.649),turn=.092*look,
                 yaw=-.157+.859*look+.17*cos(s*1.76),roll=-.081*tense,
                 lean=.072-.105*tense+(.062+.197*tense if NAME=='together' else 0.),height=.831+.018*tense,dx=-.008*tense,
                 hands=ac.grip(spool(t)),feet={-1:(.155,-.166,0.,0.),1:(-.109,.133,0.,0.)},
                 elbows={j:(-.215,j*.472,-1.) for j in (-1,1)} if NAME=='together' else None)
    def father(t):
        s=t+over
        reach=ramp(s,-.68,.536,3.114,5.279)
        look=ramp(s,2.27,2.942,3.924,4.673)
        m=parent.inverted()@child@spool(t)
        h={}
        for j in (-1,1):
            q=m@V((-.046,.206*j,.059))
            rest=V((.227,.336*j,.793+.034*sin(s*2.87+j*1.22)))
            if NAME=='together':
                from guide import overhand
                h[j]=overhand(j,m,rest,reach)
            else:
                lead=mix(rest,q,reach)
                lead.y+=.162*j*sin(pi*reach)
                h[j]=ac.palm(lead,V((.714,.004-.303*j,-.96+.641*reach)))
        guide=.808*reach*(1.-1.01*smooth(s,2.104,3.213)) if NAME=='together' else 0.
        behind=.307*reach+.09+.051*ramp(s,3.849,4.241,4.875,5.298)-.079*ramp(s,-.3,.01,.984,1.762) if NAME=='together' else 0.
        return state(s,pitch=.423-.856*smooth(s,.532,2.841)+.795*look,
              yaw=-.191-.372*look-.089*sin(2.041*s),lean=.074+.341*reach-behind,
              turn=-.187+.084*reach,height=.831-(.098 if NAME=='together' else .136)*reach,roll=.026-.128*look,
              hands=h,feet={-1:(-.122,-.251,0,0),1:(.213,.198,.0,0)},
              elbows={1:(-.264,1.,-.281+guide),-1:(-.311,-1,-.241+guide)})
    a=actor('girl',child.translation,ANGLE-.118,mate,feeling=.989,blink=[.843,3.135,5.42],step=1 if NAME=='together' else 2)
    actor('pa',BANK,ANGLE,father,feeling=.931,blink=[.632,2.58,5.23],step=1 if NAME=='together' else 2)
    ac.reel(a,spool,lambda t:2.67*(t+over)+9.66*smooth(t+over,.358,3.704)+.172*sin(4.268*(t+over)))
    def tip(t):return last_flight(t+over-6.)@pp.BRIDLE
    lead(lambda t:contact(child@spool(t),tip(t),t+over),tip,lambda t:.091+.027*sin(2.16*(t+over)),r=.00328)
    return parent,child


def last_flight(t):
    p=path((-6.12,-.983,7.547,3.001),(-4.879,.124,8.914,3.538),
           (-3.472,1.617,9.479,5.716),(-2.321,2.174,9.31,5.867),
           (-1.136,3.849,9.247,6.621),(0.,5.351,9.624,7.231),
           (1.429,7.134,10.369,7.863),(2.683,7.653,11.733,8.112),
           (3.852,8.426,12.139,8.193),(5.1,9.584,11.431,9.777),(6.246,10.636,10.884,10.391))(t)
    return pp.flight(p,-.136+.286*sin(t*2.389)+.148*sin(3.77*t),-.733+.216*cos(t*1.882),.401+.133*sin(t*3.271))


def together():
    evening(full=True,front=True)
    upstream()
    env.petals((-8.811,-4.174,-1.365,1.73),4.194,41,.311,1.622)
    root,child=launch_home()
    def eye(t):
        return root@path((0,1.162,-.583,1.014),(1.326,1.393,-.744,.964),
             (2.584,1.725,-1.038,.975),(4.315,1.698,-1.748,1.023),(6.1,1.229,-2.771,.878))(t)
    def aim(t):
        near=child@shared_spool(t).translation
        far=root@V((.261,-.037,1.179))
        return mix(near,far,smooth(t,1.069,3.433))+Z*.047*smooth(t,4.15,5.867)
    camera(eye,aim,number(52.4,45.2),5.178,limit=16)


def upstream():
    section('79  上游  ·  Amber roofs on the bend')
    g=Mesh()
    g.box((-65.,14.,-.291),(37,68,2.631),env.GRAIN,(0,0,-.243))
    g.out('远岸  ·  clay')
    for i in range(9):
        y=i*6.813-11.71
        x=-52.+.228*(y-15)
        h=env.town.building(x,y,pi/2-.232,3.272,3.22,3,1+(i%3==1),i+1,0)
        h.location.z=.984
        env.tree((x+3.743,y-1.311,1.),1.243+.163*sin(i*4.63),i)
    env.will(-41.88,-1.871,PORT,1.31,3,2.901,.75)
    env.ferry(-32.,12.138,1.418,1,.927)


def home():
    from windward import rig
    light('dusk',sun=(15.62,4.123,3.217),power=1.141,fill=1.104,gain=1.073,fog=133.,start=8.016)
    env.sea(grid=.172,shift=127.34)
    env.landing()
    env.near_side()
    env.far_side(True,True,False)
    env.backwater()
    env.ferry(3.,21.438,1.15,1,.727)
    env.ferry(29.,10.437,1.38,-1,1.08)
    env.freighter(mooring,lowered=True,rail=True,crew=False)
    launch_home()
    section('80  双飞  ·  Swallows at dusk')
    rig(last_flight,.043,'patch',drift=.852,phase=.926)
    wing=path((-.57,.189,5.474,5.981),(0,2.314,8.88,6.294),
              (.816,6.183,10.813,6.984),(1.694,8.292,12.83,8.596),
              (2.561,10.611,13.593,8.967),(3.848,14.749,15.297,8.441),
              (5.064,21.217,15.516,10.372),(6.272,27.939,14.804,12.211))
    env.swallow(wing,0,1.22)
    env.swallow(lambda t:wing(t-.468)+V((.472,1.448+.324*sin(3.41*t),.47+.257*cos(3.721*t))),1,1.19)
    eye=path((0,3.005,7.311,6.216),(1.341,3.669,8.229,7.273),
             (2.779,3.773,9.087,8.19),(4.383,2.481,10.36,8.937),
             (6.16,-.357,10.667,9.196))
    def aim(t):
        a=last_flight(t).translation
        far=V((23.61,16.26,8.266))
        return mix(a,far,.034+.601*smooth(t,.651,6.572))
    def focus(t):
        return mix(last_flight(t).translation,V((19.37,14.261,6.924)),smooth(t,3.116,6.224))
    camera(eye,aim,channel((0,50.),(2.511,44.),(6.,34.833)),7.661,focus=focus,roll=number(-.044,.002))

