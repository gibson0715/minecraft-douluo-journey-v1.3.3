"""Within the old slaughter-city dimension. The combat floor and NPC positions stay clear."""
from form import *

OB="obsidian"
CRY="crying_obsidian"
ASH="polished_basalt[axis=y]"
SCAR="red_nether_bricks"
FIRE="shroomlight"
GEM="purple_stained_glass"
SANGUINE="red_stained_glass"


def chains(s,a,b,sag):
    ax,ay,az=a
    bx,by,bz=b
    pts=[]
    for i in range(33):
        t=i/32
        pts.append((round(ax+(bx-ax)*t),round(ay+(by-ay)*t-4*sag*t*(1-t)),round(az+(bz-az)*t)))
    path(s,pts,"chain[axis="+("x" if abs(ax-bx)>abs(az-bz) else "z")+",waterlogged=false]")


def thorn(s,x,z,h,base=0):
    for u in range(-2,3):
        for v in range(-2,3):
            if abs(u)+abs(v)>3:
                continue
            for y in range(base,h):
                b=OB if abs(u)+abs(v)==3 else B if u*v else ASH
                if y in (h-2,h-5,base+2) or y%12==5:
                    b=SCAR
                if (not u or not v) and y%9==0:
                    b=FIRE
                s.put(x+u,y,z+v,b)
    for u,v in ((1,0),(0,-1),(-1,0),(0,1)):
        line(s,(x+2*u,h-5,z+2*v),(x+4*u,h+3,z+4*v),BLACK)
        line(s,(x+4*u,h+3,z+4*v),(x+4*u,h+5,z+4*v),SCAR)
    column(s,x,z,h,8,(B,OB,CRY,A,P,OB,B,BLACK))


def moon(s,z,y,r):
    for x in range(-r,r+1):
        for v in range(-r,r+1):
            d=hypot(x,v)
            if d>r or hypot(x-4,v-3)<r-.8:
                continue
            b=CRY if d>r-.75 else A if d>r-2 else GEM
            for w in (-1,0,1):
                lay(s,x,y+v,z+w,P if w==0 else b)
    for q in S:
        line(s,(q*r,y,z),(q*(r+4),y+10,z),OB)
        line(s,(q*(r+4),y+10,z),(q*(r+8),y+9,z),CRY)
        line(s,(q*r,y,z),(q*(r+1),y,z-2),OB)
    ring(s,0,y,z-2,r+1,OB,True)


def gate(s):
    for q in S:
        for j,z in enumerate((-9,7,23)):
            x=q*(18 if not j else 15)
            h=(49,33,25)[j]
            thorn(s,x,z,h,-1)
            thorn(s,32*q,z,h-12,-1)
            vault(s,24*q,z,8,7,8,B,SCAR,paint=True)
            if j:
                chains(s,(x,h-2,z),(q*(18 if j==1 else 15),h+7,z-16),7)
            chains(s,(x,h-6,z),(q*32,h-13,z),4)
            for v in S:
                lancet(s,x+v*2,z+2,5,12,B,SANGUINE,FIRE)
        for z in range(-9,24):
            for x in (16,17,18):
                lay(s,x*q,17,z,SCAR if x==17 else B)
            if z%4==0:
                column(s,17*q,z,18,3,(OB,FIRE,B))
        for j in range(7):
            z=-8+j*6
            for x in range(5,12):
                s.floor(q*x,z,FIRE if x==6 and j%2 else SCAR)
    for z in (-10,-9,-8):
        vault(s,0,z,18,13,15,BLACK,SCAR if z==-8 else B,paint=True)
    moon(s,-9,41,10)
    for j in range(3):
        vault(s,0,22+j,15,9,12,DARK,SCAR,paint=True)
    for x in (-9,-6,-3,0,3,6,9):
        y=19-abs(x)//3
        for z in (22,23,24):
            column(s,x,z,y-3,6,(SCAR,B,B,OB),True)
    s.goal(0,35)


def arena(s):
    # Centre of the actual cylinder is at z=-36. Preserve the playfield and entrance tube.
    for a in range(17):
        t=(a-8)*tau/20
        x,z=round(56*sin(t)),-36+round(56*cos(t))
        if abs(x)<15 or z<-71:
            continue
        thorn(s,x,z,34 if a%2 else 27,-1)
        for i in range(-4,5):
            u=x+round(i*cos(t))
            v=z-round(i*sin(t))
            for j in range(5):
                k=u-round(j*2*sin(t))
                w=v-round(j*2*cos(t))
                for h in range(5,16):
                    if s.get(k,h,w) not in SOFT and s.get(k,h+1,w)=="air":
                        if i in (-4,4):
                            s.put(k,h,w,SCAR if j%2 else FIRE,{"blackstone","polished_blackstone_bricks","polished_blackstone"})
                        elif a%3:
                            s.put(k,h,w,"red_terracotta" if j%2 else B,{"blackstone","polished_blackstone_bricks","polished_blackstone"})
    for q in S:
        for k in range(1,7):
            def hook(i):
                t=i*tau/20
                return q*round(56*sin(t)),23,-36+round(56*cos(t))
            chains(s,hook(k),hook(k+1),6)
    column(s,0,12,14,9,CHAIN)
    line(s,(0,22,12),(0,22,13),B)
    for z in (13,23):
        vault(s,0,z,13,11,10,B,SCAR,paint=True)
        for q in S:
            column(s,13*q,z,0,13,BLACK)


def altar(s):
    # The old arena's heart is at (-44,-6). Keep the centre open.
    for x in (-62,-26):
        for z in (-31,19):
            column(s,x,z,0,29,(OB,B,OB,BLACK,SCAR,CRY,OB,OB))
            line(s,(x,28,z),(x+int((x+44)/3),28,z),OB)
            line(s,(x,28,z),(x+(-6 if x<-44 else 6),32,z+(-9 if z<0 else 9)),CHAIN)
    for x in (-58,-30):
        for z in (-20,8):
            for j in range(3):
                line(s,(x,-1,z+j),(x,33,z+j),SCAR if j==1 else OB)
            ring(s,x,16,z+2,4,CRY,True)
            line(s,(x,12,z+2),(x,20,z+2),P)
            column(s,x,z+3,-1,24,(B,OB,BLACK,FIRE,B,OB))
        chains(s,(x,30,-20),(x,30,8),10)
    for z in (-20,8):
        chains(s,(-58,31,z),(-30,31,z),7)
        vault(s,-44,z,14,13,8,OB,SCAR,paint=True)
    for q in S:
        for x in (-22,-14,-6):
            z=10*q
            stonepier(s,x,z,-1,10,B,ASH,SCAR,FIRE)
            for h in range(4):
                line(s,(x,8+h,z),(x+q*3,11+h,z),OB)
        for x in range(-21,-3):
            for z in (6,7):
                s.floor(x,q*z,CRY if x%4 else P)
    for x in (-20,-12,-5):
        vault(s,x,0,10,6,8,B,SCAR,True,True)


def tavern(s):
    for q in S:
        for t in (8,17):
            x=q*t
            thorn(s,x,-5,22 if t==8 else 29,-1)
            lancet(s,x,-2,5,12,BLACK,SANGUINE,FIRE)
        for z in (-33,-25,-17):
            stonepier(s,16*q,z,0,10,B,ASH,R,FIRE)
            if z<-17:
                vault(s,16*q,z+4,4,5,4,B,R,True)
            for x in (8,11):
                s.stack(x*q,z,slab("dark_oak","top"))
                for j in S:
                    s.stack(x*q,z+j,stair("dark_oak","north" if j<0 else "south"))
    for z in (-6,-4):
        vault(s,0,z,8,6,9,BLACK,R,paint=True)
    ring(s,0,18,-3,5,B,True)
    ring(s,0,18,-3,4,R,True)
    for x in range(-2,3):
        column(s,x,-3,17,4,(SCAR,SANGUINE,FIRE,BLACK),True)
    column(s,0,-3,13,5,(B,R,R,R,SCAR),True)


def fair(s):
    for q in S:
        for z in (-23,-7,9):
            thorn(s,16*q,z,17,-1)
            for x in (28,47):
                stonepier(s,q*x,z,-1,10,B,LOG,R,FIRE)
            chains(s,(q*16,15,z),(q*28,8,z),3)
            chains(s,(q*28,8,z),(q*47,8,z),2)
        for z in (-35,-17,0,15):
            for j in (-1,1):
                for x in (20,33):
                    column(s,x*q,z+4*j,0,7,(B,LOG,W,LOG,W,R,FIRE))
            for x in range(20,34):
                for j in range(-4,5):
                    y=6+(4-abs(j))//2
                    b="purple_wool" if z%2 else "red_wool"
                    lay(s,x*q,y,z+j,b if x%4 else "black_wool")
                    if abs(j)%2==0 and abs(j)!=4:
                        lay(s,x*q,y-1,z+j,beam("dark_oak"))
        for z in range(-18,9):
            if z%4==1:
                s.stack(q*10,z,BOOK,SMITH if z%3 else MAP,LAMP)
                s.stack(q*11,z,BOOK,BOOK,W)
        for z in (-18,-12,-6,0,6):
            stonepier(s,q*12,z,-1,9,B,LOG,SCAR,FIRE)
            if z<6:
                vault(s,12*q,z+3,3,4,3,LOG,R,True)
    for z in (-14,2):
        chains(s,(-12,7,z),(12,7,z),3)
        for x in (-12,12):
            column(s,x,z,0,9,LOG)
    s.goal(0,12)


UNDER={"shalu_town":tavern,"shalu_city":gate,"pit":arena,"throne":altar,"bazaar":fair}
