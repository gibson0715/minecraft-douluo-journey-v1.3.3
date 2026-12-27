"""Sea court relief carved in positive Z. Units are metres. No billboards or world objects."""
from carving import *

def ribbon(p,path,main=PEARL,shadow=SLATE,light=BONE,d=.04,n=4):
    p.stroke(shadow,[(x,y,r+.031)for x,y,r in path],d=d,h=.074,n=n)
    p.stroke(main,path,d=d+.036,h=.099,n=n)
    p.stroke(light,[(x-r*.18,y,min(.026,r*.42))for x,y,r in path],d=d+.115,h=.042,n=n,ridge=False)

def pearl(p,x,y,r,stone=AZURE,d=.118):
    p.jewel(x,y,r*1.33,r*1.33,OCHRE,d,.046,10)
    p.jewel(x,y,r*1.18,r*1.18,LIME,d+.027,.066,10)
    p.jewel(x,y,r,r,stone,d+.06,.11,12)
    p.jewel(x-r*.22,y+r*.33,r*.27,r*.22,WHITE,d+.15,.025,7)

def pupil(p,x,y,r=.07):
    p.jewel(x,y,r*1.45,r*1.07,GILT,.175,.05)
    p.jewel(x,y,r,r*.91,LAPIS,.206,.039)
    p.jewel(x-.014,y+.02,r*.26,r*.26,WHITE,.245,.011,7)

def whale(p):
    # Sperm whale, lifted head in profile with a furrowed throat and forked tail.
    tail=[(.33,-1.02,.115),(.1,-1.35,.073),(-.27,-1.81,.023),(-.41,-1.97,.013)]
    for side in (p,p.transform(x=.4,y=-.22,sx=-1,sy=.81)):
        ribbon(side,tail,JADE,SLATE,PEARL)
    ribbon(p,[(.30,-1.2,.03),(.32,-.76,.11),(-.21,-.35,.31),(-.33,.31,.46),(.05,1.04,.53),(.43,1.51,.29),(.69,1.44,.055)],LAPIS,SLATE,AZURE)
    p.stroke(MIST,[(.65,1.42,.018),(.54,.97,.124),(.29,.52,.165),(.04,-.12,.065),(.14,-.58,.013)],d=.123,h=.091,n=5)
    for i in range(4):
        p.stroke(PATINA,[(.69-.04*i,1.38-.085*i),(.43-.059*i,.80-.077*i),(.09-.04*i,.21-.09*i)],.012,.202,.022)
    ribbon(p,[(-.40,.48,.06),(-.83,.04,.12),(-1.02,-.51,.012)],LAPIS,PATINA,JADE,.121)
    pupil(p,.14,.9,.105)
    p.spiral(-.64,1.37,.39,1.1,GILT,.046,.04,.06)
    for i in range(4):
        p.jewel(.14-.24*i,1.84+.2*(i%2),.048,.061,JADE,.085,.045,8)

def horse(p):
    # Coroneted seahorse with a curled tail and segmented armour.
    for i in range(7):
        p.ray(-.37,1.59-i*.203,2.14+i*.2,.46+.067*sin(i),.091,GILT,.04,.097,.37)
    for i in range(4):
        p.ray(-.28,-.23+.18*i,-2.52-i*.21,.76,.097,PATINA,.098,.055,.36)
    ribbon(p,[(.1,-1.51,.04),(-.17,-1.41,.06),(-.19,-1.08,.108),(.16,-.83,.17),(.33,-.21,.33),(-.05,.34,.39),(-.39,.87,.28),(-.23,1.44,.37),(.17,1.64,.24),(.49,1.31,.132),(.97,1.1,.102)],MIST,LAPIS,BONE)
    p.spiral(.03,-1.45,.52,.47,PATINA,.096,.103,.088,-1)
    p.spiral(.03,-1.45,.52,.47,LIME,.023,.184,.023,-1)
    for i in range(7):
        u=i/6
        p.stroke(GILT,[(-.52+.62*u,.64-u*1.37,.027),(-.11+.48*u,.52-u*1.32,.062),(.19+.27*u,.53-u*1.18,.012)],d=.17,h=.061)
    pupil(p,.11,1.45,.112)
    for i in range(3):
        p.ray(-.28+.16*i,1.69,2.4-.58*i,.49,.087,LIME,.077,.096,.08)
    pearl(p,-.073,1.86,.105)
    p.bar(.83,.98,.96,1.22,.057,GILT,.174,.049)
    p.jewel(.5,.52,.068,.068,MIST,.07,.038)
    p.jewel(.81,.72,.1,.1,PATINA,.08,.049)

def shell(p):
    # A nautilus cut through the chambers, set beneath a scalloped fan.
    for i in range(11):
        a=pi*.10+.08*pi*i
        u=cos(a);v=sin(a)
        h=1.12+.54*v
        x=u*h*.63;y=v*h+.36
        p.stroke(LAPIS,[(.03,.17,.03),(.46*x,y*.58,.162),(x,y,.123)],d=.057,h=.118)
        p.stroke(MIST if i%2 else PEARL,[(.03,.17,.01),(.48*x,y*.59,.133),(x,y,.061)],d=.102,h=.128)
        p.jewel(x,y,.055,.056,GILT,.207,.051)
    p.jewel(0,-.36,1.05,1.13,PATINA,.055,.11,24)
    for i in range(14):
        a=i*tau/14
        p.stroke(PEARL,[(.19*cos(a+.62),-.36+.19*sin(a+.62),.026),
                    (.66*cos(a+.26),-.36+.67*sin(a+.26),.094),
                    (.98*cos(a),-.36+1.07*sin(a),.018)],d=.136,h=.09)
    p.spiral(.01,-.30,1.05,.4,OCHRE,.084,.191,.052,-1,40)
    p.spiral(.01,-.30,1.05,.4,LIME,.039,.234,.043,-1,40)
    pearl(p,-.045,-.35,.232,WHITE,.19)
    for t in (-1,1):
        q=p.transform(sx=t)
        q.spiral(.58,-1.63,.35,1.1,GILT,.072,.09,.074)
        q.ray(0,-1.22,-1.04,1,.14,LAPIS,.091,.09,-.49)

def skate(p):
    # Manta turning in a spiral of current, dorsal constellation and cephalic fins.
    body=p.transform(y=.42)
    for t in (-1,1):
        q=body.transform(sx=t)
        ribbon(q,[(.09,.41,.26),(.54,.62,.32),(.91,1.03,.15),(1.11,1.53,.012)],PATINA,LAPIS,JADE)
        q.stroke(LAPIS,[(.15,.42,.29),(.37,.25,.21),(.53,-.04,.138),(.54,-.51,.018)],d=.08,h=.117)
        for j in range(3):
            q.stroke(MIST,[(.26,.09+j*.105),(.51,.36+j*.072),(.89,.88+j*.04)],.024,.181,.036,4,False)
        q.stroke(GILT,[(.12,.62,.1),(.28,.94,.07),(.11,1.17,.054),(.15,1.38,.02)],d=.117,h=.093)
        for j in range(4):
            q.jewel(.32+j*.115,.66+.118*j,.021,.028,WHITE,.194,.04,7)
    ribbon(body,[(.08,-2.49,.01),(.49,-2.23,.03),(.49,-1.83,.038),(.03,-1.36,.074),(0,-.77,.125),(0,-.04,.322),(0,.56,.237),(0,.79,.08)],LAPIS,PATINA,JADE,.113)
    for i in range(5):
        body.jewel(0,.5-.25*i,.05,.086,GILT,.27,.055,4)
    for t in (-1,1):pupil(body,.22*t,.65,.054)

def jelly(p):
    p.jewel(0,.94,1.045,.96,PATINA,.055,.134,28)
    p.jewel(0,1,.97,.85,JADE,.119,.088,26)
    for t in (-1,1):
        q=p.transform(sx=t)
        for i in range(3):
            q.stroke(PEARL,[(-.04,1.85,.026),(.23+.21*i,1.57,.067),
                               (.32+.29*i,.91,.049),(.15+.29*i,.46,.026)],d=.19,h=.046,n=4)
        for i in range(3):
            u=.16+i*.258
            h=1.91-.38*i
            points=[(u,.42,.068),(.17+u,.02,.084),(u*.8,-.41,.048),
                    (.3+u,-h*.57,.052),(.08+u,-h*.86,.03),(.31+u,-h,.009)]
            q.stroke(LAPIS,points,d=.118,h=.065,n=5)
            q.stroke(GILT if i==1 else AZURE,[(a,b,r*.4)for a,b,r in points],d=.176,h=.023,n=5)
    p.stroke(OCHRE,[(i*.18,.54+.083*cos(i*2.1),.089)for i in range(-5,6)],d=.202,h=.082)
    for i in range(-4,5):
        p.jewel(i*.18,.56+.083*cos(i*2.1),.049,.049,GLOW if i%2==0 else MIST,.259,.062,8)
    pearl(p,0,1.82,.14)

def turtle(p):
    for t in (-1,1):
        q=p.transform(sx=t)
        ribbon(q,[(.48,.68,.16),(.89,.4,.2),(1.03,-.18,.113),(.97,-.72,.006)],JADE,LAPIS,PEARL)
        q.stroke(PATINA,[(.39,-.82,.113),(.71,-1.22,.201),(.87,-1.69,.012)],d=.057,h=.095)
        q.spiral(.71,1.51,.28,1.2,GILT,.064,.101,.065,-1)
    ribbon(p,[(0,.91,.19),(0,1.36,.238),(0,1.75,.308),(0,2.01,.07)],PEARL,LAPIS,JADE)
    for t in (-1,1):pupil(p,t*.147,1.73,.052)
    p.jewel(0,-.03,.84,1.393,LAPIS,.036,.159,26)
    p.ellipse(0,-.03,.80,1.347,GILT,.076,.137,.099,32)
    for i in range(6):
        a=pi/6+i*tau/6
        x,y=.488*cos(a),.80*sin(a)
        p.jewel(x,y,.292,.45,PATINA if i%2 else JADE,.172,.078,6)
        p.ellipse(x,y,.292,.45,LIME,.029,.193,.054,6)
    p.jewel(0,0,.277,.419,MIST,.19,.09,6)
    pearl(p,0,0,.104,WHITE,.246)

def column(p,k):
    for side in (-1,1):
        q=p.transform(sx=side)
        q.bar(1.33,.39,1.33,12.58,.043,GILT,.014,.046)
        q.bar(1.23,.84,1.23,12.14,.025,STONE,.017,.052)
        for z in (q,q.transform(y=13,sy=-1)):
            z.stroke(SLATE,[(.02,.29),(1.01,.29),(1.15,.79),(1.3,1.22)],.072,.019,.052)
            z.stroke(LIME,[(.02,.29),(1.01,.29),(1.15,.79),(1.3,1.22)],.039,.064,.029)
            z.spiral(.86,.758,.303,1.64,OCHRE,.046,.061,.071)
            z.ray(.11,1.66,.86,1.33,.096,STONE,.022,.049,.23)
            z.ray(.11,1.66,.86,1.33,.036,LIME,.065,.034,.23)
            z.stroke(PATINA,[(.01,1.29,.046),(.49,1.58,.063),(.78,1.8,.084),(.86,2.24,.04),(1.1,2.68,.006)],d=.035,h=.07)
            for i in range(4):
                z.jewel(.52+.155*i,1.07+i*.151,.049,.071,JADE,.08,.069,5)
            z.stroke(GILT,[(0,2.48,.013),(.80,3.32,.069),(1.06,3.62,.052),(1.24,4.62,.01)],d=.033,h=.067,n=4)
            z.spiral(.77,3.94,.344,1.1,PATINA,.04,.051,.076,-1)
            for i in range(5):
                z.jewel(1.296,1.83+i*.92,.073,.174,LIME,.048,.067,4)
            z.jewel(0,2.72,.181,.45,GILT,.07,.076,4)
        q.ellipse(0,6.5,1.125,3.369,STONE,.05,.015,.036,27,pi/2,pi*1.5)
        q.ellipse(0,6.5,1.1,3.34,PEARL,.021,.022,.063,27,pi/2,pi*1.5)
    for y in (1.12,11.88):
        p.jewel(0,y,.427,.718,LAPIS,.04,.097,4)
        p.ellipse(0,y,.452,.749,GILT,.063,.113,.092,4)
        pearl(p,0,y,.23,AZURE)
    q=p.transform(y=6.5,sx=-.91 if k>=3 else .91,sy=1.165)
    (whale,skate,horse,shell,jelly,turtle)[k](q)

def pediment(p):
    # A pearl carried by converging tides. The unsealed trident is deliberately absent.
    for t in (-1,1):
        q=p.transform(sx=t)
        for i in range(3):
            q.stroke((SLATE,PEARL,GILT)[i],[(0,.29+i*.1,.042),(6,.29+i*.13,.061),(13,.26+i*.09,.054),(17.93,.2+i*.06,.005)],d=.02,h=.074)
        ribbon(q,[(.76,1.26,.14),(2.02,2.47,.46),(4.74,2.76,.39),(7.42,1.12,.254),
                (10.87,1.42,.21),(12.41,1.21,.08),(15.44,.69,.013)],PEARL,LAPIS,BONE,.051)
        q.stroke(GILT,[(.55,3.24,.018),(3.53,4.14,.062),(9.13,2.55,.044),(13.21,1.3,.018)],d=.084,h=.094)
        for i in range(6):
            x=2.04+2.25*i
            q.spiral(x,.99-.06*i,.49-.017*i,.29,JADE,.106-.009*i,.043,.121,1)
            q.jewel(x+1.1,.85,.144,.162,LIME,.063,.076)
        q.spiral(4.92,2.02,1.23,.52,PATINA,.204,.109,.149,-1,26)
        q.spiral(4.92,2.02,1.23,.52,LIME,.057,.253,.044,-1,26)
        q.spiral(9.3,1.48,.68,-1.9,STONE,.125,.107,.121,1)
        q.ray(.18,2.23,.61,3.44,.20,JADE,.174,.157,-.06)
        for i in range(4):
            q.ray(.41,2.95,.32+.209*i,3.78-.61*i,.126,LIME,.192,.122,.13)
            q.jewel(6.4+i*1.07,3.02-.31*i,.133,.133,MIST,.062,.08)
    p.jewel(0,2.38,1.71,1.78,LAPIS,.208,.136,28)
    p.ellipse(0,2.38,1.706,1.78,LIME,.135,.24,.16,32)
    p.ellipse(0,2.38,1.38,1.45,GILT,.048,.34,.146,32)
    for i in range(16):
        a=tau*i/16
        p.jewel(1.535*cos(a),2.38+1.587*sin(a),.055,.064,GLOW,.383,.055,8)
    p.jewel(0,2.38,.97,1.25,JADE,.316,.36,8)
    p.jewel(0,2.38,.816,1.08,AZURE,.451,.434,8)
    p.jewel(-.14,2.72,.421,.453,WHITE,.757,.127,8)

def tides():
    m=Mesh()
    for i,x in enumerate((-22,-14,-6,6,14,22)):
        column(Panel(m,x,4,-7.49),i)
    pediment(Panel(m,0,25,-8.48))
    return m
