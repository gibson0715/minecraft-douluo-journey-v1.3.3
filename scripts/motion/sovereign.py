"""Deep-sea king. Facets, inlaid metal, individual strands and cut gemstones. +Z is front."""
from sculpt import *
import math
DEEP=0x0E0B25; VOID=0x191739; NIGHT=0x211F4A; BLACK=0x090B19
INDIGO=0x322065; MARINE=0x3C2D8E; VIOLET=0x6740BC; LILAC=0x976CF4
EDGE=0xB19AF8; RIM=0xD8D1FF; BLUE=0x37CEFA; FROST=0xBFFFFC
BRASS=0xB57A3F; GOLD=0xF1BD6F; FOIL=0xFFDF95
SKIN=0xCB9274; SKIN_D=0xA76958; CHEEK=0xE0A683
HAIR=0x132653; HILITE=0x285DA4; MID=0x1B4483

def lerp(a,b,k):return add(mul(a,1-k),mul(b,k))
def loft(b,ps,ws,c,thick=.51,n=6,vec=(0,0,1),flare=False):
    """A swept solid, ribbon-like if thick is small. Parallel frame holds a crisp ridge."""
    prev=None
    if isinstance(c,int):c=[c]
    for i,p in enumerate(ps):
        d=unit(sub(ps[min(i+1,len(ps)-1)],ps[max(0,i-1)]))
        a=unit(cross(d,vec))
        if sum(x*x for x in a)<.1:a=unit(cross(d,(0,1,0)))
        v=cross(a,d)
        ring=[add(p,add(mul(a,cos(j*2*pi/n)*ws[i]),mul(v,sin(j*2*pi/n)*ws[i]*thick)))for j in range(n)]
        if prev is not None:
            for j in range(n):
                k=(j+1)%n
                col=c[min(len(c)-1,i-1)]
                if flare:col=tint(col,[1.3,1,.8,.64,.73,.94,1.01,1.22][j%8])
                b.quad(col,prev[j],ring[j],ring[k],prev[k])
        else:b.fan(c[0],ring[::-1])
        prev=ring
    if ws[-1]>.001:b.fan(c[-1],prev)
def sail(b,pts,peak,colors,side=None):
    if isinstance(colors,int):colors=[colors]
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)]
        b.tri(colors[i%len(colors)],p,q,peak)
        if side is not None:b.tri(tint(colors[i%len(colors)],.46),p,side,q)
def line(b,points,c,g=.006,v=(0,0,1)):
    loft(b,points,g if isinstance(g,list)else [g]*len(points),c,.84,4,v)
def arc(b,o,r0,r1,a0,a1,col,n=14,rise=0):
    def pt(r,a):return offset(o,r*cos(a),r*sin(a),rise*(r-r0))
    for i in range(n):
        a=a0+(a1-a0)*i/n;d=a0+(a1-a0)*(i+1)/n
        b.quad(col if isinstance(col,int)else col[i%len(col)],pt(r0,a),pt(r1,a),pt(r1,d),pt(r0,d))
def ornate(b,o,r,col,edge,sides=8):
    x,y,z=o
    for i in range(sides):
        a=i*2*pi/sides
        def pt(d,e,h):return (x+d*r*cos(a+e),y+d*r*sin(a+e),z+h*r)
        v=[pt(1,0,0),pt(.74,pi/sides,0),pt(.26,0,.225),pt(.74,-pi/sides,0)]
        sail(b,v,pt(.69,0,.213),[edge,col,tint(col,.75),tint(edge,.67)])
def norse(b,o,w,h,shade,edge):
    x,y,z=o
    points=[(x,y+h,z),(x+w,y+h*.21,z-.018),(x+w*.76,y-h*.53,z-.018),(x,y-h,z),(x-w*.76,y-h*.53,z-.018),(x-w,y+h*.21,z-.018)]
    sail(b,points,offset(o,z=.03),[shade,tint(shade,.78),tint(edge,.62),edge,shade,tint(shade,1.15)])
    line(b,points+[points[0]],edge,w*.092)
def beard(p,s,fn):
    # Layer a cropped, forked beard over the jaw, not across the upper lip.
    for i in range(5):
        u=i/4
        a=[(.013+.12*u,-.108+.101*u,.197-.056*u),(.018+.092*u,-.145+.052*u,.184-.042*u),
           (.014+.048*u,-.181+.029*u,.155-.021*u),(.006+.022*u,-.201+.022*u,.116)]
        v=fn(a)
        loft(p,v,[.013,.025,.022,.001],[HAIR,0x0F1B3B,MID],.59,5)
        if i%2==0:line(p,[offset(t,z=.012)for t in v],MID,[.001,.003,.002,.0001])
    for i in range(3):
        v=fn([(.016,-.047-.008*i,.210),(.045,-.051-.008*i,.205),(.078-.007*i,-.071-.004*i,.187),(.086-.009*i,-.106-.007*i,.17)])
        loft(p,v,[.004,.008,.009,0],[0x101932,HAIR,HILITE],.56,5)
def head(r,chest):
    p=r.bone('head',chest,(0,.805,.018))
    # Section widths at crown, temple, cheek, chin and jaw.
    p.layers(lambda i,k:[SKIN_D,SKIN,SKIN,CHEEK,SKIN,SKIN,SKIN_D][k],
        [(-.147,.049,.056,0,.118),(-.12,.096,.114,0,.069),(-.077,.144,.144,0,.049),
         (.011,.187,.168,0,.042),(.068,.188,.171,0,.033),(.144,.193,.179,0,.026),
         (.22,.162,.143,0,.018),(.268,.093,.079,0,-.013)],16)
    p.bulb(0x121D39,(0,.127,-.061),(.215,.209,.173),12)
    for s in (-1,1):
        def q(v):return [mirror(t,s)for t in v]
        # Five planes keep a pronounced orbital ridge and cheek in side views.
        sail(p,q([(.024,.002,.214),(.104,.016,.182),(.157,.049,.135),(.16,-.017,.134),(.112,-.063,.165),(.052,-.042,.203)]),
             (.089*s,-.008,.199),[SKIN,0xB17760,CHEEK,0xAD735C,SKIN_D,SKIN])
        p.fan(SKIN_D,q([(.022,.043,.213),(.071,.07,.212),(.143,.07,.156),(.137,.022,.16),(.096,.007,.195),(.048,.012,.21)]),(.082*s,.037,.205),.92)
        if s==1:
            sail(p,q([(.031,.032,.216),(.082,.052,.206),(.132,.049,.181),(.097,.026,.207),(.064,.019,.215)]),
                (.081,.035,.217),[0xF5E9D7,0xD5C3B7,0xE7CEB4])
            p.rod(0x412943,(.078,.036,.214),(.078,.036,.219),.018,.018,12)
            p.rod(0xFF991E,(.078,.035,.219),(.078,.035,.221),.014,.014,12)
            p.rod(0xFFE287,(.078,.034,.221),(.078,.034,.223),.010,.011,10)
            p.jewel(0x211130,(.078,.035,.224),.0046,.013,.002)
            p.jewel(WHITE,(.083,.043,.227),.0047,.005,.001)
            line(p,q([(.03,.032,.22),(.081,.052,.221),(.13,.054,.184),(.147,.06,.163)]),DEEP,[.003,.005,.006,.0003])
            line(p,q([(.035,.029,.218),(.061,.018,.217),(.094,.022,.212),(.125,.043,.189)]),0x663D37,[.001,.002,.002,.003])
            line(p,q([(.066,.007,.212),(.114,.013,.183),(.147,.032,.154)]),0x9B6559,[.001,.002,.0001])
        else:
            # A sealed eye and a pale fracture echo the bright eye on the whale.
            line(p,q([(.029,.027,.217),(.073,.025,.218),(.107,.031,.203),(.132,.046,.178)]),DEEP,[.002,.004,.006,.001])
            line(p,q([(.039,.019,.217),(.075,.015,.218),(.116,.026,.195)]),0xECC0A9,[.0001,.002,.001])
            for dx,col,w in [(0,0x80434A,.005),(.006,0xF2B194,.002)]:
                v=q([(.121+dx,.144,.17),(.103+dx,.094,.198),(.087+dx,.066,.213),(.079+dx,.012,.215),
                   (.069+dx,-.003,.213),(.068+dx,-.025,.21),(.042+dx,-.054,.211)])
                line(p,v,col,[0,w,w*.9,w*.8,w,w*.64,0])
        p.fan(SKIN,q([(.011,.075,.212),(.048,.1,.215),(.158,.099,.15),(.127,.074,.185),(.051,.055,.213)]),(.065*s,.077,.214))
        loft(p,q([(.019,.057,.22),(.043,.063,.222),(.082,.082,.218),(.121,.096,.194),(.158,.084,.154)]),
             [.005,.013,.015,.007,.001],0x11162B,.49,6)
        line(p,q([(.021,.067,.225),(.069,.087,.22),(.131,.103,.191)]),MID,[.0004,.003,.0001])
        line(p,q([(.015,.074,.218),(.012,.09,.219),(.018,.116,.208)]),0xA97159,[.001,.002,.0001])
        p.tri(CHEEK if s==1 else SKIN_D,(.009*s,.068,.215),(.022*s,-.024,.213),(0,-.023,.255))
        p.tri(SKIN,(0,.089,.213),(.011*s,.057,.215),(0,-.023,.255))
        p.tri(SKIN_D,(0,-.024,.254),(.033*s,-.032,.217),(.019*s,-.013,.215))
        p.tri(0x643641,(0,-.039,.223),(.032*s,-.03,.218),(0,-.026,.251))
        beard(p,s,q)
    line(p,[(-.061,-.083,.187),(-.026,-.079,.201),(0,-.08,.211),(.031,-.077,.204),(.061,-.08,.192)],0x502631,[.001,.004,.004,.004,.001])
    line(p,[(-.037,-.088,.202),(0,-.091,.21),(.036,-.087,.2)],0xDF9D83,[.001,.005,.001])
    r.bone('pupil',p,(.078,.035,.228))
    hair(r,p);helm(p)
def hair(r,p):
    mane=r.bone('hair',p,(0,.124,-.134))
    for s in (-1,1):
        q=lambda ps:[mirror(t,s)for t in ps]
        for i in range(8):
            f=i/7;x=.047+.159*f;d=.98+.205*cos(i*2.45+s)
            ps=q([(x,.132,-.017),(x*1.32,.024,-.119+.087*f),(x*1.61,-.252,-.245+.128*f),
                (x*2.03,-.529,-.328+.061*sin(i)),(x*2.23+.063*sin(i*2.21),-.74*d,-.433+.084*cos(i)),
                (x*2.43-.133,-d,-.386+.216*sin(1.3*i))])
            loft(mane,ps,[.055,.091,.086,.073,.039,.0002],[MID,HAIR,tint(MID,.88+.15*(i%3)),HAIR,HILITE],.62,6,flare=True)
            line(mane,[offset(z,x=.043*s,z=-.05)for z in ps],HILITE,[.0001,.003,.005,.005,.004,.0001])
        for i in range(4):
            x=.057+.039*i
            ps=q([(.017,.234,.115),(x,.162,.177-i*.016),(.097+i*.024,.129,.194-i*.029),
                  (.134+.015*i,.092-i*.029,.158-.017*i),(.155+.017*i,.04-i*.051,.148-.021*i)])
            loft(p,ps,[.022,.044,.032,.021,.0001],[HAIR,MID,HAIR,HILITE],.62,6,flare=True)
            line(p,[offset(v,z=.02)for v in ps],HILITE,[.001,.003,.004,.001,.0001])
        for i in range(3):
            strand=r.bone('strand%d_%d'%(s,i),p,(.168*s,.146-i*.033,.081-.062*i))
            ps=q([(0,0,0),(.04,.004,.054),(.037,-.151,.05),(.052,-.269,.092),(.123,-.39-.091*i,.063-.047*i)])
            loft(strand,ps,[.032,.037,.029,.018,0],[MID,NIGHT,MID,HILITE],.61,6,flare=True)
        if s==-1:
            loft(p,[(-.063,.189,.169),(-.058,.146,.208),(-.032,.119,.223),(-.024,.082,.226)],[.034,.021,.012,.0001],MID,.43)
def helm(p):
    p.layers([INDIGO,MARINE,INDIGO],[(.147,.216,.204,0,-.017),(.199,.237,.238,0,-.024),(.257,.209,.216,0,-.024),(.304,.122,.143,0,-.033)],14)
    for s in (-1,1):
        q=lambda ps:[mirror(v,s)for v in ps]
        peak=(s*.229,.147,.163)
        points=q([(.16,.202,.178),(.222,.235,.098),(.257,.181,-.11),(.248,.009,-.09),(.201,-.071,.101),(.181,.055,.151)])
        sail(p,points,peak,[VIOLET,INDIGO,NIGHT,MARINE,INDIGO,MARINE],(s*.172,.117,.065))
        line(p,points[2:]+[points[0]],EDGE,[.004,.008,.009,.005,.004])
        # Recessed gill-shaped slits and bright inner edges.
        for i in range(4):
            a=.155-.043*i
            ps=q([(.192,a,.18),(.233+i*.004,a+.014,.136),(.283+i*.005,a+.058,.071),(.325+.011*i,a+.118,-.101)])
            loft(p,ps,[.002,.019,.023,.001],[INDIGO,VIOLET,MARINE],.81,5,flare=True)
            line(p,[offset(x,y=-.012,z=.004)for x in ps],BLUE,[.0001,.005,.006,.0001])
        for i in range(3):
            ps=q([(.081+.045*i,.209,.156-.075*i),(.214+.022*i,.292-.046*i,.074-.118*i),
                  (.284+.039*i,.392-.053*i,-.116-.112*i),(.268+.075*i,.478-.088*i,-.363-.092*i)])
            loft(p,ps,[.061,.069,.037,.0001],[MARINE,VIOLET,LILAC],.61,6,flare=True)
            line(p,[offset(v,y=.021,z=.021)for v in ps],RIM,[.002,.009,.007,0])
        sail(p,q([(0,.127,.242),(.044,.234,.238),(.169,.269,.153),(.235,.355,.045),(.195,.189,.151),(.127,.167,.19)]),
            (.101*s,.211,.233),[MARINE,VIOLET,LILAC,MARINE,INDIGO,VIOLET])
        line(p,q([(0,.127,.244),(.128,.168,.196),(.198,.19,.164),(.236,.356,.046)]),GOLD,[.006,.007,.006,0])
        line(p,q([(0,.168,.256),(.081,.227,.242),(.141,.238,.206),(.19,.285,.136)]),FOIL,[.003,.005,.004,.0001])
    loft(p,[(0,.155,.223),(0,.229,.239),(0,.315,.157),(0,.395,.011)],[.012,.056,.026,.0003],[INDIGO,VIOLET,LILAC],.56,6)
    p.jewel(GOLD,(0,.212,.252),.037,.072,.012)
    p.jewel(BLUE,(0,.213,.267),.025,.055,.014)
    p.jewel(FROST,(0,.213,.279),.007,.033,.008)

def cuirass(r,body):
    body.layers([VOID,NIGHT,INDIGO,MARINE,VOID],[
        (-.021,.228,.157),(.135,.204,.154),(.294,.254,.184),(.447,.362,.194),(.588,.379,.178),(.674,.165,.12)],16)
    body.rod(SKIN_D,(0,.61,0),(0,.793,0),.126,.111,12)
    for i in range(4):
        y=.055+i*.078;w=.221+i*.016
        body.layers([VOID,INDIGO,MARINE],[(y,w,.161),(y+.041,w+.007,.162),(y+.056,w+.009,.165),(y+.092,w+.008,.171)],12)
    for s in (-1,1):
        q=lambda ps:[mirror(v,s)for v in ps]
        for i in range(4):
            y=.066+i*.076;w=.213+i*.015
            v=q([(0,y+.037,.181),(.136,y+.094,.164),(w,y+.067,.076),(w,y+.014,.075),(.12,y+.017,.165),(0,y-.016,.19)])
            sail(body,v,(.071*s,y+.039,.207),[VIOLET,MARINE,NIGHT,INDIGO,MARINE,VIOLET])
            line(body,v[3:],[INDIGO,EDGE],[.001,.008,.006])
            line(body,q([(.151,y+.065,.169),(.169,y+.046,.153),(.215+i*.015,y+.042,.096)]),LILAC,[.001,.007,.002])
        # One continuous mass, with an undercut gill edge at each rib.
        v=q([(0,.595,.194),(.128,.664,.156),(.31,.64,.105),(.401,.561,.069),(.351,.383,.109),(.238,.323,.177),(0,.344,.236)])
        sail(body,v,(.182*s,.49,.271),[LILAC,VIOLET,MARINE,INDIGO,NIGHT,INDIGO,MARINE])
        w=q([(.029,.48,.281),(.161,.534,.277),(.297,.598,.206),(.392,.582,.141),(.345,.459,.169),(.206,.389,.248),(.064,.346,.252)])
        sail(body,w,(.21*s,.48,.294),[0xA985FD,VIOLET,MARINE,INDIGO,0x41288C,MARINE,VIOLET])
        line(body,w[:4],EDGE,[.012,.01,.019,.004])
        line(body,q([(.049,.449,.285),(.187,.501,.293),(.27,.549,.238),(.322,.566,.198)]),GOLD,[.003,.009,.006,0])
        for i in range(3):
            v=q([(.101,.373-i*.043,.265),(.226,.413-i*.048,.237),(.344-i*.025,.495-i*.069,.146),(.294-i*.019,.385-i*.04,.123),(.152,.337-i*.045,.219)])
            sail(body,v,(.201*s,.382-i*.047,.245),[MARINE,VIOLET,INDIGO,VOID,VIOLET])
            line(body,v[:3],BLUE if i==1 else LILAC,[0,.007,.003])
        # Tall collar curves back around the nape.
        v=q([(.029,.551,.201),(.124,.68,.151),(.19,.767,.077),(.262,.852,-.077),(.235,.86,-.183),(.09,.676,-.21),(.246,.567,-.09),(.325,.573,.02)])
        sail(body,v,(.212*s,.638,.096),[NIGHT,INDIGO,VIOLET,LILAC,MARINE,NIGHT,MARINE,VIOLET],(s*.133,.652,-.092))
        line(body,v[:6],EDGE,[.004,.017,.012,.011,.009,.008])
        line(body,q([(.027,.564,.247),(.115,.581,.215),(.205,.612,.178),(.23,.68,.146),(.249,.757,.051)]),GOLD,[.01,.009,.009,.005,.0001])
        for i in range(4):
            v=q([(.034,.409,.223),(.147,.478,.272),(.29,.526,.217),(.419,.601,.083)])
            line(body,[offset(t,y=-.008*i,z=-.004*i)for t in v],EDGE if i==0 else VIOLET,[.007,.003,.002,.0001])
    # Petal bevels do not turn. The actual spiral core follows a dedicated wrist-sized joint.
    body.rod(DEEP,(0,.429,.229),(0,.429,.296),.153,.127,12)
    ornate(body,(0,.429,.299),.172,VIOLET,EDGE,8)
    body.rod(INDIGO,(0,.429,.299),(0,.429,.341),.125,.098,12)
    for radius,z,thick,col in [(.129,.309,.008,GOLD),(.111,.331,.006,RIM),(.101,.343,.012,DEEP),(.085,.346,.004,LILAC)]:
        arc(body,(0,.429,z),radius-thick,radius,0,2*pi,col,32)
    core=r.bone('core',body,(0,.429,.35))
    core.rod(NIGHT,(0,0,-.008),(0,0,.001),.088,.08,16)
    for i in range(3):
        ps=[]
        for j in range(17):
            f=j/16;a=2*i*pi/3+f*3.32
            ps.append((cos(a)*(.079-.064*f),sin(a)*(.079-.064*f),.009+.011*f))
        loft(core,ps,[.0007+.01*sin(j/16*pi)for j in range(17)],[blend(LILAC,BLUE,j/14) for j in range(16)],.49,4)
    core.jewel(FROST,(0,0,.021),.023,.024,.013)
    for i in range(12):
        a=pi*i/6
        core.jewel(FOIL,(.097*cos(a),.097*sin(a),.001),.004,.008,.003)

def shoulders(r,body,arm,s):
    q=lambda ps:[mirror(v,s)for v in ps]
    arm.layers([NIGHT,INDIGO,MARINE],[(-.327,.094,.109,s*.087,.029),(-.267,.112,.103,s*.076,.025),
        (-.139,.127,.14,s*.033,.019),(.006,.148,.155,s*.009,0)],12)
    for i in range(3):
        y=-.175+i*.072;w=.16+i*.025;x=.053
        arm.layers([NIGHT,VIOLET,MARINE],[(y-.024,w,.165+i*.012,x*s),(y-.012,w+.002,.174+i*.016,x*s),
              (y+.009,w+.011,.177+i*.013,x*s),(y+.09,w-.009,.148+i*.009,x*s)],12)
        v=q([(-.111,y+.029,.142),(.063,y+.012,.198+i*.018),(.166+i*.031,y+.046,.164),(.279+i*.048,y+.173,.051),
              (.209+i*.036,y+.021,.068),(.119,y-.053,.161),(.02,y-.084,.193+i*.021)])
        sail(arm,v,(s*.132,y,.196+i*.016),[LILAC,VIOLET,MARINE,INDIGO,VOID,MARINE,VIOLET])
        line(arm,v[:4],EDGE if i==1 else LILAC,[0,.012,.01,0])
        line(arm,v[3:],GOLD if i==2 else INDIGO,[0,.009,.012,.011])
    # Overlapping swept fins give the pauldron a recognizable whale-tail silhouette.
    for i in range(3):
        v=q([(-.11,.018,.194-i*.117),(.046,.145,.18-i*.115),(.174,.188,.131-i*.127),(.379+.052*i,.303-i*.053,-.01-i*.154),
           (.286+.064*i,.105-i*.071,.035-i*.142),(.169,.061,.152-i*.123),(.049,-.017,.217-i*.114)])
        sail(arm,v,(s*.165,.118,.209-i*.126),[INDIGO,VIOLET,LILAC,MARINE,INDIGO,0x352676,VIOLET],(.09*s,.075,-.026-i*.119))
        line(arm,v[:4],EDGE if i else GOLD,[.011,.015,.009,0])
        line(arm,[offset(t,z=.014)for t in v[3:]],RIM,[0,.011,.009,.002])
        line(arm,q([(.047,.06,.213-i*.136),(.16,.128,.212-i*.136),(.23,.169,.162-i*.136),(.338+.034*i,.242-i*.04,.039-i*.13)]),
             BLUE if i==0 else LILAC,[0,.008,.005,.0001])
    norse(arm,(s*.037,.032,.238),.068,.111,INDIGO,GOLD)
    arm.jewel(BLUE,(s*.037,.032,.27),.03,.063,.021)
    for i in range(3):
        v=q([(.14,.042-i*.049,.221),(.216,.071-i*.067,.161),(.283,.104-i*.087,.089)])
        line(arm,v,BLUE if i==1 else EDGE,[.002,.01,.001])
    for i in range(3):
        y=-.199-i*.036
        arm.rod(INDIGO if i%2==0 else EDGE,(.066*s,y,.026),(.071*s,y-.018,.028),.119,.117,10)
    hand=r.bone('hand'+str(s),arm,(s*.093,-.351,.021))
    hand.layers([NIGHT,INDIGO,MARINE,INDIGO,VOID],[
         (-.306,.079,.069,s*.024,.117),(-.279,.086,.084,s*.021,.101),(-.213,.11,.102,s*.02,.091),
         (-.136,.123,.111,s*.015,.063),(-.045,.129,.133,s*.006,.022),(.027,.093,.094)],12)
    for i in range(3):
        y=-.241+i*.077
        v=q([(-.068,y+.09,.142),(.002,y+.099,.187),(.121,y+.13,.133),(.218,y+.228,.04),
             (.132,y+.031,.077),(.025,y-.025,.196),(-.059,y,.152)])
        sail(hand,v,(.069*s,y+.046,.184),[LILAC,MARINE,VIOLET,INDIGO,VOID,VIOLET,MARINE])
        line(hand,v[3:6],GOLD if i==0 else EDGE,[.001,.01,.007])
    norse(hand,(s*.012,-.103,.196),.052,.126,MARINE,EDGE)
    hand.jewel(BLUE,(s*.012,-.083,.23),.016,.046,.012)
    hand.bulb(NIGHT,(s*.025,-.335,.126),(.086,.08,.093),9)
    for k in range(4):
        y=-.291-k*.034
        ps=q([(.076,y,.099),(.098,y,.161),(.067,y,.207),(.021,y,.211),(-.005,y,.176)])
        loft(hand,ps,[.021,.022,.022,.018,.009],[NIGHT,VIOLET,INDIGO,MARINE],.73,6)
        line(hand,[offset(z,y=.009,z=.003) for z in ps[1:]],EDGE,[.002,.004,.003,0])
    loft(hand,q([(-.021,-.306,.091),(-.051,-.303,.146),(-.029,-.331,.204),(.011,-.345,.209)]),
         [.045,.041,.036,.024],[INDIGO,VIOLET,MARINE],.81,6)
    return hand


def maul(r,hand,s):
    # A single haft runs through the fist. The eight flanges are forged on the head, not radial balls.
    b=r.bone('weapon'+str(s),hand,(.025*s,-.338,.142))
    b.layers([INDIGO,GOLD,VOID,NIGHT,BRASS,INDIGO,VIOLET,DEEP],[
       (-.321,.01,.01),(-.257,.066,.066),(-.233,.051,.051),(.121,.042,.042),(.275,.049,.049),(.295,.067,.067),
       (.352,.064,.064),(.419,.121,.114),(.638,.118,.097)],8)
    for i in range(8):
        t=-.214+.061*i
        b.rod(0x615287 if i not in (1,6)else GOLD,(0,t,0),(0,t+.014,0),.049,.049,8)
    for d in (-1,1): b.jewel(BLUE,(0,-.251,d*.065),.016,.039,.009*d)
    y=.66
    b.layers([VOID,INDIGO,VIOLET,INDIGO,NIGHT,MARINE,INDIGO,VOID],
        [(-.293,.255,.255,0,y),(-.278,.311,.311,0,y),(-.244,.358,.358,0,y),(-.188,.368,.368,0,y),
         (-.127,.332,.332,0,y),(.135,.332,.332,0,y),(.184,.378,.378,0,y),(.246,.36,.36,0,y),
         (.283,.311,.311,0,y)],8,'z')
    for i in range(8):
        a=i*pi/4
        def pt(x,h,z):return (cos(a)*h-sin(a)*x,y+sin(a)*h+cos(a)*x,z)
        for d in (-1,1):
            v=[pt(-.126,.313,.21*d),pt(-.072,.407,.196*d),pt(0,.447,.114*d),pt(.073,.403,.201*d),pt(.126,.313,.213*d),pt(.053,.307,.28*d),pt(-.05,.299,.28*d)]
            sail(b,v,pt(-.017,.38,.263*d),[INDIGO,MARINE,VIOLET,EDGE,VIOLET,LILAC,MARINE],pt(0,.312,-.012))
            line(b,v[4:]+v[:2],GOLD,[.002,.01,.008,.009,0])
            line(b,[pt(-.066,.334,.273*d),pt(0,.371,.274*d),pt(.068,.334,.269*d)],BLUE,[.001,.014,.001])
        v=[pt(-.052,.402,-.203),pt(0,.433,-.202),pt(.061,.399,-.196),pt(.057,.397,.207),pt(.004,.441,.204),pt(-.053,.4,.219)]
        sail(b,v,pt(0,.463,0),[LILAC,VIOLET,INDIGO,LILAC,EDGE,MARINE],pt(0,.365,0))
        for d in (-1,1):
            line(b,[pt(.038*d,.421,-.18),pt(.035*d,.44,0),pt(.039*d,.425,.18)],EDGE,[.001,.009,.002])
        b.jewel(BLUE,pt(0,.257,.293),.012,.025,.009)
    for d in (-1,1):
        for rad,z,thick,col,n in [(.302,.283,.029,GOLD,8),(.287,.286,.037,NIGHT,8),(.237,.29,.048,LILAC,16),(.204,.293,.011,FOIL,16),(.151,.302,.036,INDIGO,8)]:
            arc(b,(0,y,d*z),rad-thick,rad,0,2*pi,col,n)
        for i in range(8):
            a=i*pi/4
            v=[(k*cos(a+f),y+k*sin(a+f),z*d)for k,f,z in [(.108,0,.316),(.134,-.38,.308),(.25,0,.298),(.141,.38,.31)]]
            sail(b,v,(.157*cos(a),y+.157*sin(a),.34*d),[MARINE,VIOLET,EDGE,INDIGO])
        b.rod(MARINE,(0,y,.293*d),(0,y,.328*d),.119,.1,12)
        b.jewel(BLUE,(0,y,.333*d),.079,.118,.061*d)
        b.jewel(FROST,(0,y,.389*d),.024,.047,.014*d)
    # Give the hammer face a slight outward cant. Midpoint remains at the fist.
    def axis(p):
        a=-s*.408;t=s*.11
        x,y,z=p;u=x*cos(a)-y*sin(a);v=x*sin(a)+y*cos(a)
        return u*cos(t)+z*sin(t),v,z*cos(t)-u*sin(t)
    b.faces=[(k,*[axis(t)for t in ps])for k,*ps in b.faces]
    r.bone('socket'+str(s),b,axis((0,y,.35)))

def train(r,hip,s):
    q=lambda ps:[mirror(v,s)for v in ps]
    for i in range(6):
        a=.32+i*.48
        length=[.32,.39,.554,.65,.732,.646][i]
        x=sin(a);z=cos(a)
        skirt=r.bone('tasset%d_%d'%(s,i),hip,(.213*x*s,-.005,z*.161))
        def pt(w,y,d=0):return (s*(x*(.042+.35*y+d)+z*w),-y,z*(.041+.232*y+d)-x*w)
        v=[pt(-.072,0),pt(.07,.012),pt(.108,length*.62,.024),pt(.061,length*.85),pt(.012,length),pt(-.085,length*.74,.013)]
        sail(skirt,v,pt(.014,length*.42,.104),[MARINE,VIOLET,INDIGO,LILAC,INDIGO,NIGHT],pt(0,length*.36,-.016))
        line(skirt,v[2:],GOLD if i in(0,2)else EDGE,[.009,.007,.013,.003])
        v=[pt(-.046,.04,.04),pt(.039,.024,.04),pt(.053,length*.42,.102),pt(.013,length*.8,.055),pt(-.04,length*.44,.094)]
        sail(skirt,v,pt(.013,length*.39,.121),[EDGE,INDIGO,MARINE,NIGHT,VIOLET])
        line(skirt,v[1:4],BLUE if i in (1,4)else EDGE,[0,.005,.003])
    leg=r.bone('leg'+str(s),hip,(s*.154,-.033,-.021))
    leg.rod(NIGHT,(0,0,0),(s*.043,-.457,.028),.136,.091,10)
    for i in range(3):
        a=-.183-.076*i
        leg.rod(INDIGO,(.022*s,a,.018),(.025*s,a-.067,.02),.134-i*.006,.13-i*.006,10)
        leg.rod(VIOLET,(.022*s,a,.018),(.025*s,a-.013,.02),.138-i*.006,.135-i*.006,10)
    k=r.bone('knee'+str(s),leg,(s*.043,-.447,.028))
    k.layers([VOID,MARINE,INDIGO,VIOLET,NIGHT],[
        (-.426,.093,.092,.021*s,-.016),(-.374,.094,.081,.018*s,-.011),(-.301,.086,.081,.018*s,-.01),(-.209,.107,.113,.011*s),
        (-.124,.127,.133),(-.027,.116,.101)],10)
    for d in (-1,1):
        v=[(0,-.33,.092),(.079*d,-.285,.086),(.128*d,-.073,.065),(.079*d,.015,.108),(0,-.074,.148)]
        sail(k,v,(.058*d,-.148,.138),[INDIGO,VIOLET,LILAC,MARINE,INDIGO])
        line(k,v[:3],EDGE,[.005,.009,.011])
        line(k,[(0,-.31,.106),(.034*d,-.193,.134),(.06*d,-.102,.14)],LILAC,[.001,.006,.001])
    k.rod(MARINE,(0,-.08,0),(0,.037,0),.129,.113,10)
    norse(k,(0,-.009,.138),.107,.166,INDIGO,EDGE)
    k.jewel(BLUE,(0,.021,.175),.026,.057,.012)
    k.layers([NIGHT,INDIGO,MARINE],[
        (-.49,.121,.197,.024*s,.057),(-.448,.127,.201,.024*s,.066),(-.394,.12,.174,.02*s,.063),(-.34,.087,.107,.02*s,.019)],10)
    for i in range(3):
        v=q([(-.083,-.388-.016*i,.073+.059*i),(.02,-.343-.026*i,.071+.066*i),(.132,-.389-.016*i,.071+.051*i),(.02,-.391-.019*i,.141+.066*i)])
        sail(k,v,(.024*s,-.35-.027*i,.13+.061*i),[VIOLET,INDIGO,MARINE,LILAC])
        line(k,v[2:]+v[:1],GOLD if i==2 else EDGE,[.001,.009,.001])
def king():
    r=Rig('deep_sea_whale_2',1.52)
    hip=r.bone('hip',r.root,(0,.983,0));body=r.bone('spine',hip,(0,.022,0))
    cuirass(r,body)
    hip.layers([VOID,VIOLET,INDIGO,EDGE],[(-.049,.246,.197),(-.022,.255,.196),(-.009,.26,.201),(.048,.244,.182),(.064,.25,.185)],16)
    ornate(hip,(0,.016,.214),.12,MARINE,GOLD,6)
    hip.jewel(GOLD,(0,.018,.245),.045,.081,.027)
    hip.jewel(BLUE,(0,.018,.265),.027,.051,.014)
    for s in (-1,1):
        arm=r.bone('arm'+str(s),body,(.368*s,.574,0))
        hand=shoulders(r,body,arm,s)
        maul(r,hand,s)
        train(r,hip,s)
    head(r,body)
    return r
if __name__=='__main__':
    from poses import bake
    k=king();print(k.key,len(k.parts),sum(len(p.faces) for p in k.parts),k.encode(),bake(k))
