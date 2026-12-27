"""Octagonal glass pagoda, switchback stairs, two clan seats and the approach gardens."""
from form import *
from pastoral import orchard

COLOURS=("red","orange","yellow","lime","cyan","blue","purple")
GLASS=tuple(t+"_stained_glass" for t in COLOURS)
ORIGINAL=ADORN|set(GLASS)|{"white_carpet","sea_lantern","shroomlight","glass",
                          "smooth_quartz_slab","end_rod","purpur_block","amethyst_block",
                          "waxed_oxidized_cut_copper","blockus:marble_slab"}


def octant(x,z):
    return max(abs(x),abs(z),.7071*(abs(x)+abs(z)))


def level(s,i):
    r=13-i
    h=7*i
    tint=GLASS[i]
    for x in range(-r-5,r+6):
        for v in range(-r-5,r+6):
            d=octant(x,v)
            z=v-49
            if d>=r+5:
                continue
            # Remove the old solid glass drum. Retain the seven dedicated ground displays.
            for j in range(7):
                if not i and d<9 and (x or v) and j<4 and v>=-8 and not (abs(x)<=5 and -4<=v<=2):
                    continue
                if h+j==0 and d<9 and not (abs(x)<=5 and -4<=v<=2):
                    continue
                b="air"
                if r-.9<=d<=r:
                    b=QP if (abs(x)+abs(v))%5==0 else (G if j in (0,5) else tint)
                    if j==3 and abs(abs(x)-abs(v))<2:
                        b=L
                    if not i and abs(x)<=2 and v>0 and j<=4:
                        b="air"
                if j==6 and d<=r:
                    b="birch_planks" if d<r-1 else D
                    if abs(x)==4 or abs(v)==4:
                        b=M
                    if abs(x)==4 and abs(v)==4:
                        b=L
                lay(s,x,h+j,z,b,ORIGINAL)
            # Each eave starts at a solid ring beam and projects four blocks.
            if r<=d<r+4.1:
                a=atan2(x,v)
                horn=round(1.9*abs(cos(4*a))**10)
                depth=int(d-r)
                y=h+6-depth//2+(horn if depth>=2 else 0)
                b=G if depth>=3 or abs(cos(4*a))>.98 else JADE if i%2 else D
                for j in range(min(h+6,y),max(h+6,y)+1):
                    lay(s,x,j,z,b if j==y else W)
                if depth==3 and abs(sin(4*a))<.10:
                    lay(s,x,y+1,z,tint)
                    lay(s,x,y+2,z,L)
                if depth==2 and abs(sin(4*a))<.12:
                    lamp(s,x,min(y,h+6)-1,z,1)
    for j in range(8):
        a=j*tau/8
        x,z=round(r*sin(a)),-49+round(r*cos(a))
        if j==0 and i==0:
            continue
        column(s,x,z,h,6,(M,G,QP,QP,O,G),True)
        u,v=round((r+3)*sin(a)),-49+round((r+3)*cos(a))
        path(s,[(x,h+3,z),(u,h+5,v),(u,h+8,v)],G,True)
        lay(s,u,h+9,v,L)
    if i:
        # Each tier has a different use and view to the south.
        work=(CRAFT,BOOK,MAP,NOTE,SMITH,BOOK,A)[i]
        for q in S:
            for v in (1,2,3):
                x=q*(r-3)
                column(s,x,-49+v,h,2 if v!=2 else 1,
                       (work if v==2 else W,LAMP if v==3 else slab("birch")),True)
        s.rosette(0,-46,2,G,tint,L,h,7)


def switchback(s):
    # Seven risers per flight. The deep horizontal landing is shared by adjacent runs.
    for i in range(6):
        d=1 if i%2==0 else -1
        y=i*7
        z=-53 if d>0 else -51
        for x in (-5,-4,4,5):
            for v in range(-53,-48):
                lay(s,x,y+6,v, M)
        for j in range(7):
            x=d*(j-3)
            for v in (z,z+1):
                for k in range(7):
                    m=stair("quartz","east" if d>0 else "west") if k==j else D if k<j else "air"
                    lay(s,x,y+k,v,m,ORIGINAL)
                for k in (7,8,9):
                    lay(s,x,y+k,v,"air",ORIGINAL)
        for x in range(-3,4):
            for v in (z,z+1):
                if x*d<-1:
                    lay(s,x,y+6,v,Q)
        s.goal(4*d,-52,y+7)


def gardens(s):
    for q in S:
        # A reflective koi mosaic flanks the jade processional path.
        for x in range(8,29):
            for z in range(-30,-9):
                d=((x-18)/10)**2+((z+20)/9)**2
                if d>1.1:
                    continue
                if d>.88:
                    b=MOSS
                    if (x+z)%3==0:
                        s.stack(q*x,z,AZ)
                elif abs(x-17-round(4*sin(z*.5)))<2:
                    b="orange_terracotta" if z%4 else G
                else:
                    b=JADE if (x-z)%3 else "cyan_concrete"
                s.floor(q*x,z,b)
        for z in (-29,-12):
            for x in (10,25):
                orchard(s,q*x,z,6,"cherry_leaves[distance=7,persistent=true,waterlogged=false]")
        for j in range(7):
            z=-34+j*4
            column(s,6*q,z,0,4,(M,G,GLASS[j],L),True)
            lay(s,6*q,4,z,slab("dark_prismarine"))
        # A separate sword and bone seat either side of the clan chair.
        for x in range(3,6):
            column(s,q*x,-55,0,4,(W,W,M if q>0 else I,G),True)
            lay(s,q*x,0,-54,stair("dark_oak","north"))
        for z in (-54,-55):
            column(s,q*7,z,0,5,(Q,D,tint(q),G,L),True)
    for x in range(-2,3):
        column(s,x,-57,0,5,(W,W,JADE if x==0 else W,M,G),True)
        lay(s,x,0,-56,stair("dark_oak","north"))
    for x in range(-20,21):
        for z in range(-4,5):
            y=12+abs(x)//11-abs(z)//2
            lay(s,x,y,z,JADE)
            lay(s,x,y-1,z,G if x%5==0 else D)
        if x%5==0 and abs(x)>6:
            column(s,x,0,0,12,(M,G,QP,QP,QP,L),True)
    for x in range(-2,3):
        column(s,x,-36,6,2,(D,W),True)
    plaque(s,0,7,-35,"/七宝琉璃宗")


def tint(side):
    return "bone_block[axis=y]" if side>0 else I


def build(s):
    for i in range(7):
        level(s,i)
    gardens(s)
    switchback(s)
    crown(s,0,-49,49,4,G,D,L)
    column(s,0,-49,64,6,(G,L,A,G,L,G),True)
    s.goal(0,-47,42)
