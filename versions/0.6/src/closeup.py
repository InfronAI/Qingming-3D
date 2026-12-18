"""Additional hand detail for the foreground actors of the streets and
the jetty. Keep each digit's topology fixed when its knuckles bend."""
from direction import *
import figure as fig
from paint import *
import face

ORIGINAL_SLEEVE=fig.sleeve
ORIGINAL_FINGERS=fig.fingers
ORIGINAL_BOOT=fig.boot
ORIGINAL_TORSO=fig.torso
NAILS=mat('淡甲  ·  fingertip','e9b48c',.56)


def pinch(at,axis):return V(at),'pinch',V(axis)


def digits(g,hand,elbow,sign,skin,kind,axis,fine):
    if not fine:
        return ORIGINAL_FINGERS(g,hand,elbow,sign,skin,kind,axis,fine)
    if kind=='guide':
        from guide import sculpt
        return sculpt(g,hand,elbow,sign,skin,axis)
    if kind=='craft':
        from bench import palm
        return palm(g,hand,elbow,skin,axis)
    toward=(hand-elbow).normalized()
    def finger(path,r=.01065):
        sizes=[r*mix(1.12,.858,smooth(i/(len(path)-1))) for i in range(len(path))]
        d=(path[-1]-path[-2]).normalized()
        cap=[path[-1]+r*u*d for u in (.29,.588,.754,.814)]
        g.cord(path+cap,sizes+[r*w for w in (.79,.615,.354,.063)],skin,11)
    wrist=hand-toward*.063
    # Fuse the base of the palm into the sleeve's forearm at extreme angles.
    g.ball(wrist,(.0296,.029,.0296),skin,16,8)
    if kind in ('cup','teabowl'):
        # Place the finger pads on a sphere, with the thumb opposing the
        # fingers. In the child's local coordinates the same fruit is larger.
        normal,x,radius,opened=axis
        y=normal.cross(x).normalized()
        centre=hand-normal*(radius+.020)
        g.ball(hand,(.033,.037,.021),skin,18,10,r=axes(x,y,normal))
        g.tube(wrist,hand,.026,skin,.024,n=15,smooth=True)
        def pad(z,u,size):
            if kind=='teabowl':
                # Flared lip and a narrow foot. The fingers scoop underneath,
                # leaving the top rim clear, with the opposed thumb higher.
                radius0=radius+size-.00074+.51*z*y.z
            else:radius0=sqrt(max(.0001,(radius+size-.00046)**2-z*z))
            along=radius0*(sin(u)+opened*(u-sin(u)))
            away=radius0*mix(cos(u),1.+.081*abs(u),opened)
            return centre+z*y+x*along+normal*(away+.0092*(1.-smooth(abs(u),0,.421)))
        for j in range(4):
            z=(j-1.5)*.0188
            end=(.070,.081,.077,.064)[j]/(radius+.01)
            width=.00986-.00076*(j==3)
            finger([pad(z*(1.+opened*.16*q),end*q,width)
                    for q in (0.,.211,.436,.646,.843,1.)],width)
        finger([pad(z,-q*.066/(radius+.012),.0134)
                for z,q in ((.008,.013),(.014,.247),(.017,.532),(.009,.821),(.0,1.))],.0134)
        return
    if kind in ('grip','pinch','pass'):
        pinch=kind=='pinch'
        passing=kind=='pass'
        if passing:axis,release=axis
        z=V(axis).normalized()
        x=toward-z*toward.dot(z)
        if x.length<.0001:x=z.orthogonal()
        x.normalize()
        y=z.cross(x).normalized()*sign
        m=axes(x,y,z)
        def p(a,b,c):return hand+x*a+y*b+z*c
        q=p(-.039 if not pinch else -.045,0,-.007)
        g.ball(q,(.026,.036,.049),skin,14,8,r=m)
        g.tube(wrist,q,.028,skin,.032,n=12,smooth=True)
        for j in range(4):
            dz=.031-j*.0204
            if pinch:
                # Pen or needle touches the thumb and forefinger at the tip.
                r=.018 if not j else .021+.004*j
                coords=[p(-.041,-.022,dz),p(-.022,-r-.006,dz),p(.001,-r-.003,dz-.004),
                        p(r*.63,-r*.59,dz-.01),p(r*.72,.006,dz-.015)]
                coords=[pt-x*(.017*j) for pt in coords]
            else:
                r=(.028 if passing else .0355)-.002*(j==3)
                coords=[p(-.044,-.017,dz)]+[p(r*cos(v),r*sin(v),dz-.002*(v+2.48)) for v in points(-2.45,1.06-.21*(j==3),8)]
                if passing:
                    # Same joints from the first reach to full closure.
                    for k in range(9):
                        u=k/8.
                        gap=p(-.044+.096*u-.008*j*u,-.017-.009*sin(u*pi),dz-.008*u)
                        coords[k]=mix(coords[k],gap,release)
            finger(coords,.0108-.0007*(j==3))
        if pinch:
            finger([p(-.051,.017,.004),p(-.031,.029,.012),p(-.013,.021,.024),p(-.003,.015,.028)],.0147)
        else:
            f=release if passing else 0
            finger([p(-.048,.018,.012),p(-.029,.036,.025),p(-.005,.037+.011*f,.03),p(.018,.026+.033*f,.025)],.0147)
        return
    x=V(axis).normalized() if axis is not None else toward
    q=x.to_track_quat('X','Z').to_matrix()
    if kind=='loose' and axis is None:
        # Keep the thumb on the inside of a freely swinging arm at vertical.
        y=(Y-x*x.y).normalized()
        if y.length>.01:q=axes(x,y,x.cross(y))
    ctr=hand-x*.016
    g.ball(ctr,(.049,.039,.023),skin,16,8,r=q)
    g.tube(wrist,ctr,.027,skin,.024,n=16,smooth=True)
    for j in range(4):
        y=sign*(j-1.5)*.018
        point=kind=='point' and not j
        curved=kind=='point' and j
        d=(.087 if point else .044) if kind=='point' else (.065,.073,.069,.061)[j]
        z=-.031 if curved else -.004 if point else -.011-.003*j
        coords=[(.008,y*.87,0),(.023,y*.94,.001),(.04,y,-.002 if curved else .001),
                ((.043 if curved else d*.817),y,z*.465),(d,y,z)]
        if kind=='offer':
            # Relax the forefinger as the loop comes off it, extending
            # the same finger to point. The rig never swaps hand meshes.
            amount=clamp(axis.length-1.)
            if j==0:
                reach=[(.008,.023,0),(.023,.026,.001),(.046,.031,-.003),(.049,.033,-.008),(.045,.035,-.018)]
                out=[(.008,.023,0),(.023,.026,.001),(.04,.027,.001),(.071,.027,-.002),(.087,.027,-.004)]
                coords=[mix(V(a),V(b),amount) for a,b in zip(reach,out)]
            else:
                coords=[(.008,y*.87,0),(.023,y*.94,.001),(.042,y,-.004),(.044,y,-.022),(.035,y,-.036)]
        finger([hand+q@V(pt) for pt in coords],.01045-.00095*(j==3))
    thumb=[(-.029,-sign*.025,0),(-.007,-sign*.041,-.008),(.014,-sign*.049,-.015),(.027,-sign*.044,-.021)]
    finger([hand+q@V(pt) for pt in thumb],.0138)


# These close shots key the arm on twos while the wrist turns upward.
# Keep one continuous angular origin. A sudden change of radial reference
# can make opposite points coincide halfway between two intact mesh keys.
def transported_sleeve(g, track, widths, dye, n, phase, drape):
    rows=[]
    # A shoulder hanging naturally at rest uses -Z. Rotate it into the
    # upper arm, then carry its cross-section all the way around the elbow.
    normal=-Z
    seam=Y.copy()
    for k,((pt,axis),radius) in enumerate(zip(track,widths,strict=True)):
        assert normal.dot(axis)>-.998
        seam=normal.rotation_difference(axis)@seam
        seam=(seam-axis*axis.dot(seam)).normalized()
        cross=axis.cross(seam).normalized()
        normal=axis
        ring=[]
        for theta in points(0,tau,n)[:-1]:
            r=radius*(1+.049*sin(6*theta+phase+.16*k)+.014*cos(9*theta-k*.33))
            v=pt+(seam*cos(theta)+cross*sin(theta))*r
            v.z-=drape*max(0.,pt.z-v.z)
            ring.append(v)
        rows.append(ring)
    g.rings(rows,dye,False)
    return rows


def sleeve(g,shoulder,elbow,hand,skin,dye,trim,role,idx,fine):
    if not fine:
        return ORIGINAL_SLEEVE(g,shoulder,elbow,hand,skin,dye,trim,role,idx,fine)
    start=len(g.verts)
    axis=(hand-elbow).normalized()
    wrist=hand-axis*.074
    short=role in ('deck','tow')
    g.cord([mix(elbow,wrist,.1),mix(elbow,wrist,.44),mix(elbow,wrist,.86),
            hand-axis*.076,hand-axis*.059,hand-axis*.042],
            [.05,.044,.033,.03,.029,.022],skin,20)
    end=1.46 if short else 1.91
    keys=[-.076,.075,.257,.695,.856,1.,1.135,mix(1,end,.55),end-.126,end-.106,end-.024,end-.008,end]
    width=[.077,.105,.104,.09,.097,.097,.094,.09,.087,.087,.082,.081,.079]
    if not short:
        width=[w+smooth(t,.77,1.764)*(.03 if role!='robe' else .05) for t,w in zip(keys,width)]
    else:width=[w*.913 for w in width]
    track=fig.path_through(shoulder,elbow,wrist,keys)
    n=18
    rows=transported_sleeve(g,track[:-4],width[:-4],dye,n,idx,.17 if short else .39)
    # Piece together continuous strips rather than interpenetrating bands.
    p,u=track[0]
    cap=[[p+(v-p)*w-u*dz for v in rows[0]] for w,dz in ((.048,.041),(.52,.032),(.875,.015))]
    g.rings(cap+rows[:1],dye,False)
    p,u=track[-5]
    edge=rows[-1]
    for j,(position,direction) in enumerate(track[-4:]):
        b=[position+(v-p)*width[j-4]/width[-5] for v in edge]
        g.rings([rows[-1],b],(trim,trim,fig.LINEN,fig.LINEN)[j],False)
        rows.append(b)
    p,u=track[-1]
    r=[p+(v-p)*.921 for v in rows[-1]]
    inset=[p+(v-p)*.52-u*.092 for v in rows[-1]]
    g.rings([rows[-1],r],fig.LINEN,False)
    g.rings([r,inset],fig.TINT[2],False)
    # The hanging hems rest against the board as the two arms reach over
    # the rim. Ease the contact over the width of a fold.
    if idx in (7651,7662) and NAME=='counter':
        for j in range(start,len(g.verts)):
            v=V(g.verts[j])
            w=smooth(v.x,.139,.273)*smooth(hand.z,.848,.927)
            z=v.z-.902
            if z<.043:
                v.z+=w*.5*(sqrt(z*z+.000175)-z)
                g.verts[j]=v


def boot(g,idx,pitch,at,role,fine,roll=0,yaw=0):
    ORIGINAL_BOOT(g,idx,pitch,at,role,fine,roll,yaw)
    if not fine:return
    q=Euler((roll,pitch,yaw)).to_matrix()
    if role=='deck':
        for x in (.078,.105):
            g.cord([at+q@V((x,y,.044+.036*cos(25*y))) for y in points(-.049,.049,8)],.0052,LINE,n=6)


def install():
    # This module is imported in a fresh Blender process for story sets only.
    fig.fingers=digits
    fig.sleeve=sleeve
    fig.boot=boot
