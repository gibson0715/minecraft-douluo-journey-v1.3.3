"""Haotian. Quarry rock, hanging crossing, fortress and council of elders."""
from form import *
from random import Random

SLATE="deepslate_bricks"
TILE="polished_deepslate"
SHAFT="polished_basalt[axis=y]"
STEEL="chiseled_polished_blackstone"
HIGHLANDS=ADORN|{"stone","andesite","gravel","dirt","packed_ice","deepslate","tuff","snow_block",
                "deepslate_brick_stairs","deepslate_brick_slab","iron_bars","polished_basalt"}


def crag(s,x,z,r,top,seed):
    rng=Random(seed)
    for u in range(-r,r+1):
        for v in range(-r,r+1):
            d=hypot(u,v)
            if d>r:
                continue
            h=round(top-max(0,d-r*.58)*3)
            if d>r*.58:
                h-=rng.randint(0,3)
            for j in range(h,-54,-1):
                if s.get(x+u,j,z+v) not in SOFT:
                    break
                b="tuff" if (u+v+j//7)%4 else "andesite"
                if j<h-5:
                    b="stone" if (j+u//2)%7 else TILE
                if j==h and d>r*.55:
                    b="snow_block" if rng.random()<.5 else STONE
                s.put(x+u,j,z+v,b)


def crossing(s):
    crag(s,14,49,9,-2,7)
    for i in range(51):
        z=i-7
        y=-3-round(4*sin(i*tau/100))
        for x in range(12,17):
            mat=I if i%5==0 else FROST if x in (13,15) and (x+i)%4==0 else TILE if x!=14 else STEEL
            lay(s,x,y,z,mat,HIGHLANDS)
            if x==14:
                s.put(x,y-1,z,"chain[axis=z,waterlogged=false]")
            for j in (1,2,3):
                lay(s,x,y+j,z,"air",HIGHLANDS)
            if x in (12,16):
                lay(s,x,y+1,z,fence("dark_oak","ns"))
                if i%5==0:
                    lay(s,x,y+2,z,I)
                elif i%5==2:
                    lay(s,x,y+2,z,SNOW)
        for q in S:
            x=14+3*q
            height=10-round(13*sin(i*tau/100))
            if i:
                for j in range(min(prev,height),max(prev,height)+1):
                    lay(s,x,j,z,CHAIN if prev!=height else "chain[axis=z,waterlogged=false]")
            if i%5==0:
                column(s,x,z,y+1,max(1,height-y-1),CHAIN,True)
                lay(s,x,y,z,I)
                lay(s,x,height,z,STEEL)
                lay(s,x,y-1,z,CHAIN)
                lay(s,x,y-2,z,HANG)
            if i in (0,50):
                column(s,x,z,y-2,17,(TILE,SHAFT,SHAFT,SHAFT,I),True)
                line(s,(x,y-2,z),(x,y-2,z+4 if i else z-4),B,True)
        if i%5==0:
            line(s,(11,y-1,z),(17,y-1,z),SLATE)
        prev=height
    for z in (-7,43):
        line(s,(10,9,z),(18,9,z),TILE,True)
        line(s,(10,10,z),(18,10,z),B,True)
        for q in S:
            path(s,[(14+3*q,5,z),(14+q,8,z),(14,9,z)],I,True)
            column(s,14+3*q,z,11,2,(I,O),True)
    for z in (48,52):
        for x in (11,17):
            column(s,x,z,-1,6,(SLATE,SHAFT,SHAFT,I,O,slab("deepslate_tile")),True)
    for x in range(11,18):
        for z in range(44,53):
            lay(s,x,-2,z,TILE if x in (11,17) else SLATE,HIGHLANDS)
    s.goal(14,48,-1)


def gate(s):
    for q in S:
        for x in (14+7*q,14+17*q,14+25*q):
            for z in (-37,-36):
                stonepier(s,x,z,-3,15,B,SHAFT,I,O)
            crown(s,x,-37,12,2,DARK,SLATE,I)
        for x in (14+11*q,14+15*q,14+20*q):
            lancet(s,x,-37,-1,9,TILE,BLACK,O)
        x=14+25*q
        for y in (5,12,19):
            ring(s,x,y,-40,5,TILE,paint=True)
            ring(s,x,y+1,-40,5,SLATE,paint=True)
        for i in range(8):
            a=tau*i/8
            u=x+round(4.6*sin(a));z=-40+round(4.6*cos(a))
            column(s,u,z,-3,23,(SLATE,SHAFT,SHAFT),True)
            for y in (4,11,18):
                lay(s,u,y,z,I)
        # Open-sided forge sheds.
        x=14+q*13
        for u in range(-6,7):
            for v in range(-4,5):
                z=-22+v
                lay(s,x+u,-3,z,TILE if abs(v)==4 else SLATE,HIGHLANDS)
                y=7-abs(v)
                lay(s,x+u,y,z,DARK if v==0 else stair("deepslate_tile","north" if v>0 else "south"))
                lay(s,x+u,y-1,z,W)
                if abs(u)==5 and abs(v)==3:
                    column(s,x+u,z,-2,6,SHAFT,True)
                if v==-3 and abs(u)<5:
                    column(s,x+u,z,-2,5,(B,SLATE,O if u%3==0 else TILE,B,TILE),True)
        for i in (-4,-2,0,2,4):
            column(s,x+i,-21,-2,2,(B,ANVIL if (i+q)%3 else SMITH),True)
        column(s,x,-25,2,14,(SHAFT,B,B,B,I),True)
        for i in (-4,4):
            lamp(s,x+i,5,-22,3)
        # Protected walk on top of the fortifications.
        for j in range(10):
            for u in (8,9):
                x=14+q*u
                z=-50+j
                column(s,x,z,-2,j,(SLATE,B),True)
                lay(s,x,j-2,z,stair("deepslate_brick","south"))
                for y in (j-1,j,j+1):
                    lay(s,x,y,z,"air")
        for t in range(7,22):
            for z in (-40,-39,-38):
                lay(s,14+t*q,7,z,TILE)
                lay(s,14+t*q,8,z,"air")
                lay(s,14+t*q,9,z,"air")
            lay(s,14+t*q,8,-38,I if t%4==0 else slab("deepslate_tile"))
    vault(s,14,-36,6,4,5,I,B,paint=True)
    for x in range(6,23):
        d=abs(x-14)
        for z in range(-39,-34):
            for y in range(14,21):
                if (d==8 or z in (-39,-35)) and y in (14,20):
                    continue
                b=I if d in (6,8) or y in (14,20) else STEEL if d in (3,4) else B
                if d+abs(y-17)<=2:
                    b=O if d+abs(y-17)==0 else C
                lay(s,x,y,z,b)
    for x in (13,14,15):
        column(s,x,-37,7,7,(I,SHAFT,I,SHAFT),True)
    for q in S:
        line(s,(14+7*q,11,-36),(14+4*q,15,-36),I,True)
    s.goal(24,-39,8)
    s.goal(14,-30,-2)


def keep(s):
    column(s,14,-36,7,5,(STEEL,I,TILE),True)
    for z in (-64,-70,-76):
        vault(s,14,z,12,5,6,STEEL,SHAFT,paint=True)
        for q in S:
            stonepier(s,14+q*12,z,-3,10,B,SHAFT,I,O)
            column(s,14+q*4,z,8,4,(O,CHAIN,CHAIN,I),True)
    for x in (-9,14,37):
        for z in (-57,-45):
            column(s,x,z,-3,8,(TILE,STEEL,I,SHAFT,SHAFT,SHAFT,O,slab("deepslate_tile")),True)
    for x in range(1,28):
        if x%4==0:
            if abs(x-14)>5:
                column(s,x,-60,-2,14,(SHAFT,STEEL,STEEL,I),True)
        y=25-abs(x-14)*3//4
        for z in (-76,-69,-63):
            column(s,x,z,y-4,5,(SLATE,SLATE,SHAFT,TILE,slab("deepslate_tile")),True)
    for x in (4,9,14,19,24):
        for j in (-1,0,1):
            column(s,x+j,-75,-2,3 if not j else 2,(W,TILE,STEEL),True)
            s.put(x+j,-2,-74,stair("dark_oak","north"))
    # Split weathered greys along the cliff and white caps at high elevation.
    rng=Random(147)
    for x in range(-73,-26):
        for z in range(-73,25):
            b=s.volume[:,z+80,x+80]
            y=71-int(np.argmax(b[::-1]!=0))
            if y<4 or s.original(x,y,z)!="stone":
                continue
            r=sin(.34*x+.2*z)+cos(.23*z-.1*x)+rng.random()*.5
            if r>.4 or y>20:
                m="snow_block" if y>20+r*4 else "tuff" if r>1.5 else STONE
                lay(s,x,y,z,m,HIGHLANDS)
    for x,z,h in [(-29,-17,20),(-33,-7,23),(-48,5,24),(-60,-32,41),(-52,-24,44),
                  (-42,-35,35),(-35,-42,17),(56,-57,8),(63,-37,11)]:
        crag(s,x,z,5,h,abs(x*z))


def build(s):
    precipice(s)
    crossing(s)
    gate(s)
    keep(s)
    bastion(s)
    expedition(s)

# World coordinates of the service road and four short-scale mountain crossings.
# The monuments at the two ends belong to the original map, with a 70-block height difference.
WAYPOINTS=((2958,82,-1926),(2958,102,-1950),(2976,116,-1950),(2976,124,-1935),
           (2988,131,-1935),(2988,138,-1949),(3004,141,-1949))
PEAKS=(WAYPOINTS[-1],(3096,146,-1927),(3190,149,-1945),(3276,151,-1962))
NATURE={"stone","grass","dirt","grass_block","coarse_dirt","gravel","andesite","snow_block","tuff","snow",
        "oak_leaves","oak_log","spruce_leaves","spruce_log","birch_log","birch_leaves","dirt_path","fern","air",
        "packed_ice","blue_ice","cobblestone","poppy","dandelion","white_tulip"}
FROST="packed_ice"
SNOW="snow_block"
GLAZE="blue_ice"
BOLTS="iron_bars[east=true,west=true,north=false,south=false,waterlogged=false]"


def highland(site,x):
    # One 161x161 view at a time, with matching direct samples in the offline readback.
    return Site("haotian",site.root,site.changes,origin=(0,"山道",x,105,-1940))


def climb_points():
    for a,b in zip(WAYPOINTS,WAYPOINTS[1:]):
        n=max(abs(a[j]-b[j]) for j in (0,2))
        for i in range(n):
            yield tuple(round(u+(v-u)*i/n) for u,v in zip(a,b))
    yield WAYPOINTS[-1]


def walkline(a,b,frost=7):
    n=b[0]-a[0]
    for i in range(n+1):
        t=i/n
        yield (a[0]+i,round(a[1]+(b[1]-a[1])*t-frost*sin(t*tau/2)),
               round(a[2]+(b[2]-a[2])*t))


def access(s):
    u,_,cx,cy,cz=s.origin
    road=list(climb_points())
    for j,(x,y,z) in enumerate(road):
        x-=cx
        z-=cz
        y-=cy
        b=road[min(len(road)-1,j+1)]
        dx,dz=b[0]-cx-x,b[2]-cz-z
        if not dx and not dz:
            dx=1
        for v in range(-2,3):
            i,k=x+v*abs(dz),z+v*abs(dx)
            for h in range(y-1,y-22,-1):
                if s.get(i,h,k) not in SOFT:
                    break
                if h>y-4 or j%6 in (0,1):
                    s.put(i,h,k,SLATE if h>y-4 else TILE)
            lay(s,i,y-1,k,STONE if abs(v)<2 else TILE,NATURE)
            for h in range(y,y+5):
                lay(s,i,h,k,"air",NATURE)
            if abs(v)==2 and j%7==2:
                column(s,i,k,y,3,(B,SHAFT,O))
            if j%9==5 and abs(v)==2:
                column(s,i,k,y-1,7,(TILE,B,SHAFT,SHAFT,SHAFT,O,B),True)
                if v<0:
                    line(s,(i,y+5,k),(x+2*abs(dz),y+5,z+2*abs(dx)),SHAFT,True)


    for j,(u,h,w) in enumerate(road):
        x,y,z=u-cx,h-cy,w-cz
        b=road[max(0,j-1)]
        direction={(1,0):"east",(0,1):"south",(0,-1):"north",(-1,0):"west"}
        face=direction.get((u-b[0],w-b[2]))
        lay(s,x,y-1,z,stair("stone_brick",face) if face and h>b[1] else STONE,NATURE)
        for k in range(4):
            lay(s,x,y+k,z,"air",NATURE)
    for j in (9,33,58,79):
        a,b=road[j],road[j+1]
        if a[0]!=b[0]:
            continue
        x,y,z=a[0]-cx,a[1]-cy,a[2]-cz
        for t in S:
            column(s,x+3*t,z,y-5,11,(TILE,STONE,SHAFT),True)
        vault(s,x,z,3,y+3,2,SLATE,STONE,paint=True)


def tooth(s,point,index):
    _,_,cx,cy,cz=s.origin
    x,y,z=(a-b for a,b in zip(point,(cx,cy,cz)))
    rng=Random(index+221)
    width=9 if index!=3 else 8
    for v in range(-width-1,width+2):
        for u in range(-width-1,width+2):
            a=atan2(v,u)
            r=hypot(v,u)
            profile=width+.9*sin(5*a+index)+.7*cos(9*a)
            if r>profile:
                continue
            top=y-1-max(0,round((r-5)*1.7+1.2*sin(a*5)))
            if r<=5:
                top=y-1
            ridge=r>profile-2
            for h in range(top,-47,-1):
                b=s.get(x+u,h,z+v)
                if b not in SOFT:
                    break
                if h==top:
                    mat=SNOW if r>4.9 and rng.random()<.7 else SLATE if r<3 else STONE
                elif ridge:
                    band=int((h+u*.4+v*.3)/3)%9
                    mat=FROST if band==0 else "tuff" if band<3 else "andesite" if band<7 else TILE
                else:
                    mat="stone"
                s.put(x+u,h,z+v,mat)
    for q in S:
        for t in (-4,4):
            column(s,x+t,z+q*4,y-5,11,(TILE,SHAFT,SHAFT,SHAFT,I),True)
            column(s,x+t,z+q*4,y+6,2,(O,slab("stone_brick")),True)
        line(s,(x-4,y+5,z+4*q),(x+4,y+5,z+4*q),TILE,True)
        path(s,[(x-4,y+5,z+4*q),(x,y+7,z+4*q),(x+4,y+5,z+4*q)],SLATE,True)
    # A cargo sling, spare harness and a bench sit on the passing ledge of each peak.
    for t in (-1,0,1):
        column(s,x+t,z+4,y,2 if not t else 1,(W,CRAFT))
        if index!=3:
            column(s,x+t,z-4,y,2,(T,CHAIN if t else MAP))
    line(s,(x,y+7,z-4),(x,y+7,z+4),TILE)
    if index!=3:
        column(s,x,z-4,y+2,4,CHAIN)


def span(s,a,b,index):
    _,_,cx,cy,cz=s.origin
    road=list(walkline(a,b,6+index))
    cable={}
    for i,(u,h,w) in enumerate(road):
        if i<3 or i>len(road)-4:
            continue
        x,y,z=u-cx,h-cy,w-cz
        for j in range(-2,3):
            mat=I if not i%6 else TILE if not j else "light_gray_concrete"
            if j and (13*i+5*j)%7<2:
                mat=FROST
            lay(s,x,y-1,z+j,mat,NATURE)
            for v in range(3):
                lay(s,x,y+v,z+j,"air",NATURE)
            if abs(j)==2:
                lay(s,x,y,z+j,fence("dark_oak","ew"))
                lay(s,x,y-1,z+j,I if i%6==0 else TILE)
        if i%6==0:
            line(s,(x,y-2,z-3),(x,y-2,z+3),SLATE)
        else:
            s.put(x,y-2,z,"chain[axis=x,waterlogged=false]")
        for q in S:
            v=z+q*3
            cap=y+9-round(6.5*sin(i/len(road)*tau/2))
            if q in cable:
                old=cable[q]
                line(s,old,(x,cap,v),"chain[axis=x,waterlogged=false]")
            cable[q]=x,cap,v
            if i%6==0 or i in (3,len(road)-4):
                column(s,x,v,y-1,cap-y+2,CHAIN,True)
                lay(s,x,cap,v,STEEL)
                lay(s,x,y-1,v,I)
                if i%12==0:
                    lay(s,x,y-2,v,SLATE)
                    column(s,x,v,y-4,2,(SOUL,CHAIN))
            if i in (3,len(road)-4):
                t=(a if i==3 else b)
                line(s,(x,cap,v),(t[0]-cx,t[1]-cy+6,t[2]-cz+4*q),SLATE,True)


def expedition(s):
    before=len(s.changes)
    trail=highland(s,3008)
    tooth(trail,PEAKS[0],0)
    access(trail)
    all_views=[trail.origin]
    for i,(a,b) in enumerate(zip(PEAKS,PEAKS[1:])):
        trail=highland(s,(a[0]+b[0])//2)
        tooth(trail,b,i+1)
        span(trail,a,b,i)
        all_views.append(trail.origin)
    for x in range(13,16):
        for z in range(43,49):
            h=-3 if z==43 else -2
            lay(s,x,h,z,TILE,HIGHLANDS)
            for j in range(1,4):
                lay(s,x,h+j,z,"air",HIGHLANDS)
    # Include both ends of the high road where the extra terrain surveys overlap the fortress.
    dim,_,cx,cy,cz=s.origin
    pts=[]
    drop=[]
    for pt,(old,new,owner) in s.changes.items():
        if owner!=s.key:
            continue
        if old==new:
            drop.append(pt)
            continue
        _,x,y,z=pt
        if abs(x-cx)<=80 and abs(z-cz)<=80 and -56<=y-cy<72:
            pts.append((x-cx,y-cy,z-cz))
    for pt in drop:
        del s.changes[pt]
    s.log=pts
    s.repairs.append(("four peaks",len(s.changes)-before,all_views))


def verify_road(root,changes):
    # Follow the actual centre line including the intermediate block of each diagonal step.
    paths=[(3008,list(climb_points()))]
    for i,(a,b) in enumerate(zip(PEAKS,PEAKS[1:])):
        route=[]
        for j,(x,y,z) in enumerate(walkline(a,b,6+i)):
            if j<3:
                y=a[1]
            if x>b[0]-3:
                y=b[1]
            route.append((x,y,z))
        paths.append(((a[0]+b[0])//2,route))
    last=[]
    for i in range(50,-1,-1):
        last.append((3276,150-round(4*sin(i*tau/100)),-2018+i))
    paths.append((3250,[(3276,151,-2011+z) for z in range(49,43,-1)]+last))
    errors=[]
    total=0
    previous=None
    for cx,points in paths:
        v=Site("haotian",root,changes,origin=(0,"山道",cx,105,-1940))
        def at(x,y,z):
            return v.get(x-cx,y-105,z+1940)
        for p in points:
            x,y,z=p
            route=[p]
            if previous:
                xx,yy,zz=previous
                if xx!=x and zz!=z:
                    route=[(x,y,zz),p]
            for u,h,w in route:
                below=at(u,h-1,w)
                if walk(below) or below.endswith("fence") or below in ("chain","water","lantern"):
                    errors.append(("floor",u,h,w,below))
                for j in range(3):
                    if not walk(at(u,h+j,w)):
                        errors.append(("head",u,h,w,h+j,at(u,h+j,w)))
                if previous and (abs(h-previous[1])>1 or abs(u-previous[0])+abs(w-previous[2])>1):
                    errors.append(("step",u,h,w,previous))
                total+=1
                previous=(u,h,w)
    print("clan road",total,"blocked",len(errors),errors[:12],flush=True)
    return total,errors


def precipice(s):
    # Cut into the existing stone incline below the last span. Preserve spawn, the arrival
    # shelf and the rock lip anchoring the village of the direct descendants.
    for z in range(-4,42):
        centre=14+round(1.7*sin(z*.34))
        width=min(14,7+(z+4)*2,7+(42-z)) + round(1.5*sin(.6*z))
        for x in range(centre-width,centre+width+1):
            if x<=4 and z<6:
                continue
            u=x-centre
            edge=width-abs(u)
            depth=max(0,min(45,13+edge*5,19+5*(z+4),18+4*(42-z)))
            y=-depth+round(1.4*sin(z*.42+u*.37))
            for h in range(y+1,6):
                if s.get(x,h,z) not in NATURE:
                    continue
                lay(s,x,h,z,"air",NATURE)
            if s.get(x,y,z) in NATURE-SOFT:
                lay(s,x,y,z,GLAZE if abs(u)<=1 and y<-37 else "gravel" if edge>5 else TILE,NATURE)
            if s.get(x,y,z) not in SOFT and 2<edge<8 and (abs(u)+z)%9==1:
                rise=3+z%7
                for h in range(y+1,min(-15,y+rise)):
                    lay(s,x,h,z,FROST if h>y+rise-3 else "tuff",NATURE)
    for z in range(-4,42):
        for x in range(-3,33):
            for y in range(-42,1):
                b=s.get(x,y,z)
                if b!="stone":
                    continue
                if not any(s.get(x+a,y,z+c) in SOFT for a,c in ((1,0),(-1,0),(0,1),(0,-1))):
                    continue
                v=y+round(sin(z*.27)*2+x*.21)
                k=(x*3+z*7)%17
                mat=FROST if v%16==0 or k<2 else "andesite" if v%9<4 else "tuff" if k<9 else TILE
                lay(s,x,y,z,mat,NATURE)
    for x,z,r,h in ((-9,10,6,19),(-18,28,7,23),(-24,16,5,30),(34,25,5,7),(43,19,7,16),(55,31,6,9)):
        crag(s,x,z,r,h,x+z*10)
    # An asymmetric ridge east of the parade ground and frozen seams on the exposed fault.
    for x,z,r,h in ((48,-17,6,10),(55,-25,7,23),(62,-41,8,31),(67,-57,6,26),(54,-66,6,20)):
        crag(s,x,z,r,h,x-z*10)


GLYPHS=(
    ("011111110","010000010","011111110","010000010","011111110","000000000",
     "011111110","000010000","111111111","000101000","011000110"),
    ("000000000","011111110","000010000","000010000","000010000","111111111",
     "000010000","000101000","000101000","001000100","110000011"),
    ("000010000","111111111","100000001","000000000","001111100","000000000",
     "111111111","000010000","001010100","010010010","100110001")
)


def inscription(s):
    # Cut the name into a single mass of dressed stone; the gate itself is five blocks high.
    for t in range(-16,17):
        x=14+t
        for z in range(-38,-33):
            for y in range(-3,17):
                if y<3 and y>=-2 and abs(t)<=3:
                    b="air"
                elif y<3:
                    b=SHAFT if t%4==0 else SLATE
                elif y in (3,16):
                    b=STONE if t%5 else STEEL
                elif y in (4,15):
                    b=TILE
                else:
                    b=SLATE if abs(t)>14 else "polished_blackstone"
                if (y>=7 or abs(t)<7) and z<-35 and abs(t)>=7:
                    continue
                lay(s,x,y,z,b,HIGHLANDS)
        if abs(t)>3:
            lay(s,x,-3,-33,TILE,HIGHLANDS)
        if t%4==0:
            column(s,x,-34,16,2,(STONE,slab("stone_brick")),True)
    for i,glyph in enumerate(GLYPHS):
        for j,row in enumerate(glyph):
            for k,b in enumerate(row):
                if b=="1":
                    x=10*i+k
                    lay(s,x,14-j,-34,"polished_diorite")
    for q in S:
        for t in (4,5,15,16):
            x=14+q*t
            column(s,x,-33,-3,7,(B,STONE,STONE,SHAFT,SHAFT,STEEL,O),True)
            for j in range(2):
                column(s,x,-33-j,4,2,(TILE,slab("stone_brick")),True)
    for t in (-3,3):
        lamp(s,14+t,2,-36,1)
    for z in (-39,-36,-33):
        s.goal(14,z,-2)
    plaque(s,10,1,-32,"/昊天宗","south","spruce")


def annex(s,q):
    # Barracks to the west. The eastern wing stores tools and serves the communal meal.
    x=14+q*23
    for u in range(-6,7):
        for z in range(-63,-43):
            a=x+u
            for y in (-3,6,13):
                b=STONE if y==-3 else F if y==6 else SLATE
                lay(s,a,y,z,b,HIGHLANDS)
            if abs(u)==6 or z in (-63,-44):
                for y in range(-2,13):
                    if u*q==-6 and -54<=z<=-49 and y<3:
                        b="air"
                    elif y in (2,6,11,12):
                        b=STEEL if z%5 else I
                    elif (z%5 in (1,2) if abs(u)==6 else u%4==1) and y in (0,1,8,9):
                        b=WAVE if y in (0,8) else O
                    else:
                        b=TILE if (y+z+u)%3 else SLATE
                    lay(s,a,y,z,b,HIGHLANDS)
            else:
                for h in range(-2,13):
                    if h!=6:
                        lay(s,a,h,z,"air",HIGHLANDS)
            if abs(u)==6 or z in (-63,-44):
                if (u+z)%3!=2:
                    lay(s,a,14,z,B)
    for i in range(9):
        z=-49-i
        for j in (4,5):
            a=x+j*q
            for y in range(-2,10):
                b="air" if y>i-2 else stair("stone_brick","north") if y==i-2 else STONE
                if y==6 and i<=4:
                    b=F
                lay(s,a,y,z,b,HIGHLANDS)
    for z in (-61,-57,-53,-49,-46):
        if q<0:
            # Recessed bunks with bolsters; no generated bed entity or changes to respawns.
            for u in (-2,-1,0):
                column(s,x+u,z,-2,4,(F,"light_gray_wool" if u else "white_wool",W,W),True)
                lay(s,x+u,7,z,stair("spruce","west"))
            column(s,x+1,z,-2,3,(T,PINE,O),True)
            column(s,x-3,z,7,3,(W,BOOK,W),True)
        else:
            for u in (-1,0,1):
                column(s,x+u,z,-2,1,(slab("dark_oak","top"),),True)
                lay(s,x+u,-2,z+1,stair("dark_oak","south"))
                column(s,x+u,z,7,2,(SMITH if not u else B,ANVIL if u==1 else C),True)
            column(s,x+2,z,-2,2,(W,LAMP),True)
        line(s,(x-3*q,5,z),(x+3*q,5,z),beam("dark_oak"))
        lamp(s,x,4,z,2)
    for i in (-4,2):
        column(s,x+i,-62,-2,4,(W,BOOK,BOOK,W),True)
    s.goal(x,-51,-2)
    s.goal(x,-51,7)


def bastion(s):
    for q in S:
        annex(s,q)
        for z in range(-74,-31):
            x=14+32*q
            h=12 if z<-47 else 8
            foot=next((j for j in range(-4,-20,-1) if s.get(x,j,z) not in SOFT),-19)
            if foot<-4:
                column(s,x,z,foot+1,-3-foot,SLATE)
            for u in range(3):
                for j in range(-3,h):
                    b=SLATE if j%4 else STONE
                    if j%8==3 and z%5==2:
                        b=O
                    if u==2 and z%4==1 and j==h-1:
                        b=SNOW
                    lay(s,x+u*q,j,z,b,HIGHLANDS)
            if z%4 in (0,1):
                column(s,x+q,z,h,2,(TILE,slab("stone_brick")),True)
            if z%8==3:
                column(s,x+q*3,z,foot+1,max(2,h-foot-4),(SHAFT,SHAFT,STONE),True)
        for z in (-71,-52,-34):
            x=14+q*33
            for u in range(-3,4):
                for v in range(-3,4):
                    r=hypot(u,v)
                    if r>3.5:
                        continue
                    cap=19 if z<-60 else 16
                    for y in range(-5,cap+1):
                        b=SLATE if r>2 else TILE
                        if r>=2:
                            if y%5==2:
                                b=STONE
                            if y%5==0 and u*v==0:
                                b=O
                        lay(s,x+u,y,z+v,b,HIGHLANDS)
                    if r>2.7 and (u+v)%2:
                        column(s,x+u,z+v,cap+1,2,(TILE,SNOW))
        for z in range(-32,-9):
            x=14+q*(27-max(0,z+24)//2)
            base=next((y for y in range(-3,-25,-1) if s.get(x,y,z) not in SOFT),-24)
            for t in (0,1):
                h=8 if z<-27 else 5
                column(s,x+t*q,z,base+1,h-base,(SLATE,TILE,SLATE,STONE),True)
                if z%3==1:
                    column(s,x+t*q,z,h+1,2,(STEEL,SNOW))
        # Clear double doors on the courtyard side and mark the two guild entrances.
        x=14+q*17
        for z in range(-54,-48):
            for u in (0,1):
                for j in range(-2,2):
                    lay(s,x+q*u,j,z,"air",HIGHLANDS)
            lay(s,x,2,z,STEEL)
        plaque(s,x-q,2,-52,"/弟子居" if q<0 else "/食堂","east" if q<0 else "west","spruce")
    s.rosette(14,-50,8,STEEL,STONE,O,-2,8)
    for z in (-46,-55):
        for t in (-10,10):
            x=14+t
            column(s,x,z,-2,4,(SLATE,W,"target[power=0]",I),True)
    inscription(s)


def trailhead(s):
    # An outpost for the transport team before the first steep ascent.
    x,z=28,-24
    for q in S:
        column(s,x+4*q,z,-1,8,(SLATE,SHAFT,SHAFT,PINE,PINE,LOG,LOG,LOG),True)
        column(s,x+4*q,z+3,-1,7,(SLATE,T,PINE,LOG,LOG,I,LOG),True)
        line(s,(x+4*q,5,z+3),(x+4*q,6,z),LOG)
        for i in (2,3):
            column(s,x+q*i,z+1,0,2,(F,CRAFT if i==3 else MAP))
            column(s,x+q*i,z+2,0,1,(T,))
    for u in range(-5,6):
        for v in range(-1,5):
            h=7-max(0,v//2)
            column(s,x+u,z+v,h-1,2,(W,SLATE))
    line(s,(24,4,-24),(32,4,-24),beam("dark_oak"))
    plaque(s,28,4,-23,"/昊山村/北行运料道","south","spruce")
