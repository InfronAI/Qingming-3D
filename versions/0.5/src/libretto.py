"""汴河人声。舞台提示用普通话。台词均为本片创作。
Time = first intended consonant, seconds on V4's clock. Gap bounds are
editorial breathing room. Account for each actual recorded length separately.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Line:
    key: str
    actor: int
    who: str
    at: float
    room: float
    words: str
    english: str
    voice: str
    direction: str
    pan: float
    space: str
    pitch: float=0.0
    spoken: str=""
    @property
    def text(self): return self.spoken or self.words

BRIDGE_LINES=[
    Line("mast",59,"扶栏人",129.12,1.98,"船家！当心桅杆！","Boatman! Mind the mast!","uncle_fu",
         "中年男子焦急地大声喊，语速快，普通话自然清楚。",.12,"rail",.2),
    Line("rope",92,"递绳人",131.49,1.42,"绳扔哪边？","Which side for the rope?","dylan",
         "男青年朝远处大声喊话。急促响亮，最后是问句。",-.41,"rail",1.1),
    Line("here",6,"船头领航",133.23,2.02,"这边！往船头扔！","Here! Towards the bow!","ryan",
         "有力的成年男声，水上干活，朝头顶桥上大声回应，前两字干脆，后面四个字响亮。",-.22,"river",-.7),
    Line("catch",92,"递绳人",136.61,1.19,"接好了！","Catch!","dylan",
         "大声招呼远处的同伴，年轻男声，响亮干脆。",.37,"rail",1.1),
    Line("furl",6,"船头领航",142.03,2.09,"放桅！慢着放！","Lower the mast! Easy!","ryan",
         "成年船工，在甲板上大声发号令，语速稍快，有节奏，尽量利落。",-.13,"far",-.7),
    Line("brace",24,"绞绳人",145.11,1.89,"稳住，别松手！","Steady! Hold on tight!","dylan",
         "沉稳有力的中年男人，紧张急促地命令同伴。",-.36,"deck",-2.4),
    Line("hold",25,"绞绳同伴",147.26,1.34,"抓牢了！","I’ve got it!","aiden",
         "普通话，年轻的男声，一边使力一边短促有力地回答。",.12,"deck",.55),
    Line("down",6,"船头领航",156.58,1.05,"低头！","Heads down!","ryan",
         "突然大喝一声，喊得又高又急，提醒别人。",.28,"wood",-.7),
    Line("thanks",6,"船头领航",163.18,2.82,"桥上的，多谢啦！","Thanks, everyone up there!","ryan",
         "成年汉子从水上朝桥上高声道谢，松了口气，声音明亮有笑意，最后一字拖一点长音。",-.31,"river",-.7),
    Line("safe",85,"目送的老客",169.065,1.48,"可算过去了。","They’re through at last.","uncle_fu",
         "上了年纪的男声，对身边人小声感叹，语速自然，松了口气。",-.29,"near",-1.5),
    Line("farewell",86,"桥上女子",167.075,1.87,"一路顺风啊！","Safe journey!","serena",
         "年轻女子，声音清亮，带着笑意向远去的朋友大声喊。",-.51,"rail",-.75),
]
COUNTRY=[
    Line("easy",3360,"赶脚人",9.39,2.36,"慢点儿，慢点儿！","Easy, easy!","uncle_fu",
        "常年赶路的男子，声音低沉，亲切地吆喝着牲口放慢脚步。",.6,"lane",-1.2),
    Line("road",3251,"行路人",19.75,2.34,"劳驾，去河边怎么走？","Excuse me. Which way to the river?","ryan",
        "清楚明亮的年轻男人，向前方人大声问路，语速稍快，说得连贯，声音洪亮。",-.11,"country",.4),
    Line("willows",3331,"篱边人",22.48,2.98,"顺着那排柳树走，就到了。","Just follow the row of willows.","vivian",
        "温和的中年女子，亲切地指路，普通话自然清楚，语速稍快，前半句和后半句连贯。",.23,"country",-1.),
    Line("pace",3151,"后轿夫",32.88,2.19,"前头的，慢半步！","Half a step slower, up front!","dylan",
        "抬着轿子出力的年轻男人，向前边同伴大声招呼，略喘，清楚自然。",.38,"lane",1.5),
    Line("stride",3152,"前轿夫",35.45,2.21,"好嘞！这回呢？","All right! How’s that?","ryan",
        "干活的壮年汉子，爽快答应，接着回头问一句，普通话，有些气喘。",-.43,"lane",-1.6),
    Line("even",3151,"后轿夫",38.02,.91,"齐了！","In step!","dylan",
        "年轻男子，边走路边简短地回答，明朗亲切。",.5,"lane",1.5),
]
DOCK=[
    Line("where",4473,"脚夫",67.29,2.28,"大哥，这包搁哪儿？","Where do you want this one?","ryan",
        "年轻男人扛着行李，朝远处大声问一句，声音亮，嘈杂码头，语气自然。",-.08,"quay",.75),
    Line("stack",4487,"点货人",70.11,2.39,"就这儿，挨着我放。","Right here. Set it down beside me.","uncle_fu",
        "沉稳的年长男子，一边指一边亲切招呼，像日常干活聊天。",-.39,"quay",-.5),
    Line("soft",4487,"点货人",72.69,1.13,"轻点儿。","Gently.","uncle_fu",
        "年长男人，看见东西要落地了，轻声提醒一句。",-.39,"quay",-.5),
    Line("rest",4487,"点货人",74.95,1.95,"哎，不歇会儿？","Hey, won’t you take a break?","uncle_fu",
        "和气的中年男人，突然叫住同伴，带着笑意，末尾疑问。",.36,"quay",-.5),
    Line("later",4473,"脚夫",77.34,2.53,"船上还等着我呢！","They’re waiting for me on the boat!","ryan",
        "年轻男声，边往远处走边笑着回话，尾音略高，带点气喘。",-.54,"far",.75),
    Line("cups",4602,"端茶人",81.64,2.01,"两盏茶，哪桌的？","Two teas! Which table?","dylan",
        "年轻伙计明亮的男声，忙着端茶，热情问客人，稍微提高音量。",-.39,"shelter",1.7),
    Line("window",4522,"棚下茶客",84.08,1.69,"这儿，靠河这桌！","Here! The table by the river.","vivian",
        "开朗女子转身招呼小二，语速中等，带笑，自然明亮。",.46,"shelter",-.3),
    Line("line",4632,"理绳人",95.17,2.32,"岸上的，绳理好了！","All clear on the line!","dylan",
        "沉稳的船工抬头向岸上大声喊话，声音有力，普通话。",.13,"river",-2.),
    Line("heard",104,"领纤人",99.29,1.41,"听见啦！","We hear you!","ryan",
        "成年男声，远远地大声应答，响亮清楚。",-.34,"far",-1.9),
    Line("heave",104,"领纤人",104.14,2.14,"来，一齐使劲！","Now, all together!","ryan",
        "用力的低沉男声，带着节奏吆喝同伴，利落有劲。",-.55,"lane",-1.9),
    Line("ho",103,"纤夫",106.57,1.41,"嘿哟！","Heave-ho!","uncle_fu",
        "壮年汉子拉绳子，突然用力，高声喊劳动号子，喊得粗犷有力。",-.06,"lane",-1.4),
]
TOWN=[
    Line("wheel",6178,"推车人",187.21,1.73,"当心车轮！","Mind the wheel!","uncle_fu",
        "语气清晰的中年男声，忙着推车，语速适中，沉稳有力地提醒身旁的人，普通话。",-.48,"street",-1.4),
    Line("close",6455,"过路人",189.17,1.63,"嚯，好险！","Whoa, that was close!","dylan",
        "年轻男声，忽然松了口气，带着笑意的感叹。",.34,"street",-.04),
    Line("rush",6747,"邻桌茶客",208.175,1.95,"这茶还没喝完？","Still on that cup of tea?","ryan",
        "年轻男子，和身旁的熟人搭话，笑着催促，活泼明朗，说得连贯，语速快。",.60,"shelter",-1.2),
    Line("hot",6745,"饮茶人",211.29,1.86,"你尝尝，烫着呢！","Try it. It’s scalding!","uncle_fu",
        "语速稍快，轻松俏皮，爽朗地回答，说话干脆，清晰的普通话。",-.16,"near",1.2),
]
GATE=[
    Line("watch",7125,"黄衫女子",232.16,1.26,"瞧什么呢？","What are you looking at?","serena",
        "年轻女子，好奇地询问身旁的人，语速稍快，亲切清脆。",-.31,"near",-1.2),
    Line("ripple",7128,"平桥指水人",233.65,1.69,"瞧，那圈水纹。","Look, those ripples.","uncle_fu",
        "中年男子热心地提醒人往水里看，说得简短，语气自然轻快。",.68,"rail",-.68),
    Line("see",7125,"黄衫女子",235.59,1.4,"哦，看见了！","Oh, I see them!","serena",
        "年轻女子忽然明白了，尾音带笑，亲切自然。",-.54,"near",-1.2),
    Line("camel",7529,"牵驼人",245.39,1.97,"劳驾，担子让一让！","Make room for the camels, please!","dylan",
        "声音低沉的汉子牵着骆驼，在街道上提高嗓门，语速稍快，招呼对方让路，客气。",.64,"street",-2.45),
    Line("pass",7544,"挑担人",247.735,1.77,"哎，您先过！","Go ahead!","ryan",
        "成年男子，爽快地答应，扭头让路，大声回答。",-.19,"street",-.31),
]
CITY=[
    Line("order",7662,"伞下客",264.02,1.4,"店家，来一盏！","A cup, please!","uncle_fu",
        "成年男人在铺子外笑着招呼店家，亲切爽朗，语速快。",.56,"store",-.74),
    Line("serve",7651,"执壶人",265.5,.88,"好嘞！","Coming right up!","dylan",
        "年轻小伙子，开朗热情，明快利落地招呼客人，声音清晰亲切。",-.36,"store",.96),
    Line("enough",7662,"伞下客",266.75,1.34,"哎，够了够了！","Oh, that’s plenty!","uncle_fu",
        "成年男人看见杯子快满了，赶紧笑着劝止，普通话，语速快，连在一起。",.56,"store",-.74),
    Line("enjoy",7651,"执壶人",268.43,1.11,"您慢用。","Here you are.","dylan",
        "年轻小伙子递给客人东西，亲切地轻声笑着说。",-.32,"store",.96),
    Line("makeway",8272,"伞下招呼人",275.18,1.94,"后头有担子！","Mind the pole behind you!","ryan",
        "中年男人扬声提醒对面的人，语气急切。",.37,"street",-1.84),
    Line("letting",8281,"回首人",277.42,1.66,"来，这边走！","Here, this way!","dylan",
        "年轻男声，给别人让路，热情地招呼一声。",-.28,"street",-.9),
    Line("help",8420,"等水人",281.25,1.85,"要我搭把手吗？","Need a hand?","dylan",
        "年轻人问正在忙活的朋友，热情关心，轻松自然的口气。",-.54,"well",.86),
    Line("lift",8400,"右井汲水人",283.56,2.51,"不用，提上来啦！","I’ve got it. Here it comes!","ryan",
        "年轻男人正提重物，先简单地回答，停一下，使劲把东西提起来时声音明亮，带气息。",.38,"well",-1.72),
    Line("place",8401,"左井汲水人",286.54,2.08,"当心，别洒了！","Careful, don’t spill it!","uncle_fu",
        "年长的汉子一边忙活一边关照身边的年轻人，关切，有点笑意，语速快。",-.48,"well",.28),
    Line("done",8400,"右井汲水人",289.85,1.06,"稳当着呢。","Steady as can be.","ryan",
        "年轻汉子终于忙完，压低嗓音，自信地笑着说，语速稍快。",.43,"well",-1.72),
]
LINES=sorted(COUNTRY+DOCK+BRIDGE_LINES+TOWN+GATE+CITY,key=lambda u:u.at)
BY_ID={u.key:u for u in LINES}

