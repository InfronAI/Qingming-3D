"""第三声  |  Picture, dialogue and contact cues share one 24 fps timeline.

The source picture plays at normal speed throughout. New scenes begin only
at existing shot boundaries. Times in a Scene are seconds from its first
frame. A percussion or whistle cue is an integer local frame, zero based.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from story import FILM, FPS, ROOT, WIDTH, HEIGHT
from libretto import Line, LINES as STREET

TITLE = "清明上河图 · 第三声"
NOTE = "取景于张择端《清明上河图》卷。兄妹、小鼓与对白为原创故事，普通话由 AI 合成。"
ARCHIVE = ROOT.parent / "0.5"
MOVIE = ROOT / "output/Third-Note.mp4"
L, C, K, F, W = 9102, 92, 9110, 9113, 9126
ROLES = {
    L: ("阿梨", "serena", 1.48, "年轻女孩，清亮灵动的少女音，普通话，像在跟熟人说话。"),
    C: ("阿川", "dylan", 1.1, "年轻男子，明朗温和的哥哥，普通话自然亲切。"),
    K: ("小七", "vivian", 3.1, "小男孩，童声清脆，好奇，普通话自然。"),
    F: ("小七爹", "uncle_fu", -.72, "疼爱孩子的中年男子，声音略低，口语化的普通话。"),
    W: ("茶婶", "vivian", -2.0, "热心直爽的中年女子，亲切的普通话。"),
}
@dataclass(frozen=True)
class Scene:
    slug: str
    after: str
    seconds: int
    title: str
    note: str
    space: str
    cuts: tuple
    beats: tuple = ()
    whistles: tuple = ()
    @property
    def count(self):
        return self.seconds * FPS
    @property
    def path(self):
        return ROOT / 'scenes' / (self.slug + '.blend')

SCENES = [
    Scene("ant", "brook", 15, "蚂蚁听见了", "一面新鼓，鼓上画着红鱼。阿梨只肯喊给哥哥一个人听。", "country",
          (0, 2.08, 5.25, 7.83, 10.5, 11.92, 12.96)),
    Scene("pact", "retinue", 17, "两声鼓，一声哨", "柳树下，兄妹试了一回走散时的暗号。", "lane",
          (0, 4.58, 7.17, 8.87, 11.04, 14.12), (183, 194), (224,)),
    Scene("buyer", "tables", 17, "茶棚里的小客人", "靠河这桌有人看中了小鼓。一句话还没问完，爹就催着赶路。", "shelter",
          (0, 2.79, 5.08, 7.42, 9.25, 12.37, 14.87), (89,)),
    Scene("lane", "street", 14, "把路让开", "阿川要把绳子送上桥。人群挤在一处，阿梨替他喊开一条路。", "street",
          (0, 2.75, 5.46, 6.99, 7.96, 10.67, 11.84), (173, 181)),
    Scene("listen", "part", 14, "等不到的第三声", "红伞还在，阿梨站在原地，连过路的车也听成了哥哥的回音。", "street",
          (0, 3.29, 5.29, 6.71, 8.54, 11.46), (96, 107)),
    Scene("other", "barrow", 10, "隔着一条街", "车轮盖住哨声。阿川认错了伞，茶婶认出了他。", "street",
          (0, 2.79, 5.54, 8.25), (), (33,)),
    Scene("answer", "inn", 24, "借一会儿清静", "阿梨鼓足勇气向满街的人开口。茶婶抬起手，四周渐渐安静下来。", "shelter",
          (0, 3.62, 4.93, 6.21, 8.33, 10.08, 11.83, 12.91, 14.42, 17.54, 20.33, 22.33), (214, 225), (269,)),
    Scene("sale", "counter", 24, "一文钱的买卖", "隔了两条街，小七听见了她。铜钱落在案上，鼓换了主人。", "store",
          (0, 3.79, 6.54, 9.29, 10.07, 11.08, 11.92, 14.25, 17.33, 19.91, 20.96, 22.29), (270, 279), (289,)),
    Scene("again", "pail", 15, "爹，再来一回", "换小七敲两声。这回轮到爹学吹哨了。", "well",
          (0, 1.38, 2.46, 3.97, 5.85, 7.88, 9.92, 12.13, 13.4), (18, 29, 209, 220), (69, 251)),
]
NEW = {s.slug:s for s in SCENES}
FOLLOW = {s.after:s for s in SCENES}
CUT = []
START = {}
SECONDS = 0
for source in FILM.values():
    for s in [source, FOLLOW.get(source.slug)]:
        if not s:
            continue
        START[s.slug] = SECONDS
        CUT.append(s)
        SECONDS += s.seconds
FRAMES = SECONDS * FPS
CHAPTERS = [
    ('brook', '鼓上的鱼'), ('inlet', '没做成的买卖'), ('reach', '借过，借过'),
    ('listen', '第三声'), ('cartroad', '追进城去'), ('wine', '再来一回'),
]
def scene_at(t):
    return next(s for s in reversed(CUT) if t >= START[s.slug])
def chapter(t):
    return sum(START[k] <= t for k, _ in CHAPTERS)
def title_time(t):
    n = round(t * FPS)
    return f'{n//1440:02}:{n//24%60:02}:{n%24:02}'

ADDED = []
def say(scene, key, who, at, room, words, en, direction, pan, space=None):
    role, voice, pitch, default = ROLES[who]
    ADDED.append(Line(key, who, role, round(START[scene]+at, 4), room, words, en,
                      voice, default+direction, pan, space or NEW[scene].space, pitch))

say('ant','mine',L,1.17,3.24,'哥，今儿这面鼓，我自己卖。',"Brother, I’ll sell this drum myself.",'向哥哥宣布一件大事，得意又兴奋，强调自己。',-.33)
say('ant','try',C,4.88,2.52,'成。先吆喝一声，听听。',"All right. Let’s hear you call out.",'笑着鼓励妹妹，轻松。',.36)
say('ant','tiny',L,8.04,1.84,'卖小鼓喽……',"Drums for sale…",'有点害羞，越说越小声，末尾声音虚下去。',-.16,'near')
say('ant','ants',C,10.62,1.72,'蚂蚁听见了。',"The ants heard you.",'假装一本正经，跟妹妹开个小玩笑，憋着笑。',.28)
say('ant','tease',L,12.82,1.66,'你才是蚂蚁！',"You’re the ant!",'佯装生气，笑着反驳，又快又俏皮。',-.36)
say('pact','crowd',C,.57,3.64,'桥上人多。走散了，就在原地等我。',"If we get split up on the bridge, stay put.",'边走边关照妹妹，认真耐心，语速略快。',.39)
say('pact','two',L,4.71,2.19,'那我敲两下。',"Then I’ll beat my drum twice.",'想出一个妙计，眼睛一亮，轻快。',-.36)
say('pact','three',C,10.15,2.16,'第三声，归我。',"The third note’s mine.",'刚刚吹完口哨，压低一点声音，得意地笑。',.28)
say('pact','wind',L,12.74,1.79,'要是听不见呢？',"What if I can’t hear it?",'歪着脑袋认真地问，尾音轻轻扬起。',-.38)
say('pact','againthen',C,14.86,1.62,'那就再来一回！',"We do it again!",'胸有成竹，笑着说。',.33)
say('buyer','fish',K,.48,2.16,'爹，鼓上有条鱼！',"Look, Dad! A fish on that drum!",'兴奋地叫爸爸，指给他看。',.37)
say('buyer','jump',L,2.95,1.97,'一敲，它就跳。',"It jumps when I play.",'带一点神秘感，轻松逗小孩子。',-.32)
say('buyer','ask',F,5.21,2.13,'小娘子，怎么卖呀？',"How much, miss?",'亲切地询价，语速自然。',.39)
say('buyer','murmur',L,7.96,1.38,'一文钱。',"One copper.",'声音很小，犹豫，害羞地低声回答。',-.17,'near')
say('buyer','pardon',F,9.36,1.924,'多少？没听清。',"Sorry, how much?",'有点没听清，询问，和善。',.36)
say('buyer','late',F,11.63,3.107,'哎，车来了！小七，快走！',"Our cart’s here! Come on, Qi!",'突然看见车了，着急招呼孩子起身，语速稍快。',.41)
say('buyer','unsold',L,15.05,1.51,'一文钱……',"One copper…",'冲已经走远的人小声重复，有些懊恼，叹着气。',-.29,'near')
say('lane','danger',W,.3,2.38,'哎呀，那船冲着桥来了！',"That boat’s headed right for the bridge!",'突然看见危险，焦急地高声喊，语速快。',.45)
say('lane','coil',C,2.96,2.64,'阿梨，在红伞底下等我！',"Li, wait for me under the red parasol!",'着急叮嘱妹妹，干脆响亮。',.17)
say('lane','excuse',C,5.78,1.29,'借过！借过！',"Let me through!",'人多挤不过去，急切地向人群喊两遍。',.42)
say('lane','shout',L,8.02,2.87,'让一让！让拿绳的过去！',"Make way! Let him through with the rope!",'突然鼓起勇气，朝人群尽全力喊出来，响亮，焦急清楚。',-.36)
say('lane','move',W,11.09,1.98,'都往我这边站！',"Everyone, over here!",'大声招呼人群，干练有力。',.17)
say('listen','through',W,.59,2.1,'过了，船过去了！',"They made it through!",'松了一口气，兴奋地告诉身边的人。',.35)
say('listen','brother',L,5.64,1.44,'哥？',"Brother?",'犹豫地拖长问句，喊着哥哥的名字。',-.36)
say('listen','onlycart',L,8.75,1.84,'是车轮啊……',"Just a cart wheel…",'先是期待，后面有些失望，声音轻。',-.25,'near')
say('listen','wait',L,11.48,2.12,'说好了，在这儿等。',"I promised I’d wait right here.",'坚定地轻声对自己说，声音不抖。',-.19,'near')
say('other','wrong',C,2.82,2.38,'怎么又一把红伞？',"Another red parasol?",'气喘吁吁，懊恼困惑的问句。',.21)
say('other','yellow',W,5.58,2.27,'黄衫的！你找阿梨？',"You in yellow! Looking for Li?",'从远处叫住小伙子，高声，连起来。',-.48)
say('other','there',C,8.17,1.47,'她在哪儿？',"Where is she?",'惊喜，赶紧问路。',.38)
say('answer','quiet',L,.41,3.32,'各位，能不能……静一静？',"Could everyone… be quiet for a moment?",'鼓起勇气喊住众人，先犹豫一下，再放开音量。',-.19)
say('answer','just',L,4.04,1.91,'就一小会儿！',"Just for a moment!",'真诚地大声恳求，尾音带点着急。',-.27)
say('answer','hear',W,6.18,1.74,'嘘，听。',"Shh. Listen.",'轻声提示旁边的人安静，先嘘一声再说听。',.31,'near')
say('answer','found',L,12.27,1.12,'哥！',"Brother!",'忽然欢喜地大喊，声音清脆。',-.37)
say('answer','ran',C,14.51,2.2,'我沿街吹了一路。',"I whistled all the way up the street.",'刚跑过来，喘着气，心里踏实下来。',.32)
say('answer','iheard',L,17.04,2.51,'这一声，我听见了。',"I heard that one.",'笑中带点委屈，重音在这一声，松一口气，温柔自然。',-.27,'near')
say('answer','ants2',C,20.05,2.05,'刚才那一嗓子……',"And that shout of yours…",'故意卖个关子，语气里带着笑。',.35)
say('answer','laugh',L,22.18,1.59,'蚂蚁也听见了！',"Even the ants heard it!",'抢着接话，带着笑，开朗俏皮，语速快。',-.38)
say('sale','hawker',L,.24,3.47,'卖小鼓喽！一文钱一面！',"Drums for sale! One copper each!",'终于自信地大声吆喝，亮嗓子，尾音悠扬，热情。',-.16)
say('sale','same',K,3.92,2.02,'爹！是那条鱼！',"Dad! It’s that fish!",'兴奋极了，突然大喊，清晰。',.37)
say('sale','streets',F,6.3,3.04,'这回，隔两条街都听见了！',"We heard you two streets away this time!",'爽朗地笑着说，像遇上了熟人，调侃。',.35)
say('sale','coin',K,9.63,1.96,'姐姐，给你钱！',"Here’s your coin!",'小孩子急着递钱，开心。',.29)
say('sale','reluctant',C,12.74,1.83,'怎么，舍不得啦？',"Can’t bear to part with it?",'轻轻逗妹妹，但很体贴。',-.54)
say('sale','missing',L,14.89,2.17,'那以后，我敲什么呀？',"What will I play if we get lost?",'认真发愁，恋恋不舍，微微嘟囔。',-.27)
say('sale','voice',C,17.54,2.53,'傻丫头，喊我一声啊。',"Just call out to me, silly.",'笑着轻声安慰，温柔真挚，不夸张。',-.35)
say('sale','give',L,20.55,1.71,'小七，接好！',"Here you go, Qi!",'想通了，笑着轻快地说。',-.19)
say('sale','thanksqi',K,22.49,1.28,'谢谢姐姐！',"Thank you!",'开心的小孩拿到礼物，欢快清楚。',.35)
say('again','yourturn',K,1.5,1.1,'爹，该你了！',"Your turn, Dad!",'等爸爸吹口哨，迫不及待，轻快短促。',-.27)
say('again','air',K,3.68,2.04,'爹，你漏气了！',"Dad, you’re leaking air!",'忍不住大笑，咯咯笑着说。',-.31)
say('again','retry',F,6.22,1.86,'再来一回。',"Let’s try again.",'有点不好意思，笑着请求，语气认真。',.28)
say('again','call',L,12.27,1.04,'哥！',"Brother!",'清脆响亮地叫住前头的哥哥，很有自信。',-.46,'lane')
say('again','yes',C,13.53,1.35,'哎，在呢！',"Right here!",'从前面高声答应，一声爽朗有笑意的回应。',.46,'lane')

# Keep the original 47 performances, including the voice of the young man
# in the yellow jacket. Link his two lines on the bridge to his new scenes.
def position(line):
    old = next(s for s in FILM.values() if s.start <= line.at < s.end)
    offset = START[old.slug] - old.start
    return replace(line, at=round(line.at + offset, 5), who='阿川' if line.actor==C else line.who)
LINES = sorted([position(l) for l in STREET] + ADDED, key=lambda l:l.at)
BY_ID = {l.key:l for l in LINES}
assert len(BY_ID) == len(LINES)
if __name__ == '__main__':
    print('seconds', SECONDS, 'lines', len(LINES), 'new', len(ADDED))
    for s in CUT:
        print(title_time(START[s.slug]), s.slug, s.title, s.seconds)
