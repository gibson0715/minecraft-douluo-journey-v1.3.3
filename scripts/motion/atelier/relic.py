"""Carved grip at rest and the one-piece golden silhouette after the server confirms the pull."""
from carving import *

def shaft(m,start,bronze,metal,patina,jewel,outer):
    y=start
    def ring(profile,color,fold=.015):
        m.lathe([(y+t,outer*r)for t,r in profile],color,24,fold=fold)
    ring([(0,1.18),(.14,1.29),(.31,1.01),(.68,.945),(2.67,.936),(2.95,1.032),
          (3.02,1.22),(3.085,1.06),(3.225,1.12),(3.47,.66),(3.585,0)],(metal,bronze,patina,patina,bronze,metal),.055)
    for i,t in enumerate((.05,.2,.38,.94,1.16,2.04,2.28,2.87,3.02,3.21)):
        w=.067 if i in (0,1,8,9)else .037
        r=1.36 if i in (0,1)else 1.21 if i in (8,9)else 1.096
        ring([(t-w,r-.12),(t,r),(t+w,r-.14)],(metal,bronze))
    for k in range(8):
        p=tau*k/8
        previous=None
        for i in range(21):
            a=p+tau*i/20
            b=i/20
            r=outer*(1.026+.129*cos(b*tau))
            row=[(radius*cos(a+q),y+.32+b*2.59,radius*sin(a+q))
                for q,radius in [(-.118,r),(.01,r+.022),(.118,r)]]
            if previous:
                for j in range(2):
                    m.quad(previous[j],previous[j+1],row[j+1],row[j],metal if k%2 and j else bronze)
            previous=row
        if k%2==0:
            dx=outer*1.116*cos(p);dz=outer*1.116*sin(p)
            m.lathe([(-.17,0),(-.05,.053),(.073,.049),(.17,0)],(bronze,jewel,metal),8,(dx,y+3.121,dz))
    ring([(3.33,.678),(3.43,1),(3.64,.8),(3.9,0)],(bronze,jewel,metal),.296)

def sealed(fixed=False):
    m=Mesh()
    if fixed:
        # Encircle the original wall and black cap at the overworld sanctuary.
        m.lathe([(0,.83),(.1,.85),(.22,.59),(.31,.44)],(BLACK,SLATE,INK),20)
        for t in (.49,1.47,2.41):
            m.lathe([(t-.051,.366),(t,.40),(t+.051,.366)],(SLATE,DEEP),16,fold=.064)
        m.lathe([(2.86,.376),(3,.764),(3.29,.834),(3.56,.74),(3.69,.476),(3.84,.0)],(INK,DEEP,BLACK,SLATE,INK),16)
        return m
    m.lathe([(0,.72),(.09,.67),(.14,.41),(.19,.216)],(INK,SLATE,BLACK),16,fold=.24)
    shaft(m,0,BLACK,SLATE,INK,DEEP,.177)
    return m

def blade():
    m=Mesh()
    # Lowered crown. A large central lozenge, swept pairs of tines and a fluted socket.
    m.lathe([(0,0),(.48,.078),(.96,.164),(1.29,.231),(1.49,.141),(1.7,.196),
             (2.06,.119),(2.19,.25),(2.33,.168)],(LIME,GILT,LIME,GILT,OCHRE,GILT,GILT,LIME),12,fold=.32)
    for back in (-1,1):
        p=Panel(m,0,0,0,1,1,back)
        for q in (p,p.mirror()):
            q.stroke(GILT,[(.009,1.916,.148),(.369,1.76,.143),(.774,1.475,.13),(.851,1.194,.135),(.74,.84,.104),(.61,.31,.004)],d=-.006,h=.148,n=5)
            q.stroke(LIME,[(.009,1.916,.04),(.369,1.76,.049),(.774,1.475,.045),(.851,1.194,.049),(.74,.84,.033),(.61,.31,.004)],d=.125,h=.047,n=5)
            q.stroke(OCHRE,[(.754,1.45,.072),(.56,1.3,.062),(.531,1.11,.044),(.64,.986,.01)],d=0,h=.089,n=5)
            q.stroke(LIME,[(.257,1.97,.09),(.42,2.09,.058),(.62,2.08,.029),(.738,1.944,.003)],d=.005,h=.081)
            q.spiral(.429,1.599,.228,.71,GILT,.053,.034,.084,1,21)
            q.ray(.014,1.97,1.13,.426,.061,GILT,.04,.134,-.32)
            for i in range(3):
                q.jewel(.289+i*.149,1.875-i*.078,.044,.044,MIST,.139,.036,7)
        p.jewel(0,1.778,.299,.49,OCHRE,.113,.117,4)
        p.ellipse(0,1.778,.261,.421,LIME,.049,.196,.071,4)
        p.jewel(0,1.778,.205,.341,AZURE,.218,.162,6)
        p.jewel(-.03,1.719,.076,.149,WHITE,.349,.055,5)
        p.stroke(GLOW,[(0,.13,.006),(0,.871,.041),(0,1.234,.054),(0,1.511,.014)],d=.062,h=.16,n=4)
    shaft(m,2.27,OCHRE,GILT,BRONZE,AZURE,.113)
    return m
