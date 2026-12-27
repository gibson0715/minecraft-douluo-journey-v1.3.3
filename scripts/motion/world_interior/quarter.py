"""The commercial districts. Project shopfronts only into measured empty exterior space."""
from form import *

THEMES={
 "scribes":("blue_wool",D,W,M),
 "carpenters":("orange_wool",W,F,T),
 "smiths":("red_wool",DARK,B,C),
 "weavers":("pink_wool","red_nether_bricks",F,"pink_terracotta"),
 "gardens":("green_wool",JADE,T,MOSS),
 "herbalists":("lime_wool",MOSS,F,D),
 "pilgrims":("light_blue_wool",D,Q,M),
 "musicians":("purple_wool","pink_terracotta",W,M),
 "sailors":("cyan_wool",JADE,W,Q),
 "trappers":("gray_wool",W,"cobblestone",T),
 "jewelers":("yellow_wool",D,M,C),
 "inn":("brown_wool",W,T,STONE)
}
ROOF={"dark_oak_stairs","spruce_stairs","oak_stairs","dark_oak_planks","spruce_planks","oak_planks",
      "spruce_slab","dark_oak_slab","oak_slab","deepslate_tile_stairs","deepslate_tiles",
      "prismarine_stairs","prismarine_bricks","dark_prismarine_stairs","dark_prismarine",
      "red_sandstone_stairs","cut_red_sandstone","sandstone_stairs","cut_sandstone",
      "polished_blackstone_brick_stairs","polished_blackstone_bricks","stone_brick_stairs","stone_bricks"}
FACADE=ADORN|{"sandstone","smooth_sandstone","red_sandstone","cut_red_sandstone",
              "cut_sandstone","brick_block","bricks"}


def ridge(s,y,x,z,depth=18):
    for h in range(y+depth,y+3,-1):
        if (b:=s.original(x,h,z)) not in SOFT:
            return h if b in ROOF else None
    return None


def chimney(s,x,y,z,roof,base):
    for u in (0,1):
        for v in (0,1):
            h=ridge(s,y,x+u,z+v)
            if h is None or not 5<=h-y<=16:
                return
    peak=ridge(s,y,x,z)+5
    for u in (0,1):
        for v in (0,1):
            h=ridge(s,y,x+u,z+v)
            for j in range(h,peak+1):
                mat=B if j==peak else C if j==peak-1 else base if j%3 else DARK
                s.put(x+u,j,z+v,mat,SOFT|ROOF)
            s.put(x+u,peak+1,z+v,slab("deepslate_tile"))
    s.put(x,peak-2,z-1,roof)


def dormer(s,x,y,z,roof,base,inlay,side):
    # A 5 by 4 dormer seated on both near and far roof slopes. Leave stairs and chimneys alone.
    heights={}
    for i in range(-2,3):
        for v in range(4):
            u,w=x+i,z-v*side
            h=ridge(s,y,u,w)
            if h is None or h-y<5 or h-y>14 or s.get(u,h,w) not in ROOF:
                return
            heights[i,v]=h
    low=heights[0,0]
    if max(heights.values())-min(heights.values())>4 or heights[0,3]<low:
        return
    if any(s.get(x+i,j,z-v*side) not in SOFT for (i,v),h in heights.items() for j in range(h+1,low+6)):
        return
    for (i,v),h in heights.items():
        u,w=x+i,z-v*side
        top=max(h,low+5-abs(i))
        for j in range(h,top+1):
            m=roof if j==top else base if abs(i)==2 or v==3 else inlay
            if not v and j in (low+1,low+2) and abs(i)<2:
                m=O if i==0 else WAVE
            s.put(u,j,w,m,SOFT|ROOF)
        if not i:
            s.put(u,top+1,w,slab("dark_oak"))
        if not v:
            s.put(u,top,w+side,slab("dark_oak"))


def shop(s,trade,y,x0,z0,x1,z1):
    if max(abs(v) for v in (x0,z0,x1,z1))>75:
        return
    cloth,roof,body,trim=THEMES[trade]
    cx,cz=(x0+x1)//2,(z0+z1)//2
    seed=abs(cx*31+cz*43)
    if trade in ("smiths","carpenters","inn") or seed%3==0:
        chimney(s,x0+1,y,cz-1,roof,body)
    if seed%3 or trade in ("weavers","gardens","scribes"):
        dormer(s,cx,y,z1-1,roof,body,trim,1)
    if seed%3!=1:
        dormer(s,cx+1,y,z0+1,roof,body,trim,-1)
    # Identify flat wall bays, never the door. Hip roofs may start outside the ground footprint.
    for q in S:
        z=z0-1 if q<0 else z1+1
        if q*(cz+1)>0 and seed%3:
            continue
        for x in (x0,x1):
            w=z+q
            if not tile(s.get(x,y-1,w)) or s.original(x,y-1,w).endswith("_planks"):
                continue
            if any(s.get(x,y+j,z) in SOFT for j in (0,1,2)) or any(s.get(x,y+j,w+i*q) not in SOFT for j in range(4) for i in range(3)):
                continue
            column(s,x,w,y,4,(trim,LOG,body,LOG))
            s.put(x,y+4,w,slab("dark_oak"))
        for x in range(x0,x1+1):
            w=z+q
            old=s.get(x,y+1,z)
            if old not in FACADE or old in SOFT or walk(old):
                continue
            if s.get(x,y,z) in SOFT or s.get(x,y+3,z) in SOFT:
                continue
            if (x-x0)%3==0:
                s.put(x,y+3,z,body,FACADE)
            if s.get(x,y+3,w) in SOFT:
                s.put(x,y+3,w,cloth if (x-x0)%3 else "white_wool")
                s.put(x,y+3,w+q,slab("spruce"))
            if "glass" in old and s.get(x,y-1,w) not in SOFT and all(s.get(x,y+1,w+i*q) in SOFT for i in range(3)):
                s.stack(x,w,slab("dark_oak","top"),AZ,y=y)


    # Alternate dados, shutters and framed clerestories on the narrow sides.
    for q in S:
        x=x1+1 if q>0 else x0-1
        for i in range(z0,z1+1):
            for j in (0,3,4):
                old=s.get(x,y+j,i)
                if old in FACADE and old not in SOFT and "glass" not in old and not walk(old):
                    b=body if j==0 else trim if (i-z0)%4==0 else roof
                    s.put(x,y+j,i,b,{old})
            if s.get(x,y+1,i) in SOFT or s.get(x,y+2,i) in SOFT:
                continue
            if "glass" in s.get(x,y+1,i):
                s.put(x+q,y+2,i,inverse("dark_oak","west" if q>0 else "east"))
            elif (i-z0)%4==2:
                s.put(x+q,y+2,i,O)


def decorate(s):
    for args in s.shops:
        shop(s,*args)
