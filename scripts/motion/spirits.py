"""Hand-carved spirit equipment. Coordinates are in metres relative to a body/hand socket."""
from sculpt import *
from math import tau
palette=[
 (0x3E344A,0xD58B44,0xF4CC69),(0x19376C,0x2B84CD,0x97F7FF),
 (0x801B2D,0xFF5921,0xFFC84B),(0x92807A,0xF1EBDB,0xFFB851),
 (0x14345B,0x5CAAE1,0xCCFBFF),(0x8D551E,0xF3BC40,0xFFF7CD),
 (0x184F68,0x2AABA5,0x92FCE5),(0x155D4E,0x6AB847,0xDEFF71),
 (0x271D4A,0x7541CF,0xEBBAFF),(0x804317,0xE8A434,0xFFF191),
 (0x4A143E,0xAC1553,0xEE72A0),(0x201936,0x57467E,0xA9ACFF),
 (0x32518B,0x4CE2F3,0xFFDF8F),(0x8F224F,0xF05E95,0xFFCFDD),
 (0x813B21,0xCE5730,0xFFBF69),(0x854178,0xD06D97,0xFFE0E9)]
def feather(b,o,tip,wide,c,edge,bend=.09):
    v=sub(tip,o);d=unit(cross(v,(0,0,1)))
    a=offset(add(o,mul(v,.33)),z=bend);e=offset(add(o,mul(v,.71)),z=bend*.4)
    ps=[o,add(a,mul(d,wide)),add(e,mul(d,wide*.58)),tip,sub(e,mul(d,wide*.38)),sub(a,mul(d,wide*.73))]
    b.fan(c,ps,offset(add(o,mul(v,.48)),z=bend*1.3))
    b.tri(edge,o,add(a,mul(d,-.15*wide)),tip)
    b.tri(edge,ps[1],ps[2],add(e,mul(d,wide*.28)))
def petal(b,a,y,r,h,w,c,edge):
    def q(d,s,height):return (cos(a)*d-sin(a)*s,y+height,sin(a)*d+cos(a)*s)
    v=[q(0,0,0),q(.44*r,w,.19*h),q(.87*r,w*.52,.35*h),q(r,0,h),q(.87*r,-w*.52,.35*h),q(.44*r,-w,.19*h)]
    b.fan(c,v,q(.56*r,0,h*.53))
    b.tri(edge,v[0],q(r*.6,.012,h*.56),v[3])
def swap_yz(b):
    b.faces=[(c,*[(x,z,y)for x,y,z in tri])for c,*tri in b.faces]
def make(w):
    base,mid,edge=palette[w-1]
    r=Rig('spirit_%02d'%w)
    def pin(name):return r.bone(name,r.root,(0,0,0))
    chest=pin('chest')
    # Throat brooch, collar and two-tone spine clasp.
    chest.jewel(base,(0,.617,.149),.12,.134,.034)
    chest.jewel(edge,(0,.645,.178),.041,.082,.022)
    chest.jewel(base,(0,.58,-.172),.15,.18,.043)
    chest.jewel(mid,(0,.581,-.201),.082,.122,.038)
    for s in (-1,1):
        chest.ribbon([edge,mid,base],[(0,.53,.167),(.21*s,.7,.152),(.21*s,.76,-.036),(0,.49,-.178)],[.01,.033,.031,.02])
        if w in (2,4,6,8,9,11,12,16):
            arm=pin('arm'+('R' if s<0 else 'L'))
            arm.layers([base,mid,tint(base,1.27),edge],[(-.16,.17,.147),(-.117,.194,.17),(.03,.19,.168),(.097,.14,.142),(.121,.068,.082)],7)
            arm.jewel(edge,(0,.003,.177),.051,.079,.026)
            wrist=pin('wrist'+('R' if s<0 else 'L'))
            wrist.layers([mid,base,tint(base,1.17),edge],[(-.29,.162,.162),(-.24,.154,.16),(-.15,.16,.163),(-.03,.19,.194),(.002,.17,.172)],8)
            for j in range(3):
                wrist.jewel(edge if j==1 else mid,((j-1)*.085,-.127,.177-abs(j-1)*.025),.03,.095-j*.014,.027)
            if w in (2,4,9):
                claw=pin('palm'+('R' if s<0 else 'L'))
                for k in (-1,0,1):
                    x=.087*k;reach={2:.41,4:.299,9:.48}[w]-.035*abs(k)
                    horn(claw,[(x,-.015,.109),(x*1.2,-.142,.16),(x*1.43,-reach*.81,.128),(x*1.58,-reach,.021)],mid,edge,.047)
        if w in (1,5,7,10,12,13,14,15):
            ribbon=r.bone('ribbon'+str(s),chest,(.16*s,.15,-.15))
            ribbon.ribbon([base,mid,tint(mid,.75)],[(0,0,0),(.067*s,-.16,-.091),(.027*s,-.321,-.204),(.12*s,-.42,-.23)],[.042,.05,.029,0])
    if w==1:
        b=pin('weapon')
        hammer(b,(0,.82,0),.9,base,mid,edge)
        for s in (-1,1):
            b.ring(edge,(0,.82,.269*s),.177,.018,8)
            b.rod(base,(0,.82,.285*s),(0,.82,.316*s),.089,.081,6)
            b.jewel(PALE,(0,.82,.325*s),.047,.084,.033)
            for j in (-1,1):
                b.rod(mid,(s*.38,.82+j*.205,.15),(s*.27,.82+j*.22,-.16),.032,.029,4)
        b.rod(base,(0,-.35,0),(0,.04,0),.043,.044)
        b.rod(edge,(0,-.39,0),(0,-.32,0),.038,.05)
        swap_yz(b)
    if w in (5,6):
        b=pin('weapon')
        d=1.42 if w==5 else 1.08
        for s in (-1,1):
            for k in (-1,1):
                a=(0,.183,k*.047);m=(s*.075,.196,0);q=(s*.056,d-.27,0);end=(0,d+.15,0)
                b.quad(mid if s*k>0 else edge,a,m,q,end)
                b.tri(WHITE,(s*.081,.21,0),q,(s*.063,d-.33,k*.009))
                b.tri(base,a,(s*.037,.2,k*.031),(0,d-.13,k*.019))
                b.curve([base,GOLD],[(0,.138,.01*k),(s*.106,.156,.009*k),(s*.204,.252,.011*k),(s*.24,.355,.014*k)],[.048,.035,.024,0],5)
                if w==6:feather(b,(s*.045,.15,k*.04),(s*.31,.37,k*.04),.04,PALE,WHITE)
            for i in range(7 if w==5 else 3):
                b.jewel(WHITE if i%2==0 else GOLD,(0,.31+i*.111,.046*s),.016,.04,.009)
            b.jewel(edge,(0,.144,.068*s),.046,.089,.03)
        b.rod(INK,(0,-.257,0),(0,.185,0),.038,.034,8)
        for i in range(8):b.rod(mid if i%2 else GOLD,(0,-.247+i*.051,0),(0,-.234+i*.051,0),.041,.039,7)
        b.bulb(edge,(0,-.27,0),(.046,.087,.047),6)
        swap_yz(b)
    if w in (2,3,6,8,9,16):
        head=pin('crest')
        if w in (2,3,6,8):head.jewel(edge,(0,.394,.28),.057,.091,.035)
        for s in (-1,1):
            if w==2:
                horn(head,[(s*.21,.31,-.111),(s*.32,.54,-.146),(s*.34,.712,-.29),(s*.40,.838,-.443)],mid,edge,.093)
                horn(head,[(s*.319,.486,-.132),(s*.414,.541,-.206),(s*.474,.64,-.32),(s*.47,.72,-.31)],GOLD,edge,.039)
                for i in range(3):
                    p=(s*(.087+i*.021),.59-i*.074,-.185)
                    feather(chest,p,offset(p,s*(.47-i*.11),.28,-.33),.087,base,mid)
            if w in (3,6):
                for j in range(1 if w==3 else 3):
                    wing=r.bone('wing%d_%d'%(s,j),chest,(s*.14,.61-j*.17,-.22-j*.061))
                    count=11 if w==3 else 7
                    for i in range(count):
                        t=i/(count-1);x=((1-t)*.31+.011+s*0)
                        a=(s*x,.125-.22*t,0)
                        tip=(s*(1.21-.48*t)*(.82 if w==3 else .89-j*.119),(.74-1.17*t)*(.96 if w==3 else .62)+(.19-.21*j),-.29-.28*t)
                        feather(wing,a,tip,.118 if w==3 else .086,blend(mid,edge,(i%3)*.26) if w==3 else blend(PALE,WHITE,(i%3)*.37),edge if w==3 else GOLD)
                    wing.curve([base,mid,edge],[(0,0,0),(s*.16,.22,0),(s*.46,.27,-.069),(s*.63,.26,-.19)],[.062,.054,.041,0])
                if w==3:
                    tail=r.bone('ribbonFire'+str(s),chest,(s*.097,.1,-.176))
                    for i in range(3):
                        feather(tail,(0,0,0),(s*(.16+i*.16),-.67+i*.123,-.5-i*.23),.115,mid if i!=1 else base,edge)
                    feather(head,(s*.11,.382,-.107),(s*.297,.763,-.268),.08,mid,edge)
            if w==8:
                for i in range(4):
                    feather(chest,(0,.46,-.21),(s*(.41-.05*i),1.073-i*.164,-.31),.114,base if i%2 else mid,edge)
                horn(head,[(s*.249,.253,.135),(s*.281,.136,.22),(s*.27,.052,.333),(s*.261,-.051,.35)],PALE,WHITE,.041)
            if w in (16,9):
                t=.8 if w==9 else 1.144
                for k in (-1,1):
                    ear=(s*.155,.44,k*.065)
                    feather(head,ear,(s*(.297 if w==9 else .241),t,-.033+k*.08),.127 if w==9 else .09,base if w==9 else edge,mid)
                    feather(head,offset(ear,z=k*.011),(s*.233,t-.068,k*.078),.04,mid,edge)
        if w==6:
            crown=r.bone('orbitSun',head,(0,.647,0))
            crown.ring(GOLD,(0,0,0),.39,.026,32,False)
            for i in range(6):crown.jewel(WHITE,(cos(i*pi/3)*.399,0,sin(i*pi/3)*.399),.019,.056,.019)
    if w in (4,8,9):
        parent=pin('belly');point=(0,.087,-.166)
        for i in range(7):
            tail=r.bone('tail%d'%i,parent,point)
            point=(.034*sin(i),-.14+.038*i,-.149+.008*i)
            size=(.114 if w==8 else .057)*(1.12-i*.118)
            tail.rod(base if w!=4 or i%2 else mid,(0,0,0),point,size,size*.78,6)
            tail.rod(mid,point,mul(point,.86),size*.92,size*.96,6);parent=tail
    if w==4:
        head=pin('crest')
        for s in (-1,1):
            head.bulb(mid,(s*.221,.49,-.031),(.103,.119,.103),6)
            head.jewel(INK,(s*.226,.51,.066),.062,.061,.022)
            for i in range(3):
                head.tri(INK,(s*.271,.233+i*.07,-.07),(s*.271,.198+i*.07,-.13),(s*.271,.19+i*.07,.18))
    if w==7:
        wrist=pin('wristR')
        for j in range(3):
            vine=r.bone('leafTwist%d'%j,wrist,(0,-.21,.1))
            pts=[((.20+j*.08)*sin(t*.48+j*2.1),t*.03-.13,.13*t)for t in range(9)]
            vine.curve([mid,base,mid],pts,[.039-i*.004 for i in range(9)],5)
            for i in range(2,8,2):feather(vine,pts[i],offset(pts[i],.123*sin(j+i),.231,.151),.057,mid,edge)
        band=pin('palmL');band.ring(mid,(0,0,.071),.193,.026,12,False)
    if w in (10,14):
        hand=pin('palmL')
        bloom=r.bone('floatbloom',hand,(0,-.09,.28))
        b=r.bone('orbitCore',bloom,(0,0,0))
        for layer in range(3):
            count=(14 if w==10 else 9)-2*layer
            for i in range(count):
                petal(b,tau*(i+.39*layer)/count,.037*layer,.36-layer*.072,.121+.035*layer,.086 if w==10 else .113,
                      blend(mid,edge,.22*layer),edge)
        for i in range(9):
            a=tau*i/9;b.jewel(GOLD,(cos(a)*.077,.194,sin(a)*.077),.029,.092,.026)
        b.bulb(edge,(0,.14,0),(.086,.083,.086))
    if w==11:
        for s in (-1,1):
            for j in range(4):
                leg=r.bone('wingSpider%d_%d'%(s,j),chest,(s*.136,.579-j*.125,-.168))
                p=(s*(.44+j*.03),.50-j*.188,-.231)
                q=(s*(.913-j*.017),.709-j*.393,-.29)
                z=offset(q,s*.144,-.534,.63)
                leg.curve([base,tint(base,1.2),mid],[(0,0,0),p,q,z],[.078,.056,.044,0],6)
                leg.jewel(edge,p,.054,.094,.039)
                leg.tri(edge,offset(q,.021*s,0,.027),add(q,mul(sub(z,q),.64)),offset(q,-.039*s,-.178,.208))
    if w==12:
        for i in range(11):
            cloth=r.bone('ribbonVeil'+str(i),chest,((i-5)*.046,.69,-.187))
            u=(i-5)*.052
            cloth.ribbon([base,mid,base],[(0,0,0),(u*.28,-.27,-.134),(u,-.69,-.233),(u*1.32,-1.15+.053*(i%3),-.312)],[.052,.089,.106,0])
            if i%2:cloth.jewel(edge,(u*.25,-.19,-.145),.014,.043,.015)
        mask=pin('crest')
        for s in (-1,1):feather(mask,(s*.188,.157,.264),(s*.36,.514,.291),.089,mid,edge)
    if w==13:
        hand=pin('palmL')
        altar=r.bone('floatAltar',hand,(0,-.11,.37))
        pagoda=r.bone('orbitChime',altar,(0,0,0))
        for j in range(7):
            y=j*.092;d=.229-j*.016
            color=[0xDD5652,0xF78139,0xF6C853,0x62DA8D,0x39CEC7,0x6392F7,0xA572F6][j]
            pagoda.layers([base,color,GOLD,mid],[(y,d*.62,d*.62),(y+.048,d*.65,d*.65),(y+.057,d,d),(y+.067,d*1.02,d*1.02),(y+.091,d*.54,d*.54)],8)
            for i in range(4):
                a=(i+.125)*pi/2;pagoda.jewel(edge,(cos(a)*d,y+.048,sin(a)*d),.012,.031,.012)
        pagoda.rod(GOLD,(0,.64,0),(0,.84,0),.063,0,7)
    if w==15:
        hand=pin('palmL')
        tray=r.bone('floatplate',hand,(0,-.09,.31))
        tray.layers([base,GOLD,PALE],[(0,.22,.22),(.046,.276,.276),(.055,.271,.271),(.043,.25,.25)],12)
        for i in range(3):
            q=(i-1)*.122
            tray.curve([base,mid,tint(mid,1.13),mid,base],[(q-t*.015,.105+.009*i,.082*t)for t in (-2.5,-2,-.7,.7,2,2.5)],[.007,.049,.054,.054,.049,.007])
            for j in (-1,0,1):
                tray.rod(edge,(q-.033,.158,.052*j),(q+.026,.159,.049*j+.026),.006,.009,4)
    if w==16:
        for s in (-1,1):
            greave=pin('shin'+('R' if s==-1 else 'L'))
            greave.layers([base,mid,base,edge],[(-.269,.16,.166),(-.238,.175,.181),(-.119,.168,.157),(-.015,.19,.167),(.031,.19,.163)],8)
            greave.jewel(edge,(0,-.054,.177),.057,.12,.025)
            for i in range(3):feather(greave,(s*.128,-.04,-.09),(s*(.21+i*.045),.083+i*.032,-.36+.062*i),.04,mid,edge)
            shoe=pin('shoe'+('R'if s<0 else 'L'));shoe.box(base,(0,-.055,.033),(.265,.144,.333))
            shoe.jewel(edge,(0,-.042,.209),.065,.049,.029)
    return r
if __name__=='__main__':
    models=[make(w)for w in range(1,17)]
    print('Equipment bytes',sum(x.encode()for x in models))
    print('Triangles',[sum(len(p.faces)for p in x.parts)for x in models])
