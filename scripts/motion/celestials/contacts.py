"""Small secondary reactions for exposed contact tiles. Local floor is y=0.
Each part is a connected composition in a fixed local frame. No random emitters.
Numbers are consumed by ContactSculpt.java. Material and bone IDs by celestial.*.
"""
from forge import *

ION,HOT,VAPOUR,WAKE=28,29,30,31
MILK,FOAM,DEEP=0xF5FEFF,0x84E2FF,0x095FC0
HEAT,AMBER,SEED=0xEF440E,0xFF9D17,0xFFE477

def _wick(f,guide,width,pigment,style,m=13,n=6,ratio=.58,roll=0.,axis=X):
    f.tube(guide,width,pigment,style,lambda t:ratio*spline(width,t),axis=axis,
           n=n,m=m,twist=roll,lobes=3 if n>=8 else 0)

def _bead(f,center,radii,color,style,sides=6,rows=4):
    # Keep the two polar cross sections wider than one encoded coordinate
    # step. Thin contact droplets otherwise acquire collapsed cap triangles.
    def surface(t,s):
        u=(t-.5)*2.94
        face=radial(s*tau,sin(u),cos(u))
        return add(center,tuple(w*k for w,k in zip(face,radii)))
    f.grid(rows,sides,color,style,surface)

def steam(f):
    # The dense base flares into a hollow, billowing cap. Three wet folds
    # and a returning volute share a spine; none are camera-aligned.
    def cloud(t,s):
        a=s*tau+.51*sin(t*7.81)
        v=spline([.168,.083,.132,.162,.213,.161,.061],t)
        d=v*(1.+.169*sin(3*a+.78*t)+.091*cos(7*a-12.19*t)+.113*cos(5.5*t+a))
        p=(.087*t+.062*sin(7.19*t),.007+.692*t,.067*sin(6.1*t+.557))
        return add(p,(d*cos(a),.067*t*cos(a*3.-t*2.),.814*d*sin(a)))
    f.bind(11,[0.,.07,.16,.22])
    f.grid(19,21,hue(0x8DA9BC,0xE3FAFF),MIST,cloud)
    for i in range(3):
        def billow(t,s):
            a=2.39*i+2.711*t+.573*sin(8.64*t+i)
            u=(s-.5)*4.273
            r=spline([.063,.096,.131,.169,.067,.017],t)
            amp=1.+.133*sin(3.71*u+11.48*t)
            spine=add((.059*sin(7.13*t)+.059*t,.013+t*(.802-.069*i),.034*sin(9.2*t)),
                      radial(a+.16*t,.011,.072+.029*sin(12.1*t+a)))
            return add(spine,radial(a+u,.062*t*sin(u+6.*t),r*amp))
        f.bind(11,[.003,.08,.144,.29])
        f.grid(18,10,hue(0x9DB5C7,MILK),VAPOUR if i==1 else MIST,billow,False)
    f.bind(6,[0,.109,.152,.167])
    curl=[(-.107,.064,-.036),(-.149,.181,.051),(-.238,.269,.016),
          (-.223,.39,-.119),(-.144,.423,-.148),(-.099,.371,-.112),(-.122,.344,-.069)]
    _wick(f,curl,[.041,.083,.113,.074,.021],hue(0x8BA5BA,MILK),MIST,17,9,.627,-2.3)
    f.bind(30,.106)
    f.gem((-.016,.067,.011),(.259,.071,.19),0xD2EAF9,MIST,14,8)
    f.bind()

def surf(f):
    # A tapering rolling breaker; its back and lip share the same guide.
    def crest(t,u):
        x=.664*(u-.5)
        z,y=spline([(-.129,.004),(-.097,.056),(-.094,.196),(-.061,.286),
                    (.045,.342),(.161,.271),(.178,.203),(.141,.168)],t)
        amp=.191+.812*max(0,sin(pi*u))**.681
        return (x*(.88+.15*t),y*amp*(1+.117*cos(11*u)+.051*sin(31*u)),
                z+.057*sin(8.21*u+t*2.)*t-.453*x*x)
    f.bind(30,[0.,.064,.175,.211])
    f.grid(16,21,lambda t,s:blend(0x0A559F,0x65D6FF,.91*t+.14*sin(s*25.)),WATER,crest,False)
    for d in range(6):
        s=(d+.46)/6
        path=[crest(t/14,s+.014*sin(t*.707))for t in range(15)]
        _wick(f,path,[.005,.013,.024,.016,.002],hue(DEEP,MILK),ICE,13,6,.641,.88*d)
    f.bind(30,[.121,.196,.134])
    for j in range(2):
        path=[crest(.641+.244*j+.029*cos(i*.557),i/22) for i in range(23)]
        _wick(f,path,[.001,.019,.027,.022,.007],hue(FOAM,MILK),
              GLASS if not j else WAKE,22,7,.814,1.77,Y)
    for d in SIDES:
        guide=[crest(.584,.5+.171*d),crest(.731,.517+.263*d),
               (.245*d,.324,.096),(.308*d,.291,.125),(.333*d,.221,.164)]
        _wick(f,guide,[.004,.021,.011,.003],hue(0x3DAEF8,MILK),ICE,11,6,.521,.512)
    f.bind()

def discharge(f):
    # Each branch returns to the substrate. Sleeves are wider than the
    # conductive cores. Paired electrodes never separate when the rig bends.
    trunk=[(-.042,.003,-.375),(-.018,.127,-.326),(-.103,.178,-.24),(.016,.201,-.187),
           (-.039,.256,-.097),(.083,.239,-.046),(.025,.336,.052),(.137,.283,.093),
           (.08,.236,.18),(.119,.127,.243),(.054,.114,.302),(.044,.003,.374)]
    branches=[
        [trunk[3],(.083,.181,-.234),(.136,.189,-.147),(.232,.091,-.166),(.277,.108,-.084),(.348,.004,-.142)],
        [trunk[6],(-.036,.282,.112),(-.144,.266,.046),(-.128,.176,.144),(-.236,.079,.134),(-.277,.008,.221)],
        [trunk[7],(.214,.266,.052),(.196,.168,.15),(.318,.122,.084),(.291,.004,.011)],
        [trunk[4],(-.124,.162,-.134),(-.204,.202,-.075),(-.268,.087,-.102),(-.311,.014,-.212)]]
    for i,path in enumerate([trunk]+branches):
        r=.017 if i==0 else .009
        n=(len(path)-1)*2
        f.bind(15,lambda t:.536*sin(pi*t))
        _wick(f,path,[r*.261,r,r*.711,r*1.23,r*.317],hue(0x63CAFF,MILK),
              ARC,n,5,.92,.566)
        _wick(f,path,[.006,2.7*r,1.837*r,2.51*r,.003],
              0x1288FD,GLASS,n,6,.68,1.327)
    f.bind()
    for p in (trunk[0],trunk[-1]):
        for d in SIDES:
            b=1 if p[2]<0 else -1
            f.stroke([p,add(p,(.068*d,.032,.061*b)),add(p,(.118*d,.003,.041*b))],
                     [.012,.006,.001],0xB0F1FF,ION,4)

def _crystal(f,p,tip,r,n,seed,colors,style,depth=.69,rough=.136,grain=False):
    """Hard-edged closed prism, chipped asymmetric planes and a tapered crown."""
    direction=unit(sub(tip,p))
    width=unit(cross(direction,Y if abs(direction[1])<.79 else Z))
    across=cross(direction,width)
    def plane(t,s):
        a=s*tau+seed
        phase=cos(3.*a+seed)-.594*sin(7.*a)
        d=spline([.039,.778,1.04,.939,.711,.039],t)*(1.+rough*phase)
        y=spline([0.,.077,.208,.714,.873,1.],t)+.37*rough*phase*sin(pi*t)
        skew=.17*t*cos(2*seed)
        return add(mix(p,tip,y),add(mul(width,r*d*cos(a+skew)),mul(across,r*d*depth*sin(a+skew))))
    f.grid(5,n,lambda t,v:blend(colors[0],colors[1],.071+.768*t+.112*cos(v*tau*3.+seed)),
           style,plane,flat=True)
    if grain:
        for offset in (.35,.55):
            path=[plane(offset+.057*sin(a*4.12+seed),a/n)for a in range(n+1)]
            f.stroke(path,[.001,.004,.003,.002],colors[1],style,n)
    return plane

def _slate(f,base,a,length,width,height,seed,sides=7):
    # Follow the exposed layers around the torn plate, including bevels
    # and an oblique break which reveals its lighter upper stratum.
    def corner(t,s):
        b=s*tau+.147*seed
        bed=spline([.017,.846,1.,.991,.959,.803,.021],t)
        lift=spline([0.,.074,.298,.639,.89,1.,1.012],t)
        r=bed*(.916+.081*cos(5*b+seed)+.163*sin(4*b-1.74*seed))
        q=length*r*sq(cos(b),.511)
        w=width*r*sq(sin(b),.521)
        up=height*lift*(.96+.132*cos(3.*b+seed)*bed)+.412*q+.241*w
        return add(base,add(radial(a,up,q+.057*lift),radial(a+pi*.5,0,w)))
    def stone(t,s):
        if t>.78:return blend(0x635F66,0xC2B6A1,.316+.271*t+.257*sin(12.57*s+seed))
        return blend(0x231F29,0x968478,.782*t+.139*cos(tau*s*3.+seed))
    f.grid(6,sides,stone,STONE,corner,flat=True)
    path=[corner(.54+.042*sin(2.52*i+seed),i/sides)for i in range(sides+1)]
    f.stroke(path,[.001,.004,.003,.002],0x857C78,STONE,sides)
    return corner

def rubble(f):
    layout=[(.017,.016,.182,.128,.091,2.074),(.117,-.083,.143,.112,.077,5.72),
            (-.126,-.027,.119,.141,.092,3.56),(.067,.153,.083,.109,.055,.87),
            (.123,.067,.059,.064,.114,.1),(-.134,.14,.087,.071,.063,2.01),
            (-.011,-.167,.079,.108,.049,-1.72),(-.159,-.134,.053,.082,.048,-2.76)]
    for i,(x,z,h,l,w,a) in enumerate(layout):
        plane=_slate(f,(x,.003,z),a,l,w,h,1.371*i)
        if i<6:
            seam=[plane(.816+.094*sin(1.141*t+.61*i),(t*.767+.327*i)/7)for t in range(7)]
            f.stroke(seam,[.001,.004,.003,.001],0xD8C39F,STONE,7)
        if i in (1,2,5):
            p=(x,.087,z)
            _crystal(f,p,add(p,radial(a+.146,.139,.091)),.045,5,a,
                     (0x3C3440,0xB4B0A6),STONE,.594,.12)

def bark(f):
    # Split fibres are seen edge-on and across the torn top of each slat.
    # Exposed pale sapwood and dark bark are different faces of one splinter.
    for i in range(6):
        a=i*2.39+.56
        base=radial(a,.009,.037+i*.009)
        h=(.376,.176,.091,.223,.156,.092)[i]
        length=(.143,.216,.225,.198,.189,.213)[i]
        def edge(t,s):
            b=s*tau
            r=spline([.413,.921,1.,.938,.887,.859,.029],t)
            u=spline([.0,.144,.31,.611,.819,.961,.983],t)
            d=sin(3.*b+i*.79)
            u+=.12*d*u**4+.079*sq(cos(b),.397)*u*u
            q=.037*sq(cos(b),.43)*r+.007*sin(5.3*t)*cos(b)
            w=.061*sq(sin(b),.43)*r
            return add(base,add(radial(a,h*u,q+length*u),radial(a+pi*.5,.19*w,w)))
        def albedo(t,s):
            if t>.824:return blend(0x865430,0xFFCF9F,.473+.211*cos(s*7.+t))
            return blend(0x4F2E20,0xC79256,.419+.317*sin(6.283*s+.081*t))
        f.grid(6,8,albedo,HIDE,edge,flat=True)
        for k in range(3):
            g=[edge(t/11,.137+.197*k+.009*sin(.577*t))for t in range(12)]
            f.stroke(g,[.002,.004,.002],0xEEC087 if k%2 else 0x744128,HIDE,8)
        if i<3:
            f.bind(9,[0,.101,.223,.143])
            leaf=[base,add(base,radial(a-.47,.093,.048)),add(base,radial(a-.71,.157,.142)),
                  add(base,radial(a-.93,.129,.223))]
            f.leaf(leaf,radial(a+.66),.066,hue(0x245435,0x8DBF41),PETAL,
                   None,-.421,10,6,wave=.089)
            f.stroke(leaf,[.004,.006,.002],0xBDDD7C,JADE,9)
            f.bind()
        else:
            sliver=[base,edge(.538,.19),edge(.821,.19),
                    add(edge(.859,.19),radial(a+.188,.067,.069))]
            _wick(f,sliver,[.017,.021,.012,.001],hue(0x603C29,0xF7CA8D),HIDE,8,5,.53,.443)

def rime(f):
    for i,(a,h,r) in enumerate(((1.63,.451,.071),(.31,.329,.094),(2.67,.284,.075),
                               (4.31,.286,.067),(5.58,.193,.051),(3.72,.139,.052),(1.14,.127,.048))):
        p=radial(a,.003,.008+.019*i)
        tip=radial(a+.063*i,h,.092+.178*sin(i*2.43)**2)
        plane=_crystal(f,p,tip,r,7,a,(0x236EBD,MILK),ICE,.716,.117)
        for j in (1,4):
            path=[plane(t/9,j/7)for t in range(10)]
            f.stroke(path,[.001,.005,.003,.001],0xCEF6FF,GLASS,9)
        if i<4:
            for j in (0,2,4):
                path=[plane(.211+.181*t/5+.067*cos(1.71*t+j),(j+t*.18)/7)for t in range(6)]
                f.stroke(path,[.001,.004,.001],FOAM,ICE,5)
        if i%2==0:
            p=radial(a-.471,.055,.193)
            f.gem(p,(.079,.051,.044),hue(0x9DD4E7,MILK),ICE,7,5,.621,True)


def flare(f):
    # A compressed cinder bed is visible through the moving flame sheath.
    for i in range(4):
        a=i*2.34
        base=radial(a,.003,.097)
        _crystal(f,base,radial(a,.07+.03*(i%2),.213),.064,6,a,
                 (0x321B24,0xEC3912),MAGMA,.817,.14)
    for i in range(5):
        h=(.654,.481,.426,.319,.279)[i]
        path=[]
        for j in range(19):
            t=j/18;a=2.37*i+2.71*t+.42*sin(5.*t)
            d=(.03 if not i else .127)+.043*sin(t*8.11+i*3.16)
            path.append(add(radial(a,.009+h*t,d),(.103*t*t,0,.042*t)))
        f.bind(31,[.011,.081,.191,.281])
        _wick(f,path,[.041,.071,.054,.038,.021,.002],hue(AMBER,HEAT),HOT,
              18,8,.654,1.94)
        if i<3:
            _wick(f,path,[.021,.032,.019,.002],hue(0xFFE87D,HEAT),FLAME,12,6,.754,1.7)
    f.bind()

def shoots(f):
    # A few long sapphire sheaths with an unbroken living gold nerve.
    for i,(a,h,r) in enumerate(((.771,.617,.084),(2.57,.457,.229),
                               (5.83,.423,.32),(3.54,.316,.334),(1.91,.276,.315))):
        path=[]
        for j in range(17):
            t=j/16
            b=a+.56*sin(3.5*t+.55*i)
            path.append(add(radial(b,.009+h*(t+.171*sin(2.8*t)),r*t**1.56),
                            (.042*sin(t*7.11)*t,0,.048*cos(t*8.+i)*t)))
        axis=radial(a+1.376)
        f.bind(9,[0.,.167,.672,.962])
        f.leaf(path,axis,[.019,.041,.057,.053,.038,.014,.003],
               lambda t,v:blend(0x023C8E,0x33D1FF,.113+.434*t+.23*abs(2*v-1)),
               PETAL,None,.871,16,7,wave=.031)
        f.stroke(path,[.006,.009,.006,.001],hue(0xFEB21B,SEED),BRASS,15)
        if i<3:
            _wick(f,path,[.019,.026,.021,.008,.002],hue(0x094B97,FOAM),GLASS,
                  11,5,.297,.872,axis)
    f.bind()

def begonia(f):
    # Nine raised stamens. Separate cup, supporting wood and lower jade fan.
    path=[(-.04,.002,.026),(-.092,.108,.046),(-.023,.198,.004),(.001,.258,0.)]
    f.tube(path,[.035,.021,.014],hue(0x684020,0x6E9B57),HIDE,n=6,m=11)
    for i in range(3):
        a=i*2.53+.52
        p=path[1]
        guide=[p,add(p,radial(a,.077,.121)),add(p,radial(a+.171,.086,.218))]
        f.bind(9,[0.,.327,.657])
        f.leaf(guide,radial(a+1.57),.07,hue(0x146854,0x4BF1AF),JADE,
               None,.54,8,6,wave=.117)
        f.stroke(guide,[.004,.007,.001],0xB2F1A2,JADE,8)
    for i in range(9):
        a=i*tau/9+.148
        def petal(t,s):
            wide=.097*max(0.,sin(pi*t**1.56))**.477+.002
            z=(2*s-1)
            rise=.055*t+.102*t*t+.027*z*z+.046*sin(4.*t+i*.617)*t
            base=radial(a+.217*t,.244+rise,.016+.198*t)
            return add(base,radial(a+pi*.5+.174*t,.022*t*t*cos(4.*z),wide*z))
        f.bind(9,[0,.296,.631,.904])
        f.grid(9,7,lambda t,s:blend(0xA2174B,0xFFE1EF,.127+t*.687+.051*cos(24*s)),PETAL,petal,False)
        f.bind()
        guide=[(.0,.262,0.),radial(a,.306,.026),radial(a,.361+.024*cos(i*2.218),.054)]
        f.stroke(guide,[.003,.004,.002],SEED,BRASS,4)
        _bead(f,guide[-1],(.011,.016,.011),0xFFF1B8,EDGE,5,3)

def chrysanthemum(f):
    # Layered gold ligules with recurved tips and an amber centre.
    for i in range(21):
        a=i*2.399963
        j=i%3
        dist=(.263,.186,.116)[j]
        h=(.141,.204,.271)[j]
        guide=[radial(a,.02,.011),radial(a+.075,h*.291,dist*.481),
               radial(a+.192,h*.663,dist*.823),radial(a+.224,h,dist),
               radial(a+.31,h+.033,dist*.916),radial(a+.372,h+.023,dist*.828)]
        f.bind(9,[0,.183,.631,.814])
        f.leaf(guide,radial(a+1.75),[.014,.033,.041,.034,.021],
               lambda t,v:blend(0xB94D00,0xFFEF77,.132+.721*t+.084*cos(tau*v)),PETAL,
               None,.37,9,5,tip=.27,wave=.137)
        if j==0:f.stroke(guide,[.002,.005,.002],0xFFF1AA,BRASS,7)
    f.bind()
    f.gem((0,.162,0),(.064,.092,.065),0xF7B513,BRASS,10,6)
    _wick(f,[(.048,-.012,.0),(.014,.064,-.012),(-.011,.149,.017)],
          [.021,.047,.068],hue(0x725B16,0xD79924),JADE,7,7,.62,1.045)

def shear(f):
    # A hot bevel and a blue cutting lip, both aligned with local +Z.
    for i in SIDES:
        def blade(t,s):
            v=.076+.924*sin(t*pi)**.71
            x=i*(.016+.103*v+.117*v*s+.034*sin(4.923*t))
            return (x,.008+v*(.18+.055*i+.087*sin(t*3.72))*s-.059*v*s*s,.794*(t-.5))
        f.bind(15,lambda t:.231*sin(pi*t))
        f.grid(21,9,lambda t,v:blend(0x0556B4 if i==1 else 0xB3400B,
                                    FOAM if i==1 else SEED,.117+.852*v),
               GLASS,blade,False)
        for j in range(3):
            guide=[blade(t/18,1.-j*.273)for t in range(19)]
            _wick(f,guide,[.001,.009,.012,.006,.001] if not j else [.001,.005,.002],
                  (0xCDFFFF if i==1 else 0xFFE5A4) if not j else (0x28C2FF if i==1 else AMBER),
                  EDGE if not j else WATER,16,6,.427,.531)
    f.bind()
    f.tube([(.0,.008,-.404),(.0,.037,-.204),(.0,.117,.121),(.0,.017,.394)],
           [.001,.015,.009,.001],0xDAF5FF,METAL,n=7,m=18)

def venom(f):
    # The primary lobe stretches into a bent meniscus; the drips remain
    # anchored in the surface film as it collapses toward the centre.
    f.bind(30,.118)
    f.gem((0,.045,0),(.334,.057,.206),hue(0x0C4B28,0x67D243),JADE,18,8,.823)
    for i in range(5):
        a=i*2.57+.32;h=(.417,.191,.291,.178,.221)[i]
        stem=[radial(a,.027,.043),radial(a,.081,.112),radial(a+.16,h*.714,.177),
              radial(a+.473,h,.194),radial(a+.841,h*.83,.219),radial(a+.999,h*.593,.226)]
        f.bind(30,[0.,.162,.314,.331])
        _wick(f,stem,[.061,.057,.063,.026,.017,.004],hue(0x0A704F,0xACF63E),
              JADE,13,8,.78,1.74)
        if i<3:
            _bead(f,stem[-1],(.023,.043,.027),hue(0x367300,0xC8F564),GLASS,8,5)
        if i%2==0:
            f.bind(30,.109)
            f.gem(radial(a,.086,.132),.057,0x713798,ICE,9,6)
    f.bind()

def prism(f):
    # A refracted fan of seven cuts, not a closed halo.
    colors=(0xFF524A,0xFF9726,0xFFE062,0x40EFA4,0x45E6FF,0x346AFF,0xA46AFF)
    for i,c in enumerate(colors):
        a=(i-3)*.35
        base=(.061*sin(a),.003,.027*cos(1.31*i))
        tip=(.324*sin(a),.167+.33*cos(1.43*a),.143*cos(i*2.53))
        f.bind(9,[0,.21,.483,.647,.912])
        plane=_crystal(f,base,tip,.06-.007*(i%2),6,1.571*i,
                       (blend(c,0x0646A3,.42),blend(c,MILK,.14)),GLASS,.741,.017)
        for v in (0,3):
            g=[plane(j/8,v/6)for j in range(9)]
            f.stroke(g,[.001,.005,.002],blend(c,MILK,.52),GLASS,8)
        f.bind()
        if i in (1,3,5):
            a+=2.479
            tip=radial(a,.197-.031*cos(i),.192)
            _crystal(f,(.013,.002,.018),tip,.077,6,a,(c,MILK),ICE,.782,.038)

def snare(f):
    # Wing-thin ink folds find a foothold, with silk drawn between tips.
    fingers=[]
    for i in range(5):
        a=i*2.457+.632
        h=.373+.091*sin(i*1.592)
        path=[radial(a,.007,.027),radial(a+.14,.054,.172),
              radial(a+.31,h*.374,.31),radial(a+.52,h*.869,.271),
              radial(a+.774,h,.143),radial(a+1.121,h*.863,.11)]
        fingers.append(path)
        f.bind(6,[.0,.059,.126,.213,.174,.059])
        _wick(f,path,[.013,.044,.061,.031,.019,.002],
              hue(0x180B36,0xBA77FF),GHOST,16,8,.593,i*.721)
        guide=[add(p,radial(a+.927,.0,.017*sin(pi*j/5)))for j,p in enumerate(path)]
        f.stroke(guide,[.001,.005,.009,.001],0x9041CF,SILK,11)
    f.bind()
    for i in range(5):
        u,v=fingers[i][3],fingers[(i+2)%5][3]
        f.stroke([u,add(mix(u,v,.51),(0.,-.117,0.)),v],[.004,.001,.005],0xDFBDFF,SILK,9)

KITS={24:{0:steam,1:surf,2:discharge,3:rubble,4:bark,5:rime,6:flare,7:shoots,
          8:begonia,9:chrysanthemum,10:shear,11:venom,12:prism,13:snare}}
