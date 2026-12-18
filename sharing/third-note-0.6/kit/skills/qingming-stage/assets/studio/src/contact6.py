"""Replay the *baked* camera and rig transforms, rather than the directions.
Reports contact errors in millimetres. Projects each speaking mouth into the
cut for editorial checks. No mesh/object from a production file is changed.
"""
from pathlib import Path
import sys, math, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy, mathutils
from third import SCENES,NEW,START,ADDED,ROLES,FPS,C,L,W,F,K
from production import demand, sha, save, REVIEW
V=mathutils.Vector

def measure(s):
    bpy.ops.wm.open_mainfile(filepath=str(s.path),load_ui=False)
    sc=bpy.context.scene
    record=json.loads((REVIEW/'acting'/(s.slug+'.json')).read_text())
    demand(sha(s.path)==record['sha256'],s.path)
    def prop(*terms):
        options=[o for o in sc.objects if o.type=='MESH' and o.name.startswith(terms)]
        assert len(options)<=1,[o.name for o in options]
        return options[0] if options else None
    drum=prop('鱼纹鼓 · 鼓面','易手 · 鱼纹鼓')
    rod=prop('小槌 · 红绒','易手 · 小竹槌')
    heads={o.parent.get('person'):o for o in sc.objects if o.parent and o.parent.get('person') in ROLES and o.name.startswith('面 ·')}
    cast={a['person']:a['frames'] for a in record['actors']}
    demand(set(heads)==set(cast),(list(heads),list(cast)))
    lines=[l for l in ADDED if START[s.slug]<=l.at<START[s.slug]+s.seconds]
    cues={l.key:[] for l in lines}
    ranges={}
    for l in lines:
        rec=json.loads((s.path.parents[1]/'assets/actors/marks'/(l.key+'.json')).read_text())
        a=(rec['first_sample']/48000.-START[s.slug])*FPS
        ranges[l.key]=(a,a+rec['seconds']*FPS)
    cam=sc.camera
    active=[]
    distances=[]
    contact=[]
    facial=[]
    picture=[]
    for i in range(s.count):
        sc.frame_set(i+1)
        cp=cam.matrix_world.inverted()
        def screen(p):
            x,y,z=cp@p
            if z>=-.01:return [-50.,-50.]
            scale=cam.data.lens/(-36*z)
            return [round(.5+x*scale,5),round(.5+y*2*scale,5)]
        def on_screen(x,y):
            return .014<x<.986 and .014<y<.986
        poses=[]
        for person,head in heads.items():
            mouth=head.matrix_world@V((.116,0,-.061))
            centre=head.matrix_world.translation
            m=screen(mouth)
            width=(screen(centre+cam.matrix_world.to_3x3()@V((.2,0,0)))[0]-screen(centre)[0])*2160
            dot=(cam.location-centre).normalized().dot((head.matrix_world.to_3x3()@V((1,0,0))).normalized())
            if on_screen(*m):poses.append([person,*m,round(width,1),round(dot,3)])
            for l in lines:
                if l.actor==person and ranges[l.key][0]<=i<=ranges[l.key][1] and cast[person][i][7]>.037:
                    cues[l.key].append([i,*m,round(width,1),round(dot,4)])
            if i in s.whistles and person==(F if s.slug=='again' else C):
                facial.append(dict(i=i,person=person,purse=cast[person][i][8],mouth=m,visible=on_screen(*m)))
        picture.append(poses)
        if rod and drum:
            tip=rod.matrix_world.translation
            hit=drum.matrix_world.inverted()@tip
            side=math.hypot(hit.y,hit.z)
            edge=side-.117
            dx=abs(hit.x)-.045
            gap=math.hypot(max(0.,dx),max(0.,edge))+min(0.,max(dx,edge))-.019
            stick=drum.matrix_world.inverted()@rod.matrix_world
            least=gap
            for n in range(2,30):
                p=stick@V((0,0,-n*.01))
                ex=abs(p.x)-.045
                ey=math.hypot(p.y,p.z)-.117
                least=min(least,math.hypot(max(0.,ex),max(0.,ey))+min(0.,max(ex,ey))-(.007 if n<15 else .014))
            if i in s.beats:
                pos=screen(tip)
                contact.append(dict(i=i,mm=round(gap*1000,3),radius=round(side,4),tip=pos,in_frame=on_screen(*pos)))
            clearance=min(((h.matrix_world.inverted()@tip).length*.996,k) for k,h in heads.items())
            distances.append([i,round(gap*1000,3),round(least*1000,3),round(clearance[0]*1000,2),clearance[1]])
    coverage={}
    for cue,rows in cues.items():
        # Some replies deliberately begin on the listener.
        seen=[r for r in rows if on_screen(r[1],r[2]) and r[3]>39 and r[4]>-.09]
        coverage[cue]=[len(seen),len(rows)]
    info=dict(scene=s.slug,sha256=record['sha256'],frames=len(picture),beats=contact,whistles=facial,
        camera=picture,fields=['actor','mouth_x','mouth_y','face_width_px','facing_camera'],
        distances=distances,distance_fields=['frame_0','felt_to_skin_mm','nearest_mm','felt_to_head_centre_local_mm','near_person'],
        audible_face=coverage)
    print(s.slug,'beats',[(c['i'],c['mm'],c['in_frame']) for c in contact],
        'whistle',[(c['i'],c['visible']) for c in facial],'worst',min(distances,key=lambda r:r[2]) if distances else '',
        'head',min(distances,key=lambda r:r[3]) if distances else '',coverage,flush=True)
    save(REVIEW/'blocking'/(s.slug+'.json'),info)

if __name__=='__main__':
    for slug in sys.argv[sys.argv.index('--')+1:] or NEW:measure(NEW[slug])
