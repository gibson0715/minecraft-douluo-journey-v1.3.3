"""Generate original additions for the existing map. Ship geometry only, never save data."""
from architecture import *
import re,sys,struct,gzip,collections,math
from hashlib import sha256

FUN=ROOT/'datapack/douluo_gameplay/data/douluo/functions/gameplay'
PORT=ROOT/'datapack/douluo_teleport/data/douluo/functions'
SITES={k:(0,name.strip(),*map(int,pos.split(','))) for k,name,pos in re.findall(r'tp/(\w+)\s*→\s*(.+?)\s*\(([-\d, ]+)\)',(PORT/'help.mcfunction').read_text('utf8'))}
SITES.update(shalu_city=(1,'杀戮之都 · 城门',0,40,338), pit=(1,'地狱杀戮场',0,40,36),
             bazaar=(1,'黑市',-250,40,257), throne=(1,'杀神祭坛',44,18,-1244))
def protected():
    pts=set((a,x,y,z) for a,k,x,y,z in SITES.values())
    for f in (FUN/'setup').glob('world_*'):
        for dim,x,y,z in re.findall(r'in (minecraft:overworld|douluo:slaughter_city) [^\n]*?positioned (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)',f.read_text('utf8')):
            pts.add((int('slaughter' in dim),floor(float(x)),floor(float(y)),floor(float(z))))
    for line in (FUN/'setup/npc_list.mcfunction').read_text('utf8').splitlines():
        pos=re.search(r'：(-?[\d.]+), *(-?[\d.]+), *(-?[\d.]+)',line)
        if not pos:continue
        x,y,z=(floor(float(v)) for v in pos.groups())
        dim=int(y<=41 and ('杀戮' in line or '唐晨'in line or '黑市'in line))
        pts.add((dim,x,y,z))
    for f in itertools_files():
        for x,y,z in re.findall(r'(?:tp|teleport) @s (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)',f.read_text('utf8')):
            pts.add((int(f.parent.name=='shalu' and 'exit'not in f.name),floor(float(x)),floor(float(y)),floor(float(z))))
    return sorted(pts)
def itertools_files():
    yield from (FUN/'shalu').glob('tp*.mcfunction')
    yield from (FUN/'boss').glob('arena_leave_*.mcfunction')
    yield from (PORT/'tp').glob('*.mcfunction')

def eave(q,u,y,v,w,d,style):
    roof(q,u,y,v,w,d,*style)
CEDAR=(TW,F,W,EL)
BLUE=(PZ,TW,'waxed_oxidized_cut_copper',SL)
EAST=(DB,TW,CO,EL)
ROYAL=('cut_sandstone',P,G,EL)
BLOOD=(B,PD,R,PL)
IVORY=(Q,QQ,'cut_sandstone',PL)
PORTSIDE=(WT,F,LC,SL)
def gate(q,w,h,style,crest=True):
    tile,beam,trim,light=style
    for u in (w,-w):
        q.wall(u-1,-1,u+1,1,0,1,trim)
        q.pole(u,2,0,h,beam);q.pt(u,h-1,-1,light)
        for j in (-1,1):q.stroke([(u,3,0),(u+j*3,h-1,0)],beam)
        q.pt(u,2,0,trim)
    q.wall(-w-1,0,w+1,0,h-1,h,beam)
    if crest:
        q.wall(-2,-1,2,-1,h-2,h-1,trim)
        for x in (-1,0,1):q.pt(x,h-1,-2,light)
    eave(q,0,h+2,0,w+3,3,style)
def bough(q,u,v,y,style):
    _,wood,trim,light=style
    q.pole(u,0,v,y,wood)
    q.pole(u,0,v,1,trim);q.pt(u,y,v,trim)
    q.wall(u-1,v,u+1,v,y-1,y-1,wood)
    q.pt(u+1,y-2,v,light);q.pt(u-1,y-2,v,light)
def trail(g,x,z,a,b,width,tile,trim,light):
    dx=a-x;dz=b-z;steps=max(abs(dx),abs(dz),1)
    for i in range(steps+1):
        xx=x+i/steps*dx;zz=z+i/steps*dz
        for s in range(-width,width+1):
            g.set(xx+dz/steps*s,-1,zz-dx/steps*s,trim if abs(s)==width else light if s==0 and i%9==0 else tile)
def bench(q,u,z,m):
    q.wall(u-2,z,u+2,z,0,0,m)
    q.wall(u-2,z+1,u+2,z+1,0,1,m)
    for t in (-2,2):q.pt(u+t,1,z,F)
def stall(q,u,z,color,beam=TW):
    for a in (-3,3):
        for d in (0,3):q.pole(u+a,0,z+d,4,beam)
    for i in range(-4,5):
        for d in range(-1,5):q.pt(u+i,5-(abs(d-2)>1),z+d,color if i%3 else 'white_wool')
    q.wall(u-3,z,u+3,z,0,0,beam)
    for i in (-2,2):q.pt(u+i,1,z,EL if i>0 else 'bookshelf')
def lantern_road(q,w,span,style):
    for i in (-1,1):
        for j in range(-span,span+1,10):
            bough(q,w*i,j,5,style)
        for j in range(-span+4,span,10):
            q.wall(i*w-1,j-1,i*w+1,j+1,0,0,style[2])
            q.block(i*w,1,j,1.6,1.62,1.6,AZ)
def banners(q,dx,y,width,trim,cloak,light):
    for s in (-1,1):
        x=s*dx
        q.pole(x,0,0,y,trim)
        q.wall(x-width,0,x+width,0,y,y,trim)
        q.pt(x,y+1,0,light)
        for k in range(-width+1,width):
            q.pole(x+k,y-7+abs(k),-1,y-1,cloak)
        q.pt(x,y-3,-2,light)
        q.stroke([(x-1,y-3,-2),(x,y-5,-2),(x+1,y-3,-2)],trim)
def split_arch(q,w,h,block,edge,core):
    for s in (-1,1):
        x=s*w
        q.wall(x-1,-1,x+1,1,0,h,block)
        q.pole(x,2,-2,h-1,edge)
        q.wall(x-2,-1,x+2,2,0,1,edge)
        q.wall(x-2,-1,x+2,2,h-1,h,edge)
        q.block(x,h+2,0,1.8,2.34,1.8,core)
        q.pt(x,h+5,0,edge)
    q.oval(0,h,0,w,w*.83,block,1.65,0,pi)
    q.oval(0,h,-1,w-1,w*.83-1,edge,.82,0,pi)
    q.block(0,h+.83*w,-2,1.8,2.14,1.67,core)
def crest(g,x,y,z,r,n,m,lamp):
    for k in range(n):
        a=tau*k/n;phi=a+pi/n
        g.line((x+r*.49*cos(a),y,z+r*.49*sin(a)),(x+r*cos(phi),y,z+r*sin(phi)),m)
        g.line((x+r*.49*cos(a+tau/n),y,z+r*.49*sin(a+tau/n)),(x+r*cos(phi),y,z+r*sin(phi)),m)
        g.set(x+r*cos(phi),y,z+r*sin(phi),lamp)
    g.disk(x,z,y,r*.44,m,r*.34)
def street(g,theme,r=11):
    tile,wood,trim,light=theme
    crest(g,0,-1,0,r,8,trim,light)
    g.disk(0,0,-1,r+3,tile,r+2.1)
    for a in sweep(4,pi*.25):
        q=radial(g,a,r+3)
        bough(q,0,0,5,theme)
def villa(q,w=4,h=5,style=CEDAR):
    tile,beam,trim,light=style
    for x in (-w,w):
        for z in (-3,3):q.pole(x,0,z,h,beam)
        q.wall(x,-3,x,3,0,1,trim)
    q.wall(-w,3,w,3,0,1,beam)
    q.wall(-w,-3,w,-3,h-1,h,beam)
    roof(q,0,h+2,0,w+2,4,tile,trim,beam,light,2)
    lamp(q,0,h-2,1,light,beam,1)
def fighting_ring(g,x,z,rx,rz,y,style):
    # A light steel-and-stone external crown echoes the ellipse, leaving the existing seating inside.
    tile,m,trim,lamp=style
    for i,a in enumerate(sweep(24)):
        xx=x+rx*sin(a);zz=z+rz*cos(a)
        q=g.rot(xx,zz,-a)
        if i%3==0:
            q.wall(-1,-1,1,1,0,y+4,m)
            q.pole(0,1,-2,y+3,trim)
            q.block(0,y+3,0,1.45,2.07,1.45,lamp)
            q.oval(0,y+4,0,2.34,3,trim,.4)
        else:q.pole(0,0,0,y,trim)
        q.stroke([(0,y,0),(0,y+4,1),(0,y+7,-2)],m,1,.6)
        q.pt(0,y+6,-1,lamp)
        b=a+tau/24
        g.curve([(xx,y,zz),(x+rx*sin(a+pi/24),y+5,z+rz*cos(a+pi/24)),(x+rx*sin(b),y,z+rz*cos(b))],trim,.92)
def pendant(q,x,h,z,light,glass):
    q.pole(x,h-3,z,h,'chain')
    q.block(x,h-4,z,1.55,2.11,1.55,glass)
    q.pole(x,h-5,z,h-3,light)
def anchor(q,x,z,y,stone,trim,lamp):
    q.wall(x-2,z-2,x+2,z+2,0,1,stone)
    q.wall(x-1,z-1,x+1,z+1,1,y,stone)
    q.pole(x,2,z-2,y-1,trim)
    q.wall(x-2,z-2,x+2,z+2,y,y,trim)
    q.block(x,y+2,z,1.6,2.4,1.6,lamp)
    q.pt(x,y+5,z,trim)
def mountain_chain(q,start,end,dip):
    a,b=start,end
    for u in [-2,0,2]:
        yr=2 if u else 0
        pts=[]
        for i in range(a,b+1):
            f=(i-a)/(b-a)
            y=round(-dip*sin(pi*f))
            pts.append((u,y+yr,i))
            if u==0:
                for j in (-1,0,1):q.pt(j,y-1,i,TW if i%4==0 else W)
            elif i%4==0:q.pole(u,y-1,i,y+2,B)
        q.stroke(pts,'chain' if u else 'air')
def build(k,g):
    V=g.rot
    N=lambda x,z:g.rot(x,z,pi)
    if k=='spawn':
        q=N(0,31)
        # Distinctly modest lower school. Worn wooden gate, seven glass beads, timber rail.
        q.wall(-7,0,7,0,5,5,F)
        for s in (-1,1):
            q.pole(5*s,0,0,6,TW);q.pt(5*s,6,0,'mossy_cobblestone')
            q.stroke([(5*s,2,0),(3*s,5,0)],F)
            q.pt(4*s,3,-1,EL)
            for x in range(6,17):q.pt(x*s,1,0,W)
            for x in (8,12,16):q.pole(x*s,0,0,2,F)
        for n,m in enumerate([RG,Y,MG,CG,Y,RG,VG]):q.pt(n-3,5,-1,m)
        q.wall(-2,-1,2,-1,4,4,W)
        trail(g,0,30,0,-5,2,'coarse_dirt','mossy_cobblestone','rooted_dirt')
        return '旧木拱门、七色玻璃、土路与低木栏'
    if k=='shrek_old':
        g.disk(0,-13,-1,13,'dirt_path',11.8)
        for i,a in enumerate(sweep(7)):
            q=V(16*sin(a),-13+16*cos(a),-a)
            if i in (1,2,5,6):
                q.pole(0,0,0,2,F);q.wall(-1,0,1,0,1,1,'hay_block');q.pt(0,3,0,'target')
            elif i==0:continue
            else:bench(q,0,0,W)
        villa(V(-26,-4,pi/2),5,4);villa(V(26,-4,-pi/2),5,4)
        trail(g,-23,-5,23,-5,1,'coarse_dirt','dirt_path','rooted_dirt')
        return '简陋校场、草靶、双侧训练棚'
    if k=='shenghun':
        q=N(10,3)
        q.wall(-2,-2,2,2,0,0,SG)
        q.wall(-1,-1,1,1,1,5,'mossy_stone_bricks')
        q.wall(-1,-1,1,-1,1,4,PB)
        q.pt(0,2,-2,EL);q.wall(-1,-2,1,-2,3,3,'gold_block')
        for i in (-1,0,1):q.pt(i,4,-2,'raw_gold_block')
        q.pt(0,5,-1,'mossy_cobblestone')
        for i in (-4,5):bench(q,i,2,W)
        villa(V(13,15,-pi/2),4,4);trail(g,5,-1,17,0,1,'dirt_path','coarse_dirt','gravel')
        return '魂圣手印石柱、觉醒等候棚与村道'
    if k=='nuoding':
        gate(N(0,-11),7,6,EAST);lantern_road(N(0,3),7,10,EAST)
        trail(g,0,-25,0,16,3,SG,'chiseled_stone_bricks',EL)
        q=N(23,0);villa(q,6,6,EAST);q.wall(-4,2,4,2,1,3,'bookshelf')
        return '初级学院校门、灯廊、露天书堂'
    if k=='hunt_soul':
        q=N(0,-13);gate(q,5,6,CEDAR)
        for sign in (-1,1):
            for x in range(6,30):
                q.pole(x*sign,0,0,4+int(x%4==0),TW if x%3==0 else F)
                q.pt(x*sign,3,-1,'iron_bars')
            villa(V(13*sign,-11,0),3,7,CEDAR)
        trail(g,0,-25,0,12,1,'coarse_dirt','dirt_path',M)
        return '猎魂森林哨门、木桩隔离带和望哨'
    if k=='suotuo':
        fighting_ring(g,-60,-31,42,35,23,ROYAL)
        q=N(-21,-4)
        q.oval(0,10,0,6,6,'cut_sandstone',1.2)
        blade(q,0,1,0,0,14,QQ,CO)
        for j in (-1,1):stall(N(0,-12),8*j,0,'red_wool' if j>0 else 'yellow_wool')
        street(g,EAST,7)
        return '索托椭圆斗魂场外环、二十四跨拱肋、报名摊'
    if k=='xilu':
        q=N(0,14);gate(q,6,6,CEDAR)
        for u in [-15,15]:stall(q,u,0,'brown_wool',F)
        trail(g,-24,8,24,8,2,SG,W,EL)
        return '木构驿门、双侧商路与马车灯柱'
    if k=='xingdou_town':
        gate(N(0,19),5,5,CEDAR)
        for d in (-1,1):
            q=N(13*d,14);villa(q)
            q.pt(d*2,2,-3,VL)
        trail(g,-13,13,13,13,2,W,TW,VL)
        return '猎魂补给木棚、仓门、林缘指路灯'
    if k=='xingdou_lake':
        q=V(-19,0,pi/2)
        # Leave the centre open. The elevated root piers reach the western shoreline.
        for v in range(-12,17):
            y=-min(5,max(0,(v+6)//2))
            for i in range(-2,3):q.pt(i,y-1,v,F if i in (-2,2) else W)
            if v%4==0:
                for s in (-1,1):
                    q.pole(s*2,y-4,v,y+1,TW)
                    q.pt(s*2,y+2,v,VL)
        for i in (-1,1):
            q.bow([(11*i,-6,7),(8*i,18,9),(2*i,9,9),(0,15,7)],J,2.3,.72)
            q.block(7*i,10,7,4,2,4,L)
        q.block(0,10,7,2.1,3.5,2.1,'lime_stained_glass');q.pole(0,8,7,12,VL)
        return '生命之湖西岸树根栈道、翡翠树冠与湖心倒影'

    if k=='tiandou':
        street(g,ROYAL,12)
        for s in (-1,1):
            q=N(0,18*s)
            split_arch(q,7,6,QQ,'cut_sandstone',EL)
            banners(q,11,9,2,'cut_sandstone','blue_wool',EL)
        trail(g,0,-28,0,30,3,'smooth_stone','cut_sandstone',SL)
        return '天斗御道、金线星芒纹和两道仪门'
    if k=='tiandou_palace':
        q=N(0,15)
        for x in (-29,-19,19,29):anchor(q,x,0,13,QQ,G,EL)
        for side in (-1,1):
            q.bow([(31*side,12,0),(34*side,24,2),(21*side,28,3),(20*side,22,3)],'cut_sandstone',2,.71)
            q.oval(24*side,18,-2,6,4,G,.81)
        q.wall(-4,1,4,1,0,0,Q)
        trail(g,0,2,0,35,5,RO,'cut_sandstone',G)
        crest(g,0,-1,22,8,12,G,EL)
        split_arch(N(0,29),10,7,QQ,G,EL)
        return '太极殿前朝会红毯、羽饰金柱与拱门'
    if k=='yuexuan':
        # Existing five-storey footprint is retained. The light façade is held off the walls.
        q=N(0,17)
        for side in (-1,1):
            for u in (8,14):q.pole(u*side,0,0,49,F)
        for n in range(5):
            h=8+10*n
            q.wall(-15,0,15,1,h,h,TW)
            for s in (-1,1):
                q.bow([(0,h+1,0),(11*s,h-2,-1),(17*s,h+1,-1),(18*s,h+4,0)],CO,1,.58)
                lamp(q,10*s,h-3,-1,EL,F,1)
                for i in range(5):q.pole(s*(8+i),h-5+i%3,-1,h-1,WG)
        q.oval(0,13,0,5.5,5.5,Q,1)
        for i in range(-3,4):q.pole(i,10-abs(i)//2,0,17-abs(i)//2,'chain')
        q.stroke([(-4,9,-1),(-1,8,-1),(4,10,-1)],F)
        return '月轩五层檐廊、垂穗与琴弦圆窗'
    if k=='tiandou_arena':
        fighting_ring(g,0,-63,49,36,24,BLUE)
        split_arch(N(0,-18),9,8,PZ,LC,SL)
        banners(N(0,-8),12,11,3,'cut_sandstone','cyan_wool',SL)
        trail(g,0,0,0,-27,4,PB,D,SL)
        return '皇家斗魂场冠廊、对阵旗和进场通道'
    if k=='tiandou_auction':
        for t in sweep(8,pi/8):
            q=radial(g,t,17)
            anchor(q,0,0,8,'cut_sandstone',Q,PL)
            q.bow([(0,9,0),(0,17,0),(0,23,-2),(0,27,-13)],CO,1,.58)
            q.pt(0,12,0,PL)
        g.torus(0,0,27,4,'cut_sandstone',1.12)
        g.torus(0,0,28,4,PL)
        g.bulb(0,30,0,2,3,2,'purple_stained_glass');g.pillar(0,0,28,31,PL)
        for s in (-1,1):bench(N(0,20),s*6,0,Q)
        return '拍卖大厅八点穹顶、紫晶天窗与等候席'
    if k=='tangmen':
        q=N(0,21);gate(q,7,6,EAST)
        for s in (-1,1):
            q.oval(10*s,5,-1,3,3,CO)
            for i in range(6):
                a=tau*i/6;q.stroke([(10*s,5,-1),(10*s+4*sin(a),5+4*cos(a),-1)],FR)
            q.pt(10*s,5,-2,EL)
            villa(V(23*s,8,pi*s/2),5,6,EAST)
        trail(g,-26,15,22,15,2,PD,CO,EL)
        return '唐门机关门轮、双工坊与铸造通廊'
    if k=='wuhun_shengdian':
        q=N(0,17);split_arch(q,7,9,QQ,'cut_sandstone',PL)
        for i in (-1,1):
            for k2 in range(3):
                q.bow([(8*i,14,-1),(10*i,17,-1),(i*(12+k2*3),12+k2*2,0),(i*(15+k2*2),17+k2*3,0)],'cut_sandstone',1.21,.42)
            q.pole(11*i,0,0,17,P)
        q.oval(0,16,0,4,4,G);q.block(0,16,0,2,2,1,PL)
        crest(g,0,-1,24,9,6,'cut_sandstone',PL)
        return '天斗圣殿六翼门楣、晶心与礼仪台'
    if k=='lanshi':
        q=N(0,18)
        gate(q,6,5,BLUE);banners(q,11,8,2,LC,'lime_wool',VL)
        for s in (-1,1):
            oak(V(15*s,13,0),0,12,0,1.5,3)
            villa(V(17*s,22,pi/2*s),4,5,BLUE)
        trail(g,0,0,0,29,2,PZ,LC,VL)
        return '新史莱克碧瓦校门、双学社和花木步道'
    if k=='tiandou_college':
        q=N(0,-13)
        split_arch(q,10,7,PZ,Q,SL)
        for i in (-1,1):
            for n in range(3):anchor(q,i*(15+7*n),4,9+n*2,QQ,LC,SL)
            q.bow([(i*10,13,0),(i*18,8,1),(i*27,12,3),(i*32,18,4)],Q,1.3,.6)
        crest(g,0,-1,0,16,8,PZ,SL)
        trail(g,0,-28,0,35,4,'smooth_stone',LC,SL)
        return '天斗皇家学院阶梯校庭、学级灯柱和院徽'
    if k=='qibao':
        # Seven translucent facets orbit the existing treasure pagoda.
        for i,a in enumerate(sweep(7)):
            q=V(23*sin(a),-26+20*cos(a),-a)
            color=[RG,O,Y,'lime_stained_glass',CG,BL,VG][i]
            anchor(q,0,0,5+i%2,P,LC,SL)
            q.block(0,10,0,2.4,4.6,2.4,color)
            q.pole(0,7,0,13,SL)
            q.oval(0,10,0,3.2,4.7,G)
        trail(g,0,-33,0,9,3,QQ,LC,SL)
        bridge(N(0,-17),10,25,0,QQ,LC,SL)
        return '七宝琉璃宗七彩晶柱、白石拱廊与琉璃主轴'
    if k=='landian':
        q=N(0,15)
        for s in (-1,1):
            q.stroke([(10*s,0,0),(10*s,7,0),(7*s,12,0),(3*s,15,0)],D,2.5,1.32)
            q.stroke([(10*s,4,-2),(9*s,9,-2),(4*s,10,-2),(6*s,13,-2),(0,15,-2)],SL,.78)
            q.stroke([(7*s,12,0),(11*s,16,0),(13*s,21,0)],LC,1.9,.6)
            q.bow([(3*s,14,-1),(7*s,11,-2),(2*s,9,-3),(8*s,5,-2)],LC)
        q.oval(0,14,0,3,3,BI);q.block(0,14,0,1.8,1.8,1.8,SL)
        crest(g,0,-1,0,10,5,LC,SL)
        return '双龙角雷门、分叉雷线和蓄电阵纹'
    if k=='xiangjia':
        q=N(0,10)
        for s in (-1,1):
            anchor(q,11*s,0,11,PB,'polished_granite',EL)
            q.bow([(12*s,7,0),(7*s,4,-1),(6*s,13,-1),(10*s,17,-1)],'bone_block',2.34,.45)
            q.block(9*s,9,0,2.4,3.6,2,PB)
        q.wall(-11,0,11,1,9,11,SG)
        for j in range(-7,8,2):q.pt(j,10,-1,'chiseled_stone_bricks')
        trail(g,0,-10,0,17,3,PB,FR,EL)
        return '象甲宗重甲梁、象牙门柱和厚石主路'
    if k=='hunt':
        for i,a in enumerate(sweep(6)):
            q=radial(g,a,32);villa(q,4,8,CEDAR)
            banners(q,5,8,2,F,'green_wool',EL)
            q.wall(-2,-2,2,2,3,3,W)
        for x in (-18,-9,9,18):
            g.pillar(x,18,0,2,F);g.set(x,3,18,'target')
        trail(g,-30,8,30,8,1,'coarse_dirt','dirt_path',M)
        return '皇家猎场六座哨棚、练习靶和巡猎道'
    if k=='luori':
        # Layer the colour on the dry banks. The original springs remain physically unchanged.
        for i,a in enumerate(sweep(16)):
            q=radial(g,a,17)
            hot=cos(a)>.01
            m,light,tint=(RO,EL,RG) if hot else (PI,SL,WG)
            if i%8 in [1,4,6]:
                crystal(g,q.pos(0,-1),1 if hot else -1,0,5+(i%3),2,.53,m,light,tint)
            else:
                q.block(0,1,0,2.51,1.6,1.9,m)
                q.pt(0,2,-1,light);q.pt(1,2,-1,tint)
            for s in (-1,1):
                q.pt(s*2,0,2,M);q.pt(s*2,1,2,AZ if hot else L)
        for a in (-pi/2,pi/2):villa(radial(g,a,25),4,4,BLUE)
        g.disk(0,0,-1,21,'mossy_stone_bricks',20.1)
        return '冰火两仪眼乳白和朱红两侧结晶、药圃及观泉亭'
    if k=='jialing':
        q=N(0,-17)
        for s in (-1,1):
            for i in (11,24):
                x=s*i
                q.wall(x-3,-3,x+3,3,0,15,SG)
                q.wall(x-4,-4,x+4,4,14,16,DB)
                for u in range(-4,5,2):q.pole(x+u,16,-4,18,DB)
                q.wall(x-1,-4,x+1,-4,4,14,R)
                q.pole(x,7,-5,13,EL)
            q.wall(11*s if s>0 else -24,-1,24*s if s>0 else -11,1,9,12,SG)
        q.wall(-11,0,11,1,10,13,DB)
        q.oval(0,5,0,9.5,6,PD,1.74,0,pi)
        q.oval(0,5,-2,9.5,6,CO,.6,0,pi)
        roof(q,0,17,0,12,4,DB,CO,TW,EL)
        banners(q,7,14,2,CO,'red_wool',EL)
        trail(g,0,-33,0,29,4,PD,CO,EL)
        return '嘉陵关四座垛楼、瓮城二门和军旗御道'


    if k=='haoshan':
        gate(N(0,17),6,5,EAST)
        for x in (-15,15):
            q=N(x,14);villa(q,5,5,EAST)
            q.wall(-2,1,2,2,0,1,DB);q.wall(-1,0,1,0,1,1,EL);q.wall(-2,0,2,0,2,2,FR)
            q.wall(-2,-4,2,-4,0,0,F)
        trail(g,0,22,0,-18,1,'coarse_dirt',PB,'rooted_dirt')
        return '村口铁匠铺、风箱、低调的黑瓦山门'
    if k=='haotian':
        q=V(0,0,0)
        mountain_chain(q,2,45,5)
        for v in (2,45):
            for s in (1,-1):
                anchor(q,4*s,v,5,PD,FR,EL)
                q.stroke([(s*4,7,v),(s*2,2,v)],'chain')
        q.block(0,-17,48,10.4,17,10.4,'stone')
        q.wall(-5,45,5,51,-2,-1,SG)
        for s in (-1,1):
            q.bow([(s*6,7,2),(s*8,-4,21),(s*5,-4,35),(s*6,7,45)],B,.8)
        gate(N(0,-22),7,6,EAST)
        trail(g,0,-35,0,1,2,PD,FR,EL)
        return '昊天宗跨峰铁索桥、护索、落脚岩台和山门'
    if k=='xierweisi':
        fighting_ring(g,26,-41,32,25,19,IVORY)
        split_arch(N(0,-5),7,6,SA,'cut_sandstone',EL)
        for u in (-12,12):stall(N(0,9),u,0,'orange_wool')
        trail(g,-16,6,20,6,2,SA,'cut_sandstone',EL)
        return '暖色拱形竞技场、双摊和通往看台的街廊'
    if k=='balake':
        gate(N(0,8),6,6,ROYAL)
        banners(N(0,2),9,10,2,SA,'green_wool',EL)
        for s in (-1,1):
            q=N(15*s,12);villa(q,4,4,CEDAR)
            q.wall(-2,2,2,2,0,1,'hay_block')
        trail(g,-18,-5,23,-5,2,SG,SA,EL)
        return '王国粮市、堆谷亭与绿金城旗'
    if k=='longxing':
        q=N(0,-11)
        for s in (-1,1):
            q.bow([(s*14,0,1),(s*12,16,2),(s*6,12,0),(0,15,-1)],'cut_red_sandstone',2,.72)
            q.stroke([(s*12,3,0),(s*13,12,0),(s*8,15,0)],SA,1.2,.67)
        q.block(0,14,-1,2.1,2.3,1.4,EL)
        for n in range(4):stall(V(-13,0,pi/2),n*8-15,0,['orange_wool','cyan_wool','yellow_wool','red_wool'][n])
        trail(g,-18,0,9,0,2,SA,'cut_red_sandstone',EL)
        return '边境四行商栈、双翼行门和砂岩商路'
    if k=='xingluo':
        street(g,BLOOD,13)
        for sign in (1,-1):
            q=N(sign*12,14);anchor(q,0,0,9,FR,'cut_sandstone',EL)
            q.block(0,11,-.5,3.1,3.1,2.5,Q)
            for s in (-1,1):
                q.stroke([(s,11,-3),(s*2,12,-3)],B)
                q.stroke([(s*2,12,0),(s*3,15,0)],P,1,.5)
                q.pole(s,8,-3,10,'bone_block')
            q.pt(0,10,-3,EL)
        trail(g,0,-26,0,24,3,'smooth_red_sandstone',B,EL)
        return '星罗白虎石像、黑金环路与赤砂长街'
    if k=='xingluo_palace':
        q=N(0,10)
        split_arch(q,11,10,PB,G,PL)
        for s in (-1,1):
            for n in range(3):
                u=s*(18+n*8)
                anchor(q,u,0,13-n*2,FR,G,PL)
                q.wall(u-2,-2,u+2,-2,4,11-n*2,'purple_wool')
                q.pt(u,9-n*2,-3,G)
        q.oval(0,18,-1,5,5,PL)
        for s in (-1,1):q.stroke([(s*4,19,-2),(s,17,-2)],'purple_concrete',1)
        trail(g,0,-3,0,24,4,PD,G,PL)
        return '星罗皇宫虎目穹门、两列紫旗和深色御道'
    if k=='gengxin':
        q=N(0,-14);gate(q,7,6,EAST)
        for i in (-1,1):
            for j in range(2):
                x=i*(11+j*6)
                q.wall(x-2,-2,x+2,2,0,4,DB)
                q.wall(x-1,-1,x+1,1,4,10+3*j,FR)
                q.wall(x-2,-2,x+2,2,10+3*j,11+3*j,CO)
                q.wall(x-1,-3,x+1,-3,1,2,EL)
                for u in (-1,0,1):q.pole(x+u,1,-4,3,'iron_bars')
            q.oval(i*9,9,-3,4,4,CO,.92)
            for n in range(4):
                a=n*pi/2;q.stroke([(i*9,9,-3),(i*9+4*sin(a),9+4*cos(a),-3)],PD)
        street(g,EAST,8)
        return '铁匠公会四座高炉、铜质传动轮和铁砧街心'
    if k=='hanhai':
        street(g,PORTSIDE,9)
        gate(N(0,11),7,6,PORTSIDE)
        for x in (-17,17):
            q=N(x,0);stall(q,0,0,'cyan_wool')
            q.pole(6,0,2,13,F)
            for n in range(6):q.wall(1+n,2,7,2,5+n,5+n,'white_wool')
        trail(g,-36,0,18,0,2,PZ,LC,SL)
        return '海城风帆、渔市、蓝铜港门和通海大道'
    if k=='haiji':
        q=V(0,0,pi/2)
        for x in (-6,6):
            q.wall(x-1,-5,x+1,38,-1,-1,W)
            for z in range(0,39,6):
                q.pole(x+int(x/6),-3,z,1,F);q.pt(x+int(x/6),2,z,EL)
        for d in (2,17,35):q.wall(-7,d-1,7,d+1,-1,-1,W)
        ship=V(-27,-18,0)
        for i in range(-14,15):
            r=max(0,round(4*(1-(i/14)**2)))
            for z in range(-r,r+1):
                ship.pole(i,0,z,1+(abs(z)==r)+int(abs(i)>11),F if i%3 else TW)
        for i,h in [(-7,13),(3,18)]:
            ship.pole(i,1,0,h+2,TW)
            ship.wall(i-5,0,i+5,0,h,h,W)
            for n in range(8):
                for u in range(-4,5):ship.pt(i+u,h-1-n,round(sin(n*pi/7)*2+1),'white_wool' if u else 'cyan_wool')
            ship.pt(i,h+3,0,EL)
        for i in (-13,13):bough(ship,i,0,6,CEDAR)
        return '双泊位栈桥、整帆商船、桩灯与登船横道'
    if k=='zizhen':
        gate(N(0,11),5,5,(B,F,AM,PL))
        for s in (-1,1):
            q=N(s*14,19)
            q.pole(0,0,0,13,TW)
            q.bow([(0,2,0),(s*8,7,0),(s*9,9,0),(s*5,12,0)],F)
            for h in range(7,13):q.wall(-2,-1,2,-1,h,h,'purple_wool')
            q.oval(0,9,-2,1.7,1.7,PL)
            q.block(0,14,0,1.6,2.2,1.6,AM)
        street(g,(AM,F,Q,PL),8)
        return '紫珍珠岛港寨、挂帆和珠光路标'
    if k=='haishen_dian':
        q=N(0,-10)
        for i in range(7):
            for s in (-1,1):
                x=s*(9+i%2)
                anchor(q,x,-6*i,6+i%3,P,G,SL)
                q.pt(x,2,-6*i-1,'prismarine_bricks')
        trident(N(0,-12),20,.82)
        q.oval(0,18,1,10,10,G)
        q.oval(0,18,0,9.4,9.4,SL)
        trail(g,0,-16,0,30,4,QQ,G,SL)
        g.disk(0,0,-1,8,PZ,7)
        return '海神殿七对引路柱、金色中轴与三叉戟光轮'
    if k=='haima':
        # Preserve the ring of water as a traversal test. No continuous walkway over the sea.
        for i,a in enumerate(sweep(7)):
            q=radial(g,a,19)
            q.block(0,-3,0,2,3.5,2,PZ)
            q.pole(0,-3,0,4,LC)
            q.oval(0,4,0,2,2.7,Q)
            q.block(0,4,0,1.4,1.8,1.36,SL)
            q.bow([(-4,0,-1),(-2,3,0),(3,1,0),(5,5,-1)],PI)
        trident(N(0,-4),15,.58)
        g.disk(0,0,-1,7,'cut_sandstone',6)
        return '海中海悬浮潮标、海马圣柱冠饰与完整水路'
    if k=='wuhun_city':
        # Sixfold city axis. The centre and the duelling lines stay open.
        for i,a in enumerate(sweep(6,pi/6)):
            q=radial(g,a,37)
            anchor(q,0,0,11,P,G,PL)
            q.oval(0,14,-1,3,4,G)
            for s in (-1,1):q.stroke([(0,11,-2),(s*4,16,-1),(s*3,18,-1)],Q)
        crest(g,0,-1,6,25,6,'cut_sandstone',PL)
        for s in (-1,1):
            for k2 in range(4):bough(N(0,0),s*13,k2*7+10,6,IVORY)
        trail(g,0,-36,0,-7,4,Q,G,EL)
        return '武魂城六向广场、阶前仪仗灯与空旷比武区'
    if k=='jiaohuang':
        # Reframe the existing hall rather than replacing its chambers.
        for s in [-1,1]:
            for j in (0,1,2):
                q=N(s*(13+12*j),12+3*j)
                anchor(q,0,0,20-j*3,P,G,PL)
                q.oval(0,16-j*2,0,6,7,G)
                q.stroke([(0,22-j*2,0),(s*5,25-j*2,0),(s*6,31-j*2,0)],Q,1.7,.51)
            q=N(0,11)
            for n in range(3):
                q.bow([(0,22,-1),(s*(7+n*4),20+n*2,-4),(s*14,25+n*2,-3),(s*(17+n*3),28+n*2,-2)],G,1.7,.51)
        q=N(0,13)
        split_arch(q,10,12,Q,G,PL)
        q.oval(0,24,0,5.7,5.7,PL);q.block(0,24,0,2.8,3.7,2.7,AM)
        trail(g,0,4,0,43,4,QQ,'cut_sandstone',PL)
        crest(g,0,-1,28,12,6,G,PL)
        return '教皇殿六柱、三对羽饰、白金礼道与仪门'
    if k=='shalu_town':
        q=N(-8,-13)
        gate(q,5,5,BLOOD)
        q.oval(0,10,0,3,3,CC)
        for i in (-1,1):
            q.pole(i*4,0,0,8,B)
            lamp(q,i*4,4,-1,EL,R,2,RG)
        trail(g,0,0,-11,-20,2,PD,R,EL)
        return '酒馆入口、冷月徽记和深红色引路灯'
    if k=='jibei':
        for i,a in enumerate(sweep(11,pi/11)):
            if i in (5,10):continue
            q=radial(g,a,28+i%4)
            x,_,z=q.pos(0,0)
            crystal(g,(x,-3,z),-x*.16,-z*.15,8+3*(i%4),3,.48,PI,SL,BI,5)
            q.block(0,1,0,4.1,2.3,4.1,S)
        villa(V(14,17,-pi/2),4,4,(DB,TW,PI,SL))
        g.disk(0,0,-1,14,PI,13.4)
        return '极北断冰群、避风雪棚和冰晶追踪圈'
    if k=='shalu_city':
        q=N(0,-20)
        split_arch(q,13,13,B,PD,PL)
        for i in (-1,1):
            anchor(q,i*17,0,23,DB,B,PL)
            q.wall(i*17-2,-3,i*17+2,-3,6,20,'red_wool')
            for j in (0,1,2):
                q.stroke([(i*(9+j*3),14,0),(i*(9+j*3),26+3*j,0)],OB,1.36,.52)
        q=V(0,-40,0)
        q.block(0,49,0,13,13,3.7,VG)
        q.block(0,49,0,12.3,12.3,2.7,AM)
        q.oval(0,49,2,12,12,PL,1)
        q.oval(0,49,3,11,11,MG)
        q.block(0,49,3,5,5,1,PL)
        trail(g,0,0,0,-47,4,R,PD,EL)
        return '漆黑城门、高悬紫月与血色入口长街'
    if k=='pit':
        fighting_ring(g,0,-36,44,44,19,BLOOD)
        split_arch(N(0,6),9,8,PD,R,EL)
        for s in (-1,1):blade(N(0,5),s*13,0,0,0,17,B,R)
        return '地狱杀戮场外圈拱肋、双剑入口与候战线'
    if k=='bazaar':
        q=N(0,0)
        for u in (-16,-7,7,16):
            stall(q,u,9,'red_wool' if abs(u)>8 else 'purple_wool',B)
            bough(q,u,5,7,BLOOD)
        trail(g,-24,0,24,0,2,B,AG,EL)
        return '地底暗市篷摊、低垂帆布和商贩灯'
    if k=='throne':
        q=N(0,-17)
        for s in (-1,1):
            anchor(q,14*s,0,16,B,AG,EL)
            blade(q,s*9,1,-1,s*2,26,PD,R)
        q.oval(0,15,0,14,14,B,1.3)
        q.oval(0,15,-1,13,13,EL)
        blade(q,0,1,0,0,31,R,AG)
        crest(g,0,-1,0,16,8,R,EL)
        return '杀神祭坛剑阵、暗金血印和挑战留白'
    raise KeyError(k)


def bake(out):
    guards=protected()
    placements={}
    notes=[]
    palette={}
    for n,(k,(dim,name,x0,y0,z0)) in enumerate(SITES.items(),1):
        g=Grid(7001+n);g.floor=48
        design=build(k,g)
        if not design:raise ValueError(k)
        close=[(x,y,z) for a,x,y,z in guards if a==dim and abs(x0-x)<=132 and abs(z-z0)<=132]
        kept=0
        count=0
        for (xx,zz),col in sorted(g.columns.items()):
            x=x0+xx;z=z0+zz
            towers=[b for a,b,c in close if abs(x-a)<=3 and abs(z-c)<=3]
            for ii,m in enumerate(col):
                if not m:continue
                h=ii-g.floor;y=y0+h
                if not (0 if dim else -64)<=y<(256 if dim else 320):continue
                if any(b-1<=y<=b+4 for b in towers):
                    kept+=1;continue
                mat=g.palette[m]
                p=palette.setdefault(mat,len(palette))
                place=(dim,x,y,z)
                if place in placements:continue
                # Only pavement may be overlaid. A bridge is allowed to occupy air at y-1.
                placements[place]=(p,n,1 if h==-1 else 0)
                count+=1
        notes.append([n,k,name,design,x0,y0,z0,count,kept])
    chunks=collections.defaultdict(list)
    for (dim,x,y,z),(p,n,flag) in placements.items():
        chunks[dim,x>>4,z>>4].append(((x%16)*16+(z%16),y,p,n,flag))
    buf=bytearray(b'DLT1')
    buf+=struct.pack('>H',len(palette))
    for name in palette:
        raw=name.encode('ascii')
        buf+=struct.pack('>H',len(raw))+raw
    buf+=struct.pack('>H',len(chunks))
    for (a,cx,cz),pts in sorted(chunks.items()):
        buf+=struct.pack('>BiiH',a,cx,cz,len(pts))
        for pt in sorted(pts):buf+=struct.pack('>BhHBB',*pt)
    out.mkdir(exist_ok=True,parents=True)
    path=out/'towns.dlt'
    path.write_bytes(compress(buf,compresslevel=7,mtime=0))
    doc=['# 地标增建清单','',
     '以下为可选地图副本，独立于首领战场。原建筑、容器和传送落点保留。脚下只允许改指定种类的普通路面，新增构件只填空气。不同地图存在遮挡时会跳过占用位置，实际改动量见工具报告。','',
     '| 编号 | 地标 | 设计 | 坐标 | 设计方块 |','|---:|---|---|---|---:|']
    for n,k,name,design,x,y,z,c,e in notes:
        doc.append(f'| {n} | {name} | {design} | {x}, {y}, {z} | {c:,} |')
    doc+=['','第 42 至 45 项在杀戮之都维度。每个位置只增建一套，避免重复放置。保留了 '+str(len(guards))+' 处传送点与 NPC 周围的落脚空间。','',
        '## 原著依据','',
        '索托斗魂场的椭圆形和二十四处分场取自[第二十四章](https://www.kanunu8.com/book6/douluodalu/85012.html)，在原有看台上以二十四处外拱表达。昊天宗的山峰铁索参考[第一百四十九章](https://www.kanunu8.com/book6/douluodalu/85155.html)，为游戏通行加了窄桥面。杀戮之都的月色和漆黑城门参考[第一百三十五章](https://www.luoxia123.com/douluodalu/448724.html)。武魂城六向广场和高处的殿宇参考[第一百二十一章](https://www.kanunu8.com/book6/douluodalu/85123.html)。海神岛保留水路和高处神殿，参考[第二百二十章](https://www.kanunu8.com/book6/douluodalu/85236.html)。','',
        '方块配色、尺寸、分区、装饰和战斗平台为适配当前地图的原创设计。旧城街巷与宫殿内部没有整体推平，旧任务仍沿用原坐标。']
    (out/'地标清单.md').write_text('\n'.join(doc)+'\n',encoding='utf8')
    print('districts',len(notes),'blocks',len(placements),'chunks',len(chunks),'palette',len(palette),'gz',path.stat().st_size,'protected',len(guards))
if __name__=='__main__':bake(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'scripts/motion/world')
