"""Locations for the nine new scenes. All actors stand on Z=H.
The umbrella with the gourd and two cups belongs to the woman at the bridge.
"""
from direction import *
from paint import *
import milieu as env, country, outskirts, bazaar, trades, town, fleet
from kinetic import bob
from redfish import RED, GOLD, GREEN
from players import state, human, point, hand

def floor_plane(m):
    g=Mesh()
    g.box((0,0,H-.132),(128,128,.26),m)
    g.out('路 · 夯土')

def tiny():
    # An insert at ground level. The alternating legs are two tripods.
    section('04  脚下 · 蚂蚁')
    ground=V((-.12,-.41,H+.002))
    r=Random(7820)
    g=Mesh()
    for i in range(460):
        x,y=r.uniform(-.14,.144),r.uniform(-.09,.09)
        if abs(y)<.008:continue
        size=r.uniform(.00032,.0019)
        g.ball(ground+V((x,y,-size*.31)),(size,size*1.3,size*.95),r.choice(country.SAND),6,4)
    for x,y,a in ((.028,-.025,.08),(-.05,.026,-.36),(-.063,-.019,.29)):
        q=ground+V((x,y,0))
        m=rz(a)
        g.shard(q+m@V((-.021,0,.001)),q+m@V((0,.008,.004)),q+m@V((.029,0,.002)),
                q+m@V((0,-.008,.004)),country.STALKS[0])
        g.tube(q+m@V((-.023,0,.002)),q+m@V((.025,0,.002)),.0005,BAMBOO)
    g.out('土粒与落叶')
    for j in range(3):
        def model(t):
            h=Mesh()
            d=t-12.46
            phase=d*25+j*1.31
            v=V((0,0,.00325+.00019*cos(phase*2)))
            h.ball(v+X*.0044,(.0021,.0021,.00192),INK,13,9)
            h.ball(v,(.0027,.00162,.00163),BLACK)
            h.ball(v-X*.0054+Z*.00075,(.00347,.00253,.00259),INK,14,8)
            for s in (-1,1):
                for i in range(3):
                    p=phase+(pi if s==1 else 0)+pi*i
                    k=v+V((.0017*(i-1),.00063*s,-.0005))
                    foot=V((.0056*(i-1)+.0026*cos(p),s*.0063,.00032+.0014*max(sin(p),0)))
                    h.cord([k,(k+foot)*.5+Z*.0021,foot],(.00054,.00036,.00022),INK,6)
                h.cord([v+X*.005,v+V((.007,s*.002,.003)),v+V((.01,s*.0035+.001*cos(phase),.0014))],.00019,BLACK)
            if j==1:
                h.ball(v+X*.009+Z*.0006,(.004,.0018,.0019),GOLD,14,9,(0,-.48,0))
            return h
        frames=range(280,318)
        a=shape_sequence('蚁 · '+str(j),None,frames,model)
        for f in frames:
            u=seconds(f)-12.46
            key(a,f,location=ground+V(((j-1)*.039+u*.045,.0024*sin(4*u+j),.00021)),rotation_euler=(0,0,.19*cos(4*u+j)))
        linear(a)

def outskirts_set():
    light('breeze',sun=(6,-9,7.8),fog=105,fill=1.045)
    floor_plane(country.MEADOW[2])
    country.lane(-23,24,0,wide=2.87)
    for i,x in enumerate((-17.,-10.,-3.7,4.87,11.8,19.2)):
        outskirts.fieldhouse(x,7.13+1.7*(i%2),.11*sin(i),2.66,2.44,2.43)
        outskirts.fence(x-3.07,3.38+.29*(i%2),4.67,-pi/2+.044)
        if i%2:country.pollard(x-1.95,2.16,i=i+7,sc=1.08)
        else:country.elm(x-.6,2.52,i=i+9,sc=1.03)
    env.brushline(-23,11,H,13,3.78)
    env.walker((-5.3,2.13,H),0,.79,9288,.946,True)
    env.walker((9.,1.56,H),pi,.871,9291,.978,False,hat='straw')
    if NAME=='ant':
        tiny()
        g=Mesh()
        bazaar.basket(g,(-1.59,.51,H),.244,.35,1,True,1)
        g.out('篱旁竹筐')

def table(x,y,height=.78,coin=False):
    g=Mesh()
    for s in (-1,1):
        for t in (-1,1):
            g.box((x+s*.59,y+t*.212,H+height*.5),(.064,.064,height),POST[3])
        g.box((x+s*.59,y,H+height*.38),(.048,.48,.044),FLAX[1])
        g.box((x,y+s*.23,H+height-.082),(1.31,.037,.084),FLAX[2])
    for i in range(4):
        g.box((x,y+(i-1.5)*.15,H+height-.025),(1.504,.149,.05),FLAX[(i+2)%5])
    g.out('小案 · 榆木',bevel=.003)
    g=Mesh()
    for j in range(2):
        p=V((x+(-.57 if coin else -.16)+.186*j,y+.061*j+.086,H+height))
        bazaar.bowl(g,p,.075,.064,bazaar.KILN[0 if j==0 else 1],28)
        g.tube(p+Z*.045,p+Z*.049,.063,HEART,n=28)
    if not coin:
        g.lathe((x+.47,y+.06,H+height),[(.103,0),(.114,.031),(.143,.17),(.136,.239),(.073,.294),(.054,.302),(.057,.356),(.069,.38)],GREEN,28)
        g.lathe((x+.47,y+.06,H+height+.37),[(.078,0),(.045,.026),(.021,.043),(.021,.068)],HEART,28)
        g.hoop((x+.47,y+.06,H+height+.356),Z,.064,.009,GOLD)
    g.out('茶盏 · 水罐')

def willow_lane():
    light('breeze',sun=(-7.11,-9.2,9.46),fog=103.,fill=1.045)
    floor_plane(country.MEADOW[3])
    g=Mesh()
    g.box((0,0,H-.031),(3.78,82,.06),country.PATH)
    g.out('小路 · 穿林')
    r=Random(6387)
    g=Mesh()
    for sign in (-1,1):
        for j in range(200):
            x=sign*r.uniform(1.87,3.8)
            country.weeds(g,V((x,r.uniform(-4,15),H)),r,.131,r.uniform(.1,.42),j%3==2,n=13)
        for i in range(6):
            x=sign*(2.9+.36*sin(i*1.83))
            y=i*4.216-.148+sign*.731
            if (i+sign)%3==0:env.will(x,y,H,1.074,i,i+.4,.551)
            else:country.pollard(x,y,i=i+9+sign,sc=1.17,angle=sign*.52+i)
        outskirts.fieldhouse(sign*8.26,10.93,-sign*.3,3.63,3.48,2.71)
    g.out('柳下 · 新草')
    env.brushline(-26,26,H,16,3.67)
    env.walker((.63,14,H),-pi/2,.677,9246,.967,True)
    env.walker((-.83,18,H),-pi/2,.843,9247,.922,hat='straw')
    env.tree((-1.9,18.5,H),1.16,16,True)
    env.tree((.4,24.91,H),1.71,17)
    env.petals(region=(-1.9,1.9,1.6,6.7),height=3.83,n=20)

def jetty():
    light('day',sun=(-6,-8,9),fill=1.09)
    env.sea(-24,26,1,32,.38,4.73,.66)
    env.bank(3.26,-1,H)
    env.bank(28.,1,H)
    env.street(-46,45,34.,H,1,False,False)
    for j,x in enumerate((-21,-10,1,10,19)):
        env.tree((x,31,H),1.43,j+6)
    for j,(x,y,k,l,b) in enumerate(((-6.6,6.6,'mat',9.04,2.11),(7.76,7.28,'cabin',10.2,2.61),(.54,22.51,'grain',12.63,3.1))):
        o=fleet.build_hull(l,b,k,j+3).out('岸边 · 河船')
        bob(o,(x,y,0),1.61+.094*j,j)
    env.ferry(8.,15.7,1.27,-1,1.77)
    for j,x in enumerate((-3.5,3.5,-7.1,7.1)):
        trades.stand(x,1.4,j+1,j+9,buyer=False)
    table(1.89,1.238)
    bazaar.parasol((2.29,1.677,H),1.3,2.86,5)
    env.walker((7.2,2.51,H),pi,.83,9289,.967,False)
    env.walker((-11.57,1.92,H),0,.91,9291,.9,False,hat='straw')
    country.pollard(-2.64,2.98,i=41,sc=1.23)
    env.extra((-1.97,.85,H),1.25,.918,9293,True)

def market():
    city=NAME in ('sale','again')
    light('day' if not city else 'late',sun=(-5.8 if city else -3.2,-8.5,9.6 if not city else 6.9),fill=1.115, fog=118.)
    floor_plane(env.GRAIN)
    env.street(-35,38,8.63,H,1,True,False)
    env.brushline(-35,18,H,18,4.35)
    for j,x in enumerate((-15,-11,-7.7,-4.2,-.6,3.22,6.79,10.,13.45)):
        trades.stand(x,5.76,(4,1,2,7,2,1,5,3,4)[j],j+15,shade=j%3!=0)
    for j,x in enumerate((-16.,-9.,-2.74,5.2,11.6)):
        if j%2:env.will(x,6.52,H,1.136,j,j+.4,.62)
        else:country.elm(x,7.1,i=12+j,sc=1.15)
    r=Random(146)
    for j,(y,d) in enumerate(((2.61,1),(3.68,-1))):
        for i in range(10):
            x=(i-3.13)*3.437
            if NAME=='answer' and -17 < x*d < -3:continue
            env.walker((x*d,y,H),0 if d==1 else pi,r.uniform(.754,1.075),9310+20*j+i,r.uniform(.87,1.025),i%4==3,hat='straw' if i%5==2 else None)
    if city:
        trades.entrance(-4.,8.26,True)
        if NAME=='sale':
            table(.14,-.527,.74,True)
            bazaar.parasol((-2.979,.55,H),1.347,2.85,0)
        if NAME=='again':
            trades.stand(-3.8,1.21,3,7,buyer=False)
            trades.stand(3.96,.973,1,13)
        return
    if NAME=='other':
        bazaar.parasol((.97,.942,H),1.427,2.836,3)
        trades.stand(1.84,.432,4,47,False,buyer=False)
        trades.stand(-3.61,1.397,7,48,True,buyer=False)
        return
    # The same red umbrella and jug in all three visits. Its near side
    # is left clear for the close-ups of the drummer at the counter.
    bazaar.parasol((-1.458,1.068,H),1.446,2.84,3)
    table(-.617,.914,.834)
    trades.stand(-3.71,.166,1,8)
    for j in range(2):
        g=Mesh()
        bazaar.basket(g,(-1.63,.63+.56*j,H),.262,.32,2,True,1)
        g.out('桥头 · 鲜果')
    group=[(1.35,.039), (1.97,-.21), (1.22,.861),(1.98,.702),(-2.286,.016)]
    if NAME in ("listen","answer"):
        group=[(-2.107,.068),(-2.308,1.49),(1.29,1.553),(2.1,1.3),(2.99,1.613)]
    for j,(x,y) in enumerate(group):
        sign=1 if x<0 else -1
        def posture(t):
            if NAME in ('answer','listen'):
                # Two customers are bargaining when the girl asks them
                # to wait. One still has two fingers' worth to say.
                when=(4.75,5.71,4.706,5.098,5.322)[j] if NAME=='answer' else 5.48+j*.3
                u=smooth(t,when,when+.708)
                toward=(.95,1.213,-.715,-.588,-.666)[j]
                partner=(-.712,-.628,.994,1.234,-.974)[j]
                hearing=ramp(t,10.32,11.73,13.17,14.719) if NAME=='answer' else 0
                p=mix(partner,toward,u)+.076*cos(t*1.67+j)+hearing*(1.64 if j>1 else -.029)
                which=(-1,-1,1,1,-1)[j]
                up=(1-u)*(.834+.163*sin(t*5.79+j*1.32))
                hand1=hand((.142+.236*up,(.224+.091*up)*which,.788+.524*up+.023*sin(t*1.68+j)))
                return state(t,turn=.216*p,lean=.061+.058*sin(t*1.81+j)+.127*u,
                    yaw=p,pitch=.144*u+.092*sin(t*2.53+j),roll=.117*cos(t*2.02+j),
                    hands={which:hand1,-which:hand((.121,-.28*which,.751+.092*cos(t+j)**2))})
            u=smooth(t,8.11+.29*j,8.84+.29*j)
            return state(t,turn=sign*.26*u,lean=.08+.07*sin(1.45*t+j),yaw=sign*(.83*u)+.089*sin(t*1.76+j),pitch=.132*u+.073*cos(t*2.1+j),
                       hands={1:hand((.29,.26,1.026+.197*(1-u)+.055*sin(2.61*t)))})
        sc=.94+.04*cos(j*1.18)
        idx=9231+j
        if NAME=='lane' and j<4:
            side=1 if j<2 else -1
            def side_step(t):
                a,b=(9.18+.22*j,10.81+.21*j)
                return smooth(t,a,b)
            def move_pose(t):
                u=side_step(t)
                a=posture(t)
                # Lift, plant, transfer weight and close the other foot.
                a['feet']={}
                for s in (-1,1):
                    d=smooth(u,0,.58) if s==side else smooth(u,.42,1.)
                    a['feet'][s]=(.025*s,s*.14+side*.66*(d-u)/sc,.09*sin(d*pi),0)
                a['nod']=(0,.14,1.04-.98*u)
                return a
            a=human(idx,(x,y,H),pi,name="让开",pose=move_pose,hat=("hair","cap","bun","hair")[j],dye=DYE[(7,2,0,13)[j]],scale=sc,frames=every(3),fine=False)
            move(a,lambda t:V((x,y-.66*side*side_step(t),H)),2)
        else:
            human(idx,(x,y,H),-.98 if sign>0 else -2.15,name="听鼓",pose=posture,hat=('hair','bun','hair','bun','cap')[j],dye=DYE[(1,10,4,3,7)[j]],scale=sc,frames=every(4),fine=False)

def set_dress():
    if NAME=='ant':outskirts_set()
    elif NAME=='pact':willow_lane()
    elif NAME=='buyer':jetty()
    else:market()
