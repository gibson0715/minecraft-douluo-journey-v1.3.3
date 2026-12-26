"""Hand-authored scenery for the 13 arenas. Rebuild with python scripts/motion/architecture.py."""
from masonry import *
import json,sys
from dataclasses import dataclass
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'mod/src/main/resources/data/douluoui/arenas'
SITES=[
    ('titan_ape','星斗 · 巨木断谷',''),
    ('azure_bull_python','星斗 · 生命之湖',''),
    ('ice_scorpion','极北 · 永冻冰窟',''),
    ('deep_sea_whale','魔鲸海域 · 沉船海沟','深海魔鲸王 · 紫晶怒潮'),
    ('hu_lie_na','武魂城 · 狐影花庭',''),
    ('xie_yue','武魂城 · 弦月回廊',''),
    ('yan','武魂城 · 熔岩试炼场',''),
    ('gu_rong','七宝琉璃宗 · 龙骨山门',''),
    ('tang_hao','昊天 · 飞瀑铸台',''),
    ('bo_sai_xi','海神岛 · 环形海',''),
    ('tang_chen','杀戮之都 · 血色牢狱','修罗 · 剑冢'),
    ('tang_san','史莱克 · 蓝银林地','昊天 · 铁索孤峰'),
    ('bi_dong','武魂城 · 教皇大殿','噬魂 · 悬丝蛛巢')]
@dataclass
class Inlay:
    base:str
    alt:str
    rim:str
    foil:str
    light:str
    tint:str
    lip:str
    n:int=8
    form:str='ring'

OB='obsidian';DB='deepslate_bricks';DT='deepslate_tiles';PD='polished_deepslate';B='polished_blackstone'
G='gold_block';AG='gilded_blackstone';Q='smooth_quartz';P='quartz_pillar';QQ='quartz_bricks'
SL='sea_lantern';EL='ochre_froglight';AM='amethyst_block';CC='crying_obsidian'
BI='blue_ice';PI='packed_ice';S='snow_block';C='calcite';PZ='prismarine_bricks';D='dark_prismarine'
LC='oxidized_copper';Y='yellow_stained_glass';CG='cyan_stained_glass';WG='white_stained_glass'
LG='light_blue_stained_glass';MG='magenta_stained_glass';VG='purple_stained_glass';BL='blue_stained_glass'
RG='red_stained_glass';PL='pearlescent_froglight';VL='verdant_froglight'
R='red_nether_bricks';BK='blackstone';WT='warped_planks';CO='cut_copper'
M='moss_block';J='jungle_wood';TW='dark_oak_wood';W='spruce_planks';F='stripped_spruce_wood'
FR='polished_basalt';SA='smooth_sandstone';ME='mud_bricks';SG='stone_bricks';PB='polished_andesite'
RO='red_terracotta';NET='nether_bricks';GG='gray_stained_glass';O='orange_stained_glass'
def leaves(kind):return kind+'_leaves[persistent=true]'
L=leaves('azalea');AZ=leaves('flowering_azalea')
sets=[
 Inlay('rooted_dirt','coarse_dirt','mossy_stone_bricks',W,VL,'lime_stained_glass',M,5,'root'),
 Inlay(D,WT,PZ,LC,SL,CG,'prismarine',7,'wave'),
 Inlay('light_blue_terracotta','cyan_terracotta',PI,C,SL,LG,BI,6,'flake'),
 Inlay('blue_terracotta',D,FR,LC,SL,CG,PZ,9,'wave'),
 Inlay('pink_terracotta','white_terracotta','red_sandstone','cut_sandstone',PL,'pink_stained_glass',RO,9,'petal'),
 Inlay(PD,DT,QQ,'stripped_warped_hyphae',SL,LG,B,2,'crescent'),
 Inlay('brown_terracotta',NET,B,CO,EL,O,R,7,'fissure'),
 Inlay('smooth_stone',PB,P,'chiseled_quartz_block',VL,CG,QQ,7,'shard'),
 Inlay(SG,PB,'cracked_stone_bricks',F,EL,Y,FR,4,'forge'),
 Inlay(PZ,'prismarine',Q,'cut_sandstone',SL,CG,LC,7,'fork'),
 Inlay(R,NET,PD,AG,EL,RG,OB,8,'chain'),
 Inlay(W,'stripped_oak_wood',WT,'stripped_warped_hyphae',VL,CG,'stripped_spruce_wood',6,'root'),
 Inlay(QQ,'polished_diorite','cut_sandstone','purpur_block',PL,VG,Q,6,'crest')]
upper={
 4:Inlay('purple_terracotta','blue_terracotta',B,AM,PL,VG,CC,9,'shard'),
 11:Inlay(PD,B,'polished_blackstone_bricks','nether_wart_block',EL,RG,R,8,'blade'),
 12:Inlay('andesite',SG,FR,'chiseled_stone_bricks',EL,Y,DB,4,'forge'),
 13:Inlay('purple_terracotta','black_terracotta',NET,'purpur_block',PL,MG,CC,8,'web')}
def radial(g,theta,r):
    return g.rot(sin(theta)*r,cos(theta)*r,-theta)
def sweep(n,shift=0):
    return [tau*i/n+shift for i in range(n)]
def field(g,p,high):
    """A flat unobstructed area with inlaid distance marks, motifs and concealed lamps."""
    f=p.form
    for x in range(-39,40):
        for z in range(-39,40):
            r=hypot(x,z)
            if r>38:continue
            a=atan2(x,z);k=a*p.n
            s=abs(sin(.5*k));v=cos(k);t=abs(x)+abs(z)
            rr=r
            if f in ('chain','forge','blade'):rr=.55*r+.45*max(abs(x),abs(z))
            if f=='wave':rr=r+1.1*sin(k*.0+3*a+r*.29)*min(1,r/9)
            if f=='web':rr=r*(1+.038*cos(k))
            m=p.base
            if f in ('root','petal','wave','fissure'):
                if sin(r*.87+k*.0+2.5*sin(a*4+r*.19))>.54:m=p.alt
            elif ((x//5 if x>=0 else (-x)//5)+(abs(z)//5))%2:m=p.alt
            if r>30:m=p.lip if (int(a*24/pi+.5)%2)else p.rim
            if abs(rr-5.95)<.43 or abs(rr-21.5)<.48 or 27<r<27.65:m=p.rim
            if abs(rr-12.6)<.36 or abs(r-29.6)<.46:m=p.foil
            ink=False
            if 6.3<r<26:
                if f=='root':ink=abs(sin(k*.5+.7*sin(r*.24)))<.8/r or abs(r-17.5+2.2*v)<.34
                if f=='flake':
                    u=abs((a+pi/6)%(pi/3)-pi/6);d=r*cos(u);h=r*sin(u)
                    ink=h<.61 or any(abs(d-h-zz)<.61 and h<4 for zz in (8,13,18))
                if f=='wave':ink=abs(sin(k*.5-r*.14))<1.35/r and 12<r<23 or abs(rr-20+sin(k+r*.09)*1.7)<.44
                if f=='petal':ink=abs(r-(8+15*(.5+.5*v)**.68))<.7 or s<.049 and 13<r<20
                if f=='crescent':
                    d=hypot(abs(x)-7,z);h=hypot(abs(x)-4,z+3*(1 if x>0 else -1))
                    ink=abs(d-15)<.55 and h>14 or abs(h-14)<.55 and d<15
                if f=='fissure':ink=abs(sin(.5*k+.23*sin(r*1.23)+.19*cos(r*.37)))<1/r
                if f in ('blade','shard','crest'):ink=abs(abs(sin(k*.5))-.68*(1-abs(r-16)/9))<.052
                if f=='forge':ink=(abs(x)<1 or abs(z)<1) or 22<=t<=23
                if f=='fork':ink=(abs(x)<.6 or abs(x)==4 and 8<z<17) or abs(hypot(x,z-12)-4)<.6 and z<=12
                if f=='web':ink=s<1.26/r or abs(rr-16.9)<.27
                if f=='chain':
                    d=abs((a+pi/8)%(pi/4)-pi/8)
                    ink=abs(hypot(r*sin(d)*1.7,(r*cos(d)-7)%5-2.5)-2.2)<.6
            if ink:m=p.foil
            if r<5 and r<1.25+2.8*max(0,v):m=p.rim
            lamp=(x%7==0 and z%7==0 or abs(rr-22)<.67 and s<.17 or 28.4<r<29.1 and cos(16*a)>.2)
            if lamp:m=p.tint;g.set(x,-2,z,p.light)
            elif high:g.set(x,-2,z,p.rim)
            g.set(x,-1,z,m)
            if 31.8<=r<=34.6:
                ht=3+int(1.27+1.25*cos(a*16))
                g.pillar(x,z,0,ht,p.lip)
                if 32<=r<33:g.set(x,1,z,p.rim)
                if 31.8<=r<32.6 and cos(a*24)>.4:g.set(x,2,z,p.light)
                g.set(x,ht+1,z,p.foil)
    # Upper islands have a stepped underside. Lower rooms get their own vaults.
    if high:
        for y,r in [(-3,33),(-4,30),(-5,26)]:g.disk(0,0,y,r,p.lip,r-1.8)
    for a in sweep(p.n):
        q=radial(g,a,30.9)
        q.wall(-1,0,1,1,0,1,p.rim)
        q.pole(0,2,0,4,p.foil);q.pt(0,3,-1,p.light)
        q.pt(0,5,0,p.rim)

def lamp(q,u,y,v,light=EL,frame=B,chain=0,glass=Y):
    if chain:q.pole(u,y+2,v,y+2+chain,'chain')
    for h in [-1,1]:
        q.pt(u,y+h,v,frame);q.pt(u+h,y,v,glass);q.pt(u,y,v+h,glass)
    q.pt(u,y,v,light)
def beacon(q,u,y,v,n,p):
    for d,h in [(2,1),(1,3)]:
        q.wall(u-d,v-d,u+d,v+d,y,y+h,p.rim if d==2 else p.foil)
    q.pole(u,y+3,v,y+n,p.lip)
    for i in (-1,1):q.pole(u+i,y+2,v,y+n-2,p.rim)
    q.block(u,y+n,v,2.4,1.18,2.4,p.foil)
    q.pole(u,y+n+1,v,y+n+3,p.light)
    for i in (-1,1):
        q.pole(u+i,y+n+1,v,y+n+3,p.tint);q.pole(u,y+n+1,v+i,y+n+3,p.tint)
    q.block(u,y+n+4,v,2,1,2,p.rim)
    q.pole(u,y+n+5,v,y+n+7,p.foil)

def crystal(g,p,dx,dz,height,r,slope,m,bright,sheen,side=4):
    """Rooted faceted spire, with a seam down the exposed side."""
    x,y,z=p
    for n in range(height):
        u=n/height
        a=x+u*dx;b=z+u*dz
        t=r*max(.04,1-u*.32-max(0,(u-slope)/(1-slope))*.68)
        for i in range(floor(a-t),ceil(a+t)+1):
            for k in range(floor(b-t),ceil(b+t)+1):
                phi=atan2(k-b,i-a)
                f=hypot(i-a,k-b)*cos((phi+pi/side)%(tau/side)-pi/side)
                if f>t:continue
                color=bright if f<.38*t and n%4!=0 else sheen if f>=t-1.1 and cos(phi+.7)>.33 else m
                g.set(i,y+n,k,color)
        if t<.77:g.set(a,y+n,b,sheen)
def coral(q,u,y,v,h,color,tip,lights):
    for inv in (-1,1):
        q.bow([(u,y,v),(u+inv*1.3,y+h*.22,v),(u+inv*h*.41,y+h*.26,v+1),(u+inv*h*.48,y+.8*h,v)],color,1.25,.6)
        for j in range(1,4):
            q.pole(u+inv*(j+1),y+.25*h+j*.9,v,y+.52*h+j*.85,tip if j%2 else color)
            q.pt(u+inv*(j+1),y+.52*h+j*.85,v-1,lights)
    q.pole(u,y,v,y+h,color)
    q.block(u,y+h,v,1.1,1.7,1.1,tip)
def oak(q,u,h,v,thickness=2,kind=0):
    g=q.g
    wood=[TW,J,'mangrove_wood','cherry_wood','warped_hyphae'][kind]
    leaf=[leaves('dark_oak'),leaves('jungle'),leaves('mangrove'),leaves('cherry'),L][kind]
    flower=[L,AZ,L,'pink_wool',AZ][kind]
    s=g.rand
    shift=s.choice([-1,1])*h*.13
    q.bow([(u,-1,v),(u+shift*.65,h*.18,v+1),(u-shift*.65,h*.67,v-1),(u+shift,h*.83,v)],wood,thickness*1.25,thickness*.6)
    for i in (-1,1):
        q.bow([(u,h*.22,v),(u+i*thickness,h*.18,v-1),(u+i*5,0,v),(u+i*h*.39,-1,v-4)],wood,thickness,.57)
    for i in range(7):
        ang=i*2.4
        x=u+sin(ang)*h*(.18+.16*(i%2))+shift*.4;z=v+cos(ang)*h*.27
        y=h*(.69+i*.045)+s.uniform(-1,1)
        q.bow([(u,h*.43,v),(u,h*.57,v),(x,y-.3*h,z),(x,y,z)],wood,thickness*.71,.63)
        rr=h*s.uniform(.18,.28)
        q.block(x,y,z,rr,rr*.54,rr*.92,leaf)
        q.block(x-1,y+rr*.21,z+1,rr*.75,rr*.42,rr*.67,flower if i%3==0 else leaf)
        if i%2==1 and h>14:
            q.pole(x,y-5,z,y-2,wood)
            q.pt(x,y-6,z,EL if kind==3 else VL)
            for a in (-1,1):
                q.pole(x+a*2,y-s.randint(4,8),z,y,leaf)
def strut(q,u,y,v,h,m,foil,base,light):
    q.wall(u-2,v-2,u+2,v+2,y,y+1,base)
    q.wall(u-1,v-1,u+1,v+1,y+1,y+h,m)
    q.pole(u,y+2,v-2,y+h-1,foil)
    q.pole(u,y+5,v-2,y+h-4,light)
    for k in (2,3,h-2,h):
        q.block(u,y+k,v,2.71,1,2.71,foil if k in (3,h-2) else base)
    q.wall(u-2,v-2,u+2,v+2,y+h+1,y+h+2,base)
    q.wall(u-1,v-1,u+1,v+1,y+h+3,y+h+3,foil)
def archway(q,rx,h,m,foil,core):
    for side in (-1,1):strut(q,rx*side,0,0,h,m,foil,m,core)
    q.oval(0,h,0,rx,rx*.83,m,2,0,pi)
    q.oval(0,h,-1,rx-2,rx*.83-2,foil,1,0,pi)
    q.oval(0,h,-2,rx+1,rx*.83+1,foil,.55,0,pi)
    for a in [pi*.25,pi*.5,pi*.75]:q.block(cos(a)*rx,h+sin(a)*rx*.83,-2,1.2,2.1,1.2,core)
def nave(q,width,h,depth,m,base,foil,tint,light,tall=0):
    for d in (0,depth):
        q.wall(-width,d,width,d,0,h,base)
        q.wall(-width-1,d-1,width+1,d+1,h,h+1,foil)
        q.wall(-width-2,d-1,width+2,d+1,h+2,h+3,m)
        if d>0:continue
        for i in range(-width,width+1,6):
            strut(q,i,0,d-2,h-1,m,foil,base,light)
        for j in range(-width+3,width,6):
            q.wall(j-1,d-1,j+1,d-1,4,h-3,light)
            q.wall(j-1,d-2,j+1,d-2,4,h-3,tint)
            q.oval(j,h-3,d-2,1.6,2.7,foil,0,0,pi)
            q.pt(j,h-2,d-2,light)
    for i in (-1,1):q.wall(width*i,0,width*i,depth,0,h,m)
    for v in range(-1,depth+2):
        dy=h+3+round(min(v+1,depth+1-v)*.8)
        q.wall(-width-1,v,width+1,v,dy-1,dy,base)
        for i in (-1,1):q.pt(i*(width+1),dy,v,foil)
    if tall:
        for i in (-1,1):
            u=i*(width-1)
            for level in range(3):
                w=4-level
                q.wall(u-w,1,u+w,7,h+level*4,h+level*4+3,m)
                q.wall(u-w-1,0,u+w+1,8,h+level*4+3,h+level*4+3,foil)
                q.pole(u,h+level*4,0,h+level*4+2,light)
            for k in range(tall):
                w=round(4*(1-k/tall))
                q.block(u,h+12+k,4,w+.7,1.34,w+.7,base if k%4 else foil)
            q.pole(u,h+12+tall,4,h+15+tall,foil)
def roof(q,u,y,v,w,d,tile,foil,wood,light,spire=3):
    # Concave roof and high corner tips. Projecting beams have lit ends.
    for j in range(-d,d+1):
        t=1-abs(j)/d
        for i in range(-w,w+1):
            s=abs(i)/w
            h=round(y+(.24*t+.76*t*t)*d*.93+max(s**6*(1-t)**3,0)*3.2)
            q.pole(i+u,h-1,v+j,h,foil if abs(j)==d or abs(i)==w or j==0 else tile)
            if abs(i)==w and abs(j)>=d-1:q.pt(i+u,h+1,v+j,foil)
    for i in range(-w+2,w,4):
        q.wall(u+i,v-d,u+i,v+d,y-2,y-1,wood)
        q.pt(u+i,y-2,v-d,light)
    q.wall(u-w,v,u+w,v,y+d-1,y+d,foil)
    for sign in (-1,1):
        x=u+sign*(w-1)
        q.stroke([(x,y+d,v),(x+sign*2,y+d+1,v),(x+sign*3,y+d+spire,v)],foil)
        lamp(q,x,y-4,v-d+1,light,wood,2)
def shrine(q,u,v,w,h,d,stories,tile,wood,foil,wall,light):
    q.wall(u-w-1,v-d-1,u+w+1,v+d+1,0,2,wall)
    y=2
    for level in range(stories):
        q.wall(u-w,v-d,u+w,v-d,y,y+h,wall)
        q.wall(u-w,v+d,u+w,v+d,y,y+h,wall)
        for i in (-1,1):q.wall(u+w*i,v-d,u+w*i,v+d,y,y+h,wood)
        for x in range(-w,w+1,4):
            q.pole(u+x,y,v-d-1,y+h,wood)
            if x>w-3:continue
            q.wall(u+x+1,v-d-1,u+x+3,v-d-1,y+2,y+h-2,light)
            q.pole(u+x+2,y+2,v-d-2,y+h-2,wood)
            q.wall(u+x+1,v-d-2,u+x+3,v-d-2,y+4,y+4,wood)
        q.wall(u-w-1,v-d-1,u+w+1,v-d-1,y+h-1,y+h,wood)
        roof(q,u,y+h+2,v,w+3,d+3,tile,foil,wood,light)
        y+=h+5
        w=max(4,w-2);d=max(3,d-1)
def bridge(q,y,r,v,m,foil,light,arc=3):
    h=round(y-arc)
    for u in range(-r,r+1):
        f=u/r;s=round(y-arc*f*f)
        q.wall(u,v-2,u,v+2,s-1,s,m)
        for k in (-2,2):
            q.pt(u,s+2,v+k,foil)
            if u%4==0:
                q.pole(u,s,v+k,s+3,m);q.pt(u,s+4,v+k,light)
        if u%12==0 and abs(u)>r*.39:q.wall(u-1,v-1,u+1,v+1,0,s,m)
    for side in (-1,1):
        q.bow([(0,y-1,v-2),(side*r*.6,y-1,v-2),(side*r*.88,y*.52,v-2),(side*r*.88,0,v-2)],foil,1.2)
def ribs(g,p,dome,baseY=14):
    for a in sweep(p.n):
        q=radial(g,a,32)
        q.bow([(0,0,0),(0,dome-4,1),(0,dome,-5),(0,dome,-32)],p.rim,2,.68)
        q.bow([(0,0,-1),(0,dome-7,0),(0,dome-1,-5),(0,dome-1,-32)],p.foil,1,.6)
        lamp(q,0,baseY,-9,p.light,p.foil,max(1,dome-baseY-7),p.tint)
    for radius,y in [(7,dome-2),(11,dome-3),(17,dome-6)]:
        g.torus(0,0,y,radius,p.rim,1)
        g.torus(0,0,y-1,radius,p.light,0)
    g.bulb(0,dome-4,0,4,4,4,p.tint)
    g.bulb(0,dome-4,0,2,3,2,p.light)
def crags(g,first,second,n,h,r=45,step=11):
    for a in sweep(n,.04):
        v=g.rand
        q=radial(g,a,r+v.uniform(-1.5,3))
        top=h*v.uniform(.56,1.3)
        for i in range(4):
            hh=top*(1-i*.172)
            q.block(v.uniform(-4,4),hh*.44,v.uniform(0,5),step-i,hh*.6,step-i,first if i%2==0 else second)
def fringe(g,p,n,fn):
    for i,a in enumerate(sweep(n)):
        fn(radial(g,a,34),i)


def forest(g,p,high):
    crags(g,'mossy_cobblestone','andesite',14,17,45,10)
    for i,a in enumerate(sweep(15,pi/15)):
        q=radial(g,a,37+3*(i%2))
        oak(q,0,33+i*13%18,2,4+i%3,1 if i%3==0 else 0)
        for k in (-1,1):
            q.bow([(k,17,2),(k*3,4,-2),(k*5,4,-5),(k*9,0,-6)],TW,2.5,.85)
            q.block(k*5,7,-4,3.6,2.2,3.3,L)
            q.pt(k*4,5,-6,VL)
    q=g.rot(0,36,0)
    # Broken Dawn monolith, lashed together by the roots of the old forest.
    for i in (-1,1):
        q.stroke([(14*i,0,0),(13*i,18,0),(10*i,24,0),(3*i,26,0)],'mossy_stone_bricks',3.4,2)
        q.stroke([(14*i,0,-3),(13*i,18,-3),(10*i,24,-3),(3*i,26,-3)],F,1)
        q.stroke([(6*i,20,-2),(3*i,18,-2),(2*i,15,-2),(1*i,13,-2)],L,1.35)
        q.bow([(16*i,21,1),(12*i,19,-3),(8*i,10,-3),(20*i,7,-2)],TW,1.3)
    q.oval(0,13,-1,7,7,'mossy_cobblestone',1.7)
    q.oval(0,13,-3,5.3,5.3,VL,.72)
    for i in (-1,1):
        q.stroke([(i*6,12,-3),(i*2,9,-3),(i*2,8,-3)],EL,1)
    q.block(0,14,-3,1.8,3,1,M)
def lake(g,p,high):
    for i,a in enumerate(sweep(16)):
        q=radial(g,a,42)
        oak(q,0,18+i*19%16,0,2.8,2 if i%2==0 else 1)
        # Still water behind the ledge, with no fluid updates.
        q.wall(-10,-8,10,7,0,1,D);q.wall(-10,-9,10,6,2,3,CG)
        for k in range(-6,7,3):
            q.pt(k,1,-7,SL)
            q.block(k,4,-6,2.1,.5,1.8,'moss_block')
            q.block(k,5,-6,1.1,.8,1.1,'pink_wool')
        if i%2:continue
        q.bow([(-16,2,2),(-12,21,2),(8,22,2),(17,2,2)],LC,2,1)
        q.bow([(-16,2,0),(-12,21,0),(8,22,0),(17,2,0)],SL,.55)
    # Twin horns emerge from a stepped cataract. A folded serpent spine crosses behind it.
    q=g.rot(0,36,0)
    for i in (-1,1):
        q.bow([(2*i,2,0),(17*i,14,0),(20*i,13,0),(23*i,32,0)],PZ,4.6,.45)
        q.bow([(2*i,2,-3),(17*i,14,-2),(20*i,13,-1),(23*i,32,0)],SL,1.4,0)
        for n in range(4):
            q.block(i*(14-n),11+n*2,1,4,5,4,LC)
    for x in range(-8,9):
        q.pole(x,0,1,18-abs(x)//2,BI)
        q.pole(x,4,0,17-abs(x)//2,LG if x%4 else SL)
        q.block(x,5,-1,1.4,1.15,1.2,WG)
    q.oval(0,20,-2,8,8,PZ,2)
    q.oval(0,20,-4,7.5,7.5,SL)
    q.block(0,20,-2,3.5,3.5,3.5,CG)
    q.block(0,20,-2,2,2,2,VL)
def glacier(g,p,high):
    crags(g,PI,BI,22,26)
    for i,a in enumerate(sweep(30)):
        q=radial(g,a,36+i%3)
        h=14+(i*19)%27
        x,_,z=q.pos(0,0,0)
        crystal(g,(x,0,z),-x*.16,-z*.16,h,3.9+i%2,.45,BI,SL,PI,5)
        q.block(2,3,-2,4.7,2,4,S)
        q.bow([(0,0,4),(0,27,1),(0,44,-4),(0,46,-32)],PI,2.2,.5)
        if i%3==1:
            q.stroke([(0,39,-10),(0,31,-10),(0,21,-10)],BI,2.55,.4)
            q.stroke([(0,33,-11),(0,25,-11)],SL,1,.32)
        q.pt(0,6,-5,SL)
    for r,y in ((31,31),(25,37),(17,42),(10,44)):
        g.torus(0,0,y,r,LG,1.5)
        g.torus(0,0,y-1,r,SL)
    q=g.rot(0,28,0)
    for j in range(6):
        a=pi/3*j
        q.stroke([(0,17,0),(11*sin(a),17+11*cos(a),0)],C,1,.78)
        for i in (-1,1):q.stroke([(5*sin(a),17+5*cos(a),0),(10*sin(a+.41*i),17+10*cos(a+.41*i),0)],SL)
    q.oval(0,17,0,3,3,SL)
    q.block(0,17,-.1,2.5,2.5,2.5,BI)
def wreck(q,w=17):
    for x in range(-w,w+1):
        t=abs(x/w)
        n=round(4.8*(1-t*t));y=round(8+6*t*t*t)
        for v in range(-n,n+1):
            if -9<x<-6 and v<1:continue
            q.pole(x,y-round((n-abs(v))*.7)-2,v,y,W if x%4 else TW)
            if v==-n and x%2:q.pt(x,y+1,v,F)
        if x%3 and x>0:q.pt(x,y-2,-n-1,EL)
    q.stroke([(w-2,12,0),(w+6,17,0)],F,1.3,.6)
    q.stroke([(-w,8,0),(-w,16,1)],TW,2)
    for x,h in ((-12,20),(1,31),(10,22)):
        q.stroke([(x,8,0),(x-3,h,0)],TW,1,.55)
        q.stroke([(x-8,h-3,0),(x+4,h-3,0)],F)
        for side in (-1,1):
            q.bow([(x-3,h,0),(x-3+5*side,12,0),(x+9*side,10,0)],'chain')
        for k in range(-5,6):
            for n in range(0,7-(abs(k*7+x)%4)):
                if (x+k+n)%9:q.pt(x+k-2,h-4-n,-1-round(1.86*sin(pi*n/6)),'bone_block' if k%4 else 'gray_wool')
    for i in [-14,1,12]:lamp(q,i,7,-5,EL,TW,3)
def trench(g,p,high):
    crags(g,D,OB,17,26,46,12)
    # Broken hulls above the trench, lit through wavering layers of blue glass.
    wreck(radial(g,.23,40))
    wreck(radial(g,3.84,44))
    for i,a in enumerate(sweep(22)):
        q=radial(g,a,34+i%3)
        if i not in (0,1,2,12,13,14,15):
            q.bow([(0,-1,5),(0,9,3),(0,22,-2),(0,25,-11)],'bone_block',2.43,.5)
            q.bow([(0,0,3),(0,9,1),(0,22,-3),(0,25,-11)],PZ,1.1,.5)
        coral(q,1,3,-1,6+i%6,AM if i%2 else 'red_mushroom_block',CC if i%2 else RO,PL if i%2 else EL)
        for z in (-4,-9):
            q.bow([(0,36,z),(0,19+i%6,z-2),(0,18,z+1),(0,12+i%4,z)],CG,1.12,.6)
            q.pt(0,13+i%4,z,SL)
    for i in range(-41,42):
        for k in range(-41,42):
            r=hypot(i,k)
            if r>42:continue
            y=round(37+1.6*sin(k*.31)+.7*cos((i+k)*.29))
            g.set(i,y,k,BL if (k//7)%2 else CG)
            if i%3==0 and k%3==0:g.set(i,y+1,k,PZ)
            if (i-k)%23==0:g.set(i,y+1,k,SL)
    # A luminous eye hangs beyond the prows. The same pupil becomes the second arena's sky gate.
    q=g.rot(-5,29,0)
    q.oval(0,17,0,6.8,4.55,PZ,1.12)
    q.oval(0,17,-1,5.9,3.9,PL)
    q.block(0,17,0,4.9,3.2,1.7,AM)
    q.block(0,17,-1,1,3.1,1,CC)
def storm(g,p,high):
    for i,a in enumerate(sweep(18)):
        q=radial(g,a,35)
        h=14+int(12*(1+sin(3*a)))
        x,_,z=q.pos(0,0,0)
        crystal(g,(x,-1,z),-x*.18+4*cos(a),-z*.18-4*sin(a),h,3.4+i%3,.38,CC,PL,AM,5)
        q.bow([(-6,1,0),(-5,h*.7,-2),(12,h*1.07,-4),(14,h*.74,-6)],VG,1.4,.5)
        if i%2:
            q.bow([(-12,2,0),(-4,18,-10),(7,23,-9),(16,13,-7)],BI,2.85,.41)
            q.bow([(-12,2,-1),(-4,18,-11),(7,23,-10),(16,13,-7)],PI,1.46,.35)
            q.bow([(-12,2,-2),(-4,18,-12),(7,23,-11),(16,13,-7)],SL,.82,0)
        for k in range(4):q.block(k*3,8+k*3,-5,1,1,1,PL if k%2 else AM)
    q=g.rot(0,27,0)
    for n,m in [(11,AM),(10,PL),(7,CC),(5,PL)]:q.oval(0,19,0,n,n,m,1 if n in (7,11) else .55,2.1,7.35)
    for sign in [-1,1]:
        q.stroke([(sign*4,32,.1),(sign*2,27,0),(sign*4,24,0),(0,18.5,0)],PL,1.5,.6)
        q.bow([(0,7,0),(sign*10,0,0),(sign*18,13,0),(sign*22,10,0)],AM,2,.55)


def fox(g,p,high):
    # Warm rose garden below the papal terraces. Behind the seat, nine different tail arcs.
    for a in sweep(6):
        q=radial(g,a,38)
        nave(q,18,10,6,SA,'white_terracotta',RO,'pink_stained_glass',EL,4)
    for i,a in enumerate(sweep(12,pi/12)):
        q=radial(g,a,32)
        oak(q,0,12+i%3,1,1.55,3)
        q.wall(-2,-2,2,-1,0,3,SA)
        q.block(0,4,-1,4.2,1.5,1.6,AZ)
        if i%3==1:lamp(q,0,6,-2,PL,CO,2,MG)
    q=g.rot(0,29,0)
    for k in range(-4,5):
        s=k/4;side=1 if s>=0 else -1
        a=18*s;y=28-14*s*s
        path=[(0,4,0),(a,6,-1),(a-side*7,y-4,-1),(a+side*2,y,0)]
        q.bow(path,'pink_terracotta',1.75,.67)
        q.bow([(x,h,z-1)for x,h,z in path],PL,.84,.39)
        q.block(a+side*2,y,0,1.3,2.2,1.35,MG)
    q.oval(0,9,-2,6,6,G,.84)
    for side in (1,-1):
        q.stroke([(0,4,-2),(side*4,8,-2),(side*5,16,-2),(0,11,-2)],SA,1.7,1)
        q.stroke([(side*3,10,-4),(side,8,-4)],EL)
def moon(g,p,high):
    # Paired crescents on opposing axes, linked by broken colonnades.
    for i,a in enumerate(sweep(12,0)):
        q=radial(g,a,35)
        if i%3:
            archway(q,8,9,B,QQ,SL)
            bridge(q,21,10,2,PD,QQ,SL,2)
            continue
        side=(-1 if i%2 else 1)
        q.oval(0,17,0,14,14,PD,2.1)
        q.oval(0,17,-2,13,13,SL,.7)
        for j in range(-12,13):
            d=sqrt(12*12-j*j)
            for k in range(ceil(-d),floor(d)+1):
                if hypot(k-5*side,j+2)<12:continue
                q.pt(k,j+17,0,PI if (k+j)%3 else SL)
        q.oval(5*side,15,-1,12,12,SL,.68,.6 if side==-1 else pi+.6,pi-1.45 if side==-1 else tau-1.45)
        for d in (1,-1):strut(q,14*d,0,0,18,PD,QQ,B,SL)
    g.torus(0,0,27,34,PD,1.13)
    g.torus(0,0,26,33,SL)
    for a in sweep(12,.23):
        q=radial(g,a,32);lamp(q,0,14,-3,SL,PD,11,LG)
def kiln(g,p,high):
    crags(g,BK,FR,21,25,45,10)
    for i,a in enumerate(sweep(14)):
        q=radial(g,a,36)
        # Ceramic sluices filled with froglight and glass, no lava damage or updates.
        if i%2:
            for u in (-6,6):strut(q,u,0,0,21,FR,CO,BK,EL)
            q.wall(-3,0,3,1,2,21,EL);q.wall(-3,-1,3,-1,2,20,O)
            for y in (5,13,21):
                q.wall(-5,-2,5,-2,y,y+1,B)
                q.wall(-5,-3,5,-3,y,y,CO)
            for u in (-2,0,2):q.pole(u,2,-2,20,B)
            for u in range(-4,5):q.pt(u,22+abs(u),0,R)
        else:
            q.block(0,6,0,5,6,5,FR)
            for sign in (-1,1):
                q.bow([(sign*3,1,0),(sign*10,13,0),(sign*4,14,0),(sign*3,23,0)],R,3.5,.5)
                q.bow([(sign*3,1,-2),(sign*10,13,-2),(sign*4,14,-2),(sign*3,23,0)],EL,1.23,.45)
            q.bow([(0,4,0),(4,17,0),(-4,19,0),(0,30,0)],'red_terracotta',4,.56)
            q.bow([(0,4,-3),(4,17,-3),(-4,19,-2),(0,30,-1)],O,2,.53)
            q.block(0,8,-4,2.9,3.2,1.8,EL)
    for y,r in ((23,37),(27,42)):g.torus(0,0,y,r,CO,.8)
def dragon(g,p,high):
    for a in sweep(7):
        q=radial(g,a,43)
        shrine(q,0,3,8,6,4,3,PZ,TW,'cut_sandstone',Q,VL)
        bridge(q,9,18,-9,QQ,LC,VL)
    # A pale fossil coils above the seven pagodas.
    pts=[]
    for i in range(64):
        a=.13+tau*i/68; y=16+4*sin(3*a)+i*.15
        q=radial(g,a,32)
        pts.append(q.pos(0,y,0))
        q.block(0,y,0,2.3,1.9,2.2,'bone_block')
        if i%2:continue
        q.stroke([(0,y+1,0),(0,y+3,1),(2,y+5,2)],Q,1.3,.4)
        q.bow([(0,y,0),(0,y-3,-4),(0,y-6,-4),(0,y-8,-2)],'bone_block',1.4,.47)
        q.pt(0,y-2,-3,VL)
    g.path(pts,Q,1.65,1)
    q=radial(g,0,29)
    q.block(0,18,0,6,4,5,'bone_block')
    q.block(0,15,-3,4.1,2.2,6,Q)
    for s in (-1,1):
        q.stroke([(s*3,20,0),(s*7,26,1),(s*6,29,0),(s*9,32,1)],'bone_block',2.35,.55)
        q.stroke([(s*5,19,-4),(s*2,18,-5)],D,1.63)
        q.stroke([(s*5,19,-5),(s*2,18,-6)],VL,.81)
        q.stroke([(s*3,15,-8),(s*4,12,-7)],'bone_block',1,.52)
        q.bow([(s*2,16,-7),(s*14,18,-6),(s*8,11,-6),(s*13,9,-7)],LC)
def waterfall(q,n,h):
    for i in range(-n,n+1):
        dep=sin(i*1.41)
        y=h-abs(i)//2
        q.pole(i,0,0,y,PZ)
        q.pole(i,1,-1,y,BI if i%3 else SL)
        q.pole(i,2,-2+dep,y+dep,LG if i%5 else WG)
        q.block(i,4+dep,-3,2,1.8,2.1,PI if i%4 else SL)
def forge(g,p,high):
    crags(g,'andesite','stone',21,32,45,10)
    for n in (0,1,2,3):
        q=radial(g,n*pi/2,37)
        waterfall(q,10,31 if n%2==0 else 19)
        for s in (-1,1):
            q.wall(-4+s*14,0,4+s*14,1,0,24,FR)
            q.wall(-2+s*14,-1,2+s*14,0,0,28,PD)
            q.pole(s*14,2,-2,27,'chiseled_stone_bricks')
        if n%2==0:bridge(q,22,19,-4,DB,F,EL,5)
        else:shrine(q,0,3,12,7,5,2,DB,TW,CO,ME,EL)
    for a in sweep(4,pi/4):
        q=radial(g,a,33)
        q.wall(-4,-3,4,5,0,3,DB)
        for i in (-5,5):strut(q,i,0,0,13,FR,CO,DB,EL)
        roof(q,0,15,0,9,6,DB,CO,TW,EL)
        q.wall(-3,-2,3,2,4,6,B)
        q.wall(-2,-1,2,1,6,8,FR)
        q.wall(-4,-2,4,2,9,10,B)
        q.pole(-2,10,-1,14,F)
        q.wall(-4,-2,0,0,13,15,PD)
        q.pt(-3,14,-3,EL)
def trident(q,y=21,scale=1,foil=G,gem=SL):
    def path(xs,r=1):q.stroke([(u*scale,y+h*scale,v)for u,h,v in xs],foil,r*scale,.75*scale)
    path([(0,-14,0),(0,6,0),(0,13,0)],1.25)
    for i in (1,-1):
        path([(0,-1,0),(5*i,1,0),(6*i,5,0),(5*i,9,0)],1)
        path([(0,4,0),(1.6*i,8,0),(0,13,0)],1)
        path([(1*i,-2,0),(7*i,1,0),(9*i,4,0)],1)
    q.block(0,y,-1,2.3*scale,2.6*scale,2,gem)
def sea(g,p,high):
    # Seven sentinels around a white stair leading to the sanctuary, seen from the lower landing.
    for i,a in enumerate(sweep(7,pi/7)):
        q=radial(g,a,34)
        h=[17,14,19,25,19,14,17][i]
        strut(q,0,0,0,h,P,LC,Q,SL)
        q.wall(-2,-2,2,2,h+3,h+4,'cut_sandstone')
        q.block(0,h+6,0,2.6,3.5,2.5,[BI,AM,'emerald_block',SL,'emerald_block',AM,BI][i])
        q.oval(0,h+6,0,4.4,5.6,G,.55)
        for k in (1,-1):
            q.bow([(k*3,1,0),(k*6,7,0),(k*6,h*.89,0),(k*3,h,0)],QQ,1.6,.56)
    for i,a in enumerate(sweep(18)):
        q=radial(g,a,41)
        q.wall(-9,-7,9,6,0,2,D)
        q.wall(-9,-7,9,6,3,4,CG)
        q.bow([(-7,4,0),(-2,11,-4),(8,5,-3),(14,8,0)],PI,1.85,.45)
        if i%2:coral(q,-7,3,-4,7,LC,PI,SL)
    q=g.rot(0,33,0)
    for i in range(27):
        y=4+i
        q.wall(-9,i,9,i,0,y-1,Q)
        q.wall(-9,i,9,i,y,y,'cut_sandstone' if i%4==0 else QQ)
        for s in (-1,1):
            q.pole(s*10,2,i,y+2,PZ)
            q.pt(s*10,y+3,i,G if i%2 else SL)
    q.wall(-19,27,19,42,0,31,PZ)
    nave(g.rot(0,62,0),18,40,8,Q,QQ,G,CG,SL,7)
    q=radial(g,0,30)
    q.oval(0,19,0,12,12,Q,1)
    q.oval(0,19,-1,11.6,11.6,SL)
    trident(g.rot(0,28,0),17,.92)


def cages(g,p,high):
    ribs(g,p,41)
    for i,a in enumerate(sweep(16)):
        q=radial(g,a,37)
        q.wall(-8,1,8,3,0,30,NET)
        q.wall(-7,0,7,1,6,27,R)
        q.wall(-6,-1,6,-1,6,25,RG)
        for k in (-6,-3,0,3,6):
            q.pole(k,1,-2,26,PD)
            q.pt(k,18,-1,EL)
        for h in [7,12,20,25]:
            q.wall(-7,-3,7,-3,h,h,AG if h>20 else B)
        if i%2==0:continue
        q.bow([(-13,24,-4),(-6,4,-4),(6,5,-6),(14,25,-3)],B,1.19)
        for h in range(8,24,4):q.oval(0,h,-4,1.5,2.2,CO)
        lamp(q,0,6,-4,EL,PD,18,RG)
    for a in [0,pi]:
        q=radial(g,a,30)
        q.oval(0,15,0,9,9,B,2)
        q.oval(0,15,-2,8.4,8.4,EL)
        q.stroke([(-5,22,-2),(0,9,-2),(5,22,-2)],'nether_wart_block',2,.7)
def blade(q,u,y,v,dir,h,material=Q,edge=G):
    handle=u+dir
    for s in (-1,1):
        q.stroke([(u,y,v),(u+dir*.7+s*2.5,y+h*.51,v),(handle+s*2,y+h*.72,v)],material,1,.72)
        q.stroke([(handle,y+h*.73,v),(handle+5*s,y+h*.72,v),(handle+7*s,y+h*.82,v)],edge,1.22,.5)
    q.stroke([(u,y,v),(handle,y+h*.74,v)],material,1.7,.9)
    q.stroke([(u,y+1,v-1),(handle,y+h*.71,v-1)],edge)
    q.pole(handle,y+h*.73,v,y+h,B)
    q.block(handle,y+h*.75,v-1,1.9,2.1,1.8,EL)
    q.block(handle,y+h,v,1.8,1.8,1.8,edge)
def swords(g,p,high):
    crags(g,BK,B,17,13,44,9)
    for i,a in enumerate(sweep(20)):
        q=radial(g,a,34)
        if i%5:
            h=11+13*(i%3==1)
            blade(q,0,2,0,(-1)**i*(2+i%3),h,PD if i%3==1 else FR,R)
            q.wall(-3,-1,3,1,0,3,B)
        else:
            blade(q,0,2,1,0,40,'red_terracotta',G)
            q.oval(0,22,4,12.5,12.5,NET,1.74)
            q.oval(0,22,2,12,12,EL,.52)
            for s in (-1,1):
                q.bow([(s*2,10,0),(s*17,17,0),(s*15,24,0),(s*19,26,0)],R,2,.55)
def academy(g,p,high):
    # Exercise court of the academy, wrapped by sprouting blue-silver vines.
    for i,a in enumerate(sweep(6)):
        q=radial(g,a,39)
        shrine(q,0,3,12,6,4,2,D,TW,LC,'white_terracotta',VL)
        for side in (1,-1):
            oak(q,16*side,13+2*(i%3),-2,1.65,1 if i%3 else 4)
            q.bow([(side*16,0,-3),(side*7,9,-18),(side*16,22,-7),(side*6,22,-4)],WT,2.28,.39)
            q.bow([(side*16,0,-4),(side*7,9,-19),(side*16,22,-8),(side*6,22,-5)],SL,.8,.2)
            for n in range(4):
                q.bow([(side*16,0,-1),(side*6,n*3+8,-7),(side*n,3,-7),(side*2,6-n,-6)],LC,1.6,.55)
    ribs(g,p,38,21)
    for i,a in enumerate(sweep(16)):
        q=radial(g,a,31)
        for n in (0,1):
            q.bow([(-12,3,-1),(1,14-n*10,-1),(8,7+n*9,-1),(14,9,0)],WT if n else LC,1,.5)
            q.block(n*9,7-n,-.5,2,1,1.5,VL)
def peak(g,p,high):
    for i,a in enumerate(sweep(8)):
        q=radial(g,a,40)
        y=10+8*(i%2)
        q.block(0,0,0,10,y*1.13,12,'andesite')
        q.block(0,y-1,0,9,2.1,9,SG)
        for s in (-1,1):
            q.block(s*2,y*.36,-6,4.4,y*.74,3.2,FR)
            q.bow([(s*1,y+3,-3),(s*12,1,-8),(s*22,2,-4),(s*29,27,8)],B,1.3)
            q.bow([(s*1,y+6,-2),(s*12,4,-7),(s*22,5,-3),(s*29,30,9)],'chain',.63)
        if i%2:shrine(q,0,4,8,5,4,3,DB,TW,CO,SG,EL)
        else:
            q.wall(-4,-4,4,5,0,11,FR)
            q.wall(-4,-3,4,3,12,13,CO)
            # Massive raised hammer, hanging from suspension chains.
            q.stroke([(-5,11,-2),(3,26,-2)],TW,1.55)
            q.stroke([(-6,30,-2),(11,21,-2)],DB,4.17)
            for k in (-6,-3,8,11):
                h=27-k*.53
                q.stroke([(k-1.8,h-3.4,-5),(k+1.8,h+3.4,-5)],CO,1.15)
            q.block(2,26,-6,2.4,2.4,1,EL)
def cathedral(g,p,high):
    # Six sides and a separate, higher sanctuary on the central axis.
    for i,a in enumerate(sweep(6)):
        q=radial(g,a,37)
        nave(q,18,19+(3 if i%3==0 else 0),9,Q,QQ,'cut_sandstone',VG,PL,7)
        archway(radial(g,a,32),8,11,Q,'cut_sandstone',PL)
        for side in (-1,1):
            q.wall(12*side-1,-6,12*side+1,-6,8,19,'purple_concrete')
            q.pole(12*side,12,-7,18,G)
            q.stroke([(12*side-1,11,-7),(12*side,10,-7),(12*side+1,11,-7)],G)
    ribs(g,p,49,21)
    q=radial(g,0,30)
    for k in range(8):
        q.wall(k-10,k,10-k,k,0,k+1,Q)
        q.wall(k-10,k,10-k,k,k+2,k+2,RO)
    q.oval(0,17,0,8,8,AG,1.33)
    q.oval(0,17,-1,8,8,PL)
    for i in (-1,1):
        for k in range(3):
            q.bow([(i*2,15,-2),(i*8,12+k*3,-2),(i*11,15+k*2,-2),(i*(14-k),20+k*3,-2)],G,1.4,.49)
    q.stroke([(0,9,-2),(0,22,-2)],AM,1.6)
    q.block(0,20,-3,2,2,1,PL)
def silk(g,p,high):
    for i,a in enumerate(sweep(8)):
        q=radial(g,a,31)
        h=31+5*(i%2)
        q.stroke([(0,0,0),(0,h*.65,4),(0,h,0),(0,h+6,-27)],OB,3.46,1)
        q.stroke([(0,0,-2),(0,h*.65,1),(0,h,-3),(0,h+5,-27)],CC,1.77,.57)
        for sign in (-1,1):
            q.stroke([(0,6,4),(sign*7,14,3),(sign*9,19,0),(sign*13,12,-2)],B,2.1,.69)
            q.pole(sign*9,9,0,18,'chain')
            q.block(sign*9,8,0,2.8,4,2.8,'light_gray_wool')
            q.block(sign*9,7,-2,1.5,2.53,1.6,PL)
            q.oval(sign*9,8,-1,2.36,3.67,WG)
        for y in (9,16,24,28):
            q.bow([(0,y,0),(12,y-8,1),(22,y,-9)],'light_gray_wool' if y%2 else WG,.63)
    for y,r in [(30,23),(32,18),(35,13),(37,8)]:
        pts=[]
        for a in sweep(8):pts.append((r*sin(a),y,r*cos(a)))
        g.path(pts+pts[:1],WG,1)
    q=radial(g,0,30)
    q.block(0,19,0,6,7,3,CC)
    for i in range(-3,4):q.block(i*1.5,19+i*i*.58,-2,1,1.5,1.7,PL if i%2 else MG)
BUILD=[forest,lake,glacier,trench,fox,moon,kiln,dragon,forge,sea,cages,academy,cathedral]
ENCORE={4:storm,11:swords,12:peak,13:silk}
def construct(n):
    g=Grid(6001+n)
    for high in [False,True]:
        if high and n not in ENCORE:break
        p=upper[n] if high else sets[n-1]
        g.floor=118 if high else 26
        field(g,p,high)
        (ENCORE[n] if high else BUILD[n-1])(g,p,high)
        y=g.floor
        # Always preserve a flat clear play area, even under the furthest eaves.
        for x in range(-26,27):
            for z in range(-26,27):
                if x*x+z*z>26*26:continue
                assert g.lookup(x,-1,z)!='air'
                g.pillar(x,z,0,9,'air')
        for i in (0,-8,6):
            assert g.lookup(0,-1,i)!='air' and g.lookup(0,0,i)=='air'
        # Deliberate two-cell material signature for old-world / missing architecture fallback.
        g.set(0,-3,0,'chiseled_deepslate')
        g.set(1,-3,0,'chiseled_quartz_block')
    return g
if __name__=='__main__':
    for n in list(map(int,sys.argv[1:])) or range(1,14):
        g=construct(n)
        print(n,SITES[n-1][0],g.save(DEST/('site%02d.dlb'%n)),flush=True)
