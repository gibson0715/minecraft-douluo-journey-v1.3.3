"""Interchangeable anatomical parts, built in the same rest pose as their spirit."""
import numpy as np
import creatures as T
from wakes import *
def append(f,src,select,origin,scale=1,rig=0):
    p,n,c,faces,m,j,w=src
    faces=faces[select[faces].all(axis=1)]
    ix,compact=np.unique(faces.ravel(),return_inverse=True)
    assert len(faces)>60,len(faces)
    f.bind(rig)
    before=f.count
    for k in ix:
        pt=mul(sub(p[k],origin),scale)
        color=sum(round(v)<<i for v,i in zip(c[k],(16,8,0)))
        f.put(pt,n[k],float(pt[1]),float(pt[2]),color,m,1.)
    f.faces.extend((compact+before).tolist())
    f.bind()
def dragon_head(f,body):
    x,y,z=body[0].T
    select=((z>.318)&(y>.185))|((z>1.367)&(y>-.603))
    append(f,body,select,(.12,.823,1.118))
    guide=[(.09,-.053,-.064),(.161,-.114,-.474),(.032,-.165,-1.11),
           (-.194,-.271,-1.743),(-.321,-.184,-2.35)]
    f.bind(1,[0,.3,.6,1.])
    f.tube(guide,[.294,.391,.282,.124,.001],hue(0x1B318D,0x785BFF),SCALE,n=23,m=29,lobes=6)
    for i in range(7):
        a=i*tau/7
        path=[add(p,(cos(a+.52*k)*r,sin(a+.52*k)*r,0)) for k,(p,r)in enumerate(zip(guide,(.38,.432,.389,.21,.003)))]
        fibril(f,path,.105,hue(0x2E0B61,0x3899FF),TRAIL,.54,19)
        if i%2:fork(f,path[1],path[3],.029,8+i)
    f.bind()

def phoenix_head(f,body,raw):
    x,y,z=raw.T
    select=(x>-.46)&(x<.05)&(y>1.595)&(z>.08)
    append(f,body,select,(-.009,.436,.625))
    # The neck tapers to the keel at its origin. Only the crowned heads are
    # instanced. Their paired orientation and timing are in CelestialScore.
    path=[(0,-.694,-.46),(0,-.43,-.423),(0,-.245,-.182),(0,.012,.003),(0,.237,.108)]
    f.tube(path,[.026,.168,.127,.14,.091],hue(0x7D071C,0xFF7512),PLUME,axis=X,m=14,n=11,lobes=4)
    for d in SIDES:
        for i in range(3):
            r=.069+.019*i
            f.leaf([(d*r,.164-.075*i,.062-.06*i),(d*(r+.05),.20-.064*i,-.09-.064*i),
                   (d*(r+.061),.313-.046*i,-.293-.072*i),(d*(r+.139),.43-.056*i,-.48-.06*i)],
                   (.58,1,.11),.101,hue(0xB61C1C,0xFFD755),PLUME,None,d*.81,10,4,wave=.091)
        fibril(f,[(0,.38,.146),(.044*d,.646,.033),(.123*d,.816,-.21),(.212*d,.887,-.523)],
               .066,0xEF482A,INFERNO,1.21,11)
def spear_claw(f):
    # Palm plates articulate into four talons and one internal spur.
    f.bind(2,[.51,.31,.12,0])
    f.tube([(0,.04,-1.48),(.0,-.09,-.88),(0,.038,-.404),(0,0,.106)],
           [.008,.24,.278,.445],hue(0x17144B,0x266DD6),SCALE,[.017,.22,.219,.164],m=23,n=18,lobes=4)
    f.gem((0,0,.056),(.43,.167,.271),0x1659C4,SCALE,n=14,m=10)
    f.bind(13,.53)
    for i in range(-2,3):
        x=i*.176;h=.346-.046*i*i;z=.77-.061*i*i
        knuckle=(x*1.38,h*.7,z*.83)
        route=[(.73*x,.07,.008),(x*1.03,h*.53,.24),knuckle,(x*1.47,-.012,z)]
        f.tube(route,[.109,.131,.126,.077],hue(0x1B2955,0x277FF9),SCALE,n=12,m=12)
        for t in (1,2):
            f.gem(route[t],(.115,.124,.123),hue(0x25229D,0x3D95FD),SCALE,n=11,m=8,power=.8)
        tip=(x*1.62,-.425-.04*i,z+.267)
        f.tube([knuckle,route[-1],(x*1.534,-.184,z+.183),tip],[.064,.083,.046,.001],
               hue(0x80ADFF,0xE6FFFF),ICE,n=8,m=8,flat=True)
        f.stroke([(.77*x,.167,.03),(x,.295,.24),add(knuckle,(0,.132,0)),add(route[-1],(0,.09,.026)),tip],
                 [.006,.014,.009,.003],0x67D8FF,EDGE,13)
        if i%2==0:fork(f,(.43*x,.092,-.885),knuckle,.017,.62+i)
    f.bind()

def spark(f):
    # A wide return stroke with one branching tip.
    path=[(.083,.163,-1.44),(-.12,.12,-.66),(.13,.14,-.26),(.07,-.07,.387),(-.094,-.146,.73),(0,0,1.72)]
    f.bind(15,[.31,.93,.84,0])
    f.tube(path,[.019,.116,.117,.173,.129,.001],hue(0x240469,0x358AFF),ICE,n=8,m=17,flat=True)
    for i in range(4):
        a=i*1.57+.82
        branch=[add(p,(cos(a+k)*r,sin(a+k)*r,0))for k,(p,r)in enumerate(zip(path,[.69,.249,.134,.36,.19,.0]))]
        for k in range(1,5,2):fork(f,branch[k-1],branch[k+1],.023+i*.004,i+k*.37)
        fibril(f,branch,.107,hue(0x410BEB,0x98DFFF),TRAIL,.91,22)
    f.bind()

def quill(f):
    # Lancet feather with independent barbs, translucent flag and a sharp shaft.
    axis=(1,0,0)
    path=[(0,.165,-1.27),(.18,.044,-.66),(.149,-.041,0),(.053,.016,.529),(0,.078,1.04)]
    f.bind(6,[.41,.147,.041,0])
    f.leaf(path,axis,[.002,.184,.27,.132,.001],hue(0xA20B2A,0xFFB326),PLUME,None,.16,32,10,wave=.181)
    for side in SIDES:
        for j in range(14):
            t=.149+.053*j
            x=.318*side*sin(t*pi)**.74
            f.leaf([spline(path,t+.14),add(spline(path,t+.017),(x*.47,.027,0)),
                 add(spline(path,max(.0,t-.129)),(x,.102,.0))],(.035,.03,1.),.067,
                 hue(0xBA1413,0xFFDD42),PLUME,None,.14*side,9,4,wave=.134)
        guide=[add(q,(.23*side*sin(i*.79),.06,-.37*(1-i/4)))for i,q in enumerate(path)]
        fibril(f,guide,.153,0xFE653D,INFERNO,-.61,27,.24)
    f.stroke(path,[.004,.026,.028,.044,.001],0xFFDA71,EDGE,21)
    f.bind()
def plume(f):
    # Jet travels from the contact towards the beak, with slower, darker margins.
    f.bind(6,[0.,.28,.51,.7])
    p=[(.0,0,1.4),(.014,.095,.621),(-.038,.034,-.048),(.087,-.122,-.71),(-.13,.154,-1.9)]
    f.tube(p,[.017,.187,.25,.163,.001],hue(0xFFE18F,0x9C0835),FLAME,m=34,n=17,twist=2.2,lobes=6)
    for i in range(9):
        a=i*tau/9;swirl=.52+.14*cos(3*i)
        path=[add(q,(cos(a+swirl*k)*r,sin(a+swirl*k)*r,-.15*k*abs(sin(i))))for k,(q,r) in
              enumerate(zip(p,(.04,.251,.235,.39,.438)))]
        fibril(f,path,.168+.057*sin(12.73*i),hue(0xEF000F,0xFFAC2C),INFERNO,1.83,29,.51)
        if i%3==0:f.stroke(path,[.012,.039,.033,.001],0xFF8F23,EDGE,m=22)
    f.bind()
def meridian(f):
    for j in range(7):
        a=tau*j/7
        f.bind(6,[.11,.27,.64,1.])
        x=cos(a);y=sin(a)
        path=[(.01*x,.01*y,-.342),(.132*x,.132*y,-.067),(.299*x,.299*y,.127),(.30*x,.30*y,.56),(.22*x,.22*y,.996)]
        f.leaf(path,(-y,x,.05),[.012,.092,.114,.089,.002],hue(0x99052C,0xFFDA34),PLUME,0xFF8416,.322,17,5)
        fibril(f,path,.132,hue(0xFF0D15,0xFFD348),INFERNO,.41,18)
    f.bind()
    f.gem((0,0,.038),(.25,.25,.508),0xFD7231,FLAME,n=17,m=14)

def paw(f,shade=False):
    fur,tip,claw=(0x1C0F48,0x8634DF,0xC896FF) if shade else (0x463246,0xFFEEBD,0xFFDD54)
    f.bind(13,[0.,.238,.413,.871])
    f.tube([(0,.23,-1.16),(.0,.27,-.69),(0,.158,-.347),(0,.078,.148)],
           [.003,.222,.248,.406],hue(fur,tip),FUR,[.015,.311,.212,.148],m=14,n=13)
    f.gem((0,.078,.104),(.437,.278,.378),hue(fur,tip),FUR,n=16,m=12,power=.79)
    for k in range(4):
        x=(k-1.5)*.224
        o=(1 if k in (0,3) else 0)
        z=.471-.086*o
        path=[(x,.039,z),(x*1.16,.025,z+.273),(x*1.25,-.087,z+.407),(x*1.24,-.39,z+.485+.182*shade)]
        f.gem(path[0],(.139,.2-.031*o,.178),hue(fur,tip),FUR,n=14,m=9)
        f.gem((x,-.133,z),(.096,.047,.132),fur,HIDE,n=11,m=5)
        f.tube(path,[.062,.098,.045,.002],hue(fur,claw),METAL,[.084,.103,.053,.001],n=10,m=10,flat=True)
        f.stroke([add(p,(0,.074*(1-.33*i),.038))for i,p in enumerate(path)],
                [.012,.019,.014,.002],claw,EDGE,m=12)
        for j in range(2):
            d=j*2-1
            q=[(x,.183,z),(x*1.08,.325,.206),(x*1.12,.36,-.254),(x*1.38,.58+.081*o,-.676+d*.122)]
            f.leaf(q,(1.,.14,.21),.089,hue(fur,tip),FUR,claw,.63*d,m=13,n=4)
            if j==1:fibril(f,q,.108,claw,TRAIL,.32)
    f.bind()
def fang(f,shade=False):
    dark,edge=(0x200D55,0xCB80FF) if shade else (0x8F591D,0xFFEB87)
    f.bind(8,[0,.01,.28,.53])
    path=[(0,-.322,-1.21),(.102,.082,-.644),(.123,.334,.102),(.066,.23,.676),(0,-.32,1.236)]
    f.tube(path,[.001,.136,.113,.075,.001],hue(dark,edge),METAL,[.008,.223,.261,.151,.002],
           n=8,m=21,twist=.23,flat=True)
    f.stroke([add(p,(0,h,0))for p,h in zip(path,[.002,.188,.255,.13,0])],[.002,.026,.024,.017,.001],edge,EDGE,23)
    for d in SIDES:
        x=.13*d
        guide=[(0,-.035,-1.49),(x,.278,-.71),(x*.7,.593,.08),(x,.418,.71),(0,-.276,1.19)]
        fibril(f,guide,.172,hue(dark,edge),TRAIL,.49*d,19,.239)
        for j in range(4):
            t=.18+.139*j
            v=spline(path,t)
            f.leaf([add(v,(.082*d,.133,.053)),add(v,(.151*d,.045,-.132)),add(v,(.171*d,-.184,-.342))],
                   (.31,.23,1.),.081,hue(edge,dark),SILK,edge,d*.65,11,4)
    f.bind()
def roar(f,body,shade=False):
    x,y,z=body[0].T
    select=(y>.172)&(z>.719)
    pos=(.053,.56,1.101) if not shade else (.061,.65,1.107)
    append(f,body,select,pos,1.47)
    for d in SIDES:
        for j in range(6):
            x=.366-.013*j
            path=[(x*d,.215-.071*j,-.102),((x+.24)*d,.46-.143*j,-.368),((x+.31)*d,.41-.12*j,-.645),
                  ((x+.36)*d,.69-.213*j,-.946-.318*abs(sin(j)))]
            f.leaf(path,(.19,1.,.081),.129,hue(0x271355 if shade else 0x594733,
                   0xBF6FFF if shade else 0xFFF8D4),FUR,None,-d*.68,16,4,wave=.211)
            fibril(f,path,.117,0x9D34FE if shade else 0xF8C968,TRAIL,d*.48,15)

def iris(f):
    # Iris under a double eyelid, with an expanding axial pupil.
    f.gem((0,.059,-.04),(.59,.398,.433),hue(0x084444,0xBAEF6A),JADE,n=28,m=19)
    for d in SIDES:
        path=[(-.683,.043,-.036),(-.31,.367*d+.07,.163),(0,.379*d+.044,.177),
               (.397,d*.292+.076,.089),(.696,.093,.0)]
        f.tube(path,[.012,.073,.081,.087,.0],hue(0x18564D,0xC3D83A),SCALE,
               [.02,.092,.109,.058,.017],axis=Y,n=10,m=21,lobes=3)
        f.stroke(path,.018,0xF1FD86,EDGE,m=23)
        for j in range(4):
            x=.181*d
            f.leaf([(x,.312-j*.193,.067),(.531*d,.41-.229*j,-.131),
                   (.71*d,.648-.461*j,-.418),(.741*d,.915-.62*j,-.724)],(.169,1.,-.13),
                   .157,hue(0x046545,0xC7E451),SCALE,0xC2E745,.52*d,13,6)
    f.gem((0,.059,.332),(.224,.271,.097),0xA7EE2A,EYE,n=14,m=10)
    f.gem((0,.048,.414),(.037,.286,.083),0x09170F,STONE,n=9,m=11,power=.64)
    f.gem((-.058,.132,.49),.033,0xFEFACE,EYE)
def hood(f,body):
    x,y,z=body[0].T
    append(f,body,y>.612,(.079,1.103,-.373),1.3)
    path=[(0,-.42,-.27),(.28,-.53,-.546),(.111,-.62,-1.069),(-.215,-.584,-1.661),(.13,-.526,-2.11)]
    f.bind(1,[0.,.287,.69,1.])
    f.tube(path,[.223,.294,.216,.148,.01],hue(0x0C5940,0x9CC838),SCALE,n=18,m=24)
    for i in SIDES:
        guide=[(0,.11,.648),(.16*i,.04,.781),(.287*i,-.15,.95),(.263*i,-.458,1.029)]
        f.tube(guide,[.073,.088,.067,.001],hue(0xABC542,0xDBFEA5),JADE,n=9,m=11)
    f.bind()
def toxin(f):
    path=[(0,0,-1.268),(.124,.195,-.681),(.093,.227,-.11),(.061,.134,.42),(.013,-.441,1.122)]
    f.tube(path,[.002,.231,.213,.096,.002],hue(0x1F6E2F,0xDAFF7A),JADE,n=14,m=29,power=.67,lobes=5)
    for i in range(8):
        a=i*pi/4
        guide=[add(p,(cos(a+.51*k)*r,sin(a+.51*k)*r,0))for k,(p,r)in enumerate(zip(path,[.413,.29,.162,.151,0]))]
        fibril(f,guide,.127,hue(0x038C36,0x9BFF32),TRAIL,1.12,19,.38)
        f.stroke(guide,[.002,.014,.019,.002],0xBCFA47,EDGE,m=19)
        t=.71+.262*cos(a*2.)
        f.gem(spline(guide,t),(.052,.056,.148),0x6BBF43,GLASS,n=8,m=5)
def shroud(f):
    f.bind(1,[.65,.42,.23,.15])
    guide=[(-.759,.621,-1.081),(.031,.593,-.773),(.436,.32,-.151),(-.063,-.012,.532),
           (-.348,-.374,.83),(-.039,-.686,1.212)]
    f.tube(guide,[.002,.127,.183,.203,.158,.005],hue(0x263C35,0x85E342),SCALE,n=16,m=31)
    for i in range(6):
        route=[add(p,(.23*cos(i+k*.33),.30*sin(i+k*.33),0))for k,p in enumerate(guide)]
        fibril(f,route,.231,hue(0x1B974C,0xD3EE23),TRAIL,-1.1,21,.38)
    f.bind()

def sickle(f):
    # Jade-black curved fang with a raised chitinous seam and wound silk hilt.
    p=[(0,-.63,-1.321),(0,-.273,-.641),(0,.026,-.234),(0,.067,.221),(0,-.151,.79),(0,-.655,1.149)]
    f.tube(p,[.006,.093,.083,.139,.064,.001],hue(0x170A21,0xB41468),METAL,
           [.01,.076,.227,.31,.125,.001],n=9,m=28,flat=True)
    for s in SIDES:
        guide=[add(q,(s*.027,h,0))for q,h in zip(p,[0,.08,.225,.288,.158,.0])]
        f.stroke(guide,[.002,.026,.021,.015,.001],0xFF87CA,EDGE,m=21)
        for i in range(6):
            t=.23+i*.093
            a=spline(p,t)
            path=[add(a,(s*.08,.051,0)),add(a,(s*.14,.131,-.139)),add(a,(s*.28,.14,-.39))]
            f.tube(path,[.052,.063,.001],hue(0x411748,0xFFA939),HIDE,n=6,m=9)
            f.stroke(path,.013,0xDB2DAD,EDGE,m=11)
    f.gem((0,.113,.134),(.172,.185,.142),0xB62678,JADE,n=12,m=8,power=.7)
def spinneret(f):
    for i in range(7):
        a=tau*i/7
        path=[(.34*cos(a),.34*sin(a),-1.663),(.17*cos(a+1),.17*sin(a+1),-.593),
              (.08*cos(a+2),.08*sin(a+2),.042),(.181*cos(a+3),.181*sin(a+3),.43),(.0,.0,1.365)]
        f.bind(15,[.65,1,.5,0])
        f.tube(path,[.002,.023,.034,.027,.003],hue(0x6C196D,0xFED2E6),SILK,n=7,m=17,twist=1.3)
        if i%2:continue
        f.stroke(path,[.008,.015,.019,.002],0xFF7BAF,EDGE,m=25)
        f.gem(path[3],(.085,.083,.144),0xCF2287,GLASS,n=8,m=6)
    f.bind()
    f.tube([(0,0,-.26),(0,.077,.216),(0,0,.428),(0,0,1.365)],[.005,.133,.206,.001],
           hue(0x38104F,0xF23E89),JADE,n=9,m=14,flat=True)
def web(f):
    # Catenary spans, tapered anchors and a stiff outer seam.
    count=9
    radial_strands=[]
    for i in range(count):
        a=i*tau/count+.11*cos(i*.629)
        pts=[radial(a+.24*(1-j/5),-.167*cos(j*pi/5)+.041*sin(i*3.14+.8*j),j/4.26) for j in range(6)]
        radial_strands.append(pts)
        f.stroke(pts,[.014,.021,.006],0xF1ACD7,SILK,17)
        f.gem(pts[-1],(.061,.112,.07),0xE83797,JADE,n=9,m=5)
    for i in range(count):
        left=radial_strands[i];right=radial_strands[(i+1)%count]
        for j in range(1,6):
            a=left[j];b=right[j]
            m=add(mul(mix(a,b,.5),.952),(0,-.051,.0))
            f.stroke([a,m,b],[.012,.006,.012],0xB86CBC if j%2==0 else 0xE6B4D8,SILK,m=7)
            if j==5:
                f.stroke([a,m,b],.009,0xFE7896,EDGE,9)
    f.gem((0,-.133,0),(.183,.135,.183),0xBF2976,EYE,n=10,m=10)

def lunar(f):
    path=[(-.54,.956,0),(-.14,.923,.045),(.522,.635,.084),(.868,.012,.047),(.591,-.602,.132),
          (.058,-.923,.054),(-.445,-.947,.0)]
    f.tube(path,[.002,.078,.152,.22,.16,.054,.001],hue(0xFF75A6,0xFFF0C5),JADE,[.006,.103,.07,.005],
           n=16,m=34,axis=X,power=.76)
    f.stroke(path,[.004,.024,.019,.003],0xF7DFB7,EDGE,m=38)
    for i in range(2):
        q=[(x*(1.08+i*.18),y*(1.08+i*.18),z-.17*i)for x,y,z in path]
        fibril(f,q,.123,hue(0xE75A96,0xFFE2BC),LACE,.48+i*.3,31)
    for i in range(5):
        p=spline(path,.41+.093*i)
        f.gem(add(p,(.106,-.023,.066)),(.041,.067,.057),0xF7B94E,BRASS,n=10,m=7)
    # Hare leaping across the crescent.
    f.gem((.163,-.163,.0),(.267,.192,.16),0xFFECE1,JADE,n=20,m=13)
    f.gem((-.117,.038,0),(.137,.163,.117),0xFFD7B3,JADE,n=14,m=10)
    f.gem((.46,-.143,.0),(.083,.094,.082),0xFFD4E9,FUR)
    for d in SIDES:
        guide=[(-.08,.063,d*.068),(-.133+d*.08,.277,.139*d),(-.081+d*.125,.512,.191*d)]
        f.tube(guide,[.028,.064,.002],hue(0xFFE1CB,0xFFA6BF),JADE,n=12,m=12)
        f.gem((-.198,.044,d*.089),.032,0xF21969,EYE)
        f.tube([(.21,-.16,.061*d),(.133,-.281,.134*d),(.372,-.377,.21*d)],[.168,.08,.013],0xFFCEC6,JADE,n=11,m=11)
        f.tube([(-.07,-.114,.054*d),(-.154,-.155,.121*d),(-.451,-.19,.173*d)],[.084,.042,.012],0xFFDFCC,JADE,n=11,m=11)

def tassel(f):
    # Soft-bone silk twined with a double gold thread.
    guide=[(-.47,.102,-1.72),(.03,.42,-1.1),(.319,.213,-.63),(.047,-.183,-.127),(-.296,-.183,.45),(.017,.15,1.232)]
    f.bind(1,[.92,.55,.102,.01])
    f.leaf(guide,X,[.003,.178,.134,.203,.126,.021],hue(0xF83E79,0xFFD1CC),SILK,None,1.723,41,10,wave=.134)
    for d in SIDES:
        path=[add(p,(d*.123*sin(i*.621),.073*d*cos(.87*i),.04))for i,p in enumerate(guide)]
        f.stroke(path,[.004,.014,.026,.008],0xFFE5AB,EDGE,m=41)
        fibril(f,path,.15,hue(0xBA216B,0xFC98CA),TRAIL,1.637,24)
        f.leaf([(0,.19,1.169),(.182*d,.337,1.331),(.064*d,.506,1.543)],(.52,.79,0),.125,
               hue(0xF54C85,0xFFE3CB),SILK,0xFFC464,.317,14,6)
    f.bind()
    f.gem((0,.15,1.223),.1,0xFF9CBA,GLASS,n=14,m=10)
def slipper(f):
    f.bind(13,[.08,.54,1.])
    path=[(-.021,.17,-.859),(0,.104,-.351),(.041,.116,.167),(.033,-.011,.73),(.01,-.054,1.052)]
    f.tube(path,[.001,.137,.197,.281,.002],hue(0xBB1F53,0xF8BFBC),FUR,[.003,.188,.185,.144,.01],n=17,m=22)
    f.gem((.03,-.154,.524),(.19,.067,.221),0xFF5479,JADE,n=15,m=8,power=.67)
    for i in range(3):
        x=(i-1)*.185
        z=1.035-.12*abs(i-1)
        f.gem((x,.017,z),(.096,.111,.183),hue(0xB71361,0xFFDDD6),FUR,n=12,m=9)
        f.gem((x,-.084,z),(.073,.044,.093),0xFF78AB,JADE,n=10,m=5)
        fibril(f,[(x,.133,z),(x,.258,.31),(x*2.1,.173,-.45),(x*3,.063,-1.3)],
               .168,hue(0xFFBDC0,0xEC4091),TRAIL,.416*i,16)
    f.bind()

def build(w,folder,count=39000):
    src=T.animal(w,folder,count)
    def head(f):
        if w==2:dragon_head(f,src)
        if w==3:phoenix_head(f,src,T.load(folder/'phoenix.glb',count,folder)[0])
        if w==4 or w==9:roar(f,src,w==9)
        if w==8:hood(f,src)
    parts={2:(spear_claw,spark,head),3:(quill,plume,head,meridian),4:(paw,fang,head),
           8:(toxin,shroud,head,iris),9:(lambda f:paw(f,True),lambda f:fang(f,True),head),
           11:(sickle,spinneret,web),16:(slipper,tassel,lunar),17:()}
    yield 0,T.transcribe(*src)
    for num,maker in enumerate((EXTRAS[w],*parts[w]),1):
        f=Form();maker(f);yield num,f.dump()
