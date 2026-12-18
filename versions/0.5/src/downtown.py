"""The last passages of the Song scroll. The wine shop, litters and
market crowd give way to a tree, a well and the last shop awning.
On the road, negative X leads towards the end of the painted surface.
"""
from direction import *
from paint import *
from players import human, hand, hold, point, state, stepping
import country, trades, travellers as trv, roadgear, town, milieu as env
import bazaar, junk, banks, spring, wharf, stride, roadside
from math import exp
OFFSET={'wine':0.,'counter':6.,'chairs':12.,'stalls':17.,'well':23.,'pail':28.,'avenue':33.}
Ceramic=mat('白釉','c2c0ab',.264)
Celadon=mat('青瓷','7f9a88',.214)
Cinnabar=mat('朱漆','8e3526',.322)
Amber=mat('浅琥珀','b68242',.211,.078)
Tea=mat('盏中','9d6334',.218,.072)
Ink=mat('墨书','29211b')
SLATE=family("铺地","948774 998772 8b7d6a 8f826c 7d7160",
             lambda k,c:texture(mat(k,c),(.5,1,1),9,.297,.0054))
STEP=H+.071
TABLE=H+.897
# In the full-resolution scan, the well and wine entrance are a little
# less than 2,800 pixels apart. The walk between is spatially continuous.
STAND=-6.082
GARLAND=0.
ELM=-34.681
WELL=-36.913

def ewer():
    g=Mesh()
    g.lathe(ORIGIN,[(.048,0),(.047,.009),(.042,.013),(.054,.027),(.076,.054),
        (.082,.093),(.076,.123),(.061,.148),(.037,.177),(.032,.208),(.035,.211),
        (.034,.228),(.043,.235),(.044,.241),(.038,.243),(.028,.238),
        (.016,.209),(.022,.145)],Ceramic,31)
    g.cord([(0,-.061,.068),(0,-.106,.081),(0,-.137,.142),(0,-.153,.198),(0,-.179,.225),
            (0,-.207,.238)],(.029,.024,.019,.016,.013,.011),Ceramic,13)
    g.tube((0,-.202,.237),(0,-.209,.239),.007,Tea,n=12)
    g.cord([(0,.055,.047),(0,.113,.043),(0,.147,.074),(0,.157,.101),(0,.157,.171),
        (0,.139,.212),(0,.093,.225),(0,.031,.195)],.016,Celadon,13)
    for z0,r in ((.021,.049),(.192,.034),(.227,.036)):
        g.hoop((0,0,z0),Z,r,.0044,Celadon,28)
    g.lathe((0,0,.239),[(.049,.002),(.047,.011),(.026,.018),(.025,.039),(.018,.047),(.001,.051)],Celadon,28)
    g.ball((0,0,.292),(.009,.009,.009),BRONZE,13,8)
    for i in range(8):
        a=i*pi/4
        g.cord([(.069*cos(a),.069*sin(a),.048),(.083*cos(a),.083*sin(a),.085),
               (.082*cos(a),.082*sin(a),.108),(.075*cos(a),.075*sin(a),.131)],.0016,Celadon,5)
    return g

def offer():
    t0=OFFSET[NAME]-6
    section("49  杯盘   ·   Under the canopy")
    x,y=STAND,4.883
    g=Mesh()
    z=TABLE-H
    # A narrow counter exactly level with the foot of the ewer.
    for d in (-1,1):
        for s in (-1,1):
            g.box((x+d*.931,y+s*.316,H+.426),(.093,.086,.864),POST[1])
            g.beam((x+d*.917,y+s*.316,H+.417),(x+d*.539,y+s*.316,H+.788),.067,FLAX[3])
        g.box((x,y+d*.332,H+.752),(2.048,.067,.151),LAC)
        g.box((x+d*.934,y,H+.19),(.068,.681,.072),HEART)
    for j in range(5):
        g.box((x,y+(j-2)*.162,TABLE-.038),(2.183,.159,.072),TEAK[(j+1)%5])
    g.box((x,y-.399,TABLE-.074),(2.197,.039,.109),LAC)
    # Repeated small cups in one row and folded cloth at the end.
    for j in range(5):
        u=x-.839+.213*j
        g.lathe((u,y-.196,TABLE),[(.036,0),(.04,.006),(.09,.014),(.093,.022),(.059,.016),(.003,.014)],Celadon,22)
        bazaar.bowl(g,(u,y-.196,TABLE+.015),.071,.063,Ceramic,26)
    for j in range(3):
        bazaar.bowl(g,(x+.66,y-.114,TABLE+.039*j),.147,.07,Celadon,30)
    town.crock(g,(x+.883,y+.119,TABLE),.142,.368,town.VATS[4],n=21)
    town.crock(g,(x-.881,y+.141,TABLE),.157,.392,town.VATS[2],True,n=22)
    for i in range(3):g.box((x-.488,y+.127,TABLE+.019+.038*i),(.257,.306,.038),DYE[10])
    # Cup that will be filled. Actor's local x points south.
    cup=V((.509,-.053,z))
    actor=V((x,y+.603,H))
    bowl=Mesh()
    bazaar.bowl(bowl,ORIGIN,.087,.074,Ceramic,34)
    for phi in points(0,tau,15)[:-1]:
        bowl.ball(V((.078*cos(phi),.078*sin(phi),.057)),(.005,.005,.005),Celadon,8,5)
    close=NAME=='counter'
    def enter(t):return .947*smooth(t+t0,-.323,2.689)
    def customer(t):
        return tr((x+1.461-enter(t),y-.673,H),pi-.144-.916*smooth(t+t0,.162,2.789))
    def serve(t):
        a=t+t0
        return mix(cup,V((.664,.255,z)),smooth(a,4.09,5.124))
    def lift(t):
        a=t+t0
        handoff=smooth(a,5.352,6.187)
        # One transform for the porcelain, liquid, and the two receiving
        # palms. At contact the vessel is stationary on the tabletop.
        tohost=tr(actor,-pi/2).inverted()@customer(t)
        held=tohost@V((.286,.017,1.181))
        return mix(serve(t),held,handoff)+Z*.048*sin(pi*handoff)
    def touch(t,side,owner):
        a=t+t0
        if not close:
            return hand((.41,-.273,z+.043) if owner else (.294,side*.209,.996))
        r=.0674
        if owner:
            offer=ramp(a,3.246,4.073,5.111,5.604)
            normal=V((-.288,-.958,0))
            axis=V((.958,-.288,0))
            p=mix(V((.408,-.292,z+.055)),serve(t)+Z*.0412+normal*(r+.020),offer)
            p+=Z*.059*sin(pi*offer)+V((-.167,.072,.006))*smooth(a,5.121,5.675)
            return p,'teabowl',(normal,axis,r,1.-offer)
        reaching=smooth(a,4.786 if side==1 else 4.41,5.326)
        caught=smooth(a,5.106,5.388)
        stay=ramp(a,2.643,3.073,3.698,4.492) if side==1 else 0.
        order=.841*ramp(a,-.062,.641,1.23,1.877) if side<0 else 0.
        shift=.055*sin((enter(t)/.947)*tau)*side
        walk=ramp(a,-.421,.038,1.665,2.496)
        angular=stay*1.21-.88*walk*(1.-order)+.371*order
        normal=V((0.,side,0.))
        axis=V((cos(angular),0.,sin(angular)))
        centre=customer(t).inverted()@tr(actor,-pi/2)@lift(t)
        rest=V((.171+stay*.152+order*.104+shift,side*(.257-.075*stay-.091*order),
               .924-.119*walk+.388*stay+.324*order+.043*sin(6.1*a)*stay))
        p=mix(rest,centre+Z*.0412+normal*(r+.02),reaching)
        p+=Z*.105*sin(pi*reaching)
        return p,'teabowl',(normal,axis,r,1.-caught)
    g.out("漆边小案",(0,0,0),bevel=.0017)
    bazaar.parasol((x-1.392,y+.357,H),1.827,3.127,3,n=31,tilt=-.071)
    spout=V((0,-.207,.238))
    def gesture(t):
        a=t+t0
        progress=ramp(a,.352,1.921,3.954,5.623)
        tilt=.982*ramp(a,1.391,2.583,3.517,4.533)
        return progress,tilt
    def pot(t):
        a=t+t0
        u,k=gesture(t)
        q=rx(k)
        # Rotate at the tip after the lift, with the stream landing in the cup.
        landing=V((.51,-.016,1.194+.008*cos(2.838*a)))
        p=mix(V((.474,.317,z)),landing-q@spout,u)+Z*.057*sin(pi*u)
        return tr(p,q)
    def server(t):
        a=t+t0
        u,k=gesture(t)
        return state(t,height=.808,yaw=.171-.324*u+.689*smooth(a,4.63,5.784),
            pitch=.461+.113*u-.44*smooth(a,4.513,5.891),lean=.219+.103*u+.109*ramp(a,4.112,5.063,5.17,5.794),
            turn=.364*ramp(a,4.203,4.967,5.122,5.738),
            hands={1:hold(pot(t)@V((0,.157,.134)),rx(k)@Z),-1:touch(t,-1,True)})
    frames=every(1 if close else 5)
    host=human(7651,actor,-pi/2,dye=DYE[9],hat='scarf',name='案前执壶',role='street',
               beard=0,pose=server,frames=frames,fine=close)
    transfer=bowl.out('白瓷盏 · 递与接',parent=host)
    follow(transfer,lambda t:tr(lift(t)),frames)
    po=ewer().out('执壶',parent=host)
    follow(po,pot,frames)
    def pour(t):
        a=t+t0
        g=Mesh()
        hi=pot(t)@spout
        f=smooth(a,2.258,3.954)
        low=lift(t)+Z*(.027+.031*f)
        # First and last free drops take ~0.22 s from lip to surface.
        begin=clamp((a-3.788)/.223)
        end=clamp((a-1.996)/.223)
        radius=.0054*ramp(a,1.996,2.102,3.786,4.011)
        def column(u):
            u=mix(begin,end,u)
            return mix(hi,low,.193*u+.807*u*u)+V((.002*sin(19.*u-31*a),-.029*u*(1.-u),.0))
        if radius<.00001:
            path=[lift(t)+V((0,0,.015+.004*u)) for u in points(0,1,20)]
        else:path=[column(u) for u in points(0,1,20)]
        g.cord(path,[max(.0001,radius)*(.79+.352*(1.-u)) for u in points(0,1,20)],Amber,9)
        g.tube(low-Z*.007,low,.031+.042*f,Tea,n=29)
        return g
    shape_sequence("杯中落水",host,frames,pour)
    def visitor(t):
        a=t+t0
        return stepping(t,enter(t),weight=ramp(a,-.475,.512,1.983,2.693),
           span=.947,running=False,yaw=-.106,pitch=.291,
           reach=.071+.262*ramp(a,4.327,5.232,5.394,6.145),
           hands={d:touch(t,d,False) for d in (-1,1)})
    patron=human(7662,dye=DYE[11],hat='cap',name='案前驻足',role='robe',pose=visitor,frames=frames,fine=close)
    follow(patron,customer,frames)

LAC=mat('木漆','793321',.379)


def surface(cut=False):
    section("21  城中   ·    A broad street")
    g=Mesh()
    if cut:
        # Separate excavation. The well shaft has no planar ground
        # underneath the holes. The water sits below the street.
        for l,r,b,t in [(-144,WELL-1.403,-77,101),(WELL+1.403,113,-77,101),
                      (WELL-1.405,WELL+1.405,-77,5.091-1.413),
                      (WELL-1.405,WELL+1.405,5.091+1.413,101)]:
            g.box(((l+r)/2,(t+b)/2,H-1.571),(r-l,t-b,3.139),env.GRAIN)
    else:g.box((0,0,H-1.571),(260,193,3.139),env.GRAIN)
    g.out("路面")
    g=Mesh()
    r=Random(9732)
    for j in range(317):
        x=r.uniform(-54,23)
        y=r.uniform(-5.387,2.836)
        a=r.uniform(.011,.086)
        if abs(y)>1.7 and j%3:
            g.ball((x,y,H-.028),(a,.55*a,.044),r.choice(SLATE),7,4,(0,-.11,x),False)
    g.out("土石")
    light('day',sun=(-12.1,-12.91,16.23),power=.947 if NAME=='counter' else 1.,fog=129.,start=9.,fill=1.631 if NAME=='counter' else 1.086,mirror=False)

def crowd_south(t,wide):
    # Streams leave the near verge open to litters and the customers.
    trades.crowd(-55.,41.,[(1.754,1),(.713,-1),(-2.776,1)],7881,t0=t-11,
                 spacing=4.364,load=True,omit=(7892,8000,8107))
    if wide:trades.crowd(-67,34,[(-3.885,-1),(2.817,-1)],8062,t0=t-11.,spacing=4.792,load=False)
    for i in range(2):
        x=2.985+4.301*i-.837*(t-12)
        trv.litter(7816+i*2,(x,-1.187,H),pi,.837,t-.789*i,False,NAME=='chairs')
    # Two sedan chairs pass travelling in the same direction.
    trv.porter(7659,(-3.708+.951*(t-12),-.113,H),0,.951,t,2,NAME=='chairs',1.04)
    trv.porter(7667,(-7.541+.946*(t-12),-.085,H),0,.946,t,1,NAME=='chairs',.948)
    env.walker((13.484-.847*(t-12),-1.38,H),pi,.847,7726,.976)
    env.walker((10.823-.836*(t-12),-1.307,H),pi,.836,7756,.953)
    # Goods laden on an animal in the direction of the gate, to the
    # west of the threshold where we last saw the camel drivers.
    if t<18:
        trv.donkey(23,(6.113+.882*t,-.014,H),0,speed=.882,start=t,loaded=True)
        trv.drover(7714,(4.335+.882*t,-.089,H),0,.882,t,False,False)
        roadgear.barrow((-26.447+.827*t,-.038,H),0,.827,7896,t,False)
    
def southern_row():
    trades.block(-68,43,-8.613,-1,near=False)
    for j,x in enumerate((-57,-48.97,-53.512,-23.817,-18.861,-8.943,1.765,12.678,24.763)):
        if j in (1,2,4,6):
            env.will(x,-6.537,H,.978,8+j,.412*j,.479)
        else:country.elm(x,-6.433,H,119+j,1.243,False,.304)
    for i,x in enumerate((-39.812,-31.04,-24.756,-20.431,-15.905,-5.321,6.384,9.881,14.58)):
        trades.stand(x,-5.88,(i+2)%7,103+i,i in (1,2,4,6,7),True,buyer=i%2==0)

def tavern():
    section("18  正店   ·   Wine shop")
    # Twin storeys, small wings either side of the taller middle block.
    town.building(0,12.891,0,6.094,4.411,5,2,3,2)
    for s in (-1,1):
        town.building(s*9.012,12.51,0,2.672,3.742,2,1,1,2)
    trades.entrance(0,4.879,True)
    g=Mesh()
    for s in (-1,1):
        for j in range(12):
            z=H+2.576+.062*j
            y=5.878+.227*j
            g.box((s*2.377,y,z),(2.048,.264,.063),TEAK[(j+1)%5],(.268,0,0))
        for k in (1.388,3.298):
            g.tube((s*k,5.975,H),(s*k,5.975,H+2.676),.106,POST[2],.092,12)
            g.beam((s*k,5.925,H+2.483),(s*k,8.631,H+3.222),.103,TEAK[1])
        for j in range(4):
            y=6.578+j*.416
            town.crock(g,(s*4.521,y,H),.21,.562,town.VATS[(j+s)%5],True,n=17)
    g.out("店内连廊")
    offer()
    for j,(x,y,a) in enumerate(((-1.233,4.024,.989),(-.307,3.772,1.331),(.438,4.933,-2.849),
          (-.883,5.938,-1.273),(2.05,5.921,-1.512),(-3.934,5.629,-2.61),(2.538,3.729,2.403),
          (1.869,4.131,-.96),(1.811,3.089,.733),(5.829,3.018,2.807))):
        if NAME=='counter' and j==5:x+=.514;y+=.896
        env.extra((x,y,H),a,.989-.062*cos(j),7739+j,j%3!=0,j%4==2)
    for j,x in enumerate((-18.228,-15.741,-12.077,-9.025,5.49,9.803,13.728,19.099,23.401)):
        trades.stand(x,4.992,(1,0,4,5,2,6,4,0,3)[j],j+125,j in (1,3,6,7),buyer=j%3==1)
    g=Mesh()
    for x,y in ((3.382,3.427),(-2.889,3.621),(6.918,5.903),(7.781,5.379)):
        for i in range(2):
            bazaar.basket(g,(x+.171*i,y+.468*i,H),.277,.508,-1,True,2)
    g.out("楼前柳筐")
    for j,(x,y) in enumerate(((-22.06,6.937),(-13.267,5.72),(-7.816,6.372),(7.277,6.115),
                      (16.337,5.834),(20.942,6.951),(30.362,6.481))):
        if j in (1,3,5):country.elm(x,y,H,74+j,1.132,True,.492)
        else:country.pollard(x,y,H,103+j,1.313,j*1.337,False)
    for j,x in enumerate((-17.416,-14.698,-10.827,7.641,11.643,18.74)):
        banks.goods(x,6.943,.337*j,j%5)

def shop_scene(wide=True):
    surface()
    t=OFFSET[NAME]
    trades.block(-61,57,8.412,1,gap=((-11.711,11.716),),near=wide)
    if wide:southern_row()
    tavern()
    crowd_south(t,wide)

def wine():
    shop_scene(False)
    camera(path((0,12.282,-5.412,H+2.357),(3.12,7.547,-10.768,H+4.144),(6,1.618,-13.77,H+5.431)),
         line((.571,4.116,H+1.863),(-.349,5.219,H+3.986)),number(36.283,35.633),6.756)

def counter():
    shop_scene(False)
    camera(path((0,-7.248,2.747,H+1.523),(2.1,-6.667,3.396,H+1.412),
               (3.926,-6.31,3.468,H+1.356),(6,-6.971,2.107,H+1.662)),
        path((0,-6.213,4.902,H+1.211),(2.14,-5.977,4.999,H+1.167),
             (3.62,-5.961,4.947,H+1.151),(6,-5.63,4.917,H+1.257)),
        channel((0,42.3),(2.75,45.261),(4.133,44.197),(6,43.197)),3.21)

def chairs():
    shop_scene(False)
    camera(line((-1.647,-6.441,H+1.819),(.637,-8.289,H+2.937),.164),
        lambda t:(3.716-.717*t,-1.239,H+.944),number(34.518,31.182),5.326)


import wellside
def tablet():
    section('53  井旁铺面  ·   West end')
    # One small sign, four characters written from right to left as in S01.
    font=bpy.data.fonts.load(str(ROOT/'assets'/'Tablet.otf'))
    font.pack()
    g=Mesh()
    x,y=-43.248,6.969
    for d in (-1,1):
        g.tube((x+2.713*d,y,H),(x+2.713*d,y,H+3.57),.144,POST[3],.127,14)
        g.lathe((x+2.713*d,y,H),[(.218,.0),(.216,.119),(.18,.162),(.164,.284)],STONE[1],n=12)
        g.tube((x+2.713*d,y-.921,H+3.204),(x+2.713*d,y+3.27,H+3.873),.116,FLAX[3],n=9)
        g.beam((x+2.713*d,y,H+2.22),(x+2.713*d,y+1.103,H+3.403),.121,POST[1])
        g.beam((x+2.713*d,y,H+2.49),(x+2.077*d,y,H+3.214),.081,POST[1])
    g.box((x,y,H+3.117),(6.229,.186,.221),HEART)
    g.box((x,y+.11,H+3.428),(6.219,.16,.099),HEART)
    for i in range(41):
        u=x-3.196+.161*i
        g.tube((u,y-.886,H+3.288),(u,y+3.29,H+3.942),.079,TILE[1],n=8)
        g.tube((u,y-.887,H+3.288),(u,y-.939,H+3.288),.083,TILE[2],n=11)
        g.tube((u,y-.921,H+3.288),(u,y-.948,H+3.288),.039,TILE[3],n=11)
    g.slab((x,y-.889,H+3.261),(x,y+3.282,H+3.93),6.673,.127,TILE[2])
    for j in range(4):
        pp=V((x+(1.5-j)*1.047,y-.238,H+2.718))
        g.box(pp,(.897,.11,.844),HEART)
        g.box(pp-Y*.071,(.821,.032,.768),PAPER)
        for d in (-1,1):g.cord([pp+V((d*.329,0,.386)),pp+V((d*.304,.21,.656))],.017,LINE,7)
        letter='趙太丞家'[j]
        curve=bpy.data.curves.new('字 · '+letter,"FONT")
        curve.body=letter
        curve.font=font
        curve.align_x="CENTER"
        curve.align_y="CENTER"
        curve.resolution_u=4
        curve.size=.617*2.65
        curve.extrude=.003
        curve.materials.append(Ink)
        obj("匾额 · "+letter,curve,pp-Y*.104,r=(pi/2,0,0))
    # Compound wall behind the well. Shallow pitched cap and tile rolls.
    for i in range(9):
        x0=-39.879+i*1.244
        g.box((x0,9.1,H+1.537),(1.245,.474,3.073),town.LINEN)
        g.box((x0,9.097,H+.255),(1.233,.507,.509),SLATE[i%5])
        if i%3==0:g.box((x0-.548,9.057,H+1.623),(.253,.598,3.246),ROCKSHADE)
    g.box((-34.769,9.083,H+3.196),(11.511,1.244,.183),TILE[3])
    for j,u in enumerate(points(-40.767,-29.096,72)):
        g.tube((u,8.41,H+3.22),(u,9.231,H+3.374),.082,TILE[1],n=7)
        g.tube((u,9.219,H+3.373),(u,9.787,H+3.246),.083,TILE[3],n=7)
    g.tube((-40.878,9.229,H+3.392),(-28.971,9.229,H+3.392),.122,TILE[2],n=7)
    wharf.tea_table(g,-43.043,8.231,rot=pi/2)
    g.out('檐下店招与粉墙',bevel=.002)
    for j,(x,y) in enumerate(((-43.98,8.001),(-44.798,7.473),(-41.983,7.779),(-42.034,5.181))):
        env.extra((x,y,H),-.368-j*1.048,.965,8463+j,True,False)
    town.building(-43.763,12.164,0,3.616,3.126,3,1,5,2)
    town.building(-35.461,13.934,0,4.582,3.991,3,1,1,2)
    country.elm(-33.909,7.891,H,67,1.612,True,.39)
    env.will(-40.319,7.371,H,.946,3,-1.711,.452)
    country.pollard(-46.439,5.341,H,81,1.293,.248,False)

ROCKSHADE=texture(mat("墙身","918477"),(1,1,4.82),4,.243,.007)
def small_fair():
    t0=OFFSET[NAME]-17
    # Three staggered shades over a small gathering, its members wider
    # apart on the near side where a bearer threads his way through.
    section("23  伞下   ·  A crowd")
    for j,(x,y,h) in enumerate(((-30.670,5.183,3.076),(-27.736,5.727,3.349),(-25.267,4.946,2.92))):
        bazaar.parasol((x,y,H),1.93,h,(3,1,2)[j],n=29,tilt=-.069+.062*j)
    for j,x in enumerate((-31.117,-28.667,-24.542,-21.499,-17.317,-15.041,-11.262)):
        trades.stand(x,4.319+.171*cos(j),(4,1,0,5,6,1,2)[j],j+146,j in (4,6),False,False,j in (0,3,4))
    for j,(x,y,face) in enumerate(((-30.439,3.241,1.198),(-29.434,3.163,1.016),(-28.657,3.201,1.541),
         (-29.613,2.323,1.133),(-30.437,2.416,.981),(-30.993,2.723,.814),(-28.83,2.274,1.398),
         (-26.672,3.307,2.719),(-26.069,3.419,2.717),(-25.742,2.428,1.973),(-24.843,3.342,1.76),
         (-22.671,2.97,1.433),(-22.61,3.681,1.476),(-21.793,2.259,1.364))):
        env.extra((x,y,H),face,.964+.039*sin(j*2.2),8298+j,j%3!=1,j in (1,12),None,False)
    def speak(t):
        u=t+t0
        p=ramp(u,-.267,.653,1.476,2.874)
        trace=ramp(u,.643,1.656,2.149,3.224)
        return state(t,yaw=.831*sin(.952*u),lean=.096+.064*p,turn=.186*p-.11*trace,pitch=.031+.097*cos(1.731*u),
            hands={1:point((.282+.128*p,.277+.18*p-.231*trace,.937+.364*p),(.791,.649-.593*trace,.119-.239*p)),
                   -1:hand((.324,-.199,1.021+.114*p+.063*sin(2.171*u)))})
    close=NAME=='stalls'
    human(8272,(-27.622,3.576,H),-pi/2-.188,role='robe',name="伞下说话",hat='cap',
             pose=speak,frames=every(3 if close else 7),dye=DYE[7],fine=close,beard=2)
    # Transfer weight and move one foot first, then the other. Until
    # their respective swing phase, both soles remain planted.
    def out(t):
        a=t+t0
        return .516*smooth(a,1.078,2.536)
    def listen(t):
        a=t+t0
        p=out(t)
        turn=ramp(a,.327,1.46,4.579,5.966)
        feet={}
        for d in (-1,1):
            b=smooth(a,1.091 if d==1 else 1.692,1.814 if d==1 else 2.473)
            feet[d]=(.105*b+.043*d,.117*d+.516*b-p,.074*sin(pi*b),.052*sin(pi*b),0,-.233*b)
        wave=ramp(a,1.869,2.478,3.369,4.171)
        along=ramp(a,2.302,3.301,3.916,4.311)
        palm=mix(V((.284,-.243,.987+.097*turn)),V((-.041-.259*along,-.593+.237*along,1.291-.111*along)),wave)
        return state(t,lean=.084,turn=-.688*turn,yaw=-1.195*turn-.267,pitch=.087,
            hands={1:hand((.234,.198,1.091+.086*turn)),-1:hand(palm)},
            height=.811-.058*sin(pi*p/.516),feet=feet)
    man=human(8281,hat='hair',role='street',dye=DYE[12],name="回首让路",
            pose=listen,frames=every(2 if close else 5),fine=close)
    move(man,lambda t:(-27.782-out(t),1.532+.046*out(t),H),2)
    man.rotation_euler.z=pi/2
    trv.porter(8285,(-24.314-.978*t0,.792,H),pi,.978,t0,1,close,.962)
    trv.donkey(31,(-14.702-.869*t0,-.856,H),pi,height=.914,start=t0,speed=.869,loaded=False,rider=True)
    env.walker((-17.716-.869*t0,-.779,H),pi,.869,8261,.967)

def city_road():
    t=OFFSET[NAME]-17
    trades.crowd(-60,13,[(-2.077,1),(-3.138,-1)],8632,t0=t-6,spacing=3.723,load=True)
    for j,x in enumerate((-18.992,-15.386,-10.729,-4.722,-.531)):
        env.walker((x-.835*t,.923,H),pi,.835,8657+j,.931,carrying=j%3==0)
    for j,x in enumerate((-52.341,-47.158,-43.246,-37.882)):
        env.walker((x+.898*t,-.033,H),0,.898,8667+j,.938,carrying=j%3==0)
    trv.porter(8643,(-48.674+.874*t,-1.013,H),0,.874,t,0,False,.958)
    if NAME=='avenue':
        roadgear.wagon(5,(-17.498,-.271,H),pi,.688,-.003,t,False,False)
        trv.litter(8706,(-49.612,-1.024,H),0,.809,t,False,False)
        trv.litter(8708,(-54.239,-1.029,H),0,.809,t,False,False)
    env.extra((-39.538,2.937,H),-.677,.924,8694,True,False)
    env.extra((-38.716,2.514,H),2.579,.997,8695,True)
    env.extra((-32.719,3.166,H),-2.117,.971,8701,True)
    env.extra((-33.103,2.431,H),1.481,.991,8702,True)
    env.extra((-10.317,2.373,H),2.419,.914,8704,True)

def city():
    surface(True)
    wide=NAME in ('avenue','stalls')
    trades.block(-84.,32.,8.873,1,gap=((-47.241,-29.794),),near=True)
    if wide:southern_row()
    tablet()
    wellside.paving()
    wellside.people(OFFSET[NAME]-23.)
    if NAME!='pail':small_fair()
    if wide:city_road()
    if NAME in ('well','stalls'):
        # The reverse angle at the well looks down the avenue. Keep its
        # opposing side, approach and distant shoppers in that field.
        t=OFFSET[NAME]-17.
        if NAME=='well':
            env.street(-82.,-43.,-6.916,H,-1,False,False)
            for j,x in enumerate((-52.341,-47.158,-43.246)):
                env.walker((x+.898*t,-.033,H),0,.898,8667+j,.938,carrying=j%3==0)
            trv.porter(8643,(-48.674+.874*t,-1.013,H),0,.874,t,0,False,.958)
            trades.crowd(-67,-46,[(-2.077,1),(-3.138,-1)],8764,t0=t-6,spacing=4.893,load=True)
        env.brushline(-89.,6.857,H,5,4.331,1)
        for j,x in enumerate((-61.182,-56.272,-49.614)):
            trades.stand(x,4.07-.232*cos(j),j+1,268+j,j!=1,False,buyer=True)
        for j,x in enumerate((-77.838,-64.553,-51.231)):
            country.pollard(x,-4.27,H,172+j,1.381,1.163*j,False)
        town.building(-81.214,1.392,pi/2,4.711,2.917,2,2,4,1)
    if NAME=='avenue':
        env.street(-92,54,32.617,H,1,False,False)
        for i,x in enumerate((-69.1,-58.991,-52.341,-10.281,-7.17,3.742,12.691,22.733)):
            country.pollard(x,6.646,H,135+i,1.33,1.411*i,False)
    if NAME=='stalls':
        env.street(-85,47,38.726,H,1,False,False)
        
def stalls():
    city()
    camera(path((0,-21.778,-6.431,H+3.052),(3.1,-24.573,-3.224,H+1.95),
                (6,-27.454,-2.277,H+1.519)),
           path((0,-27.452,3.547,H+1.624),(3.034,-27.781,2.416,H+1.299),
              (6,-28.12,2.487,H+1.211)),number(43.917,46.718),4.16)
    
def well():
    city()
    camera(path((0,-39.527,-2.681,H+3.964),(2.817,-38.314,-1.34,H+3.842),(5,-37.221,.311,H+3.389)),
           line((-36.897,5.168,H+1.011),(-36.449,4.924,H+.804)),number(43.67,41.679),6.322)
    
def pail():
    city()
    camera(path((0,-37.729,2.517,H+1.378),(2.293,-37.159,2.384,H+1.095),(5,-36.612,2.003,H+.952)),
        path((0,-36.162,4.424,H+.577),(1.333,-35.929,4.394,H+.597),
             (2.404,-35.557,4.106,H+.607),(3.893,-35.376,3.949,H+.411),
             (5,-35.361,3.934,H+.397)),number(46.741,42.171),5.036)
    
def avenue():
    city()
    camera(path((0,-38.626,-.742,H+2.809),(3.31,-38.497,-5.117,H+6.597),
              (6.611,-38.028,-11.592,H+11.417),(9,-37.241,-15.244,H+14.817)),
         path((0,-37.649,5.571,H+.881),(4.,-36.368,4.875,H+.998),
               (9,-34.936,4.117,H+1.877)),number(36.52,28.471),9.309)

