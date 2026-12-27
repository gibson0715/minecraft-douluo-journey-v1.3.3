"""Second pass. Oriented block details and curves for the specific surveyed facades."""
from math import sin, cos, tau, hypot, sqrt, atan2, ceil
from studio import *

QP = "quartz_pillar[axis=y]"
STONE = "polished_andesite"
JADE = "waxed_oxidized_cut_copper"
BLACK = "polished_blackstone"
BLUE = "blue_stained_glass"
SUN = "yellow_stained_glass"
AMBER = "orange_stained_glass"
WAVE = "light_blue_stained_glass"
DARK = "deepslate_tiles"
LOG = "dark_oak_log[axis=y]"
MOSS = "moss_block"
BARK = "oak_log[axis=y]"
PINE = "spruce_log[axis=y]"
OAK = "oak_planks"
CHAIN = "chain[axis=y,waterlogged=false]"
HANG = "lantern[hanging=true,waterlogged=false]"
SOUL = "soul_lantern[hanging=true,waterlogged=false]"
ADORN = SOFT|{"wall_torch","torch","lantern","chain","light_blue_stained_glass",
              "yellow_stained_glass","quartz_slab","quartz_pillar","gold_block","blockus:chiseled_marble",
              "blockus:marble","blockus:marble_tiles","blockus:marble_bricks","blockus:limestone_tiles",
              "blockus:limestone","sea_lantern","prismarine_bricks","iron_block","polished_blackstone",
              "blockus:stone_tiles","quartz_block","chipped:layed_stone_bricks","deepslate_tiles",
              "blockus:herringbone_deepslate_bricks","blackstone","polished_blackstone_bricks",
              "stone_bricks","polished_deepslate","cobblestone","glowstone","shroomlight","white_wool",
              "blockus:beveled_glass","red_concrete","red_terracotta","yellow_terracotta","terracotta",
              "red_carpet","blue_carpet","yellow_carpet","white_carpet","grass_block","coarse_dirt",
              "dirt_path","quartz_stairs","chiseled_quartz_block","smooth_quartz","prismarine_stairs",
              "waxed_oxidized_copper","spruce_log","oak_log","dark_oak_log","stripped_oak_log",
              "stripped_spruce_log","stripped_dark_oak_log","smooth_sandstone","oak_planks",
              "spruce_planks","dark_oak_planks","deepslate_tile_stairs","deepslate_tile_slab",
              "dark_oak_stairs","spruce_stairs","oak_stairs","dark_oak_slab","spruce_slab","oak_slab"}


def inverse(kind,face):
    return stair(kind,face).replace("half=bottom","half=top")


def fence(kind="spruce",ends=""):
    joins = ",".join(f"{face}={str(face[0] in ends).lower()}" for face in ("north","east","south","west"))
    return f"{kind}_fence[{joins},waterlogged=false]"


def beam(kind="spruce",axis="x"):
    return f"{kind}_log[axis={axis}]"


def lay(s,x,y,z,b,allow=ADORN):
    # Change a surveyed architectural surface or an earlier stroke by this same landmark.
    # Do not overwrite a different site's contribution in overlapping surveys.
    if (x,y,z) in s.keep:
        return False
    pt = s.absolute(x,y,z)
    if pt in s.changes:
        old,cur,owner = s.changes[pt]
        if owner!=s.key or cur==b or allow==SOFT and cur!="air":
            return False
        s.changes[pt] = old,b,owner
        return True
    return s.put(x,y,z,b,allow)


def column(s,x,z,y,h,b,paint=False):
    for i in range(h):
        mat = b[i%len(b)] if isinstance(b,(list,tuple)) else b
        if paint:
            lay(s,x,y+i,z,mat)
        else:
            s.put(x,y+i,z,mat)


def line(s,a,b,m,paint=False):
    # Voxel traversal with one-axis steps, including orthogonal ties for face contact.
    x,y,z = a
    p = [x,y,z]
    steps = sorted(((j+.5)/abs(v-u),i,1 if v>u else -1)
                   for i,(u,v) in enumerate(zip(a,b)) for j in range(abs(v-u)))
    func = lay if paint else Site.put
    func(s,*p,m)
    for _,i,d in steps:
        p[i]+=d
        func(s,*p,m)


def path(s,pts,b,paint=False):
    for a,c in zip(pts,pts[1:]):
        line(s,a,c,b,paint)


def lamp(s,x,y,z,n=2,light=HANG):
    if s.get(x,y+1,z) in SOFT or any(s.get(x,h,z) not in SOFT for h in range(y-n,y+1)):
        return
    column(s,x,z,y-n+1,n,CHAIN)
    s.put(x,y-n,z,light)


def ring(s,x,y,z,r,b,vertical=False,paint=False,scale=1):
    pts = []
    for i in range(8*r+1):
        a=i*tau/(8*r)
        u,v=round(r*cos(a)),round(r*scale*sin(a))
        pts.append((x+u,y+v,z) if vertical else (x+u,y,z+v))
    path(s,pts,b,paint)


def vault(s,x,z,r,spring,rise,edge,band,swap=False,paint=False):
    # Intrados plus linked backing. Change axis for a side gallery.
    def at(u,v):
        return (x,v,z+u) if swap else (x+u,v,z)
    pts=[]
    for u in range(-r,r+1):
        v=spring+round(rise*sqrt(1-(u/r)**2))
        pts.append(at(u,v))
    for j in (2,1,0):
        path(s,[(a,b+j,c) for a,b,c in pts],band if j==1 else edge,paint)


def lancet(s,x,z,y,height,frame,inlay,light,swap=False):
    # Pierced window relief, 5 blocks across, with an inset pair of lights.
    for dx in range(-2,3):
        for j in range(height-abs(dx)):
            a,c = (x,z+dx) if swap else (x+dx,z)
            if j==0 or abs(dx)==2 or j==height-abs(dx)-1:
                b=frame
            elif dx==0 and j in (2,height-3):
                b=light
            else:
                b=inlay if dx else frame
            lay(s,a,y+j,c,b)


def stonepier(s,x,z,y,height,base,shaft,trim,light):
    for j in range(height):
        b=base if j<=1 or j>=height-2 else trim if j in (2,height-4) else light if j==height-3 else shaft
        lay(s,x,y+j,z,b)
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        for j in (0,1,height-2,height-1):
            lay(s,x+dx,y+j,z+dz,base if j in (0,height-1) else trim)


def crown(s,x,z,y,r,body,metal,gem):
    for j in range(r*3+1):
        rad=max(0,r-j//3)
        for u in range(-rad,rad+1):
            for v in range(-rad,rad+1):
                if u*u+v*v<=rad*rad+1:
                    lay(s,x+u,y+j,z+v,metal if j%3==0 else gem if not u or not v else body)
    column(s,x,z,y+r*3+1,3,(metal,gem,metal),True)


def chainwalk(s,x,z,w,y,axis):
    for j in range(-w,w+1):
        u,v=(x+j,z) if axis=="x" else (x,z+j)
        s.put(u,y,v,f"chain[axis={axis},waterlogged=false]")



def plaque(s,x,y,z,text,face="south",wood="oak"):
    lines=text.split("/")
    assert len(lines)<=4
    if s.put(x,y,z,f"{wood}_wall_sign[facing={face},waterlogged=false]"):
        world_io.SIGN_TEXT[s.absolute(x,y,z)[1:]]=lines+[""]*(4-len(lines))

def basin(s,x,y,z,r,base,edge,gem,jet,accent):
    # A raised pool with no block ticks. The fluted jet breaks into three smaller arcs.
    for u in range(-r,r+1):
        for v in range(-r,r+1):
            d=hypot(u,v)
            if d>r+.3:
                continue
            lay(s,x+u,y-1,z+v,base)
            lay(s,x+u,y,z+v,edge if d>r-.65 else gem if (u+v)%7==0 else "blue_ice")
            if d>r-.65 and (not u or not v):
                column(s,x+u,z+v,y+1,2,(gem,slab("quartz")))
    column(s,x,z,y,7,(edge,base,accent,edge,gem,jet,gem),True)
    for u,v in ((1,0),(0,1),(-1,0),(0,-1)):
        line(s,(x,y+3,z),(x+u,y+3,z+v),accent)
        path(s,[(x+u,y+4,z+v),(x+2*u,y+3,z+2*v),(x+3*u,y+1,z+3*v)],jet)
    ring(s,x,y+3,z,2,edge)


def clipped(s,x,y,z,h,leaf=AZ):
    column(s,x,z,y,h-2,PINE)
    for j in range(2,h+1):
        a=2 if 2<j<h-2 else 1
        for u in range(-a,a+1):
            for v in range(-a,a+1):
                if abs(u)+abs(v)<=a and j<h or not (u or v):
                    s.put(x+u,y+j,z+v,leaf)
