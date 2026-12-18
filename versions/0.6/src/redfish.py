"""The two painted heads, the hand stick, the coil and a pierced copper.
All geometry is built at physical scale. +X is the outward drum normal.
"""
from direction import *
from paint import *
RED = texture(mat('朱漆 · 轮','ab3522',.42),freq=39,contrast=.16)
SCARLET = mat('朱砂 · 鲤','c73d20',.57)
GOLD = mat('藤黄 · 鳞','f4b845',.54)
WHITE = mat('鱼肚白','ffe7af')
GREEN = mat('孔雀青 · 水纹','266562',.63)
SILK = mat('水绿丝线','4c9183')
LIGHT = texture(mat('鼓面 · 熟皮','f3d695',.62),freq=230,contrast=.12,bump=.00017)
DARK = mat('漆柄','603228',.39)
R = .114
DEPTH = .045
TIP = .019
HANDLE = .245

def carp(g,sign):
    # A little carp swishes its forked tail between two lapis wave bands.
    def p(y,z,u=0):
        return V((sign*(DEPTH+.00029+u*.00012),sign*y,z))
    def patch(data,m,u):
        pts=[p(y,z,u) for y,z in data]
        origin=sum(pts,V())/len(pts)
        g.part([origin]+pts,[(0,i+1,(i+1)%len(pts)+1) for i in range(len(pts))],m)
    def stroke(data,m,u,d=.001):
        g.cord([p(y,z,u) for y,z in data],d,m,7)
    for row in range(2):
        for col in range(3):
            x=(col-1)*.037
            stroke([(x+.021*cos(a),-.057-.007*row+.009*sin(a)) for a in points(.08,pi-.08,15)],GREEN,2,.00115)
    patch([(-.031,-.007),(-.054,.019),(-.076,.019),(-.064,.001),(-.07,-.017),(-.082,-.026),(-.055,-.028)],SCARLET,1)
    patch([(-.012,.018),(-.028,.044),(-.016,.044),(.002,.037),(.015,.019)],SCARLET,1)
    patch([(-.009,-.016),(.012,-.029),(.036,-.035),(.023,-.011)],SCARLET,1)
    a=points(0,tau,50)[:-1]
    patch([(.008+.05*cos(t),.008+.024*sin(t)+.013*cos(t)) for t in a],SCARLET,3)
    patch([(.023+.032*cos(t),.004+.009*sin(t)+.01*cos(t)) for t in a],GOLD,5)
    for j in range(3):
        for k in range(3):
            x=-.017+j*.013+.002*(k%2)
            z=.009+(k-1)*.009+.003*j
            stroke([(x+.006*cos(t),z+.005*sin(t)) for t in points(pi*.47,pi*1.53,10)],GOLD,7,.00077)
    for r,m,u in [(.0076,WHITE,6),(.0049,INK,8)]:
        patch([(.041+r*cos(t),.023+r*sin(t)) for t in a],m,u)
    stroke([(.024,.031),(.02,.022),(.023,.01)],WHITE,7,.0012)
    for x,z,r in ((.059,.043,.004),(.048,.058,.006),(.024,.067,.003)):
        g.hoop(p(x,z,3),X,r,.0012,GREEN,17,6)

def drum():
    g=Mesh()
    g.tube(-Z*.341,-Z*.087,.0144,DARK,.0167,26,True)
    for z in [-.318,-.31,-.302,-.187,-.18,-.173]:
        g.hoop(-Z*abs(z),Z,.0146,.0027,GOLD if z<-.25 else SILK,23)
    g.ball(-Z*.343,(.018,.018,.016),RED,20,10)
    g.tube(-Z*.14,-Z*.111,.019,BRASS,.026,22,True)
    g.rings([[X*x+V((0,r*cos(a),r*sin(a))) for a in points(0,tau,72)[:-1]]
             for x,r in [(-.043,.111),(-.03,.116),(0,.12),(.03,.116),(.043,.111)]],RED)
    for sign in [-1,1]:
        g.tube(sign*X*(DEPTH-.006),sign*X*DEPTH,R,LIGHT,R-.003,72,True)
        g.hoop(sign*X*.042,X,R-.002,.0048,RED,72,9)
        g.hoop(sign*X*.045,X,.101,.00165,GREEN,72)
        g.hoop(sign*X*.045,X,.095,.0012,GOLD,72)
        for i in range(28):
            a=tau*(i+.5)/28
            u=Y*cos(a)+Z*sin(a)
            g.ball(sign*X*.027+u*.116,(.0047,.0047,.0047),BRASS,10,6)
        carp(g,sign)
    g.hoop((0,0,0),X,.12,.0026,GOLD,72)
    return g

def stick():
    # Origin at the centre of the felt striking head. Point +Z toward it.
    g=Mesh()
    g.tube(-Z*.293,-Z*.009,.0118,BAMBOO,.006,16,True)
    g.tube(-Z*.28,-Z*.158,.014,DARK,.013,16,True)
    for i in range(13):
        g.hoop(-Z*(.162+.009*i),Z,.013,.00265,RED if i%5 else GOLD,16)
    g.ball(-Z*.292,(.013,.013,.014),DARK,16,8)
    g.ball(ORIGIN,(TIP,TIP,TIP),RED,20,12)
    g.hoop(-Z*.018,Z,.008,.003,GOLD,16)
    return g

def cord_bundle():
    # The actor's right palm grips the top of five turns.
    g=Mesh()
    def pt(a,u):
        r=.155-.012*u+.002*sin(3*a)
        return V((.017*sin(a)-.074*u,r*sin(a),r*cos(a)-.155-.028*u))
    g.cord([pt(u*tau*5.38,u) for u in points(0,1,230)],.0167,LINE,10)
    for j in range(3):
        p=pt(-.83+j*.08,.43)
        g.hoop(p,(0,.68,.74),.054,.007,HEMP,20)
    return g

def copper():
    # Build the ring in quadrants to preserve the square hole.
    g=Mesh()
    patina=mat('铜钱 · 褐','a67836',.49,.48)
    edge=mat('铜钱 · 边','d79f51',.41,.58)
    for s in range(4):
        rot=rz(s*pi/2)
        arc=[rot@V((.021*cos(a),.021*sin(a),0)) for a in points(-pi/4,pi/4,16)]
        hole=[rot@V((.006,y,0)) for y in points(-.006,.006,16)]
        rows=[[p+Z*z for p in base] for base,z in [(hole,-.002),(arc,-.002),(arc,.002),(hole,.002),(hole,-.002)]]
        g.shell(rows,patina)
        g.beam(hole[0]+Z*.002,hole[-1]+Z*.002,.00135,edge)
        for i in range(3):
            g.box(rot@V((.01+.003*i,0,.0021)),(.0014,.008-.001*i,.0007),edge,rot)
    g.hoop(ORIGIN+Z*.002,Z,.0204,.0009,edge,44)
    return g

def flowers(head):
    g=Mesh()
    for d in (-1,1):
        c=V((-.019,d*.113,.132))
        for j in range(6):
            a=j*tau/6
            g.ball(c+.015*V((cos(a),0,sin(a))),(.011,.008,.011),SCARLET,12,7)
        g.ball(c+Y*.006*d,(.009,.009,.009),GOLD,14,9)
        g.cord([c,c+V((-.027,d*.011,-.033)),c+V((-.01,d*.009,-.063))],.003,SCARLET)
        g.ball(c+V((-.01,d*.009,-.063)),(.006,.006,.007),SILK)
    g.out('双髻红花',parent=head)
