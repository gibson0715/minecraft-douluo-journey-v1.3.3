"""Processional stair, exterior, nave and elders' apse."""
from form import *

CRESTS = (
    ["....x....","...xox...","...xox...","...xox...","...xox...","x..xox..x",".xxxoxxx.","....x....","...xox..."],
    [".........",".xxxxxxx.","xoxxxxxox","xoxxxxxox",".xxxxxxx.","....x....","....x....","....x....","...xox..."],
    ["....o....","o...x...o","x..xxx..x","xx.xox.xx","xxxxxxxxx",".xxxoxxx.",".xxxxxxx.",".xoxxxox.","........."],
    ["...xxx...","...xox...","...xxx...","..xxxxx..",".xxox....",".x.xxx...","...xx....","..xx.....","..x......"],
    [".x...x...",".xxxxx..x","xxoxxxxxx","xxxx...xx","...xxxx..","..x...xx.","...o..xx.","....xxx..","..xx....."],
    ["....x....",".xx.x.xx.",".x.xxx.x.","..xxoxx..","xxxoooxxx","..xxoxx..",".x.xxx.x.",".xx.x.xx.","....x...."],
)


def medal(s,x,y,z,k):
    for u in range(-6,7):
        for v in range(-6,7):
            d=hypot(u,v)
            if d<=6.4:
                for w in range(max(1,z-3),z):
                    lay(s,x+u,y+v,w,INK if d<5.5 else DARK)
                lay(s,x+u,y+v,z,M if d>5.5 else D if k%2 else INK)
            if abs(u)<=4 and abs(v)<=4:
                c=CRESTS[k][4-v][4+u]
                if c!=".":
                    lay(s,x+u,y+v,z+1,O if c=="o" else G)
    for q in S:
        lay(s,x+6*q,y,z+1,L)
        lay(s,x,y+6*q,z+1,L)


def climb(s):
    # Continuous from world y=71 to y=99, overlapping surveys split at z=971.
    high=s.key=="jiaohuang"
    for j in range(45 if high else 0,70 if high else 45):
        z=(124 if high else -26)-j
        y=-1+(28*j)//69-(29 if high else 0)
        step=j<69 and 28*(j+1)//69>28*j//69
        for x in range(-10,11):
            t=abs(x)
            lay(s,x,y-1,z,Q)
            lay(s,x,y,z,D if t in (6,9) else M if t==5 else L if t==8 and j%5==0 else Q)
            lay(s,x,y+1,z,stair("dark_prismarine" if t==6 else "quartz","north") if step else "air")
            lay(s,x,y+2,z,"air")
        for q in S:
            column(s,11*q,z,y,3,(M,D if j%5 else G,slab("quartz")),True)
            if j%10==4:
                stonepier(s,12*q,z,y,6,M,QP,G,O)
                crown(s,12*q,z,y+6,1,Q,G,L)
    if high:
        for i in range(-10,11):
            lay(s,i,-1,6,stair("quartz","north"))
        s.goal(0,48,-1)
    else:
        for q in S:
            for z in (-20,-10):
                stonepier(s,10*q,z,-1,7,Q,QP,G,L)
                crown(s,10*q,z,6,1,G,G,L)
            vault(s,10*q,-15,5,5,3,G,D,True)
        s.goal(0,-40,6)


def angel(s):
    for z in (-64,-63,-62):
        for dx in range(-6,7):
            h=11-max(0,abs(dx)-2)
            for y in range(2,h+1):
                lay(s,dx,y,z,M if y==h else D if y==h-1 or not dx else Q)
    for q in S:
        for slope,length,base in ((.83,15,22),(.18,18,21),(-.53,15,20)):
            for t in range(16):
                u=round(3+(length-3)*t/15)
                y=base+round(slope*(u-3)+1.1*sin(t*.3))
                depth=max(2,round(4.5-t/6))
                if t:
                    line(s,(q*prev,yy,-62),(q*u,y,-62),G,True)
                prev,yy=u,y
                for v in range(-depth,2):
                    m=G if v==1 else O if v==0 and t%3==0 else M if v==-depth else Q
                    lay(s,q*u,y+v,-62,m)
                    if t%3!=2 and v<=0:
                        lay(s,q*u,y+v,-61,slab("quartz") if v==-depth else Q)
            line(s,(q*length,yy,-62),(q*(length+3),yy+(3 if slope>.4 else -3 if slope<0 else 0),-62),G,True)
    ring(s,0,28,-63,6,G,True,True)
    ring(s,0,28,-63,5,O,True,True)
    for y in range(11,26):
        r=4-(y-11)//2 if y<17 else 1 if y<21 else 3 if y<=23 else 1
        for x in range(-r,r+1):
            for z in (-62,-61,-60):
                lay(s,x,y,z,G if x==0 or y in (11,18,23) else M if abs(x)==r and y<18 else Q)
    for i in S:
        path(s,[(3*i,23,-60),(4*i,21,-59),(2*i,20,-58),(i,20,-58)],G,True)
        path(s,[(2*i,29,-61),(2*i,26,-61),(3*i,23,-62)],G,True)
    for x in (-1,0,1):
        column(s,x,-61,25,5,(Q,Q,Q,G,G),True)
        column(s,x,-60,25,4,(Q,M if x else Q,Q,G),True)
    column(s,0,-58,11,13,(QP,Q),True)
    line(s,(-2,19,-58),(2,19,-58),G,True)
    lay(s,0,19,-57,L)
    line(s,(0,11,-58),(0,11,-62),G,True)
    for x in range(-3,3):
        for z in range(-56,-52):
            for y in range(4,9):
                b="air"
                if z==-56:
                    b=D if abs(x+.5)==2.5 or y==8 else "red_wool"
                elif z in (-55,-54) and y==4:
                    b="red_wool"
                elif z<=-54 and y==5 and x in (-3,2):
                    b=G
                lay(s,x,y,z,b)
        column(s,x,-56,9,round(3-abs(x+.5)*.9),G,True)
    for x in (-4,3):
        column(s,x,-55,4,6,(M,G,O,G,Q,G),True)


def galleries(s):
    for q in S:
        for z in range(-54,-19):
            for t in range(18,24):
                x=t*q
                if t<=19 and z>=-27:
                    j=-20-z
                    column(s,x,z,0,j,(M,Q),True)
                    lay(s,x,j,z,stair("quartz","north"))
                else:
                    lay(s,x,7,z,D if t in (18,23) else Q)
                    if t==18:
                        lay(s,x,8,z,fence("dark_oak","ns") if z%5 else G)
                        if z%5==0:
                            lay(s,x,9,z,LAMP)
            if (z+21)%6==0 and z<=-27:
                stonepier(s,22*q,z,0,8,M,QP,G,L)
            if z in (-50,-41,-32):
                for u in (-2,-1,0,1,2):
                    column(s,23*q,z+u,8,4,(W,BOOK,BOOK,W),True)
                column(s,22*q,z,8,2,(MAP,LAMP),True)
            if z in (-54,-20):
                for j in range(18,24):
                    if z==-54 or j>19:
                        lay(s,j*q,8,z,slab("quartz"))
        for z in (-54,-42,-29,-17):
            for j in range(13,18):
                lay(s,q*j,12,z,G)
                lay(s,q*j,13,z,Q)
            for dx in (-1,1):
                for y in (3,10,14,22,30):
                    lay(s,(-16 if q<0 else 15)+dx,y,z+1,G)
        for z in (-56,-43,-30,-17):
            lancet(s,24*q,z,11,21,G,WAVE,O,True)
        s.goal(q*20,-43,8)
    for z,spring,rise in ((-54,15,15),(-42,14,11),(-29,14,15),(-17,13,10),(-10,15,14)):
        vault(s,0,z,15,spring,rise,D,M,paint=True)
        for q in S:
            vault(s,0,z+q,15,spring,rise-1,Q,INK)
            for t in range(1,8):
                u=15-t
                v=spring+round(rise*sqrt(1-(u/15)**2))
                lay(s,u*q,v-1,z,G)
                if t==5:
                    lamp(s,u*q,v-2,z,3,O)
            for j in range(2):
                x=q*(13+j)
                column(s,x,z,0,spring+1,QP,True)
                for h in (0,2,spring-1,spring):
                    lay(s,x,h,z,G if h else M)
    for q in S:
        for z in (-60,-48,-36,-24):
            x=26*q if q<0 else 25*q
            stonepier(s,x,z,-1,40,Q,QP,G,O)
            for j in range(3):
                u=x+j*q
                h=25-j*6
                column(s,u,z,-1,h+1,Q,True)
                column(s,u,z,h,2,(G,slab("quartz")),True)
            crown(s,x,z,39,2,Q,G,L)
            lancet(s,x+q,z+6,6,24,G,WAVE,L,True)
            vault(s,x,z+6,6,24,9,G,D,True,True)
        for z in (-61,-48,-35,-22):
            for t in range(3,26):
                y=42+round((25-t)*.83)
                column(s,q*t,z,y-2,4,(G,Q,G,slab("quartz")),True)


def facade(s):
    # Two 30-block cast doors swing past 90 degrees, exposing the approach
    # to both upper aisles. The stiles follow an oblique 10:4 footprint.
    for side in S:
        for i in range(11):
            x=side*(12+i)
            z=3+round(.4*i)
            for y in range(30):
                rim=i in (0,10) or y in (0,29)
                strap=y in (1,10,19,28)
                face=OLD_GOLD if rim else BRASS if strap else BLACK
                if i==0 and y in (4,15,25):
                    face=PIN
                elif min(i,10-i)==1 and strap:
                    face=O
                elif i in (0,10) and y in (2,9,11,18,20,27):
                    face=G
                elif not (strap or rim):
                    k=min(2,(y-2)//9)+(3 if side>0 else 0)
                    mark=CRESTS[k][8-(y-2)%9][i-1]
                    face=G if mark=="o" else BRASS if mark=="x" else BLACK
                lay(s,x,y,z-1,OLD_GOLD if rim or strap else B)
                lay(s,x,y,z,face)
            for w in (z-1,z):
                lay(s,x,-1,w,M)
        column(s,11*side,2,0,30,BRASS,True)
        column(s,12*side,1,0,30,OLD_GOLD,True)
        for h in (1,10,19,28):
            line(s,(11*side,h,2),(11*side,h,3),G,True)
        # Folded-back leaves stop just short of the gilded temple columns.
        for x,h in ((25,42),(32,39)):
            colonnade(s,x*side,2,0,h)
        vault(s,side*28,2,4,31,7,M,G,paint=True)
        lancet(s,side*28,1,3,30,G,WAVE,O)
    climb(s)
    parvis(s)
    assert s.get(12,4,3)==PIN


BRASS=C
OLD_GOLD="waxed_exposed_cut_copper"
PIN="chiseled_polished_blackstone"


def colonnade(s,x,z,y,h):
    # Alternating shadow flutes and raised gold ribs. Sloping plinths face
    # away from the shafts. The same section is shortened in the side aisles.
    for u in range(-2,3):
        for v in range(-2,3):
            d=abs(u)+abs(v)
            if d>3:
                continue
            for j in range(h):
                outer=max(abs(u),abs(v))==2
                if outer and j not in (0,1,h-2,h-1):
                    continue
                if j==0 or j==h-1:
                    b=M if d>2 else Q
                elif outer:
                    face=("west" if u>0 else "east") if abs(u)==2 else ("north" if v>0 else "south")
                    b=(stair if j==1 else inverse)("quartz",face)
                elif j in (2,h-4):
                    b=G
                elif j in (3,h-3):
                    b=O if d==1 else M
                elif d==2:
                    b=QP
                else:
                    b=G if v==1 or d==0 else M
                lay(s,x+u,y+j,z+v,b)
    for height in (4,h-5):
        lay(s,x,y+height,z+2,BRASS)
        lay(s,x,y+height,z+3,O)
        for u in S:
            lay(s,x+u,y+height,z+2,G)


def parvis(s):
    # Broaden the worn first tread below the opened doors. The protected
    # quest point at (+5,0,5) keeps its own step down at z=6.
    for q in S:
        for u in range(8,26):
            top=5 if u==8 else 6 if u==9 else 7 if u==10 else 8
            for z in range(6,top+1):
                lay(s,q*u,-1,z,M if z==top else Q)
            lay(s,q*u,-1,top+1,stair("quartz","north"))
    # The inlaid spear point opens into a six-feathered procession carpet.
    for z in range(9,55):
        for x in range(-16,17):
            u=abs(x)
            v=z-32
            d=2*u+abs(v)
            if u>10 and not (25<=z<=39):
                continue
            if s.get(x,-2,z)=="air":
                continue
            b="blockus:marble_tiles" if u<=6 else "blockus:limestone_tiles"
            if u in (5,9):
                b=D if u==5 else M
            elif u in (6,10):
                b=G if z%7==0 else O if z%7==1 else M
            if d<=20:
                b=D if d>=19 else G if d>=17 else Q
                if abs(v)+4*u<=15:
                    b=O if u==0 and abs(v)<=3 else G if abs(v)+4*u>=11 else D
            for j in (-1,0,1):
                if 5<=u<=(15-abs(j)*2) and abs(v-3*j+(u-8)*.45)<1.0:
                    b=G if u<8 else D if u<13 else BRASS
            lay(s,x,-2,z,b)
    for q in S:
        z=42
        x=11*q
        for u,v in ((-1,0),(1,0),(0,-1),(0,1)):
            column(s,x+u,z+v,-1,3,(M,QP,slab("quartz")),True)
            lay(s,x+u,4,z+v,inverse("quartz","east" if u<0 else "west" if u else "south" if v<0 else "north"))
            column(s,x+u,z+v,5,2,(G,O),True)
        column(s,x,z,-1,10,(Q,G,QP,QP,D,M,O,SUN,O,G),True)
        lay(s,x,9,z,slab("quartz"))
        for u,z in ((16,10),(12,32),(17,37),(8,12),(14,47)):
            s.goal(q*u,z,-1)


def rebuild(s):
    if s.key=="wuhun_city":
        climb(s)
        avenue(s)
    else:
        lanterns(s)
        angel(s)
        galleries(s)
        chandeliers(s)
        gables(s)
        facade(s)
        court(s)

INK="blue_terracotta"
LAPIS="lapis_block"
NIGHT="blue_concrete"
CATHEDRAL=ADORN|{"white_stained_glass","prismarine","blue_stained_glass","dark_prismarine"}


def lanterns(s):
    # Strip the old suspended luminous planes before carrying the new roof on ribs.
    for key in ("chain","sea_lantern"):
        for j,k,i in zip(*np.nonzero(s.volume==s.palette.index(key))):
            x,y,z=int(i)-80,int(j)-16,int(k)-80
            if abs(x)<=14 and -56<=z<=-3 and 10<=y<=39 and (key=="chain" or y<=14):
                lay(s,x,y,z,"air")
    # Faceted night sky. Barrel vault expands to a high, eight-ribbed dome over the crossing.
    for x in range(-23,24):
        for z in range(-62,-6):
            v=z+36
            a=abs(x)
            d=hypot(x,v)
            arc=round(15+21*sqrt(max(0,1-(a/23.5)**2)))
            radius=19
            roof=round(28+19*sqrt(max(0,1-(d/radius)**2)))
            vault_y=max(roof,arc) if d<radius else arc
            if d<6:
                vault_y=47
            for y in range(36,vault_y):
                if d<radius:
                    lay(s,x,y,z,"air",CATHEDRAL)
            rib=abs(sin(4*atan2(x,v)))*d<1.9
            for y in range(vault_y,41 if vault_y<=40 else vault_y+2):
                hue=INK if y==vault_y else DARK
                if d<17:
                    hue=BLACK if y>vault_y else NIGHT
                    if d<6:
                        hue=O if d<1.6 or d>4.9 else SUN if rib else L
                    elif d<7.2 or 13<d<14 or rib:
                        hue=M if d<7.2 else D if d>13 else LAPIS
                    elif y==vault_y and (x*137+v*823)%29==6:
                        hue=P
                elif (a in (13,18,22) or (z+3)%12 in (0,1)) and y==vault_y:
                    hue=D if a!=18 else Q
                elif (x*23+z*11)%59==4:
                    hue=O
                lay(s,x,y,z,hue,CATHEDRAL)
    for i in range(8):
        a=i*tau/8
        pts=[(round(r*sin(a)),round(27+19*sqrt(1-(r/19)**2)),-36+round(r*cos(a))) for r in range(6,18)]
        path(s,pts,M,True)
    for r,y in ((6,45),(13,40),(14,39)):
        ring(s,0,y,-36,r,G if r==6 else D,paint=True)


def chandeliers(s):
    for q in S:
        for z in (-49,-36,-23,-12):
            x=8*q
            top=next(y for y in range(14,53) if s.get(x,y,z) not in SOFT)
            column(s,x,z,13,top-13,CHAIN,True)
            column(s,x,z,11,5,(P,M,INK,O,D),True)
            for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
                line(s,(x,13,z),(x+u*2,13,z+v*2),D,True)
                column(s,x+u*2,z+v*2,12,4,(O,M,G,SUN),True)
                line(s,(x+u*2,14,z+v*2),(x,18,z),CHAIN)
            ring(s,x,13,z,3,G,paint=True)


    # Leaded paired lancets. Set their glass through both layers of the thick original walls.
    for q in S:
        for z in (-55,-43,-31,-19):
            for u in range(-4,5):
                for j in range(19):
                    d=abs(u)
                    if j>18-d:
                        continue
                    frame=(j in (0,1,18-d) or d in (0,4))
                    motif=abs(j-10)+d
                    glass=SUN if motif==4 else WAVE if motif<4 else BLUE if (u+j//3)%3 else "cyan_stained_glass"
                    for t in range(24,28):
                        x=(t if q<0 else t-1)*q
                        b=Q if frame else L if motif==3 and t==25 else glass
                        if frame and t==24 and d==0 and j%5==0:
                            b=G
                        lay(s,x,j+12,z+u,b,CATHEDRAL)
            for t in S:
                column(s,23*q,z+5*t,9,18,(M,QP,QP,QP,D,QP),True)
            vault(s,23*q,z,5,25,6,M,D,True,True)
        # Inlaid processional lane and low blue dados beneath the courts.
        for z in range(-50,-4):
            for u in range(5,15):
                b=D if u in (5,14) else DARK if u<8 else "polished_deepslate"
                if u==6 and z%6 in (0,1):
                    b=M if z%6 else O
                if u in (10,11) and z%4==0:
                    b=D
                lay(s,u*q,-1,z,b,CATHEDRAL)
        for u in range(6,14):
            for v in range(3,29):
                d=hypot(u,v-16)
                if d>15:
                    continue
                b=INK if d<12 else D
                if abs(d-12)<.5 or (v-4)%8==0 and u==9:
                    b=G if u%4 else O
                lay(s,u*q,v,-64,b,CATHEDRAL)


def gables(s):
    # Open the original paired marble walls all the way to the archivolt.
    # Below the lintel this is a straight walk, even at either outside edge.
    for x in range(-10,11):
        a=abs(x)
        for z in range(-4,2):
            for y in range(30):
                if s.get(x,y,z)!="air" and not (y==0 and s.get(x,y,z)=="red_carpet"):
                    lay(s,x,y,z,"air",CATHEDRAL)
        for z in (-4,-2,0):
            for y in range(30,40):
                if (y-30)**2+a*a>100:
                    continue
                r=hypot(y-30,x)
                arc=abs(sin(5*atan2(y-30,x)))*r
                pane=SUN if arc<1.1 or r<3 else WAVE if r<8 else BLUE
                if z==-2:
                    pane=O if arc<1.2 or r<3 else L
                elif z==0 and (arc<.55 or r<1):
                    pane=G
                lay(s,x,y,z,pane,CATHEDRAL)
                lay(s,x,y,z+1,"air",CATHEDRAL)
    for q in S:
        for z in range(-4,2):
            for y in range(30):
                b=G if y in (1,27) else QP if z%2 else D if z==-2 else M
                if z==-2 and y in (3,8,13,18,23):
                    b=O
                lay(s,q*11,y,z,b,CATHEDRAL)
        for u in (14,21):
            for z in (-1,0):
                column(s,q*u,z,0,30,QP,True)
        # A recessed loggia behind the open leaves. Arch-shaped gilt mouldings
        # and glass are visible over the top rails from the staircase.
        for u in range(12,33):
            for y in range(30):
                b=M if y<2 or y==29 else D if u%6==0 else INK
                lay(s,q*u,y,0,b)
    for x in range(-32,33):
        a=abs(x)
        height=max(35,60-round(.8*a))
        for y in range(30,height+1):
            r=hypot(a,y-30)
            if r<=10:
                continue
            base=INK if y>44 else D
            if a>=19:
                base=M if (a-19)%6 in (0,1) else DARK
            if y in (42,44) or y>=height-1:
                base=G if y==44 or y==height else Q
            for z in (-1,0):
                lay(s,x,y,z,base,CATHEDRAL)
        if a<=21:
            for y in range(2):
                column(s,x,1+y,height-1,2,(Q,G if y==0 else slab("quartz")),True)
    # A single composition. Six feathered ribs fan out from an elongated
    # amber keystone instead of superimposing repeated circular crests.
    for q in S:
        for i,(start,end,top) in enumerate(((45,17,46),(46,12,50),(47,7,54))):
            for j in range(1,end+1):
                x=q*j
                y=round(start+(top-start)*j/end-sin(j/end*tau/2)*2)-1
                for v in range(4):
                    b=G if v==3 else O if v==2 and (j+i)%4==0 else Q if v else M
                    lay(s,x,y+v,2,b)
                if j%2==0:
                    lay(s,x,y+1,3,slab("quartz"))
        for u in (16,22,29):
            for j in range(3):
                height=46-round(abs(u-14)*.5)-j*2
                column(s,(u+j)*q,1,30,height-30,(QP if j!=1 else G),True)
                column(s,(u+j)*q,1,height,3,(M,O,slab("quartz")),True)
        for z in (1,2):
            line(s,(0,43,z),(q*18,43,z),M if z==1 else G,True)
    for y in range(39,58):
        r=max(0,round(3*(1-abs(y-47)/9)))
        for x in range(-r,r+1):
            line(s,(x,y,1),(x,y,3),D if abs(x)<r else G,True)
            if abs(x)<r:
                lay(s,x,y,4,O if x==0 else SUN)
    for z in range(-4,3):
        line(s,(-11,30,z),(11,30,z),M if z%2 else G,True)
    for z,r in ((-4,11),(0,11),(1,12),(2,13)):
        vault(s,0,z,r,30,r,G if z in (-4,2) else Q,M if z!=1 else D,paint=True)
    for x in (-8,-4,0,4,8):
        lamp(s,x,29,-1,4-abs(x)//4)


def court(s):
    # Move the arcades out of the sightline of the six lower relief panels.
    for q in S:
        basin(s,q*18,-1,23,3,M,Q,L,WAVE,D)
        for x,z in ((24,12),(17,30),(19,41),(30,34),(41,4),(48,4),(37,4)):
            clipped(s,x*q,-1,z,7+(x%3))
        for z in (16,27,38):
            colonnade(s,q*23,z,-1,12)
            for u in (-1,1):
                column(s,q*23+u,z,11,2,(M,G),True)
            if z>16:
                for dz in (-6,-5):
                    vault(s,q*23,z+dz,6,6,5,G if dz==-6 else Q,Q,True,True)
                for u in (-2,2):
                    vault(s,q*23+u,z-5,6,7,5,M,D,True,True)
        for z in range(15,40):
            for u in range(-3,4):
                x=q*23+u
                top=16-abs(u)
                column(s,x,z,12,top-11,D if u else G,True)
                lay(s,x,top+1,z,slab("quartz") if abs(u)==3 else
                    G if not u else stair("dark_prismarine","west" if u>0 else "east"))
            if z in (16,27,38):
                column(s,23*q,z,18,3,(O,G,slab("quartz")),True)
            if z in (20,32):
                for u in (-3,3):
                    lamp(s,q*23+u,11,z,3)
        # Slender flying buttresses return the weight to three fluted piers.
        for z in (-14,-8,-2):
            for t in range(4):
                path(s,[((31+t)*q,29+t,z),((43+t)*q,36+t,z),((48+t)*q,46+t,z)],M if t==0 else D)
            path(s,[(30*q,30,z),(37*q,42,z),(48*q,44,z)],Q)
            for i in range(3):
                x=38+4*i
                line(s,(x*q,33+2*i,z),(x*q,42+i,z),QP,True)
                lay(s,x*q,41+i,z,G)
            stonepier(s,49*q,z,-1,46,M,QP,D,O)
            crown(s,49*q,z,45,3,INK,G,O)


def avenue(s):
    for q in S:
        basin(s,q*26,0,0,6,D,M,L,WAVE,G)
        for z in range(-33,32,10):
            for u in (16,36):
                clipped(s,q*u,0,z,8+int(u>20))
        for z in range(-29,32):
            for u in (14,15,17,34,35,37):
                if abs(z)>4 and abs(z+22)>3 and abs(z-18)>2:
                    s.floor(q*u,z,Q if u%2 else D)
                    if u in (15,35) and z%5:
                        s.stack(q*u,z,AZ)
        for i,z in enumerate((-34,-22,-10,2,14,26,38)):
            x=q*32
            stonepier(s,x,z,-1,16,D,QP,M,L)
            if i%2==0:
                crown(s,x,z,15,2,INK,D,O)
            if i:
                vault(s,x,z-6,6,8,5,M,D,True)
                for u in range(-2,3):
                    for v in range(z-12,z+1):
                        lay(s,x+u,15,v,D if abs(u)!=2 else Q)
                lamp(s,x,12,z-6,3)
        for i,z in enumerate((-34,-10,14)):
            medal(s,q*32,21,z,i+(3 if q>0 else 0))
        s.goal(30*q,8,0)
