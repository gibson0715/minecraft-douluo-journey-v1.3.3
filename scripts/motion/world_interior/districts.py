"""Domestic interiors fitted to existing floor outlines. Outdoor sites use surveyed levels."""
from studio import *

# Occupation, traditional finish, headboard, two workstations and a shop sample.
TRADES = {
    "scribes": (W, BOOK, MAP, BOOK, LAMP),
    "carpenters": (F,T,CRAFT,"fletching_table",LAMP),
    "smiths": (B,I,SMITH,"polished_andesite",ANVIL),
    "weavers": ("birch_planks","red_wool","loom[facing=south]",CRAFT,"pink_wool"),
    "gardens": ("moss_block",T,"composter[level=2]",F,AZ),
    "herbalists": (W,BOOK,CRAFT,"moss_block",AZ),
    "pilgrims": (D,M,MAP,Q,L),
    "musicians": (W,"pink_terracotta",NOTE,NOTE,LAMP),
    "sailors": (D,"prismarine_bricks",MAP,"oak_planks",LAMP),
    "trappers": (B,T,"fletching_table",SMITH,LAMP),
    "jewelers": (Q,M,SMITH,G,A),
    "inn": (W,T,CRAFT,"smooth_stone",LAMP),
}
DISTRICTS = {
    "spawn":"scribes carpenters herbalists inn",
    "shenghun":"herbalists smiths carpenters gardens weavers",
    "nuoding":"scribes inn carpenters weavers",
    "suotuo":"inn jewelers musicians weavers",
    "xilu":"trappers scribes inn carpenters",
    "xingdou_town":"trappers herbalists inn",
    "tiandou":"jewelers scribes musicians weavers",
    "lanshi":"scribes herbalists gardens",
    "wuhun_shengdian":"pilgrims scribes",
    "tiandou_college":"scribes jewelers",
    "qibao":"jewelers musicians",
    "landian":"jewelers scribes",
    "hunt":"trappers",
    "jialing":"smiths trappers",
    "haoshan":"smiths carpenters",
    "xierweisi":"weavers musicians scribes",
    "balake":"gardens inn weavers",
    "longxing":"smiths scribes inn",
    "xingluo":"jewelers trappers weavers",
    "gengxin":"smiths smiths carpenters",
    "hanhai":"sailors inn weavers",
    "zizhen":"sailors musicians trappers",
    "wuhun_city":"pilgrims jewelers scribes",
    "shalu_town":"smiths inn trappers",
}


def furnish(s):
    choices = DISTRICTS.get(s.key,"").split()
    if not choices:
        return
    y = -1 if s.key in ("xingdou_town","xilu") else 0
    planks = np.array([v.endswith("_planks") for v in s.palette])[s.volume[15+y]]
    areas, _ = nd.label(planks)
    for n,(rows,cols) in enumerate(nd.find_objects(areas),1):
        x0,x1 = cols.start-80,cols.stop-81
        z0,z1 = rows.start-80,rows.stop-81
        if not (6<=x1-x0<=23 and 5<=z1-z0<=21 and max(abs(v) for v in (x0,x1,z0,z1))<79):
            continue
        mask = areas[rows,cols]==n
        if mask.mean()<.70 or (s.volume[y+19:y+24,rows,cols]!=0).any(axis=0).mean()<.65:
            continue
        if s.key=="lanshi" and z0<-18:
            continue
        # Fit one three-block work bay against an unbroken wall. Retain the original beds,
        # ladders, workbenches, chests, doorways and at least two blocks of clear approach.
        cx,cz = (x0+x1)//2,(z0+z1)//2
        trade = choices[(x0*7+z1*11+n)%len(choices)]
        a,b,work,sample,exhibit = TRADES[trade]
        candidates = []
        for d,e in ((0,1),(0,-1),(1,0),(-1,0)):
            for i in range((z0 if d else x0)+2,(z1 if d else x1)-1):
                x = x0 if d==1 else x1 if d==-1 else i
                z = z0 if e==1 else z1 if e==-1 else i
                def bay(u,v):
                    return x+u*e+v*d,z+u*d+v*e
                if not all(not walk(s.get(u,y+1,v)) for u,v in (bay(t,-1) for t in range(-2,3))):
                    continue
                if any(not walk(s.get(u,y+j,v)) or not s.get(u,y-1,v).endswith("_planks")
                       for u,v in (bay(t,k) for t in range(-1,2) for k in (0,1,2)) for j in (0,1)):
                    continue
                if not all(s.get(u,y+j,v) in SOFT and (u,y+j,v) not in s.keep for u,v in
                           (bay(t,0) for t in (-1,0,1)) for j in (0,1,2)):
                    continue
                candidates.append((abs(x-cx)+abs(z-cz),x,z,d,e))
        if candidates:
            _,x,z,d,e = min(candidates)
            s.stack(x-e,z-d,a,b,slab("dark_oak"),y=y)
            s.stack(x,z,work,y=y)
            s.stack(x+e,z+d,sample,exhibit,y=y)
            for t in range(-1,2):
                s.floor(x+t*e+d,z+t*d+e,a if t else O,y)
            s.rooms.append((trade,x+d,y,z+e))
            s.shops.append((trade,y,x0,z0,x1,z1))
        s.cleanup(x0,z0,x1,z1,y)


def village(s):
    # Tang family's hearth. The coal face is lit from inside without fire spread.
    for x in range(-15,-9):
        for z in (-7,-6):
            if z==-7:
                s.stack(x,z,B,"shroomlight" if x in (-13,-12) else B,B,B)
            else:
                s.stack(x,z,B,slab("polished_blackstone") if x in (-12,-13) else B)
    for x,kind in [(-14,SMITH),(-13,ANVIL),(-12,CRAFT)]:
        s.stack(x,-4,kind)
    for x in range(-16,-5):
        for z in range(-3,2):
            s.floor(x,z,"polished_andesite" if z in (-3,1) else "spruce_planks")
    # Six stones and the blue crystal in the eastern awakening room.
    for x,z in ((23,-12),(25,-13),(29,-13),(31,-12),(30,-7),(24,-7)):
        s.stack(x,z,B,L,slab("polished_blackstone"))
    s.stack(30,-10,M,L,"light_blue_stained_glass")
    s.rosette(27,-10,3,D,"lapis_block",L)
    # Village lanes and the smith's coal/wood stores.
    for x in range(-22,23):
        for z in (7,8):
            s.floor(x,z,"coarse_dirt" if (x+z)%3 else "dirt_path")
    for x in (-24,-13,13,21):
        for z in (6,-5):
            s.stack(x,z,"cobblestone",T,LAMP)
    for x in (-17,-16,-15):
        for z in (4,5):
            s.stack(x,z,"stripped_oak_log[axis=z]",*(["stripped_oak_log[axis=z]"] if x!=-15 else []))
    s.goal(-10,-2)
    s.goal(27,-10)


def school(s):
    for x in (-5,5):
        for z in (-13,-10):
            s.desk(x,z,2,BOOK,"spruce")
    for x in range(-6,7):
        s.stack(x,-17,W,"green_terracotta" if abs(x)<6 else T,"green_terracotta",W)
    s.desk(0,-15,2,MAP,"dark_oak")
    s.goal(0,-12)


def lodge(s,x,z,y,material,post,lamp,work,roof):
    # Open-front weather shelter on an individually measured, continuous 11 x 9 pad.
    for i in range(-5,6):
        for j in range(-4,5):
            u,v = x+i,z+j
            assert tile(s.original(u,y-1,v)) and all(s.original(u,y+l,v) in SOFT|{"snow"} for l in range(8))
            s.floor(u,v,material if abs(i)<4 and abs(j)<3 else post,y)
            if abs(i)<=4 and abs(j)<=3:
                if abs(i)==4 and j in (-3,0,3):
                    s.stack(u,v,*([post]*5),y=y)
                elif j==-3 or (abs(i)==4 and j<0):
                    s.stack(u,v,material,material,"light_blue_stained_glass",material,post,y=y)
                elif abs(i)==4:
                    s.stack(u,v,material,y=y)
                    s.put(u,y+4,v,post)
                elif j==3:
                    s.put(u,y+4,v,post)
            level = 5+(4-abs(j))//2
            s.put(u,y+level,v,roof)
            if abs(j) in (2,0):
                s.put(u,y+level-1,v,material)
    for i in (-3,3):
        for j in (-1,0,1):
            s.stack(x+i,z+j,work if j==0 else material,*([LAMP] if j==-1 else []),y=y)
    for i in range(-2,3):
        s.stack(x+i,z-2,work if i==0 else material,*([BOOK] if abs(i)==2 else []),y=y)
    for i in (-3,3):
        s.put(x+i,y+3,z+3,lamp)
    s.goal(x,z,y)


def polar(s):
    for x in range(-5,6):
        for z in range(-4,5):
            r = x*x+z*z
            if r>25:
                continue
            for j in range(6):
                if r<=25-j*j and (r>13-j*j or j==5) and not (abs(x)<=1 and z>0 and j<3):
                    s.put(x,j-1,z-12,"blue_ice" if j==2 or (j==4 and r<7) else "snow_block",SOFT|{"snow"})
            s.floor(x,z-12,"packed_ice",-1)
    for x in (-2,2):
        s.stack(x,-13,W,O,y=-1)
        s.stack(x,-12,CRAFT if x==2 else MAP,y=-1)
    s.goal(0,-12,-1)


def docks(s):
    # The quay projects out over the actual water; every third bay has a pile sunk into sand.
    for x in range(-23,0):
        for z in range(-1,4):
            s.put(x,-1,z,F if abs(z-1)<2 else W,{"water"})
            if x%5==0 and abs(z-1)==2:
                for y in range(-2,-16,-1):
                    if not s.put(x,y,z,T,{"water"}):
                        break
                s.stack(x,z,T,LAMP)
    lodge(s,14,0,3,F,T,L,MAP,D)


def island(s):
    # Stairway from the upper seahorse ledge down to the existing causeway.
    for x in range(-2,2):
        for j in range(7):
            z = -2-j
            for y in range(-8,-j):
                s.put(x,y,z,stair("prismarine_brick","south") if y==-1-j else D)
        for j in range(9,17):
            s.floor(x,-j,L if j%4==0 else D,-7)
    s.goal(0,-12,-7)


def slaughter(s):
    if s.key=="bazaar":
        goods = [BOOK,MAP,SMITH,"fletching_table",CRAFT,NOTE]
        for i,(x,z) in enumerate([(-27,0),(27,0),(-17,-32),(17,-32),(-17,14),(17,14),(0,-37)]):
            for t in range(-3,4):
                s.stack(x+t,z,goods[i%len(goods)] if not t else O if abs(t)==3 else slab("dark_oak"),y=2)
            for dx in (-5,5):
                s.stack(x+dx,z+2,B,R,O)
        s.goal(-21,2)
    elif s.key=="shalu_city":
        for i in S:
            for z in (7,14,21,28):
                for t in range(7,13):
                    s.stack(i*t,z,stair("polished_blackstone","north"))
                s.stack(i*6,z,B,R,O,slab("polished_blackstone"))
        s.aisle(0,4,34,4,R,O)
        s.goal(0,18)
    elif s.key=="pit":
        # Keep combat lanes clear, embed an eight-point compass inside the stands.
        for r in (16,29,33):
            s.rosette(0,-36,r,R,"gilded_blackstone","shroomlight",petals=8)
        s.aisle(0,-16,10,4,"gilded_blackstone",O)
        s.goal(0,-23)
    elif s.key=="throne":
        for side in S:
            for x in (-9,-17,-25):
                z = side*10
                s.stack(x,z,B,R,B,"shroomlight",B)
                for j in (-1,1):
                    s.stack(x+j,z,B,R,slab("polished_blackstone"))
        for x in range(-27,-4):
            for j in (-4,4):
                s.floor(x,j,R if x%4 else "shroomlight")
        s.goal(-18,0)


ENTRYWAYS = {
    "xilu":[(57,25,1,0,-1),(58,40,1,0,-1),(59,40,1,0,-1)],
    "tiandou":[(65,-62,0,1,0),(-43,52,1,0,0)],
    "balake":[(29,-61,0,1,0),(29,-62,0,1,0),(48,-64,0,1,0),(56,52,1,0,0)],
    "longxing":[(-62,35,1,0,0)],
    "xingluo":[(67,-33,1,0,0)]
}


def outside(s):
    k = s.key
    if k=="shenghun":
        village(s)
    elif k=="lanshi":
        school(s)
    elif k=="hunt_soul":
        lodge(s,9,12,0,F,T,O,"fletching_table",W)
    elif k=="jibei":
        polar(s)
    elif k=="luori":
        lodge(s,16,-24,0,Q,D,L,"cartography_table","waxed_oxidized_cut_copper")
    elif k=="haiji":
        docks(s)
    elif k=="haima":
        island(s)
    elif k=="xingdou_lake":
        for z in range(-8,9):
            for x in range(-6,7):
                for y in (0,-1,1,2):
                    if s.original(x,y-1,z)=="grass_block" and s.original(x,y,z)=="air":
                        if 23<=x*x+z*z<=34:
                            s.floor(x,z,"moss_block" if z%3 else V,y)
                            if x%4==0:
                                s.stack(x,z,AZ,y=y)
    elif k=="xingdou_town":
        for x in range(-22,30):
            for z in range(-6,7):
                if s.original(x,-2,z) in {"dirt_path","coarse_dirt"}:
                    # The survey has wheat growing on roads. Retain all farmland.
                    if (x,-1,z) in s.keep and s.original(x,-1,z)=="wheat":
                        continue
                    s.put(x,-1,z,"air",{"wheat"})
    elif k in {"shalu_city","pit","bazaar","throne"}:
        slaughter(s)
    elif k=="tiandou_arena":
        for side in S:
            for z in (-45,-39,-33):
                for x in range(8,15):
                    s.stack(x*side,z,stair("sandstone","south"))
                s.stack(7*side,z,M,G,O)
        s.aisle(0,-49,-8,4,"red_terracotta",G)
        s.goal(0,-54)
    elif k=="jialing":
        for side in S:
            for i in range(3):
                x = side*(20+i)
                for z in range(-9,-4):
                    s.stack(x,z,"hay_block[axis=y]",*(["hay_block[axis=y]"] if i==1 else []))
    elif k=="hunt":
        for x in (-8,-4,4,8):
            s.stack(x,16,T,"target[power=0]",slab("spruce"))
            s.stack(x,-11,MAP,"target[power=0]")
    elif k=="haoshan":
        for x in (-9,-8,-7,8,9,10):
            s.stack(x,6,B,ANVIL if abs(x)%3==0 else SMITH)
    elif k=="shrek_old":
        # Same campus as spawn. Reserve the spawn courtyard for all twelve scripted positions.
        for x in (-28,-22,-16):
            for z in (17,22):
                s.desk(x,z,2,BOOK,"spruce")
    for x,z,dx,dz,y in ENTRYWAYS.get(k,()):
        for i in (-1,0,1):
            u,v=x+dz*i,z+dx*i
            for j in (0,1,2):
                s.put(u,y+j,v,"air",{"blockus:marble_tiles","blockus:beveled_glass","blockus:limestone",
                                      "cobblestone","stone_bricks","red_sandstone","sandstone","smooth_sandstone"})
            s.put(u,y+3,v,T if i else O,{"blockus:limestone","cobblestone","blockus:beveled_glass","sandstone","red_sandstone"})
        s.repairs.append(("entry",x,y,z))
    if k in DISTRICTS:
        furnish(s)
