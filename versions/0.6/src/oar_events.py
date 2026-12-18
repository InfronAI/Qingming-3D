"""Cross-reference the flagged exposures with the old and new native angles."""
import sys,bpy,json
from pathlib import Path
from math import degrees,pi
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oar_check import rotation,OARS,BLADE,stroke
from plan import ROOT,seconds
data=json.loads((ROOT/'review/sweeps-before.json').read_text())
rows=[]
rods=sorted([o for o in bpy.context.scene.objects if o.name.startswith("船橹 ")],key=lambda o:o.name)
for i,old in enumerate(data):
    r=rods[i]
    for f in old['tip_over_5cm']:
        a=rotation(r,f-1);q=rotation(r,f)
        turn=a.rotation_difference(q).angle
        axis=q@Vector((0,0,1));prior=a@Vector((0,0,1))
        gap=(axis-stroke(seconds(f),*OARS[i])[1]).length*BLADE
        row=dict(frame=f,second=seconds(f),sweep=i+1,between_degrees=degrees(min(turn,2*pi-turn)),
                 shaft_degrees=degrees(axis.angle(prior)),error_m=gap)
        if 241<=f<=336:print(row)
        rows.append(row)
report=ROOT/'review'/('angles-'+sys.argv[-1]+'.json')
report.write_text(json.dumps(rows,indent=2)+'\n')

