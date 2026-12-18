"""Which photograms change in the dialogue cut, and how to re-create them."""
import json,hashlib
from pathlib import Path
from production import ROOT,REVIEW,WORK,OUTPUT,sha,demand,token
from story import FILM,FPS,WIDTH,HEIGHT
PARENT=ROOT.parent/'0.4'
PARENT_MASTER=PARENT/'output/Qingming.mov'
PARENT_PRINT=PARENT/'output/Qingming.mp4'
ROLL=WORK/'retakes'
REPORTS=REVIEW/'retakes'
STAGE=WORK/'stage'
# Oars and every unaltered shot are preserved packet-for-packet from V4.
# Every recast scene has the same time span as the one it replaces.
BOAT='look bow coil haul out relief'.split()
BANK='train hamlet sedan plank stack tally tables rigging cable pull'.split()
LANES='barrow canopy footbridge outside counter stalls well pail'.split()
CHANGED=BANK+BOAT+LANES
REBUILT=['hamlet','sedan','plank','stack','tally','tables','cable',*LANES]
FRESH={'bow':[2.5],'out':[1.125],'haul':[2.125]}
TRACKS={'mp4':'h264','mov':'prores'}
MIX=OUTPUT/'Qingming.wav'
def report(s):return REPORTS/(s.slug+'.json')
def media(s,ext):return ROLL/(s.slug+'.'+ext)
def recipe(s):
    files=['instant.py','metal/Frame.mm','metal/River.metal','rushes.py','unit_roll.py','take_print.py','dailies.py','deliver.py']
    return dict(scene=sha(s.path),slug=s.slug,first=s.origin,count=s.count,size=[WIDTH,HEIGHT],
        source={k:sha(ROOT/'src'/k) for k in files},extra=FRESH.get(s.slug,[]))
def complete(s):
    if not report(s).is_file():return False
    info=json.loads(report(s).read_text())
    if info['recipe']!=recipe(s):return False
    return all(media(s,k).exists() and sha(media(s,k))==info['formats'][k]['sha256'] for k in TRACKS)
