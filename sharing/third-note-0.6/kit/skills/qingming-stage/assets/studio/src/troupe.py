"""The five recurring actors. Direction, contact and dialogue are evaluated
on the same clock, then baked into native, script-free Blender keyframes.
"""
from direction import *
from paint import *
from players import human, hand, point, hold, state, stepping
from third import C, L, W, K, F, START, NEW, ROLES, ADDED
from speech_motion import control, speech
from articulation import rig, geometry
import redfish
import figure

UNIT = NEW[NAME]
BEGIN = START[NAME]
CAST = {}
ACTS = []
CLOTH = texture(mat('海青 · 阿梨','32716f',.74),freq=31,contrast=.12,bump=.0006)
COAT = texture(mat('绯 · 小七','bb5039',.74),freq=35,contrast=.18,bump=.0006)
PLUM = texture(mat('藕荷 · 茶婶','975763',.82),freq=34,contrast=.12,bump=.0006)
COSTUME = {
    L:(.886,CLOTH,'double',0,'walk',redfish.RED),
    C:(1.,DYE[5],'scarf',0,'street',None),
    W:(.956,PLUM,'bun',0,'robe',DYE[1]),
    K:(.717,COAT,'hair',0,'street',DYE[1]),
    F:(1.018,DYE[0],'cap',1,'robe',DYE[7]),
}
def floorpoint(p):
    return V(p)+Z*H

def interpolate(keys,t):
    return curve(keys,t) if keys else (0.,)
def betweenposes(keys,t):
    return V(curve(keys,t))

def elbow(s,x,y,z):
    return hand((x,y*s,z))

def motion(t,start,finish,span):
    # Cubic ease in/out with a constant speed centre section.
    u=clamp((t-start)/(finish-start))
    a=.22
    return span*(.5*u*u/a if u<a else 1-a-.5*(1-u)**2/a if u>1-a else u-.5*a)/(1-a)
def orient(direction):
    return direction.normalized().to_track_quat('Z','Y').to_matrix()

class Actor:
    def __init__(self,idx,x,y,angle,eyes,*,travel=None,gestures=None,drum=False,coil=False,lift=None,scale=None):
        self.idx=idx
        self.scale=scale or COSTUME[idx][0]
        self.travel=travel or (lambda t:(x,y,angle,0.,0.,False))
        self.eyes=eyes
        self.gestures=gestures
        self.has_drum=drum
        self.lift=lift
        self.coil=coil
        self.lines=speech(idx,BEGIN,UNIT.count)
        self.whistles=[v/24 for v in UNIT.whistles] if idx in (F,C) and (idx==F)==(NAME=='again') else []
        self.name=ROLES[idx][0]
        self.driven=None
        self.stick=None
        CAST[idx]=self

    @lru_cache(None)
    def matrix(self,t):
        x,y,yaw,*_=self.travel(t)
        return tr((x,y,H),yaw,self.scale)

    @lru_cache(None)
    def gaze(self,t):
        # yaw, down, roll, smile, lifted brows, forward lean, shoulders
        return curve(self.eyes,t)

    @lru_cache(None)
    def expression(self,t):
        op,purse,spread,momentum,_=control(self.lines,BEGIN+t)
        whistle=max([0.]+[ramp(t,x-.249,x-.04,x+.47,x+.732) for x in self.whistles])
        if whistle:
            op=mix(op,.232,whistle)
            purse=mix(purse,1,whistle)
            spread*=1-whistle
        return op,purse,spread,momentum,whistle

    def root_pose(self,t):
        x,y,angle,distance,walk,run=self.travel(t)
        yaw,pitch,roll,smile,brow,lean,twist=self.gaze(t)
        energy=self.expression(t)[3]
        ph=self.idx*.771
        if walk or distance:
            a=stepping(t,distance/self.scale,running=run,weight=walk,phase=.27,pitch=0)
        else:
            a=state(t,phase=ph)
        dx,dy,z=a['hips']
        a['hips']=(dx+.027*lean,dy+.017*sin(1.58*t+ph),z-.044*lean+.004*sin(2.53*t+ph))
        a['lean']=(a['lean'][0]+.022*sin(1.33*t+ph),a['lean'][1]+lean+.011*energy,
                   a['lean'][2]+twist+.013*cos(2.33*t+ph))
        a['nod']=(roll+.012*sin(1.72*t+ph)+.012*energy,
                   pitch+.012*cos(2.32*t+ph)+.027*sin(6.41*t+ph)*energy,
                   yaw+.017*sin(2.83*t+ph))
        for d in (-1,1):
            if d not in a['hands']:
                a['hands'][d]=elbow(d,.106+.023*sin(t*1.7+ph+d),.262+.01*sin(t*2.1+ph),.764+.025*sin(t*2.4+d))
        return a

    @lru_cache(None)
    def props(self,t):
        # The same transform drives the held object and palm. Contact is
        # analytic at every beat; the stick sweeps an arc, it never teleports.
        lift,turn,reach=curve(self.lift,t)
        body=self.root_pose(t)
        dz=body['hips'][2]-.837
        dy=body['hips'][1]
        hit=max([0.]+[ramp(t,x/FPS-.164,x/FPS,x/FPS+.003,x/FPS+.177) for x in UNIT.beats])
        settle=sum(.013*sin((t-x/FPS)*43)*exp(-13*max(0,t-x/FPS)) for x in UNIT.beats if x/FPS<=t)
        # Constant world dimensions on both actors.
        scale=self.scale
        normal=rz(turn+.031*sin(t*2.87))@ry(.104+.09*lift+settle)@rx(-.05+.037*sin(t*1.97))
        centre=V((.342+reach+.059*lift,.093+dy,.935+dz+.263*lift+.021*sin(t*2.553)))+normal@Z*(redfish.HANDLE/scale)
        drum=tr(centre,normal,1./scale)
        strike=drum@V((-redfish.DEPTH-redfish.TIP,-.027,.017))
        start=V((.266+reach,-.255+dy,1.02+dz+.247*lift+.039*sin(3.23*t+.82)))
        if NAME=="ant":start.z-=.173*(1-smooth(t,1.55,2.78))
        else:start.z-=.163*clamp(lift+.25)
        # Clear the rim even with the drum turned toward the street.
        tangent=V((.069,.955,-.21)).normalized()
        if NAME!='ant':
            tangent=(normal@V((.277,.94,-.148))).normalized()
        impact=strike-tangent*(.218/scale)
        weight=clamp(lift+.27)
        palm=mix(start,impact,.32*weight+.68*hit)
        theta=1.21-.316*weight-.894*hit+.056*cos(3.11*t)*(1-hit)
        axis=rx(theta)@tangent
        if NAME=='ant':
            # Hold clear of the drum in the silent first attempt.
            palm-=normal@Y*(.022*trace(t,6.41,6.96,7.49,8.029))
        else:
            # Start with a raised wrist. Turn the forearm in the last
            # six inches of the sweep, keeping the felt behind the rim.
            axis=mix(rx(theta)@V((.022,.979,-.202)),axis,hit).normalized()
            bx=normal@X
            tip_local=drum.inverted()@(palm+axis*(.218/scale))
            radial=(tip_local.y**2+tip_local.z**2)**.5
            clearance=redfish.DEPTH+redfish.TIP+.038*(1-hit)
            intrusion=max(0.,tip_local.x+clearance)*(1-smooth(radial,.15,.227))
            palm-=bx*(intrusion/scale)
        rod=tr(palm+axis*(.218/scale),orient(axis),1./scale)
        return drum,rod

    @lru_cache(None)
    def pose(self,t):
        a=self.root_pose(t)
        h=a['hands']
        if self.coil:
            x,y,z,tilt=curve(self.coil,t)
            h[-1]=hold((x,y,z+.017*sin(2.63*t)+a['hips'][2]-.833),ry(tilt)@X)
        if self.has_drum:
            drum,rod=self.props(t)
            h[1]=hold(drum@(-Z*redfish.HANDLE),drum.to_3x3()@Z)
            h[-1]=hold(rod@(-Z*.218),rod.to_3x3()@Z)
        if self.gestures:self.gestures(self,t,a)
        return a

    def bake(self):
        section('60  主角 · '+self.name)
        idx=self.idx
        sc,dye,hat,beard,role,trim=COSTUME[idx]
        dense=set(every(3))
        for beat in UNIT.beats:
            dense.update(range(max(1,beat-5),min(END,beat+7)+1))
        if NAME=='sale' and idx in (L,K):dense.update(range(211,END+1,2))
        if NAME in ('lane','answer','other') and idx==C:dense.update(every(2))
        self.frames=sorted(dense)
        root=self.root=human(idx,name=self.name,dye=dye,hat=hat,beard=beard,role=role,trim=trim,
                             scale=self.scale,pose=self.pose,frames=self.frames,emotion=1)
        follow(root,self.matrix)
        head=self.head=next(h for h in root.children if h.name.startswith('面 ·'))
        if idx==K:head.scale=(1.115,)*3
        if idx==L:
            head.scale=(1.037,)*3
            redfish.flowers(head)
        if self.coil:
            def coil(t):
                x,y,z,tilt=curve(self.coil,t)
                d=self.pose(t)['hands'][-1][0]
                return tr(d,ry(tilt)@rx(.049*sin(t*2.93)+.106*self.travel(t)[4]*sin(t*7.7)))
            follow(redfish.cord_bundle().out('麻绳 · 五匝',parent=root),coil)
        if self.has_drum:
            self.drum=redfish.drum().out('鱼纹鼓 · 鼓面与执柄',parent=root)
            self.stick=redfish.stick().out('小槌 · 红绒',parent=root)
            follow(self.drum,lambda t:self.props(t)[0])
            follow(self.stick,lambda t:self.props(t)[1])
            self.drum.scale=self.stick.scale=(1/self.scale,)*3
        self.face()

    def face(self):
        jaw,brows,eyes=rig(self.head,self.idx)
        marks=[]
        lips=[]
        for f in FRAMES:
            t=seconds(f)
            op,purse,wide,energy,whistle=self.expression(t)
            yaw,pitch,roll,smile,attention,*_=self.gaze(t)
            ey,ep,*_=self.gaze(t+.091)
            smile=smile*(1.-whistle)
            key(jaw,f,value=op)
            key(brows,f,value=clamp(attention+energy*.183))
            key(eyes[0],f,value=clamp(.462*yaw+1.764*(ey-yaw),-1.,1.))
            key(eyes[1],f,value=clamp(-pitch+1.83*(pitch-ep),-1.,1.))
            lips.append((op,purse,wide,smile))
            marks.append([f,*(round(float(x),5) for x in [op,purse,wide,smile,yaw,pitch,energy,whistle])])
        linear(self.head.data.shape_keys)
        linear(eyes[0].id_data)
        obj=shape_sequence('对白 · '+self.name,self.head,FRAMES,lambda t:geometry(self.idx,*lips[round(t*FPS)]))
        obj['person_id']=self.idx
        obj['lines']=' / '.join(b.line.words for b in self.lines)
        ACTS.append(dict(person=self.idx,name=self.name,beats=[b.line.key for b in self.lines],frames=marks,
                         limits=figure.STATS[self.root.name]))

def direct():
    for actor in CAST.values():
        actor.bake()
    return ACTS

def grip(p,axis):
    return V(p),'loose',V(axis)
def gesture(t,keys,axis=(1,0,0)):
    return grip(curve(keys,t),axis)
def trace(t,a,b,c,d):
    return ramp(t,a,b,c,d)
def lift(*keys):
    return keys

def look(*keys):
    # The optional sixth and seventh entries are lean and twist.
    return [(*row,*([0.]*(8-len(row)))) for row in keys]

def pathwalk(x,y,start,end,span,angle,face=None,run=False):
    def at(t):
        d=motion(t,start,end,span)
        u=smooth(t,start-.34,start+.23)
        theta=angle if face is None else mix(face,angle,u)
        k=ramp(t,start,start+.23,end-.32,end)
        return x+cos(angle)*d,y+sin(angle)*d,theta,d,k,run
    return at
