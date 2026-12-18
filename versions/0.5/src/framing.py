"""Camera inserts for the dialogue. Original shots continue at their own
unmodified times around inserts. All keyframes edit native cameras.
"""
from form import *
from story import FILM
from kinetic import root_matrix
from math import floor
from collections import defaultdict

def ship(eye,aim,mm,t):
    m=root_matrix(t-110.)
    return m@V(eye),m@V(aim),mm
def insert(name,t):
    if name=='train' and t<11.875:
        x=16.174-.851*t
        return (x-3.23, .184-.286*(t-9), H+1.412+.043*(t-9)),(x-.748,3.623,H+1.083),36.9-1.416*(t-9)
    if name=='hamlet' and t<22.167:
        q=t-20
        return (-9.932-.412*q,4.193+.067*q,H+1.671),(-12.667+.138*q,6.269,H+1.172),36.6+1.593*q
    if name=='sedan' and 34.958<t<37.755:
        u=t-32
        k=.237*ramp(u,1.764,3.419,4.926,6.939)
        x=7.817-.889*(6.+u-k)-1.386
        return (x-2.713+.217*(t-35),-2.167,H+1.574+.039*(t-35)),(x+.193,.413,H+1.318),56.14
    if name=='plank' and t>=67.125:
        k=t-67.125
        return (-.817-.152*k,2.233+.127*k,H+1.741),(.111,-1.922+.887*k,H+.948+.121*k),49.78-5.179*k
    if name=='stack' and t<72.:
        k=t-70
        return (1.396-.287*k,-.731+.276*k,H+1.493+.121*k),(1.919,1.962,H+1.537),41.17+.567*k
    if name=='tally' and 76.624<t<79.625:
        k=t-76.625
        return (3.368-.313*k,-2.478-.786*k,H+1.719),(0.,1.284-1.05*k,H+1.134-.082*k),48.9
    if name=='tables' and t>=83.625:
        u=t-83.625
        return (-6.806+.045*u,1.181-.244*u,H+1.612+.041*u),(-7.911+.089*u,4.466,H+1.22+.045*u),45.61-1.861*u
    if name=='rigging' and t>=94.75:
        a=t-92.
        parent=Matrix.Translation(V((4.633+.029*sin(a),-3.781+.083*cos(a*.771),.029*sin(a*1.729))))@Euler(
            (.006*cos(a),.011*sin(a*1.72),pi/2+.046+.009*cos(a*.87))).to_matrix().to_4x4()
        anchor=parent@Matrix.Translation(V((-.216,5.664,3.411*.245*1.13)))@Matrix.Rotation(pi+.747,4,'Z')
        u=t-94.75
        return anchor@V((2.794,.514+.396*u,1.709+.056*u)),anchor@V((.416,.039,1.22+.006*u)),38.66+1.154*u
    if name=='pull' and t<108.04165:
        x=-20.047-1.142*(t-110.)-4.817
        u=t-103.
        return (x-1.841+.153*u,-2.786-.257*u,H+1.541+.072*u),(x+.203+.135*u,.954,H+.892),44.39-1.87*u
    if name=='look':
        k=t-129
        return V((-2.133+.418*k,-7.376-.109*k,7.632+.081*k)),V((.432-.128*k,-4.102,7.761-.004*k)),48.8+.72*k
    if name=='bow' and t<135.5:
        k=t-133
        return ship((-2.461-.476*k,9.489-.258*k,3.471-.179*k),
            (.129,6.593,2.736-.101*k),52.3-3.738*k,t)
    if name=='haul':
        k=t-145
        if t<147.125:
            return ship((2.58-.139*k,.164+.114*k,3.803-.089*k),
                (-.126+.056*k,2.889,3.474+.012*k),51.8-.53*k,t)
        u=t-147.125
        return ship((-2.117-.429*u,.112+.019*u,3.878-.109*u),
             (.244-.077*u,2.744,3.439+.047*u),52.5-2.36*u,t)
    if name=='out' and t>=163.125:
        k=t-163.125
        return ship((-2.683-.146*k,4.614-.101*k,3.874+.164*k),
           (.016,6.58,2.789+.042*k),54.95+1.72*k,t)
    if name=='relief':
        k=t-167
        x=1.314-.165*k-1.271*smooth(k,1.469,2.817)
        return V((2.248-.696*k,7.272+.17*k,7.461+.145*k)),V((x,4.079,7.812-.008*k)),47.6+.393*k
    if name=='barrow' and 186.792<=t<188.709:
        u=t-186.792
        x=.893+.913*(t-186)
        return (x+1.116-.126*u,-2.311-.124*u,H+1.192+.049*u),(x+.606,.382,H+1.062+.041*u),39.187+.487*u
    if name=='barrow' and 189.4165<=t:
        u=t-189.4165
        x=10.45674-.82028*(t-186.)
        return (x-2.776+.019*u,-2.696-.517*u,H+1.313+.096*u),(x-.273,-1.056,H+1.099+.023*u),41.426-4.451*u
    if name=='canopy':
        a=t-208
        if a<2.04:
            return (-9.851+.187*a,2.576+.149*a,H+1.713+.036*a),(-9.663+.046*a,6.594,H+1.051),35.5-.733*a
        if a<3.379:
            return (-10.56+.152*(a-2.),4.32+.127*(a-2.),H+1.294+.047*(a-2.)),(-10.859,6.52,H+1.124),45.09
        u=a-3.38
        return (-9.985+.411*u,4.967+.143*u,H+1.428-.061*u),(-10.623+.057*u,6.522,H+1.131),35.71-2.96*u
    if name=='footbridge':
        k=t-232
        if k<1.505:
            return (.317-.384*k,-16.369+.145*k,H+1.762+.159*k),(-.726+.231*k,-13.458,H+1.281),43.13-4.648*k
        if k<3.294:
            u=k-1.505
            return (-.071+.822*u,-16.387-.098*u,H+1.457+.176*u),(1.691-.226*u,-13.421,H+1.262-.095*u),42.91-2.781*u
        u=k-3.294
        return (-.622+.184*u,-12.692-.183*u,H+2.384+.309*u),(.287,-15.596-.074*u,.12),37.21-1.784*u
    if name=='outside':
        a=t-245
        if a<2.481:
            x=2.791+.761*(8+a)
            return (x+2.887-.501*a,.407-.053*a,H+1.427+.065*a),(x-.152,1.559,H+1.211),34.167-2.263*a
        if a<4.63:
            u=a-2.481
            x=20.311-.917*(8+a)
            return (x-2.093+.419*u,-.225-.028*u,H+1.441+.047*u),(x+.11,-1.393,H+1.193),32.171-2.16*u
    if name=='counter':
        k=t-264
        if k<1.417:
            return (-8.219+.25*k,4.273-.241*k,H+1.544),(-5.461-.146*k,4.918,H+1.284),41.20+.548*k
        if k<2.833:
            u=k-1.417
            return (-7.167+.675*u,3.489-.275*u,H+1.526),(-6.031+.039*u,5.096-.04*u,H+1.338-.082*u),38.1+3.931*u
        u=k-2.833
        level=smooth(u,1.31,2.62)
        return (-7.878-.137*u,4.156-.042*u,H+1.586+.027*u),(-5.808,4.917,H+1.279-.029*level),37.769+.959*u
    if name=='stalls':
        k=t-275
        if k<1.84:
            return (-26.563-.227*k,.481+.208*k,H+1.461+.111*k),(-27.961+.163*k,3.014,H+1.322),36.17+.192*k
        if k<3.98:
            u=k-1.84
            return (-25.589-.141*u,2.029-.073*u,H+1.574+.067*u),(-27.951,1.636-.107*u,H+1.238),35.26-4.114*u
        u=k-3.98
        return (-26.183-.73*u,-.425-.021*u,H+1.911-.152*u),(-28.233-.294*u,2.06+.335*u,H+1.11),24.49+1.871*u
    if name=='well':
        u=t-281
        if u<2.33:
            return (-36.113-.142*u,2.729-.198*u,H+1.619+.149*u),(-38.962,3.64,H+1.274),43.49-3.994*u
        if u<4.07:
            k=u-2.33
            return (-37.681+.078*k,2.718+.017*k,H+1.547+.136*k),(-35.631,4.429,H+1.209-.132*k),41.228-4.13*k
    if name=='pail':
        u=t-286
        if u<2.145:
            return (-36.413+.117*u,2.843-.593*u,H+1.69+.287*u),(-37.257+.522*u,6.148-.411*u,H+1.189-.082*u),40.146-4.681*u
        if u>=3.803:
            k=u-3.803
            return (-37.429-.273*k,2.916+.147*k,H+1.296+.214*k),(-35.588,4.269,H+1.222+.044*k),41.88+.918*k
    return None

def set_lenses(scene,names):
    changes=defaultdict(int)
    for name in names:
        s=FILM[name]
        scene.frame_set(s.origin)
        cam=scene.camera
        d=cam.data
        prev=None
        for f in range(s.origin,s.origin+s.count):
            t=s.start+(f-s.origin)/FPS
            view=insert(name,t)
            if view is None:continue
            eye,aim,mm,*focus=view
            eye,aim=V(eye),V(aim)
            ray=aim-eye
            r=ray.to_track_quat('-Z','Y').to_euler()
            if prev is not None:r.make_compatible(prev)
            if cam.rotation_mode=='QUATERNION':
                key(cam,f,location=eye,rotation_quaternion=r.to_quaternion())
            else:key(cam,f,location=eye,rotation_euler=r)
            key(d,f,lens=mm)
            key(d.dof,f,focus_distance=ray.length if not focus else focus[0])
            prev=r
            changes[name]+=1
        if changes[name]:
            linear(cam)
            linear(d)
    scene.frame_set(1)
    return changes
