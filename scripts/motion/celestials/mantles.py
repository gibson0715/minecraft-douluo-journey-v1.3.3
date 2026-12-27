"""Wearable manifestations, group 22. Right side local +X, dorsal +Y, gaze +Z.

The wearer owns the transformations. In particular the translucent foil is
instantiated three times on each side of the back, hinged at the origin.
All components stay in the same frame, including the fine veins.
"""
from forge import *

O=(0,0,0)
GILT=0xF2AE44
SAND=0xFFDB89
CREAM=0xFFF6DD
SNOW=0xFFF9FC
SILVER=0xCFECFF
INK=0x101022
MIDNIGHT=0x232343
SMOKE=0x40395D
LILAC=0xCAA7FF
AZURE=0x39A8FF
CYAN=0x64F9FF
COBALT=0x3248BE
OPAL=0x9761F4
JADEITE=0x21EBA8
CORAL=0xEF506D
RUBY=0xAC1635


def lens(f,p,rad,col,style=JADE,edge=GILT):
    w,h,b=rad
    f.gem(p,(w*1.25,h*1.21,b*.67),edge,BRASS,n=8,m=5,power=.78)
    f.gem(add(p,(0,0,b*.37)),rad,col,style,n=8,m=5,flat=True)


def glasswing(f):
    # Narrow costal cell, two radial forks and open fans of cubital veins.
    # The translucent surface is drawn *after* its ribs so that the rear view
    # shows the undersides of the veins through the membrane as well.
    lead=[O,(.162,.121,-.05),(.433,.296,-.138),(.727,.418,-.253),
          (1.016,.467,-.341),(1.243,.443,-.457),(1.357,.368,-.556)]
    trail=[O,(.154,-.014,-.079),(.395,-.057,-.186),(.685,-.041,-.321),
           (.947,.038,-.448),(1.21,.174,-.534),lead[-1]]
    def foil(t,u):
        a=mix(spline(lead,t),spline(trail,t),u)
        notch=(.022*sin(35*t+.87)+.006*sin(68*t))*u**5
        return add(a,(-.044*sin(pi*u)*sin(pi*t),notch*sin(pi*t),
                      .068*sin(pi*u)*sin(pi*t)+.004*sin(t*31)*u))
    def line(a,b,r,col,style=BRASS,m=10):
        f.stroke(lambda t:foil(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t),[r,r*.86,r*.55],col,style,m)
    for u,r in ((0,.009),(1,.0045)):
        line((0,u),(1,u),r,SAND,BRASS,31)
    for u in (.13,.36,.62):
        line((.005,u),(.993,u),.004 if u!=.36 else .0056,CREAM,EDGE,26)
    for i in range(7):
        t=.064+.107*i
        line((t,.62),(t+.146,1),.0034,SAND,BRASS,8)
        if i>1:
            line((t+.07,.818),(t+.078,1),.0025,CREAM,EDGE,6)
        if i<6:
            line((t+.052,.36),(t+.107,.62),.0036,SAND,BRASS,7)
            line((t+.11,.13),(t+.052,.36),.0024,LILAC,EDGE,6)
        line((t+.074,0),(t+.092,.13),.0028,CREAM,BRASS,6)
    for i in range(5):
        t=.29+.115*i
        f.gem(foil(t,.13),(.014,.009,.008),CREAM if i<4 else LILAC,EDGE,n=6,m=4)
    f.tube([O,(.066,.021,-.027),(.154,.058,-.065),(.227,.104,-.084)],
           [.019,.023,.015,.002],hue(GILT,SILVER),BRASS,axis=Y,n=8,m=10)
    f.leaf([foil(.616,.07),foil(.758,.065),foil(.827,.06)],Y,.016,
           hue(0xB891DE,0xFFD8F9),GLASS,m=10,n=4)
    def tint(t,u):
        return blend(0xB290F1,0xE6E5FF,.21+.44*t+.25*cos(9*u+4*t))
    f.grid(47,19,tint,GHOST,foil,False)


def snack(f):
    # Parasol profile over a curved, golden link. +X cap, tucked left tie.
    f.tube([(-.155,-.016,0),(-.128,-.008,0),(-.072,.008,0),(.039,.008,0),
            (.105,-.006,0),(.15,-.019,0)],
           [.013,.038,.043,.045,.042,.024],
           lambda t,u:blend(0xC4622A,0xFFA62F,.53+.38*sin(pi*t)+.06*sin(11*t)),
           HIDE,axis=Y,n=18,m=19)
    f.tube([(-.177,-.025,0),(-.172,-.021,0),(-.159,-.018,0),(-.15,-.013,0)],
           [.005,.023,.012,.016],hue(0xA54026,0xEF8827),HIDE,axis=Y,n=10,m=6,lobes=6)
    for x,y in [(-.156,-.016),(.074,.004)]:
        f.band((x,y,0),X,.014 if x<0 else .042,.004,CREAM,BRASS,n=15,k=5)
    f.transform((.086,.002,0),Z,-.185)
    f.tube([(.008,0,0),(-.002,0,0),(.009,0,0),(.031,0,0),(.07,0,0),
            (.086,0,0),(.093,0,0)],
           [.036,.077,.085,.083,.061,.033,.001],
           lambda t,u:blend(0xFFF0BF,0xEB8630,clamp((t-.23)*2)),
           HIDE,axis=Y,n=22,m=20)
    f.band((.009,0,0),X,.082,.006,CREAM,FUR,n=23,k=6)
    for i in range(20):
        f.transform(O,X,i*tau/20)
        f.stroke([(.009,.037,0),(-.003,.061,0),(.004,.081,0)],
                 [.001,.004,.002],SAND,HIDE,5)
        if i%2==0:
            f.gem((.036,.079,0),(.012,.005,.012),CREAM,FUR,n=7,m=4)
        if i%4==0:
            f.gem((.073,.054,0),(.009,.009,.012),CREAM,FUR,n=7,m=4)
        f.pop()
    f.pop()
    for side in SIDES:
        f.transform(scale=(1,1,side))
        for i in range(4):
            x=.011-.019*i
            path=[(x,.016,.026),(x-.009,.066,.043),
                  (x-.023,.092-.01*i,.079+.012*i),
                  (x-.049,.143-.021*i,.118+.011*i)]
            f.leaf(path,X,.019,hue(0xFBB73B,SNOW),PLUME,twist=.13,m=10,n=6)
            f.stroke(path,[.003,.003,.0007],CREAM,EDGE,m=8)
        for i in range(3):
            f.gem((-.033-.027*i,.046,.051),(.015,.019,.025),CREAM,FUR,n=8,m=5)
        f.pop()
    for i in range(4):
        x=-.103+.045*i
        f.stroke([(x,.028,.026),(x+.011,.016,.042),(x+.008,-.011,.041)],
                 [.001,.003,.001],0xB15F22,HIDE,8)


def _pinion(f,path,w,root,tip,ember=False,trim=False):
    # A curved quill with asymmetrical vanes, tiny incisions and a metal tip.
    def surface(t,u):
        p=spline(path,t)
        tang=unit(sub(spline(path,clamp(t+.01)),spline(path,clamp(t-.01))))
        h=unit(cross(Z,tang))
        side=2*u-1
        l=w*(.027+max(0,sin(pi*t**.82))**.65)
        cut=.23*max(0,cos(34*t+3*side))**19*t*abs(side)**5
        dx=side*l*(.91+.11*side-cut)
        return add(p,add(mul(h,dx),(0,0,l*.254*side**2)))
    def tint(t,u):
        c=blend(root,tip,t**.79)
        return blend(c,SAND,clamp((t-.79)*4)*.52) if trim else c
    f.grid(14,6,tint,PLUME,surface,False)
    f.stroke(path,[.008,.005,.001],SAND if trim else tip,BRASS if trim else EDGE,10)
    if trim:
        f.stroke(lambda t:surface(.23+.77*t,.994),[.002,.006,.001],GILT,BRASS,9)
    if ember:
        f.leaf(path,Y,w*.49,hue(0xFFB623,0xF4330B),FLAME,m=11,n=4,wave=.18)


def sunwing(f):
    guide=[O,(.214,.084,-.08),(.398,.334,-.129),(.743,.434,-.21),(1.035,.521,-.334)]
    f.tube(guide,[.075,.103,.071,.058,.014],hue(0x97251B,0xFF8522),MAGMA,
           axis=Z,n=10,m=16)
    for j in range(10):
        u=j/9
        base=spline(guide,.091+.842*u)
        tip=(.305+1.247*u**.937,-.509+.551*u+.821*u**3+.053*sin(21*u),-.201-.313*u)
        a=add(mix(base,tip,.39),(.057,-.112,.042))
        b=add(mix(base,tip,.8),(.063,-.088,-.019))
        _pinion(f,[base,a,b,tip],.098,0x85132A,0xFF4B16,True,j%3==0)
        if j%2==0:
            tail=add(tip,(.226,.184,-.081))
            f.leaf([a,b,tip,add(tip,(.117,.044,.009)),tail],Y,.043,
                   hue(0xE41118,0xFFB025),FLAME,m=12,n=6,wave=.27)
            f.tube([a,b,tip,tail],[.008,.018,.032,.001],hue(0xFF5013,0xFFE165),
                   FLAME,axis=Z,n=6,m=11)
    for j in range(8):
        u=j/7
        p=spline(guide,.07+.88*u)
        q=add(p,(.226+.084*u,-.301+.347*u*u,-.021))
        a=add(mix(p,q,.45),(.024,-.089,.025))
        _pinion(f,[p,a,q],.077,0xA21127,0xFFA712,True)
    for j in range(6):
        p=spline(guide,.08+.147*j)
        q=add(p,(.244,.21+.027*sin(j*2),-.053))
        f.leaf([p,add(p,(.166,.053,-.032)),q],Y,.047,hue(0xF1350D,0xFFCD51),
               FLAME,m=12,n=6,wave=.29)
    for d in SIDES:
        f.stroke([add(spline(guide,j/12),(0,0,.083*d*(1-j/16))) for j in range(13)],
                 [.022,.018,.014,.001],SAND,EDGE,16)
        for j in range(4):
            p=add(spline(guide,.088+j*.137),(0,0,.086*d))
            f.leaf([p,add(p,(.115,.014,-d*.007)),add(p,(.213,.113,-d*.031))],Y,.043,
                   hue(0x821437,0xFF9B16),PLUME,m=9,n=6)
    for i in range(6):
        p=add(spline(guide,.079+i*.132),(0,0,-.088+.008*i))
        q=add(p,(.262,.089,-.059))
        g=[p,add(p,(.129,-.051,-.024)),q]
        f.leaf(g,Y,.041,hue(0xB81427,0xFF7D17),FLAME,m=9,n=6,wave=.08)
        f.stroke(g,[.002,.008,.0015],0xFFC141,EDGE,9)
    f.gem(O,(.064,.077,.081),0xD7291D,MAGMA,n=9,m=6)


def seraph(f):
    f.gem(O,(.054,.058,.054),GILT,BRASS,n=9,m=6)
    guide=[O,(.148,.142,-.036),(.385,.407,-.101),(.628,.45,-.184),
           (.884,.529,-.263),(1.156,.696,-.359)]
    f.tube(guide,[.048,.076,.08,.051,.04,.007],hue(0xBC6D23,SAND),BRASS,axis=Z,n=9,m=20)
    for j in range(11):
        u=j/10
        p=spline(guide,.052+.91*u)
        tip=(.177+1.422*sin(1.438*u),-.476+.447*u+.893*u**2,-.213-.31*u)
        a=add(mix(p,tip,.54),(.085,-.116,.008))
        _pinion(f,[p,a,tip],.106,0xA19ACE,SNOW,trim=(j>6 or j%2==0))
    for j in range(9):
        u=j/8
        p=spline(guide,.03+.918*u)
        q=add(p,(.137+.259*u,-.35+.481*u*u,-.028))
        a=add(mix(p,q,.49),(.047,-.09,.018))
        _pinion(f,[p,a,q],.086,0xD9B999,CREAM,trim=j%3==0)
    for side in SIDES:
        trail=[add(spline(guide,j/15),(0,.053,.041*side)) for j in range(16)]
        f.stroke(trail,[.01,.021,.011,.002],GILT,BRASS,17)
        f.stroke([add(p,(0,-.014,side*.037)) for p in guide],[.024,.023,.003],CREAM,EDGE,14)
        for j in range(3):
            a=add(spline(guide,.19+.114*j),(0,0,.067*side))
            f.leaf([a,add(a,(.165,.027,0)),add(a,(.27,.158,-.035))],
                   Y,.056,hue(GILT,CREAM),BRASS,m=9,n=4)
        f.transform((.384,.402,.099*side-.108),Y,pi if side<0 else 0)
        lens(f,O,(.049,.071,.026),AZURE)
        f.pop()


def spine(f):
    # Two approximately metre-and-a-half segments meet at a free hinge.
    # The lateral fan has no vertical bias, to preserve its silhouette when rolled.
    coal=0x261738
    aft=[O,(.166,0,-.221),(.593,0,-.589),(.976,0,-.828),(1.217,0,-.935)]
    barb=[aft[-1],(1.355,0,-.666),(1.534,0,-.216),(1.628,0,.146),(1.679,0,.472)]
    f.gem(O,(.098,.108,.108),coal,HIDE,n=12,m=6)
    for i,p in enumerate((aft,barb)):
        widths=([.077,.12,.102,.073,.082],[.084,.087,.061,.038,.001])[i]
        f.tube(p,widths,hue(coal,0x884799),HIDE,axis=Y,n=11,m=24,power=.71,lobes=3)
        for d in SIDES:
            def rail(t):
                return add(spline(p,t),(0,d*spline(widths,t)*.958,0))
            f.stroke(rail,[.006,.014,.009,.002],OPAL,EDGE,23)
            for j in range(4):
                t=.025+.186*j
                q=add(rail(t+.214),(.006,d*.066,.043 if i==0 else -.051))
                f.tube([rail(t),rail(t+.091),rail(t+.151),q],
                       [.016,.039,.032,.001],hue(0x2C103D,OPAL),METAL,axis=Z,n=6,m=7)
        f.stroke(lambda t:add(spline(p,t),(spline(widths,t)*.977,0,0)),
                 [.01,.019,.007,.001],LILAC,EDGE,m=19)
    f.gem(aft[-1],(.154,.128,.128),0x462455,METAL,n=14,m=9)
    for d in SIDES:
        f.transform(aft[-1],X,-d*pi/2)
        f.band((0,0,.091),Z,.092,.018,0xC372CA,METAL,n=17,k=5)
        lens(f,(0,0,.119),(.057,.066,.024),CORAL,EYE,0x71278E)
        for j in range(3):
            a=(j-1)*.846
            f.tube([(0,0,.032),(.077*cos(a),.094*sin(a),.064),
                    (.168*cos(a),.201*sin(a),.186)],
                   [.027,.042,.001],hue(0x492362,LILAC),METAL,n=6,m=7)
        f.pop()
    for j in range(5):
        t=.172+.143*j
        p=spline(barb,t)
        f.tube([p,add(p,(-.078+.007*j,0,-.016)),add(p,(-.128+.011*j,0,-.157))],
               [.037,.051-.004*j,.001],hue(0x7A346F,LILAC),METAL,axis=Y,n=7,m=7)
    for j in range(3):
        t=.102+.107*j
        p=spline(aft,t)
        f.tube([p,add(p,(.068,0,.122)),add(p,(.271,0,.042))],
               [.055,.046,.001],hue(0x39203D,OPAL),METAL,axis=Y,n=8,m=8)


def _digits(f,kind):
    # Thumb opposition, four metacarpals and a different grasp for each hand.
    tiger=kind==1
    specter=kind==2
    soft,edge,skin=((COBALT,SILVER,SCALE),(SNOW,SILVER,FUR),(MIDNIGHT,LILAC,GHOST))[kind]
    for j in range(5):
        x=(j-1.5)*(.096 if tiger else .084)
        reach=[.255,.293,.281,.23,.178][j]
        curl=[.041,.069,.089,.123,.051][j]
        spread=1.19 if tiger else 1.62 if specter else 1.52
        if j<4:
            if specter:reach*=1.35
            knuckle=(x,.026,.147)
            middle=(x*1.17,.047,reach-.044)
            toe=(x*spread,-curl*(1.37 if specter else .71),reach+.062)
            tip=(x*spread*1.07,toe[1]-(.162 if not tiger else .049),toe[2]+(.221 if tiger else .154))
        else:
            knuckle=(-.116,-.035,.054)
            middle=(-.209,-.092,.126)
            toe=(-.214,-.122,.19)
            tip=(-.161,-.232,.284 if not tiger else .353)
        outer=add(mix(middle,toe,.33),(0,.022,.01))
        radii=([.044,.042,.028,.022] if specter else [.052,.059,.046,.034]
               if not tiger else [.063,.067,.056,.039])
        bone=[knuckle,middle,outer,toe]
        f.tube(bone,radii,hue(soft,edge if specter else soft),skin,n=8,m=11,power=.79)
        f.gem(middle,(radii[1],radii[1]*1.11,radii[1]*1.16),
              soft if tiger else 0x3651B2 if not specter else SMOKE,skin,n=8,m=5)
        claw=[add(toe,(0,.014,-.024)),add(mix(toe,tip,.38),(0,.026,.027)),tip]
        f.tube(claw,[.031,.023,.0007],hue(0x677CA3 if tiger else 0x345681 if not specter else 0x7930BB,
               edge),METAL if not specter else GLASS,[.041,.034,.0006],n=6,m=9,power=1.25)
        f.stroke([add(claw[0],(0,.034,0)),add(claw[1],(0,.024,0)),tip],
                 [.006,.008,.001],edge,EDGE,7)
        if tiger:
            f.gem(add(outer,(0,-.057,0)),(.037,.018,.039),0x48405B,HIDE,n=8,m=5)
            f.stroke([add(knuckle,(0,.053,0)),add(middle,(0,.071,0)),add(outer,(0,.057,0))],
                     [.017,.008,.001],INK,FUR,m=6)
        elif specter:
            f.stroke([add(knuckle,(0,.041,0)),add(middle,(0,.046,0)),
                      add(outer,(0,.034,0)),add(toe,(0,.021,0))],
                     [.003,.009,.007,.001],OPAL,EDGE,9)
        else:
            f.tube([add(middle,(0,.031,.022)),add(middle,(0,.086,0)),
                    add(middle,(0,.116,-.053))],
                   [.036,.027,.001],hue(0x2D39A8,CYAN),METAL,n=6,m=6)


def stormclaw(f):
    f.tube([(0,0,-.528),(0,0,-.409),(0,0,-.17),O,(0,0,.101),(0,.004,.202)],
           [.117,.165,.152,.144,.181,.137],hue(0x151A69,0x4541A3),SCALE,
           [.116,.159,.145,.132,.093,.064],n=14,m=22,power=.71)
    _digits(f,0)
    for j in range(4):
        z=-.351+.127*j
        y=[.139,.137,.128,.097][j]
        for i in range(-2,3):
            a=i*.55
            f.transform((0,0,z),Z,a)
            f.tube([(0,y-.008,.033),(0,y+.023,-.018),(0,y+.034,-.069),(0,y+.041,-.149)],
                   [.012,.052,.047,.002],hue(0x262988,0x5472EF),METAL,
                   [.017,.025,.021,.001],n=6,m=7,power=1.26)
            f.stroke([(0,y+.023,.008),(0,y+.057,-.051),(0,y+.047,-.138)],
                     [.003,.006,.001],AZURE,EDGE,m=6)
            f.pop()
    for j in range(4):
        f.transform((0,0,-.073-j*.113))
        f.tube([(0,.118,0),(0,.194,-.029),(0,.233+.017*j,-.114),
                (0,.244+.024*j,-.21)],
               [.066,.044,.024,.001],hue(0x372B8F,CYAN),METAL,n=9,m=10)
        f.pop()
    for d in SIDES:
        path=[(d*.179,.005,-.519),(d*.185,.055,-.381),(d*.233,.051,-.399),
              (d*.178,.03,-.211),(d*.222,.023,-.234),(d*.165,.059,-.119),
              (d*.216,.052,.043),(d*.162,.081,.105),(d*.197,.041,.199)]
        f.stroke(path,[.002,.013,.009,.001],CYAN,ARC,22)
        for i in (2,4,6):
            p=path[i]
            f.stroke([p,add(p,(d*.033,.037,.044)),add(p,(d*.041,.018,.128))],
                     [.008,.006,.001],SILVER,ARC,6)
    f.band((0,0,-.519),Z,.118,.022,COBALT,SCALE,n=16,k=6)


def tiger(f):
    f.tube([(0,0,-.324),(0,0,-.191),O,(0,0,.112),(0,0,.217)],
           [.135,.168,.166,.213,.157],hue(0xCAD0EC,SNOW),FUR,
           [.129,.156,.135,.115,.069],n=16,m=19,power=.644)
    _digits(f,1)
    f.gem((0,-.102,.077),(.112,.029,.086),SMOKE,HIDE,n=13,m=6)
    for j in range(12):
        f.transform(O,Z,tau*j/12)
        p=(0,.103,-.059)
        f.leaf([p,(0,.164,-.198),(.023,.212,-.34),(.026,.199,-.464+.057*(j%3))],
               X,.077,hue(SILVER,SNOW),FUR,twist=.23,m=10,n=6,wave=.11)
        if j%2==0:
            f.leaf([(0,.094,-.125),(.025,.176,-.19),(.046,.208,-.279)],
                   X,.049,hue(MIDNIGHT,INK),FUR,m=8,n=4)
        f.pop()
    for j in range(10):
        f.transform(O,Z,tau*j/10)
        f.tube([(0,.119,-.119),(.025,.152,-.226),(.021,.191,-.353)],
               [.028,.042,.001],hue(0xE6EEFA,SNOW),FUR,[.024,.018,.001],n=6,m=7)
        f.pop()
    for d in SIDES:
        for j in range(3):
            z=-.184+.112*j
            f.tube([(d*(.162+.009*j),.016,z-.036),(d*.144,.105,z-.006),
                    (d*.086,.144-.009*j,z+.014),(d*(.008+.015*j),.146-.009*j,z+.071)],
                   [.004,.031,.019,.001],INK,FUR,axis=Z,n=6,m=11)
    f.stroke([(0,.137,.04),(0,.146,-.097),(0,.142,-.265)],
             [.007,.014,.002],INK,FUR,11)
    f.band((0,0,-.317),Z,.136,.022,SNOW,FUR,n=19,k=6)


def specter(f):
    f.tube([(0,.021,-.392),(0,0,-.252),O,(0,0,.093),(0,0,.178)],
           [.103,.136,.131,.168,.142],hue(0x221033,INK),GHOST,
           [.112,.136,.124,.094,.068],n=12,m=15,power=.682)
    _digits(f,2)
    for i in range(4):
        x=(i-1.5)*.084
        f.tube([(x*.32,.071,-.218),(x*.56,.119,-.046),
                (x,.091,.095),(x,.063,.171)],
               [.009,.027,.023,.018],hue(0x381954,SMOKE),METAL,n=6,m=9)
    for i in range(8):
        f.transform(O,Z,i*pi/4)
        f.tube([(0,.098,.041),(.013,.124,-.111),(0,.157,-.239),
                (.079,.172,-.383),(.057,.208,-.529-.088*sin(i))],
               [.023,.061,.052,.036,.001],hue(0x100829,OPAL),GHOST,
               [.026,.031,.027,.014,.001],n=6,m=15)
        f.stroke([(.013,.137,-.111),(.027,.182,-.241),(.079,.172,-.378)],
                 [.003,.009,.001],OPAL,EDGE,m=8)
        f.pop()
    f.transform((0,.146,-.053),X,-pi/2)
    f.gem(O,(.093,.127,.029),INK,METAL,n=9,m=6)
    f.gem((0,0,.022),(.046,.069,.022),OPAL,EYE,n=9,m=6)
    f.gem((0,0,.044),(.008,.052,.006),INK,GLASS,n=7,m=4)
    for d in SIDES:
        f.stroke([(d*.126,.199,0),(d*.067,.038,.027),(d*.054,-.033,.029),(0,-.122,0)],
                 [.001,.016,.009,.001],LILAC,METAL,10)
    f.pop()


def _pinna(f,guide,widths,fur,pink,hare=False):
    # Shell, concave lining and a rolled lip follow the same curled rim.
    def cup(t,u,back=False):
        x,y,z=spline(guide,t)
        w=spline(widths,t)
        s=u*2-1
        return x+s*w,y-.025*s*t,z+(.59*s*s-.23 if not back else .88*s*s-.52)*w+.29*s*w
    f.grid(16,12,hue(fur,SNOW if hare else INK),FUR,
           lambda t,u:cup(t,u,True),False)
    f.grid(16,12,lambda t,u:blend(pink,fur,.42*t+abs(2*u-1)**3),FUR,cup,False)
    for j in range(2):
        f.tube(lambda t:cup(t,j),[.016,.023,.015,.003],fur,FUR,n=7,m=14)
        f.stroke(lambda t:cup(.101+t*.793,.131+.738*j),
                 [.003,.006,.001],0xFFBFBD if hare else 0xAB7ADE,EDGE,12)
        for i in range(0 if hare else 3):
            t=i*.092
            p=cup(.016+t,.087+.826*j)
            f.leaf([add(p,(0,-.009,-.006)),add(p,((2*j-1)*.024,.033,.028)),
                    add(p,((2*j-1)*.043,.063,.021))],
                   X,.023,hue(fur,CREAM if hare else SMOKE),FUR,m=6,n=4)
    for i in range(5):
        x=.21+i*.145
        p=cup(.039,x)
        tip=add(p,(.029*x,.069+.047*sin(x*5),.048))
        f.tube([p,add(p,(0,.033,.034)),tip],
               [.014,.022,.001],hue(fur,0xFFDAD6 if hare else LILAC),FUR,n=6,m=6)


def lynx(f):
    # The asymmetric stones echo the different eye colours without covering the eyes.
    for d in SIDES:
        f.transform(scale=(d,1,1))
        _pinna(f,[(.168,-.028,.028),(.181,.082,.04),(.207,.174,.014),
                  (.253,.247,-.021),(.277,.322,-.067)],
               [.119,.112,.073,.038,.001],MIDNIGHT,0xA953AC)
        f.tube([(.121,-.014,.035),(.153,.011,.157),(.21,-.016,.245),
                (.147,-.023,.274),(.046,-.064,.281),(.0,-.071,.285)],
               [.017,.017,.024,.017,.011,.008],
               hue(INK,0x86519E),METAL,axis=Y,n=7,m=12)
        f.stroke([(.216,-.011,.247),(.175,.009,.269),(.092,-.021,.283),
                  (.029,-.024,.285),(0,.017,.281)],
                 [.006,.011,.008,.002,.001],SILVER,BRASS,12)
        lens(f,(.152,-.021,.282),(.024,.019,.013),JADEITE if d==1 else AZURE,GLASS,SILVER)
        for i in range(2):
            x=.287+.002*i
            y=.042+.044*i
            f.band((x,y,.102),Y,.032-i*.003,.005,SILVER,METAL,n=16,k=5)
        f.stroke([(.314,.044,.114),(.317,.032,.117),(.317,.021,.117)],.003,SILVER,METAL,4)
        f.gem((.317,.023,.117),.013,JADEITE if d==1 else AZURE,JADE,n=8,m=5)
        f.pop()
    f.transform((0,-.051,.288),Z,.7854)
    lens(f,O,(.029,.029,.016),OPAL,GLASS,SILVER)
    f.pop()


def hare(f):
    for d in SIDES:
        f.transform(scale=(d,1,1))
        p=(.328,.683,-.093) if d<0 else (.282,.648,.086)
        _pinna(f,[(.116,-.031,-.007),(.135,.139,-.038),(.181,.336,-.113),
                  (.231,.496,-.127),(.278,.597,-.051),p],
               [.058,.067,.079,.092,.063,.003],SNOW,0xF57591,True)
        for i in range(5):
            f.gem((.063+i*.029,.009,.024),
                  (.029,.037,.032),0xFFE6DF,FUR,n=8,m=7)
        for i in range(4):
            p=(.066+.034*i,-.002,.061)
            f.leaf([p,add(p,(.003,.046,.011)),add(p,((i-1.5)*.027,.079-.012*i,0))],
                   X,.019,hue(0xFFD8DB,SNOW),FUR,m=8,n=4)
        f.pop()
    # A satin bow and a pair of stitched tails, below the folded ear only.
    f.transform((.133,.041,.071),Z,-.148)
    for d in SIDES:
        f.transform(scale=(d,1,1))
        f.tube([O,(.044,.012,.007),(.073,.019,0),(.074,.014,-.018),
                (.051,-.001,-.029),(.012,-.001,-.016)],
               [.012,.029,.036,.032,.02,.008],hue(CORAL,RUBY),SILK,
               [.006,.006,.009,.007,.008,.004],axis=Y,n=7,m=10)
        f.leaf([O,(.019,-.027,.017),(.051,-.051,.034),(.064,-.054,.069)],
               X,[.009,.017,.023,.017],hue(CORAL,RUBY),SILK,m=10,n=6)
        f.pop()
    f.gem((0,0,.013),.021,0xFFD0B9,JADE,n=9,m=6)
    f.pop()


def viper(f):
    # Elliptical shoulder saddle. Shingled jade lozenges thin out at the rim.
    dark=0x07473A
    f.tube([(0,-.193,0),(.018,-.091,0),(.018,.05,0),(.028,.144,0),(.038,.197,0)],
           [.149,.186,.205,.161,.021],hue(dark,0x068962),SCALE,
           [.158,.189,.206,.164,.025],n=18,m=14)
    for row in range(4):
        for i in range(7):
            a=(i-3)*.523+.16*(row%2)
            f.transform((.012,0,0),Y,a)
            x=[.161,.186,.179,.123][row]
            y=-.147+.092*row
            f.transform((x,y,0),Z,.087+.198*row)
            scale=0x19A66E if (row+i)%2 else 0x087651
            f.tube([(.041,-.096,0),(.029,-.046,0),(.019,-.003,0),(-.007,.064,0)],
                   [.001,.048,.071,.001],hue(0x2CE5A4,scale),JADE,
                   [.002,.021,.031,.001],axis=Z,n=6,m=6,power=1.47)
            f.stroke([(.042,-.093,0),(.055,-.023,0),(.041,.008,0)],
                     [.001,.005,.001],0xCCFA80,BRASS,6)
            f.pop()
            f.pop()
    for d in SIDES:
        f.transform(scale=(1,1,d))
        f.tube([(-.043,.14,.086),(.052,.177,.154),(.142,.191,.117),(.309,.227,.075)],
               [.019,.036,.029,.002],hue(0xC79E42,SAND),BRASS,n=8,m=11)
        f.tube([(.114,.121,.096),(.214,.153,.114),(.273,.142,.103),
                (.389,.267,.076)],
               [.074,.056,.032,.001],hue(dark,JADEITE),JADE,n=8,m=12)
        f.tube([(.134,-.012,.115),(.201,-.078,.149),(.232,-.193,.109),
                (.204,-.283,.057)],
               [.031,.038,.021,.001],hue(0x88AB7E,CREAM),METAL,n=7,m=12)
        f.pop()
    f.transform((.229,.028,0),Y,pi/2)
    lens(f,O,(.082,.097,.033),0xF3A62C,EYE,GILT)
    f.gem((0,0,.048),(.012,.076,.012),INK,METAL,n=7,m=5)
    for d in SIDES:
        f.stroke([(d*.149,.101,-.041),(d*.076,.061,.009),(d*.031,.088,.021),
                  (0,.123,.012)],
                 [.001,.019,.017,.006],dark,METAL,10)
    f.pop()


def mirror(f):
    # Silver image crystal. One real drop and a smaller image across the facet.
    cold=0x6685B0
    def point(a,r,z):
        return r*cos(a),r*1.203*sin(a),z
    def disk(t,u):
        r=spline([.001,.138,.174,.172,.129,.001],t)
        z=spline([-.045,-.034,-.019,.022,.049,.062],t)
        return point(tau*u,r,z)
    f.grid(5,12,lambda t,u:blend(cold,SILVER,.25+.13*t+.36*cos(tau*u+.76)),
           GLASS,disk,flat=True)
    for d in SIDES:
        f.transform(scale=(1,1,d))
        for i in range(2):
            r=.167+.017*i
            f.tube(lambda t:point(tau*t,r,.023-.018*i),.005 if i==0 else .008,
                   SILVER if i==0 else cold,METAL,n=8,m=36)
        for i in range(6):
            a=i*pi/3+pi/2
            p=point(a,.174,.019)
            q=point(a,.247 if i%3==0 else .213,.015)
            f.tube([point(a-.297,.172,.024),add(p,(-.013,.003,.008)),q,
                    add(p,(.013,-.003,.008)),point(a+.297,.172,.024)],
                   [.004,.013,.003,.013,.004],hue(SILVER,cold),METAL,n=6,m=10)
            f.gem(p,(.017,.022,.017),LILAC,JADE,n=7,m=4,flat=True)
        f.transform((.011,.003,.068),Z,-.352)
        f.tube([(0,.089,0),(-.013,.039,0),(-.019,-.015,0),(-.017,-.048,0),(-.011,-.065,0)],
               [.001,.022,.047,.037,.001],hue(CORAL,RUBY),GLASS,
               [.001,.017,.022,.017,.001],n=9,m=10,flat=True)
        f.stroke([(-.042,-.028,.019),(-.046,-.004,.018),(-.026,.043,.009)],
                 [.001,.008,.001],CREAM,EDGE,9)
        f.pop()
        for j in range(3):
            p=.067+.023*j
            f.stroke([(-p,.004,.05),(-p+.029,.071,.05),(.046-p,.12,.054)],
                     [.001,.005,.001],SILVER,EDGE,m=7)
        f.pop()
    f.tube([(.049,.105,.046),(.078,.08,.051),(.086,.043,.051),(.082,.031,.051)],
           [.001,.019,.024,.001],hue(SNOW,0x9E83DA),GLASS,n=8,m=7)


KITS={22:{0:glasswing,1:snack,2:sunwing,3:seraph,4:spine,5:stormclaw,
          6:tiger,7:lynx,8:hare,9:viper,10:specter,11:mirror}}
