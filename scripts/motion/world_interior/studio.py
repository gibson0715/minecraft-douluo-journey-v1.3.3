"""Coordinates relative to the published landmark. Y is the standing height."""
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from towns import SITES, protected
import world_io

Q = "smooth_quartz"
M = "chiseled_quartz_block"
G = "gold_block"
L = "sea_lantern"
D = "dark_prismarine"
B = "polished_blackstone_bricks"
R = "red_nether_bricks"
C = "waxed_cut_copper"
A = "amethyst_block"
W = "dark_oak_planks"
F = "spruce_planks"
T = "stripped_spruce_log[axis=y]"
I = "iron_block"
O = "ochre_froglight[axis=y]"
P = "pearlescent_froglight[axis=y]"
V = "verdant_froglight[axis=y]"
BOOK = "bookshelf"
LAMP = "lantern[hanging=false,waterlogged=false]"
ANVIL = "anvil[facing=east]"
SMITH = "smithing_table"
MAP = "cartography_table"
CRAFT = "crafting_table"
NOTE = "note_block[instrument=harp,note=9,powered=false]"
AZ = "flowering_azalea_leaves[distance=7,persistent=true,waterlogged=false]"
S = (-1,1)
GUARDS = protected()
TANG_JOINTS = ((1,0,-2),(1,1,-1),(1,2,1))
SOFT = {"air","grass","fern"}
FLOORS = {"stone","snow_block","grass_block","gravel","dirt","dirt_path","coarse_dirt","andesite",
          "red_concrete","blackstone","smooth_sandstone","sandstone","polished_blackstone","polished_deepslate",
          "blue_ice","packed_ice","sand","cobblestone","deepslate","quartz_block","gold_block","blockus:marble"}


def stair(kind, direction):
    return f"{kind}_stairs[facing={direction},half=bottom,shape=straight,waterlogged=false]"


def slab(kind, half="bottom"):
    return f"{kind}_slab[type={half},waterlogged=false]"


def tile(b):
    return b in FLOORS or b.endswith(("_planks","_tiles","_bricks","_wool"))


def walk(b):
    return b=="light" or b in SOFT or b.endswith(("_carpet","_wall_sign","torch","_tulip","poppy","dandelion","ladder"))


class Site:
    def __init__(self, key, root, changes, cache=None, origin=None):
        self.key = key
        self.root = root
        self.under = {}
        self.origin = origin or SITES[key]
        self.changes = changes
        self.log = []
        self.rooms = []
        self.shops = []
        self.goals = []
        self.repairs = []
        dim,_,x,y,z = self.origin
        if cache:
            with np.load(cache/(key+".npz")) as f:
                self.volume = f["blocks"]
                self.palette = f["palette"].tolist()
                entities = [tuple(map(int,e[:3])) for e in f["be"]]
        else:
            self.volume, self.palette, entities = world_io.sample(root,self.origin)
        self.keep = {(u,v+dy,w) for u,v,w in entities for dy in range(3)}
        self.guards = [(u-x,v-y,w-z) for d,u,v,w in GUARDS
                       if d==dim and abs(u-x)<=82 and abs(w-z)<=82]
        clearance = {(u+i,v+j,w+k) for u,v,w in self.guards
                     for j in range(-1,4) for i in range(-2,3) for k in range(-2,3)}
        # The Tang arrival is directly under the old stair. Reserve three
        # recessed joints on its east stringer, never the player's column.
        # Any other landing or block entity keeps its full protection.
        if key=="tangmen" and self.guards==[(0,0,0)]:
            clearance.difference_update(TANG_JOINTS)
        self.keep.update(clearance)

    def absolute(self,x,y,z):
        d,_,u,v,w = self.origin
        return (d,x+u,y+v,z+w)

    def original(self,x,y,z):
        assert abs(x)<=80 and abs(z)<=80 and -56<=y<72
        if y<-16:
            d,u,v,w = self.absolute(x,y,z)
            loc = (u//16,v//16,w//16)
            if loc not in self.under:
                path,slot = world_io.region(d,u//16,w//16)
                with (self.root/path).open("rb") as f:
                    chunk=world_io.read_chunk(f,slot)
                states=next(e for e in chunk["sections"] if int(e["Y"])==v//16)["block_states"]
                self.under[loc]=world_io.unpack(states),[world_io.name(p) for p in states["palette"]]
            packed,palette=self.under[loc]
            return palette[packed[u%16+(w%16)*16+(v%16)*256]]
        return self.palette[self.volume[y+16,z+80,x+80]]

    def get(self,x,y,z):
        entry = self.changes.get(self.absolute(x,y,z))
        return entry[1].split("[")[0] if entry else self.original(x,y,z)

    def put(self,x,y,z,kind,allow=SOFT):
        point = self.absolute(x,y,z)
        if (x,y,z) in self.keep:
            return False
        if point in self.changes:
            old,replacement,key = self.changes[point]
            if replacement=="air" and kind!="air" and key==self.key and "air" in allow:
                self.changes[point] = old,kind,key
                return True
            return False
        old = self.original(x,y,z)
        if old not in allow or old==kind:
            return False
        self.changes[point] = (old,kind,self.key)
        self.log.append((x,y,z))
        return True

    def floor(self,x,z,kind,y=0):
        old = self.original(x,y-1,z)
        if tile(old) and walk(self.original(x,y,z)):
            return self.put(x,y-1,z,kind,{old})
        return False

    def stack(self,x,z,*blocks,y=0):
        base = self.get(x,y-1,z)
        if not (tile(base) or base in {"stripped_spruce_log","sea_lantern","glowstone","dark_prismarine","iron_block","shroomlight"}):
            return False
        if any(self.get(x,y+i,z) not in SOFT or (x,y+i,z) in self.keep or
               self.changes.get(self.absolute(x,y+i,z),("","air",""))[1]!="air" for i in range(len(blocks))):
            return False
        for i,b in enumerate(blocks):
            self.put(x,y+i,z,b)
        return True

    def cleanup(self,x1,z1,x2,z2,y=0):
        for z in range(z1,z2+1):
            for x in range(x1,x2+1):
                if self.original(x,y,z) in {"grass","fern"} and tile(self.original(x,y-1,z)):
                    self.put(x,y,z,"air")

    def alcove(self,x,z,casing,core,lamp,y=0):
        self.stack(x,z,casing,core,lamp,core,casing,y=y)

    def goal(self,x,z,y=0):
        self.goals.append((x,y,z))

    def aisle(self,x,z1,z2,w,trim,gem,y=0):
        for z in range(z1,z2+1):
            for s in S:
                self.floor(x+s*w,z,gem if (z-z1)%6==0 else trim,y)
                if (z-z1)%6 in (1,5):
                    self.floor(x+s*(w+1),z,trim,y)

    def open_tower(self,cx,z1,z2,radius):
        # A tower was generated across the entire main entrance. Leave the upper drum in place.
        for z in range(z1,z2+1):
            for x in range(cx-radius,cx+radius+1):
                for y in range(4):
                    self.put(x,y,z,"air",{"blockus:marble_bricks","wall_torch","grass","blockus:limestone","blockus:chiseled_marble"})
                self.floor(x,z,D if abs(x-cx)==radius else F)
                if z%3==0 and abs(x-cx)==radius:
                    self.put(x,4,z,O,{"blockus:marble_bricks"})
        self.repairs.append(("tunnel",cx,z1,z2,radius))

    def rib(self,cx,z,r,h,trim,arch,lamp,y=0):
        # Two load-bearing piers with a stepped intrados; fill the spandrels continuously.
        for s in S:
            self.stack(cx+s*r,z,trim,*([arch]*(h-3)),trim,lamp,trim,y=y)
        if not all(self.get(cx+s*r,y+h,z) not in SOFT for s in S):
            return
        for dx in range(-r+1,r):
            fall = max(0,abs(dx)-r+4)
            for j in range(fall+1):
                self.put(cx+dx,y+h-j,z,lamp if dx==0 else trim if j==fall else arch)

    def desk(self,x,z,width,wood,seat,y=0):
        for dx in range(-width,width+1):
            self.stack(x+dx,z,wood if abs(dx)==width else slab("spruce","top"),y=y)
            if not dx%2:
                self.stack(x+dx,z+1,stair(seat,"south"),y=y)

    def rosette(self,x,z,radius,ring,core,light,y=0,petals=6):
        import math
        for a in range(-radius,radius+1):
            for b in range(-radius,radius+1):
                r = math.hypot(a,b)
                wave = (.68+.21*math.cos(petals*math.atan2(a,b)))*radius
                if r < 1.5 or abs(r-radius)<.5 or abs(r-wave)<.55:
                    self.floor(x+a,z+b,light if r<1.5 else ring if r>radius-.5 else core,y)

    def wall_art(self,x,z,y,pattern,colors):
        for dy,row in enumerate(reversed(pattern)):
            for i,code in enumerate(row):
                if code in colors:
                    self.put(x+i-len(row)//2,y+dy,z,colors[code])
