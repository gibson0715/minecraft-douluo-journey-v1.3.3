"""Lightning-dragon roof guardian, diamond mammoth and the reliefs of the guilds."""
from form import *

AZURE="lapis_block"
STORM="blue_terracotta"
FANG="bone_block[axis=y]"
FOSSIL="polished_diorite"
FORT="polished_deepslate"
BASALT="polished_basalt[axis=y]"
EMERALD="cyan_concrete"
RUNE="light_blue_concrete"
SCALE=(D,AZURE,D,STORM,EMERALD)


def nuclei(polygon):
    for a,b in zip(polygon,polygon[1:]):
        n=max(abs(v-u) for u,v in zip(a,b))
        for i in range(n+1):
            yield tuple(round(u+(v-u)*i/n) for u,v in zip(a,b))


def branch(s,polygon,r,material):
    for x,y,z in nuclei(polygon):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                for w in range(-r,r+1):
                    if u*u+v*v+w*w<=r*r+1:
                        lay(s,x+u,y+v,z+w,material)


def dragon(s):
    # A serpentine dragon runs from the northern parapet to the courtyard. Each plate
    # follows the local slope, widening the chest over the main roof beam.
    ridge=[(-18,12,-34),(-25,25,-32),(-21,32,-29),(-9,34,-28),
           (3,30,-28),(10,24,-22),(15,26,-14),(12,33,-10),(5,36,-8),(-1,33,-3)]
    for j,(x,y,z) in enumerate(nuclei(ridge)):
        r=1 if j<7 else 2 if j<31 else 3
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                for w in range(-r,r+1):
                    if u*u+v*v+w*w>r*r+1:
                        continue
                    b=M if v==-r else RUNE if v==-r+1 else SCALE[((u+w+j)//2+v)%5]
                    lay(s,x+u,y+v,z+w,b)
        if j%4==1:
            line(s,(x,y+r,z),(x-2,y+r+4,z-1),JADE,True)
            line(s,(x-2,y+r+4,z-1),(x-3,y+r+5,z-1),WAVE,True)
    for q in S:
        # Claws, antlers and the principal whisker; the lower anchors occupy the ridge.
        branch(s,[(-1+q*3,32,-8),(-1+q*5,26,-9),(-1+q*7,21,-11)],1,AZURE)
        for j in (-1,0,1):
            path(s,[(-1+q*7,21,-11),(-1+q*(7+j),20,-9),(-1+q*(7+2*j),18,-9)],FOSSIL,True)
        for j in range(3):
            t=j*2
            x=-1+q*(4+t)
            path(s,[(-1+q*3,35,1),(x,37+t,1-t),(x+q*2,39+t,-t)],G,True)
            line(s,(x,37+t,1-t),(x,41+t,-t),FANG,True)
        branch(s,[(-1+q*3,34,2),(-1+q*5,38,0),(-1+q*9,43,-4)],1,M)
        path(s,[(-1+q*3,31,10),(-1+q*10,29,10),(-1+q*16,33,7),
                (-1+q*18,31,5),(-1+q*17,28,6),(-1+q*15,29,7)],JADE,True)


    for z in range(-4,12):
        for u in range(-6,7):
            a=abs(u)
            w=6 if -2<=z<=5 else 4
            if a>w:
                continue
            for y in range(26,37):
                if y>=37-z//2 and z>5 or y<27 and a==w:
                    continue
                if y>=36 and a>=5 or y==35 and a>=5:
                    continue
                b=D if a==w else SCALE[(a+y+z)%5]
                if z>=4 and 27<y<30:
                    b="air" if a>1 else R
                if y<=27:
                    b=FOSSIL if y==26 else D
                if z in (4,5) and y in (32,33) and 2<=a<=4:
                    b=L if a==3 else G
                if y==34 and a>2 and z>2:
                    b=BLACK
                if z>=10 and y==31:
                    b=BLACK if a==2 else JADE
                if z in (8,10) and a==3 and y in (28,29):
                    b=FANG
                lay(s,-1+u,y,z,b)
    for q in S:
        for j in (0,1):
            path(s,[(-1+q*2,33+j,5),(-1+q*5,35+j,4),(-1+q*8,36+j,-1)],G if j else FOSSIL,True)
            path(s,[(-1+q*3,31,5+j),(-1+q*7,30,1+j),(-1+q*10,32,-3+j)],EMERALD,True)
        line(s,(-1+3*q,31,9),(-1+5*q,31,10),M,True)
        for x,z in ((15,-11),(18,2),(28,21),(28,-18)):
            x=q*x-1
            stonepier(s,x,z,-1,16,FORT,BASALT,AZURE,L)
            for i in range(3):
                u=q*(i+1)
                path(s,[(x,11,z),(x+u,15,z),(x+u,19-i,z)],JADE)
            crown(s,x,z,15,2,STORM,AZURE,L)
        for i,z in enumerate((-28,-20,-12)):
            x=-1+10*q
            column(s,x,z,0,11,(D,STORM,AZURE,L,JADE),True)
            vault(s,-1,z,10,7,6,AZURE,D,paint=True)
            for y in (2,6):
                line(s,(x,y,z),(-1+13*q,y,z),M)
        for i in range(7):
            x=-1+q*(3+i)
            column(s,x,-27,0,9-i,(D,AZURE,RUNE,AZURE,STORM,L),True)
        for z in range(-27,20):
            for j in (4,5):
                s.floor(-1+q*j,z,L if z%6==1 else D)
    for y in range(4,16):
        line(s,(-1,y,-27),(-1,y,-26),M if y%3 else L,True)
    for z in (-8,-7):
        path(s,[(-4,22,z),(1,19,z),(-3,16,z),(2,16,z),(-2,11,z),(3,14,z)],L,True)
    for x in (-12,10):
        basin(s,x,0,9,4,D,FORT,L,WAVE,AZURE)
    s.goal(-1,-25,1)


def mammoth(s):
    # Lamellar forehead, radiant ear fans and paired swept ivory tusks.
    for y in range(13,30):
        r=round(sqrt(max(0,1-((y-21)/9)**2))*7)
        for i in range(-r,r+1):
            for z in range(-9,6):
                t=abs(i)
                if z>4 and t>4 or z>3 and t>5:
                    continue
                b=STONE if (y+t//2)%4 else FORT
                if t==r or y in (14,26):
                    b=BLACK
                if y>=23 and (abs(t-4)+abs(y-26)<=3):
                    b=G if t==4 else C
                if t==4 and y in (20,21) and z>1:
                    b=L if y==20 else BLACK
                if t+abs(y-25)<3:
                    b="diamond_block" if t else L
                lay(s,i-1,y,z,b)
    for q in S:
        for t in range(6,16):
            x=-1+q*t
            d=t-6
            h=round(6*sqrt(max(0,1-((d-4)/6)**2)))
            for y in range(20-h-d//3,21+h):
                b=M if y in (20-h-d//3,20+h) or t==15 else STONE if (y-t//3)%4 else C
                for z in range(-4+d//3,1+d//3):
                    lay(s,x,y,z,b)
        branch(s,[(-1+4*q,17,3),(-1+7*q,13,6),(-1+11*q,14,8)],1,FANG)
        line(s,(-1+11*q,14,8),(-1+13*q,19,9),Q,True)
        for z in (-18,-7,4):
            x=-1+15*q
            stonepier(s,x,z,-1,17,FORT,BASALT,M,L)
            crown(s,x,z,16,2,B,M,L)
            for t in S:
                column(s,x+t,z,-1,13,(FORT,STONE,STONE,I),True)
            if z!=-18:
                vault(s,x,z-5,6,7,6,FORT,M,True,True)
        for t in range(6,14):
            x=-1+q*t
            column(s,x,-20,0,10-(t-6)//2,(B,STONE,FORT,I,FORT),True)
        for z in (-13,-6):
            for x in (-11,9):
                column(s,x,z,0,9,(I,FORT,FORT,L),True)
            vault(s,-1,z,10,6,5,FORT,STONE,paint=True)
    branch(s,[(-1,20,4),(-1,15,7),(-1,9,9),(3,7,10)],2,STONE)
    branch(s,[(3,7,10),(6,9,10),(6,12,10)],1,FORT)
    for j in range(4):
        ring(s,-1,11+j*2,8-j//2,2,M if j%2 else FORT)
    for i in range(4):
        line(s,(-4,4+i,-19),(2,4+i,-19),C if i%2 else BLACK,True)
    s.goal(-1,-17)
