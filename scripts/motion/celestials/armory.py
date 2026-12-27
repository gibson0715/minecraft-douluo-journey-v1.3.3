"""Ornamental fittings for the two forged spirits. Coordinates are local, Y up.
The primary blade uses a 43 : 3 : 12 length/width/grip proportion.
"""
from wakes import *

INK=0x111423
OBSIDIAN=0x202641
COAL=0x362F37
STEEL=0x42506E
CORAL=0xB12C24
RED=0xFB4D1C
RUST=0xA36632
GOLD=0xDF9F3C
HONEY=0xFFC456
IVORY=0xFFE4A0
SUN=0xFFB62E
SILVER=0xBED6F2
NIGHT=0x031536
NAVY=0x062B69
BLUE=0x0F54CC
HEART=0x27A8FF
COLD=0xB5F6FF
SEA=0x31B5F4
FROZEN=0xEAF9FF

def wheel(f,p,axis,profile,tints,mat=METAL,n=16,shift=.0):
    u=unit(cross(axis,Z if abs(axis[2])<.95 else Y))
    v=unit(cross(axis,u))
    def pt(a,index):
        a+=shift
        return add(p,add(mul(axis,index[0]),add(mul(u,index[1]*cos(a)),mul(v,index[1]*sin(a)))))
    for i in range(len(profile)-1):
        ka,kb=profile[i:i+2]
        def point(t,s):return mix(pt(s*tau,ka),pt(s*tau,kb),t)
        f.grid(1,n,tints[i%len(tints)],mat,point,True,True)

def cord(f,x,y,z,height,r,turns,a,b,thin=False):
    f.tube([(x,y,z),(x,y+height,z)],r,a,HIDE,n=14,m=6)
    for d in SIDES:
        path=[(x+r*cos(d*tau*t*turns),y+t*height,z+r*sin(d*tau*t*turns))for t in (i/(turns*18)for i in range(turns*18+1))]
        f.tube(path,r*(.108 if thin else .151),b if d>0 else blend(a,b,.7),SILK,n=5,m=turns*14,axis=Y)

def head(f,bright=False,simple=False):
    y=.638
    core=0x714218 if bright else 0x14131D
    plate=0xA26F30 if bright else 0x272F43
    etch=IVORY if bright else 0xC3883B
    hot=0xFFF29F if bright else RED
    wheel(f,(0,y,0),Z,[(-.882,.44),(-.673,.557),(-.572,.527),(-.379,.586),(.379,.586),
          (.572,.527),(.673,.557),(.882,.44)],[core,plate,core,plate,core,plate,core],n=16)
    for d in SIDES:
        axis=mul(Z,d)
        def at(z):return (0,y,z*d)
        # Stepped striking faces, wide enough to read in a short back-swing.
        wheel(f,at(.617),axis,[(0,.55),(.047,.617),(.112,.617),(.141,.561),(.192,.569),(.227,.614),
                 (.33,.614),(.403,.537),(.43,.422),(.438,.0)],
              [RUST,plate,etch,core,etch,plate,STEEL if not bright else RUST,plate,core],n=16)
        for z,r,w,c in ((.403,.584,.026,etch),(.571,.529,.02,RUST),(.738,.609,.018,etch),
                        (.876,.611,.012,hot),(1.032,.478,.017,etch),(1.057,.349,.021,RUST)):
            f.band(at(z),Z,r,w,c,EDGE if c==hot else BRASS,n=24 if simple else 40,k=5)
        for i in range(8):
            a=i*tau/8+.19635
            ca=cos(a);sa=sin(a)
            def ray(r,z,x=0):return (ca*r-sa*x,y+sa*r+ca*x,z*d)
            # The cap is inset into the drum, with eight roof-like dark gold locks.
            guide=[ray(.56,.389),ray(.558,.486),ray(.544,.561),ray(.61,.69)]
            f.tube(guide,[.04,.065,.033,.041],etch,BRASS,axis=(ca,sa,0),n=5,m=6,flat=True)
            rim=[ray(.401,1.055,-.096),ray(.337,1.064,-.081),ray(.193,1.073,.031),ray(.127,1.079)]
            f.stroke(rim,[.011,.016,.011,.005],hot,EDGE,m=7)
            if not simple:
                f.gem(ray(.448,1.049),(.031,.031,.026),etch,BRASS,n=7,m=4,power=.5)
                f.stroke([ray(.567,.601,-.114),ray(.583,.651,-.097),ray(.614,.682,.068)],
                        .011,hot,EDGE,5)
                f.tube([ray(.603,.855),ray(.626,.918),ray(.522,1.021)], [.031,.051,.019],RUST,
                       BRASS,[.058,.051,.014],axis=(ca,sa,0),n=6,m=4,flat=True)
        wheel(f,at(1.057),axis,[(.0,.167),(.032,.129),(.033,.098),(.026,0)],
              [RUST,etch,core],n=8,shift=.3927)
        f.gem(at(1.09),(.087,.087,.043),hot,EYE,n=8,m=5,power=.72)
    for d in SIDES:
        # Central cheek. A ridged lightning seal sits on each flat.
        axis=mul(X,d)
        wheel(f,(d*.562,y,0),axis,[(0,.352),(.046,.347),(.061,.311),(.09,.31),(.11,.237),(.102,0)],
              [core,etch,plate,RUST,core],n=8,shift=.3927)
        for i in range(4):
            angle=pi*.5*i
            def lip(r,a,x):return (x*d,y+r*cos(a+angle),r*sin(a+angle))
            f.stroke([lip(.29,.13,.669),lip(.203,.12,.693),lip(.17,.641,.691),
                      lip(.108,1.03,.695),lip(.096,1.171,.697)],.013,etch,BRASS,9)
            f.gem(lip(.236,.731,.675),.029,hot,EYE,n=7,m=4)
        f.gem((.693*d,y,0),(.042,.082,.081),hot,JADE,n=8,m=6)
        # Integral engraving follows the cylinder, not a projected ring.
        for k in range(6):
            a=.219+k*pi/6
            if d<0:a+=pi
            path=[]
            for z,da in [(-.42,.02),(-.289,.02),(-.157,.112),(-.054,.0),(.14,.161),(.31,.077),(.419,.044)]:
                path.append((sin(a+da)*.58,y+cos(a+da)*.58,z))
            f.stroke(path,[.005,.023,.009,.013],hot if k%2 else etch,EDGE if k%2 else BRASS,m=11)
    if not simple:
        # Hammer crown and the four flanking horns.
        wheel(f,(0,y+.552,0),Y,[(0,.269),(.059,.251),(.078,.173),(.126,.131),(.197,0)],
                [RUST,etch,plate,etch],n=8)
        for d in SIDES:
            for s in SIDES:
                p=[(.129*d,y+.499,.36*s),(.21*d,y+.631,.421*s),(.296*d,y+.74,.578*s)]
                f.tube(p,[.123,.089,.003],hue(plate,etch),METAL,n=6,m=6,flat=True)
                f.stroke([add(a,(d*.072*(1-k/2),.009,0))for k,a in enumerate(p)],.013,hot,EDGE,m=6)

def giant(f,bright=False):
    # Long grip and metal tang. The lower grip matches a two-handed action.
    head(f,bright)
    cord(f,0,-1.473,0,1.44,.076,12,0x330F15,0xC87535)
    wheel(f,(0,-.27,0),Y,[(-.29,.086),(-.267,.124),(-.21,.124),(-.183,.106),(-.094,.116),
            (-.036,.129),(.058,.168),(.111,.224),(.204,.223),(.231,.27),(.392,.259)],
            [RUST,STEEL,GOLD,INK,GOLD,STEEL,RUST,OBSIDIAN,GOLD,INK],n=12)
    wheel(f,(0,-1.473,0),Y,[(-.187,.052),(-.126,.12),(-.093,.109),(-.06,.143),(.026,.126),(.061,.079)],
          [GOLD,INK,RUST,OBSIDIAN,GOLD],n=10)
    for i in range(6):
        a=i*pi/3
        path=[radial(a,y,r)for y,r in ((-.489,.096),(-.336,.132),(-.248,.19),(-.112,.244),(.089,.315))]
        f.tube(path,[.023,.036,.031,.036,.001],hue(RUST,IVORY),BRASS,n=6,m=8)
    f.band((0,-1.739,0),Z,.122,.028,GOLD,BRASS,24,7)

def titan(f):giant(f,True)
def chain(f):
    # Three braided trailing ends turn and evaporate with the grip.
    f.bind(1,[.02,.34,.67,1.])
    for j in range(7):
        v=j/6
        p=(.261*sin(v*4.86),-1.803-.596*v,-.891*v)
        axis=unit((.8,.1,-.16)) if j%2 else unit((.17,.93,-.461))
        f.band(p,axis,.114-.028*v,.024,hue(0x593526,0xDD853D),BRASS,n=19,k=7)
    for d in SIDES:
        path=[(.21*d,-.347,.095),(.54*d,.02,-.68),(.68*d,.24,-1.1),(.37*d,.88,-1.57),
              (.827*d,1.342,-1.487),(.519*d,1.968,-1.909)]
        fibril(f,path,.102,hue(0xC33B0A,0xFCB621),TRAIL,.73*d,27)
        f.stroke(path,[.005,.019,.008,.001],SUN,EDGE,m=23)
    f.bind()

def basalt(f):
    # A ground seam split into interlocking obsidian terraces.
    for i in range(7):
        x=(i-3)*.201
        h=.53+.278*sin(1.221*i)
        f.transform((x,-.062,.144*cos(i*1.773)),Z,-.11*(i-3))
        f.tube([(0,-.12,-.371),(0,.009,-.21),(.019,h*.91,.147),(0,h,.294)],
                [.061,.139,.136,.031],hue(INK,STEEL),STONE,[.25,.417,.241,.083],axis=X,n=6,m=6,flat=True)
        p=[(.066,-.041,.184),(-.04,.22,.3),(.054,h*.71,.364),(.021,h,.307)]
        f.stroke(p,[.015,.029,.018,.003],RED,EDGE,8)
        f.stroke([(.084,.025,-.61),(.062,.024,-.91),(.173,.013,-1.294)],.013,GOLD,EDGE,6)
        f.pop()

def earthquake(f):
    for i in range(6):
        path=[]
        for j in range(11):
            t=j/10
            p=(i*.207-.521)*(.43+.78*t)
            path.append((p+.079*sin(j*3.81+i),.263*sin(pi*t)+.051*cos(i+j),-1.11+2.37*t))
        f.tube(path,[.003,.064,.088,.002],hue(0x481230,0xFF5D12),MAGMA,[.007,.246,.133,.014],axis=X,
               n=7,m=14,flat=True)
        f.stroke(path,.017,0xFF9131,EDGE,m=21)

def blade(f,full=True):
    # A hexagonal, double-bevelled blade. The bright outline is an actual narrow
    # plane at each edge. Seven inlaid stars are linked along the fuller.
    bounds=[(-.953,.13),(-.836,.15),(-.728,.132),(-.54,.146),
            (.186,.126),(.756,.116),(1.403,.097),(1.798,.074),(2.194,.001)]
    bands=[(0,.043,NAVY),(.21,.031,STEEL),(.33,.034,BLUE),(.69,.028,HEART),(.93,.013,COLD),(1,.001,FROZEN)]
    for d in SIDES:
        for s in SIDES:
            for j in range(len(bands)-1):
                lo=bands[j];hi=bands[j+1]
                def face(t,v):
                    b=spline(bounds,t)
                    return (s*b[1]*(lo[0]+v*(hi[0]-lo[0])),b[0],d*(lo[1]+v*(hi[1]-lo[1]))*(.58+.42*b[1]/.15))
                color=lambda t,u:blend(lo[2],hi[2],.18+.43*u+.287*t)
                f.grid(33 if full else 15,2,color,EDGE if j==4 else GLASS if j in (2,3) else METAL,face,False)
        if not full:continue
        stars=[]
        for j in range(7):
            y=-.583+j*.331
            x=(.014 if j<5 else .011)*sin(j*2.329)
            z=d*(.048-.0017*j)
            stars.append((x,y,z))
            f.gem((x,y,z),(.022,.046,.013),0xCFFFFF,EYE,n=8,m=5)
            for k in SIDES:
                # A low-relief hooked cloud motif.
                path=[(x+(k*.012),y-.061,z),(x+(k*.046),y+.063,z*.85),(x+(k*.074),y+.14,z*.74),
                      (x+(k*.053),y+.091,z*.537)]
                f.stroke(path,[.003,.008,.005,.001],SILVER if j%2 else SEA,BRASS,m=9)
        f.stroke(stars,[.003,.006,.003],COLD,EDGE,m=32)
        for s in SIDES:
            f.stroke([(s*b[1]*.935,b[0],d*.014) for b in bounds],[.011,.004,.007,.002],COLD,EDGE,m=34)
            f.stroke([(s*b[1]*.357,b[0],d*.033) for b in bounds],[.007,.003,.006,.001],SEA,EDGE,m=31)

def quillons(f,full):
    # Twin rising swallows. The two wings echo the weapon's contours, but leave
    # open space around the base of the blade.
    for d in SIDES:
        arm=[(.101*d,-.948,0),(.248*d,-.993,0),(.366*d,-.894,.0),(.488*d,-.731,0),(.641*d,-.641,0)]
        f.tube(arm,[.109,.084,.063,.048,.002],hue(NAVY,SILVER),METAL,[.092,.06,.041,.033,.001],
               axis=Y,n=8,m=14 if full else 6,power=.59,flat=True)
        for s in SIDES:
            path=[(d*.04,-.836,s*.098),(d*.191,-.984,s*.086),(d*.375,-.903,s*.057),
                 (d*.51,-.726,s*.041),(d*.641,-.641,.0)]
            f.stroke(path,[.021,.012,.014,.001],COLD,EDGE,13 if full else 6)
            path=[(.081*d,-.94,.092*s),(.164*d,-.724,.078*s),(.25*d,-.612,.044*s),
                  (.243*d,-.498,.024*s),(.319*d,-.274,.0)]
            f.tube(path,[.062,.044,.026,.018,.002],hue(SILVER,HEART),METAL,
                   [.023,.025,.015,.001],axis=X,n=6,m=13 if full else 6)
            if not full:continue
            for i in range(4):
                fac=i*.041
                p=[(d*.211,-.996,s*(.078-fac*.37)),(d*(.288+fac),-.908+fac,s*.063),
                  (d*(.313+1.127*fac),-.72+.45*fac,s*.08),(d*(.373+fac*2.51),-.586-.64*fac,s*.014)]
                f.leaf(p,(.62*d,1.,s*.15),[.021,.065,.053,.004],
                       hue(BLUE,FROZEN),METAL,COLD,-d*.83,16,5)
            f.band((d*.169,-.881,s*.097),Z,.061,.011,GOLD,BRASS,n=19,k=6)
            f.gem((d*.169,-.881,s*.111),(.043,.045,.019),0x1B74FF,GLASS,n=10,m=7)

def longsword(f,full=True):
    wheel(f,(0,-1.046,0),Y,[(-.177,.06),(-.143,.085),(-.129,.091),(-.104,.064),(-.06,.103),
          (.07,.178),(.128,.158),(.197,.15),(.253,.087)], [NAVY,SILVER,HEART,SILVER,NIGHT,HEART,NAVY,SILVER],n=10)
    blade(f,full)
    quillons(f,full)
    if full:cord(f,0,-1.973,0,.79,.058,11,NIGHT,SEA,True)
    else:f.tube([(0,-2.,0),(0,-1.19,0)],.062,STEEL,HIDE,n=8,m=5)
    for d in SIDES:
        f.gem((0,-.972,d*.137),(.124,.153,.065),hue(BLUE,COLD),GLASS,n=8,m=5,power=.57,flat=True)
        f.gem((0,-.976,d*.201),(.035,.112,.022),0xD6F6FF,EYE,n=6,m=5)
        if not full:continue
        for i in range(2):
            rr=.116-.022*i
            def foliate(t):
                a=t*tau
                return (rr*sq(sin(a),1.68),-.976+rr*1.56*sq(cos(a),1.68),d*(.171+.028*i))
            f.stroke([foliate(t/30) for t in range(31)],.008,SILVER if i==0 else BLUE,BRASS,m=30)
        for j in range(8):
            y=-1.796+.075*j
            f.gem((0,y,.061*d),(.021,.032,.009),GOLD,BRASS,n=6,m=4,power=.42)
    wheel(f,(0,-1.946,0),Y,[(-.177,.01),(-.14,.041),(-.088,.117),(-.041,.101),(-.031,.102),
          (.017,.08),(.057,.082),(.067,.063)], [SILVER,NAVY,BLUE,COLD,NAVY,SILVER,GOLD],n=8)
    if full:
        f.band((0,-2.146,0),Z,.073,.014,SILVER,BRASS,n=19,k=7)
        f.gem((0,-2.148,0),.039,HEART,GLASS,n=12,m=7)
def tassels(f):
    f.bind(1,[.0,.29,.74,1.])
    for d in SIDES:
        for i in range(4):
            path=[(0,-2.178,0),(.218*d,-2.266+.018*i,-.166),
                   (.481*d,-2.171-.032*i,-.421),((.712+.066*i)*d,-1.83+.031*i,-.713),
                   ((.97+.079*i)*d,-1.986-.083*i,-1.16)]
            f.leaf(path,Y,.063-.009*i,hue(NAVY,SEA),SILK,COLD if i==0 else None,.67*d,23,6,wave=.13)
        path=[(.133*d,-.271,0),(.239*d,.032,.024),(.139*d,.623,.114),
              (.161*d,1.118,.026),(.014*d,1.987,0)]
        fibril(f,path,.053,HEART,LACE,-.232,24)
    f.bind()

def thrust(f):
    f.transform(axis=X,angle=pi/2,scale=.672)
    longsword(f,False)
    f.pop()
def cut(f):
    # The arc has a bevel and a transparent split at the heel. Mid-stroke is
    # the sharp edge, not a complete disc around the player.
    def edge(t,r=1.):
        a=(t-.5)*2.551
        return (r*1.52*sin(a),.22*(t-.5),r*1.54*cos(a)-.672)
    for i in range(3):
        def crest(t,v):
            w=sin(t*pi)**.64
            radius=1-i*.13-v*w*(.122-.022*i)
            x,y,z=edge(t,radius)
            return (x,y+(.043*i)*sin(8*t)+.01*i+.018*sin(pi*v),z)
        f.grid(42,4,hue(NAVY,0x9DEEFF),ICE if i==0 else GLASS,crest,False)
        f.stroke([crest(j/34,.0) for j in range(35)],[.004,.023,.027,.001],COLD,EDGE,m=43)
    for d in SIDES:
        for i in range(3):
            guide=[add(edge(j/15,.742+.061*i),(0,d*.146*sin(.4*j+i),0))for j in range(16)]
            fibril(f,guide,.118-.023*i,hue(BLUE,COLD),TRAIL,1.12*d,36,.237)
    for i in range(7):
        t=(i+1)/8
        x,y,z=edge(t,.63)
        f.gem((x,y,z),(.032,.053,.043),0xAEEBFF,EYE,n=8,m=5)

KITS={1:{0:giant,1:chain,2:basalt,3:earthquake,4:titan},
      5:{0:longsword,1:tassels,2:cut,3:thrust}}
