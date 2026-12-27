"""A white, square peristyle and an unlit, windowless hall (chapters 220, 252).
world_io only accepts edits against the supplied pristine terrain. All offsets
are measured in blocks from the existing fast-travel position on the island.
"""
from form import *
from math import pi, cos, sin, hypot, atan2, sqrt
from functools import partial

PORCELAIN="blockus:marble"
ASHLAR="blockus:marble_bricks"
PEARL="blockus:polished_marble"
NACRE="blockus:chiseled_marble"
SALTSTONE="calcite"
MILK="white_stained_glass"
SILVER="iron_block"
DIORITE="polished_diorite"
MIST="light_blue_stained_glass"
PEARL_LAMP="pearlescent_froglight[axis=y]"
WATERSTONE="prismarine_bricks"
ALLOW=ADORN|{"blue_carpet","blue_stained_glass","prismarine","dark_prismarine","quartz_bricks",
              "white_stained_glass","blue_banner","light_blue_stained_glass","prismarine_stairs",
              "chain","gold_block","grass","dirt","stone","diorite","smooth_stone","calcite",
              "polished_diorite","flower_pot","blue_terracotta","amethyst_block","terracotta"}
CZ=-32
BRINE="polished_deepslate"
INK="deepslate_tiles"
GLOOM="polished_blackstone"
OBSIDIAN="obsidian"
CHISEL="chiseled_deepslate"
DUSK="tinted_glass"
PAVING="blockus:marble_tiles"
def setb(s,x,y,z,b):
    lay(s,x,y,z,b,ALLOW)

def shaft(s,x,z,front=False):
    # Octagonal plinth, recessed flutes and a flared double capital.
    for i in range(-3,4):
        for j in range(-3,4):
            d=hypot(i,j)
            if d>3.3:continue
            for y in range(21):
                reach=(3.2,2.93,2.44,2.16,2.28)[y] if y<5 else (2.36,2.85,3.05,3.15)[y-17] if y>=17 else 2.04
                if d>reach:continue
                mat=QP if d>=1 and (not i or not j) else PORCELAIN
                if y in (0,2,17,20):mat=PEARL
                if y in (1,18):mat=NACRE
                if y in (3,16):mat=SALTSTONE
                if y==19:mat=G if d>=2.72 and (not i or not j) else Q
                if y in (1,18) and i*j==0 and d>=2:mat=PEARL_LAMP
                setb(s,x+i,y,z+j,mat)
    if front:
        # Bas-relief backing stays flush. A client without the add-on sees
        # an ivory inlay rather than an exposed placeholder.
        for y in range(4,17):
            for dx in (-1,0,1):
                setb(s,x+dx,y,z+2,PEARL if dx==0 else M)
        for y in (4,16):
            setb(s,x,y,z+2,NACRE)
        setb(s,x,17,z+2,G)

def dimple(x,v):
    return min(abs(x-t)for t in (-22,-14,-6,6,14,22))<=2 and min(abs(v-t)for t in (-22,-14,-6,6,14,22))<=2

def peristyle(s):
    # Symmetric 49 x 49 square on a wide stepped white marble sill.
    for x in range(-27,28):
        for v in range(-27,28):
            z=CZ+v
            dist=max(abs(x),abs(v))
            if dist>26:continue
            for depth in range(1,5):
                b=PAVING if depth==1 else ASHLAR
                if dist in (17,19,25) and depth==1:b=DIORITE
                if dist==24 and depth==1:b=NACRE
                if depth==1 and abs(x)<5 and v>0:b=PEARL
                if depth==1 and abs(x)==5 and v>0:b=SILVER
                setb(s,x,-depth,z,b)
            if s.get(x,-5,z) in SOFT and dimple(x,v):
                for y in range(-5,-56,-1):
                    if s.get(x,y,z) not in SOFT:break
                    setb(s,x,y,z,ASHLAR if y>-10 else "andesite")
    for side in S:
        for x in (-22,-14,-6,6,14,22):
            shaft(s,x,CZ+22*side,side==1)
        for v in (-14,-6,6,14):
            shaft(s,22*side,CZ+v)
    # Continuous corner returns, drip edges, shadow grooves and dentils.
    for x in range(-26,27):
        for v in range(-26,27):
            d=max(abs(x),abs(v))
            z=CZ+v
            if 17<=d<=24:
                setb(s,x,20,z,PEARL if d%2 else Q)
            if 16<=d<=25:
                setb(s,x,21,z,PORCELAIN)
                setb(s,x,22,z,ASHLAR if d==25 else Q)
            if d==25:
                setb(s,x,20,z,inverse('quartz','south'if v<0 else 'north') if abs(v)>=abs(x) else inverse('quartz','east' if x<0 else 'west'))
                setb(s,x,22,z,NACRE if (x+v)%2 else PEARL)
            if d==26:
                if (x+v)%2==0 and min(abs(x),abs(v))<26:setb(s,x,21,z,slab('quartz','top'))
                setb(s,x,23,z,slab('quartz'))
            if 16<=d<=25:
                setb(s,x,23,z,Q if d!=24 else DIORITE)
            if d==23:
                setb(s,x,24,z,PEARL)
                if (x+v)%4==1:
                    setb(s,x,25,z,slab('quartz'))
    for face in S:
        # Low triangular pediments. At a distance the profile is a luminous dome.
        for i in range(-23,24):
            h=round(24+max(0,7-.3*abs(i)))
            for y in range(24,h+1):
                for a in range(20,24):
                    z=CZ+face*a
                    b=PEARL if y==h else DIORITE if a==23 else ASHLAR
                    if a==23 and y==h-1:b=Q
                    setb(s,i,y,z,b)
            setb(s,i,h,CZ+face*24,stair('quartz','east'if i<0 else 'west') if i else PEARL)
            if abs(i)<=20:
                setb(s,i,24,CZ+face*24,PEARL)
            if h>=26:
                setb(s,i,25,CZ+face*23,NACRE if i%4==0 else Q)

def dome(s):
    for x in range(-22,23):
        for v in range(-22,23):
            d=hypot(x,v)
            z=CZ+v
            if d>=17.25:
                if max(abs(x),abs(v))<=18:
                    for y in range(19,25):setb(s,x,y,z,ASHLAR)
                continue
            # Looking up, a quiet near-black inner surface without skylights.
            inner=round(18+15.8*sqrt(max(0,1-(d/16.8)**2)))
            upper=round(25+14.9*sqrt(max(0,1-(d/17.3)**2)))
            rib=abs(sin(8*atan2(v,x)))*d
            if d>=16:inner=18
            for y in range(inner,upper+1):
                if y<=inner+3 and y<upper:mat=GLOOM if d<16 else BRINE
                elif y==upper:mat=QP if rib<3 else PORCELAIN if d>10 else PEARL
                elif y==upper-1:mat=Q
                else:mat=ASHLAR
                setb(s,x,y,z,mat)
            if rib<3.25 and 2.4<d<17:
                setb(s,x,upper+1,z,Q if d<14 else M)
            if d<=3.25:
                h=42 if d>2 else 44
                for y in range(upper+1,h+1):
                    mat=PEARL_LAMP if y==43 else PEARL if y!=41 else NACRE
                    setb(s,x,y,z,mat)
    for y in range(45,50):
        setb(s,0,y,CZ,G if y in (45,49) else QP)
        if y<=46:
            for q in S:
                setb(s,q,y,CZ,Q)
                setb(s,0,y,CZ+q,Q)

def enclosure(s):
    # No windows in the cella. A 3 m deep door reveal tonally separates
    # the pale portico from massive dressed basalt on the inside.
    for x in range(-18,19):
        for v in range(-18,19):
            z=CZ+v
            d=max(abs(x),abs(v))
            if d<16:
                b=BRINE if d<15 else INK
                if abs(x)<=1 and v>=5:b=GLOOM
                if hypot(x,v)<7:b=INK
                setb(s,x,0,z,b)
                continue
            for y in range(21):
                if v>=16 and abs(x)<=4 and 1<=y<=15-max(0,abs(x)-2):
                    setb(s,x,y,z,"air")
                    continue
                if d==18:
                    mat=PAVING if (x+v)%6 in (2,4) else ASHLAR
                    if y in (1,16,17,19):mat=NACRE
                    if abs(x)<=5 and v>0:mat=PEARL
                else:
                    mat=GLOOM if y>0 and d==16 else INK
                    if y in (0,16):mat=BRINE
                setb(s,x,y,z,mat)
    for y in range(1,18):
        for dir in S:
            for i in (5,6):
                setb(s,dir*i,y,-13,QP if y not in (1,2,15,16) else NACRE)
                setb(s,dir*i,y,-14,PEARL)
    for x in range(-7,8):
        for y in (16,17):setb(s,x,y,-13,PEARL if y==16 else M)
        setb(s,x,18,-13,slab("quartz"))
    # Last step of the outside approach. Keep the axial flight clear.
    for x in range(-5,6):
        for z in range(-16,-10):
            setb(s,x,0,z,BRINE if z<=-15 else Q if z<-11 else stair("quartz","north"))
        for z in range(-10,-6):
            setb(s,x,-1,z,PORCELAIN)

def platforms(s):
    # Each polygon deliberately has a different footprint. No columns or signage in the chamber.
    def outside(k,u,v):
        a,b=abs(u),abs(v)
        return (
            u*u+v*v<=7,                         # round
            a<=1 and b<=3 or b<=1 and a<=2,       # spear
            a+b<=3 and min(a,b)<=1,              # diamond
            max(a,b)<=2 and (u*v==0 or a+b<=2),  # stepped
            (a<=1 and b<=1) or a==b==2 or a+b==2,# star
            a<=2 and b<=2 and a+b<4,             # octagon
            b<=2 and a<=2 and a+b<=3 and (b<2 or u==0),
        )[k]
    centres=[]
    for i in range(7):
        a=tau*i/7
        x,z=round(11*sin(a)),CZ-round(11*cos(a))
        centres.append((x,z))
        for u in range(-3,4):
            for v in range(-3,4):
                if not outside(i,u,v):continue
                setb(s,x+u,1,z+v,INK if abs(u)+abs(v)>=2 else GLOOM)
                if u==0 and v==0:setb(s,x+u,1,z+v,CHISEL)
        # Soft, local visibility for non-shader clients. No visible lamps.
        setb(s,x,5,z,"light[level=9,waterlogged=false]")
        s.goal(x,z,2)
    # Three concentric steps. Four shallow approaches avoid a jump requirement.
    for j,radius in enumerate((6.1,4.4,2.68)):
        for u in range(-6,7):
            for v in range(-6,7):
                d=hypot(u,v)
                if d>radius:continue
                b=GLOOM if d>radius-.83 else BRINE
                if max(abs(u),abs(v))==int(radius) and min(abs(u),abs(v))<=1 and j<2:
                    b=stair("polished_blackstone",("north" if v>0 else "south") if abs(v)>abs(u) else "west" if u>0 else "east")
                setb(s,u,j+1,CZ+v,b)
    # The blade points down into the seal. Only the tapered dark grip protrudes.
    setb(s,0,3,CZ,OBSIDIAN)
    setb(s,0,4,CZ,"polished_blackstone_wall[up=true,north=none,south=none,east=none,west=none,waterlogged=false]")
    setb(s,0,5,CZ,"polished_blackstone_wall[up=true,north=none,south=none,east=none,west=none,waterlogged=false]")
    setb(s,0,6,CZ,"polished_blackstone_wall[up=true,north=none,south=none,east=none,west=none,waterlogged=false]")
    setb(s,0,7,CZ,slab("polished_blackstone"))
    for x,z in ((0,-32),(-4,-32),(4,-32),(0,-28),(0,-36)):
        setb(s,x,9 if x==0 else 7,z,"light[level=11,waterlogged=false]")
    s.goal(0,-18,1)
    s.goal(0,-31,4)
    s.repairs.append(("seven unadorned platforms",centres,"sealed shaft",0,4,CZ))

def install(s):
    s.goals.clear()
    mark=partial(setb,s)
    for x in range(-27,28):
        for z in range(-59,-5):
            for y in range(51):
                if s.get(x,y,z)!="air":
                    mark(x,y,z,"air")
    peristyle(s)
    enclosure(s)
    dome(s)
    platforms(s)
    s.goal(23,7)
    s.goal(-23,7)
    s.goal(-10,-11)
    s.goal(10,-11)
