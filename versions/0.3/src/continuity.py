"""Keep the child and snagged kite in any longer views of the bridge.
Frustum checks sample the native camera curve at every film exposure.
"""
import sys,json,hashlib,time,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lens import *
from story import FILM
from bridgeviews import RAIL,SIDE,TOTEM,HOOK,pinned,lamp,foothold
import players as ac, papery as pp
from direction import X,Y,Z
from kinetic import moving_cord

MASTER=ROOT/'scenes/Continuity.blend'
MAP=ROOT/'review/continuity.json'


def visibility():
    bounds={'girl':(RAIL+Z*.759,.883),'kite':(HOOK+V((.37,0,-.337)),1.211),
            'strings':(HOOK+V((-.041,0,-1.11)),1.472)}
    shots={}
    for slug,(a,b) in CUTS.items():
        scan={}
        for f in range(a,b+1):
            u=(f-a)/(b-a)
            p,target,lens,_=motion(slug,seconds(f),.77*u+.23*smooth(u))
            ray=target-p
            inverse=ray.to_track_quat('-Z','Y').inverted().to_matrix()
            for name,(q,r) in bounds.items():
                x,y,z=inverse@(q-p)
                # Signed distance to the four sides of the camera pyramid.
                if -z+r<0 or abs(x)+18*z/lens>r*sqrt(1+(18/lens)**2) or abs(y)+9*z/lens>r*sqrt(1+(9/lens)**2):
                    continue
                scan.setdefault(name,[]).append(f)
        if scan:
            shots[slug]={tag:[min(idx),max(idx)] for tag,idx in scan.items()}
    return shots


def stage():
    assert Path(bpy.data.filepath).name=='Crossing.blend' and S.frame_end==LAST
    bpy.context.preferences.filepaths.save_version=0
    lamp()
    section('64  留燕   ·   Above the crowd')
    bird=pp.kite(bridle=True)
    from direction import follow
    follow(bird,pinned,samples(1,LAST,2))
    pp.ribbons(bird,drift=1.009,step=5)
    def line(t):
        p=pinned(t)@pp.BRIDLE
        return [p+V((-.347*u+.121*u*sin(6.*u-t*4.541),.064+.322*u*cos(t*2.746-u*7.),-1.589*u))
                for u in points(0,1,23)]
    moving_cord('断丝  ·  bridle',None,samples(1,LAST,5),line,.0024,pp.TWINE,6)
    section('65  桥边小满   ·   Between two taller figures')
    def reel(t):
        return ac.wheel_at(t,.105+.054*sin(.746*t)+.049*ramp(t,47.,47.84,50.1,50.731),-.041)
    def pose(t):
        flag=ramp(t,16.786,17.45,19.29,19.917)
        tap=ac.tap(t,[48.181,48.902,49.183])
        wave=V((.225,-.252+.116*sin((t-17)*9.313),1.698+.024*sin(t*6.273)))
        lift=ramp(t,47.161,47.651,50.67,51.184)
        hands=ac.grip(reel(t))
        start=hands[-1][0]
        p=mix(start,wave,flag)+Z*(lift*(.289-.102*tap))
        hands[-1]=ac.palm(p,mix(V((.884,.287,-.317)),V((.169,.182,.783)),flag))
        arrive=smooth(t,39,51)
        return ac.state(t,height=.766+.007*flag,lean=.135+.108*arrive,
                yaw=.129*sin(t*1.26)-.518*ramp(t,19.,27.,46.,52.)+.864*smooth(t,50.4,58.082),
                pitch=.116-.382*ramp(t,18.84,23.4,34.,38.)+.467*arrive+.078*sin(t*.917),
                hands=hands,feet=foothold(RAIL,SIDE))
    child=ac.actor('girl',RAIL,SIDE,pose,step=4)
    ac.reel(child,reel)
    S.frame_set(1)
    S['story']=True
    S['note']='五分钟版远景，含桥上的小满、红尾燕和灯架。'
    targets=visibility()
    with open(bpy.data.filepath,'rb') as f:parent=hashlib.file_digest(f,'sha256').hexdigest()
    work=ROOT/'work/stage-continuity.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(work),compress=True)
    with work.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    work.replace(MASTER)
    record=dict(objects=len(S.objects),original=parent,file=MASTER.name,sha256=sha,visible=targets)
    MAP.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print('COVERAGE',record,flush=True)


def render(args):
    import rushes
    rushes.CANS=ROOT/'work/feature-negative'
    rushes.META=ROOT/'review/feature-takes'
    meta=json.loads(MAP.read_text())
    assert rushes.sha(MASTER)==meta['sha256']
    jobs={key:CUTS[key] for key in (args or meta['visible'])}
    rushes.generate(S,jobs,rushes.PRODUCTION,meta['sha256'])


if __name__=='__main__':
    mode,*args=sys.argv[sys.argv.index('--')+1:]
    if mode=='scan':print(visibility())
    if mode=='bake':stage()
    if mode=='render':render(args)

