"""Harbour craft, signal station, ropewalk and the purple pearl clan's landing court."""
from form import *
from underworld import chains

WATER=SOFT|{"water"}
KEEL="stripped_dark_oak_log[axis=z]"
BIRCH="birch_planks"
PURPLE="purple_wool"
MALLARD="cyan_wool"
CANVAS="white_wool"


def pile(s,x,z,h):
    for y in range(h,-17,-1):
        if not s.put(x,y,z,T,WATER):
            break


def galley(s):
    # Broadside to the landing. Full keel, forecastle, poop deck, three masts and two flights.
    for z in range(-22,23):
        r=round(5*sqrt(1-(z/23)**2))
        if abs(z)>=18:
            r=max(0,r-(abs(z)-18)//2)
        for u in range(-r,r+1):
            x=u-33
            top=4 if abs(z)>14 else 1
            for y in range(-5,top+1):
                width=r if y>=-1 else max(0,r+y+1)
                if abs(u)>width:
                    continue
                if y==top:
                    b=F
                elif abs(u)==width:
                    b=C if y in (0,3) else W
                elif y==-5:
                    b=KEEL
                else:
                    b=F if y<0 or y==1 else "air"
                s.put(x,y,z,b,WATER)
            if abs(u)==r:
                if z not in (0,1,2) or u<0:
                    column(s,x,z,top+1,2 if z%5==0 else 1,(LOG if z%5==0 else fence("spruce","ns"),LAMP))
            elif abs(z)==15 and abs(u)>1:
                column(s,x,z,2,3,(LOG,WAVE,LOG),True)
    for q in S:
        for i in range(3):
            z=q*(12+i)
            for x in (-34,-33,-32):
                column(s,x,z,2,i,W,True)
                lay(s,x,2+i,z,stair("spruce","north" if q<0 else "south"))
        for x in (-35,-31):
            column(s,x,17*q,5,2,(MAP if q<0 else CRAFT,LAMP))
    # Billowed sails with indigo bands. The lower spars are above head height.
    for i,(z,h,r) in enumerate(((-12,22,5),(-2,29,8),(11,20,5))):
        column(s,-33,z,2,h-1,PINE)
        for y in (h-1,h-7):
            line(s,(-34-r,y,z),(-32+r,y,z),beam())
            for q in S:
                chains(s,(-33+q*r,y,z),(-33,y+3 if y<h-2 else h,z),1)
        for y in range(6,h):
            u=(y-6)/(h-7)
            w=r-round(1.5*u)
            for j in range(-w,w+1):
                v=z+round(3*sin(u*3.14159)*(1-(j/(w+.1))**2))
                if not j and v==z:
                    continue
                b=MALLARD if j in (-w,w) or y in (8,h-3) else CANVAS
                if i==1 and abs(hypot(j,y-16)-3)<.8:
                    b="blue_wool"
                lay(s,-33+j,y,v,b)
                if v>z:
                    s.put(-33+j,y,v-1,b)
                if y==6:
                    lay(s,-33+j,y-1,v,beam())
        for j in range(5):
            column(s,-33+j,z,h+1,2,("blue_wool",MALLARD))
    for q in S:
        chains(s,(-33,29,-2),(-33,22 if q<0 else 20,q*11),5)
        line(s,(-33,4,q*22),(-33,7,q*25),LOG)
        chains(s,(-33,7,q*25),(-33,18,q*12),2)


    # Gangway onto the already surveyed dock.
    for z in range(0,3):
        for j in range(7):
            x=-23-j
            y=min(1,(j+1)//2-1)
            column(s,x,z,-2,y+2,W,False)
            for yy in range(-2,y):
                s.put(x,yy,z,W,WATER)
            lay(s,x,y,z,stair("spruce","west") if j in (1,3) else F,WATER|ADORN)
            if j in (0,2,4):
                lay(s,x,y,z,F,WATER|ADORN)
            for h in range(y+1,y+4):
                lay(s,x,h,z,"air",WATER|ADORN)
    s.goal(-31,1,2)
    s.goal(-33,18,5)


def beacon(s):
    for z in range(3,26):
        for x in range(-18,-13):
            s.put(x,-1,z,beam("spruce","z") if x in (-18,-14) else F,WATER)
        if z%4==0:
            for x in (-18,-14):
                pile(s,x,z,-2)
                column(s,x,z,0,2,(LOG,LAMP))
    for x in range(-5,6):
        for v in range(-5,6):
            u,z=x-16,25+v
            r=hypot(x,v)
            if r>5.35:
                continue
            for j in range(-12,25):
                b=None
                if j<0:
                    b=B if r>4 or j<-2 else M
                elif j<16:
                    if r<4-j*.07 and r>=2-j*.01 and not (abs(x)<=1 and v<0 and j<4):
                        b=Q if (j//4)%2 else R
                elif j in (16,22):
                    b=W if r<3.7 else C
                elif j<22 and r<2.9:
                    b=O if r<1.6 else SUN
                elif j>22 and r<5-(j-21):
                    b=D
                if b:
                    s.put(u,j,z,b,WATER)
            if r<4.8 and 3.9<r:
                s.put(u,17,z,fence("dark_oak"))
    steps=[(-2,-2),(-2,-1),(-2,0),(-2,1),(-2,2),(-1,2),(0,2),(1,2),
           (2,2),(2,1),(2,0),(2,-1),(2,-2),(1,-2),(0,-2),(-1,-2)]
    for j,(x,v) in enumerate(steps):
        lay(s,x-16,j,v+25,F,WATER|ADORN)
        for h in range(j+1,j+4):
            lay(s,x-16,h,v+25,"air",WATER|ADORN|{"yellow_stained_glass"})
    column(s,-16,25,0,16,PINE,True)
    for j,(x,z) in enumerate(steps):
        if x==0 or z==0:
            line(s,(-16,j-1,25),(-16+x,j-1,25+z),beam())
    s.goal(-16,22,17)
    crown(s,-16,25,23,2,D,C,O)
    s.goal(-16,22)


def port(s):
    galley(s)
    beacon(s)
    for i,z in enumerate((-7,9)):
        for x in range(6,17):
            for v in range(z-2,z+2):
                s.put(x,2,v,F)
        for x in (8,14):
            for v in (z-2,z+1):
                column(s,x,v,0,8,(T,PINE,T,LOG))
                line(s,(x,7,v),(x,9,z),W)
        line(s,(5,9,z),(17,9,z),beam("dark_oak"))
        for x in range(6,17):
            for j in (-2,-1,0,1,2):
                y=10-abs(j)//2
                lay(s,x,y,z+j,CANVAS if x%3 else MALLARD)
                if abs(j)==1:
                    s.put(x,9,z+j,beam())
        for x in (9,11,13):
            column(s,x,z,3,1,(MAP if i else CRAFT,))


def pearl(s):
    # Island clan hall with a rigged foredeck, a pearl in the split-shell gable.
    for q in S:
        x=q*11
        for z in (-21,-10,1,12):
            column(s,x,z,-1,18,(B,LOG,LOG,T,C,LOG,LOG,O),True)
            if z>-21:
                chains(s,(x,15,z-11),(x,15,z),5)
            line(s,(x,14,z),(q*14,9,z),LOG)
        for i in range(11):
            x=q*(i+1)
            h=8+round(.91*i)
            path(s,[(x,7,-2),(x,h,0),(x+q*2,h+1,0)],W,True)
            line(s,(x,7,-1),(x,h-1,0),PURPLE if i%2 else W,True)
        for z in range(3,14):
            for x in range(5,13):
                s.floor(q*x,z,F if x%3 else W)
                if z in (5,10) and x%2:
                    s.stack(q*x,z,stair("dark_oak","south"))
        for j in (-1,1):
            x=q*8
            column(s,x,-14+j*5,0,6,(W,BOOK,BOOK,A,C,W))
    for x in range(-5,6):
        for v in range(-5,6):
            for w in range(-5,6):
                r=sqrt(x*x+v*v+w*w)
                if r<=5.45:
                    lay(s,x,v+13,w+1,P if r<4.1 else "purple_stained_glass" if w>1 else A)
    ring(s,0,13,2,6,C,True,True)
    line(s,(-5,6,2),(5,6,2),W,True)
    s.goal(0,10)
