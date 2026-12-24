# -*- coding: utf-8 -*-
"""v9 玩法扩展：11 位 Boss 与魂兽副本、悬赏系统、区域势力 NPC 商店、魂骨、PvP 区域控制。
在 gen_datapack.py 生成基础数据包之后调用，向已有数据包追加函数/进度/掉落表并修补入口函数。
"""
import json
from pathlib import Path

from dl_data import COMMON_ITEMS, RING_TIERS, WUHUN_BY_ID

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "datapack" / "douluo_gameplay"
S = "minecraft:snowball"
RP_ITEM = HERE.parent / "resourcepack" / "Douluo_Gameplay" / "assets" / "douluo" / "models" / "item"

def _bounds(name):
    data = json.loads((RP_ITEM / (name + ".json")).read_text(encoding="utf-8"))
    xs, ys, zs = [], [], []
    for e in data.get("elements", []):
        f, t = e["from"], e["to"]
        xs += [f[0], t[0]]; ys += [f[1], t[1]]; zs += [f[2], t[2]]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)

def _boss_model_name(b):
    return {"titan_ape": "boss_1", "azure_bull_python": "boss_2"}.get(b["key"], "")

def boss_display_dy(b):
    """ItemDisplay 相对 Boss 脚底的竖直偏移：让模型最低点正好落在 Boss 所站地面。"""
    nm = _boss_model_name(b)
    if nm:
        _, _, ymin, _, _, _ = _bounds(nm)
        return round((8.0 - ymin) / 16.0 * b["scale"], 2)
    return round(b["scale"] * 0.5, 2)

def boss_height_blocks(b):
    nm = _boss_model_name(b)
    if nm:
        _, _, ymin, ymax, _, _ = _bounds(nm)
        return (ymax - ymin) / 16.0 * b["scale"]
    return b["scale"]


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def qarg(obj):
    # 命令参数为原始 JSON（Minecraft 的 JSON 参数不接受单引号包裹）
    return js(obj)


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def fn(name, lines):
    write("data/douluo/functions/gameplay/" + name + ".mcfunction", "\n".join(lines) + "\n")


def append_fn(name, lines):
    p = ROOT / "data/douluo/functions/gameplay" / (name + ".mcfunction")
    p.parent.mkdir(parents=True, exist_ok=True)
    cur = p.read_text(encoding="utf-8") if p.exists() else ""
    if not cur.endswith("\n"):
        cur += "\n"
    p.write_text(cur + "\n".join(lines) + "\n", encoding="utf-8")


def insert_fn_before(name, marker, lines):
    p = ROOT / "data/douluo/functions/gameplay" / (name + ".mcfunction")
    cur = p.read_text(encoding="utf-8").splitlines()
    out = []
    done = False
    for line in cur:
        if not done and line.strip() == marker:
            out.extend(lines)
            done = True
        out.append(line)
    if not done:
        out.extend(lines)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def jtext(text, color=None, bold=False, italic=False):
    d = {"text": text, "italic": italic}
    if color:
        d["color"] = color
    if bold:
        d["bold"] = True
    return d


def tell(target, comp):
    return "tellraw " + target + " " + qarg(comp)


def give_custom(target, cmd, name, color, lore, count=1, extra_nbt=""):
    disp = "Name:'" + js(jtext(name, color)) + "'"
    if lore:
        disp += ",Lore:[" + ",".join("'" + js(jtext(x, "gray")) + "'" for x in lore) + "]"
    nbt = "{CustomModelData:" + str(cmd) + (("," + extra_nbt) if extra_nbt else "") + ",display:{" + disp + "}}"
    return f"give {target} minecraft:snowball{nbt} {count}"


def give_item(target, key, count=1):
    item_id, cmd, name, color, lore, _model = COMMON_ITEMS[key]
    return give_custom(target, cmd, name, color, lore, count)


def ring_give(target, tier, sp=0, year=0, sp_name=""):
    t, cname, color, cmd = RING_TIERS[tier - 1]
    c = {1: "white", 2: "yellow", 3: "light_purple", 4: "dark_purple", 5: "red"}[tier]
    if sp > 0 and year > 0 and sp_name:
        # v27/29：Boss 奖励魂环写入个体年份与来源兽种，使魂环带属性与年份强度（不再是无属性的通用环）
        name = f"{cname}魂环·{sp_name}（{year:,}年）"
        lore = [f"魂环年份：{year:,} 年（{cname}）", "右键吸收 · 自动占据下一魂环位",
                "需魂力达到：下一环位 × 10"]
        return give_custom(target, int(cmd), name, c, lore, 1,
                           extra_nbt=f"dl_year:{year},dl_sp:{sp}")
    return give_custom(target, int(cmd), f"{cname}魂环", c,
                       ["右键吸收 · 自动占据下一魂环位", "需魂力达到：下一环位 × 10"], 1)


# ------------------------------------------------------------------ 扩展物品（悬赏令 / 魂骨 / Boss 挑战令）
ITEM_BOUNTY = (2221, "悬赏令", "gold", ["右键接取悬赏：讨伐指定数量的敌人", "完成后自动发放魂币与魂环结晶"], "bounty_order")
ITEM_SOULBONE = (2222, "魂骨", "aqua", ["右键融入体内：永久获得抗性与力量", "由五枚魂骨碎片在铁匠熔炉中锻造而成"], "soul_bone")

BOSSES = [
    dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", cmd=2231, req=20, model_cmd=4001, scale=17.5,
         mob="magma_cube", hp=340, atk=13, where="星斗大森林·中心湖（星斗大森林深处）",
         biomes=["xingdou_lake", "xingdou_forest"], gold=45, crystal=4, shard=2, ring=5, token_price=20),
    dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", cmd=2232, req=20, model_cmd=4002, scale=17.5,
         mob="magma_cube", hp=360, atk=14, where="星斗大森林·中心湖（星斗大森林深处）",
         biomes=["xingdou_lake", "xingdou_forest"], gold=45, crystal=4, shard=2, ring=5, token_price=20),
    dict(key="ice_scorpion", name="冰碧帝皇蝎", title="极北冰原的冰帝", cmd=2233, req=40, model_cmd=4004, scale=3.4,
         mob="ravager", hp=460, atk=16, where="极北之地冰原", biomes=["jibei"], gold=70, crystal=6, shard=3, ring=5, token_price=50),
    dict(key="deep_sea_whale", name="深海魔鲸王", title="无尽深海之主", cmd=2234, req=50, model_cmd=4003, scale=3.8,
         mob="elder_guardian", hp=560, atk=15, where="瀚海城港口外的近海", biomes=["hanhai_city"], gold=90, crystal=8, shard=4, ring=5, token_price=60),
    dict(key="hu_lie_na", name="胡列娜", title="武魂殿黄金一代·妖狐", cmd=2235, req=20, model_cmd=7012, scale=0.93,
         mob="witch", hp=280, atk=11, where="武魂城大广场 / 教皇殿前", biomes=["wuhun_city", "jiaohuang_dian", "wuhun_shengdian"],
         gold=35, crystal=3, shard=2, ring=0, token_price=15),
    dict(key="xie_yue", name="邪月", title="武魂殿黄金一代·月刃", cmd=2236, req=20, model_cmd=7013, scale=0.96,
         mob="vindicator", hp=300, atk=13, where="武魂城大广场 / 教皇殿前", biomes=["wuhun_city", "jiaohuang_dian", "wuhun_shengdian"],
         gold=35, crystal=3, shard=2, ring=0, token_price=15),
    dict(key="yan", name="焱", title="武魂殿黄金一代·火焰领主", cmd=2237, req=25, model_cmd=7014, scale=0.98,
         mob="blaze", hp=260, atk=12, where="武魂城大广场 / 教皇殿前", biomes=["wuhun_city", "jiaohuang_dian", "wuhun_shengdian"],
         gold=35, crystal=3, shard=2, ring=0, token_price=15),
    dict(key="gu_rong", name="古榕", title="骨斗罗·七宝琉璃宗守护者", cmd=2238, req=50, model_cmd=7018, scale=0.98,
         mob="stray", hp=520, atk=14, where="七宝琉璃宗", biomes=["qibao"], gold=80, crystal=6, shard=3, ring=0, token_price=50),
    dict(key="tang_hao", name="唐昊", title="昊天斗罗", cmd=2239, req=60, model_cmd=7010, scale=1.02,
         mob="vindicator", hp=720, atk=18, where="昊山村 / 昊天宗", biomes=["haoshan_village", "haotian"],
         gold=120, crystal=8, shard=4, ring=5, token_price=80),
    dict(key="bo_sai_xi", name="波塞西", title="海神岛大祭司", cmd=2240, req=70, model_cmd=7011, scale=1.0,
         mob="evoker", hp=860, atk=17, where="海神岛·海神殿", biomes=["haishen_dian", "haishen_island"],
         gold=160, crystal=10, shard=5, ring=5, token_price=100),
    dict(key="tang_chen", name="唐晨", title="杀戮之王·修罗斗罗", cmd=2241, req=80, model_cmd=7019, scale=1.0,
         mob="wither_skeleton", hp=1100, atk=20, where="杀戮之都·杀神祭坛（需百胜）", biomes=[],
         dimension="douluo:slaughter_city", altar=(44, 18, -1250), require_tag="dl_hundred",
         gold=300, crystal=15, shard=8, ring=5, token_price=150),
    # v10 新增 Boss：唐三（史莱克学院），击败后永久习得玄天功（修炼加速）
    dict(key="tang_san", name="唐三", title="史莱克学院·蓝银皇·玄天功传人", cmd=2242, req=30, model_cmd=7002, scale=0.95,
         mob="vindicator", hp=420, atk=15, where="史莱克学院·操场（索托城东侧）", biomes=["shrek_academy"],
         gold=80, crystal=6, shard=3, ring=4, token_price=35),
    # v13 新增第 13 位 Boss：武魂殿教皇·比比东（死亡蛛皇），对话即可进入独立 Boss 战场挑战
    # v18：比比东 Boss 改用专属战斗模型 boss_bi_dong（CMD 4016，紫金战甲+蛛皇骨翼），不再复用剧情 NPC 紫袍教皇 npc_bi_dong(4005)
    dict(key="bi_dong", name="比比东", title="武魂殿教皇·死亡蛛皇", cmd=2243, req=75, model_cmd=4016, scale=1.15,
         mob="ravager", hp=920, atk=18, where="武魂城·教皇殿", biomes=["jiaohuang_dian", "wuhun_shengdian"],
         gold=180, crystal=12, shard=5, ring=5, token_price=120),
]
BOSS_BY_KEY = {b["key"]: b for b in BOSSES}
BOSS_BY_CMD = {b["cmd"]: b for b in BOSSES}
# v29 Boss 奖励魂环元数据：key -> (dl_sp 兽种序号 17..29, 兽种名, 个体年份)
BOSS_RING_META = {
    "titan_ape": (17, "泰坦巨猿", 110000),
    "azure_bull_python": (18, "天青牛蟒", 110000),
    "ice_scorpion": (19, "冰碧帝皇蝎", 110000),
    "deep_sea_whale": (20, "深海魔鲸", 110000),
    "tang_hao": (25, "昊天斗罗·唐昊", 110000),
    "bo_sai_xi": (26, "海神斗罗·波塞西", 110000),
    "tang_chen": (27, "修罗斗罗·唐晨", 110000),
    "tang_san": (28, "海神·唐三", 80000),
    "bi_dong": (29, "教皇·比比东", 110000),
}

# 追加物品退款函数
for key, (cmd, name, color, lore, model) in {"bounty_order": (2221, "悬赏令", "gold", ["右键接取悬赏：讨伐指定数量的敌人", "完成后自动发放魂币与魂环结晶"], "bounty_order"),
                                             "soul_bone": (2222, "魂骨", "aqua", ["右键融入体内：永久获得抗性与力量", "由五枚魂骨碎片在铁匠熔炉中锻造而成"], "soul_bone")}.items():
    fn(f"items/refund/cmd_{cmd}", [give_custom("@s", cmd, name, color, lore, 1)])
for b in BOSSES:
    n = b["name"]
    fn(f"items/refund/bt_{b['key']}", [give_custom("@s", b["cmd"], f"{n}挑战令", "red" if b["key"] == "tang_chen" else "gold",
                                                      [f"挑战地点：{b['where']}", f"推荐魂力：{b['req']} 级", "右键使用：在该地点召唤 Boss 开战"], 1)])

# ------------------------------------------------------------------ load 追加
append_fn("load", [
    "scoreboard objectives add dl_bounty dummy",
    "scoreboard objectives add dl_bounty_base dummy",
    "scoreboard objectives add dl_bounty_target dummy",
    "scoreboard objectives add dl_bounty_gold dummy",
    "scoreboard objectives add dl_bounty_crystal dummy",
    "scoreboard objectives add dl_bounty_done dummy",
    "scoreboard objectives add dl_bone dummy",
    "team add dl_peace",
    "team modify dl_peace friendlyFire false",
    "team modify dl_peace collisionRule never",
    "function douluo:gameplay/setup/world_npcs",
])

# ------------------------------------------------------------------ tick / player 接口
append_fn("player/tick", ["function douluo:gameplay/player/extra_tick"])
append_fn("global/second_tick", [
    "execute as @a[scores={dl_bounty=1..}] at @s run function douluo:gameplay/bounty/check",
    "execute in minecraft:overworld as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick",
    "execute in douluo:slaughter_city as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick",
    "execute in douluo:boss_arena as @e[type=!minecraft:player,tag=dl_boss] at @s run function douluo:gameplay/boss/ability_tick",
    "execute in minecraft:overworld run function douluo:gameplay/boss/check_victory",
    "execute in douluo:slaughter_city run function douluo:gameplay/boss/check_victory",
    "execute in douluo:boss_arena run function douluo:gameplay/boss/check_victory",
    # v18：非战斗状态（busy=0）时每秒清扫一次 Boss 战场残渣——Boss/模型/anchor/残留特效（玩家阵亡传出后区块卸载导致 arena_reset 的 kill 落空而残留的“紫色教皇”）
    "execute if score #arena dl_arena_busy matches 0 in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]",
    "execute if score #arena dl_arena_busy matches 0 in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_boss_model]",
    "execute if score #arena dl_arena_busy matches 0 in douluo:boss_arena run kill @e[type=minecraft:marker,tag=dl_boss_anchor]",
    "execute if score #arena dl_arena_busy matches 0 in douluo:boss_arena run kill @e[tag=dl_boss_fx]",
    # 注：玩家魂技特效 dl_mod_fx / 真身 dl_ult_vfx 不在这里清（避免战斗结束后在战场里放技能被误清），
    # 改由 SkillFxManager.sweepOrphans（每 20 tick 清“无主”实体）+ skills/vfx_cleanup 三维度清理负责。
])
append_fn("ring/passive_tick", [
    "effect give @a[scores={dl_bone=1..}] minecraft:resistance 4 0 true",
    "effect give @a[scores={dl_bone=1..}] minecraft:strength 4 0 true",
])

fn("player/extra_tick", [
    "function douluo:gameplay/pvp/check",
])

# ------------------------------------------------------------------ PvP 区域控制（斗魂场 & 杀戮之都）
fn("pvp/check", [
    "execute if entity @s[tag=dl_pvp_on] unless dimension douluo:slaughter_city unless biome ~ ~ ~ douluo:tiandou_arena run function douluo:gameplay/pvp/off",
    "execute unless dimension douluo:slaughter_city unless biome ~ ~ ~ douluo:tiandou_arena unless entity @s[tag=dl_peace_team] run function douluo:gameplay/pvp/peace",
    "execute if dimension douluo:slaughter_city unless entity @s[tag=dl_pvp_on] run function douluo:gameplay/pvp/on",
    "execute if biome ~ ~ ~ douluo:tiandou_arena unless entity @s[tag=dl_pvp_on] run function douluo:gameplay/pvp/on",
])
fn("pvp/peace", [
    "team join dl_peace @s",
    "tag @s add dl_peace_team",
])
fn("pvp/on", [
    "team leave @s",
    "tag @s remove dl_peace_team",
    "tag @s add dl_pvp_on",
    "playsound minecraft:entity.blaze.ambient master @s ~ ~ ~ 0.6 1.2",
    "title @s actionbar " + qarg(jtext("⚔ PvP 已开启（仅斗魂场与杀戮之都）", "red", True)),
])
fn("pvp/off", [
    "tag @s remove dl_pvp_on",
    "team join dl_peace @s",
    "tag @s add dl_peace_team",
    "title @s actionbar " + qarg(jtext("☮ 已离开 PvP 区域，恢复和平模式", "green")),
])

# ------------------------------------------------------------------ 右手分发修补
rc_path = ROOT / "data/douluo/functions/gameplay/items/right_click.mcfunction"
rc_text = rc_path.read_text(encoding="utf-8")
rc_text = rc_text.replace("execute if score #cmd dl_tmp matches 2217..2218 run function douluo:gameplay/items/rc_keep",
                          "execute if score #cmd dl_tmp matches 2217 run function douluo:gameplay/items/rc_keep")
rc_text += "\n".join([
    "execute if score #cmd dl_tmp matches 2218 run function douluo:gameplay/items/rc_bone_shard",
    "execute if score #cmd dl_tmp matches 2221 run function douluo:gameplay/items/rc_bounty",
    "execute if score #cmd dl_tmp matches 2222 run function douluo:gameplay/items/rc_soulbone",
    "execute if score #cmd dl_tmp matches 2231..2243 run function douluo:gameplay/items/rc_boss_token",
]) + "\n"
rc_path.write_text(rc_text, encoding="utf-8")

KILL_NEAR = "kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]"

# 魂骨碎片：5 枚锻造魂骨
fn("items/rc_bone_shard", [
    KILL_NEAR,
    "function douluo:gameplay/items/refund/common_bone_shard",
    "scoreboard players set #cnt dl_tmp 0",
    "execute store result score #cnt dl_tmp run clear @s minecraft:snowball{CustomModelData:2218} 0",
    "execute if score #cnt dl_tmp matches 5.. run clear @s minecraft:snowball{CustomModelData:2218} 5",
    "execute if score #cnt dl_tmp matches 5.. run function douluo:gameplay/items/forge_soulbone",
    "execute if score #cnt dl_tmp matches ..4 run " + tell("@s", [jtext("锻造魂骨需要 5 枚魂骨碎片，当前仅有 ", "red"), {"score": {"name": "#cnt", "objective": "dl_tmp"}, "color": "yellow"}, jtext(" 枚。", "red")]),
])
fn("items/forge_soulbone", [
    give_custom("@s", 2222, "魂骨", "aqua", ["右键融入体内：永久获得抗性与力量", "由五枚魂骨碎片在铁匠熔炉中锻造而成"], 1),
    "playsound douluo:ring_absorb master @s ~ ~ ~ 0.9 0.8",
    "particle minecraft:enchant ~ ~1 ~ 0.8 1.0 0.8 0.8 40",
    tell("@s", jtext("五枚魂骨碎片在魂力熔炉中凝聚成一块魂骨！右键即可融入体内。", "aqua", True)),
])
fn("items/rc_soulbone", [
    KILL_NEAR,
    "execute if score @s dl_bone matches 1 run function douluo:gameplay/items/refund/cmd_2222",
    "execute if score @s dl_bone matches 1 run " + tell("@s", jtext("你已经融合过一块魂骨，无法再融合第二块。", "yellow")),
    "execute unless score @s dl_bone matches 1 run function douluo:gameplay/items/equip_soulbone",
])
fn("items/equip_soulbone", [
    "scoreboard players set @s dl_bone 1",
    "playsound douluo:true_body master @a ~ ~ ~ 0.7 1.3",
    "particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 60",
    tell("@s", jtext("魂骨融入体内：永久获得抗性提升 I 与力量 I（死亡不掉落）。", "aqua", True)),
])

# ------------------------------------------------------------------ 悬赏系统
fn("items/rc_bounty", [
    KILL_NEAR,
    "scoreboard players set #has dl_tmp 0",
    "execute if score @s dl_bounty matches 1 run scoreboard players set #has dl_tmp 1",
    "execute if score #has dl_tmp matches 1 run function douluo:gameplay/items/refund/cmd_2221",
    "execute if score #has dl_tmp matches 1 run " + tell("@s", jtext("你已经接取了一份悬赏令，完成当前悬赏后再接取新的。", "yellow")),
    "execute if score #has dl_tmp matches 0 run function douluo:gameplay/bounty/accept",
])
fn("bounty/accept", [
    "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/cmd_2221",
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法接取悬赏。", "red")),
    "execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp = #tick dl_tick",
    "execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp += @s dl_pid",
    "execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp += #tick dl_tick",
    "execute if score @s dl_awakened matches 1 run scoreboard players operation #r dl_tmp %= #3 dl_const",
    "execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 0 run function douluo:gameplay/bounty/tier_0",
    "execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 1 run function douluo:gameplay/bounty/tier_1",
    "execute if score @s dl_awakened matches 1 if score #r dl_tmp matches 2 run function douluo:gameplay/bounty/tier_2",
])
for i, (cnt, gold, cry, desc) in enumerate([(6, 15, 1, "清剿：击杀 6 名敌人"), (10, 25, 2, "讨伐：击杀 10 名敌人"), (15, 40, 3, "征伐：击杀 15 名敌人")]):
    fn(f"bounty/tier_{i}", [
        "scoreboard players set @s dl_bounty 1",
        "scoreboard players operation @s dl_bounty_base = @s dl_mob_kills",
        f"scoreboard players set @s dl_bounty_target {cnt}",
        f"scoreboard players set @s dl_bounty_gold {gold}",
        f"scoreboard players set @s dl_bounty_crystal {cry}",
        "playsound minecraft:item.book.page_turn master @s ~ ~ ~ 0.8 1.1",
        tell("@s", [jtext("【悬赏令】", "gold", True), jtext(f"{desc}，奖励 {gold} 金魂币 + {cry} 魂环结晶。", "yellow")]),
        "title @s actionbar " + qarg(jtext(f"悬赏已接取：{desc}", "gold")),
    ])
fn("bounty/check", [
    "scoreboard players operation #need dl_tmp = @s dl_bounty_base",
    "scoreboard players operation #need dl_tmp += @s dl_bounty_target",
    "execute if score @s dl_mob_kills >= #need dl_tmp run function douluo:gameplay/bounty/complete",
])
fn("bounty/complete", [
    "scoreboard players set @s dl_bounty 0",
    "scoreboard players add @s dl_bounty_done 1",
    "execute store result score #g dl_tmp run scoreboard players get @s dl_bounty_gold",
    "execute if score #g dl_tmp matches 1.. run function douluo:gameplay/bounty/give_gold",
    "execute store result score #c dl_tmp run scoreboard players get @s dl_bounty_crystal",
    "execute if score #c dl_tmp matches 1.. run function douluo:gameplay/bounty/give_crystal",
    "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.2",
    "particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 50",
    tell("@s", jtext("【悬赏令】完成！奖励已发放，可继续向各地势力 NPC 购买悬赏令。", "green", True)),
    "execute if score @s dl_bounty_done matches 5 run function douluo:gameplay/bounty/bonus",
])
# 使用循环逐枚 give，兼容任意奖励数量
fn("bounty/give_gold", [
    "give @s minecraft:snowball{CustomModelData:2201,display:{Name:'" + js(jtext("金魂币", "gold")) + "',Lore:['" + js(jtext("斗罗大陆通用货币", "gray")) + "','" + js(jtext("可在悬赏与商队处使用", "gray")) + "']}} 1",
    "scoreboard players remove #g dl_tmp 1",
    "execute if score #g dl_tmp matches 1.. run function douluo:gameplay/bounty/give_gold",
])
fn("bounty/give_crystal", [
    "give @s minecraft:snowball{CustomModelData:2217,display:{Name:'" + js(jtext("魂环结晶", "aqua")) + "',Lore:['" + js(jtext("魂环凝聚而成的珍贵材料", "gray")) + "']}} 1",
    "scoreboard players remove #c dl_tmp 1",
    "execute if score #c dl_tmp matches 1.. run function douluo:gameplay/bounty/give_crystal",
])
fn("bounty/bonus", [
    "scoreboard players set @s dl_bounty_done 0",
    give_item("@s", "ring_crystal", 3),
    tell("@s", jtext("【悬赏达人】累计完成 5 次悬赏，额外奖励 3 枚魂环结晶！", "gold", True)),
    "playsound douluo:true_body master @s ~ ~ ~ 0.6 1.4",
])

# ------------------------------------------------------------------ Boss 通用（挑战令/召唤/能力/胜利）
def boss_mob_nbt(b):
    color = "dark_red" if b["key"] == "tang_chen" else ("red" if "ring" in b and b["req"] >= 60 else "gold")
    name_json = js(jtext(b["name"], color, True))
    # v16：普通 Boss 去掉 NoAI，让隐身载体真正追击并攻击玩家；和平模式下由 load/秒级难度兜底强制为普通难度，避免载体被清除。
    nbt = ("{Attributes:[{Name:\"minecraft:generic.max_health\",Base:" + f"{b['hp']}.0d" + "},"
           "{Name:\"minecraft:generic.attack_damage\",Base:" + f"{b['atk']}.0d" + "},"
           "{Name:\"minecraft:generic.movement_speed\",Base:0.30d},"
           "{Name:\"minecraft:generic.knockback_resistance\",Base:0.7d},"
           "{Name:\"minecraft:generic.follow_range\",Base:48.0d}],"
           f"Health:{b['hp']}.0f,CustomName:'" + name_json + "',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,"
           "ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],")
    if b["mob"] == "magma_cube":
        # 21 格泰坦巨猿/天青牛蟒：Size 40 岩浆怪实体碰撞箱约 20.8×20.8×20.8 格，覆盖整只巨兽模型，玩家可直接左键命中。
        # NoAI 防止岩浆怪弹跳飞走，由 arena_tick 每 tick 命令驱动其转向并缓慢逼近玩家、进入近战范围后撕咬。
        nbt += "Size:40,NoAI:1b,"
    nbt += ("Tags:[\"dl_boss\",\"dl_boss_" + b["key"] + "\"],"
            "DeathLootTable:\"douluo:entities/boss_" + b["key"] + "\","
            "DeathLootTableSeed:0L")
    nbt += ",HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]"
    return nbt + "}"


def display_cmd(cmd, scale, tags):
    tag_str = ",".join('"' + t + '"' for t in tags)
    return ("{Tags:[" + tag_str + "],"
            f"item:{{id:\"minecraft:amethyst_shard\",Count:1b,tag:{{CustomModelData:{cmd}}}}},"
            "transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],"
            f"scale:[{scale}f,{scale}f,{scale}f]}},view_range:64.0f" + "}")


def boss_dmg(key, radius, amount, dtype):
    return f"execute as @a[distance=..{radius}] at @s run damage @s {amount} minecraft:{dtype} by @e[tag=dl_boss_{key},limit=1]"


for b in BOSSES:
    key = b["key"]
    # 使用挑战令
    use = [
        "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/bt_" + key,
        "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法使用 Boss 挑战令。", "red")),
        "execute if score @s dl_awakened matches 1 if score @s dl_power matches .." + str(b["req"] - 1) + " run function douluo:gameplay/items/refund/bt_" + key,
        "execute if score @s dl_awakened matches 1 if score @s dl_power matches .." + str(b["req"] - 1) + " run " + tell("@s", jtext(f"挑战「{b['name']}」需要魂力达到 {b['req']} 级。", "red")),
    ]
    cond_ok = "if score @s dl_awakened matches 1 if score @s dl_power matches " + str(b["req"]) + ".."
    if b.get("require_tag"):
        use.append("execute " + cond_ok + " unless entity @s[tag=" + b["require_tag"] + "] run function douluo:gameplay/items/refund/bt_" + key)
        use.append("execute " + cond_ok + " unless entity @s[tag=" + b["require_tag"] + "] run " + tell("@s", jtext("杀戮之王·唐晨只接受百胜者的挑战：请先在杀戮之都累计击杀 100 名对手。", "dark_red")))
        cond_ok += " if entity @s[tag=" + b["require_tag"] + "]"
    loc = [
        "execute unless entity @s[tag=dl_loc_ok] unless entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] run tag @s add dl_loc_try",
    ]
    # 清理 mark
    use += ["tag @s remove dl_loc_ok", "tag @s remove dl_loc_try"]
    if b.get("biomes"):
        for bm in b["biomes"]:
            use.append(f"execute unless entity @s[tag=dl_loc_ok] if biome ~ ~ ~ douluo:{bm} run tag @s add dl_loc_ok")
    if b.get("dimension"):
        ax, ay, az = b["altar"]
        use.append(f"execute unless entity @s[tag=dl_loc_ok] if dimension {b['dimension']} at @s positioned {ax} {ay} {az} if entity @s[distance=..80] run tag @s add dl_loc_ok")
    use += [
        "execute " + cond_ok + " if entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] run function douluo:gameplay/items/refund/bt_" + key,
        "execute " + cond_ok + " if entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] run " + tell("@s", jtext(f"『{b['name']}』已被召唤，正在战斗之中！", "yellow")),
        "execute " + cond_ok + " unless entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] unless entity @s[tag=dl_loc_ok] run function douluo:gameplay/items/refund/bt_" + key,
        "execute " + cond_ok + " unless entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] unless entity @s[tag=dl_loc_ok] run " + tell("@s", jtext(f"此处没有「{b['name']}」的气息。请前往：{b['where']} 再使用挑战令。", "red")),
        "execute " + cond_ok + " unless entity @e[type=!minecraft:player,tag=dl_boss_" + key + "] if entity @s[tag=dl_loc_ok] run function douluo:gameplay/boss/do_" + key,
        "tag @s remove dl_loc_ok",
    ]
    fn(f"boss/use_{key}", use)

    # 实际召唤（挑战令已作为投掷物消耗，不再额外清除背包物品）
    do = [
        f"title @s title " + qarg(jtext(f"『{b['name']}』", "red", True)),
        f"title @s subtitle " + qarg(jtext(b["title"], "gold")),
        "title @s times 8 45 15",
        f"tellraw @a " + qarg([jtext(f"【Boss 挑战】{b['name']} 降临 {b['where']}！附近 80 格内的玩家均可参与，击败后各自获得奖励。", "red")]),
    ]
    model_off = (10 if b["key"] in ("titan_ape", "azure_bull_python") else (6 if b["key"] == "deep_sea_whale" else 4))
    do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b))
    do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_boss_anchor\",\"dl_boss_anchor_{key}\"]}}")
    if b.get("model_cmd"):
        tags = ["dl_boss_model", "dl_boss_model_" + key]
        do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:item_display ~ ~{boss_display_dy(b)} ~ " + display_cmd(b["model_cmd"], b["scale"], tags))
    roar = {"titan_ape": "ape", "azure_bull_python": "dragon", "deep_sea_whale": "whale", "ice_scorpion": "scorpion"}.get(key)
    if roar:
        do.append(f"playsound douluo:boss_roar_{roar} master @a ~ ~ ~ 1.0 1.0")
    else:
        do.append("playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8")
    fn(f"boss/do_{key}", do)

    # 能力（每秒）
    ab = [
        f"tag @e[type=minecraft:marker,tag=dl_boss_anchor_{key},tag=!dl_boss_armed_{key},distance=..12,limit=1] add dl_boss_armed_{key}",
        "playsound douluo:boss_roar_" + {"titan_ape": "ape", "azure_bull_python": "dragon", "deep_sea_whale": "whale", "ice_scorpion": "scorpion"}.get(key, "ape") + " master @a ~ ~ ~ 0.35 1.2",
    ]
    if key == "titan_ape":
        ab += [
            "particle minecraft:explosion_emitter ~ ~ ~ 0.5 0.3 0.5 0 1",
            "particle minecraft:block minecraft:stone ~ ~0.2 ~ 6.0 0.1 6.0 0.15 60",
            boss_dmg(key, 13, 4, "magic"),
            "execute as @a[distance=..15] at @s run damage @s 5 minecraft:mob_attack by @e[tag=dl_boss_titan_ape,limit=1]",
            "effect give @a[distance=..13] minecraft:slowness 3 1 true",
        ]
    elif key == "azure_bull_python":
        ab += [
            "particle minecraft:electric_spark ~ ~0.5 ~ 6.0 0.5 6.0 0.2 80",
            boss_dmg(key, 14, 5, "lightning_bolt"),
            "particle minecraft:end_rod ~ ~1 ~ 5.0 0.3 5.0 0.05 50",
        ]
    elif key == "ice_scorpion":
        ab += [
            "particle minecraft:snowflake ~ ~ ~ 3.0 0.4 3.0 0.1 40",
            boss_dmg(key, 6, 5, "freeze"),
            "effect give @a[distance=..8] minecraft:slowness 3 2 true",
        ]
    elif key == "deep_sea_whale":
        ab += [
            "particle minecraft:bubble ~ ~1 ~ 4.0 0.5 4.0 0.1 60",
            "particle minecraft:nautilus ~ ~1 ~ 3.0 0.5 3.0 0.05 20",
            boss_dmg(key, 9, 6, "drown"),
            "effect give @a[distance=..9] minecraft:darkness 3 0 true",
        ]
    elif key == "hu_lie_na":
        ab += [
            "particle minecraft:witch ~ ~1 ~ 1.0 0.6 1.0 0.1 20",
            boss_dmg(key, 10, 3, "magic"),
            "effect give @a[distance=..10] minecraft:nausea 3 0 true",
        ]
    elif key == "xie_yue":
        ab += [
            "particle minecraft:crit ~ ~1 ~ 1.0 0.5 1.0 0.1 20",
            "effect give @s minecraft:speed 3 1 true",
            boss_dmg(key, 4, 4, "magic"),
        ]
    elif key == "yan":
        ab += [
            "particle minecraft:flame ~ ~1 ~ 1.0 0.6 1.0 0.05 30",
            boss_dmg(key, 7, 4, "in_fire"),
            "effect give @a[distance=..7] minecraft:fire_resistance 1 0 true",
        ]
    elif key == "gu_rong":
        ab += [
            "particle minecraft:soul ~ ~1 ~ 1.2 0.6 1.2 0.05 25",
            boss_dmg(key, 12, 4, "magic"),
            "effect give @a[distance=..12] minecraft:slowness 3 0 true",
        ]
    elif key == "tang_hao":
        ab += [
            "particle minecraft:explosion_emitter ~ ~1 ~ 0.5 0.3 0.5 0 1",
            boss_dmg(key, 7, 7, "player_attack"),
            "effect give @a[distance=..7] minecraft:slowness 3 1 true",
            "effect give @s minecraft:strength 3 0 true",
        ]
    elif key == "bo_sai_xi":
        ab += [
            "particle minecraft:nautilus ~ ~1 ~ 2.0 0.8 2.0 0.1 40",
            "particle minecraft:end_rod ~ ~1 ~ 2.0 1.0 2.0 0.1 30",
            boss_dmg(key, 9, 6, "magic"),
            "effect give @a[distance=..9] minecraft:slowness 3 1 true",
        ]
    elif key == "tang_chen":
        ab += [
            "particle minecraft:large_smoke ~ ~1 ~ 1.5 0.8 1.5 0.1 30",
            "particle minecraft:soul_fire_flame ~ ~1 ~ 1.5 0.8 1.5 0.1 30",
            boss_dmg(key, 6, 8, "player_attack"),
            "effect give @a[distance=..8] minecraft:wither 4 1 true",
            "effect give @s minecraft:strength 3 1 true",
        ]
    elif key == "tang_san":
        ab += [
            "particle minecraft:item_slime ~ ~1 ~ 2.2 0.8 2.2 0.08 30",
            "particle minecraft:electric_spark ~ ~1 ~ 1.8 0.8 1.8 0.1 20",
            boss_dmg(key, 7, 5, "magic"),
            "effect give @a[distance=..7] minecraft:poison 3 0 true",
            "effect give @s minecraft:regeneration 3 0 true",
        ]
    elif key == "bi_dong":
        ab += [
            "particle minecraft:soul_fire_flame ~ ~1 ~ 2.6 0.8 2.6 0.08 36",
            "particle minecraft:item_slime ~ ~1 ~ 2.0 0.8 2.0 0.06 28",
            "particle minecraft:crit ~ ~1 ~ 1.4 0.6 1.4 0.1 24",
            boss_dmg(key, 8, 7, "magic"),
            "effect give @a[distance=..8] minecraft:poison 4 1 true",
            "effect give @a[distance=..8] minecraft:slowness 3 1 true",
            "effect give @s minecraft:absorption 4 1 true",
        ]
    fn(f"boss/ability_{key}", ab)

    # 击败奖励（对 80 格内每名玩家执行）
    reward = [
        f"advancement grant @s only douluo:gameplay/boss/{key}",
        give_item("@s", "coin_gold", b["gold"]),
        give_item("@s", "ring_crystal", b["crystal"]),
        give_item("@s", "bone_shard", b["shard"]),
    ]
    if b["ring"]:
        # v29：Boss 魂环带「个体年份 + 来源兽种」（与 RingMeta.SP_CN 序号 17..29 一致），
        # 泰坦巨猿 / 天青牛蟒等十万年 Boss 掉红色十万年魂环（此前被回退成万年黑环的 bug 一并修复）
        _sp, _spn, _yr = BOSS_RING_META.get(b["key"], (0, "", 0))
        reward.append(ring_give("@s", b["ring"], _sp, _yr, _spn))
    reward += [
        "playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60",
        tell("@s", [jtext(f"◈ 讨伐成功：『{b['name']}』！获得 ", "gold", True),
                    jtext(f"{b['gold']} 金魂币、{b['crystal']} 魂环结晶、{b['shard']} 魂骨碎片", "aqua"),
                    jtext(("、一枚魂环" if b["ring"] else ""), "light_purple"), jtext("。", "gray")]),
        "title @s title " + qarg(jtext("讨 伐 成 功", "gold", True)),
        "title @s subtitle " + qarg(jtext(b["name"], "red")),
        "title @s times 8 45 15",
    ]
    if key == "tang_san":
        reward += [
            "tag @s add dl_xuantian",
            "scoreboard players set @s dl_xtg 1",
            tell("@s", jtext("◈ 玄天功 · 已习得：此后每次修炼修为 +5，冷却缩短至 2 秒（永久生效）。", "light_purple", True)),
            "playsound douluo:true_body master @s ~ ~ ~ 1.0 1.35",
            "particle minecraft:electric_spark ~ ~1 ~ 1.2 1.2 1.2 0.2 40",
        ]
    fn(f"boss/reward_{key}", reward)
    fn(f"boss/victory_{key}", [
        f"execute at @e[type=minecraft:marker,tag=dl_boss_anchor_{key},limit=1] as @a[distance=..80] run function douluo:gameplay/boss/reward_{key}",
        # v13：若在 Boss 战场维度击杀，则发放奖励后把参战者送回对应 NPC 处并释放战场
        f"execute as @e[type=minecraft:marker,tag=dl_boss_anchor_{key},limit=1] at @s if dimension douluo:boss_arena run function douluo:gameplay/boss/arena_leave_{key}",
        "kill @e[type=minecraft:marker,tag=dl_boss_anchor_" + key + "]",
        "kill @e[type=minecraft:item_display,tag=dl_boss_model_" + key + "]",
        "kill @e[type=!minecraft:player,tag=dl_boss_" + key + "]",
        "kill @e[type=!minecraft:player,tag=dl_add_" + key + "]",
    ])

# ==================================================================== v13：常驻剧情 NPC + 独立 Boss 挑战维度
STORY_NPCS = [
    dict(key="bi_dong", name="比比东", title="武魂殿教皇·死亡蛛皇", dim="minecraft:overworld", pos=(3584, 101, 893), cmd=7001, scale=0.98,
         boss="bi_dong", quote="“教皇殿不是善地。你既敢站在这里，想必已做好面对死亡蛛皇的准备。”"),
    dict(key="tang_san", name="唐三", title="史莱克学院·蓝银皇", dim="minecraft:overworld", pos=(-487, 68, 664), cmd=7002, scale=0.95,
         boss="tang_san", quote="“想学玄天功？先胜过我手中的蓝银皇与昊天锤再说。”"),
    dict(key="xiao_wu", name="小舞", title="史莱克七怪·柔骨兔", dim="minecraft:overworld", pos=(-490, 68, 665), cmd=7003, scale=0.93,
         quote="“哥，你回来啦！要好好修炼，可别偷懒哦。”"),
    dict(key="dai_mubai", name="戴沐白", title="史莱克七怪·邪眸白虎", dim="minecraft:overworld", pos=(-483, 68, 661), cmd=7004, scale=0.98,
         quote="“史莱克七怪，戴沐白。想变强，就先学会在战斗中站稳。”"),
    dict(key="zhu_zhuqing", name="朱竹清", title="史莱克七怪·幽冥灵猫", dim="minecraft:overworld", pos=(-485, 68, 658), cmd=7005, scale=0.93,
         quote="“速度，才是敏攻系魂师的生命。”"),
    dict(key="ning_rongrong", name="宁荣荣", title="史莱克七怪·七宝琉璃塔", dim="minecraft:overworld", pos=(-494, 68, 664), cmd=7006, scale=0.93,
         quote="“有我的七宝琉璃塔增幅，你们只管往前冲！”"),
    dict(key="oscar", name="奥斯卡", title="史莱克七怪·食物系魂师", dim="minecraft:overworld", pos=(-496, 68, 661), cmd=7007, scale=0.95,
         quote="“香肠来咯——恢复大香肠，解毒大香肠，要哪一根？”"),
    dict(key="ma_hongjun", name="马红俊", title="史莱克七怪·邪火凤凰", dim="minecraft:overworld", pos=(-492, 68, 657), cmd=7008, scale=0.98,
         quote="“胖子的邪火凤凰，可不是烤火那么简单！”"),
    dict(key="yu_xiaogang", name="玉小刚", title="大师·史莱克学院理论指导", dim="minecraft:overworld", pos=(-487, 68, 657), cmd=7009, scale=0.95,
         quote="“记住：每十级必须吸收一枚魂环才能突破上限，根基不稳，走不远。”"),
    dict(key="tang_hao", name="唐昊", title="昊天斗罗", dim="minecraft:overworld", pos=(2934, 82, -1896), cmd=7010, scale=1.02,
         boss="tang_hao", quote="“昊天锤，只认强者。想要我的认可，就拿出真本事。”"),
    dict(key="bo_sai_xi", name="波塞西", title="海神岛大祭司", dim="minecraft:overworld", pos=(-3850, 118, 232), cmd=7011, scale=1.0,
         boss="bo_sai_xi", quote="“海神岛的试炼，不是谁都能承受的。”"),
    dict(key="hu_lie_na", name="胡列娜", title="武魂殿黄金一代·妖狐", dim="minecraft:overworld", pos=(3578, 72, 1041), cmd=7012, scale=0.93,
         boss="hu_lie_na", quote="“嘻嘻，想和姐姐过招？先跟上我的魅惑再说。”"),
    dict(key="xie_yue", name="邪月", title="武魂殿黄金一代·月刃", dim="minecraft:overworld", pos=(3590, 72, 1041), cmd=7013, scale=0.96,
         boss="xie_yue", quote="“月刃之下，没有侥幸。”"),
    dict(key="yan", name="焱", title="武魂殿黄金一代·火焰领主", dim="minecraft:overworld", pos=(3584, 72, 1035), cmd=7014, scale=0.98,
         boss="yan", quote="“火焰领主，会把一切烧成灰烬！”"),
    dict(key="qian_renxue", name="千仞雪", title="天斗皇室·六翼天使", dim="minecraft:overworld", pos=(1332, 76, -1788), cmd=7015, scale=0.95,
         quote="“六翼天使的荣光，不属于心怀怯懦之人。”"),
    dict(key="du_gu_bo", name="独孤博", title="毒斗罗·碧磷蛇皇", dim="minecraft:overworld", pos=(-526, 70, -1685), cmd=7016, scale=0.98,
         quote="“哼，老夫的毒，可不会提前打招呼。”"),
    dict(key="chen_xin", name="尘心", title="七杀剑斗罗", dim="minecraft:overworld", pos=(601, 84, -1698), cmd=7017, scale=0.98,
         quote="“剑，是心的延伸。七杀剑意，一剑破万法。”"),
    dict(key="gu_rong", name="古榕", title="骨斗罗·七宝琉璃宗守护者", dim="minecraft:overworld", pos=(595, 84, -1698), cmd=7018, scale=0.98,
         boss="gu_rong", quote="“骨斗罗古榕，愿为宗门一试来者斤两。”"),
    dict(key="tang_chen", name="唐晨", title="杀戮之王·修罗斗罗", dim="douluo:slaughter_city", pos=(44, 18, -1244), cmd=7019, scale=1.0,
         boss="tang_chen", quote="“百胜者，才有资格站在修罗王座之前。”"),
    dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", dim="minecraft:overworld", pos=(1984, 75, 422), cmd=4001, scale=17.5,
         boss="titan_ape", quote="“（低沉的咆哮震得湖面泛起涟漪）”）"),
    dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", dim="minecraft:overworld", pos=(1984, 74, 442), cmd=4002, scale=17.5,
         boss="azure_bull_python", quote="“（巨大的蟒首缓缓抬起，雷光在鳞片间游走）”）"),
    dict(key="ice_scorpion", name="冰碧帝皇蝎", title="极北冰原的冰帝", dim="minecraft:overworld", pos=(2196, 92, -3196), cmd=7022, scale=1.5,
         boss="ice_scorpion", quote="“极北的冰雪，会记住每一个闯入者。”"),
    dict(key="deep_sea_whale", name="深海魔鲸王", title="无尽深海之主", dim="minecraft:overworld", pos=(-2664, 66, -354), cmd=7023, scale=1.8,
         boss="deep_sea_whale", quote="“（海面下传来悠远而压抑的低鸣）”）"),
    # 杀戮之都常驻 NPC：入口引路人、地狱杀戮场司仪、黑市老板
    dict(key="shalu_guide", name="血衣", title="杀戮之都·入口引路人", dim="douluo:slaughter_city", pos=(0, 40, 334), cmd=7024, scale=0.95,
         quote="“新来的？记住三件事：别信任何人、看紧血门、想活命就去地狱杀戮场。”"),
    dict(key="shalu_emcee", name="司仪", title="地狱杀戮场·主持", dim="douluo:slaughter_city", pos=(0, 40, 36), cmd=7025, scale=0.95,
         quote="“欢迎来到地狱杀戮场！签下生死状，对手随你挑——初、中、高级任选。”"),
    dict(key="shalu_broker", name="黑市老板", title="杀戮之都·黑市商人", dim="douluo:slaughter_city", pos=(-250, 40, 257), cmd=7026, scale=0.95,
         quote="“嘿嘿，只要金魂币够，疗伤药、解毒剂、挑战令，我这儿都有。”"),
]
STORY_BY_KEY = {n["key"]: n for n in STORY_NPCS}
STORY_TRIG = {n["key"]: 51 + i for i, n in enumerate(STORY_NPCS)}
BOSS_TRIG = {b["key"]: 80 + i for i, b in enumerate(BOSSES)}

# 让每位 Boss 的独立战场传送回对应 NPC 身边
for b in BOSSES:
    ent = STORY_BY_KEY.get(b["key"])
    if ent:
        b["return_dim"] = ent["dim"]
        b["return_pos"] = ent["pos"]
# 比比东返回时站在教皇殿内她身前 3 格，避免与 NPC 模型重叠
BOSS_BY_KEY["bi_dong"]["return_pos"] = (3584, 101, 896)
BOSS_BY_KEY["bi_dong"]["return_yaw"] = 180
# 中心湖巨兽体型放大后，Boss 战胜利返回站在巨兽前方空地，避免直接落进模型内部
BOSS_BY_KEY["titan_ape"]["return_pos"] = (1966, 71, 422)
BOSS_BY_KEY["titan_ape"]["return_yaw"] = -65
BOSS_BY_KEY["azure_bull_python"]["return_pos"] = (1966, 71, 422)
BOSS_BY_KEY["azure_bull_python"]["return_yaw"] = -65

# Boss 战场维度（超平坦、宽阔、禁止破坏方块）
ARENA_Y = 26
write("data/douluo/dimension/boss_arena.json", js({
    "type": "minecraft:overworld",
    "generator": {"type": "minecraft:flat", "settings": {
        "biome": "douluo:boss_arena_plain",
        "lakes": False,
        "features": False,
        "layers": [
            {"block": "minecraft:bedrock", "height": 1},
            {"block": "minecraft:deepslate", "height": 4},
            {"block": "minecraft:stone", "height": 76},
            {"block": "minecraft:smooth_stone", "height": 9},
        ],
        "structure_overrides": [],
    }},
}) + "\n")
empty_spawners = {k: [] for k in ("ambient", "axolotls", "creature", "misc", "monster", "underground_water_creature", "water_ambient", "water_creature")}
write("data/douluo/worldgen/biome/boss_arena_plain.json", js({
    "temperature": 0.8, "downfall": 0.0, "has_precipitation": False,
    "effects": {"sky_color": 11723263, "fog_color": 14613247, "water_color": 4159204, "water_fog_color": 329011,
                "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "block_search_extent": 8, "offset": 2.0}},
    "spawners": empty_spawners,
    "spawn_costs": {},
    "carvers": {"air": []},
    "features": [[] for _ in range(11)],
}) + "\n")

ARENA_SPAWN = (0.5, ARENA_Y, 14.5)

# 竞技场 Boss 刷新点：boss/spawn_<key>（唯一生成入口，供 do_/arena 共用；坐标由调用方 positioned 决定）
for b in BOSSES:
    key = b["key"]
    sp = [
        f"summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b),
        f"summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_boss_anchor\",\"dl_boss_anchor_{key}\"]}}",
    ]
    if b.get("model_cmd"):
        sp.append(f"summon minecraft:item_display ~ ~{boss_display_dy(b)} ~ " + display_cmd(b["model_cmd"], b["scale"], ["dl_boss_model", "dl_boss_model_" + key]))
    fn(f"boss/spawn_{key}", sp)

for bi, b in enumerate(BOSSES):
    key = b["key"]
    ret_dim = b.get("return_dim", "minecraft:overworld")
    rx, ry, rz = b.get("return_pos", (0, 70, 0))
    enter = [
        # 先彻底清场（含旧 anchor/模型/残留物品、上一位玩家的 dl_in_arena），再传送；生成延后到下一阶段，避免跨维度当 tick 实体未加载导致误判胜利
        "function douluo:gameplay/boss/arena_reset",
        "scoreboard players set #arena dl_arena_busy 1",
        "scoreboard players set #arena dl_arena_stage 1",
        "scoreboard players set #arena dl_arena_timer 20",
        "scoreboard players set #arena dl_arena_retry 0",
        f"scoreboard players set #arena dl_arena_boss {bi + 1}",
        "tag @a[distance=..16] add dl_in_arena",
        f"execute in douluo:boss_arena as @a[tag=dl_in_arena] run tp @s 0.5 {ARENA_Y} 0.5 0 0",
        "execute in douluo:boss_arena positioned 0.5 " + str(ARENA_Y) + " 0.5 run playsound douluo:true_body master @a[tag=dl_in_arena] ~ ~ ~ 1.0 0.9",
        "title @a[tag=dl_in_arena] title " + qarg(jtext(f"『{b['name']}』", "red", True)),
        "title @a[tag=dl_in_arena] subtitle " + qarg(jtext("Boss 战场 · 禁止破坏方块 · 击败即可返回", "gold")),
        "title @a[tag=dl_in_arena] times 8 50 16",
        "tellraw @a[tag=dl_in_arena] " + qarg([jtext("【Boss 战场】已进入独立挑战维度，", "gold"), jtext("在这里无法破坏或放置任何方块", "red", True), jtext("；附近 16 格内的队友一同参战。", "gold")]),
        "tag @a remove dl_arena_ready",
    ]
    fn(f"boss/arena_enter_{key}", enter)

    leave = [
        "scoreboard players set #arena dl_arena_busy 0",
        "scoreboard players set #arena dl_arena_stage 0",
        "scoreboard players set #arena dl_arena_timer 0",
        "scoreboard players set #arena dl_arena_boss 0",
        f"execute in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0",
        "title @a[tag=dl_in_arena] title " + qarg(jtext("挑 战 胜 利", "gold", True)),
        f"title @a[tag=dl_in_arena] subtitle " + qarg(jtext("已返回「" + b["name"] + "」所在处", "gray")),
        "title @a[tag=dl_in_arena] times 8 45 15",
        f"tellraw @a[tag=dl_in_arena] " + qarg(jtext(f"已从 Boss 战场返回「{b['where']}」。", "aqua")),
        "tag @a remove dl_in_arena",
    ]
    fn(f"boss/arena_leave_{key}", leave)

    req = b["req"]
    cond = f"if score @s dl_awakened matches 1 if score @s dl_power matches {req}.."
    if b.get("require_tag"):
        cond += f" if entity @s[tag={b['require_tag']}]"
    try_lines = [
        "tag @s remove dl_arena_ok",
        f"execute {cond} unless score #arena dl_arena_busy matches 1 run tag @s add dl_arena_ok",
        "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法发起 Boss 挑战。", "red")),
        f"execute if score @s dl_awakened matches 1 if score @s dl_power matches ..{req - 1} run " + tell("@s", jtext(f"挑战『{b['name']}』需要魂力达到 {req} 级，先提升修为并吸收魂环吧。", "red")),
    ]
    if b.get("require_tag"):
        try_lines.append("execute if score @s dl_awakened matches 1 unless entity @s[tag=" + b["require_tag"] + "] run " + tell("@s", jtext("唐晨只接受杀戮之都百胜者的挑战：请先在地狱杀戮场累计 100 场胜利。", "dark_red")))
    try_lines += [
        "execute if score #arena dl_arena_busy matches 1 if score @s dl_awakened matches 1 if score @s dl_power matches " + str(req) + ".. run " + tell("@s", jtext("另一场 Boss 挑战正在进行，请稍候片刻再发起。", "yellow")),
        f"execute if entity @s[tag=dl_arena_ok] run function douluo:gameplay/boss/arena_enter_{key}",
        "tag @s remove dl_arena_ok",
    ]
    fn(f"boss/arena_try_{key}", try_lines)

fn("boss/arena_reset", [
    "execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_boss_model]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:marker,tag=dl_boss_anchor]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item]",
    "tag @a remove dl_in_arena",
    "scoreboard players set #arena dl_arena_busy 0",
    "scoreboard players set #arena dl_arena_stage 0",
    "scoreboard players set #arena dl_arena_timer 0",
    "scoreboard players set #arena dl_arena_retry 0",
    "scoreboard players set #arena dl_arena_boss 0",
])
fn("boss/arena_left_player", [
    "tag @s remove dl_in_arena",
    tell("@s", jtext("你已离开 Boss 战场（视为中途退出），战场会在无人时自动清理。", "yellow")),
])

# 由 #arena dl_arena_boss 分发到当前挑战 Boss 的生成函数（执行位置固定为 ARENA_SPAWN）
fn("boss/arena_spawn_dispatch", [
    f"execute if score #arena dl_arena_boss matches {bi + 1} run function douluo:gameplay/boss/spawn_{b['key']}" for bi, b in enumerate(BOSSES)
])
# 给当前战场 anchor 立即打上“已开战”标签（仅在确认 Boss 实体存在后调用）
arm = []
for bi, b in enumerate(BOSSES):
    arm.append(f"execute if score #arena dl_arena_boss matches {bi + 1} in douluo:boss_arena run tag @e[type=minecraft:marker,tag=dl_boss_anchor_{b['key']},tag=!dl_boss_armed_{b['key']}] add dl_boss_armed_{b['key']}")
fn("boss/arena_arm_dispatch", arm)

fn("boss/arena_spawn_attempt", [
    "execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_boss_model]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:marker,tag=dl_boss_anchor]",
    f"execute in douluo:boss_arena positioned {ARENA_SPAWN[0]} {ARENA_SPAWN[1]} {ARENA_SPAWN[2]} run function douluo:gameplay/boss/arena_spawn_dispatch",
    "scoreboard players set #arena dl_arena_stage 2",
    "scoreboard players set #arena dl_arena_timer 70",
])

fn("boss/arena_retry", [
    "scoreboard players add #arena dl_arena_retry 1",
    "execute if score #arena dl_arena_retry matches 8.. run function douluo:gameplay/boss/arena_abort",
    "execute if score #arena dl_arena_retry matches ..7 run function douluo:gameplay/boss/arena_spawn_attempt",
])

fn("boss/arena_grace_done", [
    "execute in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_arm_dispatch",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run scoreboard players set #arena dl_arena_stage 3",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] title " + qarg(jtext("战 斗 开 始", "red", True)),
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] subtitle " + qarg(jtext("击败 Boss 即可获胜", "gold")),
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] times 5 30 10",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run playsound douluo:boss_roar_ape master @a[tag=dl_in_arena] ~ ~ ~ 0.9 1.0",
])

# 尝试 3 次仍无法让 Boss 稳定存活：中止挑战并送回原处，绝不发奖
abort = [
    "tellraw @a[tag=dl_in_arena] " + qarg(jtext("Boss 未能稳定降临，本次挑战已取消（不发放奖励，不计入胜负）。请重新发起挑战。", "red")),
]
for bi, b in enumerate(BOSSES):
    ret_dim = b.get("return_dim", "minecraft:overworld")
    rx, ry, rz = b.get("return_pos", (0, 70, 0))
    abort.append(f"execute if score #arena dl_arena_boss matches {bi + 1} in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0")
abort += [
    "tag @a remove dl_in_arena",
    "function douluo:gameplay/boss/arena_reset",
]
fn("boss/arena_abort", abort)

fn("boss/arena_tick", [
    "execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0",
    # v16 巨兽 Boss 追击：岩浆怪载体 NoAI，由命令驱动转向玩家并缓慢逼近（13 格内停止，交给 ability 撕咬），模型随载体朝向
    "execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s facing entity @p[tag=dl_in_arena] eyes run tp @s ~ ~ ~ ~ 0",
    "execute in douluo:boss_arena as @e[type=minecraft:magma_cube,tag=dl_boss] at @s unless entity @a[tag=dl_in_arena,distance=..13] if entity @a[tag=dl_in_arena,distance=..48] run tp @s ^ ^ ^0.10",
    "execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset",
    # 阶段 1：进入维度后等待 1 秒，让区块与玩家实体完全加载
    "execute if score #arena dl_arena_stage matches 1 run scoreboard players remove #arena dl_arena_timer 1",
    "execute if score #arena dl_arena_stage matches 1 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_spawn_attempt",
    # 阶段 2：生成校验保护期（70 tick）；第 40 tick 若未发现 Boss 立即重试；保护期结束确认 Boss 存活才进入战斗阶段
    "execute if score #arena dl_arena_stage matches 2 run scoreboard players remove #arena dl_arena_timer 1",
    "execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches 30 in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry",
    "execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_grace_done",
    # 阶段 3：正式战斗中持续补打“已开战”标签；anchor 丢失才终止（Boss 死亡由 check_victory 发奖）
    "execute if score #arena dl_arena_stage matches 3 run function douluo:gameplay/boss/arena_arm_dispatch",
    "execute if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset",
])

fn("boss/arena_leave_stray", [
    "execute in minecraft:overworld run tp @s 1150 88 -2981 180 0",
    tell("@s", jtext("你已从 Boss 战场被传送回主世界（未在有效挑战中）。", "yellow")),
])
fn("boss/arena_watch", [
    "execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset",
    "execute if score #arena dl_arena_busy matches 1 if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] unless entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset",
    "execute as @a at @s if dimension douluo:boss_arena unless entity @s[tag=dl_in_arena] run function douluo:gameplay/boss/arena_leave_stray",
])

# 通用分发：能力/模型跟随/胜利检测（只有 Boss 实际存活并激活过，anchor 才带 dl_boss_armed_<key>；胜利必须有此门槛）
fn("boss/ability_tick", [
    f"execute if entity @s[tag=dl_boss_{b['key']}] run function douluo:gameplay/boss/ability_{b['key']}" for b in BOSSES
])
fn("boss/check_victory", [
    f"execute if entity @e[type=minecraft:marker,tag=dl_boss_anchor_{b['key']},tag=dl_boss_armed_{b['key']}] unless entity @e[type=!minecraft:player,tag=dl_boss_{b['key']}] run function douluo:gameplay/boss/victory_{b['key']}" for b in BOSSES
])
fn("items/rc_boss_token", [
    KILL_NEAR,
] + [f"execute if score #cmd dl_tmp matches {b['cmd']} run function douluo:gameplay/boss/use_{b['key']}" for b in BOSSES])

# 模型跟随追加到 models_tick（v15：主世界 / 杀戮之都 / Boss 战场三个维度都跟随，模型旋转）
mt_lines = []
for b in BOSSES:
    if b.get("model_cmd"):
        for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
            mt_lines.append(
                f"execute in {dim} as @e[type=!minecraft:player,tag=dl_boss_{b['key']},limit=1] at @s run tp @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] ~ ~{boss_display_dy(b)} ~ ~ ~")
if mt_lines:
    append_fn("models_tick", mt_lines)

# Boss 进度（手动 grant，仅用于任务书图鉴）
for b in BOSSES:
    write(f"data/douluo/advancements/gameplay/boss/{b['key']}.json", js({"criteria": {"granted": {"trigger": "minecraft:impossible"}}}) + "\n")

# Boss 掉落表
def stack_json(cmd, name, color, lore, count=1, count_max=None):
    disp = {"Name": js(jtext(name, color)), "Lore": [js(jtext(x, "gray")) for x in lore]}
    tag = {"CustomModelData": cmd, "display": disp}
    funcs = [{"function": "minecraft:set_nbt", "tag": "{" + "CustomModelData:" + str(cmd) + ",display:{Name:'" + js(jtext(name, color)) + "',Lore:[" + ",".join("'" + js(jtext(x, "gray")) + "'" for x in lore) + "]}}"}]
    if count_max is None:
        if count != 1:
            funcs.append({"function": "minecraft:set_count", "count": count})
    else:
        funcs.append({"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": count, "max": count_max}})
    return {"type": "minecraft:item", "name": "minecraft:snowball", "functions": funcs}


for b in BOSSES:
    pools = [
        {"rolls": 1.0, "entries": [stack_json(2201, "金魂币", "gold", ["斗罗大陆通用货币", "可在悬赏与商队处使用"], 1, 1)]},
        {"rolls": 1.0, "entries": [stack_json(2217, "魂环结晶", "aqua", ["魂环凝聚而成的珍贵材料"], max(1, b["crystal"] - 1), b["crystal"] + 2)]},
        {"rolls": 1.0, "entries": [stack_json(2218, "魂骨碎片", "gold", ["五枚可锻造魂骨：右键融合为魂骨"], max(1, b["shard"] - 1), b["shard"] + 1)]},
    ]
    # 金魂币基数用多次 gold 掉落简单实现：直接给固定数量段（set_count 为 uniform 不适用于自定义名？可以，但保留 1.. 用多条目）
    gold_entry = stack_json(2201, "金魂币", "gold", ["斗罗大陆通用货币", "可在悬赏与商队处使用"], b["gold"], b["gold"])
    pools[0] = {"rolls": 1.0, "entries": [gold_entry]}
    if b["ring"]:
        tier, cname, color, cmd = RING_TIERS[b["ring"] - 1]
        rcol = {1: "white", 2: "yellow", 3: "light_purple", 4: "dark_purple", 5: "red"}[b["ring"]]
        pools.append({"rolls": 1.0, "entries": [stack_json(int(cmd), f"{cname}魂环", rcol, ["右键吸收 · 自动占据下一魂环位", "需魂力达到：下一环位 × 10"], 1)]})
    pools.append({"rolls": 1.0, "conditions": [{"condition": "minecraft:random_chance", "chance": 0.5}],
                  "entries": [stack_json(2214, "魂力药剂", "aqua", ["右键饮下：获得 10 点修为（受魂环等级上限限制）"], 1)]})
    write(f"data/douluo/loot_tables/entities/boss_{b['key']}.json", js({"type": "minecraft:entity", "pools": pools}) + "\n")

# ------------------------------------------------------------------ 区域势力 NPC 与商店
def stack_nbt(key, count=1):
    item_id, cmd, name, color, lore, _m = COMMON_ITEMS[key]
    return ("{id:\"minecraft:snowball\",Count:" + str(count) + "b,tag:{CustomModelData:" + str(cmd) +
            ",display:{Name:'" + js(jtext(name, color)) + "',Lore:[" + ",".join("'" + js(jtext(x, "gray")) + "'" for x in lore) + "]}}}")

EXTRA_STACKS = {
    "bounty_order": lambda c=1: ("{id:\"minecraft:snowball\",Count:" + str(c) + "b,tag:{CustomModelData:2221,display:{Name:'" + js(jtext("悬赏令", "gold")) + "',Lore:['" + js(jtext("右键接取悬赏：讨伐指定数量的敌人", "gray")) + "','" + js(jtext("完成后自动发放魂币与魂环结晶", "gray")) + "']}}}"),
    "soul_bone": lambda c=1: ("{id:\"minecraft:snowball\",Count:" + str(c) + "b,tag:{CustomModelData:2222,display:{Name:'" + js(jtext("魂骨", "aqua")) + "',Lore:['" + js(jtext("右键融入体内：永久获得抗性与力量", "gray")) + "','" + js(jtext("由五枚魂骨碎片在铁匠熔炉中锻造而成", "gray")) + "']}}}"),
}
for b in BOSSES:
    def make_boss_stack(bb):
        return lambda c=1: ("{id:\"minecraft:snowball\",Count:" + str(c) + "b,tag:{CustomModelData:" + str(bb["cmd"]) +
                            ",display:{Name:'" + js(jtext(bb["name"] + "挑战令", "red" if bb["key"] == "tang_chen" else "gold")) +
                            "',Lore:['" + js(jtext("挑战地点：" + bb["where"], "gray")) + "','" + js(jtext("推荐魂力：" + str(bb["req"]) + " 级", "gray")) + "','" + js(jtext("右键使用：在该地点召唤 Boss 开战", "gray")) + "']}}}")
    EXTRA_STACKS["bt_" + b["key"]] = make_boss_stack(b)


def sell_stack(key, count=1):
    if key in COMMON_ITEMS:
        return stack_nbt(key, count)
    return EXTRA_STACKS[key](count)


def trade_recipe(sell_key, sell_count, gold_price):
    buy = stack_nbt("coin_gold", gold_price)
    sell = sell_stack(sell_key, sell_count)
    return "{buy:" + buy + ",sell:" + sell + ",maxUses:9999999,xp:0,rewardExp:0b}"


NPCS = [
    dict(id="shenghun_guide", name="圣魂村·武魂觉醒使者", dim="minecraft:overworld", pos=(-1822, 66, 542), prof="librarian",
         trades=[("awaken_stone", 1, 5), ("bounty_order", 1, 2), ("heal_potion", 2, 2)]),
    dict(id="notting_dean", name="诺丁城·学院导师", dim="minecraft:overworld", pos=(-2088, 68, 256), prof="cartographer",
         trades=[("hunt_token", 1, 3), ("heal_potion", 2, 2), ("badge", 1, 4)]),
    dict(id="soto_shrek", name="索托城·史莱克招生官", dim="minecraft:overworld", pos=(-484, 70, 380), prof="weaponsmith",
         trades=[("hunt_token", 2, 5), ("power_potion", 1, 5), ("bounty_order", 1, 2)]),
    dict(id="xingdou_hunter", name="星斗小镇·猎魂人", dim="minecraft:overworld", pos=(712, 67, -56), prof="fletcher",
         trades=[("bt_titan_ape", 1, 20), ("bt_azure_bull_python", 1, 20), ("hunt_token", 2, 5), ("antidote", 2, 2)]),
    dict(id="tiandou_merchant", name="天斗城·皇家商会", dim="minecraft:overworld", pos=(1350, 72, -1684), prof="librarian",
         trades=[("storage_ring", 1, 15), ("tangmen_bolt", 8, 4), ("power_potion", 1, 5), ("bounty_order", 1, 2)]),
    dict(id="gengxin_smith", name="庚辛城·铁匠公会会长", dim="minecraft:overworld", pos=(784, 70, 2048), prof="armorer",
         trades=[("tangmen_bolt", 16, 6), ("bone_shard", 1, 20), ("power_potion", 1, 5), ("ring_crystal", 2, 12)]),
    dict(id="hanhai_captain", name="瀚海城·远洋船长", dim="minecraft:overworld", pos=(-2668, 66, -358), prof="fisherman",
         trades=[("bt_deep_sea_whale", 1, 60), ("heal_potion", 2, 2), ("antidote", 2, 2)]),
    dict(id="jibei_hunter", name="极北之地·冰原猎手", dim="minecraft:overworld", pos=(2200, 92, -3200), prof="armorer",
         trades=[("bt_ice_scorpion", 1, 50), ("power_potion", 1, 5), ("fairy_herb", 1, 60), ("heal_potion", 2, 2)]),
    dict(id="haishen_attendant", name="海神岛·海神殿侍者", dim="minecraft:overworld", pos=(-3850, 75, 153), prof="cleric",
         trades=[("bt_bo_sai_xi", 1, 100), ("fairy_herb", 1, 60), ("heal_potion", 2, 2)]),
    dict(id="wuhun_official", name="武魂城·武魂殿执事", dim="minecraft:overworld", pos=(3584, 72, 1041), prof="cleric",
         trades=[("bt_hu_lie_na", 1, 15), ("bt_xie_yue", 1, 15), ("bt_yan", 1, 15), ("power_potion", 1, 5), ("bounty_order", 1, 2)]),
    dict(id="qibao_steward", name="七宝琉璃宗·宗门管事", dim="minecraft:overworld", pos=(598, 84, -1702), prof="librarian",
         trades=[("bt_gu_rong", 1, 50), ("fairy_herb", 1, 60), ("power_potion", 1, 5)]),
    dict(id="haoshan_smith", name="昊山村·老铁匠", dim="minecraft:overworld", pos=(2930, 82, -1900), prof="weaponsmith",
         trades=[("bt_tang_hao", 1, 80), ("bone_shard", 1, 20), ("tangmen_bolt", 8, 4)]),
    dict(id="binghuo_herbalist", name="冰火两仪眼·采药人", dim="minecraft:overworld", pos=(-520, 70, -1686), prof="farmer",
         trades=[("fairy_herb", 1, 60), ("antidote", 2, 2), ("ring_crystal", 2, 12)]),
    dict(id="shrek_frand", name="史莱克学院·弗兰德院长", dim="minecraft:overworld", pos=(-491, 68, 661), prof="weaponsmith",
         trades=[("bt_tang_san", 1, 35), ("power_potion", 1, 5), ("heal_potion", 2, 2)]),
    dict(id="shalu_warden", name="杀戮之都·血门守望者", dim="douluo:slaughter_city", pos=(0, 40, 338), prof="cleric",
         trades=[("bt_tang_chen", 1, 150), ("heal_potion", 2, 2), ("bone_shard", 1, 20)]),
    # v13：黑市伙计（可交易），黑市老板（黑市入口 NPC）常驻黑市摊位门前 (-250,40,257)/(-252,40,257)
    dict(id="shalu_shop", name="杀戮之都·黑市伙计", dim="douluo:slaughter_city", pos=(-252, 40, 257), prof="cleric",
         trades=[("heal_potion", 3, 4), ("antidote", 3, 3), ("hunt_token", 2, 6), ("bone_shard", 1, 20)]),
]

spawn_lines = []
for n in NPCS:
    trades = ",".join(trade_recipe(k, c, p) for k, c, p in n["trades"])
    name_j = js(jtext(n["name"], "gold", True))
    nbt = ("{Tags:[\"dl_npc\",\"dl_npc_" + n["id"] + "\"],CustomName:'" + name_j + "',CustomNameVisible:1b,"
           "NoAI:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Health:20.0f,"
           "VillagerData:{type:\"minecraft:plains\",profession:\"minecraft:" + n["prof"] + "\",level:5},"
           "Offers:{Recipes:[" + trades + "]}}")
    x, y, z = n["pos"]
    spawn_lines.append(
        f"execute in {n['dim']} positioned {x} {y} {z} unless entity @e[type=minecraft:villager,tag=dl_npc_{n['id']},distance=..24] run summon minecraft:villager ~ ~ ~ " + nbt)
fn("setup/world_npcs", spawn_lines)

# NPC 位置也写入 help
fn("setup/npc_list", [tell("@s", jtext(f"{n['name']}：{n['pos'][0]}, {n['pos'][1]}, {n['pos'][2]}", "white")) for n in NPCS])
append_fn("help", [
    tell("@s", jtext("===== Boss · 悬赏 · 区域势力 =====", "gold", True)),
    tell("@s", jtext("⑧ Boss 挑战：在各地势力 NPC 处用金魂币购买「Boss 挑战令」，前往对应地点右键使用；Boss 可重复挑战，80 格内参与者各自获得奖励。", "white")),
    tell("@s", jtext("⑨ 悬赏：向 NPC 购买「悬赏令」，右键接取击杀悬赏，完成自动发放金魂币与魂环结晶。", "white")),
    tell("@s", jtext("⑩ 魂骨：右键魂骨碎片可消耗 5 枚锻造「魂骨」，右键魂骨融入体内永久获得抗性与力量。", "white")),
    tell("@s", jtext("⑪ PvP 仅在「天斗大斗魂场」与「杀戮之都」开放，其余区域自动和平；死亡不掉落。", "white")),
    tell("@s", jtext("⑫ 史莱克学院（索托城东侧）可向弗兰德院长购买「唐三挑战令」；击败唐三后永久习得玄天功，修炼速度加快。", "light_purple")),
    tell("@s", [{"text": "[查看各地势力 NPC 位置]", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 14"}, "hoverEvent": {"action": "show_text", "contents": "列出所有区域势力 NPC 坐标"}}]),
])
# trigger 14 查看 NPC 列表（插在 trigger 清零之前）
insert_fn_before("player/trigger", "scoreboard players set @s dl_trigger 0", [
    "execute if score @s dl_trigger matches 14 run function douluo:gameplay/setup/npc_list",
])

# 面板追加魂骨/悬赏状态（直接向 panel/dispatch 前插入？改为给每个 panel/w* 追加一行）
for id_ in WUHUN_BY_ID:
    append_fn(f"panel/w{id_}", [
        tell("@s", [
            jtext("悬赏：", "gray"), {"score": {"name": "@s", "objective": "dl_bounty_done"}, "color": "gold"}, jtext(" 次完成", "gray"),
            jtext(" ｜ 魂骨：", "gray"), {"score": {"name": "@s", "objective": "dl_bone"}, "color": "aqua"}, jtext(" 块（1=已融合）", "gray"),
        ]),
    ])

# ==================================================================== v13：剧情 NPC 生成、对话、服务与触发
STORY_SERVICES = {
    "xiao_wu": (100, "领取小舞的疗伤药 ×2", [give_item("@s", "heal_potion", 2)]),
    "yu_xiaogang": (101, "领取大师的理论补贴（魂力药剂 ×1）", [give_item("@s", "power_potion", 1)]),
    "oscar": (102, "领取奥斯卡特制恢复香肠（疗伤药 ×2）", [give_item("@s", "heal_potion", 2)]),
    "ning_rongrong": (103, "接受七宝琉璃塔的祝福（吸收护盾 IV 120 秒）", ["effect give @s minecraft:absorption 120 3 true"]),
    "du_gu_bo": (104, "领取独孤博的解毒剂 ×2", [give_item("@s", "antidote", 2)]),
    "qian_renxue": (105, "收下天使圣物（魂力药剂 ×1）", [give_item("@s", "power_potion", 1)]),
    "chen_xin": (106, "接受七杀剑指点（力量 II 90 秒）", ["effect give @s minecraft:strength 90 1 true"]),
    "dai_mubai": (107, "领取白虎营疗伤药 ×1", [give_item("@s", "heal_potion", 1)]),
    "zhu_zhuqing": (108, "接受幽冥身法指点（速度 II 90 秒）", ["effect give @s minecraft:speed 90 1 true"]),
    "ma_hongjun": (109, "借邪火凤凰火种（防火 120 秒）", ["effect give @s minecraft:fire_resistance 120 0 true"]),
}

GIANT_KEYS = {"titan_ape", "azure_bull_python"}
spawn_story = []
giant_kill_by_key = {}
for n in STORY_NPCS:
    key, x, y, z, dim, cmd = n["key"], n["pos"][0], n["pos"][1], n["pos"][2], n["dim"], n["cmd"]
    s = n["scale"]
    is_giant = key in GIANT_KEYS
    if is_giant:
        bm = "boss_1" if key == "titan_ape" else "boss_2"
        _, _, ymin, ymax, _, _ = _bounds(bm)
        ydisp = round(y + (8.0 - ymin) / 16.0 * s, 2)
        height = (ymax - ymin) / 16.0 * s
        label_y = round(y + height + 0.9, 2)
        view_range = 128.0
    else:
        ydisp = round(y + 0.5 * s, 2)
        label_y = round(y + 1.85 + 0.35 * s, 2)
        view_range = 32.0
    nbt_disp = ("{Tags:[\"dl_story_model\",\"dl_story_model_" + key + "\",\"dl_v15\"],"
                "item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:" + str(cmd) + "}},"
                "transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],"
                f"scale:[{s}f,{s}f,{s}f]}},view_range:{view_range}f" + "}")
    name_comp = {"text": n["name"], "color": "gold", "bold": True,
                 "extra": [{"text": "\n" + n["title"], "color": "gray", "bold": False}]}
    nbt_text = ("{Tags:[\"dl_story_name\",\"dl_story_name_" + key + "\",\"dl_v15\"],billboard:\"center\",alignment:\"center\","
                "default_background:0b,background:0,shadow:1b,see_through:0b,"
                f"view_range:{view_range}f,text:'" + js(name_comp).replace("\\", "\\\\") + "'}")
    spawn_story += [
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:marker,tag=dl_story_{key},tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_story_npc\",\"dl_story_{key}\",\"dl_v15\"]}}",
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=dl_v15,distance=..24] run summon minecraft:item_display {x} {ydisp} {z} " + nbt_disp,
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=dl_v15,distance=..24] run summon minecraft:text_display {x} {label_y} {z} " + nbt_text,
    ]
    if is_giant:
        # 清掉旧版小模型、旧版六翼天使/附体/真身残留展示实体，再按全新 21 格巨兽重建（每秒 ensure 都保证场景干净）
        giant_kill_by_key[key] = [
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]",
            # v16：只清理旧版剧情模型（tag=dl_story_model 且无 dl_v15），绝不误杀玩家 G 键变身武魂模型（dl_wuhun_model）
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:marker,tag=dl_story_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=!dl_v15]",
        ]
def dedupe_lines(n):
    """同一剧情 NPC 的 marker / 模型 / 名牌只保留离标准坐标最近的一份，清掉 load 时代遗留的重复实体；
    同时把幸存模型的 CustomModelData / 缩放强制校正为标准值（v16：修复旧存档 7020/7021 模型在中心湖显示异常的问题）。"""
    key, x, y, z, dim = n["key"], n["pos"][0], n["pos"][1], n["pos"][2], n["dim"]
    cmd, s = n["cmd"], n["scale"]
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
        if etype == "minecraft:item_display":
            out += [
                f"execute in {dim} run data modify entity @e[type=minecraft:item_display,tag={tag},limit=1] item.tag.CustomModelData set value {cmd}",
                f"execute in {dim} run data modify entity @e[type=minecraft:item_display,tag={tag},limit=1] transformation.scale set value [{s}f,{s}f,{s}f]",
            ]
    return out

fn("setup/world_story_npcs", spawn_story)
_mig = []
for _dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
    _mig += [
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_sx_model]",
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_zhen_model]",
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_story_model,tag=!dl_v15]",
        f"execute in {_dim} run kill @e[type=minecraft:text_display,tag=dl_story_name,tag=!dl_v15]",
        f"execute in {_dim} run kill @e[type=minecraft:marker,tag=dl_story_npc,tag=!dl_v15]",
    ]
for key in ("titan_ape", "azure_bull_python"):
    _mig += giant_kill_by_key[key]
fn("story/migrate_v14_giants", _mig)

# 玩家走近 48 格时自动补齐该 NPC（解决远距离城市区块未加载导致 load 函数生成失败的问题）
story_ensure_calls = []
for si, n in enumerate(STORY_NPCS):
    key = n["key"]
    x, y, z = n["pos"]
    ensure_lines = spawn_story[si * 3:si * 3 + 3]
    ensure_lines = dedupe_lines(n) + (giant_kill_by_key[key] if key in giant_kill_by_key else []) + ensure_lines
    fn(f"story/ensure_{key}", ensure_lines)
    story_ensure_calls.append(
        f"execute as @a at @s if dimension {n['dim']} positioned {x} {y} {z} if entity @s[distance=..48] run function douluo:gameplay/story/ensure_{key}")
fn("story/dedupe_giants_load", dedupe_lines(STORY_BY_KEY["titan_ape"]) + dedupe_lines(STORY_BY_KEY["azure_bull_python"]))
append_fn("global/second_tick", ["difficulty normal"] + story_ensure_calls)

scan = ["scoreboard players set @s dl_story_near 0"]
for n in STORY_NPCS:
    key = n["key"]
    _rad = 22 if key in ("titan_ape", "azure_bull_python") else 5
    scan.append(f"execute at @s if entity @e[type=minecraft:marker,tag=dl_story_{key},distance=..{_rad}] run scoreboard players set @s dl_story_near {STORY_TRIG[key]}")
scan += [
    "execute unless score @s dl_story_near = @s dl_story_shown run function douluo:gameplay/story/prompt_show",
    "execute if score @s dl_story_near matches 0 run scoreboard players set @s dl_story_shown 0",
]
fn("story/scan", scan)

prompt_show = []
talk_dispatch = []
challenge_dispatch = []
for n in STORY_NPCS:
    key, name, title, tid = n["key"], n["name"], n["title"], STORY_TRIG[n["key"]]
    prompt_show += [
        f"execute if score @s dl_story_near matches {tid} run " + tell("@s", [
            {"text": f"[与{name}对话] ", "color": "gold", "bold": True,
             "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {tid}"},
             "hoverEvent": {"action": "show_text", "contents": f"点击与{name}（{title}）对话"}},
            jtext(f"「{name}」{title}", "gray"),
        ]),
        f"execute if score @s dl_story_near matches {tid} run title @s actionbar " + qarg([jtext(f"§e[点击聊天栏] 与{name}对话", "yellow")]),
        f"execute if score @s dl_story_near matches {tid} run scoreboard players set @s dl_story_shown {tid}",
    ]
    tlines = [
        tell("@s", jtext(f"===== {name} · {title} =====", "gold", True)),
        tell("@s", jtext(n["quote"], "white")),
    ]
    if n.get("boss"):
        b = BOSS_BY_KEY[n["boss"]]
        extra = "（需先在杀戮之都达成百胜）" if b.get("require_tag") else ""
        tlines.append(tell("@s", jtext(f"挑战信息：{b['title']} ｜ 推荐魂力 Lv.{b['req']} ｜ 奖励 {b['gold']} 金魂币 + {b['crystal']} 魂环结晶 + {b['shard']} 魂骨碎片" + (" + 魂环" if b["ring"] else ""), "aqua")))
        tlines.append(tell("@s", jtext("点击下方按钮即可发起挑战：将进入独立、平坦、禁止破坏方块的 Boss 战场，避免波及主世界；胜利后自动返回此处。", "gray")))
        tlines.append(tell("@s", [
            {"text": f"⚔ 发起挑战：{b['name']}（Lv.{b['req']}）{extra}", "color": "red", "bold": True,
             "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {BOSS_TRIG[b['key']]}"},
             "hoverEvent": {"action": "show_text", "contents": f"进入独立 Boss 战场挑战 {b['name']}（推荐 Lv.{b['req']}，附近 16 格队友一同参战）"}},
        ]))
    else:
        tips = {
            "xiao_wu": "小舞会送你一份疗伤药，陪你迈出魂师之路。",
            "yu_xiaogang": "大师的修炼法则：每 10 级必须吸收一枚魂环突破上限；修为曲线逐级抬高，别急着越级。",
            "oscar": "食物系魂师的补给最可靠，记得常备解毒与恢复。",
            "ning_rongrong": "七宝琉璃塔的增幅能让队伍攻防速全面提升。",
            "du_gu_bo": "碧磷蛇皇的毒无人能扛，备好解毒剂再进冰火两仪眼深处。",
            "qian_renxue": "天斗皇宫暗流涌动，六翼天使的圣光克制一切邪祟。",
            "chen_xin": "七杀剑讲究一往无前，剑意所指，破尽万法。",
            "dai_mubai": "史莱克七怪是一个整体，团队作战时别忘了互相照应。",
            "zhu_zhuqing": "速度与爆发兼备的敏攻，才配得上幽冥灵猫之名。",
            "ma_hongjun": "邪火凤凰的真火，会在战场上留下一片持续燃烧的火海。",
        }
        tlines.append(tell("@s", jtext(tips.get(key, "斗罗大陆风云际会，去各地结识更多强者吧。"), "gray")))
    if key in STORY_SERVICES:
        sid, label, _ = STORY_SERVICES[key]
        tlines.append(tell("@s", [
            {"text": "🎁 " + label + "（仅限一次）", "color": "green", "bold": True,
             "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {sid}"},
             "hoverEvent": {"action": "show_text", "contents": "点击领取"}},
        ]))
    fn(f"story/talk_{key}", tlines)
    talk_dispatch.append(f"execute if score @s dl_trigger matches {tid} run function douluo:gameplay/story/talk_{key}")
    if n.get("boss"):
        challenge_dispatch.append(f"execute if score @s dl_trigger matches {BOSS_TRIG[n['boss']]} run function douluo:gameplay/boss/arena_try_{n['boss']}")
fn("story/prompt_show", prompt_show)
fn("story/talk_dispatch", talk_dispatch)
fn("story/challenge_dispatch", challenge_dispatch)

service_dispatch = []
for key, (sid, label, effects) in STORY_SERVICES.items():
    main = [
        f"execute if entity @s[tag=dl_gift_{key}] run " + tell("@s", jtext("这份赠礼已经领取过了，继续你的魂师之路吧。", "gray")),
        f"execute unless entity @s[tag=dl_gift_{key}] run function douluo:gameplay/story/service_{key}_do",
    ]
    do = [f"tag @s add dl_gift_{key}"] + effects + [
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.6 1.5",
        tell("@s", jtext(f"已领取：{label}", "green", True)),
    ]
    fn(f"story/service_{key}", main)
    fn(f"story/service_{key}_do", do)
    service_dispatch.append(f"execute if score @s dl_trigger matches {sid} run function douluo:gameplay/story/service_{key}")
fn("story/service_dispatch", service_dispatch)

# 追加 load / tick / trigger / 帮助
append_fn("load", [
    "scoreboard objectives add dl_story_near dummy",
    "scoreboard objectives add dl_story_shown dummy",
    "scoreboard objectives add dl_arena_busy dummy",
    "scoreboard objectives add dl_arena_stage dummy",
    "scoreboard objectives add dl_arena_timer dummy",
    "scoreboard objectives add dl_arena_boss dummy",
    "scoreboard objectives add dl_arena_retry dummy",
    "execute in douluo:boss_arena run forceload add -16 -16 32 32",
    # v16：强制普通难度，否则和平模式会立刻清除所有 Monster 类魂兽/Boss 载体
    "difficulty normal",
    "function douluo:gameplay/story/migrate_v14_giants",
    # v16：不再在 load 时批量 summon 剧情 NPC（区块未加载时会重复生成 3 份）；改由玩家靠近 48 格时的 ensure 幂等生成并去重
    "execute in minecraft:overworld run forceload add 1968 416 1999 447",
    "function douluo:gameplay/story/dedupe_giants_load",
    "execute in minecraft:overworld run forceload remove 1968 416 1999 447",
])
append_fn("player/extra_tick", [
    "function douluo:gameplay/story/scan",
    "execute unless dimension douluo:boss_arena if entity @s[tag=dl_in_arena] run function douluo:gameplay/boss/arena_left_player",
])
append_fn("global/second_tick", [
    "function douluo:gameplay/boss/arena_watch",
])
append_fn("tick", ["function douluo:gameplay/boss/arena_tick"])
insert_fn_before("player/trigger", "scoreboard players set @s dl_trigger 0", [
    "execute if score @s dl_trigger matches 51..76 run function douluo:gameplay/story/talk_dispatch",
    "execute if score @s dl_trigger matches 80..92 run function douluo:gameplay/story/challenge_dispatch",
    "execute if score @s dl_trigger matches 100..109 run function douluo:gameplay/story/service_dispatch",
    "execute if score @s dl_trigger matches 110..113 run function douluo:gameplay/shalu/match_dispatch",
])
append_fn("setup/npc_list", [
    tell("@s", jtext("===== 剧情常驻 NPC =====", "gold", True)),
] + [
    tell("@s", jtext(f"{n['name']}（{n['title']}）：{n['pos'][0]}, {n['pos'][1]}, {n['pos'][2]}" + (" [可对话挑战]" if n.get("boss") else ""), "white")) for n in STORY_NPCS
])
append_fn("help", [
    tell("@s", jtext("===== v13 新增：常驻 NPC · Boss 战场 · 魂兽生态 =====", "gold", True)),
    tell("@s", jtext("⑬ 常驻剧情 NPC：比比东、唐三、小舞、史莱克七怪、唐昊、波塞西、胡列娜、邪月、焱、千仞雪、独孤博、尘心、古榕、唐晨、泰坦巨猿、天青牛蟒、冰帝、深海魔鲸王均常驻原著地点并带 S 级 3D 模型；靠近 5 格自动弹出「对话」按钮。", "white")),
    tell("@s", jtext("⑭ Boss 挑战：与携带 Boss 身份的 NPC 对话后点击「发起挑战」即可进入独立 Boss 战场（超平坦、宽阔、禁止破坏/放置方块，附近 16 格队友可一同参战）；击败后奖励按 80 格范围发放并自动传送回 NPC 处。", "white")),
    tell("@s", jtext("⑮ 魂兽生态：主世界野外、星斗大森林、猎魂森林、落日森林、极北之地会高频自然生成带真实碰撞体积的 S 级 3D 精模魂兽并替代原版生物；星斗等森林中非常密集。猎魂令可额外召唤魂兽，击杀掉落魂环。", "white")),
    tell("@s", jtext("⑯ 中心湖帝皇：泰坦巨猿与天青牛蟒常驻星斗大森林中心湖，本体模型高约 21 格；靠近 22 格内即可对话/挑战。", "gold")),
    tell("@s", jtext("⑯ 魂环与等级：每 10 级必须吸收下一魂环才能突破上限；升级经验（修为）逐级抬高。玄天功：每次修炼修为 +5、冷却 2 秒。", "white")),
])

# ==================================================================== v13：杀戮之都 NPC、竞技场对手与指引
# 覆盖三位杀戮之都常驻 NPC 的对话
fn("story/talk_shalu_guide", [
    tell("@s", jtext("===== 血衣 · 杀戮之都入口引路人 =====", "gold", True)),
    tell("@s", jtext("“新来的？记住三件事：别信任何人、看紧血门、想活命就去地狱杀戮场。”", "white")),
    tell("@s", jtext("【生存指南】", "yellow", True)),
    tell("@s", jtext("1. 入口广场在 (0,40,338)，血门守望者就在旁边卖挑战令与补给；", "gray")),
    tell("@s", jtext("2. 地狱杀戮场在正北方，中心坐标 (0,40,0)，场边常驻「司仪」NPC（0,40,36），与他对话可发起 1v1 竞技场挑战；", "gray")),
    tell("@s", jtext("3. 黑市摊位在 (-250,40,257)，「黑市老板」与「黑市伙计」常驻门前；黑市伙计可用金魂币购买疗伤药、解毒剂与猎魂令；", "gray")),
    tell("@s", jtext("4. 百胜进度：击败司仪安排的对手 +1 胜，在杀戮之都 PvP 击杀其他玩家也 +1 胜；累计 100 胜触发「百胜·杀神」。", "gray")),
    tell("@s", jtext("5. 百胜后可前往杀神祭坛（约 0,18,-1250）与唐晨对话，进入独立 Boss 战场挑战杀戮之王。", "gray")),
    tell("@s", [
        {"text": "[前往地狱杀戮场] ", "color": "red", "bold": True, "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_arena"}, "hoverEvent": {"action": "show_text", "contents": "传送至地狱杀戮场司仪附近"}},
        {"text": "[前往黑市] ", "color": "gold", "bold": True, "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_market"}, "hoverEvent": {"action": "show_text", "contents": "传送至黑市摊位 (-249,40,259)"}},
        {"text": "[返回入口广场]", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_plaza"}, "hoverEvent": {"action": "show_text", "contents": "传送回入口广场"}},
    ]),
    tell("@s", [
        {"text": "[查看杀戮之都完整指引]", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/function douluo:shalu/help"}, "hoverEvent": {"action": "show_text", "contents": "随时可用的杀戮之都帮助"}},
    ]),
])
fn("story/talk_shalu_emcee", [
    tell("@s", jtext("===== 司仪 · 地狱杀戮场主持 =====", "gold", True)),
    tell("@s", jtext("“欢迎来到地狱杀戮场！签下生死状，对手随你挑——初、中、高级任选。”", "white")),
    tell("@s", jtext("规则：点击下方按钮后，对手会出现在场地中央偏南 (0.5,40,8.5) 并主动攻击你；击败任意一名对手记 1 场竞技场胜利并奖励金魂币。", "gray")),
    tell("@s", jtext("同一时间只能进行一场竞技场挑战；离开杀戮之都或倒地会被判负并清理当前对手。", "gray")),
    tell("@s", [
        {"text": "⚔ 初级对手 · 血奴（推荐 Lv.10，60 血，胜场 +1，5 金魂币）", "color": "green", "bold": True, "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 110"}, "hoverEvent": {"action": "show_text", "contents": "召唤初级竞技场对手"}},
    ]),
    tell("@s", [
        {"text": "⚔ 中级对手 · 血斗士（推荐 Lv.25，140 血，胜场 +1，12 金魂币）", "color": "yellow", "bold": True, "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 111"}, "hoverEvent": {"action": "show_text", "contents": "召唤中级竞技场对手"}},
    ]),
    tell("@s", [
        {"text": "⚔ 高级对手 · 血修罗（推荐 Lv.45，260 血，胜场 +1，25 金魂币 + 1 魂环结晶）", "color": "red", "bold": True, "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 112"}, "hoverEvent": {"action": "show_text", "contents": "召唤高级竞技场对手"}},
    ]),
    tell("@s", [
        {"text": "[查看我的百胜进度]", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 113"}, "hoverEvent": {"action": "show_text", "contents": "查看当前胜场 / 100"}},
    ]),
])
fn("story/talk_shalu_broker", [
    tell("@s", jtext("===== 黑市老板 · 杀戮之都黑市 =====", "gold", True)),
    tell("@s", jtext("“嘿嘿，只要金魂币够，疗伤药、解毒剂、挑战令，我这儿都有。”", "white")),
    tell("@s", jtext("黑市伙计就在旁边（-252,40,257），右键他即可用金魂币交易疗伤药、解毒药、猎魂令与魂骨碎片；血门守望者（0,40,338）出售唐晨挑战令。", "gray")),
    tell("@s", jtext("黑市坐标：(-250,40,257)，就在黑市摊位门前。从这里沿主街可返回入口广场或前往地狱杀戮场。", "gray")),
    tell("@s", [
        {"text": "[返回入口广场] ", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_plaza"}, "hoverEvent": {"action": "show_text", "contents": "传送回入口广场"}},
        {"text": "[查看杀戮之都完整指引]", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/function douluo:shalu/help"}, "hoverEvent": {"action": "show_text", "contents": "随时可用的杀戮之都帮助"}},
    ]),
])

# 快捷传送
fn("shalu/tp_arena", [
    "execute if dimension douluo:slaughter_city run tp @s 0.5 40 42 180 0",
    "execute if dimension douluo:slaughter_city run " + tell("@s", jtext("已传送至地狱杀戮场，司仪就在前方（0,40,36），靠近后点击「与司仪对话」即可发起挑战。", "yellow")),
    "execute unless dimension douluo:slaughter_city run " + tell("@s", jtext("你不在杀戮之都，无法使用该传送。", "red")),
])
fn("shalu/tp_market", [
    "execute if dimension douluo:slaughter_city run tp @s -249 40 259 180 0",
    "execute if dimension douluo:slaughter_city run " + tell("@s", jtext("已传送至黑市摊位门前 (-249,40,259)，黑市老板 (-250,40,257) 与黑市伙计 (-252,40,257) 就在前方。", "gold")),
    "execute unless dimension douluo:slaughter_city run " + tell("@s", jtext("你不在杀戮之都，无法使用该传送。", "red")),
])
fn("shalu/tp_plaza", [
    "execute if dimension douluo:slaughter_city run tp @s 0.5 40 336 180 0",
    "execute if dimension douluo:slaughter_city run " + tell("@s", jtext("已返回入口广场 (0,40,338)。", "aqua")),
    "execute unless dimension douluo:slaughter_city run " + tell("@s", jtext("你不在杀戮之都，无法使用该传送。", "red")),
])

# 百胜进度
fn("shalu/progress", [
    tell("@s", [jtext("◈ 地狱杀戮场战绩：", "gold"), {"score": {"name": "@s", "objective": "dl_shalu_kills"}, "color": "yellow"}, jtext(" / 100 胜", "gray")]),
    "execute if entity @s[tag=dl_hundred] run " + tell("@s", jtext("你已达成百胜·杀神，可前往杀神祭坛与唐晨对话挑战。", "dark_red", True)),
    "execute unless entity @s[tag=dl_hundred] run " + tell("@s", jtext("提示：击败司仪安排的竞技场对手 +1 胜；在杀戮之都 PvP 击杀玩家也 +1 胜（天斗大斗魂场同样计数）。", "gray")),
])

# 竞技场对手：三档宿主 + S 级精模乘客
def shalu_opp_nbt(tier, name, color, hp, atk, model_cmd, sword):
    name_j = js(jtext(name, color, True))
    # Husk 骑乘挂点 1.4625，模型半高 0.85：translation 需为 0.85 - 1.4625 = -0.6125 才能贴地
    disp = ("{id:\"minecraft:item_display\",Tags:[\"dl_shalu_opp_model\",\"dl_shalu_opp_model_t" + str(tier) + "\"],"
            "item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:" + str(model_cmd) + "}},"
            "transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],"
            "scale:[1.7f,1.7f,1.7f]},view_range:8.0f}")
    return ("{Tags:[\"dl_shalu_opp\",\"dl_shalu_opp_t" + str(tier) + "\"],CustomName:'" + name_j + "',CustomNameVisible:1b,"
            "ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],PersistenceRequired:1b,Health:" + str(hp) + "f,"
            "Attributes:[{Name:\"minecraft:generic.max_health\",Base:" + str(hp) + ".0d},"
            "{Name:\"minecraft:generic.attack_damage\",Base:" + str(atk) + ".0d},"
            "{Name:\"minecraft:generic.movement_speed\",Base:0.30d},"
            "{Name:\"minecraft:generic.follow_range\",Base:48.0d},"
            "{Name:\"minecraft:generic.knockback_resistance\",Base:0.4d}],"
            "HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f],DeathLootTable:\"minecraft:empty\","
            "Passengers:[" + disp + "]}")

SHALU_OPPS = {
    1: ("血奴", "gray", 60, 6, 6100, "minecraft:iron_sword", 5, 0),
    2: ("血斗士", "yellow", 140, 10, 6101, "minecraft:iron_sword", 12, 0),
    3: ("血修罗", "red", 260, 15, 6102, "minecraft:netherite_sword", 25, 1),
}
for t, (nm, col, hp, atk, mcmd, sword, gold, cry) in SHALU_OPPS.items():
    fn(f"shalu/spawn_t{t}", [
        "kill @e[type=minecraft:marker,tag=dl_shalu_anchor,distance=..16]",
        "kill @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..16]",
        "kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model,distance=..16]",
        "summon minecraft:marker ~ ~ ~ {Tags:[\"dl_shalu_anchor\"]}",
        "summon minecraft:husk ~ ~ ~ " + shalu_opp_nbt(t, nm, col, hp, atk, mcmd, sword),
    ])
    # 用现成 give_item 生成奖励函数（避免直接拼接 NBT 出错）
    fn(f"shalu/reward_t{t}", [
        give_item("@s", "coin_gold", gold),
    ] + ([give_item("@s", "ring_crystal", cry)] if cry else []) + [
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 45",
    ])

fn("shalu/start_t1", ["scoreboard players set #shalu_pick dl_tmp 1", "function douluo:gameplay/shalu/match_start"])
fn("shalu/start_t2", ["scoreboard players set #shalu_pick dl_tmp 2", "function douluo:gameplay/shalu/match_start"])
fn("shalu/start_t3", ["scoreboard players set #shalu_pick dl_tmp 3", "function douluo:gameplay/shalu/match_start"])
fn("shalu/match_dispatch", [
    "execute if score @s dl_trigger matches 110 run function douluo:gameplay/shalu/start_t1",
    "execute if score @s dl_trigger matches 111 run function douluo:gameplay/shalu/start_t2",
    "execute if score @s dl_trigger matches 112 run function douluo:gameplay/shalu/start_t3",
    "execute if score @s dl_trigger matches 113 run function douluo:gameplay/shalu/progress",
])
fn("shalu/match_start", [
    "tag @s remove dl_shalu_match_ok",
    "execute if dimension douluo:slaughter_city unless score #shalu_tier dl_arena_busy matches 1.. unless entity @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..160] run tag @s add dl_shalu_match_ok",
    "execute unless entity @s[tag=dl_shalu_match_ok] unless dimension douluo:slaughter_city run " + tell("@s", jtext("只有身处杀戮之都才能向司仪报名竞技场挑战。", "red")),
    "execute unless entity @s[tag=dl_shalu_match_ok] if dimension douluo:slaughter_city if score #shalu_tier dl_arena_busy matches 1.. run " + tell("@s", jtext("上一场竞技场挑战还未结束，请先击败或等待清理当前对手。", "yellow")),
    "execute unless entity @s[tag=dl_shalu_match_ok] if dimension douluo:slaughter_city unless score #shalu_tier dl_arena_busy matches 1.. if entity @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..160] run " + tell("@s", jtext("场地内还有未清理的对手，请先击败它。", "yellow")),
    "execute if entity @s[tag=dl_shalu_match_ok] run function douluo:gameplay/shalu/match_spawn",
    "tag @s remove dl_shalu_match_ok",
])
fn("shalu/match_spawn", [
    "scoreboard players operation #shalu_tier dl_arena_busy = #shalu_pick dl_tmp",
    "tag @s add dl_shalu_fighting",
    "execute if score #shalu_pick dl_tmp matches 1 run " + tell("@s", jtext("司仪：“初级对手·血奴已入场，击败他证明你有活下去的资格！”", "green")),
    "execute if score #shalu_pick dl_tmp matches 2 run " + tell("@s", jtext("司仪：“中级对手·血斗士已入场，小心他的重剑！”", "yellow")),
    "execute if score #shalu_pick dl_tmp matches 3 run " + tell("@s", jtext("司仪：“高级对手·血修罗已入场——要么杀了他，要么死在这里！”", "red")),
    "execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 1 run function douluo:gameplay/shalu/spawn_t1",
    "execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 2 run function douluo:gameplay/shalu/spawn_t2",
    "execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 3 run function douluo:gameplay/shalu/spawn_t3",
    "execute in douluo:slaughter_city positioned 0.5 40 8.5 run playsound douluo:true_body master @a[distance=..120] ~ ~ ~ 0.9 0.9",
    "title @s title " + qarg(jtext("地 狱 杀 戮 场", "dark_red", True)),
    "title @s subtitle " + qarg(jtext("击败场地中心的对手 · 赢得百胜", "gold")),
    "title @s times 6 30 10",
    "scoreboard players set #shalu_pick dl_tmp 0",
])
fn("shalu/arena_win_player", [
    "scoreboard players add @s dl_shalu_kills 1",
    "tag @s remove dl_shalu_fighting",
    tell("@s", [jtext("◈ 竞技场胜利！百胜进度：", "gold", True), {"score": {"name": "@s", "objective": "dl_shalu_kills"}, "color": "yellow"}, jtext(" / 100", "gray")]),
    "execute if score #shalu_tier dl_arena_busy matches 1 run function douluo:gameplay/shalu/reward_t1",
    "execute if score #shalu_tier dl_arena_busy matches 2 run function douluo:gameplay/shalu/reward_t2",
    "execute if score #shalu_tier dl_arena_busy matches 3 run function douluo:gameplay/shalu/reward_t3",
])
fn("shalu/arena_win", [
    "execute at @e[type=minecraft:marker,tag=dl_shalu_anchor,limit=1] as @a[tag=dl_shalu_fighting,distance=..80] run function douluo:gameplay/shalu/arena_win_player",
    "kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model]",
    "kill @e[type=!minecraft:player,tag=dl_shalu_opp]",
    "kill @e[type=minecraft:marker,tag=dl_shalu_anchor]",
    "scoreboard players set #shalu_tier dl_arena_busy 0",
])
fn("shalu/arena_abort", [
    "tellraw @a[tag=dl_shalu_fighting] " + qarg(jtext("竞技场挑战中止：你离开了战场或倒地，对手已被清理，本场不计胜场。", "gray")),
    "tag @a remove dl_shalu_fighting",
    "kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model]",
    "kill @e[type=!minecraft:player,tag=dl_shalu_opp]",
    "kill @e[type=minecraft:marker,tag=dl_shalu_anchor]",
    "scoreboard players set #shalu_tier dl_arena_busy 0",
])
fn("shalu/arena_watch", [
    "execute in douluo:slaughter_city if score #shalu_tier dl_arena_busy matches 1.. if entity @e[type=minecraft:marker,tag=dl_shalu_anchor] unless entity @e[type=!minecraft:player,tag=dl_shalu_opp] run function douluo:gameplay/shalu/arena_win",
    "execute in douluo:slaughter_city if score #shalu_tier dl_arena_busy matches 1.. if entity @e[type=!minecraft:player,tag=dl_shalu_opp] unless entity @a[tag=dl_shalu_fighting] run function douluo:gameplay/shalu/arena_abort",
])
append_fn("global/second_tick", [
    "function douluo:gameplay/shalu/arena_watch",
])
append_fn("player/extra_tick", [
    "execute unless dimension douluo:slaughter_city if entity @s[tag=dl_shalu_fighting] run tag @s remove dl_shalu_fighting",
])

# 杀戮之都帮助（/function douluo:shalu/help）
shalu_help = [
    tell("@s", jtext("========== 杀戮之都 · 生存指引 ==========", "dark_red", True)),
    tell("@s", jtext("【位置】入口广场 (0,40,338)；地狱杀戮场中心 (0,40,0)（中央石雕南侧空地 0.5,40,8.5 为对手登场点）；黑市摊位 (-250,40,257)；杀神祭坛约 (0,18,-1250)。", "white")),
    tell("@s", jtext("【入口引路人 · 血衣】(0,40,334)：靠近后点击「与血衣对话」，可看生存指南，并能一键传送到地狱杀戮场 / 黑市 / 入口广场。", "gold")),
    tell("@s", jtext("【地狱杀戮场 · 司仪】(0,40,36)：与他对话可查看规则并点击按钮选择初级「血奴」、中级「血斗士」、高级「血修罗」发起 1v1 竞技场挑战。", "red")),
    tell("@s", jtext("【胜负计数】击败司仪安排的对手记 1 场竞技场胜利；在杀戮之都 PvP 击杀其他玩家也记 1 胜；天斗大斗魂场的 PvP 击杀同样计入 dl_shalu_kills。累计 100 胜自动获得「百胜·杀神」。", "yellow")),
    tell("@s", jtext("【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药、猎魂令、魂骨碎片；血门守望者 (0,40,338) 出售唐晨挑战令。", "white")),
    tell("@s", jtext("【杀神祭坛】唐晨常驻祭坛 (44,18,-1244)。达成百胜后点击其对话中的「发起挑战」，进入独立 Boss 战场（禁止破坏方块），胜利后自动返回祭坛。", "dark_red")),
    tell("@s", jtext("【离开杀戮之都】前往西侧血月祭坛「归途血门」（约 -41,40,320）右键按钮，或直接输入 /function douluo:shalu/leave 返回小镇。", "aqua")),
    tell("@s", jtext("【快捷传送（需身处杀戮之都）】", "gray")),
    tell("@s", [
        {"text": "[前往地狱杀戮场] ", "color": "red", "bold": True, "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_arena"}},
        {"text": "[前往黑市] ", "color": "gold", "bold": True, "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_market"}},
        {"text": "[返回入口广场]", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/shalu/tp_plaza"}},
    ]),
    tell("@s", [
        {"text": "[查看百胜进度]", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 113"}},
    ]),
]
write("data/douluo/functions/shalu/help.mcfunction", "\n".join(shalu_help) + "\n")
append_fn("shalu/on_enter", [
    "tag @s add dl_shalu_entered",
    tell("@s", jtext("【杀戮之都】入口引路人「血衣」在 (0,40,334)，靠近即可点击对话；地狱杀戮场司仪在 (0,40,36)，可发起竞技场挑战。", "gold")),
    tell("@s", jtext("离开杀戮之都：前往西侧归途血门按钮，或输入 /function douluo:shalu/leave 返回小镇。", "aqua")),
    tell("@s", [
        {"text": "[打开杀戮之都指引（含快捷传送）]", "color": "yellow", "bold": True, "clickEvent": {"action": "run_command", "value": "/function douluo:shalu/help"}, "hoverEvent": {"action": "show_text", "contents": "查看 NPC 位置、竞技场规则与百胜进度"}},
    ]),
])
append_fn("global/second_tick", [
    "execute as @a[tag=dl_shalu_entered] at @s unless dimension douluo:slaughter_city run tag @s remove dl_shalu_entered",
    "execute as @a[tag=!dl_shalu_entered] at @s if dimension douluo:slaughter_city run function douluo:gameplay/shalu/on_enter",
    # v13 旧存档修复：旧版九环 Bug 留下的“环数 > 魂力允许的环数”自动回退到合法环数（如 30 级 9 环 → 3 环）
    "execute as @a[scores={dl_rings=1..}] run function douluo:gameplay/player/fix_illegal_rings",
])
fn("player/fix_illegal_rings", [
    "scoreboard players operation #need dl_tmp = @s dl_rings",
    "scoreboard players operation #need dl_tmp *= #10 dl_const",
    "execute if score @s dl_power < #need dl_tmp run function douluo:gameplay/player/fix_illegal_rings_do",
])
fn("player/fix_illegal_rings_do", [
    "scoreboard players operation #legit dl_tmp = @s dl_power",
    "scoreboard players operation #legit dl_tmp /= #10 dl_const",
    "execute if score #legit dl_tmp matches 10.. run scoreboard players set #legit dl_tmp 9",
    "scoreboard players operation @s dl_rings = #legit dl_tmp",
    "execute if score @s dl_rings matches ..8 run scoreboard players set @s dl_ring9 0",
    "execute if score @s dl_rings matches ..7 run scoreboard players set @s dl_ring8 0",
    "execute if score @s dl_rings matches ..6 run scoreboard players set @s dl_ring7 0",
    "execute if score @s dl_rings matches ..5 run scoreboard players set @s dl_ring6 0",
    "execute if score @s dl_rings matches ..4 run scoreboard players set @s dl_ring5 0",
    "execute if score @s dl_rings matches ..3 run scoreboard players set @s dl_ring4 0",
    "execute if score @s dl_rings matches ..2 run scoreboard players set @s dl_ring3 0",
    "execute if score @s dl_rings matches ..1 run scoreboard players set @s dl_ring2 0",
    "execute if score @s dl_rings matches 0 run scoreboard players set @s dl_ring1 0",
    "scoreboard players set @s dl_exp 0",
    "function douluo:gameplay/train/refresh",
    tell("@s", [jtext("检测到旧版本异常魂环数，已按当前魂力修正为合法环数（当前 ", "gold"), {"score": {"name": "@s", "objective": "dl_rings"}, "color": "yellow"}, jtext(" 环，上限 Lv.", "gold"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "yellow"}, jtext("）；每 10 级需重新吸收下一魂环突破。", "gold")]),
    "playsound douluo:ring_absorb master @s ~ ~ ~ 0.8 1.1",
])

# ==================================================================== v17：Boss 动作/魂技交由模组 BossSkillManager 驱动
# 1) boss/ability_<key> 只保留“激活 Boss 战场 anchor（armed）”这一行；
#    旧版每秒无脑范围伤害/粒子/药水全部移除 —— 每个 Boss 的专属技能（前摇→动作→命中判定→收招→专属魂技特效/音效）
#    全部由服务端模组 BossSkillManager 驱动，避免数据包旧判定与模组新判定叠加造成“双倍伤害/无动作”。
for _b in BOSSES:
    _k = _b["key"]
    fn(f"boss/ability_{_k}", [
        f"tag @e[type=minecraft:marker,tag=dl_boss_anchor_{_k},tag=!dl_boss_armed_{_k},distance=..12,limit=1] add dl_boss_armed_{_k}",
    ])

# 2) models_tick 移除数据包对 Boss 模型的 tp 跟随（改由模组 applyIdle / 技能动作关键帧统一驱动位置、朝向与姿态），
#    只保留玩家武魂模型跟随与 dl_ult_vfx 旋转行。
_mt_path = ROOT / "data/douluo/functions/gameplay/models_tick.mcfunction"
_mt_keep = [ln for ln in _mt_path.read_text(encoding="utf-8").splitlines() if "dl_boss_model_" not in ln]
_mt_path.write_text("\n".join(_mt_keep) + "\n", encoding="utf-8")

# 3) 剧情 NPC 全局去重（v17）：玩家旧存档里 v14/v15 遗留的重复教皇模型（dl_story_model_bi_dong 等）位于未加载区块，
#    普通 @e 选不到。load 时先 forceload 主世界各剧情 NPC 所在区块 → 40 tick 后执行去重（每个 NPC 只保留离标准点最近 1 份，
#    并强制校正 CustomModelData 与缩放）→ 取消 forceload。绝不触碰玩家变身武魂模型（dl_wuhun_model）。
_v17_fc = []
_v17_dedupe_apply = []
_v17_dedupe_unload = []
for _n in STORY_NPCS:
    _x, _y, _z = _n["pos"]
    _pfx = "" if _n["dim"] == "minecraft:overworld" else f"execute in {_n['dim']} run "
    _v17_fc.append(f"{_pfx}forceload add {int(_x)} {int(_z)}")
    _v17_dedupe_unload.append(f"{_pfx}forceload remove {int(_x)} {int(_z)}")
    _v17_dedupe_apply += dedupe_lines(_n)
fn("story/dedupe_v17_apply", _v17_dedupe_apply)
fn("story/dedupe_v17_unload", _v17_dedupe_unload)
fn("story/dedupe_v17_load", _v17_fc)
append_fn("load", [
    "function douluo:gameplay/story/dedupe_v17_load",
    "scoreboard players set #v17_dedupe dl_tick 0",
])
# v17: 实测 #minecraft:load 里 schedule 不触发，改用 tick 计数器；
# 启动卡顿时强制加载区块的实体区可能还没就绪，所以 40/80/120t 各去重一次（幂等），160t 再取消 forceload。
append_fn("tick", [
    "scoreboard players add #v17_dedupe dl_tick 1",
    "execute if score #v17_dedupe dl_tick matches 40 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 80 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 120 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 160 run function douluo:gameplay/story/dedupe_v17_unload",
])

# 已注册 Boss 触发范围写入帮助：/trigger 80~92 直接挑战
# pack.mcmeta 更新
(ROOT / "pack.mcmeta").write_text(js({
    "pack": {"pack_format": 15, "description": "斗罗大陆 v18 玩法数据包（比比东专属战斗模型/残渣清扫/金白六翼天使特效/剧情NPC全局去重）"}
}) + "\n", encoding="utf-8")
print("extra gameplay generated: bosses", len(BOSSES), "npcs", len(NPCS), "story_npcs", len(STORY_NPCS))