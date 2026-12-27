"""Court of the swan, court of the tiger and the mountain college."""
from form import *

LACQUER="red_terracotta"
SCARLET="red_concrete"
IVORY="smooth_sandstone"
EMBER="yellow_terracotta"
NIGHT="purple_concrete"
GILT="waxed_cut_copper"
PALACE=ADORN|{"end_stone_brick_stairs","red_nether_bricks","purple_concrete","purple_carpet",
              "dark_prismarine","sandstone","red_wool","smooth_quartz_slab","black_concrete",
              "blockus:chiseled_limestone","dark_oak_fence","birch_planks","orange_terracotta"}


def hip(s,x,z,w,d,y,roof,edge,beam,crest):
    # Hip rises inward, flattened pitch at its lower sweep and a lifting horn at each corner.
    for i in range(-w,w+1):
        for j in range(-d,d+1):
            u,v=w-abs(i),d-abs(j)
            inset=min(u,v)
            pitch=(inset*2)//3
            horn=max(0,4-max(u,v)) if min(u,v)<=1 else 0
            h=y+pitch+horn
            b=edge if not inset or u==v else crest if inset==min(w,d) else roof
            lay(s,x+i,h,z+j,b,PALACE)
            lay(s,x+i,h-1,z+j,beam if inset<2 else roof,PALACE)
            if horn:
                column(s,x+i,z+j,y-1,h-y,beam,True)
            if u==v:
                lay(s,x+i,h+1,z+j,slab("dark_prismarine") if roof==D else slab("deepslate_tile"))
                if u==0:
                    column(s,x+i,z+j,h+1,2,(crest,O),True)
    line(s,(x-max(0,w-d)-2,y+min(w,d)*2//3+1,z),(x+max(0,w-d)+2,y+min(w,d)*2//3+1,z),crest,True)


def bracket(s,x,y,z,beam,panel,trim):
    for j in range(4):
        for u in range(-j,j+1):
            for v in range(-j,j+1):
                if not (u and v) or abs(u)+abs(v)<=j:
                    lay(s,x+u,y+j,z+v,beam if abs(u)+abs(v)<j else panel if j%2 else trim,PALACE)


def sky(s):
    # Two courtyards had solid, single-layer ceilings at Y+8 and Y+12.
    east=s.key=="tiandou_palace"
    h=8 if east else 12
    plate=EMBER if east else NIGHT
    for w,u in zip(*np.nonzero(s.volume[h+16]==s.palette.index(plate))):
        x,z=int(u)-80,int(w)-80
        a=abs(x+.5)
        if east:
            open_air=10<=z<41 and a<43 or 21<=z<41 and a<57 or 37<a<56 and -47<z<-12 or 37<a<43 and -12<=z<10
        else:
            open_air=-26<z<-10 and a<40 or 25<a<41 and -55<z<-26
        if open_air and all(s.original(x,h+j,z)=="air" for j in (-1,1)):
            lay(s,x,h,z,"air")
    s.repairs.append(("courtyard",h,plate))


def chamber(s):
    for x in range(-31,31):
        for z in range(-29,3):
            t=abs(x)
            if t<=16:
                for y in range(8,15):
                    lay(s,x,y,z,"air",PALACE)
                y=14+int(t<12)
                coffer=(x+1)%8 in (0,1) or (z+2)%8 in (0,1)
                b=W if coffer else LACQUER
                if t<7 and abs(z+14)<7:
                    r=hypot(x,z+14)
                    b=GILT if r<6 else W
                    if 3.5<r<4.5:
                        b=O
                    if r<=2:
                        b=O if r<1.5 else R
                lay(s,x,y,z,b,PALACE)
                if coffer or t==16:
                    lay(s,x,y-1,z,LOG,PALACE)
            else:
                lay(s,x,8,z,W if t!=17 else LOG,PALACE)
                if t==17:
                    lay(s,x,9,z,fence("dark_oak","ns") if z%4 else R)
                    if z%4==0:
                        lay(s,x,10,z,LAMP)
                for y in range(9,14):
                    if t>17:
                        lay(s,x,y,z,"air",PALACE)
    for q in S:
        for z in (-26,-18,-10,-2):
            x=q*17
            column(s,x,z,0,14,(M,LACQUER,R,R,R,R,GILT),True)
            bracket(s,x,11,z,LOG,R,GILT)
            for j in S:
                lamp(s,x+2*j,12,z,2,O)
        for z in (-24,-19,-14,-9,-4):
            for u in (24,25,26):
                column(s,u*q,z,9,2,(MAP if u==25 else BOOK,LAMP if u==25 else slab("dark_oak")),True)
                lay(s,u*q,9,z+1,stair("dark_oak","south"))
        for j in range(9):
            z=1-j
            for a in (29,30):
                x=a*q
                for h in range(14):
                    b=stair("dark_oak","north") if h==j else W if h<j else "air"
                    lay(s,x,h,z,b,PALACE)
                if j<5:
                    lay(s,x,8,z,W,PALACE)
        s.goal(q*28,-12,9)
        for z in range(-23,2):
            for j in (5,6,7):
                lay(s,q*j,-1,z,M if j==5 else W if j==7 else GILT if z%4 else O,PALACE)
        for j in range(7):
            column(s,q*(j+3),-30,2,11-j,(W,R,SCARLET,R,O,R,W),True)
        for i in range(4):
            x=q*(5+i*2)
            line(s,(x,5,-29),(x,10-i,-29),M,True)
        for x in (3,4):
            column(s,q*x,-29,2,8,(W,R,GILT,R,R,GILT,R,O),True)
    for x in range(-2,3):
        column(s,x,-29,2,6,(W,R,SCARLET,SCARLET,R,GILT),True)
        lay(s,x,2,-28,stair("dark_oak","north"))
    ring(s,0,8,-30,4,GILT,True,True)
    ring(s,0,8,-30,3,O,True,True)
    for x in range(-4,5):
        for z in (-27,-28):
            for y in range(2,7):
                lay(s,x,y,z,stair("dark_oak","north") if z==-28 and y==2 and abs(x)<3 else "air",PALACE)
    s.goal(0,-27,2)


def swan(s):
    for q in S:
        for t in range(17):
            x=q*(t+2)
            y=26+round(12*(t/16)**1.55)
            for h in range(max(18,y-9+t//3),y+1):
                b=M if h==y else Q if t%3 or h>y-5 else IVORY
                for j in range(3):
                    lay(s,x,h,7+j,b,PALACE)
                if t%3==0 and h<y-1:
                    lay(s,x,h,10,slab("quartz") if h==max(18,y-9+t//3) else M)
            path(s,[(q*(t+1),y-1,8),(x,y,8),(x,y+1,8)],GILT,True)
            if t%3==0:
                line(s,(x,y,8),(x+3*q,y+4,8),Q,True)
        line(s,(q*17,25,8),(q*17,16,5),R,True)
        line(s,(q*12,23,8),(q*12,19,3),R,True)
    for j in (7,8,9):
        for y in range(19,28):
            a=5-abs(y-23)//2
            line(s,(-a,y,j),(a,y,j),Q,True)
        for a in (0,1):
            path(s,[(0,26,j),(-2,29,j),(-2,32,j),(1,34,j),(4,33,j),(5,32,j)],M if a else Q,True)
            path(s,[(1,26,j),(0,29,j),(-1,32,j),(2,33,j),(4,32,j)],Q,True)
        line(s,(5,32,j),(7,31,j),G,True)
        lay(s,4,33,j,BLACK)
    ring(s,0,30,5,10,GILT,True,True)
    ring(s,0,30,5,9,O,True,True)
    for q in S:
        line(s,(q*10,30,5),(q*10,30,8),GILT,True)
    line(s,(0,20,5),(0,20,8),GILT,True)
    for i in range(3):
        column(s,i-1,7,17,4,(R,R,W,Q),True)
    for z in (-15,-14,-13):
        for x in (-1,0,1):
            column(s,x,z,43,9,(D,GILT,D,D,GILT,D,GILT,O,M),True)


def vermilion(s):
    for q in S:
        for i in range(4):
            x=q*(6+9*i)
            stonepier(s,x,6,-4,18,M,R,GILT,O)
            bracket(s,x,12,6,LOG,R,M)
            for j in S:
                column(s,x+j,5,-1,13,(R,R,LACQUER),True)
            for j in (0,3,7):
                line(s,(x-1,j,7),(x+1,j,7),GILT if j else M,True)
            if i:
                for t in range(-6,-2):
                    u=x+q*t
                    column(s,u,3,1,7,(W,AMBER,SUN,W,SUN,AMBER,W),True)
                    lay(s,u,2,4,slab("dark_oak"))
                    lay(s,u,7,4,inverse("dark_oak","north"))
                lamp(s,x-q*4,6,4,2)
    for x in range(-35,36):
        a=abs(x)
        for y in range(8,14):
            b=LOG if y in (8,13) else R if a%9 in (5,6,7) else LACQUER
            if a<5:
                b=W if y in (8,12) else D
            lay(s,x,y,4,b,PALACE)
        for j in (9,13):
            lay(s,x,j,5,beam("dark_oak"))


    # Weathered ridge tiles and corner clasps follow the four pitches of the old roof.
    for x in range(-39,39):
        for z in range(-36,9):
            for y in range(16,44):
                if s.original(x,y,z) in (EMBER,"end_stone_brick_stairs") and s.original(x,y+1,z)=="air":
                    t=min(39-abs(x),22-abs(z+14))
                    if t<=1 or y in (31,42):
                        b=GILT
                    elif abs(39-abs(x)-(22-abs(z+14)))<2:
                        b=R
                    else:
                        b=D if (x if abs(x)<27 else z)%5 else JADE
                    lay(s,x,y,z,b,PALACE)
    for q in S:
        for z in (-35,8):
            for i in range(8):
                x=q*(34+i)
                y=17+i*i//8
                line(s,(x-q,y-1,z),(x,y,z),R,True)
                column(s,x,z,y-2,4,(W,R,D,GILT),True)
            crown(s,q*41,z,25,1,R,GILT,O)
        for i in range(4):
            x=q*(7+9*i)
            for z in (-32,6):
                bracket(s,x,13,z,W,D,GILT)
    hip(s,0,5,38,5,14,D,JADE,W,GILT)
    hip(s,0,-14,15,9,37,D,JADE,R,GILT)
    swan(s)
    plaque(s,0,11,5,"/太极殿","south","cherry")


def approach(s):
    for q in S:
        for z in range(6,19):
            h=-1-(z-6)//3
            for u in range(12):
                x=q*u
                for y in range(-5,h):
                    lay(s,x,y,z,M,PALACE)
                for y in range(h+1,2):
                    lay(s,x,y,z,"air",PALACE)
                lay(s,x,h,z,stair("quartz","north") if h<-1 and z%3==0 else Q,PALACE)
                if u in (6,10):
                    lay(s,x,h,z,M if u==6 else GILT)
                if u==11:
                    column(s,x,z,h,3,(Q,M,slab("quartz")),True)
        for z in range(19,39):
            for u in range(13):
                b=R if u<4 else M if u in (4,10) else Q if u<8 else LACQUER if u!=9 else O if z%4==0 else W
                lay(s,q*u,-5,z,b,PALACE)
        for z in (18,33):
            basin(s,23*q,-4,z,6,M,IVORY,O,WAVE,GILT)
        for i,z in enumerate((10,20,30,40)):
            x=q*35
            for u in S:
                stonepier(s,x+2*u,z,-5,13,M,R,W,O)
                bracket(s,x+2*u,6,z,W,GILT,R)
            if i:
                line(s,(x,7,z-10),(x,7,z),LOG,True)
                lamp(s,x,6,z-5,3)
        hip(s,q*35,25,5,17,9,D,JADE,R,GILT)
        for x in (15,30):
            for z in (12,23,28,38):
                clipped(s,q*x,-4,z,8,"cherry_leaves[distance=7,persistent=true,waterlogged=false]")
        s.goal(8*q,24,-4)


def palace(s):
    sky(s)
    chamber(s)
    vermilion(s)
    approach(s)


# Half-mask legend, mirror at the nose. Black stripes cross the cast white stone.
MASK=(
    "        kkk   ",
    "    kkkkwwwk  ",
    "kkkkwwwwkwwk  ",
    "wkkwkkwwwkk   ",
    "kkwwwwkkwwwk  ",
    "wkwkkwwwwwwk  ",
    "wkwvvkkwkkwk  ",
    "wwwbllkkwwwk  ",
    "wwwwwwwwwkk   ",
    "ppwwwwkkwwkk  ",
    "kppwwwwwkk    ",
    "kkkwwwwwwk    ",
    "wkkwwkwkk     ",
    "wwwwkwww      ",
    "kkkwwkk       ",
    "rrkkww        ",
    "krkww         ",
    "kkkw          "
)


def feline(s):
    sky(s)
    for q in S:
        # Raised travertine forepaws astride the channel. A processional tunnel remains between.
        for t in range(9,17):
            x=q*t
            for z in range(-10,3):
                height=round((2+11*max(0,min(1,(1-z)/7)))*(1-.05*abs(t-13)))
                for y in range(-2,height+1):
                    b=M if y==height or y==-1 else B if (z+y)%6==0 and y>3 else Q
                    if z==2:
                        b=I if t%2==0 else BLACK
                    lay(s,x,y,z,b,PALACE|{"water"})
            column(s,x,-7,9,7,(Q,M,Q,B,Q,Q,B),True)
        for i,row in enumerate(MASK):
            for t,c in enumerate(row):
                if c==" ":
                    continue
                x=q*t
                y=30-i
                z=1 if c=="k" else 2 if c in "vbl" else 3 if i>8 and t<5 else 0
                for v in range(-6,z+1):
                    b={"k":B,"w":Q,"v":A,"b":"lapis_block","l":L,"p":"pink_terracotta","r":R}[c]
                    lay(s,x,y,v,b if v==z else DARK if c=="k" else Q,PALACE)
        line(s,(4*q,17,0),(4*q,11,1),M,True)
        line(s,(4*q,11,1),(3*q,9,1),Q,True)
        for t in range(1,4):
            path(s,[(q*9,21-t,-1),(q*15,21-t*2,0),(q*20,24-t*3,-2)],M,True)
        for z in (-23,-15):
            x=23*q
            stonepier(s,x,z,-1,20,B,"polished_basalt[axis=y]",M,P)
            bracket(s,x,16,z,B,NIGHT,M)
        hip(s,q*23,-19,6,8,20,DARK,NIGHT,B,M)
        crown(s,q*23,-19,25,3,BLACK,NIGHT,P)
        for j in range(1,6):
            path(s,[(q*23,24+j,-23),(q*30,26+j,-30),(q*33,33+j,-34)],DARK if j!=5 else M)
        stonepier(s,33*q,-34,0,34,B,"polished_basalt[axis=y]",M,P)
        crown(s,q*33,-34,34,3,DARK,M,P)
        for z in (-25,-18,-11):
            for t in range(18,24):
                column(s,t*q,z,0,2,(B,NIGHT),True)
                lay(s,t*q,2,z,P if t==20 else slab("polished_blackstone"))


        for t in range(4,9):
            for z in range(-26,-2):
                b=NIGHT if t==4 else "polished_blackstone" if t!=7 else P if z%5==0 else M
                lay(s,q*t,-1,z,b,PALACE)
        # Canopy and celestial inlays over the original throne.
        for z in (-39,-31):
            x=q*8
            stonepier(s,x,z,2,10,B,QP,M,P)
            bracket(s,x,9,z,B,NIGHT,M)
        for i in range(4):
            x=q*(5+i)
            column(s,x,-39,2,9-i,(B,Q,M,B,NIGHT,L,M,B),True)
        for x in (8,20):
            for z in (9,20,34):
                clipped(s,q*x,0,z,7,"cherry_leaves[distance=7,persistent=true,waterlogged=false]")
    for x in range(-9,10):
        for z in range(-41,-29):
            r=hypot(x,z+36)
            b=P if r<1.4 else B if r>6 else A if 4<r<5 else NIGHT
            lay(s,x,11,z,b,PALACE)
    for z in (-25,-13):
        vault(s,0,z,16,6,11,B,NIGHT,paint=True)
        for q in S:
            stonepier(s,16*q,z,0,9,B,QP,M,P)
    ring(s,0,7,-39,4,M,True,True)
    for x in range(-3,4):
        column(s,x,-38,2,6,(B,NIGHT,NIGHT,B,M,B),True)
        lay(s,x,2,-37,stair("polished_blackstone","north"))
    for z in (-3,-7):
        vault(s,0,z,10,4,7,B,M,paint=True)
    s.goal(0,-36,2)


def college(s):
    # Chapter 58: a low bright yellow fortified campus, roofed perimeter, forest and a lake.
    for q in S:
        for x in range(5,37):
            for z in (-10,-11):
                column(s,q*x,z,-1,6,(M,IVORY,EMBER,"yellow_concrete",EMBER,IVORY),True)
                lay(s,q*x,5,z,D)
                lay(s,q*x,6,z,slab("dark_prismarine"))
            for z in (-12,-9):
                lay(s,q*x,5,z,stair("dark_prismarine","south" if z==-12 else "north"))
            if (x-5)%6==0:
                column(s,q*x,-9,-1,7,(M,M,EMBER,IVORY,IVORY,GILT,D),True)
                lay(s,q*x,3,-8,O)
            elif (x-5)%6==3:
                for t in (-1,0,1):
                    for j in range(2,4):
                        for z in (-10,-11):
                            lay(s,q*x+t,j,z,WAVE if t==0 else SUN)
        for z in range(-41,-11):
            if -29<=z<=-16:
                continue
            column(s,q*35,z,-1,7,(M,IVORY,EMBER,"yellow_concrete",EMBER,IVORY,D),True)
            for t in S:
                lay(s,q*35+t,5,z,slab("dark_prismarine"))
            if z%6==0:
                lay(s,q*35,3,z,L)
        for j in (5,35):
            stonepier(s,q*j,-10,-1,9,M,IVORY,GILT,O)
            bracket(s,q*j,5,-10,W,EMBER,GILT)
        hip(s,35*q,-10,4,4,8,D,JADE,W,GILT)


        # Forest training yards. Each low hall opens onto a planted court.
        for x,z in ((9,-15),(9,-29),(29,-14),(29,-32),(32,-23),(17,-31),(23,-32)):
            clipped(s,x*q,0,z,7+x%3,"birch_leaves[distance=7,persistent=true,waterlogged=false]")
        for x in range(7,16):
            for z in range(-28,-14):
                d=((x-11)/4)**2+((z+21)/6)**2
                if d<=1:
                    b=MOSS if d>.8 else "blue_ice" if q>0 else "sandstone" if d>.5 else "red_terracotta"
                    lay(s,q*x,-1,z,b)
                    if d>.87 and z%2==0:
                        s.stack(q*x,z,AZ)
        for u in range(12,27):
            z=-38
            x=q*u
            column(s,x,z,0,6,(M,EMBER,"yellow_concrete",SUN if u%4 else O,IVORY,D),True)
            if u%5==2:
                stonepier(s,x,z+1,-1,7,M,IVORY,EMBER,O)
        hip(s,19*q,-38,10,4,6,D,JADE,W,GILT)
        for i in range(3):
            x=q*(8+6*i)
            for z in (5,28):
                clipped(s,x,0,z,7+i)
    hip(s,0,-10,8,4,8,D,JADE,W,GILT)
    for x in range(-5,6):
        column(s,x,-9,5,3,(W,D,W),True)
    plaque(s,0,6,-8,"/天斗皇家学院")
    for i in range(3):
        x=-1+(i-1)*2
        column(s,x,-50,0,3,(W,BOOK,W),True)
        lay(s,x,0,-49,stair("dark_oak","north"))
    for z in range(-47,-35):
        for x in (-5,4):
            column(s,x,z,0,5,(M,IVORY,EMBER,O if z%3==0 else IVORY,W),True)
    for z in (-43,-35):
        vault(s,-1,z,4,3,2,D,IVORY,paint=True)
    s.goal(-1,-48)
