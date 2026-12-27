"""Four civic buildings and the workshops of the Tang clan."""
from form import *
from imperial import hip,bracket
from underworld import chains
from pontiff import medal

IVORY="smooth_sandstone"
PURPLE="purple_stained_glass"
PURPUR="purpur_block"
VIOLET="purple_terracotta"
POLISH="smooth_stone"
EMERALD="green_terracotta"


def auction(s):
    # The south street had been closed by a neighbouring dwelling. Restore both side doors.
    for q in S:
        x=-14 if q<0 else 12
        for i in (0,1):
            for z in range(-4,3):
                u=x+q*i
                for y in range(5):
                    lay(s,u,y,z,"air")
                lay(s,u,-1,z,D if i else M)
                lay(s,u,5,z,LOG if z%3 else O)
        for z in (-7,5):
            stonepier(s,x+3*q,z,-1,12,M,QP,W,O)
            bracket(s,x+3*q,7,z,W,C,M)
        vault(s,x+3*q,-1,6,5,4,W,M,True,True)
        for t in range(-3,4):
            for z in range(-9,8):
                h=13-abs(t)
                column(s,x+q*3+t,z,h-1,2,(W,VIOLET),True)
                if z%5==0:
                    lay(s,x+q*3+t,h+1,z,C)
        s.goal(x+5*q,-1)
        # Auction viewing boxes. Staggered lamps mark individual bays.
        for j in range(3):
            z=-5+j*5
            for i in range(5,10):
                u=i*q-1
                s.stack(u,z,stair("dark_oak","south"))
                s.stack(u,z+1,W if i in (5,9) else slab("dark_oak","top"))
                if i in (5,9):
                    s.put(u,1,z+1,O)
            column(s,q*11-1,z+2,0,10,(W,PURPUR,VIOLET,PURPLE,O),True)
            for t in range(-2,3):
                column(s,q*11-1,z+t,8,2,(C,LOG),True)
        for z in range(-9,9):
            u=q*3-1
            lay(s,u,-1,z,C if z%4 else P)
    for j in range(5):
        r=7-j
        y=19+j
        ring(s,-1,y,0,r,C if j in (0,4) else PURPLE,paint=True)
    for a in range(12):
        t=a*tau/12
        pts=[(-1+round(r*cos(t)),round(13+sqrt(max(0,121-r*r))),round(r*sin(t))) for r in range(12)]
        path(s,pts,PURPUR if a%3 else C,True)
    crown(s,-1,0,24,3,VIOLET,C,P)
    ring(s,-1,8,0,4,W,paint=True)
    for q in S:
        for u,v in ((0,q*4),(q*4,0)):
            column(s,u-1,v,6,3,(P,PURPLE,C),True)
            line(s,(u-1,8,v),(-1,10,0),W,True)
    column(s,-62,-26,2,4,(W,LOG,C,LOG))
    s.put(-63,5,-26,beam())
    s.put(-63,4,-26,HANG,{"lantern"})
    s.repairs.append(("side doors",-15,-4,13,2))


def tang(s):
    # Support the underside of the ascending flight. Each tread and the
    # approach to the landing retain their original surface and headroom.
    if (s.guards==[(0,0,0)] and all(s.get(x,y+1,z)=="dark_oak_stairs"
            and s.get(x,y,z)=="air" and (x,y,z) not in s.keep for x,y,z in TANG_JOINTS)):
        for joint in TANG_JOINTS:
            s.put(*joint,"stripped_dark_oak_log[axis=z]")
    # Broken roof terrace doorway and a descending timber flight to the craftsmen's level.
    for x in range(-2,3):
        for z in range(7,14):
            for y in range(4):
                lay(s,x,y,z,"air")
            lay(s,x,-1,z,F if abs(x)<2 else LOG)
        line(s,(x,4,9),(x,4,13),W,True)
    for x in range(8,11):
        for z in range(-4,3):
            j=z+4
            for y in range(-7,3):
                b="air" if y>j-7 else stair("dark_oak","south") if y==j-7 else B
                lay(s,x,y,z,b,ADORN|{"red_stained_glass","red_nether_bricks"})
        for z in (-5,3):
            for y in range(-7 if z==-5 else 0,-4 if z==-5 else 3):
                lay(s,x,y,z,"air",ADORN|{"red_stained_glass"})
        lay(s,x,-1,3,W)
        lay(s,x,-8,-5,W)
    for y in (-7,0):
        for x in (-8,7):
            for z in (-7,5):
                column(s,x,z,y,6,(B,LOG,C,W,O,LOG),True)
                bracket(s,x,y+4,z,LOG,B,C)
    # Crossbow and copper gear on the upper screen.
    for z in (11,12):
        ring(s,0,16,z,6,C,True,True)
        ring(s,0,16,z,5,DARK,True,True)
        for q in S:
            path(s,[(0,18,z),(5*q,17,z),(8*q,13,z),(10*q,12,z)],W,True)
            path(s,[(0,10,z),(5*q,11,z),(10*q,12,z)],I,True)
            path(s,[(0,23,z),(2*q,20,z),(q,20,z)],M,True)
        line(s,(0,9,z),(0,22,z),C,True)
    for q in S:
        column(s,5*q,11,1,15,(B,LOG,C,LOG,B,LOG,LOG,O),True)
        bracket(s,5*q,5,11,LOG,B,C)
        for z in (-12,12):
            stonepier(s,q*12,z,-7,24,B,LOG,C,O)
            crown(s,q*12,z,17,2,DARK,C,O)
        for z in (-7,-3,1,5):
            column(s,-8,z,-7,4,(SMITH,B,BOOK,W))
        for j in range(2):
            hip(s,11*q,-1,4,14,11+j*6,DARK,C,LOG,B)
    line(s,(-3,5,13),(3,5,13),W,True)
    plaque(s,0,5,14,"/唐门","south","spruce")
    s.goal(9,-5,-7)
    s.goal(0,12)


def school(s):
    # Seven combat stations and an open-front gallery around the practice lawn.
    for q in S:
        for z in (7,15):
            x=q*16
            stonepier(s,x,z,-1,8,STONE,PINE,W,O)
            bracket(s,x,5,z,W,EMERALD,T)
        hip(s,16*q,11,4,7,9,D,JADE,W,T)
        for x in (11,20):
            clipped(s,x*q,0,16,6)
        for j in range(3):
            x=q*(6+j*4)
            z=-3
            column(s,x,z,0,8,(MOSS,LOG,T,W,EMERALD,W,O,W))
        for z in (-8,-14):
            for t in (5,6):
                column(s,q*t,z,0,5,(W,EMERALD,EMERALD,O,W))
    for i in range(7):
        a=i*tau/7
        x=round(9*sin(a))
        z=11+round(7*cos(a))
        for u in range(-1,2):
            for v in range(-1,2):
                s.floor(x+u,z+v,EMERALD if u or v else V)
        if i not in (3,4):
            s.stack(x,z,PINE,"target[power=0]",slab("spruce"))
    s.rosette(0,11,5,W,EMERALD,O,0,7)
    hip(s,0,-3,8,3,7,D,JADE,W,T)
    for x in range(-5,6):
        column(s,x,-2,4,3,(LOG,EMERALD,W),True)
    plaque(s,0,5,-1,"/蓝霸学院","south","spruce")
    s.goal(0,11)


def sanctuary(s):
    for q in S:
        for z in (-14,-4,6,16):
            x=-3+q*15
            stonepier(s,x,z,-1,23,M,QP,D,O)
            if z>-14:
                vault(s,x,z-5,5,12,8,Q,D,True,True)
                lancet(s,x,z-5,4,10,D,WAVE,L,True)
                for j in (-2,2):
                    column(s,x,z-5+j,-1,6,M)
                    column(s,x,z-5+j,11,10,QP)
            if z in (-14,16):
                crown(s,x,z,22,3,D,M,L)
        for t in (6,12):
            stonepier(s,-3+t*q,16,-1,16,D,QP,G,L)
        for x in range(4,14):
            column(s,-3+q*x,-14,0,11-abs(8-x),(D,QP,D,L,M),True)
        for z in (-9,0,9):
            vault(s,-3,z,10,7,6,M,D,paint=True)
            column(s,-3+q*10,z,0,10,(D,Q,M,QP,O),True)
        for j in range(3):
            x=-3+q*(6+j*4)
            path(s,[(x,13+j,15),(x,22+j,15),(x,27-j,6)],D,True)
    vault(s,-3,16,6,6,6,D,M,paint=True)
    medal(s,-3,21,17,2)
    for j in range(-2,3):
        line(s,(-3+j,14,13),(-3+j,17,17),D,True)
    ring(s,-3,8,-14,5,G,True,True)
    for j in (-2,0,2):
        column(s,-3+j,-13,0,6,(M,QP,L,G,QP,L),True)
    s.goal(-3,19)


def arena(s):
    # A horseshoe of colored standards repeating over the actual granite seating.
    for i in range(-7,8):
        a=i*tau/24
        x=round(47*sin(a))
        z=-66+round(44*cos(a))
        if z<-75:
            continue
        y=36 if i%2 else 41
        for u in range(-1,2):
            for v in range(-1,2):
                s.put(x+u,31,z+v,IVORY)
                column(s,x+u,z+v,14,y-14,(IVORY,Q,IVORY,D,IVORY,M,L))
        crown(s,x,z,y,2,D,M,L)
        for j in range(-3,4):
            w=x+round(j*cos(a))
            k=z-round(j*sin(a))
            line(s,(w,34,k),(x,34,z),W)
            if abs(j)<2:
                continue
            column(s,w,k,24+abs(j),10-abs(j),("red_wool","yellow_wool","blue_wool")[i%3])
    for q in S:
        for x in (8,17,24):
            u=x*q
            stonepier(s,u,-21,-1,20,M,QP,D,O)
            bracket(s,u,17,-21,W,D,M)
        for x in range(5,25):
            u=q*x
            for z in range(-25,-17):
                lay(s,u,21,z,D if z in (-24,-18) else M)
            if x%4==0:
                lamp(s,u,20,-18,3)
        for z in (-17,-8):
            column(s,q*22,z,0,12,(W,LOG,D,C,M,O,W,LOG),True)
            for t in range(-2,3):
                s.stack(q*22+t,z+2,slab("dark_oak","top") if t else MAP)
        hip(s,22*q,-12,5,7,9,D,JADE,W,C)
        for z in (-10,0):
            clipped(s,14*q,0,z,7)
    vault(s,0,-21,8,9,8,M,D,paint=True)
    line(s,(-8,21,-21),(8,21,-21),M,True)
    ring(s,0,24,-20,6,G,True,True)
    for i in S:
        line(s,(i*5,19,-19),(-i*5,29,-19),I,True)
        line(s,(i*6,22,-19),(i*2,18,-19),C,True)
    line(s,(0,18,-21),(0,19,-19),C,True)


BUILD={"tiandou_auction":auction,"tiandou_arena":arena,"tangmen":tang,"lanshi":school,
       "wuhun_shengdian":sanctuary}
