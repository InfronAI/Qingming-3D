"""清明上河图 · cut list. Frame 1 is at t=0. Every edit covers a half-open
interval. The reference coordinate of each scene is an observed motif on
S01, measured from the top left. It is not an assertion about old street
names, short-term events outside the painting or the identity of a sitter.
"""
from dataclasses import dataclass
from plan import ROOT, EDL, CUTS as RIVER, FPS, WIDTH, HEIGHT

CROSSING = {e[0]: tuple(e) for e in EDL}
FIELDS=[
 ("brook",9,"野水疏林","野水上一座小桥。隔着疏林，一行驮畜沿田埂走来。",36530,945,2460,"Across a little bridge and bare branches, a pack train comes into view."),
 ("train",6,"五驴上路","五头驴一头跟一头，赶脚人跟在队尾。",36482,801,1030,"Five donkeys in file. A drover follows close behind."),
 ("hoof",5,"驮筐","蹄子踏过土路，驮筐里的货物随步子轻轻颠动。",36356,779,590,"Hooves on earth. The loaded panniers sway with each step."),
 ("hamlet",6,"茅檐深处","土路穿过茅屋和篱墙。树干一遮，驴队隐入村后。",34210,722,2320,"The track passes low eaves and fences. The train slips behind the trees."),
 ("copse",6,"截柳","老柳抽出密密的细枝，树后有行人经过。",32264,884,1810,"Fine shoots fan out from old willows. Travellers pass behind them."),
 ("sedan",7,"轿前轿后","小轿上插着枝条，两个轿夫一前一后抬着走。",30910,480,974,"Sprigs ride atop a curtained litter, borne between two men."),
 ("retinue",6,"随行","挑担的跟上轿子，骑驴的人还在后头。",30956,340,1240,"Bearers follow the litter. A rider trails behind."),
 ("byway",7,"村路出柳","树下又一队人牵着牲口迎面而来。路从屋角拐向河岸。",30263,1360,1840,"A string of animals comes the other way. The track bends to the river."),
]
QUAYS=[
 ("inlet",7,"水口","岸边的柳枝让开，临河的棚子和几艘篷船露了出来。",27850,973,2440,"The willows part to reveal moored boats and open stalls."),
 ("rope",5,"系舟","船身随水起落，缆绳在岸桩上时紧时松。",27792,1031,936,"A boat lifts and settles. The mooring line tightens, then eases."),
 ("plank",6,"跳板","跳板搭上河岸，背着大包的脚夫踏板而上。",28127,1067,1310,"A porter climbs the gangplank, bent under his load."),
 ("stack",5,"卸包","岸上已有两排货包。脚夫弯腰，把这一包放在旁边。",28112,864,730,"Two rows of bundles. The porter stoops to set his load beside them."),
 ("tally",6,"点货","有人坐在货堆上指点，脚夫回身去接下一趟。",28005,754,1030,"One man directs from the pile. Another turns back for the next load."),
 ("tables",5,"棚下歇脚","方桌、条凳一字排开。有人端着两只盏从棚边走来。",27560,701,1290,"Benches line the open shelter. A man brings two cups."),
 ("moored",6,"首尾相接","沿水面看过去，近岸一排船的舱篷高低相间。",25880,690,2350,"Along the quay, canopies of different heights lie end to end."),
 ("rigging",6,"理索","船边摊着成圈的粗绳。船工俯身将绳索理顺。",24022,752,1480,"A boatman bends over the coils, feeding out a line."),
 ("cable",5,"长纤","一根纤绳从桅上斜出去，越过旁船的篷顶。",23376,413,1830,"A towline runs from high on the mast, clearing the other roofs."),
 ("pull",7,"柳下行纤","岸边的人伏低了身子，肩上的绳子绷直了。",22200,929,1850,"On shore the men lean forward, taking the strain."),
]
CENTRE=[
 (23850,750,2710,"A covered boat moves up the Bian River."),
 (22253,951,1280,"Haulers bend into their ropes under the willows."),
 (19986,738,1344,"Long sweeps dip into the river, one after the other."),
 (18563,719,2020,"Porters, stalls and pack animals share the approach."),
 (19506,252,1050,"On the bridge, someone stops and waves to the crew."),
 (19868,468,978,"The boat comes in at an angle. A pole goes up on the cabin roof."),
 (19440,388,942,"A loop of rope drops from the railing."),
 (19451,503,2592,"People lean over. The crew duck. The mast leans toward the bank."),
 (19877,535,1186,"Hands work the lines as the mast descends."),
 (20128,478,1525,"The tip quivers as it passes over the stern."),
 (19674,612,1918,"The boat straightens and enters the shadow."),
 (19317,387,1370,"From the deck, alternating timbers slide overhead."),
 (19044,558,2140,"The bow emerges. Light touches the canopy again."),
 (18848,394,1828,"People step back from the rail. Trade resumes."),
 (19781,676,1290,"Ripples fan out behind the steering oar."),
 (18827,536,3350,"Beyond the willows and tile roofs the boat goes on."),
]
BRIDGE=[(*CROSSING[s],*ref) for s,ref in zip(RIVER,CENTRE,strict=True)]
BANKS=[
 ("landing",6,"桥堍","镜头回到桥脚。伞下摆开货摊，担子从中间穿过。",18282,998,1700,"Back at the foot of the bridge, a porter threads between shaded stalls."),
 ("barrow",5,"独轮","驴在前头拉，人扶着车把在后面推。",17824,1394,1110,"A donkey draws the barrow. A man pushes at the handles."),
 ("inn",6,"脚店","另一辆车从脚店门前经过。彩楼高架，幌子迎风。",17081,1344,1792,"A second cart passes a tavern with a tall decorated arch and a cloth sign."),
 ("balcony",5,"楼上看河","楼上有人倚着栏杆。凭栏望出去，又见一带河湾。",16433,1193,1840,"A man at the upper rail looks out across the bend."),
 ("bend",6,"河湾","船头朝向各不相同。沿河的路在树后转了个弯。",15303,461,2636,"Boats lie at different angles. The bank turns behind a tree."),
 ("canopy",5,"檐下","临街的铺子敞着门。屋檐下摆着几张桌案，有人坐着歇脚。",14310,1023,1400,"Open shops line the street. People rest at tables under the eaves."),
 ("cartroad",7,"牛车上街","盖着篷的大车缓缓转上街，车辕随着牛步一晃一晃。",13024,1260,1580,"A covered cart turns into the street. The shafts sway with the ox."),
]
WALL=[
 ("crossroad",6,"街口","两路来车在街口错开，行人贴着树下走过。",10477,987,2224,"Carts pass at the junction. People keep to the trees."),
 ("screen",6,"车帘","隔着车帘和挑担，前面一座低桥横跨水沟。",9196,1132,1836,"Past the cart and shoulder poles, a low bridge spans the ditch."),
 ("footbridge",5,"平桥","桥栏边几个人俯身望水。挑夫已经走到对岸。",8760,1452,1560,"People peer over the rail. A porter reaches the other bank."),
 ("tower",8,"城门楼","高墙上露出飞檐。敞开的门洞里，一头骆驼探出头来。",7070,777,2820,"Deep eaves above high walls. A camel emerges from the gateway."),
 ("outside",6,"出城","驼队向城外走，赶驴的和挑担的从旁经过。",7518,1138,1310,"The caravan heads out of town, past a donkey and laden porters."),
 ("inside",7,"门里门外","从门洞往城里望，后面的骆驼驮着货物跟上来。",6276,1224,1434,"Inside the gate, more camels follow with their loads."),
]
CITY=[
 ("wine",6,"正店","穿过门洞，酒楼前的彩楼欢门从人群上方显出来。",4870,704,2190,"Through the gateway, a decorated wine shop rises above the crowd."),
 ("counter",6,"案上杯盘","店前一张小案上摆着杯盘。来客在伞下驻足。",4418,850,1080,"Cups and dishes on a small table. A customer pauses in the shade."),
 ("chairs",5,"过街","两乘小轿沿街而过，挑担的人迎面走来。",4550,1275,1780,"Two litters pass. A porter approaches from the other direction."),
 ("stalls",6,"伞下人声","街口围着一圈人，有人回头，又让开一条路。",3220,925,1890,"People gather at a corner. Someone turns and makes way."),
 ("well",5,"井台","两个人在井边弯下腰去，水桶升到井口。",2052,813,901,"Two men bend over the well. A pail rises into view."),
 ("pail",5,"汲水","水桶在井台上落稳，旁边还排着几只木桶。",1952,821,698,"The pail settles on the paving beside a row of buckets."),
 ("avenue",9,"街巷未尽","树影掠过屋檐，肩挑背负的人还在往来。",1891,913,2170,"Shadows cross the eaves. Foot traffic continues as the scroll ends."),
]
CHAPTERS=[
 ("郊野行旅","On the outskirts",FIELDS),
 ("汴河舟楫","Working the river",QUAYS),
 ("虹桥一霎","Under Rainbow Bridge",BRIDGE),
 ("桥市沿街","From bridge to street",BANKS),
 ("城门内外","At the city gate",WALL),
 ("汴京市井","Within the city",CITY),
]
VIEW={s:(x,y,w) for _,_,scenes in CHAPTERS for s,_,_,_,x,y,w,_ in scenes}
ENGLISH={row[0]:row[-1] for _,_,scenes in CHAPTERS for row in scenes}

@dataclass(frozen=True)
class Shot:
    slug: str
    seconds: int
    title: str
    note: str
    chapter: int
    order: int
    start: int

    @property
    def count(self):return self.seconds*FPS
    @property
    def end(self):return self.start+self.seconds
    @property
    def first(self):return self.start*FPS+1
    @property
    def last(self):return self.end*FPS
    @property
    def bridge(self):return self.slug in RIVER
    @property
    def path(self):return ROOT/'scenes'/('Crossing.blend' if self.bridge else f'{self.order:02d}-{self.slug}.blend')
    @property
    def can(self):return ROOT/'work/negative'/f'{self.slug}.mkv'
    @property
    def ledger(self):return ROOT/'review/takes'/f'{self.slug}.json'
    @property
    def origin(self):return RIVER[self.slug][0] if self.bridge else 1


FILM={}
LENGTH=0
ACTS=[]
for c,(zh,en,shots) in enumerate(CHAPTERS,1):
    ACTS.append((zh,en,LENGTH))
    for row in shots:
        shot=Shot(*row[:4],c,len(FILM)+1,LENGTH)
        assert shot.slug not in FILM
        FILM[shot.slug]=shot
        LENGTH+=shot.seconds
LAST=LENGTH*FPS
NEW=[slug for slug in FILM if slug not in RIVER]
assert LENGTH==300 and LAST==7200
assert [slug for slug in FILM if slug in RIVER]==list(RIVER)


OFFSET=FILM['reach'].start
assert OFFSET==110 and all(FILM[s].first==OFFSET*FPS+RIVER[s][0] for s in RIVER)


def at(second):
    return next(s for s in FILM.values() if s.start<=second<s.end)


def source_second(t):
    slug=next(k for k,(a,b) in RIVER.items() if a-1<=t*FPS<b)
    return FILM[slug].start+t-(RIVER[slug][0]-1)/FPS


if __name__=='__main__':
    for shot in FILM.values():
        print(f'{shot.order:2d} {shot.start//60}:{shot.start%60:02d} {shot.seconds:2d}s  {shot.slug:12} {shot.title}')
    print('Shots',len(FILM),'New',len(NEW),'Chapters',ACTS,'Length',LENGTH)

