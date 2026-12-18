"""Six new points of view in the native 70-second bridge performance.
The cameras see the same knots, faces, boat and actual moving cloth.
"""
from direction import *
import players as ac
from players import actor,state,hand,hold,point,pinch
import papery as pp
from paint import *
import town
import deck as hands_on_deck
from kinetic import root_matrix
from windward import loose_line
from foreshore import HEAR
from plan import hull_pose

RIVER_TIME=float(S.get("offset",0.))
RAIL=V((6.324,-3.689,deck(6.324)+.001))
SIDE=-pi/2-.054
TOTEM=V((9.067,4.39,deck(9.067)-.135))
HOOK=TOTEM+V((-1.105,.487,3.543))
CATCH_POINT=pp.wing(1,.795,.413,.001)


def lamp():
    section('63  彩灯  ·  Lamp at the bridgehead')
    g=Mesh()
    p=HOOK
    # An iron bird-shaped bracket, red silk lantern, brass leaf and hook.
    cap=TOTEM+Z*4.127
    tip=p+V((-.036,-.164,.504))
    g.beam(cap,tip,.074,HEART,.087)
    g.cord([cap-Z*.47,cap+V((-.143,.036,-.388)),mix(cap,tip,.68)-Z*.081,mix(cap,tip,.877)],.022,IRON,10)
    g.cord([cap+Z*.326,mix(cap,tip,.726),tip],.0123,HEMP,8)
    for v in (0,.17,.294,.859,1.):
        b=mix(cap,tip,v)
        g.hoop(b,cap-tip,.061,.0097,BRONZE,12,8)
    for z in (4.13,4.161,4.189):
        g.hoop(TOTEM+Z*z,Z,.106,.0137,LINE,20)
    g.ball(tip,(.067,.058,.061),BRASS,12,6)
    handle=p+V((-.138,-.184,.021))
    g.cord([tip,tip+V((-.032,0,-.117)),handle+Z*.07,handle],.018,IRON,10)
    chain=[handle+V((-.087,0,.103)),handle,handle+V((.127,.148,-.026)),
          p-Z*.012,p+V((.037,.019,.023)),p+V((.031,.021,.098))]
    g.cord(chain,.012,BRONZE,9)
    g.ball(chain[-1],(.018,.016,.018),BRASS)
    g.cord([handle,handle+V((-.152,-.061,-.281))],.014,LINE)
    town.lamp(g,handle+V((-.152,-.061,-.281)),.57)
    g.out('灯架  ·  bronze hook',bevel=0.)
    return HOOK


def pinned(t):
    k=.47*sin(3.816*t)+.197*sin(6.761*t+.36)
    yaw=pi-.154+.217*cos(t*2.681)
    return pp.flight(HOOK,-.222+.367*k,yaw,-.161+.134*sin(4.735*t))@tr(-CATCH_POINT)


def caught():
    lamp()
    def snag(t):
        u=1.-smooth(t,0,2.089)
        jerk=sin((t-2.09)*9.31)*ramp(t,2.09,2.217,2.483,4.867)
        p=HOOK+V((3.678*u+.54*sin(u*pi),1.115*u+.4*sin(1.651*pi*u),1.541*u+.16*sin(2*pi*u)))
        m=pinned(t).to_3x3()@rz(1.19*u+.326*jerk)@rx(.63*u+.167*jerk)
        return tr(p,m)@tr(-CATCH_POINT)
    a=pp.kite(bridle=True)
    follow(a,snag)
    pp.ribbons(a,drift=1.4)
    loose_line(snag,1.681,1.14)
    def eye(t):
        return snag(t).translation+path((0,.988,4.716,.994),(2.046,.752,3.449,.272),
                (3.011,.346,2.697,.134),(5.09,-.741,1.411,.39))(t)
    def aim(t):
        return mix(snag(t).translation,snag(t)@CATCH_POINT,.126+.673*smooth(t,2.115,4.832))
    camera(eye,aim,number(42.,54.),5.78,roll=number(-.114,.067))


TEAR=2.501
def fall_from_hook(t):
    q=max(0,t-TEAR)
    frame=pinned(min(t,TEAR))
    if not q:return frame
    # A low, forward glide. The paper first dips under the bracket then
    # fills and carries downstream, steeper on the side with the torn wing.
    shift=path((0,0,0,0),(.361,.044,.596,-.207),(.926,-.844,1.938,-.879),
       (1.635,-2.563,3.417,-1.839),(2.5,-4.92,5.921,-2.368),
       (3.746,-7.141,10.233,-2.981))(q)
    r=rz(-1.387*smooth(q,.251,2.981))@frame.to_3x3()@rz(-1.076*smooth(q,.04,1.69)+.331*sin(q*5.141))@rx(.816*sin(q*1.641))
    return tr(frame.translation+shift,r)


def loose():
    lamp()
    section('64  裂帛  ·  Left behind')
    # Beginning with a two-piece skin keeps every feather, shaft and fibre
    # in the same place at the precise frame of the tear.
    g=Mesh()
    pp.wing_part(g,1,'torn',piece=True)
    g.cord([pp.wing(1,u,.86,-.005) for u in points(.712,1,32)],.0042,PALE,9)
    g.cord([pp.wing(1,u,.41,-.006) for u in points(.756,.89,14)],.0027,BAMBOO,9)
    shard=g.out('半翅  ·  remnant')
    def snag(t):
        m=pinned(t)
        u=smooth(t,TEAR,TEAR+.21)
        w=ramp(t,.418,1.317,2.253,TEAR)
        r=m.to_3x3()@ry(.52*u*sin(t*14.16))@rx(.373*u*cos(8.16*t)+.14*w*sin(11.53*t))
        return tr(HOOK,r)@tr(-CATCH_POINT)
    follow(shard,snag)
    a=pp.kite(stage='torn',bridle=True)
    follow(a,fall_from_hook)
    pp.ribbons(a,phase=2.139,drift=1.528)
    loose_line(fall_from_hook,1.872,3.317)
    def seam(t):
        g=Mesh()
        for i in range(18):
            v=(i+.417)/18
            p=pp.wing(1,pp.rip(v),v,.001)
            b=fall_from_hook(t)@p
            q=snag(t)@p
            u=smooth(t,2.291+.211*v,2.434+.174*v)
            # Fibre ends separate over six frames starting at the hem.
            c=mix(b,q,(1-u)*.999)+V((.002,.011,.003))*u
            g.cord([b,mix(b,c,.521)+V((.004,.005,.006)),c],.00191,pp.SILK,6)
        return g
    shape_sequence('纸筋  ·  tearing fibres',None,FRAMES,seam)
    def eye(t):
        p=fall_from_hook(t).translation
        return p+path((0,-.568,1.172,.352),(1.641,-.464,1.621,.214),(2.317,-.814,2.433,.586),
            (3.06,.673,3.301,1.278),(4.026,2.247,1.831,2.54),(5.046,3.613,.113,3.523))(t)
    def aim(t):return mix(fall_from_hook(t).translation,HOOK,.974*(1-smooth(t,1.669,2.95)))
    camera(eye,aim,number(61.,32.4),5.12,roll=lambda t:.082*sin(t*2.056))


def foothold(origin,angle):
    f={}
    for s in (-1,1):
        p=V((-.036*s,.141*s,0))
        q=tr(origin,angle,ac.CHILD)@p
        f[s]=(p.x,p.y,(deck(q.x)-origin.z)/ac.CHILD,atan(-slope(q.x)*cos(angle)),atan(-slope(q.x)*sin(angle)))
    return f


def wheel(t,high=0.,side=.0):
    return ac.wheel_at(t,.104+high,-.064,phase=1.33)@tr((0,side,0))


def find():
    # The embroidered buns come between two taller figures on the uphill
    # side of the bridge. Then the angle opens onto the white head cloth.
    def approach(t):return .898*(1.-smooth(t,0,1.441))
    def position(t):return RAIL+Y*approach(t)
    def base(t):return tr(position(t),SIDE,ac.CHILD)
    def girl(t):
        u=smooth(t,.758,2.309)
        h=ac.grip(wheel(t))
        d=ac.stepping(t,-approach(t)/ac.CHILD,running=False,weight=1-smooth(t,.744,1.42),
             yaw=.683-.758*u,pitch=-.566+.746*u,turn=.189*(1-u),hands=h)
        d['hips']=(0,0,.767+.015*sin(4.47*t))
        for s in (-1,1):
            x,y,z,pitch=d['feet'][s]
            q=base(t)@V((x,y,0))
            d['feet'][s]=(x,y,z+(deck(q.x)-q.z)/ac.CHILD,pitch,atan(slope(q.x)))
        return d
    a=actor('girl',position(0),SIDE,girl,moveby=base,blink=[1.82,4.682],feeling=number(-.6,.951),step=2)
    ac.reel(a,wheel)
    # Crane over her left shoulder. The focal plane travels out to the barge.
    def view(t):
        return position(t)+path((0,.218,.874,1.575),(2.1,.374,.97,1.44),
            (3.712,.329,.283,1.611),(6.11,.079,-.986,1.645))(t)
    def ray(t):
        p=position(t)
        tip=root_matrix(t)@V((-.61,3.,3.46))
        child=p+V((-.021,-.097,1.026))
        d=mix((child-view(t)).normalized(),(tip-view(t)).normalized(),smooth(t,1.572,4.057))
        return view(t)+d
    def focus(t):
        near=position(t)+Z*1.06
        far=root_matrix(t)@V((0,2.7,2.2))
        return mix(near,far,smooth(t,2.,3.927))
    camera(view,ray,channel((0,44.),(1.82,46.),(3.442,47.),(6.,227.)),4.246,focus=focus)


def call():
    def wave(t):
        w=ramp(t,.0,.477,2.181,3.009)
        lift=smooth(t,2.223,3.678)
        l=V((.209,-.223+.13*sin(9.313*t)*w,1.03+.692*w+.025*sin(t*6.373)))
        h={-1:ac.palm(l,(.146,.284*sin(t*9.313),.612*w-.131)),1:ac.grip(spool(t))[1]}
        return state(t,pitch=.131-.483*lift,yaw=-.088-.482*lift,roll=.051*sin(4.21*t),
               height=.774+.019*w,lean=.087+.081*w,sway=.026*sin(t*7.14),turn=-.084-.146*lift,
               hands=h,feet=foothold(RAIL,SIDE))
    def spool(t):return wheel(t,.076,.131)
    a=actor('girl',RAIL,SIDE,wave,blink=[.29,2.422],feeling=channel((0,.853),(1.8,.923),(3,-.376),(4,-.801)),
          voice=lambda t:.989*ramp(t,.35,.571,.866,1.126)+.836*ramp(t,1.167,1.375,1.986,2.216),step=1)
    ac.reel(a,spool)
    eye=path((0,6.933,-7.129,5.951),(1.977,6.53,-6.23,6.229),(4.066,5.971,-5.312,6.445))
    camera(eye,line(RAIL+Z*.946,RAIL+Z*1.019),number(48.87,58.3),4.029,focus=RAIL+Z*1.016,limit=16)


def listen():
    beats=(1.181,1.902,2.183)
    def spool(t):return ac.wheel_at(t,.139+.018*ac.tap(t,beats),.038,1.19)
    def act(t):
        bow=ramp(t,.3,1.112,2.139,2.934)
        return state(t,pitch=.241+.181*bow-.28*smooth(t,2.386,3.722),lean=.123-.077*bow,
             yaw=-.343+.292*bow+.816*smooth(t,2.102,3.96),height=.769+.015*bow,
             hands=ac.grip(spool(t),ac.tap(t,beats)),feet=foothold(RAIL,SIDE),
             elbows={-1:(-.5,-1.1,.077)})
    a=actor('girl',RAIL,SIDE,act,blink=[.463,2.272],step=1,feeling=number(-.972,-.371))
    ac.reel(a,spool,lambda t:.047*sin(t*3.825))
    eye=path((0,5.491,-5.631,7.27),(1.292,5.896,-5.107,6.699),
             (2.471,6.184,-5.159,6.613),(4.023,6.863,-5.291,6.317))
    target=path((0,6.26,-3.869,6.117),(1.327,6.256,-3.917,6.1),
                (2.211,6.248,-3.916,6.111),(4.01,6.393,-3.797,6.226))
    camera(eye,target,number(47.,56.4),4.77,limit=16)


def purchase():
    # Reuse the foredeck performance itself. The hands in this new shot
    # still hit the moving rope on their original frame clock.
    def source(t):return RIVER_TIME+t
    def eye(t):
        p=path((0,-1.386,2.074,2.411),(1.729,-1.916,1.744,2.487),
               (4.071,-2.734,1.168,2.61))(t)
        return root_matrix(source(t))@p
    def aim(t):
        p,a,b,w=hands_on_deck.haul_points(source(t),-1)
        d=mix(.5*(a+b),p+V((0,-.135,1.267)),smooth(t,.727,3.170))
        return root_matrix(source(t))@d
    camera(eye,aim,number(53.7,48.),4.59,limit=16)

