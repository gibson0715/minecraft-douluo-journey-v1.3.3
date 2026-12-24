# -*- coding: utf-8 -*-
"""v36：海神九考/神位传承（新维度 douluo:seagod_realm）+ 杀戮之都杀神领域奖励。
只增量生成新函数/新维度，并补丁现有入口；不重跑旧生成器。
"""
import json, math, os, shutil, time

MC = r'D:\Users\32088\桌面\mc'
DP = os.path.join(MC, 'work_gameplay', 'datapack', 'douluo_gameplay')
DATA = os.path.join(DP, 'data')
FUNC = os.path.join(DATA, 'douluo', 'functions', 'gameplay')
SG = os.path.join(FUNC, 'seagod')


def j(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def w(rel, text):
    p = os.path.join(FUNC, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text.replace('\r\n', '\n'))


def wabs(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text.replace('\r\n', '\n'))


def tell_runs(lines):
    """多条 tellraw @s，lines 为 JSON 对象或对象列表。"""
    out = []
    for x in lines:
        out.append('tellraw @s ' + j(x))
    return '\n'.join(out) + '\n'


def btn(text, cmd, hover=None, color='aqua', bold=True):
    d = {'text': text, 'color': color, 'bold': bold,
         'clickEvent': {'action': 'run_command', 'value': cmd}}
    if hover:
        d['hoverEvent'] = {'action': 'show_text', 'contents': {'text': hover, 'italic': False}}
    return [d]


GOLD = ('give @s minecraft:snowball{CustomModelData:2201,display:{Name:\'{"text":"金魂币","italic":false,"color":"gold"}\','
        'Lore:[\'{"text":"斗罗大陆通用货币","italic":false,"color":"gray"}\',\'{"text":"可在悬赏与商队处使用","italic":false,"color":"gray"}\']}} ')
CRYSTAL = ('give @s minecraft:snowball{CustomModelData:2217,display:{Name:\'{"text":"魂环结晶","italic":false,"color":"aqua"}\','
           'Lore:[\'{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}\']}} ')
BONE = ('give @s minecraft:snowball{CustomModelData:2218,display:{Name:\'{"text":"魂骨碎片","italic":false,"color":"gold"}\','
        'Lore:[\'{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}\']}} ')


# ---------------------------------------------------------------- 备份
bak = os.path.join(MC, 'work_gameplay', 'backup', 'pre_v36_seagod_' + time.strftime('%Y%m%d_%H%M%S'))
os.makedirs(bak, exist_ok=True)
shutil.copytree(DP, os.path.join(bak, 'datapack'))
print('backup ->', bak)

# ---------------------------------------------------------------- 维度与群系
dim = {
    'type': 'minecraft:overworld',
    'generator': {
        'type': 'minecraft:flat',
        'settings': {
            'biome': 'douluo:seagod_realm', 'lakes': False, 'features': False,
            'layers': [
                {'block': 'minecraft:bedrock', 'height': 1},
                {'block': 'minecraft:deepslate', 'height': 4},
                {'block': 'minecraft:stone', 'height': 32},
                {'block': 'minecraft:prismarine', 'height': 4},
                {'block': 'minecraft:smooth_quartz', 'height': 3},
            ],
            'structure_overrides': []
        }
    }
}
wabs(os.path.join(DATA, 'douluo', 'dimension', 'seagod_realm.json'), j(dim))
biome = {
    'temperature': 0.5, 'downfall': 0.4, 'has_precipitation': False,
    'effects': {'sky_color': 7315391, 'fog_color': 10079487,
                'water_color': 4159204, 'water_fog_color': 329011,
                'mood_sound': {'sound': 'minecraft:ambient.cave', 'tick_delay': 6000,
                               'block_search_extent': 8, 'offset': 2.0}},
    'spawners': {'ambient': [], 'axolotls': [], 'creature': [], 'misc': [],
                 'monster': [], 'underground_water_creature': [], 'water_ambient': [], 'water_creature': []},
    'spawn_costs': {}, 'carvers': {'air': []}, 'features': [[], [], [], [], [], [], [], [], [], [], []]
}
wabs(os.path.join(DATA, 'douluo', 'worldgen', 'biome', 'seagod_realm.json'), j(biome))

# ---------------------------------------------------------------- 领域场景搭建
def text_display_cmd(x, y, z, text, color='aqua', extra=None, tags=None):
    comp = {'text': text, 'color': color, 'bold': True}
    if extra:
        comp['extra'] = extra
    tags = tags or ['dl_sg_decor']
    tagstr = ','.join('"%s"' % t for t in tags)
    return ('summon minecraft:text_display %s %s %s {Tags:[%s],billboard:"center",alignment:"center",'
            'default_background:0b,background:0,shadow:1b,see_through:0b,view_range:96.0f,text:%s}'
            % (x, y, z, tagstr, "'" + j(comp).replace('\\', '\\\\').replace("'", "\\'") + "'"))


def marker_cmd(x, y, z, tag):
    return 'summon minecraft:marker %s %s %s {Tags:["%s","dl_sg_decor"]}' % (x, y, z, tag)


b = []
FLOOR = -21
# 中央广场
b += [
    'fill -22 -21 -22 22 -21 22 minecraft:prismarine_bricks',
    'fill -20 -21 -20 20 -21 20 minecraft:quartz_block',
    'fill -16 -21 -16 16 -21 16 minecraft:quartz_block',
]
# 嵌地海晶灯环
for x in range(-20, 21, 4):
    b.append('setblock %d -21 -20 minecraft:sea_lantern' % x)
    b.append('setblock %d -21 20 minecraft:sea_lantern' % x)
for z in range(-16, 17, 4):
    b.append('setblock -20 -21 %d minecraft:sea_lantern' % z)
    b.append('setblock 20 -21 %d minecraft:sea_lantern' % z)
# 海神祭坛（中心）
b += [
    'fill -3 -20 -3 3 -20 3 minecraft:prismarine_bricks',
    'fill -2 -19 -2 2 -19 2 minecraft:quartz_block',
    'fill -1 -18 -1 1 -18 1 minecraft:quartz_pillar[axis=y]',
    'setblock -2 -18 -2 minecraft:sea_lantern',
    'setblock 2 -18 -2 minecraft:sea_lantern',
    'setblock -2 -18 2 minecraft:sea_lantern',
    'setblock 2 -18 2 minecraft:sea_lantern',
    'setblock -1 -17 -1 minecraft:prismarine_brick_stairs[facing=south,half=bottom]',
    'setblock 0 -17 0 minecraft:sea_lantern',
    'setblock 1 -17 -1 minecraft:prismarine_brick_stairs[facing=south,half=bottom]',
    marker_cmd(0, -18, 0, 'dl_sg_altar_marker'),
    'summon minecraft:item_display 0 -16.2 0 {Tags:["dl_sg_trident_display","dl_sg_decor"],item:{id:"minecraft:trident",Count:1b},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[2.4f,2.4f,2.4f]},view_range:64.0f}',
    text_display_cmd(0, -14.2, 0, '海神祭坛 · 海神九考', 'aqua',
                     [{'text': '\n海神岛至高传承 · 唯有九考者可开启', 'color': 'white', 'bold': False}],
                     ['dl_sg_decor', 'dl_sg_trident_label']),
]
# 牌楼/海神领域大标题
b += [
    'fill -1 -20 12 1 -14 12 minecraft:quartz_pillar[axis=y]',
    'setblock -2 -13 12 minecraft:sea_lantern',
    'setblock 2 -13 12 minecraft:sea_lantern',
    text_display_cmd(0, -13.5, 12, '海神领域 · 海神九考', 'aqua',
                     [{'text': '\n海神岛 · 海神传承试炼之地', 'color': 'gold', 'bold': False}]),
]
# 七圣柱（中央广场内环，半径 17）
pillar_names = ['海马圣柱·海马斗罗', '海星圣柱·海星斗罗', '海女圣柱·海女斗罗',
                '海鬼圣柱·海鬼斗罗', '海矛圣柱·海矛斗罗', '海幻圣柱·海幻斗罗', '海龙圣柱·海龙斗罗']
shrine_centers = []
for i in range(7):
    ang = math.radians(-90 + i * 360.0 / 7.0)
    cx = int(round(17 * math.cos(ang)))
    cz = int(round(17 * math.sin(ang)))
    shrine_centers.append((cx, cz))
    b += [
        'fill %d -20 %d %d -20 %d minecraft:prismarine_bricks' % (cx - 1, cz - 1, cx + 1, cz + 1),
        'fill %d -19 %d %d -13 %d minecraft:quartz_pillar[axis=y]' % (cx, cz, cx, cz),
        'setblock %d -12 %d minecraft:sea_lantern' % (cx, cz),
        text_display_cmd(cx, -10.6, cz, pillar_names[i], 'aqua', None, ['dl_sg_decor', 'dl_sg_pillar_label']),
    ]
# 第一考：重压天梯（33 阶实体阶梯，承载原著 333 级台阶的重压考验）
b += ['fill -32 -21 17 -31 -21 19 minecraft:quartz_block']
for i in range(1, 34):
    x = -31 + i
    top_block = -21 + i
    b.append('fill %d -21 17 %d %d 19 minecraft:quartz_block' % (x, x, top_block))
b += [
    'fill 2 12 15 8 12 21 minecraft:quartz_block',
    'setblock 2 13 15 minecraft:sea_lantern',
    'setblock 8 13 15 minecraft:sea_lantern',
    'setblock 2 13 21 minecraft:sea_lantern',
    'setblock 8 13 21 minecraft:sea_lantern',
    marker_cmd(5, 13, 18, 'dl_sg_t1_top'),
    'fill -33 -20 21 -31 -20 21 minecraft:prismarine_bricks',
    text_display_cmd(-10, -3.5, 16, '第一考 · 海神之光', 'aqua',
                     [{'text': '\n双倍重力威压 · 登上333级重压天梯', 'color': 'white', 'bold': False}]),
]
# 第二考：环形封锁水池（西侧）
b += [
    'fill -59 -20 -4 -33 -20 -4 minecraft:prismarine_bricks',
    'fill -59 -20 10 -33 -20 10 minecraft:prismarine_bricks',
    'fill -59 -20 -4 -59 -20 10 minecraft:prismarine_bricks',
    'fill -33 -20 -4 -33 -20 10 minecraft:prismarine_bricks',
    'fill -64 -20 -3 -60 -20 9 minecraft:prismarine_bricks',
    'fill -32 -20 -3 -28 -20 9 minecraft:prismarine_bricks',
    'fill -58 -20 -3 -34 -19 9 minecraft:water',
    marker_cmd(-30, -19, 3, 'dl_sg_t2_end'),
    text_display_cmd(-46, -11.5, 3, '第二考 · 环形封锁', 'aqua',
                     [{'text': '\n穿越环形海 · 不可伤害十万年魔魂大白鲨', 'color': 'white', 'bold': False}]),
]
# 第三考：沉银柱（北侧）
b += [
    'fill -6 -20 -42 6 -20 -30 minecraft:prismarine_bricks',
    'fill -5 -20 -41 5 -20 -31 minecraft:quartz_block',
    'fill 0 -19 -36 0 -14 -36 minecraft:quartz_pillar[axis=y]',
    'setblock 0 -13 -36 minecraft:sea_lantern',
    marker_cmd(0, -19, -36, 'dl_sg_t3_pillar'),
    text_display_cmd(0, -12, -36, '第三考 · 潮汐炼体', 'aqua',
                     [{'text': '\n沉银柱上承受潮汐冲刷 · 坚持 60 秒', 'color': 'white', 'bold': False}]),
]
# 第四考：鲨鲸之战（东侧平台）
b += [
    'fill 23 -20 -13 49 -20 13 minecraft:prismarine_bricks',
    'fill 25 -20 -11 47 -20 11 minecraft:quartz_block',
    'setblock 25 -20 -11 minecraft:sea_lantern',
    'setblock 47 -20 -11 minecraft:sea_lantern',
    'setblock 25 -20 11 minecraft:sea_lantern',
    'setblock 47 -20 11 minecraft:sea_lantern',
    text_display_cmd(36, -13, -12, '第四考 · 巅峰鲨鲸之战', 'aqua',
                     [{'text': '\n协助魔魂大白鲨 · 斩杀邪魔虎鲸王', 'color': 'white', 'bold': False}]),
]
# 第六考：一炷香（西北平台）
b += [
    'fill -50 -20 -42 -22 -20 -14 minecraft:prismarine_bricks',
    'fill -48 -20 -40 -24 -20 -16 minecraft:quartz_block',
    'setblock -48 -20 -40 minecraft:sea_lantern',
    'setblock -24 -20 -40 minecraft:sea_lantern',
    'setblock -48 -20 -16 minecraft:sea_lantern',
    'setblock -24 -20 -16 minecraft:sea_lantern',
    text_display_cmd(-36, -13, -13.5, '第六考 · 坚持一炷香', 'aqua',
                     [{'text': '\n在波塞西的攻击下坚持 60 秒', 'color': 'white', 'bold': False}]),
]
# 第八考：深海魔鲸王幻影水池（南侧）
b += [
    'fill -14 -20 27 14 -20 27 minecraft:prismarine_bricks',
    'fill -14 -20 45 14 -20 45 minecraft:prismarine_bricks',
    'fill -14 -20 27 -14 -20 45 minecraft:prismarine_bricks',
    'fill 14 -20 27 14 -20 45 minecraft:prismarine_bricks',
    'fill -6 -20 46 6 -20 50 minecraft:prismarine_bricks',
    'fill -13 -20 28 13 -19 44 minecraft:water',
    text_display_cmd(0, -11.5, 36, '第八考 · 九环·全魂骨·复活陪伴者', 'aqua',
                     [{'text': '\n斩杀深海魔鲸王 · 复活陪伴者小舞', 'color': 'white', 'bold': False}]),
]
# 标记（已建成）
b.append('summon minecraft:marker 0 -20 0 {Tags:["dl_sg_realm_built_v36"]}')
w('seagod/build_realm.mcfunction', '\n'.join(b) + '\n')

# ---------------------------------------------------------------- 基础工具函数
w('seagod/ensure_realm.mcfunction',
  'execute in douluo:seagod_realm positioned 0 -21 0 unless entity @e[type=minecraft:marker,tag=dl_sg_realm_built_v36] run function douluo:gameplay/seagod/build_realm\n')

w('seagod/load.mcfunction',
  'scoreboard players add @a dl_seagod 0\n'
  'scoreboard players add @a dl_seagod_affinity 0\n'
  'scoreboard players add @a dl_seagod_p 0\n'
  'scoreboard players add @a dl_seagod_t 0\n'
  'scoreboard players add @a dl_god 0\n'
  'function douluo:gameplay/seagod/ensure_realm\n')

w('seagod/second_tick.mcfunction',
  'function douluo:gameplay/seagod/ensure_realm\n'
  'scoreboard players add @a dl_seagod 0\n'
  'scoreboard players add @a dl_seagod_affinity 0\n'
  'scoreboard players add @a dl_seagod_p 0\n'
  'scoreboard players add @a dl_seagod_t 0\n'
  'scoreboard players add @a dl_god 0\n'
  'execute as @a[tag=dl_god] at @s run function douluo:gameplay/seagod/blessing\n'
  'execute as @a[scores={dl_seagod=1..9}] at @s if dimension douluo:seagod_realm run function douluo:gameplay/seagod/player_tick\n')

w('seagod/blessing.mcfunction',
  'effect give @s minecraft:water_breathing 3 0 true\n'
  'effect give @s minecraft:night_vision 3 0 true\n'
  'effect give @s minecraft:strength 2 0 true\n'
  'effect give @s minecraft:resistance 2 0 true\n'
  'particle minecraft:glow ~ ~1 ~ 0.8 1.2 0.8 0.02 4\n')

# ---------------------------------------------------------------- 开启/进入
start_ok_lines = [
    {'text': '◈ 波塞西凝视着你：“海神大人的神位，已经等待了太久。海神九考——自此开启！”', 'color': 'aqua', 'bold': True, 'italic': False},
    {'text': '海神九考共九关：海神之光、环形封锁、潮汐炼体、巅峰鲨鲸之战、挑战圣柱守护者、坚持一炷香、拔出三叉戟、九环全魂骨复活陪伴者、七情考验与神位传承。', 'color': 'white', 'italic': False},
    {'text': '每通过一考都会提升海神亲和力并给予奖励；九考圆满即可继承海神神位。已开启新的独立维度「海神领域」。', 'color': 'gold', 'italic': False},
]
w('seagod/start.mcfunction',
  'execute if score @s dl_awakened matches 0 run tellraw @s ' + j({'text': '你尚未觉醒武魂，无法接受海神九考。', 'color': 'red', 'italic': False}) + '\n'
  'execute if score @s dl_awakened matches 1 if score @s dl_power matches ..69 run tellraw @s ' + j({'text': '海神九考是海神神位传承的试炼，需魂力达到 70 级后才能承受。', 'color': 'red', 'italic': False}) + '\n'
  'execute if score @s dl_seagod matches 1.. run tellraw @s ' + j({'text': '海神九考已经开启，波塞西为你指明领域入口。', 'color': 'aqua', 'italic': False}) + '\n'
  'execute if score @s dl_seagod matches 1.. run function douluo:gameplay/seagod/enter\n'
  'execute if score @s dl_awakened matches 1 if score @s dl_power matches 70.. if score @s dl_seagod matches 0 run function douluo:gameplay/seagod/start_ok\n')

w('seagod/start_ok.mcfunction',
  'function douluo:gameplay/seagod/ensure_realm\n'
  'scoreboard players set @s dl_seagod 1\n'
  'scoreboard players set @s dl_seagod_affinity 0\n'
  'scoreboard players set @s dl_seagod_p 0\n'
  'scoreboard players set @s dl_seagod_t 0\n'
  'scoreboard players set @s dl_god 0\n'
  + '\n'.join('tag @s remove %s' % t for t in ['dl_sg_t1','dl_sg_t2','dl_sg_t3','dl_sg_t4','dl_sg_t5','dl_sg_t6','dl_sg_t7','dl_sg_t8','dl_sg_t9','dl_sg_t8_wait','dl_sg_t8_ready','dl_sg_t8_spawned','dl_sg_t4_spawned']) + '\n'
  'title @s title ' + j({'text': '海 神 九 考', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '海神岛大祭司波塞西的传承试炼', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 10 70 20\n'
  'playsound douluo:true_body master @s ~ ~ ~ 1.0 0.9\n'
  'particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60\n'
  + tell_runs(start_ok_lines) +
  'function douluo:gameplay/seagod/enter\n')

# enter 分阶段传送
enter_map = {
    1: '-32.5 -20 18.5 90 0',
    2: '-62.5 -19 3.5 90 0',
    3: '0.5 -19 -32.5 180 0',
    4: '36.5 -19 8.5 180 0',
    5: '0.5 -20 7.5 180 0',
    6: '-36.5 -19 -35.5 0 0',
    7: '0.5 -20 7.5 180 0',
    8: '0.5 -19 48.5 180 0',
    9: '0.5 -20 7.5 180 0',
    10: '0.5 -20 8.5 180 0',
}
lines = ['function douluo:gameplay/seagod/ensure_realm\n',
         'execute if score @s dl_seagod matches 0 run tellraw @s ' + j({'text': '你尚未开启海神九考，请先在波塞西处接受九考（需魂力 70 级）。', 'color': 'yellow', 'italic': False}) + '\n']
for n in range(1, 11):
    lines.append('execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches %d run tp @s %s' % (n, enter_map[n]))
lines.append('execute as @s at @s in douluo:seagod_realm if score @s dl_seagod matches 9 run function douluo:gameplay/seagod/trial9_show')
w('seagod/enter.mcfunction', '\n'.join(lines) + '\n')

# ---------------------------------------------------------------- 说明文本 & 通过结算
rewards = {
    1: (5, 30, 2, 0, '海神之光', '登上重压天梯 · 亲和力 +5%'),
    2: (5, 40, 3, 0, '环形封锁', '穿越环形海 · 亲和力 +5%'),
    3: (15, 50, 4, 1, '潮汐炼体', '沉银柱冲刷 · 亲和力 +15%'),
    4: (10, 60, 6, 2, '巅峰鲨鲸之战', '斩杀邪虎鲸王 · 亲和力 +10%'),
    5: (15, 100, 10, 4, '挑战圣柱守护者', '连败七圣柱 · 亲和力 +15%'),
    6: (20, 120, 10, 3, '坚持一炷香', '波塞西手下坚持一炷香 · 亲和力 +20%'),
    7: (15, 60, 5, 0, '拔出海神三叉戟', '神器认可 · 亲和力 +15%'),
    8: (30, 150, 12, 4, '九环·全魂骨·复活陪伴者', '小舞尽复 · 亲和力 +30%'),
}
for n, (aff, gold, cry, bone, title_txt, sub_txt) in rewards.items():
    body = ['execute unless score @s dl_seagod matches %d run return 0' % n]
    body.append('scoreboard players add @s dl_seagod_affinity %d' % aff)
    body.append('scoreboard players set @s dl_seagod %d' % (n + 1))
    body.append(GOLD + str(gold))
    body.append(CRYSTAL + str(cry))
    if bone:
        body.append(BONE + str(bone))
    body.append('title @s title ' + j({'text': title_txt, 'color': 'aqua', 'bold': True, 'italic': False}))
    body.append('title @s subtitle ' + j({'text': sub_txt, 'color': 'gold', 'italic': False}))
    body.append('title @s times 8 50 16')
    body.append('playsound douluo:true_body master @s ~ ~ ~ 0.8 1.05')
    body.append('particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.12 45')
    body.append('tellraw @s ' + j({'text': '◈ 海神九考·第%d考「%s」通过！海神亲和力 +%d%%（当前 %d%%）。' % (n, title_txt, aff, sum(v[0] for k, v in rewards.items() if k <= n)), 'color': 'aqua', 'bold': True, 'italic': False}))
    if n == 6:
        body.append('execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]')
    if n == 8:
        body.append('title @s subtitle ' + j({'text': '复活吧，我的爱人', 'color': 'light_purple', 'bold': True, 'italic': False}))
        body.append('tellraw @s ' + j({'text': '海神之光中，小舞的虚影重新凝实。她睁开眼睛，轻声唤你：“三哥。”——第八考，通过。', 'color': 'light_purple', 'italic': False}))
        body.append('tag @s remove dl_sg_t8_wait')
        body.append('tag @s remove dl_sg_t8_ready')
        body.append('tag @s remove dl_sg_t8_spawned')
    w('seagod/pass_%d.mcfunction' % n, '\n'.join(body) + '\n')

# 统一 pass 入口
pass_lines = [
    'scoreboard players operation @s dl_seagod_stage = @s dl_seagod',
    'scoreboard players set @s dl_seagod_p 0',
    'scoreboard players set @s dl_seagod_t 0',
]
for n in range(1, 10):
    pass_lines.append('execute if score @s dl_seagod_stage matches %d run function douluo:gameplay/seagod/pass_%d' % (n, n))
w('seagod/pass.mcfunction', '\n'.join(pass_lines) + '\n')

# 第九考最终结算
final_lines = ['execute unless score @s dl_seagod matches 9 run return 0']
final_lines += [
    'scoreboard players set @s dl_seagod 10',
    'scoreboard players set @s dl_seagod_affinity 115',
    'scoreboard players set @s dl_god 1',
    'tag @s add dl_god',
    'tag @s add dl_god_seagod',
    'tag @s add dl_sg_complete',
]
for i in range(1, 10):
    final_lines.append('scoreboard players add @s dl_ringyr%d 50000' % i)
final_lines += [
    'execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 8.5 180 0',
    'give @s minecraft:heart_of_the_sea{display:{Name:\'{"text":"海神之心","italic":false,"color":"aqua","bold":true}\',Lore:[\'{"text":"海神传承的核心信物 · 重塑七情后凝成","italic":false,"color":"gray"}\',\'{"text":"持有者获得海神神位与永久海神祝福","italic":false,"color":"gray"}\']},HideFlags:127} 1',
    'give @s minecraft:netherite_helmet{display:{Name:\'{"text":"海神神装·海神头冠","italic":false,"color":"aqua","bold":true}\'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1',
    'give @s minecraft:netherite_chestplate{display:{Name:\'{"text":"海神神装·海神胸铠","italic":false,"color":"aqua","bold":true}\'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1',
    'give @s minecraft:netherite_leggings{display:{Name:\'{"text":"海神神装·海神腿甲","italic":false,"color":"aqua","bold":true}\'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1',
    'give @s minecraft:netherite_boots{display:{Name:\'{"text":"海神神装·海神战靴","italic":false,"color":"aqua","bold":true}\'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1',
    GOLD + '300',
    CRYSTAL + '20',
    BONE + '4',
    'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_mob]',
    'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]',
    'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]',
    'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]',
    'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]',
    'title @s title ' + j({'text': '海 神 神 位', 'color': 'aqua', 'bold': True, 'italic': False}),
    'title @s subtitle ' + j({'text': '七情已渡 · 海神之心重塑 · 海神九考圆满', 'color': 'gold', 'bold': True, 'italic': False}),
    'title @s times 12 90 24',
    'playsound douluo:true_body master @a ~ ~ ~ 1.0 0.85',
    'particle minecraft:totem_of_undying 0 -19 8 3 2 3 0.25 160',
    'particle minecraft:glow 0 -19 8 4 2 4 0.2 120',
    'tellraw @a ' + j({'text': '【神位传承】七情考验已渡，海神之心重塑——海神九考圆满，新的海神就此诞生！', 'color': 'aqua', 'bold': True, 'italic': False}),
    'tellraw @s ' + j({'text': '你继承了海神神位！获得：海神之心、海神神装四件、全部魂环年限 +50,000 年、永久海神祝福（水下呼吸/夜视/力量/抗性），以及 300 金魂币、20 魂环结晶、4 魂骨碎片。', 'color': 'gold', 'italic': False}),
    'tellraw @s ' + j({'text': '（往后可随时回到海神岛向波塞西对话；她仍接受你的切磋挑战。）', 'color': 'gray', 'italic': False}),
    'tellraw @s ' + j({'text': '（若背包已满，溢出的奖励物品会掉落在你脚下，请记得拾取。）', 'color': 'yellow', 'italic': False}),
    'tag @s remove dl_sg_t9',
]
w('seagod/pass_9.mcfunction', '\n'.join(final_lines) + '\n')

# ---------------------------------------------------------------- 各考初始化与 tick
# 第一考
w('seagod/stage_1_start.mcfunction',
  'tag @s add dl_sg_t1\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s -32.5 -20 18.5 90 0\n'
  'title @s title ' + j({'text': '第一考 · 海神之光', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '双倍重力威压 · 踏上333级重压天梯', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第一考·海神之光】顶着双倍重力威压，沿石阶登上天梯顶端。每向上一步，都如负山而行。', 'color': 'aqua', 'italic': False}) + '\n')
w('seagod/tick_1.mcfunction',
  'effect give @s minecraft:slowness 2 1 true\n'
  'execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t1_top,distance=..4] run function douluo:gameplay/seagod/pass\n')

# 第二考
sea_beast = ('summon minecraft:dolphin -46.5 -19 3.5 {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,'
             'CustomName:\'{"text":"魔魂大白鲨（十万年海魂兽）","italic":false,"color":"aqua","bold":true}\',CustomNameVisible:1b,'
             'Tags:["dl_sg_sea_beast","dl_sg_decor"]}')
w('seagod/stage_2_start.mcfunction',
  'tag @s add dl_sg_t2\n'
  'execute in douluo:seagod_realm run kill @e[type=minecraft:dolphin,tag=dl_sg_sea_beast]\n'
  'execute in douluo:seagod_realm run ' + sea_beast + '\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s -62.5 -19 3.5 90 0\n'
  'effect give @s minecraft:water_breathing 300 0 true\n'
  'title @s title ' + j({'text': '第二考 · 环形封锁', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '穿越环形海 · 不可伤害魔魂大白鲨', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第二考·环形封锁】在十万年魔魂大白鲨的注视下横渡环形海。不可对它动手，游到对岸码头即可通过。', 'color': 'aqua', 'italic': False}) + '\n')
w('seagod/tick_2.mcfunction',
  'effect give @s minecraft:water_breathing 10 0 true\n'
  'execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t2_end,distance=..4] run function douluo:gameplay/seagod/pass\n')

# 第三考
w('seagod/stage_3_start.mcfunction',
  'tag @s add dl_sg_t3\n'
  'scoreboard players set @s dl_seagod_p 0\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -19 -32.5 180 0\n'
  'title @s title ' + j({'text': '第三考 · 潮汐炼体', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '沉银柱上承受潮汐冲刷 · 坚持 60 秒', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第三考·潮汐炼体】站上沉银柱平台，在潮汐冲刷下坚持 60 秒。离开平台范围会让计时归零。', 'color': 'aqua', 'italic': False}) + '\n')
w('seagod/tick_3.mcfunction',
  'execute at @s unless entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run scoreboard players set @s dl_seagod_p 0\n'
  'execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run scoreboard players add @s dl_seagod_p 1\n'
  'execute at @s if entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar,distance=..6] run particle minecraft:bubble ~ ~1 ~ 2 1 2 0.05 18\n'
  'execute if score @s dl_seagod_p matches 1..59 run title @s actionbar ' + j({'text': '潮汐炼体：', 'color': 'aqua', 'extra': [{'score': {'name': '@s', 'objective': 'dl_seagod_p'}, 'color': 'yellow'}, {'text': ' / 60 秒', 'color': 'aqua'}]}) + '\n'
  'execute if score @s dl_seagod_p matches 60.. run function douluo:gameplay/seagod/pass\n')

# 第四考
t4_boss = ('summon minecraft:ravager 36.5 -19 -4.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:6000.0d},'
           '{Name:"minecraft:generic.attack_damage",Base:20.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},'
           '{Name:"minecraft:generic.knockback_resistance",Base:0.70d},{Name:"minecraft:generic.follow_range",Base:48.0d}],'
           'Health:6000.0f,CustomName:\'{"text":"邪魔虎鲸王","italic":false,"color":"dark_red","bold":true}\',CustomNameVisible:1b,'
           'PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_sg_t4_boss","dl_sg_mob"]}')
w('seagod/stage_4_start.mcfunction',
  'tag @s add dl_sg_t4\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]\n'
  'execute in douluo:seagod_realm run ' + t4_boss + '\n'
  'tag @s add dl_sg_t4_spawned\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s 36.5 -19 8.5 180 0\n'
  'title @s title ' + j({'text': '第四考 · 巅峰鲨鲸之战', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '协助魔魂大白鲨群 · 斩杀邪魔虎鲸王', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第四考·巅峰鲨鲸之战】邪魔虎鲸王已现身！击败它，助魔魂大白鲨群赢得这场巅峰之战。', 'color': 'aqua', 'italic': False}) + '\n')
w('seagod/tick_4.mcfunction',
  'execute if entity @s[tag=dl_sg_t4_spawned] unless entity @e[type=!minecraft:player,tag=dl_sg_t4_boss] run function douluo:gameplay/seagod/pass\n')

# 第五考：七圣柱守护者
guardians = [
    ('海马斗罗', 800, 12), ('海星斗罗', 1100, 12), ('海女斗罗', 1400, 13),
    ('海鬼斗罗', 1700, 14), ('海矛斗罗', 2000, 14), ('海幻斗罗', 2400, 15), ('海龙斗罗', 3200, 17),
]
spawn_lines = ['kill @e[type=!minecraft:player,tag=dl_sg_guardian]']
for i in range(7):
    spawn_lines.append('execute if score @s dl_seagod_p matches %d run function douluo:gameplay/seagod/t5_spawn_%d' % (i, i))
w('seagod/t5_spawn.mcfunction', '\n'.join(spawn_lines) + '\n')
for i, (name, hp, atk) in enumerate(guardians):
    cx, cz = shrine_centers[i]
    px = int(round(cx * 0.62))
    pz = int(round(cz * 0.62))
    gx = int(round(cx * 0.82))
    gz = int(round(cz * 0.82))
    if (gx, gz) == (cx, cz):
        gx = cx - 2
    evoker = ('summon minecraft:evoker %s -20 %s {Attributes:[{Name:"minecraft:generic.max_health",Base:%.1fd},'
              '{Name:"minecraft:generic.attack_damage",Base:%.1fd},{Name:"minecraft:generic.movement_speed",Base:0.32d},'
              '{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:%.1ff,'
              'CustomName:\'{"text":"%s","italic":false,"color":"aqua","bold":true}\',CustomNameVisible:1b,'
              'PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_sg_guardian","dl_sg_mob"]}'
              % (gx, gz, hp, atk, hp, name))
    lines = [
        'execute as @s at @s in douluo:seagod_realm run tp @s %s.5 -20 %s.5 0 0' % (px, pz),
        'execute in douluo:seagod_realm run ' + evoker,
        'title @s title ' + j({'text': '第五考 · 七圣柱守护者', 'color': 'aqua', 'bold': True, 'italic': False}),
        'title @s subtitle ' + j({'text': '第 %d / 7 位：%s（%s）' % (i + 1, name, pillar_names[i].split('·')[0]), 'color': 'gold', 'italic': False}),
        'title @s times 6 40 12',
        'tellraw @s ' + j({'text': '【第五考·挑战圣柱守护者】第 %d / 7 位：%s 已在圣柱前等候。击败全部七位守护者即可通过。' % (i + 1, name), 'color': 'aqua', 'italic': False}),
    ]
    w('seagod/t5_spawn_%d.mcfunction' % i, '\n'.join(lines) + '\n')
w('seagod/stage_5_start.mcfunction',
  'tag @s add dl_sg_t5\n'
  'scoreboard players set @s dl_seagod_p 0\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]\n'
  'title @s title ' + j({'text': '第五考 · 七圣柱守护者', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '三十六时辰内 · 依次击败七圣柱守护者', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第五考·挑战圣柱守护者】七圣柱守护者依次现身。从海马斗罗到海龙斗罗，逐一击败七位封号斗罗。', 'color': 'aqua', 'italic': False}) + '\n'
  'execute in douluo:seagod_realm run function douluo:gameplay/seagod/t5_spawn\n')
w('seagod/tick_5.mcfunction',
  'execute if score @s dl_seagod matches 5 unless entity @e[type=!minecraft:player,tag=dl_sg_guardian] run scoreboard players add @s dl_seagod_p 1\n'
  'execute if score @s dl_seagod matches 5 if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass\n'
  'execute if score @s dl_seagod matches 5 unless entity @e[type=!minecraft:player,tag=dl_sg_guardian] if score @s dl_seagod_p matches ..6 run function douluo:gameplay/seagod/t5_spawn\n')
# 注意：tick_5 在 realm 中执行；t5_spawn 用 execute in douluo:seagod_realm run tp/ summon，所以即使函数上下文在 realm 也正常

# 第六考
bosai = ('summon minecraft:evoker -36.5 -19 -24.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:100000.0d},'
         '{Name:"minecraft:generic.attack_damage",Base:11.0d},{Name:"minecraft:generic.movement_speed",Base:0.33d},'
         '{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:100000.0f,'
         'CustomName:\'{"text":"波塞西·海神投影","italic":false,"color":"aqua","bold":true}\',CustomNameVisible:1b,'
         'PersistenceRequired:1b,DeathLootTable:"minecraft:empty",'
         'ActiveEffects:[{Id:11,Amplifier:4b,Duration:-1,ShowParticles:0b,ShowIcon:0b},{Id:12,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b}],'
         'Tags:["dl_sg_bosai","dl_sg_mob"]}')
w('seagod/stage_6_boss.mcfunction', 'execute in douluo:seagod_realm run ' + bosai + '\n')
w('seagod/stage_6_start.mcfunction',
  'tag @s add dl_sg_t6\n'
  'scoreboard players set @s dl_seagod_t 0\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s -36.5 -19 -35.5 0 0\n'
  'function douluo:gameplay/seagod/stage_6_boss\n'
  'title @s title ' + j({'text': '第六考 · 坚持一炷香', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '在波塞西的攻击下坚持 60 秒', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第六考·坚持一炷香】海神斗罗波塞西的投影降临！在她手下坚持 60 秒（一炷香）——不必战胜她，活下来即可通过。', 'color': 'aqua', 'italic': False}) + '\n')
tick6 = [
    'effect give @s minecraft:resistance 2 0 true',
    'execute unless entity @e[type=!minecraft:player,tag=dl_sg_bosai] run function douluo:gameplay/seagod/stage_6_boss',
    'execute if entity @e[type=!minecraft:player,tag=dl_sg_bosai] run scoreboard players add @s dl_seagod_t 1',
    'execute if score @s dl_seagod_t matches 1..59 run title @s actionbar ' + j({'text': '一炷香 · 已坚持 ', 'color': 'aqua', 'extra': [{'score': {'name': '@s', 'objective': 'dl_seagod_t'}, 'color': 'yellow'}, {'text': ' / 60 秒', 'color': 'aqua'}]}),
    'execute if score @s dl_seagod_t matches 20 run tellraw @s ' + j({'text': '波塞西：“能在海神之光下站稳，还算是有些资格。”', 'color': 'aqua', 'italic': True}),
    'execute if score @s dl_seagod_t matches 40 run tellraw @s ' + j({'text': '波塞西：“海神大人的传承者，绝不可止步于此！”', 'color': 'aqua', 'italic': True}),
    'execute if score @s dl_seagod_t matches 60.. run function douluo:gameplay/seagod/pass',
]
w('seagod/tick_6.mcfunction', '\n'.join(tick6) + '\n')

# 第七考
trident_disp = ('summon minecraft:item_display 0 -16.2 0 {Tags:["dl_sg_trident_display","dl_sg_decor"],'
                'item:{id:"minecraft:trident",Count:1b},transformation:{translation:[0f,0f,0f],'
                'left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[2.4f,2.4f,2.4f]},view_range:64.0f}')
w('seagod/t7_display.mcfunction',
  'execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_sg_trident_display]\n'
  'execute in douluo:seagod_realm run ' + trident_disp + '\n')
w('seagod/stage_7_start.mcfunction',
  'tag @s add dl_sg_t7\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 7.5 180 0\n'
  'title @s title ' + j({'text': '第七考 · 拔出海神三叉戟', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '获得神器认可 · 取得海神三叉戟', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第七考·拔出海神三叉戟】海神祭坛上悬浮着陪伴海神一生的神器。靠近祭坛，点击按钮尝试拔起它——唯有获得神器认可者才能成功。', 'color': 'aqua', 'italic': False}) + '\n'
  'tellraw @s ' + j(btn('[拔出海神三叉戟]', '/function douluo:gameplay/seagod/trial7_pull', '尝试拔起海神祭坛上的海神三叉戟', 'aqua', True)) + '\n')
w('seagod/tick_7.mcfunction',
  'execute at @s unless entity @e[type=minecraft:item_display,tag=dl_sg_trident_display,distance=..40] run function douluo:gameplay/seagod/t7_display\n')
w('seagod/trial7_pull.mcfunction',
  'execute unless score @s dl_seagod matches 7 run tellraw @s ' + j({'text': '当前不在第七考。', 'color': 'gray', 'italic': False}) + '\n'
  'execute if score @s dl_seagod matches 7 unless dimension douluo:seagod_realm run tellraw @s ' + j({'text': '请先进入海神领域，靠近海神祭坛再尝试拔起三叉戟。', 'color': 'yellow', 'italic': False}) + '\n'
  'execute as @s at @s if score @s dl_seagod matches 7 if dimension douluo:seagod_realm if entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..8] run function douluo:gameplay/seagod/trial7_pull_ok\n'
  'execute as @s at @s if score @s dl_seagod matches 7 if dimension douluo:seagod_realm unless entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..8] run tellraw @s ' + j({'text': '距离海神祭坛太远——请靠近祭坛中央再尝试。', 'color': 'yellow', 'italic': False}) + '\n')
pull_ok = [
    'execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_sg_trident_display]',
    'playsound douluo:true_body master @a ~ ~ ~ 1.0 1.0',
    'particle minecraft:glow ~ ~1 ~ 2 2 2 0.2 80',
    'title @s title ' + j({'text': '海 神 三 叉 戟', 'color': 'aqua', 'bold': True, 'italic': False}),
    'title @s subtitle ' + j({'text': '神器认可 · 原重十万八千斤', 'color': 'gold', 'italic': False}),
    'title @s times 8 60 18',
    'give @s minecraft:trident{display:{Name:\'{"text":"海神三叉戟","italic":false,"color":"aqua","bold":true}\',Lore:[\'{"text":"海神传承神器 · 原重十万八千斤","italic":false,"color":"gray"}\',\'{"text":"在考核者手中只余百斤之重，却可发挥原本之威","italic":false,"color":"gray"}\']},Enchantments:[{id:"minecraft:loyalty",lvl:3s},{id:"minecraft:riptide",lvl:3s},{id:"minecraft:channeling",lvl:1s},{id:"minecraft:unbreaking",lvl:5s}],Unbreakable:1b,HideFlags:127} 1',
    'tellraw @s ' + j({'text': '你握住了海神三叉戟——十万八千斤的神器在你手中轻若百斤，戟身泛起海蓝色神光。第七考，通过！', 'color': 'aqua', 'italic': False}),
    'function douluo:gameplay/seagod/pass',
]
w('seagod/trial7_pull_ok.mcfunction', '\n'.join(pull_ok) + '\n')

# 第八考
whale_boss = ('summon minecraft:elder_guardian 0.5 -19 36.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:8000.0d},'
              '{Name:"minecraft:generic.attack_damage",Base:16.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},'
              '{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:8000.0f,'
              'CustomName:\'{"text":"深海魔鲸王·神考幻影","italic":false,"color":"dark_aqua","bold":true}\',CustomNameVisible:1b,'
              'PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_sg_t8_boss","dl_sg_mob"]}')
w('seagod/t8_ready.mcfunction',
  'tag @s remove dl_sg_t8_wait\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]\n'
  'execute in douluo:seagod_realm run ' + whale_boss + '\n'
  'tag @s add dl_sg_t8_ready\n'
  'title @s title ' + j({'text': '深海魔鲸王 · 神考幻影', 'color': 'dark_aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '击败它，复活陪伴者小舞', 'color': 'light_purple', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第八考·九环·全魂骨·复活陪伴者】深海中浮起庞大的阴影——深海魔鲸王的神考幻影现身！击败它，海神之光将重塑小舞的身躯。', 'color': 'dark_aqua', 'italic': False}) + '\n')
w('seagod/stage_8_start.mcfunction',
  'tag @s add dl_sg_t8\n'
  'tag @s remove dl_sg_t8_wait\n'
  'tag @s remove dl_sg_t8_ready\n'
  'tag @s remove dl_sg_t8_spawned\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -19 48.5 180 0\n'
  'title @s title ' + j({'text': '第八考 · 九环·全魂骨·复活陪伴者', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '时限五年 · 斩杀深海魔鲸王 · 复活小舞', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第八考·九环·全魂骨·复活陪伴者】将武魂修炼至九环、融合魂骨，复活陪伴考核者小舞，并斩杀深海魔鲸王。', 'color': 'aqua', 'italic': False}) + '\n'
  'execute unless score @s dl_rings matches 9.. run tellraw @s ' + j({'text': '你当前魂环数不足九环，请先修成九环后再继续第八考。', 'color': 'yellow', 'italic': False}) + '\n'
  'execute unless score @s dl_bone matches 1.. run tellraw @s ' + j({'text': '你尚未融合魂骨，请先锻造并右键融合一块魂骨（第五/七/八考奖励含魂骨碎片）。', 'color': 'yellow', 'italic': False}) + '\n'
  'execute if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready\n'
  'execute unless entity @s[tag=dl_sg_t8_ready] run tag @s add dl_sg_t8_wait\n')
w('seagod/tick_8.mcfunction',
  'execute if entity @s[tag=dl_sg_t8_wait] if score @s dl_rings matches 9.. if score @s dl_bone matches 1.. run function douluo:gameplay/seagod/t8_ready\n'
  'execute if entity @s[tag=dl_sg_t8_ready] unless entity @e[type=!minecraft:player,tag=dl_sg_t8_boss] run function douluo:gameplay/seagod/pass\n')

# 第九考：七情
emotions = [
    ('喜', '喜：至亲重聚、登临绝顶之喜，是否令你沉溺其中？', 'a'),
    ('怒', '怒：武魂殿血仇、挚爱献祭之怒，是否令你失控？', 'c'),
    ('哀', '哀：小舞献祭、同伴离别之哀，是否令你沉沦？', '9'),
    ('惧', '惧：死亡与失去之惧，是否令你后退？', '8'),
    ('爱', '爱：父母、师长、爱人与同伴之爱，是否令你牵绊？', 'd'),
    ('恶', '恶：世间恶意与仇恨之恶，是否令你同流？', '4'),
    ('欲', '欲：成神之欲、权柄之欲，是否令你迷失？', '6'),
]
w('seagod/stage_9_start.mcfunction',
  'tag @s add dl_sg_t9\n'
  'scoreboard players set @s dl_seagod_p 0\n'
  'execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 7.5 180 0\n'
  'title @s title ' + j({'text': '第九考 · 七情考验与神位传承', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '直面喜、怒、哀、惧、爱、恶、欲 · 重塑海神之心', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 8 55 16\n'
  'tellraw @s ' + j({'text': '【第九考·七情考验与神位传承】走入海神开启的门，以你的力量、心、灵魂以及所有的一切，直面七情幻境。', 'color': 'aqua', 'italic': False}) + '\n'
  'function douluo:gameplay/seagod/trial9_show\n')
show = ['execute unless score @s dl_seagod matches 9 run return 0',
        'tellraw @s ' + j({'text': '【七情考验】心之试炼', 'color': 'aqua', 'bold': True, 'italic': False})]
for i, (emo, desc, col) in enumerate(emotions):
    show.append('execute if score @s dl_seagod_p matches %d run tellraw @s %s' % (i, j({'text': '第 %d / 7 情 · %s' % (i + 1, desc), 'color': col, 'bold': True, 'italic': False})))
    show.append('execute if score @s dl_seagod_p matches %d run tellraw @s %s' % (i, j(btn('【直面%s】继续' % emo, '/function douluo:gameplay/seagod/trial9_next', '直面此情，继续七情考验', 'aqua', True))))
w('seagod/trial9_show.mcfunction', '\n'.join(show) + '\n')
w('seagod/trial9_next.mcfunction',
  'execute unless score @s dl_seagod matches 9 run return 0\n'
  'execute unless dimension douluo:seagod_realm run tellraw @s ' + j({'text': '请先回到海神领域，再继续七情考验。', 'color': 'yellow', 'italic': False}) + '\n'
  'execute if dimension douluo:seagod_realm run scoreboard players add @s dl_seagod_p 1\n'
  'execute if score @s dl_seagod_p matches 7.. run function douluo:gameplay/seagod/pass\n'
  'execute if score @s dl_seagod matches 9 if score @s dl_seagod_p matches ..6 if dimension douluo:seagod_realm run function douluo:gameplay/seagod/trial9_show\n')

# ---------------------------------------------------------------- 玩家 tick 分发
pt = []
for n in range(1, 10):
    pt.append('execute unless entity @s[tag=dl_sg_t%d] if score @s dl_seagod matches %d run function douluo:gameplay/seagod/stage_%d_start' % (n, n, n))
for n in range(1, 9):
    pt.append('execute if score @s dl_seagod matches %d run function douluo:gameplay/seagod/tick_%d' % (n, n))
w('seagod/player_tick.mcfunction', '\n'.join(pt) + '\n')

# ---------------------------------------------------------------- 作弊函数
PREV_AFF = {1: 0, 2: 5, 3: 10, 4: 25, 5: 35, 6: 50, 7: 70, 8: 85, 9: 115}
CLEAR_TAGS = ['dl_sg_t1','dl_sg_t2','dl_sg_t3','dl_sg_t4','dl_sg_t5','dl_sg_t6','dl_sg_t7','dl_sg_t8','dl_sg_t9',
              'dl_sg_t8_wait','dl_sg_t8_ready','dl_sg_t8_spawned','dl_sg_t4_spawned','dl_sg_t8_ready']
w('seagod/cheat_clear_mobs.mcfunction',
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_mob]\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai]\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]\n'
  'execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]\n'
  'tellraw @s ' + j({'text': '已清除海神领域内的神考怪物（第1~9考）。', 'color': 'gold', 'italic': False}) + '\n')
for n in range(1, 10):
    lines = ['function douluo:gameplay/seagod/ensure_realm']
    lines += ['tag @s remove %s' % t for t in CLEAR_TAGS]
    lines += [
        'scoreboard players set @s dl_seagod %d' % n,
        'scoreboard players set @s dl_seagod_affinity %d' % PREV_AFF[n],
        'scoreboard players set @s dl_seagod_p 0',
        'scoreboard players set @s dl_seagod_t 0',
        'function douluo:gameplay/seagod/cheat_clear_mobs',
        'tellraw @s ' + j({'text': '已跳转到海神九考·第 %d 考（海神亲和力 %d%%）。' % (n, PREV_AFF[n]), 'color': 'gold', 'italic': False}),
        'function douluo:gameplay/seagod/enter',
    ]
    w('seagod/cheat_jump_%d.mcfunction' % n, '\n'.join(lines) + '\n')
w('seagod/cheat_complete.mcfunction',
  'function douluo:gameplay/seagod/ensure_realm\n'
  + '\n'.join('tag @s remove %s' % t for t in CLEAR_TAGS) + '\n'
  'scoreboard players set @s dl_seagod 9\n'
  'function douluo:gameplay/seagod/pass_9\n')
w('seagod/cheat_reset.mcfunction',
  'function douluo:gameplay/seagod/ensure_realm\n'
  + '\n'.join('tag @s remove %s' % t for t in CLEAR_TAGS) + '\n'
  'tag @s remove dl_god\n'
  'tag @s remove dl_god_seagod\n'
  'tag @s remove dl_sg_complete\n'
  'scoreboard players set @s dl_seagod 0\n'
  'scoreboard players set @s dl_seagod_affinity 0\n'
  'scoreboard players set @s dl_seagod_p 0\n'
  'scoreboard players set @s dl_seagod_t 0\n'
  'scoreboard players set @s dl_god 0\n'
  'function douluo:gameplay/seagod/cheat_clear_mobs\n'
  'tellraw @s ' + j({'text': '已重置海神九考进度与神位状态。', 'color': 'gold', 'italic': False}) + '\n')
w('seagod/cheat_killing_domain.mcfunction',
  'tag @s add dl_killing_domain\n'
  'tellraw @s ' + j({'text': '已获得杀戮之都「杀神领域」：身边 12 格内敌人持续虚弱+缓慢，自身获得力量+速度；击败唐晨后进化为觉醒杀神领域。', 'color': 'dark_red', 'bold': True, 'italic': False}) + '\n')
w('seagod/cheat_clear_domain.mcfunction',
  'tag @s remove dl_killing_domain\n'
  'tag @s remove dl_killing_domain_awakened\n'
  'tellraw @s ' + j({'text': '已清除杀神领域（含觉醒状态）。', 'color': 'gold', 'italic': False}) + '\n')

# ---------------------------------------------------------------- 杀神领域（百胜奖励 & 光环）
w('shalu/hundred.mcfunction',
  'tag @s add dl_hundred\n'
  'tag @s add dl_killing_domain\n'
  'advancement grant @s only douluo:gameplay/shalu/hundred\n'
  + GOLD + '200\n' + CRYSTAL + '10\n' +
  'playsound douluo:true_body master @a ~ ~ ~ 1.0 0.8\n'
  'title @s title ' + j({'text': '百 胜 · 杀 神', 'color': 'dark_red', 'bold': True, 'italic': False}) + '\n'
  'title @s subtitle ' + j({'text': '杀神领域已觉醒 · 唐晨的试炼已开启', 'color': 'gold', 'italic': False}) + '\n'
  'title @s times 10 60 20\n'
  'particle minecraft:dust 0.55 0.02 0.02 1.2 ~ ~1 ~ 2 2 2 0.05 80\n'
  'tellraw @s ' + j({'text': '你在杀戮之都达成百胜，获得 ', 'color': 'gold', 'italic': False}) + '\n'
  'tellraw @s ' + j({'text': '杀神', 'color': 'dark_red', 'bold': True, 'italic': False}) + '\n'
  'tellraw @s ' + j({'text': ' 称号、杀神领域（12 格内敌人虚弱+缓慢，自身力量+速度）与挑战杀戮之王·唐晨的资格！', 'color': 'gold', 'italic': False}) + '\n')

aura_sel = ('@e[type=!minecraft:player,tag=!dl_story_npc,tag=!dl_story_model,tag=!dl_npc,tag=!dl_boss_model,'
            'tag=!dl_soulbeast_model,tag=!dl_sg_decor,distance=..12]')
aura_sel16 = aura_sel.replace('distance=..12', 'distance=..16')
w('shalu/killing_domain_aura.mcfunction',
  'effect give @s minecraft:strength 2 0 true\n'
  'effect give @s minecraft:speed 2 0 true\n'
  'execute if entity @s[tag=dl_killing_domain_awakened] run effect give @s minecraft:strength 2 1 true\n'
  'effect give ' + aura_sel + ' minecraft:weakness 2 0 true\n'
  'effect give ' + aura_sel + ' minecraft:slowness 2 0 true\n'
  'execute if entity @s[tag=dl_killing_domain_awakened] run effect give ' + aura_sel16 + ' minecraft:weakness 2 1 true\n'
  'particle minecraft:dust 0.55 0.02 0.02 1.2 ~ ~1 ~ 4 1.5 4 0.02 25\n')

# 唐晨胜利 → 杀神领域进化
p = os.path.join(FUNC, 'boss', 'reward_tang_chen.mcfunction')
s = open(p, encoding='utf-8').read()
if 'v36_killing_domain_awaken' not in s:
    s += ('\n# v36_killing_domain_awaken\n'
          'tag @s add dl_killing_domain\n'
          'tag @s add dl_killing_domain_awakened\n'
          'tellraw @s ' + j({'text': '击败唐晨后，你的杀神领域进一步觉醒：自身力量提升至 II，领域范围扩展至 16 格并附带虚弱 II！', 'color': 'dark_red', 'bold': True, 'italic': False}) + '\n')
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

# progress 提示
p = os.path.join(FUNC, 'shalu', 'progress.mcfunction')
s = open(p, encoding='utf-8').read()
old = '你已达成百胜·杀神，可前往杀神祭坛与唐晨对话挑战。'
if old in s and '杀神领域' not in s:
    s = s.replace('"text":"你已达成百胜·杀神，可前往杀神祭坛与唐晨对话挑战。"', '"text":"你已达成百胜·杀神并获得杀神领域，可前往杀神祭坛与唐晨对话挑战。"')
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

# ---------------------------------------------------------------- 波塞西对话重写
bsx = [
    {'text': '===== 波塞西 · 海神岛大祭司 =====', 'italic': False, 'color': 'gold', 'bold': True},
    {'text': '“海神岛的试炼，不是谁都能承受的。”', 'italic': False, 'color': 'white'},
]
lines = [tell_runs(bsx)]
lines.append('execute if score @s dl_seagod matches 0 run tellraw @s ' + j({'text': '波塞西望向海神殿深处：“海神大人离去前留下了海神九考的传承。若你有心继承海神神位，便以九考证明自己。”', 'color': 'aqua', 'italic': False}) + '\n')
lines.append('execute if score @s dl_seagod matches 0 run tellraw @s ' + j({'text': '海神九考需魂力达到 70 级；开启后进入全新的独立维度「海神领域」，依次完成九项考核。', 'color': 'gray', 'italic': False}) + '\n')
lines.append('execute if score @s dl_seagod matches 0 run tellraw @s ' + j(btn('[接受 · 开启海神九考]', '/function douluo:gameplay/seagod/start', '开启海神神位传承主线（需魂力 70 级）', 'aqua', True)) + '\n')
lines.append('execute if score @s dl_seagod matches 1..9 run tellraw @s ' + j({'text': '海神九考进行中：第 ', 'color': 'aqua', 'italic': False, 'extra': [{'score': {'name': '@s', 'objective': 'dl_seagod'}, 'color': 'yellow'}, {'text': ' 考 / 9 ｜ 海神亲和力 ', 'color': 'aqua'}, {'score': {'name': '@s', 'objective': 'dl_seagod_affinity'}, 'color': 'aqua'}, {'text': '%', 'color': 'aqua'}]}) + '\n')
lines.append('execute if score @s dl_seagod matches 1..9 run tellraw @s ' + j(btn('[进入海神领域 · 继续当前考核]', '/function douluo:gameplay/seagod/enter', '传送到海神领域当前考核的起点', 'gold', True)) + '\n')
lines.append('execute if score @s dl_seagod matches 9 run tellraw @s ' + j(btn('[重新显示七情考验]', '/function douluo:gameplay/seagod/trial9_show', '重新显示当前七情幻境提示与按钮', 'aqua', True)) + '\n')
lines.append('execute if score @s dl_seagod matches 10 run tellraw @s ' + j({'text': '海神九考已圆满——你已是海神神位的继承者。海神之心与海神神装的荣光与你同在。', 'color': 'aqua', 'bold': True, 'italic': False}) + '\n')
lines.append(tell_runs([
    {'text': '挑战信息：海神岛大祭司 ｜ 推荐魂力 Lv.70 ｜ 奖励 160 金魂币 + 10 魂环结晶 + 5 魂骨碎片 + 魂环', 'italic': False, 'color': 'aqua'},
    {'text': '点击下方按钮即可发起挑战：将进入独立、平坦、禁止破坏方块的 Boss 战场，避免波及主世界；胜利后自动返回此处。', 'italic': False, 'color': 'gray'},
]))
lines.append('tellraw @s ' + j([{'text': '⚔ 发起挑战：波塞西（Lv.70）', 'color': 'red', 'bold': True, 'clickEvent': {'action': 'run_command', 'value': '/trigger dl_trigger set 89'}, 'hoverEvent': {'action': 'show_text', 'contents': '进入独立 Boss 战场挑战 波塞西（推荐 Lv.70，附近 16 格队友一同参战）'}}]) + '\n')
w('story/talk_bo_sai_xi.mcfunction', ''.join(lines))

# ---------------------------------------------------------------- 作弊说明页
cheat_lines = [
    {'text': '===== 海神九考 · 神位传承 · 杀神领域 · 作弊指令 =====', 'color': 'aqua', 'bold': True, 'italic': False},
    {'text': '以下每条均可点击执行；用于跳关测试或补领奖励。正常游玩请在波塞西处开启九考。', 'color': 'white', 'italic': False},
]
cl = [tell_runs(cheat_lines)]
for txt, cmd, color, hover in [
    ('[开启海神九考]', '/function douluo:gameplay/seagod/start', 'aqua', '需觉醒且魂力≥70；未开启时开启第1考并传送进海神领域'),
    ('[进入海神领域 · 当前考核]', '/function douluo:gameplay/seagod/enter', 'gold', '传送到当前考核的起点（需已开启九考）'),
    ('[清除神考怪物]', '/function douluo:gameplay/seagod/cheat_clear_mobs', 'yellow', '清除海神领域内的神考 Boss/圣柱守护者'),
    ('[一键完成神位传承]', '/function douluo:gameplay/seagod/cheat_complete', 'light_purple', '直接完成第九考并结算海神神位、神装、全魂环+5万年'),
    ('[重置九考与神位]', '/function douluo:gameplay/seagod/cheat_reset', 'red', '把海神九考、亲和力、神位与杀神领域相关状态清零（不撤销已发物品）'),
    ('[获得杀神领域]', '/function douluo:gameplay/seagod/cheat_killing_domain', 'dark_red', '直接获得杀戮之都杀神领域（12格敌人虚弱+缓慢，自身力量+速度）'),
    ('[清除杀神领域]', '/function douluo:gameplay/seagod/cheat_clear_domain', 'red', '清除杀神领域与觉醒杀神领域标签'),
]:
    cl.append('tellraw @s ' + j(btn(txt, cmd, hover, color, True)) + '\n')
jump_titles = ['海神之光', '环形封锁', '潮汐炼体', '巅峰鲨鲸之战', '挑战圣柱守护者', '坚持一炷香', '拔出海神三叉戟', '九环全魂骨复活陪伴者', '七情考验与神位传承']
for n in range(1, 10):
    cl.append('tellraw @s ' + j(btn('[跳到第%d考 · %s]' % (n, jump_titles[n - 1]), '/function douluo:gameplay/seagod/cheat_jump_%d' % n, '设置进度为第%d考并进入海神领域' % n, 'aqua', False)) + '\n')
cl.append('tellraw @s ' + j(btn('[返回作弊指令目录]', '/function douluo:gameplay/help_cheats', '返回作弊指令大全', 'gold', True)) + '\n')
w('help_cheats/seagod.mcfunction', ''.join(cl))

# ---------------------------------------------------------------- 补丁现有入口
def append_block(path, marker, block):
    s = open(path, encoding='utf-8').read()
    start = '# ' + marker + '_begin'
    end = '# ' + marker + '_end'
    if start in s and end in s:
        a = s.index(start)
        bidx = s.index(end, a) + len(end)
        s = s[:a].rstrip('\n') + '\n' + block.strip('\n') + '\n' + s[bidx:].lstrip('\n')
    else:
        s = s.rstrip('\n') + '\n' + block.strip('\n') + '\n'
    open(path, 'w', encoding='utf-8', newline='\n').write(s)


append_block(os.path.join(FUNC, '..', 'gameplay', 'load.mcfunction'), 'v36_seagod', '''
# v36_seagod_begin
scoreboard objectives add dl_seagod dummy
scoreboard objectives add dl_seagod_affinity dummy
scoreboard objectives add dl_seagod_p dummy
scoreboard objectives add dl_seagod_t dummy
scoreboard objectives add dl_seagod_stage dummy
scoreboard objectives add dl_god dummy
scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_seagod_stage 0
scoreboard players add @a dl_god 0
execute in douluo:seagod_realm run forceload add -4 -4 4 4
function douluo:gameplay/seagod/load
# v36_seagod_end
''')

append_block(os.path.join(FUNC, 'global', 'second_tick.mcfunction'), 'v36_seagod_tick', '''
# v36_seagod_tick_begin
function douluo:gameplay/seagod/second_tick
execute as @a[tag=dl_killing_domain] at @s run function douluo:gameplay/shalu/killing_domain_aura
# v36_seagod_tick_end
''')

append_block(os.path.join(FUNC, 'player', 'first_join.mcfunction'), 'v36_seagod_join', '''
# v36_seagod_join_begin
scoreboard players set @s dl_seagod 0
scoreboard players set @s dl_seagod_affinity 0
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_seagod_stage 0
scoreboard players set @s dl_god 0
# v36_seagod_join_end
''')

append_block(os.path.join(FUNC, 'help_cheats.mcfunction'), 'v36_seagod_help', '''
# v36_seagod_help_begin
tellraw @s [{"text":"[⑪ 海神九考 · 神位传承 · 杀神领域]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/seagod"},"hoverEvent":{"action":"show_text","contents":{"text":"跳考、直接完成海神九考、清除神考怪物、杀神领域开关","italic":false}}}]
# v36_seagod_help_end
''')

# 更新 shalu 作弊页里百胜说明：加入杀神领域
p = os.path.join(FUNC, 'help_cheats', 'shalu.mcfunction')
s = open(p, encoding='utf-8').read()
s = s.replace('直接结算百胜：杀神称号 + 成就 + 200 金魂币 + 10 魂环结晶（可重复触发）',
              '直接结算百胜：杀神称号 + 杀神领域 + 成就 + 200 金魂币 + 10 魂环结晶（可重复触发）')
s = s.replace('直接获得杀戮之都「百胜」资格（只加资格，不发奖励）',
              '直接获得杀戮之都「百胜」资格（只加资格，不发奖励；获得杀神领域请执行下方百胜结算）')
open(p, 'w', encoding='utf-8', newline='\n').write(s)

# 主玩法帮助追加 v36 段
p = os.path.join(FUNC, 'help.mcfunction')
s = open(p, encoding='utf-8').read()
block = '''# v36_seagod_help_begin
tellraw @s {"text":"===== v36 新增：海神九考 · 杀神领域 · 魂兽等级分层 =====","color":"aqua","bold":true,"italic":false}
tellraw @s {"text":"㉑ 海神九考：魂力达到 70 级后，与海神岛的波塞西（-3850,118,232）对话接受海神九考；进入全新独立维度「海神领域」，依次完成：海神之光 → 环形封锁 → 潮汐炼体 → 巅峰鲨鲸之战 → 挑战圣柱守护者 → 坚持一炷香 → 拔出海神三叉戟 → 九环·全魂骨·复活陪伴者 → 七情考验与神位传承。九考圆满继承海神神位，获海神之心、海神神装、全部魂环年限 +50,000 年与永久海神祝福。","color":"aqua","italic":false,"bold":false}
tellraw @s {"text":"㉒ 杀神领域：杀戮之都达成百胜即获得杀神领域（身边 12 格敌人持续虚弱+缓慢，自身力量+速度）；击败杀戮之王·唐晨后进化为觉醒杀神领域（自身力量 II，领域扩至 16 格并附虚弱 II）。","color":"dark_red","italic":false,"bold":false}
tellraw @s {"text":"㉓ 魂兽等级分层：野外只生成低阶魂兽（物种 1~2 阶），魂兽森林外层只生成低中阶魂兽（物种 1~3 阶），两者年份均千年封顶（<10,000 年）；只有魂兽森林核心区（星斗大森林中心湖及核心林海、冰火两仪眼、猎魂森林/落日森林/皇家狩猎场中心圈）才会生成万年以上（10,000~99,000 年）的高阶魂兽。整体魂兽密度已大幅降低（野外 96 格约 12 只、外层约 24 只、核心约 30 只）。","color":"light_purple","italic":false,"bold":false}
tellraw @s [{"text":"[打开海神九考作弊指令]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/help_cheats/seagod"},"hoverEvent":{"action":"show_text","contents":{"text":"跳考、直接完成海神九考、杀神领域开关","italic":false}}}]
# v36_seagod_help_end'''
start = '# v36_seagod_help_begin'; end = '# v36_seagod_help_end'
if start in s and end in s:
    a = s.index(start); e = s.index(end, a) + len(end)
    s = s[:a].rstrip('\n') + '\n' + block + '\n' + s[e:].lstrip('\n')
else:
    s = s.rstrip('\n') + '\n' + block + '\n'
open(p, 'w', encoding='utf-8', newline='\n').write(s)

print('done v36 datapack generation')