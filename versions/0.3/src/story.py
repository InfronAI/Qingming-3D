"""纸燕过虹桥 · cut list. Edits use integer frame boundaries.

The 70-second movement study retains its own, continuous simulation clock.
The three inserts in chapter four use their own points of view. Mapping them
by name, rather than adding a fixed offset, keeps links and cues in sync.
"""
from dataclasses import dataclass
from plan import ROOT, EDL, CUTS as RIVER, FPS, WIDTH, HEIGHT

CROSSING = {e[0]: tuple(e) for e in EDL}
CHAPTERS = [
    ("三声为约", "Three knocks", [
        ("skim",6,"春水初开","燕子掠过水面，向瓦檐上的晨光飞去。"),
        ("willow",6,"柳下等船","小满捧着旧线轮，守在柳树下的埠头。"),
        ("knock",4,"一声，两声","她用指节在木轮上敲一下，停一停，又敲两下。"),
        ("promise",6,"临行那天","记忆里，穿青衫的爹在船舷上敲回同样的三声。"),
        ("sign",5,"红绸为记","船要出发了。爹把一对红绸交给小满，指向天上。"),
        ("rush",5,"穿街","一对真燕子飞过屋脊。小满转身跑向街口的铺子。"),
        ("shop",6,"纸扎铺","阿公撑开竹弓。小满把线轮放上案头。"),
        ("ribs",5,"缠骨","细线一匝匝绕住交叉的竹篾，压住一道弧。"),
        ("brush",7,"点睛","笔锋蘸墨，落在纸燕的金色眼圈里。"),
    ]),
    ("一双红尾", "Two red streamers", [
        ("tails",5,"双环结","两条红绸在纸燕尾下打了一个双环结。"),
        ("reveal",5,"开翅","阿公举起纸燕，小满从翅膀后探出头来。"),
        ("carry",5,"借过","小满护着纸翅，从伞棚和货摊间穿过。"),
        ("launch",6,"松手","阿公托起纸燕。小满牵着线往前跑，他松开了手。"),
        ("reel",4,"线轮飞转","木轴在掌中飞转，铜钉在日光里忽明忽暗。"),
        ("wind",5,"迎风跑","沿着河岸，小满跑了好远，线一点点升高。"),
        ("aloft",6,"飞过瓦脊","红绸飘过瓦脊，引来一只真燕子。"),
        ("scan",5,"船上望城","青衫船工抬手遮住日光，远望桥头的屋顶。"),
        ("higher",4,"再高一点","小满踮起脚，又放出一圈线。"),
    ]),
    ("追风", "A broken line", [
        ("gust",4,"风转","风把酒旗和柳枝一齐吹向河心。"),
        ("strain",5,"绷紧","风筝线骤紧。小满退了一步，攥紧线轮。"),
        ("snap",3,"断线","丝线擦过木桩的毛刺，忽然断成两截。"),
        ("escape",5,"脱手","纸燕翻了个身，越过街头的招幌。"),
        ("pursuit",5,"追燕","小满追着红尾巴，绕过挤在街口的担子。"),
        ("spill",4,"一地橘子","竹篮一歪，几只橘子滚到小满脚边。"),
        ("choice",5,"停步","她停下脚步，把一只橘子递回去。摊主指向桥边。"),
        ("caught",5,"檐钩","断线勾住桥边的灯架，纸燕的一只翅膀被风扯紧。"),
        ("find",6,"白头巾","小满赶到河边，在一船人中认出那方白头巾。"),
    ]),
    ("虹桥一霎", "Under Rainbow Bridge", [
        CROSSING["reach"], CROSSING["tow"], CROSSING["hull"], CROSSING["street"],
        ("call",4,"唤船","小满挥着手，忽然看见船桅还高过桥梁。"),
        CROSSING["look"], CROSSING["bow"], CROSSING["coil"], CROSSING["scroll"],
        ("purchase",4,"绳紧","两只手交替压住麻绳。绞盘吃紧，青衫船工低下肩。"),
        CROSSING["haul"], CROSSING["step"], CROSSING["align"], CROSSING["belly"],
        ("listen",4,"屏息","船消失在桥洞里。小满在木轮上敲了三下。"),
        CROSSING["out"], CROSSING["relief"], CROSSING["wake"], CROSSING["part"],
    ]),
    ("拾燕", "A borrowed wing", [
        ("loose",5,"裂帛","又一阵风掠过，檐钩上留下半片纸翅。"),
        ("fall",5,"落水","纸燕顺风打旋，红绸掠过河面，落在船边。"),
        ("spot",4,"回身","一抹红色漂过船舷，青衫船工转过身。"),
        ("rescue",6,"捞燕","竹钩从水中挑起风筝线，水珠从纸翅上落下。"),
        ("recognize",5,"认结","爹摸到那个双环结，低头看了看残破的翅膀。"),
        ("patch",6,"裁青布","他从包袱里取出一块旧青布，照着另一只翅膀裁下一角。"),
        ("sew",5,"补翅","针从青布底下穿出来，白线把新的翅尖缝上竹骨。"),
        ("answer",7,"回音","船慢慢拢岸。爹朝岸上望去，在舷板上敲一下，又敲两下。"),
    ]),
    ("两人一线", "Together", [
        ("echo",5,"听见了","夕阳下，小满正低头收着断线。她听见了。"),
        ("runhome",5,"奔向埠头","她沿着水边跑，木板在脚下咚咚作响。"),
        ("return",6,"归来","爹举着补好的纸燕，蹲下身来等她。"),
        ("embrace",6,"相拥","小满扑进他怀里，长长的红绸搭上了他的肩。"),
        ("blue",4,"新翅尖","她摸到青布上的白线，抬眼看看爹的衣衫。"),
        ("together",6,"再放一次","大手覆上小手，两个人一起放出线去。"),
        ("home",6,"双飞","晚霞里，两只燕子和一只青翅纸燕，飞过虹桥。"),
    ]),
]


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
        shot=Shot(*row,c,len(FILM)+1,LENGTH)
        assert shot.slug not in FILM
        FILM[shot.slug]=shot
        LENGTH+=shot.seconds
LAST=LENGTH*FPS
NEW=[slug for slug in FILM if slug not in RIVER]
assert LENGTH==300 and LAST==7200
assert [slug for slug in FILM if slug in RIVER]==list(RIVER)


def at(second):
    return next(s for s in FILM.values() if s.start<=second<s.end)


def source_second(t):
    slug=next(k for k,(a,b) in RIVER.items() if a-1<=t*FPS<b)
    return FILM[slug].start+t-(RIVER[slug][0]-1)/FPS


if __name__=='__main__':
    for shot in FILM.values():
        print(f'{shot.order:2d} {shot.start//60}:{shot.start%60:02d} {shot.seconds:2d}s  {shot.slug:12} {shot.title}')
    print('Shots',len(FILM),'New',len(NEW),'Chapters',ACTS,'Length',LENGTH)
