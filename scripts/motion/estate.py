"""Make a single offline WebGL viewer from the same block plans, no world data or online files."""
import sys,gzip,base64,json,struct
from pathlib import Path
import architecture as a
import towns as t
colors={}
def shades(hexes):
    for row in hexes.strip().splitlines():
        item,*cells=row.split()
        for k in cells:colors[k]=int(item,16)
shades("""
131b2a obsidian black_terracotta
282537 polished_blackstone polished_blackstone_bricks blackstone
3b3e4c deepslate_bricks
252933 deepslate_tiles
4c5058 chiseled_deepslate polished_deepslate
555c6a polished_basalt
6e7781 iron_bars chain
92959c stone cracked_stone_bricks stone_bricks chiseled_stone_bricks
a8aabb andesite polished_andesite gravel
c1bec4 smooth_stone
976c6c polished_granite
e4e0ce bone_block
e0d7be white_terracotta
f6f5f4 smooth_quartz chiseled_quartz_block white_wool
dce1e8 quartz_bricks polished_diorite
f7e4dd quartz_pillar
e6e1e9 calcite
f4feff snow_block
936232 spruce_planks
72412f stripped_spruce_wood mud_bricks
57301e dark_oak_wood
774733 jungle_wood brown_wool
723538 mangrove_wood
613e35 brown_terracotta
997052 coarse_dirt rooted_dirt
c7a464 dirt_path stripped_oak_wood
a37f5c bookshelf
2b5546 dark_oak_leaves
609151 jungle_leaves moss_block
80a941 azalea_leaves lime_wool
4b763c mangrove_leaves green_wool
9dba6d flowering_azalea_leaves
55887d mossy_cobblestone mossy_stone_bricks
f5aaba cherry_leaves pink_wool
c87c88 cherry_wood pink_terracotta
36b272 emerald_block
529794 warped_hyphae warped_planks
286669 dark_prismarine
559e94 prismarine
6dbaaa prismarine_bricks
2e9f94 oxidized_copper waxed_oxidized_cut_copper stripped_warped_hyphae
6291b2 light_blue_terracotta
458eec blue_ice
95cbff packed_ice
454975 blue_terracotta
5a6070 cyan_terracotta
c16742 cut_copper
bb5738 red_sandstone smooth_red_sandstone cut_red_sandstone
e2b65f cut_sandstone
eed694 smooth_sandstone
a94439 red_terracotta
bc2535 nether_wart_block red_mushroom_block red_wool
681f27 red_nether_bricks
3d1f2b nether_bricks
5c3e68 purple_terracotta
be82be purpur_block
6d3f9f purple_concrete purple_wool
9762ed amethyst_block
432468 crying_obsidian
f6c44a raw_gold_block yellow_wool
ffdb59 gold_block
493448 gilded_blackstone
647180 gray_wool
ddb048 hay_block
e46d28 orange_wool
afaeac light_gray_wool
f5ddcd target
4e64bc blue_wool
2796ae cyan_wool
ceffff sea_lantern
fff29a ochre_froglight
f5c5ff pearlescent_froglight
d5ffae verdant_froglight
6c73ea blue_stained_glass
47d8ed cyan_stained_glass
95efff light_blue_stained_glass
ffe371 yellow_stained_glass
94ed89 lime_stained_glass
f390ff magenta_stained_glass
bb7dfa purple_stained_glass
f888bf pink_stained_glass
ff5e3c red_stained_glass
ff9b45 orange_stained_glass
e0f6ff white_stained_glass
""")
subjects=['泰坦巨猿','天青牛蟒','冰碧帝皇蝎','深海魔鲸王','胡列娜','邪月','焱','古榕','唐昊','波塞西','唐晨','唐三','比比东']
texts=[
'密林包围裂开的石门。古树的板根伸向场边，近身躲避区内没有障碍。',
'断角和蛇脊从瀑布边伸出，湖边铺上青绿的波纹，水面只做景观。',
'六折冰纹对应晶簇分叉，顶部收进穹洞，场地中间保留稳定的落脚区。',
'搁浅的双桅船与巨大肋骨分出海沟。大潮退去，回望身后的紫瞳。',
'三重庭院环绕玫瑰色石台，九束狐尾从中央金环上沿展开。',
'相对的双月彼此错开，冷光弧廊和月刃轨迹形成呼应。',
'熔炉用封闭的发光砖与橙色玻璃造出热浪源头，保留近身战落脚处。',
'七座高阁围成弧形，龙骨脊椎越过白桥，在主门前垂首。',
'瀑布下是锻造台，两侧的昊天锤在山门下形成剪影。',
'最外圈的七根圣柱环绕长阶。海神殿高悬在金色三叉戟的后方。',
'封闭的黑石狱厅内，八道锁链从上层弧拱垂下，剑阵仍未显现。',
'练习场保留木制屋檐。蓝银藤穿过檐下，沿着训练场的边缘向上生长。',
'以六向长廊、宫殿双塔和教皇席为主体。仪仗收在边缘，中央留给战斗。']
after={4:'海面破开，鲸身化人。紫晶和浪头包围露天台，踩亮潮眼可以获得临时生命。',11:'锁链断开，修罗剑冢露出真形。进入祭印后防御或躲开攻击可激活它。',12:'由蓝银校场转入跨山铁索之间。引导重锤砸向藤心，借此制造失衡。',13:'大殿变作悬丝蛛巢。近身对准紫色蛛茧普攻，可以削弱蛛甲。'}
def emit(g,origin,lo,hi):
    buff=bytearray()
    pal=[(0,0)]
    for name in g.palette[1:]:
        kind=name.split('[')[0]
        rgb=colors[kind]
        glow=245 if 'froglight' in kind or kind=='sea_lantern' else 115 if 'stained_glass' in kind else 45 if kind in ('gold_block','blue_ice','amethyst_block')else 0
        pal.append((rgb,glow))
    count=0
    for (x,z),col in sorted(g.columns.items()):
        i=lo
        while i<hi:
            if not col[i]:i+=1;continue
            start=i;m=col[i]
            while i<hi and col[i]==m:i+=1
            buff+=bytes([x+128,z+128,start-origin+64,i-1-origin+64,m])
            count+=i-start
    return {'count':count,'pal':pal,'runs':base64.b64encode(gzip.compress(buff,6,mtime=0)).decode()}
def main(dest):
    data=[]
    for i,(id,first,second) in enumerate(a.SITES,1):
        g=a.construct(i)
        opt=dict(id=id,actor=subjects[i-1],group=0,num=i)
        data.append({**opt,'name':first,'info':texts[i-1],'other':len(data)+1 if second else -1,**emit(g,26,0,90)})
        if second:data.append({**opt,'name':second,'info':after[i],'other':len(data)-1,'stage':2,**emit(g,118,90,215)})
    for n,(id,(d,title,x,y,z))in enumerate(t.SITES.items(),1):
        g=t.Grid(7001+n);g.floor=48;text=t.build(id,g)
        data.append(dict(id=id,name=title,group=1+d,info=text,num=n,coord=f'{x}  /  {y}  /  {z}',other=-1,**emit(g,48,0,195)))
    html=(Path(__file__).parent/'estate.html').read_text('utf8')
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(html.replace('/*BLOCKS*/[]',json.dumps(data,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
    print(len(data),dest.name,dest.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
