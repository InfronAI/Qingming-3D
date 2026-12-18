"""Read the animated meshes from the actual saved Blender scenes.
Report clearance, shared grips and the small coin's first bounce.
There is no dependence on the analytic hand pose functions.
"""
import sys,json,math
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from production import WORK,REVIEW,demand,save,sha
from third import NEW,L,C,K,FPS

def read(slug):
    path=NEW[slug].path
    report=json.loads((REVIEW/'acting'/(slug+'.json')).read_text())
    demand(sha(path)==report['sha256'],slug)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    sc=bpy.context.scene
    return sc,bpy.context.evaluated_depsgraph_get(),report['sha256']

def find(sc,idx,tag):
    return next(o for o in sc.objects if o.type=='MESH' and o.name.startswith(tag) and o.parent and o.parent.get('person')==idx)

def skin(mesh):
    ids={i for i,m in enumerate(mesh.data.materials) if m.name.startswith('Clay ')}
    return sorted({u for face in mesh.data.polygons if face.material_index in ids for u in face.vertices})

def points(mesh,graph,which=None,inverse=None):
    evaluated=mesh.evaluated_get(graph)
    coords=np.empty((len(evaluated.data.vertices),3),'f')
    evaluated.data.vertices.foreach_get('co',coords.reshape(-1))
    if which is not None:coords=coords[which]
    m=evaluated.matrix_world
    if inverse is not None:m=inverse@m
    M=np.asarray(m)
    return coords@M[:3,:3].T+M[:3,3]

def measure_sale():
    sc,graph,digest=read('sale')
    prop=[sc.objects[k] for k in ('易手 · 小竹槌','易手 · 鱼纹鼓')]
    hands=[find(sc,idx,'臂与手') for idx in [L,K]]
    fingers=[skin(m) for m in hands]
    coin=sc.objects['一文 · 方孔钱']
    desk=sc.objects['小案 · 榆木']
    panel=points(desk,graph)
    top=float(np.max(panel[:,2]))
    toss=[]
    for i in range(248,270):
        sc.frame_set(i+1)
        verts=points(coin,graph)
        pos=coin.matrix_world.translation
        z=pos.z-top
        demand(panel[:,0].min() < pos.x < panel[:,0].max() and panel[:,1].min() < pos.y < panel[:,1].max(),i)
        toss.append([i,round(z*1000,4),round(float(verts[:,2].min()-top)*1000,4)])
    gravity=np.diff(np.array(toss)[:6,1],2)*FPS**2/1000
    print('COIN',toss,'vertical acceleration',gravity,flush=True)
    rows=[]
    # Measure radial distance to the active portion of each handle.
    # The girl's hand is farther down the mallet and higher on the drum.
    for i in range(456,576):
        sc.frame_set(i+1)
        entry=[i]
        for j,obj in enumerate(prop):
            inv=obj.matrix_world.inverted()
            for n,hand in enumerate(hands):
                vertices=points(hand,graph,fingers[n],inv)
                low,high=(((.166,.284),(.069,.157)),((.154,.260),(.23,.35)))[j][n]
                z=-vertices[:,2]
                off=np.maximum(0,np.maximum(low-z,z-high))
                dist=np.sqrt(np.sum(vertices[:,:2]**2,axis=1)+off**2)
                entry.append(round(float(dist.min())*1000,3))
        rows.append(entry)
    metrics=[]
    for j,thing in enumerate(['beater','drum']):
        t=np.array(rows)[:,1+j*2:3+j*2]
        nearest=np.min(t,axis=1)
        shared=np.where(np.max(t,axis=1)<15.)[0]+456
        info=dict(object=thing,closest_at_worst_mm=float(np.max(nearest)),shared=shared.tolist(),
                  first=t[0].tolist(),last=t[-1].tolist())
        print('HANDOVER',info,flush=True)
        metrics.append(info)
    return dict(scene=digest,fall=toss,gravity=gravity.tolist(),
         fall_fields=['frame_0','centre_above_table_mm','bottom_above_table_mm'],
         holds=metrics,axis_distances_mm=rows,columns=['frame_0','girl_beater','child_beater','girl_drum','child_drum'])

def shoulder():
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    sc,graph,digest=read('answer')
    arm=find(sc,C,'臂与手')
    jacket=find(sc,L,'交领与系带')
    sleeve=find(sc,L,'臂与手')
    hand=skin(arm)
    rows=[]
    for i in range(357,406):
        sc.frame_set(i+1)
        # The two meshes jog with the receiving actor. Measure against
        # the evaluated jacket and upper sleeve at this same exposure.
        positions=points(arm,graph,hand)
        nearest=[]
        for obj in (jacket,sleeve):
            mesh=obj.evaluated_get(graph).data
            tree=BVHTree.FromPolygons(points(obj,graph).tolist(),[list(f.vertices) for f in mesh.polygons])
            closest=.75
            for key in positions:
                hit=tree.find_nearest(Vector(key),closest)
                if hit[0] is not None:closest=min(closest,hit[3])
            nearest.append(round(closest*1000,3))
        rows.append([i,*nearest])
    print('SHOULDER',[(i,min(x,y)) for i,x,y in rows[::2]],flush=True)
    return dict(scene=digest,fields=['frame_0','jacket_mm','sleeve_mm'],samples=rows)

if __name__=='__main__':
    a=measure_sale()
    b=shoulder()
    demand(max(abs(g+9.81) for g in a['gravity'])<.01,'Before bounce')
    fall={i:d for i,z,d in a['fall']}
    demand(min(fall.values())>=-.1 and fall[254]<.4 and fall[256]>30 and fall[258]<.4,'Contact with counter')
    for prop in a['holds']:
        demand(prop['closest_at_worst_mm']<15 and len(prop['shared'])>=3,prop)
        demand(prop['first'][0]<15<prop['first'][1] and prop['last'][1]<15<prop['last'][0],prop)
    demand(max(a['holds'][0]['shared'])<min(a['holds'][1]['shared']),'Handover order')
    mix=json.loads((REVIEW/'sound.json').read_text())
    answer=next(s for s in mix['scenes'] if s['scene']=='answer')
    pats=[round(t*FPS) for t,d,k,g in answer['actions'] if k=='轻拍肩膀']
    demand(len(pats)==2,'Shoulder cues')
    gaps={i:min(u,v) for i,u,v in b['samples']}
    demand(all(gaps[i]<1 for i in pats) and max(gaps[i] for i in range(*pats))>20,'Shoulder movement')
    b['sound_frames']=pats
    save(REVIEW/'interaction.json',dict(sale=a,answer=b))
