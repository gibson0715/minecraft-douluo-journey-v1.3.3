"""Ice and fire, the heart of the forest, trapper's road and the polar wastes."""
from random import Random
from form import *
from imperial import hip

GROUNDS={"grass_block","packed_ice","blue_ice","snow_block","sand","dirt","coarse_dirt","gravel",
         "podzol","andesite","chipped:layed_stone_bricks","blockus:stone_tiles","stone","clay"}
SPRUCE="spruce_leaves[distance=7,persistent=true,waterlogged=false]"
LEAF="jungle_leaves[distance=7,persistent=true,waterlogged=false]"
ICE="packed_ice"
FROST="blue_ice"
SNOW="snow_block"
EMBER="red_sandstone"
MELT="orange_stained_glass"


def ground(s,x,z):
    return next((y for y in range(6,-16,-1) if s.original(x,y,z) in GROUNDS),None)


def shard(s,x,z,h,r,tilt,skin,core,tip,glow):
    y0=ground(s,x,z)
    if y0 is None:
        return
    for j in range(-1,h+1):
        width=max(0,round(r*(1-max(0,j/h)**1.65)))
        offset=round(tilt*(j/h))
        for u in range(-width,width+1):
            for v in range(-width,width+1):
                d=abs(u)+abs(v)
                if d>width+1:
                    continue
                y=y0+j
                b=tip if j>=h-1 else glow if (j==h//2 or j==h-2) and not u else core if d<width or (v==0 and u>0) else skin
                s.put(x+u+offset,y,z+v,b,SOFT|{"snow"})
                if j==0:
                    for k in range(1,8):
                        if not s.put(x+u,y-k,z+v,skin,SOFT|{"snow"}):
                            break
    line(s,(x,y0,z),(x+tilt,y0+h,z),core)


def glacier(s):
    rng=Random(834)
    for i in range(41):
        a=tau*i/41
        x,z=round(34*sin(a)),round(31*cos(a))
        if abs(x)<8 or abs(z)<4 or z>11 and x>15:
            continue
        shard(s,x,z,rng.randint(9,28),rng.randint(2,4),-round(x*.13),ICE,FROST,SNOW,L)
    for q in S:
        for x,z in ((12,-19),(24,-6),(17,12),(10,22),(30,22)):
            y=ground(s,x*q,z)
            if y is None:
                continue
            h=rng.randint(9,14)
            column(s,x*q,z,y+1,h,PINE)
            for j in range(3,h+1):
                w=round((h-j)/4)+int(j%3==1)
                for u in range(-w,w+1):
                    for v in range(-w,w+1):
                        if abs(u)+abs(v)<=w:
                            s.put(x*q+u,y+j,z+v,SPRUCE if j%3 else SNOW)
            s.put(x*q,y+h+1,z,SNOW)
        shard(s,9*q,-7,13,3,q,ICE,FROST,SNOW,L)
    vault(s,0,-7,9,7,7,FROST,ICE)
    for i in range(-7,8,2):
        y=round(7+7*sqrt(1-(i/9)**2))
        column(s,i,-7,y-3+abs(i)%3,4,L if abs(i)==3 else ICE)
    s.rosette(0,0,6,ICE,FROST,L,-1,6)


def spring(s):
    # The protected strip between the two pools stays walkable. No changes to lava or water.
    for q in S:
        for j in range(7):
            x=q*(19+(j%3))
            z=-11+j*3
            shard(s,x,z,7+j%3*3,2,-q*2,ICE,FROST,WAVE,L)
        for j in range(6):
            x=q*(20 if j%2 else 18)
            z=10+j*3
            shard(s,x,z,7+j%3*2,2,-q*2,"polished_blackstone",EMBER,MELT,"shroomlight")
        for x,z,tint in ((15,-15,BLUE),(8,-13,WAVE),(6,23,MELT),(15,21,"red_stained_glass")):
            h=ground(s,q*x,z)
            if h is None:
                continue
            column(s,q*x,z,h+1,4,(D if z<0 else B,L if z<0 else O,tint,tint))
            for t in range(6):
                a=t*tau/6
                u,v=round(2*sin(a)),round(2*cos(a))
                path(s,[(q*x,h+2,z),(q*x+u,h+3,z+v),(q*x+u,h+5,z+v)],tint)
        for z in (3,5):
            for t in range(2,20):
                x=q*t
                if s.get(x,-1,z) in GROUNDS:
                    lay(s,x,-1,z,L if t%5==0 else D if z==3 else R,GROUNDS)
    # Twin rare plants on either bank, with radial coloured leaves.
    for x,z,b,fruit in ((-11,-6,FROST,P),(11,15,R,O)):
        if s.original(x,-1,z)=="lava":
            # Set the plant outside the source pool.
            x,z=9,25
        h=ground(s,x,z)
        if h is None:
            continue
        column(s,x,z,h+1,6,(b,b,b,fruit,fruit,fruit))
        for j in range(8):
            a=tau*j/8
            u,v=round(4*sin(a)),round(4*cos(a))
            path(s,[(x,h+2,z),(x+u,h+4,z+v),(x+u,h+6,z+v)],b)
            line(s,(x,h+3,z),(x+u//2,h+7,z+v//2),WAVE if z<0 else MELT)
    s.goal(0,4)


def forest(s):
    # Graceful asymmetric canopy rather than repeated hemispheres. Connect each crown to its own trunk.
    rng=Random(76)
    coords=((-14,-24),(-7,22),(12,-31),(29,33),(22,-17),(34,3),(-30,16),(-27,-26),
            (49,19),(8,34),(37,-25),(50,-5))
    for index,(x,z) in enumerate(coords):
        h=ground(s,x,z)
        if h is None:
            continue
        height=rng.randrange(16,31)
        for t in range(height):
            w=2 if t<6 else 1
            for u in range(-w,w+1):
                for v in range(-w,w+1):
                    if abs(u)+abs(v)<=w:
                        s.put(x+u,h+t,z+v,BARK if (index+t//6)%2 else LOG,SOFT|{"water"})
        for j in range(7):
            a=(j+.2*index)*tau/7
            u,v=round(6*sin(a)),round(6*cos(a))
            low=ground(s,x+u,z+v)
            if low is not None:
                line(s,(x,h+4,z),(x+u,low,z+v),LOG)
            y=h+height+rng.randrange(-4,3)
            path(s,[(x,h+height-8,z),(x+u//2,y-4,z+v//2),(x+u,y,z+v)],BARK)


            for dx in range(-4,5):
                for dz in range(-4,5):
                    r=hypot(dx,dz)
                    if r>4+rng.random():
                        continue
                    thickness=round(sqrt(max(0,18-r*r))*.65)
                    for m in range(-thickness,thickness+1):
                        b=LEAF if index%2 else SPRUCE
                        if j%3==0:
                            b=AZ
                        s.put(x+u+dx,y+m,z+v+dz,b)
            if j%3==0:
                for i in range(4,10):
                    s.put(x+u,y-i,z+v,LEAF if i<9 else V)
                column(s,x+u,z+v,y-4,4,LEAF)
    # Fern carpet, starry pools and fallen logs at the edge of the ancient clearing.
    for a in range(650):
        x,z=rng.randint(-21,32),rng.randint(-31,33)
        y=ground(s,x,z)
        if y is None or hypot(x,z)<6 or s.original(x,y,z)!="grass_block":
            continue
        lay(s,x,y,z,MOSS if a%6 else V,GROUNDS)
        if a%4==0:
            s.put(x,y+1,z,AZ)
    for x,z in ((8,9),(-7,-16),(26,16)):
        h=ground(s,x,z)
        if h is None:
            continue
        for i in range(-3,4):
            y=ground(s,x+i,z)
            if y is None:
                continue
            s.put(x+i,y+1,z,beam("dark_oak"))
            if i%3==0:
                s.put(x+i,y+2,z,AZ)


def patrol(s):
    # Gate, two watch platforms and a long stretch of iron pickets, open at both ends.
    for q in S:
        for i in range(5,35):
            x=q*i
            y=ground(s,x,-12)
            if y is None:
                continue
            if (i-5)%7==0:
                column(s,x,-12,y+1,9,(STONE,B,LOG,T,LOG,T,W,O,slab("spruce")))
            else:
                column(s,x,-12,y+1,7,(STONE,I,I,I,I,I,B) if i%2 else (B,LOG,LOG,LOG,LOG,LOG,B))
                for j in range(2,7):
                    lay(s,x,y+j,-12,"iron_bars[east=true,west=true,north=false,south=false,waterlogged=false]" if i%2 else T)
        x=12*q
        for u in S:
            for v in S:
                column(s,x+2*u,-12+2*v,-2,16,(LOG,LOG,T,W))
        for i in range(-3,4):
            for j in range(-3,4):
                lay(s,x+i,8,-12+j,W)
                if abs(i)==3 or abs(j)==3:
                    lay(s,x+i,9,-12+j,fence("spruce"))
        hip(s,x,-12,4,4,14,W,T,LOG,STONE)
    for x in range(-5,6):
        column(s,x,-12,6,3,(LOG,W,LOG),True)
    hip(s,0,-12,7,3,10,W,T,LOG,STONE)
    plaque(s,0,7,-11,"/猎魂森林")
    s.goal(0,-18)


def grounds(s):
    for q in S:
        for z in (9,22,35):
            for u in range(13,24):
                x=q*u
                column(s,x,z,-1,2,(W,F))
                if u in (13,23):
                    column(s,x,z,1,7,(PINE,PINE,T,T,W,C,W))
        for z in range(9,36):
            for u in range(14,23):
                x=q*u
                if z%5!=0:
                    s.stack(x,z,stair("spruce","west" if q>0 else "east"))
                elif u%2==0:
                    s.stack(x,z,T,LAMP)
        hip(s,18*q,22,7,15,8,D,JADE,W,C)
        for i,z in enumerate((-19,-5,9,23)):
            x=q*42
            for j in (-3,3):
                column(s,x+j,z,0,4,(PINE,PINE,O,F))
            line(s,(x-3,1,z),(x+3,1,z),F)
            line(s,(x-3,2,z),(x+3,2,z),W)
    s.rosette(0,27,9,STONE,"red_terracotta",O,0,8)
    s.goal(0,27)


WILD={"jibei":glacier,"luori":spring,"xingdou_lake":forest,"hunt_soul":patrol,"hunt":grounds}
