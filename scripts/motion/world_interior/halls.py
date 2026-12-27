"""Interiors tied to individual rooms, not terrain-independent templates."""
import math
from studio import *


def pope(s):
    # The six-by-six elevated seat had no plinth. Add four steps, leaving the side aisles free.
    for x in range(-3,3):
        for z in range(-57,-51):
            for j,kind in enumerate((M,Q,G)):
                s.put(x,j,z,kind,SOFT|{"red_carpet"})
        for step in range(4):
            z = -48-step
            for y in range(step+1):
                s.put(x,y,z,stair("quartz","north") if y==step else Q,SOFT|{"red_carpet"})
    s.repairs.append(("supported throne",-3,-57,2,-52))
    # Paired gilded feathers flank the original white stone seat, ribbed vaults over the nave.
    for side in S:
        for i,h in enumerate([6,9,11,12,14,15,14,13]):
            x = (-1 if side<0 else 0)+side*(3+i)
            z = -56-i//3
            for j in range(h):
                b = G if j==h-1 or j==3+i else L if j==h-2 else Q if j>3 else D
                s.put(x,j,z,b)
        for z in (-54,-48,-42,-36,-29,-23,-17):
            for dx in (-1,0,1):
                x = (-16 if side<0 else 15)+dx
                for y in (1,6,12,13):
                    s.put(x,y,z+2,G if dx or y!=6 else L)
        for z in (-49,-43,-37,-31,-25,-19,-13):
            # Open-ended pews face the dais. A central processional lane eleven blocks across.
            for d in range(7,13):
                s.stack(side*d,z,stair("dark_oak","south"))
                if d in (7,12):
                    s.stack(side*d,z+1,D,slab("quartz"))
            s.stack(6*side,z,M,O,slab("quartz"))
        # Refit the old continuous timber bleachers as six glass-fronted reliquaries.
        for x in range(17,25):
            for z in range(-48,-14):
                s.put(x*side,0,z,"air",{"spruce_stairs","spruce_slab"})
        for i,z in enumerate((-51,-45,-39,-33,-27,-21)):
            x = 21*side
            for dz in (-1,0,1):
                s.stack(x,z+dz,D,G if not dz else M)
            s.stack(20*side,z,M,G,[A,"emerald_block","lapis_block",P,"red_stained_glass",O][i], "yellow_stained_glass")
            for dz in (-2,2):
                s.stack(x,z+dz,D,Q,Q,Q,L,Q,G)
            for dz in range(-1,2):
                s.put(x,6,z+dz,G if dz else L)
                for h in range(2,6):
                    s.put(x,h,z+dz,["purple","lime","blue","white","red","orange"][i]+"_stained_glass")
        s.aisle(19*side,-56,-16,2,D,G)
    for i,z in enumerate((-43,-31,-19,-7)):
        s.rosette(0,z,5,G,D,L,petals=6)
    s.aisle(0,-51,-5,5,G,L)
    s.goal(0,-46)
    s.goal(-1,-52,4)
    s.goal(-19,-36)
    s.goal(19,-36)


def palace(s):
    # Two side courts: state archive with reading tables, council chamber with a map table.
    for side in S:
        for z in (-21,-15,-9,-3):
            for i in range(9,16):
                s.stack(side*i,z,stair("dark_oak","south"))
            for i in (8,16):
                s.stack(side*i,z,W,G,O)
        for z in (-26,-18,-10,-2):
            s.stack(20*side,z,M,R,R,R,R,G,O,R)
            for j in range(-2,3):
                s.put(20*side,7,z+j,G if j else O)
        for z in range(-28,1):
            s.floor(18*side,z,G if z%5 else O)
            s.floor(21*side,z,"red_terracotta")
            if z%8 not in (0,1):
                s.stack(-32 if side<0 else 30,z,W,BOOK,BOOK,BOOK,slab("dark_oak"))
        for z in (-23,-15,-7):
            for u in (-2,2):
                s.stack(side*23,z+u,G,W,LAMP)
            if side<0:
                s.desk(-26,z,2,BOOK,"spruce")
            else:
                s.desk(26,z,2,MAP,"dark_oak")
        for i in range(6):
            x = (8+i)*side
            s.stack(x,-29,R,R,G,R,G,y=1 if i>=3 else 2)
    for x in range(-4,5):
        s.put(x,0,-23,stair("quartz","north"),{"blockus:marble_bricks"})
        s.put(x,1,-26,stair("quartz","north"),{"blockus:marble_tiles"})
    s.aisle(0,-22,-4,6,G,O)
    s.goal(0,-21)
    s.goal(-24,-13)
    s.goal(24,-13)


def xingluo(s):
    for x in (-5,-4,3,4):
        for z in (-25,-24,-23):
            s.put(x,0,z,B)
    for x in range(-3,3):
        for z in (-3,-2,-1):
            s.put(x,-1,z,"polished_blackstone" if x in (-3,2) else D,{"water"})
        # Replace the suspended beam in the throne approach with a continuous staircase.
        for z in range(-25,-20):
            for y in (0,1):
                s.put(x,y,z,"air",{"blockus:marble","sea_lantern"})
        for z,y in ((-27,0),(-28,1)):
            s.put(x,y,z,stair("quartz","north"),{"blockus:marble_bricks","blockus:marble_tiles"})
    for side in S:
        for z in (-22,-17,-12,-7):
            for i in range(10,17):
                s.stack(side*i,z,stair("polished_blackstone","south"))
            s.stack(side*9,z,G,B,P,slab("polished_blackstone"))
        for i in range(5):
            s.stack(side*(9+i),-37,B,*([G if i%2 else Q]*(i+1)),P,y=2)
    s.aisle(0,-21,-5,6,"purple_concrete",P)
    s.goal(0,-16)
    s.goal(0,-34,2)


def tower(s):
    # Restore the seven-colour glass inlay at the actual floor height.
    shades = ["red","orange","yellow","lime","cyan","blue","purple"]
    for x in range(-2,2):
        for z in range(-59,-41):
            s.put(x,-1,z,shades[((z+59)*7)//18]+"_concrete",{"white_carpet"})
    for i,(x,z) in enumerate([(-7,-45),(-8,-49),(-7,-54),(0,-57),(6,-54),(7,-49),(6,-45)]):
        for dx in (-1,1):
            s.stack(x+dx,z,Q,slab("quartz"))
        s.stack(x,z,M,G,L,shades[i]+"_stained_glass",slab("quartz"))
    for x in (-1,0):
        s.stack(x,-48,Q)
    for side in S:
        for z in range(-36,-8):
            for j in (2,3):
                s.floor(side*j,z,shades[(z+36)//4]+"_concrete" if j==2 else M)
        for z in range(-34,-11,4):
            s.stack(side*6,z,Q,L,shades[(z+34)//4]+"_stained_glass",slab("quartz"))
    s.goal(0,-44)


def forge(s):
    y = -2
    # Hammer above the elders' bench. The extended iron cheeks anchor the grip.
    s.wall_art(14,-78,1,[
        "  iiiiiii  "," ibbbgbbbi "," ibbgggbbi "," ibbbgbbbi ","  iiiiiii  ",
        "    ggg    ","     w     ","     w     ","     w     ","     w     "],
        {"g":O,"w":T,"b":B,"i":I})
    for side in S:
        for z in (-73,-69,-65):
            x = 14+side*9
            s.stack(x,z,B,I,B,O,"waxed_cut_copper_slab[type=bottom,waterlogged=false]",y=y)
            for j in (5,6,7):
                s.stack(14+side*j,z,stair("polished_blackstone","south"),y=y)
        for z in (-53,-47):
            x = 14+side*14
            for i in range(-3,4):
                s.stack(x+i,z,B,SMITH if i%3 else ANVIL,y=y)
            for j in (-4,4):
                s.stack(x+j,z,B,B,O,B,slab("polished_blackstone"),y=y)
    s.aisle(14,-59,-30,5,I,O,y)
    s.rosette(14,-49,8,B,I,O,y,8)
    s.goal(14,-71,y)


def shrek(s):
    s.open_tower(-1,-39,-30,2)
    # Seven student stations, an instructor's desk, a chalkboard and library.
    for x in (-9,-6,-3,0,3,6,9):
        s.stack(x,-44,F)
        s.stack(x,-43,stair("spruce","south"))
        s.floor(x,-42,"green_wool")
    for x in range(-5,6):
        s.stack(x,-50,W,*([T if abs(x)==5 else "green_terracotta"]*2),W)
        s.stack(x,-48,BOOK if x in (-5,5) else MAP if not x else slab("dark_oak","top"))
    for x in (-12,-11,-10,-9,9,10,11,12):
        s.stack(x,-50,W,BOOK,BOOK,slab("spruce"))
    for x in (-4,3):
        s.stack(x,-31,M,Q,L,slab("quartz"))
    for side in S:
        for z in (-43,-21):
            for x in range(4,36):
                if s.original(side*x,-1,z)=="grass_block":
                    s.floor(side*x,z,"coarse_dirt" if x%4 else "dirt_path")
    # Standing targets along the running track, with a timber rack of spare bows.
    for x in (20,25,30,35):
        s.stack(x,30,T,"target[power=0]",slab("spruce"))
        for dz in (-1,1):
            s.stack(x,30+dz,"hay_block[axis=y]")
    for x in range(19,27):
        s.stack(x,10,"fletching_table" if x%3==0 else F)
    s.goal(-1,-40)
    s.goal(5,-46)


def college(s):
    s.open_tower(-1,-51,-34,3)
    for side in S:
        for i in range(4,12):
            for j in range(-48,-43):
                for y in range(4):
                    s.put(-1+side*i,y,j,"air",{"blockus:marble_bricks","wall_torch"})
            s.floor(-1+side*i,-46,D)
        for z in (-50,-43):
            s.desk(-1+16*side,z,4,BOOK,"spruce")
        for x in range(12,22):
            s.stack(-1+x*side,-54,D,BOOK,BOOK,BOOK,slab("spruce"))
    s.aisle(0,-32,-6,4,D,L)
    s.goal(-17,-46)
    s.goal(15,-46)


def auction(s):
    for x in (-9,-5,4,8):
        s.stack(x,-8,G,L,"purple_stained_glass",slab("quartz"),y=1)
    for x in range(-10,10):
        h = 6 if x%5==0 else 4
        s.stack(x,-10,*([G if x%5==0 else "purple_wool"]*h),P,y=1)
    for z in (-6,2,7):
        for x in (-12,10):
            s.stack(x,z,W,G,O)
    s.aisle(-1,-5,9,2,"purple_wool",G)
    s.goal(0,-6)


def yue(s):
    # Seven-string recital stage, tea service and practice floor.
    for i in range(-5,6):
        s.stack(i,-9,W,*([T if abs(i)==5 else "pink_stained_glass"]*4),W)
    for i in range(7):
        s.stack(i-5,-6,NOTE,y=1)
    for z in (-5,1,6):
        for side in S:
            x = side*8
            s.stack(x,z,BOOK,LAMP)
            for j in (-1,1):
                s.stack(x,z+j,stair("birch","north" if j<0 else "south"))
    s.rosette(0,1,5,"pink_terracotta",W,P,petals=5)
    s.goal(-3,-3)


def tang(s):
    for i in range(-7,6):
        s.stack(i,-9,W,BOOK if i%3 else C,BOOK,BOOK,slab("dark_oak"))
        if i%2:
            s.stack(i,7,W,G,"target[power=0]",slab("dark_oak"))
    for z in (-5,0,5):
        s.stack(-7,z,SMITH,ANVIL)
        s.stack(-6,z,CRAFT)
        s.stack(-5,z,MAP)
    for i in range(-6,6):
        s.stack(i,-8,W if i%3 else SMITH,y=-7)
    for z in (-6,-3,3,6):
        s.stack(-8,z,B,C,O,y=-7)
    s.goal(-4,3)


def guild(s,cx,z0,z1,width,colors):
    casing,trim,gem = colors
    for side in S:
        for i,z in enumerate(range(z0,z1,5)):
            x = cx+side*width
            s.stack(x,z,casing,trim,casing,casing,gem,slab("quartz"))
            for j in range(3,width-1):
                s.stack(cx+side*j,z,stair("polished_blackstone" if casing==B else "quartz","south"))
            for j in (-1,1):
                s.stack(x,z+j,casing,slab("quartz"))
    s.aisle(cx,z0,z1,3,trim,gem)
    s.goal(cx,z0+1)


def rose(s):
    # Two galleries of guest rooms and a rose-red reception desk.
    for x in range(27,36):
        s.stack(x,-41,BOOK if x in (27,35) else "red_wool",y=1)
        s.stack(x,-43,W,*([R if abs(x-31)<4 else T]*2),O)
    for x in (25,36):
        for z in (-39,-29):
            s.stack(x,z,W,LAMP)
    s.aisle(31,-39,-24,3,G,O)
    s.goal(31,-35)


def crests(s):
    if s.key=="wuhun_city":
        # Processional emblems between the fountain and the great stair.
        for side in S:
            for z in (-32,-23,10,23,33):
                s.stack(side*14,z,M,Q,G,L,slab("quartz"))
            for x in range(9,17):
                s.stack(side*x,29,stair("quartz","south"))
            s.rosette(10*side,-10,5,D,G,L)
        s.aisle(0,-47,-18,7,D,G)
        s.goal(8,-22)
    elif s.key=="gengxin":
        for x in (-25,-9):
            for z in (32,41):
                for i,k in enumerate((B,SMITH,B,SMITH,B)):
                    s.stack(x+i-2,z,k,ANVIL if i%2 else slab("polished_blackstone"))
                for j in (-3,3):
                    s.stack(x+j,z,B,I,O,B,C)
        s.aisle(-17,28,44,2,C,O)
        s.goal(-17,34)
    elif s.key=="shalu_town":
        for z in (-31,-24,-17):
            for x in (12,14):
                s.stack(x,z,B,R,O,B,slab("polished_blackstone"))
        for x in range(-7,13):
            s.stack(x,-35,B,R,BOOK,R,O if x%4==0 else B)
        s.aisle(0,-25,-9,3,R,O)
        s.goal(-6,-25)


HALLS = dict(jiaohuang=pope, tiandou_palace=palace,
             xingluo_palace=xingluo, qibao=tower, haotian=forge, spawn=shrek,
             tiandou_college=college, tiandou_auction=auction, yuexuan=yue,
             tangmen=tang, suotuo=rose, wuhun_city=crests, gengxin=crests, shalu_town=crests,
             landian=lambda s:guild(s,-1,-23,-11,9,(D,"lapis_block",L)),
             xiangjia=lambda s:guild(s,-1,-15,-6,8,(B,I,O)),
             wuhun_shengdian=lambda s:guild(s,-3,-12,10,9,(Q,G,L)))
