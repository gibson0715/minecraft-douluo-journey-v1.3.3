"""The ring sea, side ascents and sanctuary. Two survey origins share a single elevation."""
from form import *
from random import Random

PR="prismarine_bricks"
PALE="calcite"
SALT={"stone","andesite","dirt","grass_block","gravel","sand","clay"}
ROCKS=("stone","andesite","cobblestone","tuff","deepslate","mossy_cobblestone")
ABYSS="blue_terracotta"
CYAN="cyan_stained_glass"
OCEAN=ADORN|{"prismarine","blue_stained_glass","quartz_bricks","dark_prismarine","cyan_stained_glass"}


def reefs(s):
    # Change exposed stone only. Shape the old concentric cliff into overlapping outcrops.
    rng=Random(218)
    stone=np.array([k in SALT for k in s.palette])[s.volume[:62]]
    blank=s.volume[:62]==0
    side=stone & (np.roll(blank,1,2)|np.roll(blank,-1,2)|np.roll(blank,1,1)|np.roll(blank,-1,1))
    for j,w,u in zip(*np.nonzero(side)):
        x,y,z=int(u)-80,int(j)-16,int(w)-80
        if not (44<hypot(x,z)<64 and z<46 and y>=-12):
            continue
        a=atan2(x,z)
        ridge=cos(a*20+sin(y*.17))+.7*sin(a*43+y*.09)
        wave=y+2*sin(a*17)+.2*x-.14*z
        if ridge<-.62:
            m="tuff" if wave%8<5 else "mossy_cobblestone"
        elif wave%10<2:
            m="calcite" if y>13 else PR
        elif y<0 or ridge>.6:
            m="andesite" if wave%7<4 else "cobblestone"
        elif y>25 and ridge<.5:
            m=MOSS
        else:
            continue
        lay(s,x,y,z,m,SALT)
    for i in range(43):
        a=i*tau/43+.04*rng.random()
        x,z=round(48*sin(a)),round(48*cos(a))
        if z>26 or abs(z-2)<6:
            continue
        height=rng.randint(8,40)
        width=rng.randint(2,5)
        for v in range(-width,width+1):
            for u in range(-width,width+1):
                r=hypot(v,u)
                if r>width:
                    continue
                top=round(height*(1-(r/(width+1))**1.5)+rng.random()*3)-11
                for y in range(-20,top+1):
                    m=(MOSS if y==top and y>2 else "calcite" if (y+x)%13==0 else
                       ROCKS[(i+int((y+v*.35)/5)+int(r*.7))%len(ROCKS)])
                    s.put(x+u,y,z+v,m,SOFT|{"water"})
                if top>3 and rng.random()<.18:
                    column(s,x+u,z+v,top+1,rng.randint(1,3),AZ)
        if height>22:
            for dx in S:
                path(s,[(x,2,z),(x+dx*3,7,z),(x+dx*5,10,z)],PR)
                s.put(x+dx*5,11,z,L)
    # Cascades of solid ice and blue glass keep the water simulation unchanged.
    for a in (1.27,1.99,2.82,3.87,4.67,5.32):
        cx,cz=round(51*sin(a)),round(51*cos(a))
        for i in range(-2,3):
            x,z=cx+round(i*cos(a)),cz-round(i*sin(a))
            prev=None
            for y in range(22-abs(i),-13,-1):
                d=round(1+.19*(22-y))
                pos=(x-round(d*sin(a)),y,z-round(d*cos(a)))
                if prev:
                    line(s,prev,pos,("packed_ice","blue_ice",WAVE)[(i+2)%3])
                else:
                    line(s,(cx+round(5*sin(a)),y,cz+round(5*cos(a))),pos,PR)
                prev=pos
            s.put(prev[0],-13,prev[2],L,{"water","air"})


def buttress(s,x,z,top):
    for u in (-1,0,1):
        for v in (-1,0,1):
            for y in range(-20,top):
                b=PR if u*v else D if (y+top)%7 else M
                if y in (-11,top-3):
                    b=G
                elif y%9==0 and (not u or not v):
                    b=L
                s.put(x+u,y,z+v,b,SOFT|{"water"})


def base(s):
    # The original sanctuary's back half is a single layer 55 blocks above the ring sea.
    for x in (-15,0,15):
        for z in (37,49):
            buttress(s,x,z,42)
            for r,y in ((3,-13),(2,-11),(2,10),(2,32),(3,39)):
                for j in range(-r,r+1):
                    if r==3:
                        line(s,(x+j,y+1,z-r),(x+j,y+1,z+r),PR)
                    for d in S:
                        column(s,x+j,z+d*r,y,2,(Q,D))
                        column(s,x+d*r,z+j,y,2,(Q,D))
            vault(s,x,43,6,22,12,G,PR,True)
            for v in range(33,54):
                column(s,x,v,40,2,(D,Q))
        for q in S:
            for h in (10,32):
                line(s,(x,h,37),(x+q*3,h+6,37),PR)
    for x in (-8,8):
        for z in (36,38,48,50):
            vault(s,x,z,7,22,12,Q,D)
            vault(s,x,z,7,-2,10,D,PR)
    for z in range(33,55):
        for x in range(-19,20):
            if s.original(x,42,z)!="air":
                s.put(x,41,z,D if (x+z)%7 else M)
                if x%5==0 or z%6==0:
                    s.put(x,40,z,PR)
    for x in (-15,0,15):
        for y in (12,31):
            line(s,(x-2,y,35),(x+2,y,35),G)
            column(s,x,35,y-4,4,(L,PR,L,PR))
    for i in S:
        # Lateral 50-step ascent with a landing at the bend. Top elevation is 118.
        for j in range(22):
            x=i*(14+j)
            y=j-8
            for z in range(-1,6):
                column(s,x,z,y-2,3,(D,PR,G if z in (-1,5) else Q),True)
                lay(s,x,y+1,z,stair("quartz","east" if i>0 else "west") if z not in (-1,5) else M)
                if z in (-1,5) and j%5==0:
                    column(s,x,z,y+2,2,(G,L))
            if j in (5,12,19):
                buttress(s,x,2,y-1)
        for z in range(-1,50):
            y=min(42,max(14,z+9))
            for t in range(35,42):
                x=t*i
                if z<34 and t==35 and z<=5:
                    continue
                column(s,x,z,y-2,3,(D,PR,G if t in (35,41) else Q),True)
                if t in (35,41):
                    if t==35 and z<6:
                        continue
                    lay(s,x,y+1,z,M)
                    if z%6==1:
                        column(s,x,z,y+2,3,(G,L,slab("quartz")))
                elif 5<=z<33:
                    lay(s,x,y+1,z,stair("quartz","south"))
            if z in (2,11,20,29,38,45):
                buttress(s,38*i,z,y-2)
        for x in range(19,42):
            for z in range(60,65):
                lay(s,x*i,42,z,Q if z not in (60,64) else G if x%5 else L,ADORN|SALT)
        s.goal(38*i,35,43)
        s.goal(29*i,62,43)



def pillar(s):
    # A twisting fluted column; the original landing and its teleporter stay untouched.
    for y in range(-7,16):
        for x in range(-3,3):
            for z in range(-1,6):
                if (abs(x+.5)>1.5 or abs(z-2)>1) and y not in (5,12,13,14):
                    continue
                v=(x*3+z+y//2)%6
                m=D if v<3 else PR if v<5 else JADE
                if y in (-7,-3,4,6,11,14):
                    m=G if abs(z-2)==1 else M
                if y in (5,12,13):
                    m=L if v<2 else Q
                lay(s,x,y,z,m,OCEAN)
    for q in S:
        x=4*q
        for z in (1,3):
            path(s,[(x,-8,z),(x,-4,z),(3*q,-1,z)],G)
            path(s,[(q*3,5,z),(q*5,6,z),(q*5,9,z),(q*4,11,z),(q*3,12,z)],D)
            for y in (6,10):
                s.put(q*5,y,z-1,L)
        # A seahorse in relief on both faces; curly tail and rising dorsal crest.
        for j in range(3):
            z=2+q*(1+j)
            path(s,[(-1,15,z),(-4,17,z),(-4,20,z),(0,21,z),(2,20,z),
                    (2,18,z),(0,18,z)],G if j==2 else D,True)
            path(s,[(-1,21,z),(2,24,z),(3,28,z),(2,31,z),(0,32,z),(-3,31,z),
                    (-5,29,z),(-2,29,z),(0,28,z),(0,26,z),(-2,24,z),(-1,21,z)],G if j==2 else D,True)
            for y,lo,hi in ((22,-1,0),(23,-1,1),(24,-1,2),(25,0,2),(26,1,2),
                            (27,1,2),(28,0,2),(29,-2,2),(30,-2,1),(31,-1,0)):
                for u in range(lo,hi+1):
                    lay(s,u,y,z,L if (u,y)==(-1,30) else PR if j!=2 else JADE)
            for i in range(4):
                line(s,(2,24+i*2,z),(4,25+i*2,z),G,True)
    for x in range(-13,14):
        for z in range(-12,16):
            d=hypot(x,z-2)
            if 9<d<10 or 12<d<13:
                lay(s,x,-8,z,L if (x+z)%5==0 else D,ADORN|SALT)
                s.put(x,-9,z,PR)
    for i in range(7):
        a=tau*(i+.5)/7
        x,z=round(12*cos(a)),round(12*sin(a))+2
        if abs(x)<=3 or abs(z-2)<=3:
            continue
        column(s,x,z,-9,7,(M,D,M,L,G,PR,slab("quartz")),True)


def build(s):
    if s.key=="haima":
        reefs(s)
        base(s)
        pillar(s)
    else:
        from sanctuary import install
        pilgrim(s)
        escarpment(s)
        install(s)


def pilgrim(s):
    # Cloisters, salt gardens and wave-shaped buttresses on the upper outcrop.
    for q in S:
        for z in range(-29,29):
            bounds=range(22,37) if z<-11 else range(6,37) if z<23 else range(8,26)
            for t in bounds:
                x=q*t
                if z>=-9 and t<=8:
                    b=Q if t==6 else D if t==7 else L if z%5==0 else PR
                elif t>=29 or z%12 in (0,1):
                    b=M if t%8==1 or z%12==1 else PR
                elif 9<t<24:
                    b=PR if t%6 in (0,1) else D
                else:
                    continue
                lay(s,x,-1,z,b,OCEAN|SALT)
                if s.get(x,-2,z) in SOFT:
                    column(s,x,z,-8,7,PR)
        for z in (-30,-20,-10,0,10,20):
            x=q*32
            stonepier(s,x,z,-3,14,D,QP,M,L)
            if z!=-30:
                vault(s,x,z-5,5,6,4,M,PR,True,True)
                for u in range(-2,3):
                    for v in range(z-10,z+1):
                        lay(s,x+u,13,v,D if u else PR)
            if z%20==0:
                crown(s,x,z,13,2,PR,M,L)
        for x,z in ((13,0),(19,14)):
            basin(s,x*q,0,z,5,D,PR,L,CYAN,M)
        for z in range(-3,20,6):
            x=26*q
            clipped(s,x,0,z,6+int(z%4==1),"azalea_leaves[distance=7,persistent=true,waterlogged=false]")
        for t in range(1 if q<0 else 0,10):
            for z in range(26,66):
                y=round(-1-.0075*(z-26)**2)
                if t<=6 or t in (8,9):
                    m=Q if t<5 else PR if t==5 else D if t!=8 or z%7 else L
                    lay(s,q*t,y,z,m,OCEAN|SALT)
                    for j in range(1,9):
                        s.put(q*t,y-j,z,D if j==1 else "stone")
                    for j in range(1,4):
                        if s.get(q*t,y+j,z) in SALT:
                            lay(s,q*t,y+j,z,"air",SALT)
        s.goal(q*23,7)
    s.goal(0,-16)


def escarpment(s):
    rng=Random(1618)
    for q in S:
        for i,(x,z,r,top) in enumerate(((48,-26,8,17),(45,-13,6,8),(54,4,9,13),(46,19,5,7),
                                           (37,28,7,11),(28,41,6,5),(19,54,5,1),(62,27,8,7),
                                           (61,-10,6,9),(60,14,7,12))):
            x=x*q+rng.randrange(-3,4)
            z=z+rng.randrange(-2,3)
            for u in range(-r,r+1):
                for v in range(-r,r+1):
                    d=hypot(u,v*.8)+.9*sin(u+.6*v)
                    if d>r or z+v<=-28 and abs(x+u)<=43:
                        continue
                    y=next((j for j in range(0,-24,-1) if s.original(x+u,j,z+v) in SALT),None)
                    if y is None:
                        continue
                    peak=round(y+(top-y)*(1-(d/r)**1.3)+rng.random()*2)
                    for h in range(y+1,peak+1):
                        m=ROCKS[(i+int((h+.4*u+.2*v)/3))%6]
                        if h==peak:
                            m=MOSS if d>2 else "calcite"
                        elif (h+u//2+v//4)%12==2:
                            m="calcite"
                        s.put(x+u,h,z+v,m)
                    if y<peak and d>2 and rng.random()<.16:
                        column(s,x+u,z+v,peak+1,rng.randrange(1,4),AZ)
            if top<5 or abs(x)>52:
                continue
            # Wind-bent pines growing out from the high side of the rocks.
            path(s,[(x,top-4,z),(x,top+1,z),(x+q*2,top+4,z),(x+q*4,top+5,z)],BARK)
            for j in range(3):
                for u in range(-3,4):
                    for v in range(-3,4):
                        if hypot(u,v)<3.4-j:
                            s.put(x+q*4+u,top+5+j,z+v,"jungle_leaves[distance=7,persistent=true,waterlogged=false]")
    # Veins follow the visible slope. Leave the ridge by the arrival platform undisturbed.
    for x in range(-76,77):
        for z in range(-30,76):
            if abs(x)<12 or abs(x)<43 and z<30:
                continue
            h=next((j for j in range(-1,-17,-1) if s.original(x,j,z) in SALT),None)
            if h is None:
                continue
            t=sin(x*.14+sin(.21*z))+cos(z*.15+sin(.6*x)*.44)+.26*cos(1.7*x+.63*z)
            if t>1.3:
                lay(s,x,h,z,"calcite" if t>1.65 else "andesite",SALT)
            elif t<-.8 or x%19==0 and z%7==0:
                lay(s,x,h,z,MOSS if t<-1.3 else "mossy_cobblestone",SALT)
                if t<-1.37 and rng.random()<.2:
                    s.put(x,h+1,z,AZ)
