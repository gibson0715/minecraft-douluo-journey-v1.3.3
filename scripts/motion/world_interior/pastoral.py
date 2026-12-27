"""Rural carpentry. Buildings retain their beds, ladders, storage and entrance positions."""
from form import *
from random import Random

STRAW="hay_block[axis=y]"
THATCH="mud_bricks"
PANEL="stripped_oak_wood[axis=y]"
RUSTIC=ADORN|{"waxed_oxidized_cut_copper_stairs","dark_oak_leaves","spruce_fence",
               "moss_block","mossy_cobblestone","spruce_leaves","oak_leaves","oak_fence"}
LEAF="oak_leaves[distance=7,persistent=true,waterlogged=false]"


def orchard(s,cx,cz,h=6,foliage=LEAF):
    if s.get(cx,0,cz) not in SOFT or not tile(s.get(cx,-1,cz)):
        return
    if any(s.get(x,h,z) not in SOFT for x in range(cx-2,cx+3) for z in range(cz-2,cz+3)):
        return
    rng=Random(cx*31+cz)
    column(s,cx,cz,0,h,BARK)
    for dx,dz in [(2,1),(-1,2),(-2,-1),(1,-2),(0,0)]:
        y=h+(1 if not dx else rng.randint(-2,0))
        line(s,(cx,h-3,cz),(cx+dx,y,cz+dz),BARK)
        for i in range(-2,3):
            for j in range(-2,3):
                for k in range(-1,3):
                    if i*i+j*j+1.2*k*k<=4+rng.random():
                        s.put(cx+dx+i,y+k,cz+dz+j,foliage if rng.random()>.12 else AZ)


def canopy(s,x,z,w,d,h,roof,post):
    # A four-post frame complete with tie beams and two sloped faces.
    for q in S:
        for j in S:
            column(s,x+q*w,z+j*d,0,h,post)
        line(s,(x-w,h-1,z+q*d),(x+w,h-1,z+q*d),beam())
        line(s,(x+q*w,h-1,z-d),(x+q*w,h-1,z+d),beam(axis="z"))
    for u in range(-w-1,w+2):
        for v in range(-d-1,d+2):
            y=h+(d+1-abs(v))//2
            b=roof if abs(u)<=w else W
            s.put(x+u,y,z+v,b)
            if abs(v)<d and (d+1-abs(v))%2==0:
                s.put(x+u,y-1,z+v,beam())
    for q in S:
        lamp(s,x+q*(w-1),h-2,z+d,1)


def old_houses(s):
    # The tower formerly blocked the doorway and rose through a village roof.
    # Replace the shaft above the repaired passage with a timber loft and weather vane.
    for x in range(-7,8):
        for z in range(-42,-26):
            for y in range(10,37):
                if z>=-41:
                    lay(s,x,y,z,"air",RUSTIC)
            if z>=-39:
                for y in range(4,10):
                    b=s.original(x,y,z)
                    if b.startswith("blockus:") or b=="wall_torch":
                        lay(s,x,y,z,"air",RUSTIC)
    for x in range(-5,4):
        for z in range(-38,-29):
            for y in range(4):
                if s.get(x,y,z)=="blockus:marble_bricks":
                    lay(s,x,y,z,PINE if z in (-36,-31) else F)
    for x in range(-19,18):
        for z in range(-53,-32):
            d=abs(z+43)
            if d>9:
                continue
            h=18-d
            for y in range(9,20):
                if y<h and y>=10:
                    lay(s,x,y,z,W if abs(x+1)==17 else F,RUSTIC)
                if y==h:
                    lay(s,x,y,z,beam("dark_oak") if d==0 or x%7==0 else
                        stair("spruce","north" if z>-43 else "south"),RUSTIC)
                if y>h and y>10:
                    lay(s,x,y,z,"air",RUSTIC)
    for x in (-18,-13,-8,-5,3,7,12,16):
        column(s,x,-35,0,10,(PINE,PINE,PINE,PINE,T),True)
        lay(s,x,0,-35,"mossy_cobblestone")
        for j in (4,9):
            lay(s,x,j,-34,beam(axis="z"))
            lamp(s,x,j-1,-34,1)
    for x in range(-18,17):
        for j in (4,9):
            lay(s,x,j,-35,beam())
        for y in range(10):
            if s.get(x,y,-36)=="blockus:limestone":
                lay(s,x,y,-36,PANEL if y%5 else "cobblestone")
    # Open-sided central porch with projecting gable.
    for x in range(-6,5):
        for z in range(-39,-28):
            dx=abs(x+1)
            y=11-dx
            lay(s,x,y,z,beam("dark_oak","z") if not dx else stair("dark_oak","east" if x< -1 else "west"))
            if dx<5:
                lay(s,x,y-1,z,F)
            if z==-30:
                for h in range(4,y):
                    lay(s,x,h,z,beam() if h==4 or abs(x+1)==h-4 else PANEL)
        for z in (-36,-31):
            lay(s,x,4,z,beam())
    for x in (-5,3):
        column(s,x,-30,0,6,PINE,True)
        column(s,x,-29,4,2,beam(axis="z"),True)
        lamp(s,x,3,-29,1)
    for i in range(-2,3):
        for j in range(3):
            lay(s,i-1,5+j,-29,("green_terracotta" if i%2 else "moss_block") if j<2 else W)
    plaque(s,-1,5,-28,"/史莱克学院/只收怪物")
    for q in S:
        lay(s,-1+q,6,-28,"lime_stained_glass")
        lay(s,-1+q,6,-29,O)
    # Alternating roof materials, timber frames and attics break the old mirrored barracks.
    for n,(x0,x1,z0,z1,style) in enumerate([(-51,-35,-48,-31,"dark_oak"),(33,50,-48,-31,"spruce"),
                                           (-51,-35,-27,-13,"oak"),(33,50,-28,-13,"dark_oak")]):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                for y in range(19):
                    old=s.original(x,y,z)
                    if old=="waxed_oxidized_cut_copper_stairs":
                        face="north" if z>(z0+z1)//2 else "south"
                        lay(s,x,y,z,stair(style,face),RUSTIC)
                    if old=="waxed_oxidized_copper":
                        lay(s,x,y,z,beam(style) if n%2 or y%3==0 else THATCH)
                    if old=="blockus:limestone":
                        lay(s,x,y,z,LOG if y%5==4 or (x+z*2)%9==0 else PANEL)
        front=z1-1
        for x in range(x0+3,x1,5):
            h=9 if n<2 else 5
            column(s,x,front,0,h,PINE,True)
            column(s,x,front+1,h-2,2,beam(axis="z"),True)
        if n!=2:
            x=x0+4
            z=z0+7
            top=(21,20,15,15)[n]
            for y in range(9 if n<2 else 6,top):
                for dx,dz in ((0,0),(1,0),(0,1),(1,1)):
                    lay(s,x+dx,y,z+dz,"stone_bricks" if y%3 else "cobblestone",RUSTIC)
            for j in (0,1):
                lay(s,x+j,top,z,slab("stone_brick"))
        for x in (x0+5,x1-4):
            for i in range(-2,3):
                z=z1-4
                y=12 if n<2 else 7
                for h in range(4-abs(i)):
                    lay(s,x+i,y+h,z,"glass" if h in (1,2) and abs(i)<2 else T,RUSTIC)
                lay(s,x+i,y+4-abs(i),z,W,RUSTIC)
                line(s,(x+i,y+4-abs(i),z),(x+i,y+4-abs(i),z-4),beam(style,"z"),True)



def campus(s):
    old_houses(s)
    # De-emphasise the copper gate. Rough oak sign hangs over the examiner's table.
    for x in range(-15,16):
        for z in range(39,46):
            for y in range(8,14):
                lay(s,x,y,z,"air",RUSTIC)
    for x in range(-13,13):
        for z in (42,43):
            lay(s,x,8,z,beam("dark_oak"),RUSTIC)
        for z in range(40,46):
            lay(s,x,10-(abs(z-43)//2),z,slab("spruce") if z in (40,45) else W,RUSTIC)
        if x%4==0:
            line(s,(x,9,40),(x,9,45),beam(axis="z"),True)
    for x in (-9,8):
        column(s,x,43,0,9,LOG,True)
        for q in S:
            line(s,(x,5,44),(x+q*3,8,44),BARK,True)
        lamp(s,x,7,45,2)
        lay(s,x,8,45,beam(axis="z"))
    for x in range(-5,5):
        for y in range(5,9):
            lay(s,x,y,44,T if x in (-5,4) else F if y in (6,7) else W,RUSTIC)
    for x in (-2,1):
        lay(s,x,7,45,MOSS)
        lay(s,x,6,45,"lime_stained_glass")
        lay(s,x,6,44,O)
    for x in (-1,0):
        lay(s,x,5,45,"bone_block[axis=y]")
    plaque(s,0,6,45,"/史莱克学院")
    canopy(s,-7,50,4,2,5,THATCH,PINE)
    for x in range(-9,-4):
        s.stack(x,51,MAP if x==-7 else F)
    s.stack(-7,50,stair("spruce","north"))
    plaque(s,-7,0,52,"招生处/报名费十枚金魂币")
    # The sausage barrow on the court, crop beds, sand practice ring, balance course and shooting line.
    for x in range(11,17):
        for z in range(-9,-6):
            s.stack(x,z,W)
            s.put(x,4,z,"red_wool" if x%2 else "white_wool")
        s.put(x,3,-7,slab("dark_oak"))
        if x in (11,16):
            column(s,x,-8,1,3,PINE)
            s.put(x,0,-6,"dark_oak_log[axis=z]")
    s.put(13,1,-8,CRAFT)
    plaque(s,14,0,-6,"奥斯卡/香肠车")
    for x in range(-37,-12):
        for z in range(-16,13):
            d=hypot(x+25,z+2)
            if d<=11 and s.get(x,0,z) in SOFT:
                s.floor(x,z,"coarse_dirt" if d<9.6 else MOSS if d<10 else F)
    for j in range(12):
        a=tau*(j+.5)/12
        x,z=-25+round(11*cos(a)),-2+round(11*sin(a))
        s.stack(x,z,BARK,slab("spruce"))
    for q in S:
        line(s,(-30,4,q*10),(-20,4,q*10),beam())
        for x in (-30,-20):
            column(s,x,10*q,0,4,PINE)
        for x in (-28,-25,-22):
            lamp(s,x,3,10*q,1)
    for x in range(36,48,3):
        for z in (12,18,24):
            s.stack(x,z,PINE,*([] if (x+z)%2 else [PINE]))
        for z in (28,31,34):
            s.stack(x,z,STRAW)
    for x in (-47,46,-36,34):
        for z in (7,36):
            orchard(s,x,z,5+abs(x+z)%4)
    for x in (-32,-25,-18):
        for z in range(24,33):
            for t in range(-2,3):
                if s.get(x+t,0,z) in SOFT:
                    s.floor(x+t,z,"podzol[snowy=false]" if abs(t)==2 else "rooted_dirt")
                    if t in (-1,1):
                        s.put(x+t,0,z,"azalea")
    # Porch and gable, exterior staircase to the existing upper dormitory.
    for j in range(5):
        for x in (11,12,13):
            z=-30-j
            column(s,x,z,0,j,PINE,True)
            lay(s,x,j,z,stair("spruce","north"))
    for x in range(10,16):
        for z in (-36,-35):
            lay(s,x,4,z,F)
            for y in range(5,8):
                lay(s,x,y,z,T if x in (10,15) else "air")
        lay(s,x,8,-35,beam())
    for x in range(-13,10,5):
        column(s,x,-50,5,3,(BOOK,BOOK,F))
        line(s,(x,8,-50),(x,8,-37),beam(axis="z"))
    s.goal(12,-39,5)
    s.goal(-25,-2)
    s.goal(0,49)


def hamlet(s):
    # Hammer board faces the road. Hearth flue through the exact back corner.
    for j in range(-3,4):
        for y in range(4,10):
            b=W if abs(j)==3 or y in (4,9) else F
            if y in (7,8) and abs(j)<3 or y in (5,6) and not j:
                b=I
            lay(s,-5,y,j-1,b,RUSTIC)
        lay(s,-6,4,j-1,beam(),RUSTIC)
    for x in (-14,-13):
        for z in (-7,-6):
            for y in range(4,15):
                lay(s,x,y,z,"bricks" if (x+z+y)%3 else "stone_bricks",RUSTIC)
            lay(s,x,15,z,slab("brick"))
    for x in range(-14,-10):
        lay(s,x,1,-6,O if x in (-13,-12) else B)
        lay(s,x,2,-6,inverse("stone_brick","north"))
    for x in (-15,-10):
        column(s,x,-6,0,4,"stone_bricks",True)
    plaque(s,-4,5,-1,"/唐记铁匠铺","east")
    # Roof beams and wooden struts face the four old tracks.
    for x0,x1,z0,z1,h in [(-3,8,-36,-28,4),(14,25,-29,-20,5),(-33,-23,-19,-10,5),
                            (-10,0,-18,-9,5),(21,32,-14,-5,4),(-29,-18,-3,6,5),
                            (-23,-11,20,30,5),(-3,10,20,30,5),(21,31,12,21,5)]:
        for x in range(x0,x1+1):
            for z in (z0,z1):
                for y in range(h):
                    if s.get(x,y,z)=="blockus:limestone":
                        lay(s,x,y,z,PANEL if y>0 else "cobblestone")
                if z==z1:
                    lay(s,x,h-1,z,beam())
        for x in (x0,x1):
            for z in (z0,z1):
                if s.original(x,0,z).endswith("log"):
                    column(s,x,z,0,h+1,PINE,True)
            line(s,(x,h,z0),(x,h,z1),beam("dark_oak","z"),True)
        for x in (x0+1,x1-1):
            for z in range(z0+1,z1):
                s.put(x,h-1,z,beam(axis="z"))
        if z0>0 or x1<-15:
            for x in range(x0,x1+1):
                for z in range(z0,z1+1):
                    for y in range(h,h+7):
                        if s.get(x,y,z)=="dark_oak_planks":
                            lay(s,x,y,z,"mud_bricks" if (x+z)%4 else W)
    for x,z in ((13,17),(35,6),(-36,3),(15,-13),(-19,13),(-30,26),(-13,-24)):
        orchard(s,x,z,6)
    # Palm-shaped handprint on the stele. Six black stones around the blue crystal.
    x,z=8,6
    for dx in range(-3,4):
        for dz in range(-2,3):
            s.floor(x+dx,z+dz,STONE if abs(dx)<3 and abs(dz)<2 else "mossy_cobblestone")
    for dx in range(-2,3):
        column(s,x+dx,z,0,8,(B,STONE,"stone_bricks","stone_bricks","stone_bricks","stone_bricks",STONE,slab("stone_brick")),True)
        for y in range(2,([4,6,7,6,5][dx+2])):
            lay(s,x+dx,y,z-1,"deepslate_tiles")
    plaque(s,8,1,5,"/圣魂村","north")
    for t in range(6):
        u=27+round(3*cos(t*tau/6))
        v=-10+round(2*sin(t*tau/6))
        lay(s,u,0,v,B,ADORN|{"white_carpet"})
        lay(s,u,-1,v,O)
    for j in range(6):
        s.put(24+j,3,-9,beam())
    lay(s,21,2,-12,PINE)
    plaque(s,20,2,-12,"/武魂觉醒","west")
    s.goal(6,3)
