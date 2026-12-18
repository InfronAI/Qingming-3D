"""The animals on either side of the city wall. A loaded Bactrian camel
paces from the city outwards (+X). Its head, jaw and lead share one path.
The leg generator is shared with the covered carts, with different proportions
and ipsilateral phase for the camels. Linear units are metres.
"""
from direction import *
from paint import *
from roadgear import WOOL,BLACKHORN,PACKCLOTH,ASH,RAWHIDE,PAD,walklegs,eye,girth,motion,tail
import junk, bazaar, town, stride, travellers as trv
from players import human,state,stepping,hand,hold
from math import acos

RUFF=family('驼鬃','694834 936444 77533d 4a3329 8b583b 694935',
         lambda k,c:texture(mat(k,c),(7,6,1),4,.31,.0024,3,True))
HOBBLE=texture(mat('鞣带','553327'),(3,4,3),8,.263,.002)
METAL=mat('凿铁','413736',.312,.31)
SALT=texture(mat('褡裢包袱','c4a67a'),(9,1,1),11,.22,.0016)
HOLE=mat("鼻孔","271f19",.72)
HEIGHT=2.136
YOKE=.017
COATS=[1,0,2,3,1,2]

def camel_head(i):
    r=Random(1088+i)
    g=Mesh()
    col=WOOL[COATS[i%6]]
    girth(g,[(-.258,-.006,.036,.049),(-.231,.006,.112,.092),
         (-.174,.02,.151,.148),(-.095,.009,.168,.166),
         (-.021,-.015,.163,.171),(.052,-.047,.158,.165),(.144,-.091,.133,.129),
         (.247,-.154,.109,.106),(.329,-.197,.108,.102),(.411,-.229,.083,.068),
         (.444,-.236,.024,.025)],col,22)
    g.ball((.293,0,-.253),(.167,.101,.087),WOOL[3],19,10,(0,.263,0))
    g.ball((.371,0,-.213),(.108,.12,.086),WOOL[1],18,10,(0,.39,0))
    for d in (-1,1):
        eye(g,(.054,d*.151,-.025),d,.957)
        # The top lip is split and folded, below a narrow oblique nostril.
        g.ball((.429,d*.048,-.255),(.068,.069,.064),WOOL[3],16,9,(0,.513,0))
        g.ball((.433,d*.081,-.219),(.038,.016,.013),HOLE,15,7,(0,.71,d*-.111))
        g.cord([(.386,d*.099,-.196),(.414,d*.093,-.193),(.448,d*.088,-.226),(.457,d*.074,-.246)],
               [.003,.009,.009,.002],RUFF[0],7)
        g.cord([(.455,d*.012,-.307),(.419,d*.085,-.302),(.34,d*.109,-.274),(.254,d*.108,-.231)],
               [.006,.008,.006,.003],HOLE,7)
        g.cord([(.033,d*.167,-.052),(.057,d*.173,-.059),(.094,d*.146,-.054)],
               [.004,.006,.001],RUFF[0],6)
        g.ball((-.142,d*.148,.126),(.038,.055,.109),col,16,9,(d*-.448,-.381,d*.376))
        g.ball((-.117,d*.153,.144),(.024,.038,.073),RUFF[0],15,7,(d*-.401,-.354,d*.371))
        # Leather browband, knotted cord and cheekpiece.
        g.cord([(-.172,0,.163),(-.095,d*.132,.118),(-.061,d*.162,.003),(.041,d*.16,-.121),
               (.146,d*.126,-.171),(.288,d*.117,-.206)],.013,HOBBLE,7)
        g.hoop((.265,d*.116,-.201),Y,.034,.008,BRONZE,14)
        g.cord([(.295,0,-.077),(.282,d*.093,-.109),(.277,d*.118,-.209),
                  (.259,d*.097,-.274),(.216,0,-.296)],.016,RAWHIDE,7)
        for j in range(7):
            x=.365+r.random()*.069
            y=r.uniform(.089,.106)*d
            g.cord([(x,y,-.273),(x+.052,y+.008*d,-.292)],(.0021,.0006),STRAW[1],5)
    g.cord([(.483,0,-.244),(.466,0,-.271),(.46,0,-.313)],.004,WOOL[5])
    g.hoop((.356,0,-.297),Y,.059,.009,BRONZE,16)
    for j in range(32):
        a=j*2.399
        x=-.055+r.uniform(-.038,.104)
        span=.109+.027*cos(11.17*j)
        g.cord([(x,.058*sin(a),.113),(x+.037*cos(a),.091*sin(a),.174),
                   (x+.127*cos(a),span*sin(a),.183+.033*cos(j)),
                   (x+.146*cos(a)+.017,span*sin(a),.103+.039*cos(5.11*j))],
                (.031,.038,.023,.001),r.choice(RUFF),7)
    # Chin hair below the cheek.
    for j in range(33):
        x=r.uniform(.043,.236)
        y=r.uniform(-.072,.072)
        g.cord([(x,y,-.141-.259*x),(x+.03,y,-.224-.281*x),
              (x-.033,y*.95,-.301-.327*x+r.uniform(-.052,.046))],
            (.021,.025,.002),r.choice(RUFF),6)
    return g

def camel_back(i):
    r=Random(151+i)
    col=WOOL[COATS[i%6]]
    g=Mesh()
    girth(g,[(-.927,1.401,.061,.077),(-.828,1.436,.23,.214),
        (-.672,1.457,.325,.313),(-.516,1.398,.369,.389),(-.269,1.353,.394,.417),
        (-.051,1.347,.441,.42),(.251,1.335,.392,.407),(.472,1.366,.367,.397),
        (.691,1.365,.319,.383),(.839,1.304,.278,.322),(.948,1.322,.226,.266),
        (1.039,1.354,.174,.216)],col,26)
    for d in (-1,1):
        def ring(z,x,wide,length):
            return [(x+length*cos(a),wide*sin(a),z) for a in points(0,tau,23)[:-1]]
        g.rings([ring(1.537,d*.369,.256,.385),ring(1.772,d*.349,.252,.343),
                    ring(1.959,d*.33,.198,.26),ring(2.071,d*.356,.115,.142),
                    ring(2.103,d*.351,.059,.063)],col,True)
        for j in range(36):
            a=2.399*j
            x=d*.337+r.uniform(-.125,.129)
            g.cord([(x,.065*sin(a),2.011),(x+.039*cos(a),.087*sin(a),2.071),
                (x-.033,.116*sin(a),r.uniform(2.078,2.162))],
                [.024,.017,.001],r.choice(RUFF),6)
    for j in range(63):
        x=r.uniform(-.77,.771)
        d=-1 if j%2==0 else 1
        g.cord([(x,.19*d,1.119),(x+.024,.191*d,1.038),(x-.076,.119*d,.954+.027*cos(x*11)),
              (x-.086,.111*d,.887+.061*cos(j*8.381))],[.042,.032,.026,.002],r.choice((WOOL[1],col,WOOL[0])),7)
    return g

def bundle(i,d):
    g=Mesh()
    r=Random(i+13*d)
    base=PACKCLOTH[(i+2)%5]
    # Soft saddle and two crossed timbers carry the suspended panniers.
    def q(x,y,z):return V((x,d*y,z))
    g.ball(q(-.082,.36,1.556),(.651,.114,.38),base,22,11)
    for j in (-1,1):
        g.tube(q(.318*j,.178,1.878),q(.421*j,.461,1.313),.043,ASH[2],.036,9)
        g.tube(q(.413*j,.326,1.604),q(-.391*j,.209,2.018),.031,ASH[0],.026,9)
    g.tube(q(-.581,.289,1.843),q(.614,.283,1.839),.034,ASH[1],n=9)
    g.tube(q(-.012,.041,1.685),q(.092,.254,2.214),.039,ASH[1],n=9)
    g.tube(q(-.489,.235,1.789),q(.052,.168,2.032),.023,LINE,n=7)
    g.tube(q(.057,.241,2.169),q(.157,.556,1.871),.014,HEMP,n=7)
    g.cord([q(.229,.707,1.218),q(.241,.466,1.172),q(.19,.364,1.027),q(.159,.201,.918),q(.117,-.021,.878)],.028,RAWHIDE,8)
    g.cord([q(-.362,.551,1.218),q(-.327,.39,1.133),q(-.34,.238,.944),q(-.336,-.029,.912)],.03,HOBBLE,8)
    for j in range(5):g.hoop(q(.066,.188+.006*j,2.089+.013*j),q(0,.112,.23),.051,.01,HEMP,10)
    # Box with an overhanging lid tied down by two lines.
    g.box(q(-.066,.548,1.524),(.978,.414,.553),SALT if (i+d)%3 else base)
    for j in range(11):
        x=-.511+.091*j
        g.tube(q(x,.761,1.273),q(x,.761,1.794),.041,STRAW[j%4],n=7)
    for z in (1.269,1.771,1.834):
        g.box(q(-.063,.545,z),(1.044,.488,.048),ASH[2])
        g.box(q(-.063,.791,z),(1.053,.047,.055),ASH[0])
    for j,x in enumerate((-.557,-.322,.123,.436)):
        g.box(q(x,.789,1.538),(.047,.056,.608),ASH[1+j%2])
        for z in (1.318,1.721):g.ball(q(x,.822,z),(.014,.013,.013),METAL,7,4)
        if j not in (1,2):continue
        g.cord([q(x,.222,1.929),q(x,.432,1.883),q(x,.741,1.871),q(x,.848,1.81),
                q(x,.843,1.229),q(x,.367,1.211),q(x,.226,1.636)],.018,LINE,7)
        g.cord([q(x-.018,.418,1.869),q(x-.025,.794,1.867),q(x-.036,.824,1.225),q(x-.028,.316,1.225)],.011,HEMP,6)
    for j in range(4):
        z=1.376+j*.092
        g.tube(q(-.593,.823,z),q(.461,.823,z),.012,HEMP,n=7)
    if (i+d)%3==0:
        g.tube(q(-.504,.528,1.981),q(.365,.528,1.981),.121,base,n=18)
        for x in (-.371,.216):
            g.hoop(q(x,.528,1.981),X,.123,.014,HEMP,16)
    g.cord([q(-.68,.228,1.571),q(-.841,.211,1.347),q(-.921,.071,1.286)],.029,HOBBLE,7)
    return g

def fuzzy_neck(t,i,drift,tip):
    g=Mesh()
    col=WOOL[COATS[i%6]]
    # Cross-sections turn through the rising arc and meet the poll.
    neck=[(.583,1.391,.341,.336,-.094),(.795,1.321,.293,.318,-.131),
          (1.009,1.326,.239,.269,.212),(1.161,1.378,.214,.232,.653),
          (1.267,1.491,.201,.201,1.161),(1.299,1.68,.162,.167,1.593),
          (1.277,1.854,.145,.156,1.721),(1.208,2.01,.142,.143,1.928),
          (1.175,2.118,.123,.143,1.912)]
    def pos(j,a,k=0):
        x,z,w,r,b=neck[j]
        u=smooth(j,1,8)
        p=V((x-(r+k)*sin(b)*sin(a),(w+k)*cos(a),z+(r+k)*cos(b)*sin(a)))
        return p+u*tip
    g.rings([[pos(j,a) for a in points(0,tau,20)[:-1]] for j in range(len(neck))],col)
    r=Random(346+i)
    for j in range(382):
        u=r.uniform(.388,6.947)
        k=int(u)
        frac=u-k
        a=r.uniform(-3.123,.278)
        strand=lambda h:mix(pos(k,a,h),pos(k+1,a,h),frac)
        p=strand(-.028)
        reach=r.uniform(.013,.056)
        b=strand(reach)
        length=r.uniform(.183,.387)*(1.20-.076*u)
        w=V((.042*sin(4.641*t-i*.371-j*.153),.031*sin(t*5.581+j),0))*length
        d=V((r.uniform(-.129,.019),r.uniform(-.034,.034),0))
        width=.031+.014*cos(j*4.51)
        m=r.choice((RUFF[0],RUFF[0],RUFF[1],RUFF[2],RUFF[5],RUFF[4]))
        g.cord([p,b-.046*Z,b+d*.459-Z*length*.453+w,b+d*.873-Z*length*.75+w,b+d-Z*length+w*2],
               (width*.833,width,width*.803,width*.48,.001),m,5)
    # High collar and bell.
    for j in range(3):
        g.cord([pos(3,a,.069) + V((.015*j,0,.011*j)) for a in points(0,tau,29)[:-1]],
                 .018,HOBBLE if j!=1 else RAWHIDE,8,True)
    a=pos(3,-pi/2,.081)
    b=a+V((.031+.041*sin(3.44*t+i),.023*sin(4.17*t),-.386))
    g.tube(a,b,.017,LINE,n=7)
    g.lathe(b-Z*.055,[(.053,0),(.062,.011),(.052,.071),(.023,.091)],BRONZE,n=15)
    g.ball(b-Z*.058,(.017,.017,.022),BRASS,10,6)
    return g

def camel(i,p,angle=0.,speed=.856,start=0.,fine=True,size=1.):
    section("43  驼队  ·  Loaded camels")
    along=lambda t:tr(V(p)+rz(angle)@X*(speed*t),angle)
    body=place("出城的驼队",along,step=2)
    body.scale=(size,)*3
    coat=WOOL[COATS[i%6]]
    phase=i*.312
    def u(t):return (t+start)/size
    def bob(t):return motion(u(t),speed,phase,True)
    def tip(t):
        a=tau*(u(t)/1.98+phase)
        return V((.081*sin(a*2+.243),.086*sin(a+1.386),-.042*cos(2*a)))
    def head(t):
        a=tau*(u(t)/1.98+phase)
        return tr(V((1.24,0,HEIGHT))+tip(t),
                  rf(.021*cos(a),.044+.082*sin(a*2)+.103*sin(.961*u(t)+i*5.38),.127*sin(.867*u(t)+i*2.465)+.069*cos(a)))
    ob=camel_back(i).out("双峰",parent=body)
    move(ob,bob,2)
    tail(ob,i,True)
    hd=camel_head(i).out("驼首",parent=ob)
    follow(hd,head,every(2))
    shape_sequence("足掌与膝",body,every(1 if fine else 2),lambda t:walklegs(u(t),speed,phase,coat,True))
    shape_sequence("长颈披毛",ob,every(3 if fine else 5),lambda t:fuzzy_neck(u(t),i,bob(t),tip(t)))
    for d in (-1,1):
        basket=bundle(i,d).out("悬箱与结绳",parent=ob,bevel=.002)
        def sway(t):
            a=tau*(u(t)/1.98+phase)
            return tr((d*.012*sin(a+.573),.014*sin(a),d*.019*cos(a)),rf(.017*sin(a+1.51),.009*cos(a*2),.008*cos(a)))
        follow(basket,sway,every(2))
    def nose(t,d):
        return along(t)@((bob(t)+head(t)@V((.263,d*.128,-.21)))*size)
    def tie(t,d):
        return along(t)@((bob(t)+V((-.86,d*.178,1.347)))*size)
    return body,nose,tie

