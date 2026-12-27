"""Street-scale ensembles on vacant civic ground. Fit to local gradients and existing streets."""
from form import *
from imperial import hip,bracket
from underworld import chains

PAVING={"grass_block","dirt_path","coarse_dirt","sand","chipped:layed_stone_bricks","blockus:stone_tiles",
        "blockus:marble_tiles","gravel","andesite","stone_bricks","cobblestone","blockus:marble_bricks",
        "sandstone","smooth_sandstone","cut_sandstone","deepslate_tiles","blockus:herringbone_deepslate_bricks","polished_andesite","stone","blockus:limestone_tiles"}
OPEN=SOFT|{"dandelion","poppy","white_tulip","oxeye_daisy","red_tulip"}
HAY="hay_block[axis=y]"
BIRCH="birch_planks"
CORN="yellow_terracotta"
COTTON="white_wool"
RED="red_wool"
FLAG="blue_wool"


def pad(s,focus,w,d,height,y,margin=55):
    # Fit against exact world cells, including previously assigned overlapping surveys.
    clear=np.array([v in OPEN for v in s.palette])[s.volume[16+y:16+y+height]].all(axis=0)
    ok=clear & np.array([v in PAVING for v in s.palette])[s.volume[y+15]]
    for x,_,z in s.keep:
        if abs(x)<=80 and abs(z)<=80:
            ok[80+z,80+x]=False
    for x,y1,z in s.log:
        if y-1<=y1<y+height:
            ok[80+z,80+x]=False
    free=nd.minimum_filter(ok,size=(2*d+1,2*w+1),mode="constant",cval=0)
    moves=[]
    for i,j in zip(*np.nonzero(free)):
        x,z=int(j)-80,int(i)-80
        cost=hypot(x-focus[0],z-focus[1])
        if cost<=margin and abs(x)+w<75 and abs(z)+d<75:
            moves.append((cost,x,z))
    for _,x,z in sorted(moves):
        if not any(s.absolute(x+i,y+j,z+t) in s.changes for i in range(-w,w+1)
                   for t in range(-d,d+1) for j in range(-1,height)):
            for i in range(-w,w+1):
                for t in range(-d,d+1):
                    if s.get(x+i,y,z+t) in OPEN-SOFT:
                        lay(s,x+i,y,z+t,"air",OPEN)
            return x,z
    return None


def place(s,name,coords,w,d,focus,height=13,y=0):
    p=pad(s,focus,w,d,height,y)
    if not p:
        return
    x,z=p
    coords(s,x,z,y)
    s.repairs.append((name,x,y,z))


def paving(s,x,z,y,w,d,a,b,light):
    for i in range(-w,w+1):
        for j in range(-d,d+1):
            m=a if abs(i)<w and abs(j)<d else light if ((i+w)+(j+d))%5==0 else b
            lay(s,x+i,y-1,z+j,m,PAVING)


def academy(s,x,z,y):
    # Open schoolhouse and a paired school desk. A brass bell hangs from the gable.
    paving(s,x,z,y,8,6,F,T,O)
    for q in S:
        for t in (-4,1,4):
            column(s,x+q*7,z+t,y,9,(STONE,LOG,T,T,LOG,LOG,O,W,LOG))
            bracket(s,x+q*7,y+5,z+t,LOG,T,W)
        for i in range(-4,5):
            column(s,x+q*7,z+i,y,5,(W,F,WAVE,WAVE,T))
        for j in (-1,2):
            s.desk(x+q*4,z+j,1,BOOK,"spruce",y)
    for i in range(-7,8):
        b="green_terracotta" if abs(i)<4 else BOOK
        column(s,x+i,z-4,y,8,(W,b,b,b,W,BIRCH,LOG,W))
        if abs(i)<=4:
            column(s,x+i,z+4,y+4,3,(W,D,W))
    for i in (-4,4):
        column(s,x+i,z+4,y,7,(STONE,T,T,T,W,D,W))
    line(s,(x-7,y+7,z+4),(x+7,y+7,z+4),beam())
    hip(s,x,z,9,6,y+8,W,D,LOG,T)
    for q in S:
        column(s,x+q*2,z,y+10,7,(LOG,F,T,O,W))
    hip(s,x,z,4,3,y+16,D,JADE,W,C)
    column(s,x,z+1,y+12,4,(C,G,O,CHAIN),True)
    plaque(s,x,y+5,z+5,"/诺丁初级/魂师学院")
    s.goal(x,z,y)


def windmill(s,x,z,y):
    paving(s,x,z,y,6,6,STONE,W,O)
    for i in range(-4,5):
        for j in range(-4,5):
            d=hypot(i,j)
            for h in range(17):
                r=4.8-.11*h
                if d>r or d<r-1.4:
                    continue
                if abs(i)<=1 and j>0 and h<4:
                    continue
                b=W if h%5==0 else T if abs(i)==abs(j) else SUN if h%5==3 and (not i or not j) else "smooth_sandstone"
                lay(s,x+i,y+h,z+j,b)
    hip(s,x,z,5,5,y+17,W,T,LOG,STONE)
    line(s,(x,y+13,z),(x,y+13,z+6),beam("dark_oak","z"),True)
    for i in range(4):
        a=tau*(i+.28)/4
        p=[(x,y+13,z+6)]
        for j in range(1,11):
            u=round(j*cos(a))
            v=round(j*sin(a))
            p.append((x+u,y+13+v,z+6))
            if j>3:
                line(s,p[-1],(x+u-round(2*sin(a)),y+13+v+round(2*cos(a)),z+6),COTTON if j<10 else CORN)
        path(s,p,LOG,True)
    lay(s,x,y+13,z+7,C)
    for q in S:
        for t in (-2,-1,0,1):
            column(s,x+q*5,z+t,y,2 if t else 3,(HAY,HAY,T))
    column(s,x,z-2,y,2,(CRAFT,LAMP))
    s.goal(x,z,y)


def foundry(s,x,z,y):
    paving(s,x,z,y,8,6,STONE,B,O)
    for q in S:
        u=x+5*q
        for i in range(-2,3):
            for j in range(-2,3):
                d=hypot(i,j)
                for h in range(18 if q==1 else 14):
                    if d>2.5 or d>1.6 and h>7:
                        continue
                    b=BLACK if h%4==0 else C if h in (7,9,12,16) else B
                    if abs(i)<2 and 0<h<4 and j>=0:
                        b="orange_stained_glass" if j==2 else "shroomlight"
                    lay(s,u+i,y+h,z+j-2,b)
        for i in range(-2,3):
            column(s,u+i,z+2,y,2 if i%2 else 1,(SMITH if not i else B,ANVIL))
        for t in (-1,1):
            column(s,u+3*t,z+3,y,7,(B,I,T,LOG,W,O,LOG))
        line(s,(u-3,y+6,z+3),(u+3,y+6,z+3),beam())
        lamp(s,u,y+5,z+3,2)
    for j in range(-1,2):
        line(s,(x-5,y+9,z+j-2),(x+5,y+9,z+j-2),B,True)
        for i in range(-3,4):
            column(s,x+i,z+j-2,y+11,4,(B,C if abs(i)==3 else I,B,B))
    column(s,x,z-2,y+7,6,(LOG,LOG,C,LOG,LOG,C),True)
    column(s,x,z-2,y,2,(SMITH,ANVIL))
    s.goal(x,z,y)


def stage(s,x,z,y):
    ceremonial=s.key in ("tiandou","xingluo","xierweisi")
    wall=R if ceremonial else W
    edge=D if s.key=="tiandou" else B if ceremonial else T
    paving(s,x,z,y,8,6,W if ceremonial else F,edge,O)
    for q in S:
        u=x+6*q
        for j in (-4,2):
            column(s,u,z+j,y,9,(M,wall,wall,edge,wall,edge,O,wall,edge))
            bracket(s,u,y+5,z+j,LOG,wall,C)
        for j in (-3,-2,-1,0,1):
            column(s,u,z+j,y,5,(wall,edge,WAVE,WAVE,wall))
        for i in range(1,6):
            s.stack(x+i*q,z+5,stair("dark_oak","south"),y=y)
            column(s,x+i*q,z-4,y,6,(W,FLAG if q<0 else RED,wall,M,wall,C))
            if i<4:
                column(s,x+i*q,z-2,y,2,(NOTE if ceremonial else CRAFT,slab("dark_oak")))
    column(s,x,z-4,y,7,(LOG,C,O,wall,wall,O,LOG))
    line(s,(x-6,y+7,z+2),(x+6,y+7,z+2),LOG)
    hip(s,x,z-1,8,5,y+9,edge,C,W,wall)
    for i in (-2,2):
        lamp(s,x+i,y+6,z+2,2)
    s.goal(x,z,y)


def stalls(s,x,z,y):
    x0=x
    for q in S:
        x=x0+q*6
        colour=RED if q<0 else "green_wool"
        if s.key in ("tiandou","xingluo","hanhai"):
            colour=FLAG if q<0 else "yellow_wool"
        paving(s,x,z,y,4,3,F,W,O)
        for u in S:
            for v in S:
                column(s,x+3*u,z+2*v,y,5,(T,LOG,T,LOG,LOG))
        for i in range(-4,5):
            for j in range(-3,4):
                h=4+(3-abs(j))//2
                column(s,x+i,z+j,y+h-1,2,(W,COTTON if i%3==0 else colour))
            if abs(i)<4:
                column(s,x+i,z-1,y,2,(W,CRAFT if not i else MAP if i%3==0 else slab("spruce")))
                if i%2:
                    column(s,x+i,z-2,y,3,(F,BOOK if q<0 else HAY,T))
        for i in (-2,2):
            lamp(s,x+i,y+3,z+2,1)
    line(s,(x0-3,y+4,z),(x0+3,y+4,z),beam())
    lamp(s,x0,y+3,z,1)
    s.goal(x0,z,y)


def cart(s,x,z,y):
    for i in range(-3,4):
        for j in range(-1,2):
            lay(s,x+i,y+1,z+j,W)
            if abs(i)<=2:
                lay(s,x+i,y+2,z+j,F if j else HAY)
    for q in S:
        for w in S:
            column(s,x+2*q,z+2*w,y,2,(LOG,C))
            column(s,x+3*q,z+w,y+2,3,PINE)
        for j in range(-3,4):
            lay(s,x+j,y+4,z+q,COTTON if j%2 else CORN)
            lay(s,x+j,y+5,z,COTTON if j%2 else CORN)
            lay(s,x+j,y+4,z,LOG)
        line(s,(x+3,y+1,z+q),(x+5,y+1,z+q),beam())


def garden(s,x,z,y):
    paving(s,x,z,y,7,6,M if s.key=="tiandou" else STONE,D,L)
    basin(s,x,y,z,4,M,D,L,WAVE,C)
    for q in S:
        for w in S:
            clipped(s,x+q*6,y,z+w*4,6)
        for j in range(-2,3):
            s.stack(x+j,z+q*6,stair("dark_oak","south" if q<0 else "north"),y=y)
    s.goal(x+5,z,y)


DISTRICT={
    "nuoding":(academy,(2,-16),garden,(18,2)),
    "suotuo":(garden,(19,-4),stalls,(-21,-23)),
    "xilu":(stage,(15,18),cart,(-14,-6)),
    "xingdou_town":(stalls,(-22,9),cart,(15,3)),
    "tiandou":(stage,(17,10),garden,(-15,5)),
    "haoshan":(foundry,(-19,22),cart,(19,9)),
    "xierweisi":(stage,(-18,6),stalls,(22,-8)),
    "balake":(windmill,(-15,16),cart,(18,13)),
    "longxing":(foundry,(13,-10),stage,(-17,8)),
    "xingluo":(stage,(15,8),garden,(-21,-12)),
    "gengxin":(foundry,(-16,10),stalls,(27,12)),
    "hanhai":(stalls,(25,0),garden,(-29,18))
}
SIZES={academy:(11,8,22),windmill:(8,8,26),stage:(10,8,16),stalls:(11,4,7),cart:(5,2,6),
       garden:(8,7,10),foundry:(9,7,19)}


def streets(s):
    primary,a,secondary,b=DISTRICT[s.key]
    y=-1 if s.key in ("xilu","xingdou_town") else 0
    for p,f in ((primary,a),(secondary,b),(cart,(-23 if s.key=="xingluo" else -10,28)),(cart,(18,-20))):
        w,d,h=SIZES[p]
        place(s,p.__name__,p,w,d,f,h,y)
    if s.key in ("xilu","haoshan","xingdou_town"):
        return
    # Irregular curb lanterns, set only above open paving with two-block setbacks.
    for i in range(8):
        angle=tau*i/8
        focus=(round(31*sin(angle)),round(31*cos(angle)))
        p=pad(s,focus,2,2,8,y,9)
        if not p:
            continue
        x,z=p
        column(s,x,z,y,7,(STONE,W,LOG,T,LOG,C,W))
        line(s,(x-2,y+5,z),(x+2,y+5,z),beam())
        for q in S:
            lamp(s,x+q*2,y+4,z,1)
            s.stack(x+q,z,F,AZ,y=y)


def passwall(s):
    # The five-wide flanks of the central portal must retain the flared opening.
    for q in S:
        for t in (8,16,25,39,56):
            x=q*t
            z=-14 if t<19 else -19
            h=31 if t==16 else 24 if t in (8,39) else 17
            for u in (-1,0,1):
                for v in (-1,0,1):
                    column(s,x+u,z+v,-1,h,(STONE,B,DARK,STONE,STONE),True)
            for y in (3,8,14):
                for w in (-2,2):
                    column(s,x+w,z,y,2,(DARK,STONE))
                lay(s,x,y,z+2,O)
                lay(s,x,y-1,z+2,STONE)
            if t==8:
                bracket(s,x,h-3,z,LOG,R,DARK)
                hip(s,x,z,5,5,h+1,DARK,C,W,R)
            else:
                bracket(s,x,h-3,z,LOG,B,STONE)
                for i in range(-3,4):
                    for j in range(-3,4):
                        lay(s,x+i,h,z+j,DARK)
                        if max(abs(i),abs(j))==3:
                            column(s,x+i,z+j,h+1,1+int((i+j)%2==0),STONE)
                if t in (16,39):
                    column(s,x,z,h+1,10,PINE)
                    for j in range(1,6):
                        column(s,x+j*q,z,h+6-j//3,4,(RED,CORN,RED,RED))
        # Ramp to a continuous curtain-wall walk on each side.
        for j in range(14):
            x=q*(21+j)
            for z in range(-17,-13):
                column(s,x,z,-1,j+1,STONE,True)
                lay(s,x,j,z,stair("stone_brick","east" if q==1 else "west"))
                if z==-14:
                    column(s,x,z,j+1,2,(B,slab("stone_brick")))
        for t in range(34,57):
            for z in range(-21,-13):
                x=t*q
                lay(s,x,13,z,DARK)
                if z==-14:
                    column(s,x,z,14,2 if t%2 else 1,STONE)
            if t%6==0:
                column(s,t*q,-15,-1,14,(STONE,DARK,STONE))
        s.goal(36*q,-16,14)
        for x in (20,28):
            x=x*q
            # Timber siege bow and axle on a wagon. The machine is decorative, no projectiles.
            for v in range(-3,4):
                icar=6+v
                column(s,x,icar,0,3,(LOG,F,T))
                for u in S:
                    if v in (-2,2):
                        column(s,x+u,icar,0,2,(LOG,C))
                    line(s,(x,1,icar),(x+u,1,icar),W)
            for u in S:
                path(s,[(x,3,7),(x+u*3,3,6),(x+u*4,3,4)],W)
                line(s,(x+u*4,3,4),(x,3,3),I)
            line(s,(x,4,3),(x,4,11),PINE)
            lay(s,x,4,12,I)
    vault(s,0,-14,8,8,8,DARK,STONE,paint=True)
    vault(s,0,-13,8,7,8,B,C,paint=True)
    for x in range(-5,6):
        column(s,x,-14,18,5,(W,R,R,R,W),True)
    plaque(s,0,20,-13,"/嘉陵关","south","spruce")
    s.goal(0,-36)


def tower(s):
    """Gengxin. Chapter 184 divides the smiths' guild into five working floors."""
    from silkroad import flights
    p=pad(s,(-17,-23),12,10,49,0)
    if p is None:
        return
    x,z=p
    paving(s,x,z,0,11,9,STONE,B,O)
    levels=("金属交易厅","稀有金属交易厅","铁匠考核厅","贵宾拍卖厅","铁匠协会办公厅")
    for i in range(5):
        y=i*8
        for u in range(-10,11):
            for v in range(-8,9):
                a,b=x+u,z+v
                if y:
                    lay(s,a,y-1,b,F if abs(u)<9 and abs(v)<7 else B)
                if abs(u)==10 or abs(v)==8:
                    post=abs(u)==10 and v%4==0 or abs(v)==8 and u%5==0
                    for j in range(7):
                        if not i and abs(u)<3 and v==8 and j<5:
                            continue
                        m=B if j in (0,6) else I if j==1 else WAVE if j<5 else C
                        if post:
                            m=BLACK if j not in (1,5) else C
                        lay(s,a,y+j,b,m)
                if v%4==0 or u%5==0:
                    lay(s,a,y+6,b,W if u*v else B)
                if v%4==0 and u%5==0:
                    lay(s,a,y+6,b,O)
        for q in S:
            for u in (-10,0,10):
                if not i and not u:
                    continue
                column(s,x+u,z+q*9,y,8,(B,I,BLACK,BLACK,C,I,B,B))
            for v in (-6,6):
                column(s,x+q*9,z+v,y,7,(B,BLACK,BLACK,BLACK,C,I,B))
            for t in range(-10,11):
                lay(s,x+t,y+7,z+q*9,C if t%5 else O)
            for t in range(-8,9):
                lay(s,x+q*11,y+7,z+t,B if t%4 else C)
        work=(CRAFT,SMITH,ANVIL,MAP,BOOK)[i]
        for v in (-5,1,5):
            for u in range(2,8):
                a,b=x+u,z+v
                if i==3:
                    s.stack(a,b,stair("dark_oak","south") if v!=-5 else W,y=y)
                elif i==4:
                    column(s,a,b,y,4 if v==-5 else 1,(BOOK if v==-5 else MAP,BOOK,W,BOOK))
                else:
                    lay(s,a,y,b,work if u in (3,6) else W)
                    if u in (2,5):
                        s.put(a,y+1,b,I if i==0 else "emerald_block" if i==1 else ANVIL)
        for u in range(-7,-2):
            column(s,x+u,z-7,y,4,(B,C,BLACK,W))
        plaque(s,x-5,y+2,z-6,"/第"+"一二三四五"[i]+"层/"+levels[i],"south","birch")
        s.goal(x,z,y)


    flights(s,x-8,z-4,4,8)
    for q in S:
        for j in (-4,0,4):
            column(s,x+11*q,z+j,0,42,(B,BLACK,C,BLACK,BLACK,BLACK,I,C))
        for k in range(-7,8):
            line(s,(x+9*q,39,z+k),(x+4*q,43,z+k),DARK)
        for t in (5,9):
            a=x+q*t
            column(s,a,z+8,37,10 if t==5 else 7,(B,C,B,I))
    for u in range(-9,10):
        y=43-max(0,abs(u)-4)
        for v in range(-8,9):
            b=C if v%7==0 else DARK
            column(s,x+u,z+v,y,2,(b,slab("deepslate_tile")))
    # A brass gear framing the guild hammer.
    for u in range(-7,8):
        for v in range(-7,8):
            d=hypot(u,v)
            if 4.7<d<6.4 or 6<d<=7 and abs(sin(6*atan2(u,v)))<.6:
                column(s,x+u,z+9,27+v,1,I,True)
                lay(s,x+u,27+v,z+10,C)
    for u in range(-3,4):
        column(s,x+u,z+10,28,3,(B,I,B),True)
    column(s,x,z+10,21,8,(LOG,W,T),True)
    for u in range(-4,5):
        column(s,x+u,z+9,5,2,(W,C),True)
    plaque(s,x,5,z+10,"/铁匠协会","south","birch")
    s.repairs.append(("smiths guild",x,0,z))
