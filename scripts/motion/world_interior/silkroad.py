"""The bazaar around the capital, performance hall, guest quarters and guild emporia."""
from form import *
from imperial import hip, bracket
from heraldry import branch

PINK="pink_terracotta"
PETAL="pink_stained_glass"
IVORY="smooth_sandstone"
JASPER="red_stained_glass"
ROSE="cherry_leaves[distance=7,persistent=true,waterlogged=false]"
WOOD="cherry_planks"
TILES=ADORN|{"pink_terracotta","pink_stained_glass","oak_fence","red_nether_brick_stairs","red_nether_bricks",
             "light_blue_carpet","green_carpet","cyan_carpet","purple_carpet"}


def flights(s,x,z,count,h):
    for i in range(count):
        start=i*h
        sign=1 if i%2==0 else -1
        for j in range(h):
            w=z+j if sign>0 else z+h-j-1
            for u in (x+i%2*2,x+1+i%2*2):
                for dy in range(h+3):
                    y=start+dy
                    b=W if dy<j else stair("dark_oak","south" if sign>0 else "north") if dy==j else "air"
                    if dy==h-1 and j<h-4:
                        b=W
                    if dy>h-1 and j<h-4:
                        continue
                    lay(s,u,y,w,b,TILES)
        for u in range(x,x+4):
            for w in (z-1,z+h):
                lay(s,u,start+h-1,w,F,TILES)
                for j in (0,1,2):
                    lay(s,u,start+h+j,w,"air",TILES)
        s.goal(x+1,z+h if sign>0 else z-1,start+h)


def moon(s):
    # Preserve the seven existing decks. Practice rooms, recital space, calligraphy and reading balconies.
    flights(s,-8,-4,6,8)
    flights(s,5,-4,6,8)
    for i in range(7):
        h=i*8
        if i:
            for q in S:
                for j in range(-3,4):
                    x=q*5+j
                    column(s,x,-10,h,4,(W,BOOK if i%2 else WOOD,BOOK if j%3 else P,W))
                    s.stack(x,-8,NOTE if i%3==0 else MAP if j==0 else slab("cherry","top"),y=h)
                    if j%2==0:
                        s.stack(x,-7,stair("cherry","south"),y=h)
            if 4<=i<6:
                for u in range(-4,5):
                    for w in range(-4,5):
                        if abs(u)==4 or abs(w)==4:
                            lay(s,u,h+7,w,W,TILES)
                            lay(s,u,h+8,w,fence("cherry","ew" if abs(w)==4 else "ns"),TILES)
                        else:
                            for v in range(h+6,h+10):
                                lay(s,u,v,w,"air",TILES)
            s.rosette(0,4,4,PINK,WOOD,P,h,5)
        for q in S:
            for t in (5,11):
                x=q*t
                column(s,x,13,h,8,(M,LOG,LOG,PINK,LOG,LOG,G if i%2 else P,W),True)
                bracket(s,x,h+4,13,W,WOOD,M)
            for u in range(-11,12):
                if u==0 and i==0:
                    continue
                z=14+int(i%2==0)
                for v in range(12,z+1):
                    lay(s,u,h-1,v,M if v==z else WOOD,TILES)
                if i:
                    lay(s,u,h,z,fence("cherry","ew") if u%5 else F,TILES)
                    if u%5==0:
                        lay(s,u,h+1,z,LAMP)
                if u%4==0 and i:
                    lamp(s,u,h-2,z,2)
        if i in (1,3,5):
            hip(s,0,15,14,3,h+7,D,JADE,W,PINK)


    for x in range(-4,5):
        column(s,x,-4,0,2 if abs(x)==4 else 1,(W,MAP),True)
        column(s,x,8,0,5,(M,W,PETAL if abs(x)<4 else LOG,WOOD,W),True)
    plaque(s,0,3,9,"/月轩","south","cherry")
    # Harp with independent strings and scroll trellis on the high south wall.
    for j in range(2):
        z=16+j
        path(s,[(-5,40,z),(-5,51,z),(-7,54,z),(-3,54,z),(0,51,z),(6,49,z),(5,39,z),(-5,39,z)],W,True)
        for x in range(-3,4):
            end=51-round(.5*x)
            line(s,(x,40,z),(x,end,z),M if not j else CHAIN)
    for x in (-5,5):
        line(s,(x,40,13),(x,40,17),W,True)
    line(s,(-4,5,13),(4,5,13),W,True)
    plaque(s,0,5,14,"/月轩","south","cherry")
    s.goal(0,-5,48)
    s.goal(0,-5,32)


def rose(s):
    flights(s,21,-37,2,6)
    for i in (1,2):
        y=i*6
        for x in (20,28,34,41):
            for z in (-41,-26):
                for t in S:
                    s.stack(x+t*2,z,W,LAMP,y=y)
                for d in (-1,0,1):
                    column(s,x+d,z,y,3,(W,PINK if d else BOOK,WOOD))
                    s.stack(x+d,z+1,stair("cherry","north"),y=y)
                for t in (-2,2):
                    column(s,x+t,z+1,y+2,4,(PETAL,WOOD,LOG,LOG))
                    line(s,(x+t,y+3,z+1),(x+t,y+3,z),W)
        s.goal(31,-33,y)
    for t in S:
        for x in (6,13):
            u=31+t*x
            column(s,u,-20,0,20,(W,R,PINK,PINK,LOG,WOOD),True)
            for y in (4,10,16):
                bracket(s,u,y-1,-20,W,WOOD,R)
        for x in range(6,15):
            for z in range(-21,-18):
                for y in (5,11):
                    lay(s,31+t*x,y,z,WOOD if z<-19 else W,TILES)
                    if z==-19:
                        lay(s,31+t*x,y+1,z,ROSE if x%2 else fence("dark_oak","ew"))
                        lamp(s,31+t*x,y-1,z,2)
        for x in (8,13):
            clipped(s,31+t*x,0,-13,6,ROSE)
    hip(s,31,-19,8,4,7,R,PINK,W,WOOD)
    for r,y,z in ((7,17,-19),(6,17,-18),(4,17,-17)):
        ring(s,31,y,z,r,W if r==7 else R,True,True)
    for x in range(-7,8):
        for y in range(-7,8):
            d=hypot(x,y)
            if d>7:
                continue
            a=atan2(y,x)
            b=PINK if d>4.7 else "red_wool"
            for z in range(-22,-18):
                lay(s,31+x,17+y,z,b,TILES)
            r=4.9+1.5*cos(5*a+d*.7)
            if d<r:
                lay(s,31+x,17+y,-18,R if abs(d-r)<1.2 else "red_concrete")
                lay(s,31+x,17+y,-17,P if d<1.6 else PETAL if abs(d-r)<1 else JASPER)
    for x in (28,34):
        line(s,(x,6,-16),(x,7,-20),W,True)
    line(s,(28,6,-16),(34,6,-16),W,True)
    plaque(s,31,6,-15,"/玫瑰酒店","south","cherry")
