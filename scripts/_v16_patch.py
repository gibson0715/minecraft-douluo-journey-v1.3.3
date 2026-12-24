# -*- coding: utf-8 -*-
"""v16 生成器补丁：修复和平模式魂兽/Boss消失、Boss模型旋转、巨兽碰撞箱与追击、中心湖模型CMD统一与去重、六翼天使变身模型被误杀。"""
from pathlib import Path
import re

HERE = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts")
p = HERE / "dl_extra.py"
s = p.read_text(encoding="utf-8")

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"expect {count} got {n} for: {old[:80]!r}"
    s = s.replace(old, new)

# 1) 巨兽 Boss 载体改为岩浆怪（Size:40 巨大真实碰撞箱）
rep('dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", cmd=2231, req=20, model_cmd=4001, scale=17.5,\n         mob="ravager"',
    'dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", cmd=2231, req=20, model_cmd=4001, scale=17.5,\n         mob="magma_cube"')
rep('dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", cmd=2232, req=20, model_cmd=4002, scale=17.5,\n         mob="ravager"',
    'dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", cmd=2232, req=20, model_cmd=4002, scale=17.5,\n         mob="magma_cube"')

# 2) boss_mob_nbt 重写
m = re.search(r"def boss_mob_nbt\(b\):\n(?:.*\n)*?    return nbt \+ \"\}\"\n", s)
assert m, "boss_mob_nbt not found"
new_fn = '''def boss_mob_nbt(b):
    color = "dark_red" if b["key"] == "tang_chen" else ("red" if "ring" in b and b["req"] >= 60 else "gold")
    name_json = js(jtext(b["name"], color, True))
    # v16：普通 Boss 去掉 NoAI，让隐身载体真正追击并攻击玩家；和平模式下由 load/秒级难度兜底强制为普通难度，避免载体被清除。
    nbt = ("{Attributes:[{Name:\\"minecraft:generic.max_health\\",Base:" + f"{b['hp']}.0d" + "},"
           "{Name:\\"minecraft:generic.attack_damage\\",Base:" + f"{b['atk']}.0d" + "},"
           "{Name:\\"minecraft:generic.movement_speed\\",Base:0.30d},"
           "{Name:\\"minecraft:generic.knockback_resistance\\",Base:0.7d},"
           "{Name:\\"minecraft:generic.follow_range\\",Base:48.0d}],"
           f"Health:{b['hp']}.0f,CustomName:'" + name_json + "',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,"
           "ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],")
    if b["mob"] == "magma_cube":
        # 21 格泰坦巨猿/天青牛蟒：Size 40 岩浆怪实体碰撞箱约 20.8×20.8×20.8 格，覆盖整只巨兽模型，玩家可直接左键命中。
        # NoAI 防止岩浆怪弹跳飞走，由 arena_tick 每 tick 命令驱动其转向并缓慢逼近玩家、进入近战范围后撕咬。
        nbt += "Size:40,NoAI:1b,"
    nbt += ("Tags:[\\"dl_boss\\",\\"dl_boss_" + b["key"] + "\\"],"
            "DeathLootTable:\\"douluo:entities/boss_" + b["key"] + "\\","
            "DeathLootTableSeed:0L")
    nbt += ",HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]"
    return nbt + "}"
'''
s = s[:m.start()] + new_fn + s[m.end():]

# 3) 剧情 NPC 中心湖巨兽改用与 Boss 战场完全相同的 CMD 4001/4002
rep('pos=(1984, 75, 422), cmd=7020, scale=17.5', 'pos=(1984, 75, 422), cmd=4001, scale=17.5')
rep('pos=(1984, 74, 442), cmd=7021, scale=17.5', 'pos=(1984, 74, 442), cmd=4002, scale=17.5')

# 4) 巨兽战场清理规则：不再误杀玩家变身模型（dl_wuhun_model），只清理旧版 story 展示实体
old_block = '''        giant_kill_by_key[key] = [
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_wuhun_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=!dl_v15,tag=!dl_boss_model,tag=!dl_soulbeast_model]",
            f"execute in {dim} run kill @e[type=minecraft:marker,tag=dl_story_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=!dl_v15]",
        ]'''
new_block = '''        giant_kill_by_key[key] = [
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]",
            # v16：只清理旧版剧情模型（tag=dl_story_model 且无 dl_v15），绝不误杀玩家 G 键变身武魂模型（dl_wuhun_model）
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:marker,tag=dl_story_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=!dl_v15]",
        ]'''
rep(old_block, new_block)

# 5) 追加重启后保持唯一性：新增 dedupe_lines，并写入每个 ensure 函数开头
dedupe_def = '''
def dedupe_lines(n):
    """同一剧情 NPC 的 marker / 模型 / 名牌只保留离标准坐标最近的一份，清掉 load 时代遗留的重复实体。"""
    key, x, y, z, dim = n["key"], n["pos"][0], n["pos"][1], n["pos"][2], n["dim"]
    out = []
    for etype, tag in (("minecraft:marker", f"dl_story_{key}"),
                       ("minecraft:item_display", f"dl_story_model_{key}"),
                       ("minecraft:text_display", f"dl_story_name_{key}")):
        keep = f"dl_keep_v16_{key}"
        out += [
            f"execute in {dim} positioned {x} {y} {z} as @e[type={etype},tag={tag},sort=nearest,limit=1] run tag @s add {keep}",
            f"execute in {dim} run kill @e[type={etype},tag={tag},tag=!{keep}]",
            f"execute in {dim} run tag @e[type={etype},tag={keep},tag={tag}] remove {keep}",
        ]
    return out

fn("setup/world_story_npcs", spawn_story)
'''
rep('\nfn("setup/world_story_npcs", spawn_story)\n', dedupe_def)
rep('''    if key in giant_kill_by_key:
        ensure_lines = giant_kill_by_key[key] + ensure_lines''',
'''    ensure_lines = dedupe_lines(n) + (giant_kill_by_key[key] if key in giant_kill_by_key else []) + ensure_lines''')

# 6) 开场一次性清理重复巨兽（尽力而为；玩家走近时 ensure 仍会再次去重）
rep('''append_fn("global/second_tick", ["function douluo:gameplay/story/migrate_v14_giants"] + story_ensure_calls)''',
'''fn("story/dedupe_giants_load", dedupe_lines(STORY_BY_KEY["titan_ape"]) + dedupe_lines(STORY_BY_KEY["azure_bull_python"]))
/* never */'''.replace('/* never */', '') + '''append_fn("global/second_tick", ["difficulty normal"] + story_ensure_calls)''')

# 7) load：强制普通难度、不再在 load 时 summon 全部剧情 NPC（重复实体根源），改为一次旧版清理+中心湖去重
rep('''    "execute in douluo:boss_arena run forceload add -16 -16 32 32",
    "function douluo:gameplay/setup/world_story_npcs",
    "function douluo:gameplay/story/migrate_v14_giants",
])''',
'''    "execute in douluo:boss_arena run forceload add -16 -16 32 32",
    # v16：强制普通难度，否则和平模式会立刻清除所有 Monster 类魂兽/Boss 载体
    "difficulty normal",
    "function douluo:gameplay/story/migrate_v14_giants",
    # v16：不再在 load 时批量 summon 剧情 NPC（区块未加载时会重复生成 3 份）；改由玩家靠近 48 格时的 ensure 幂等生成并去重
    "execute in minecraft:overworld run forceload add 1968 416 1999 447",
    "function douluo:gameplay/story/dedupe_giants_load",
    "execute in minecraft:overworld run forceload remove 1968 416 1999 447",
])''')

# 8) arena_tick：巨兽追击（玩家进入 13 格内停下肉搏）、重试次数放宽
old_at = '''fn("boss/arena_tick", [
    "execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0",'''
new_at = '''fn("boss/arena_tick", [
    "execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0",
    # v16 巨兽 Boss 追击：岩浆怪载体 NoAI，由命令驱动转向玩家并缓慢逼近（13 格内停止，交给 ability 撕咬），模型随载体朝向
    "execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s facing entity @p[tag=dl_in_arena] eyes run tp @s ~ ~ ~ ~ 0",
    "execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s unless entity @a[tag=dl_in_arena,distance=..13] if entity @a[tag=dl_in_arena,distance=..48] run tp @s ^ ^ ^0.10",'''
rep(old_at, new_at)

rep('''    "execute if score #arena dl_arena_retry matches 4.. run function douluo:gameplay/boss/arena_abort",
    "execute if score #arena dl_arena_retry matches ..3 run function douluo:gameplay/boss/arena_spawn_attempt",''',
'''    "execute if score #arena dl_arena_retry matches 8.. run function douluo:gameplay/boss/arena_abort",
    "execute if score #arena dl_arena_retry matches ..7 run function douluo:gameplay/boss/arena_spawn_attempt",''')

# 9) Boss 模型不再每 tick 自转：跟随载体位置并同步载体水平朝向（面向玩家）
old_mt = '''            mt_lines.append(
                f"execute in {dim} as @e[type=!minecraft:player,tag=dl_boss_{b['key']},limit=1] at @s run tp @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] ~ ~{boss_display_dy(b)} ~")
            mt_lines.append(
                f"execute in {dim} as @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] at @s run tp @s ~ ~ ~ ~1.6 ~")'''
new_mt = '''            mt_lines.append(
                f"execute in {dim} as @e[type=!minecraft:player,tag=dl_boss_{b['key']},limit=1] at @s run tp @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] ~ ~{boss_display_dy(b)} ~ ~ ~")'''
rep(old_mt, new_mt)

# 10) 巨型 Boss 近战撕咬（配合范围技能）
rep('''    if key == "titan_ape":
        ab += [
            "particle minecraft:explosion_emitter ~ ~ ~ 0.5 0.3 0.5 0 1",
            "particle minecraft:block minecraft:stone ~ ~0.2 ~ 6.0 0.1 6.0 0.15 60",
            boss_dmg(key, 13, 4, "magic"),
            "effect give @a[distance=..13] minecraft:slowness 3 1 true",
        ]''',
'''    if key == "titan_ape":
        ab += [
            "particle minecraft:explosion_emitter ~ ~ ~ 0.5 0.3 0.5 0 1",
            "particle minecraft:block minecraft:stone ~ ~0.2 ~ 6.0 0.1 6.0 0.15 60",
            boss_dmg(key, 13, 4, "magic"),
            "execute as @a[distance=..15] at @s run damage @s 5 minecraft:mob_attack by @e[tag=dl_boss_titan_ape,limit=1]",
            "effect give @a[distance=..13] minecraft:slowness 3 1 true",
        ]''')

# 11) pack.mcmeta 描述
rep('斗罗大陆 v15 玩法数据包（G键武魂变身/手持武魂/21格巨兽/Boss战场状态机/高密度魂兽）',
    '斗罗大陆 v16 玩法数据包（强制普通难度/真实碰撞巨兽Boss/魂兽生态/武魂变身修复/剧情NPC去重）')

p.write_text(s, encoding="utf-8")
print("dl_extra.py patched OK")

# ---------------- gen_datapack.py ----------------
p2 = HERE / "gen_datapack.py"
g = p2.read_text(encoding="utf-8")

def rep2(old, new, count=1):
    global g
    n = g.count(old)
    assert n == count, f"gen expect {count} got {n} for: {old[:90]!r}"
    g = g.replace(old, new)

# 变身模型加 dl_v15 防误清
rep2('''f"execute at @s run summon minecraft:item_display ~ ~ ~ " + item_display_cmd(cmd, scale, ["dl_wuhun_model", f"dl_wuhun_m{id_}"], trans, 8.0),''',
     '''f"execute at @s run summon minecraft:item_display ~ ~ ~ " + item_display_cmd(cmd, scale, ["dl_wuhun_model", f"dl_wuhun_m{id_}", "dl_v15"], trans, 8.0),''')

# off 只清自己周围 10 格，避免多人联机误删队友变身模型
rep2('''+ [f"execute if score @s dl_pid matches {s} run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}]" for s in range(1, 9)] + [''',
     '''+ [f"execute if score @s dl_pid matches {s} run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..10]" for s in range(1, 9)] + [''')

# wuhun/tick 重写：按玩家附近自愈，孤儿模型仅清理身边 6 格内没有变身玩家的
old_wt = '''for s in range(1, 9):
    wtick.append(f"execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_{s}] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..5] run function douluo:gameplay/wuhun/model_dispatch")
    for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
        wtick.append(f"execute in {dim} unless entity @a[tag=dl_wuhun_on,tag=dl_slot_{s}] run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}]")'''
new_wt = '''for s in range(1, 9):
    wtick.append(f"execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_{s}] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..5] run function douluo:gameplay/wuhun/model_dispatch")
# v16：只清理身边 6 格内没有任何“已变身玩家”的孤儿武魂模型；绝不按武魂槽位在整维度误杀正在变身的模型
for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
    wtick.append(f"execute in {dim} as @e[type=minecraft:item_display,tag=dl_wuhun_model] at @s unless entity @a[tag=dl_wuhun_on,tag=!dl_weapon_on,distance=..6] run kill @s")'''
rep2(old_wt, new_wt)

# models_tick wuhun 跟随：只跟随离玩家最近 6 格内的一份模型
rep2('''    mt.append(f"execute as @a[tag=dl_wuhun_on,tag=dl_slot_{s}] at @s run tp @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}] ~ ~ ~ ~ 0")''',
     '''    mt.append(f"execute as @a[tag=dl_wuhun_on,tag=dl_slot_{s}] at @s run tp @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..6,sort=nearest,limit=1] ~ ~ ~ ~ 0")''')

# load 提示与 pack.mcmeta
rep2('【斗罗大陆 v15】', '【斗罗大陆 v16】')
rep2('"pack": {"pack_format": 15, "description": "斗罗大陆 v9 魂师核心数据包（觉醒/魂力/魂环/魂技/附体/真身/猎魂/任务进度）"}',
     '"pack": {"pack_format": 15, "description": "斗罗大陆 v16 魂师核心数据包（觉醒/魂力/魂环/魂技/G键变身/猎魂/任务进度）"}')
p2.write_text(g, encoding="utf-8")
print("gen_datapack.py patched OK")
