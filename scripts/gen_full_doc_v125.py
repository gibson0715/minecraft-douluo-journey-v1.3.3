# -*- coding: utf-8 -*-
"""生成 V1.2.5 完整说明文档：Boss 血量 ×25 更新 + 16 武魂×10 魂技说明 + 13 Boss 血量/魂技 + 作弊指令大全。
输出：
  D:\\Users\\32088\\桌面\\mc\\斗罗大陆_V1.2.5完整说明文档.md
  D:\\Users\\32088\\桌面\\mc\\渐渐的斗罗之旅1.10测试版\\斗罗大陆_V1.2.5完整说明文档.md
并更新 DIST 的 斗罗大陆_V1.20玩法说明.md 与 启动与联机说明.txt。
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dl_data as DD

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAME = ROOT / "work_gameplay"
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "斗罗大陆_V1.2.5完整说明文档.md"
OUT_DIST = DIST / "斗罗大陆_V1.2.5完整说明文档.md"
CHEAT_MD = GAME / "docs" / "help_cheats.md"
DESC_JSON = GAME / "scripts" / "_skill_descs.json"
LORE_JAVA = ROOT / "work_uimod" / "src" / "client" / "java" / "com" / "douluo" / "ui" / "client" / "SkillLore.java"
BOSS_JAVA = ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui" / "BossSkillManager.java"
BOSS_FUNCS = GAME / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "boss"
CHEAT_FUNCS = GAME / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "help_cheats"

COST = {1: 8, 2: 12, 3: 18, 4: 30, 5: 36, 6: 44, 7: 52, 8: 62, 9: 78, 10: 100}
CD_TICKS = {1: 40, 2: 80, 3: 120, 4: 200, 5: 280, 6: 340, 7: 400, 8: 480, 9: 600, 10: 800}
DIR_NAME = {1: "强攻系", 2: "敏攻系", 3: "控制系", 4: "辅助系", 5: "食物系"}

# ====================== 16 武魂魂技 ======================
descs = json.loads(DESC_JSON.read_text(encoding="utf-8"))
assert len(descs) == 160, len(descs)

lore_src = LORE_JAVA.read_text(encoding="utf-8")
lore_blocks = re.findall(r"\{\s*//\s*(\d+)(.*?)\n\s*\},", lore_src, re.S)
lore = {}
for wid, body in lore_blocks:
    items = [x.replace('\\"', '"') for x in re.findall(r'"((?:[^"\\]|\\.)*)"', body)]
    if len(items) == 10:
        lore[int(wid)] = items
assert len(lore) == 16, sorted(lore)
assert all(len(v) == 10 for v in lore.values())

# ====================== Boss 数据 ======================
def parse_spawns():
    out = {}
    for p in BOSS_FUNCS.glob("spawn_*.mcfunction"):
        key = p.stem[len("spawn_"):]
        s = p.read_text(encoding="utf-8")
        name = re.search(r'"text":"([^"]+)"', s).group(1)
        def attr(k):
            m = re.search(k + r'",Base:([\d.]+)', s)
            return float(m.group(1)) if m else 0.0
        out[key] = {
            "name": name,
            "hp": attr("max_health"), "atk": attr("attack_damage"),
            "spd": attr("movement_speed"), "kb": attr("knockback_resistance"),
        }
    return out

spawns = parse_spawns()
assert len(spawns) == 13, spawns.keys()

def parse_challenges():
    out = {}
    cur = None
    for fn in ("boss1.mcfunction", "boss2.mcfunction"):
        for line in (CHEAT_FUNCS / fn).read_text(encoding="utf-8").splitlines():
            m = re.search(r'"text":"§ ◆ ([^"]+)"', line)
            if m:
                cur = m.group(1).split("｜")
                out.setdefault("_pending", []).append(cur)
                continue
            mt = re.search(r'dl_trigger set (\d+)', line)
            if mt and out.get("_pending"):
                parts = out["_pending"].pop(0)
                name = parts[0].strip()
                loc = parts[1].strip() if len(parts) > 1 else ""
                req = parts[2].strip() if len(parts) > 2 else ""
                rew = parts[3].replace("奖励：", "").strip() if len(parts) > 3 else ""
                out[name] = {"loc": loc, "req": req, "reward": rew, "trigger": mt.group(1)}
    out.pop("_pending", None)
    return out

challenges = parse_challenges()
assert len(challenges) == 13, challenges

boss_src = BOSS_JAVA.read_text(encoding="utf-8")
starts = list(re.finditer(r"// ---- (\d+) ([^\n]+)", boss_src))
assert len(starts) == 13, len(starts)
boss_order = []
boss_defs = {}
for i, m in enumerate(starts):
    chunk = boss_src[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(boss_src)]
    dm = re.search(r'BossDef d = def\("([^"]+)", "([^"]+)"', chunk)
    assert dm, m.group(0)
    key, name = dm.group(1), dm.group(2)
    skills = []
    for sm in re.finditer(r'new SkillDef\("([^"]+)", ([\d.]+), (\d+), ([\d.]+), ([\d.]+), (true|false)\)', chunk):
        skills.append({
            "name": sm.group(1), "cd": float(sm.group(2)), "total": int(sm.group(3)),
            "min": float(sm.group(4)), "max": float(sm.group(5)), "enrage": sm.group(6) == "true",
        })
    boss_order.append(key)
    boss_defs[key] = {"name": name, "comment": m.group(2).split("（")[0].strip(), "skills": skills}

assert len(boss_defs) == 13
total_boss_skills = sum(len(v["skills"]) for v in boss_defs.values())
assert total_boss_skills == 53, total_boss_skills

# Boss 技能效果说明（依据 BossSkillManager 的命中半径/倍率/位移/状态代码整理；数值为基础伤害）
BS = {
    ("titan_ape", "崩山重拳"): "物理范围：砸击落点 9 格内基础伤害 11，击退并施加减速 3 秒；落点有 5.2 格/26 tick 预警圈，可走位躲避。",
    ("titan_ape", "震地践踏"): "物理范围：以自身为中心 7.2 格内基础伤害 8，击退并减速 4 秒；6.2 格/20 tick 预警圈。",
    ("titan_ape", "战争咆哮"): "物理扇形：正前方 68°、13.5 格内基础伤害 6，击退并施加虚弱 6 秒 + 减速 3 秒。",
    ("titan_ape", "泰山压顶"): "【狂暴限定】跃起扑向目标，落地 8.6 格内基础伤害 15，重击击飞并施加减速 II 4 秒；落地前 6 格/20 tick 预警圈。",
    ("azure_bull_python", "牛角冲撞"): "物理直线：向目标冲撞，路径 5.2 格宽内基础伤害 12 并击退。",
    ("azure_bull_python", "蟒尾横扫"): "物理范围：自身周围 9 格内基础伤害 10，击退并减速 2.5 秒。",
    ("azure_bull_python", "天青雷息"): "魔法直线：向目标位置喷吐 3 轮雷息，每轮 3.4 格宽直线内基础伤害 4.5，附加中毒 4 秒 + 减速 2 秒；落点有 2.6 格预警圈。",
    ("azure_bull_python", "碧磷毒雾"): "魔法毒池：在目标周围依次生成 3 片毒雾，每片半径 3.1 格，基础伤害 4，附加中毒 II 6 秒 + 减速 3 秒。",
    ("ice_scorpion", "寒冰尾刺"): "物理直线：尾刺刺向目标，2.6 格宽直线内基础伤害 10，击退并施加减速 II 3.5 秒；目标处 1.6 格预警圈。",
    ("ice_scorpion", "冰皇震爆"): "物理范围：以自身为中心 5.8 格内基础伤害 8.5，击退并施加减速 II 4 秒；4.6 格预警圈。",
    ("ice_scorpion", "极冰风暴"): "物理持续范围：旋转施法，每轮 2.1 格半径内基础伤害 4.5，击退并施加减速 II 3 秒；施法期间会连续生成冰爆点，远离预警圈。",
    ("ice_scorpion", "冰晶护体"): "自身强化：10 秒内获得抗性 II 与伤害吸收 II，不直接造成伤害；期间优先拉开距离或使用破防/真实伤害。",
    ("deep_sea_whale", "深海漩涡"): "魔法持续范围：旋转引导，6.2 格大范围内每轮基础伤害 3.2，并持续减速 2.5 秒；中心 6.0 格预警圈。",
    ("deep_sea_whale", "魔鲸摆尾"): "物理扇形：正前方 110°、9.2 格内基础伤害 11，重击击退并减速 2.5 秒。",
    ("deep_sea_whale", "海啸冲击"): "魔法范围：召唤多道海啸波浪推进，每道 3.1 格范围内基础伤害 7，并施加减速 II 3 秒。",
    ("deep_sea_whale", "深海吞噬"): "【狂暴限定】魔法范围：在目标处生成 5.0 格吞噬旋涡，基础伤害 13，附加失明 5 秒 + 减速 II 4 秒；4.8 格/36 tick 预警圈。",
    ("hu_lie_na", "魅惑之瞳"): "魔法扇形：正前方 55°、15 格内基础伤害 3，附加虚弱 6 秒、减速 II 5 秒、反胃 4 秒。",
    ("hu_lie_na", "妖狐火"): "魔法范围：妖狐火球落点 2.6 格内基础伤害 4.5，并施加虚弱 3 秒。",
    ("hu_lie_na", "狐影迷踪"): "物理突进：闪现/滑步到目标附近，落点 3.3 格内基础伤害 9，击退并减速 2 秒。",
    ("hu_lie_na", "九尾天狐·真身"): "【狂暴限定】自身强化 12 秒（速度 I + 力量 I），同时以自身为中心 8.2 格造成魔法伤害 10，并施加虚弱 5 秒。",
    ("xie_yue", "月刃回旋"): "物理回旋：掷出月刃再回旋，命中路径及落点 2.5 格内基础伤害 8 并击退。",
    ("xie_yue", "双月连斩"): "物理连斩：两段扇形斩击，第一段 72°、5.8 格基础伤害 6.5，第二段 96°、6.4 格基础伤害 6.5。",
    ("xie_yue", "月影步"): "物理突进：残影滑步切入，落点 3.4 格内基础伤害 8 并减速 2 秒。",
    ("xie_yue", "血月降临"): "【狂暴限定】魔法范围：月刃/血月连续坠落，每处 2.4 格基础伤害 5 并减速 2 秒；终结一击 8.0 格基础伤害 10，附加虚弱 5 秒。",
    ("yan", "炎爆弹"): "魔法范围：掷出炎爆弹，落点 3.6 格内基础伤害 8。",
    ("yan", "熔岩喷发"): "魔法范围：在目标周围引发多道熔岩喷发，主喷发 3.6 格基础伤害 6，小喷发 2.2 格基础伤害 5。",
    ("yan", "烈焰风暴"): "魔法持续范围：原地旋转引导，4.4 格范围内每轮基础伤害 2.4；多段伤害，需尽快离开风暴范围。",
    ("yan", "火焰领主·真身"): "【狂暴限定】自身强化 12 秒（力量 II + 抗性 II），同时以自身为中心 8.6 格造成魔法伤害 11。",
    ("gu_rong", "骨刺地突"): "物理直线：骨刺沿目标方向破土，4.4 格宽直线内基础伤害 9，击退并减速 2.5 秒。",
    ("gu_rong", "骨龙摆尾"): "物理范围：自身周围 8.6 格内基础伤害 10，击退并施加虚弱 3 秒。",
    ("gu_rong", "骨龙咆哮"): "物理扇形：正前方 62°、11 格内基础伤害 7，击退并施加虚弱 5 秒 + 减速 3 秒。",
    ("gu_rong", "万骨穿心"): "物理范围：在目标周围连续落下多轮骨刺，每轮 2.0 格内基础伤害 4.5；看准地面预警圈连续走位。",
    ("tang_hao", "乱披风锤法"): "物理连击：连续多段扇形锤击，每段 66°、5.8 格内基础伤害 4.5，共 66 tick 连打。",
    ("tang_hao", "大须弥锤"): "物理范围：蓄力重锤，落点 6.2 格内基础伤害 16，重击击退并施加减速 II 4 秒；5.2 格预警圈。",
    ("tang_hao", "昊天护体"): "自身强化：10 秒内获得抗性 II、伤害吸收 II、力量 II，不直接造成伤害。",
    ("tang_hao", "锤震山河"): "物理范围：以自身为中心 9.4 格内基础伤害 11，重击击退并施加减速 II 4 秒；8.0 格预警圈。",
    ("bo_sai_xi", "海神三叉戟"): "魔法直线：三叉戟刺出，2.8 格宽直线内基础伤害 10，击退并减速 2 秒。",
    ("bo_sai_xi", "潮汐巨浪"): "魔法范围：召唤多道潮汐巨浪推进，每道 3.3 格内基础伤害 7，施加减速 II 3 秒。",
    ("bo_sai_xi", "海神之光"): "魔法范围：圣光落于目标处，3.4 格内基础伤害 11，并施加虚弱 3 秒；3.2 格预警圈。",
    ("bo_sai_xi", "沧海领域"): "魔法持续领域：自身周围展开 8.2 格领域，领域内每轮基础伤害 3.4 并减速 3 秒，持续约 4 秒。",
    ("tang_chen", "修罗斩"): "物理直线：血色剑气斩出，3.0 格宽直线内基础伤害 10，击退并施加凋零 2 秒。",
    ("tang_chen", "杀神领域"): "物理持续范围：在目标周围连续爆发多道杀戮剑气，每道 2.3 格内基础伤害 5.5，附加凋零 3 秒。",
    ("tang_chen", "血色三连斩"): "物理连斩：连续三段扇形斩击，每段 74°、6.0 格内基础伤害 5.5，附加凋零 1.5 秒。",
    ("tang_chen", "修罗真身"): "【狂暴限定】自身强化 14 秒（力量 II + 速度 II + 抗性 II），并连续释放多道 2.2 格范围魔法斩击（基础伤害 4.5，凋零 2 秒），终结一击 9.6 格基础伤害 12，附加凋零 4 秒 + 虚弱 4 秒。",
    ("tang_san", "蓝银囚笼"): "魔法控制：目标处蓝银囚笼 3.6 格内基础伤害 6 并施加减速 III 4 秒；随后追加 3.4 格基础伤害 3.5、减速 II 2 秒。",
    ("tang_san", "八蛛矛"): "物理范围：八蛛矛刺入地面，5.8 格内基础伤害 9.5，击退并施加中毒 II 4 秒 + 减速 2 秒。",
    ("tang_san", "乱披风·昊天之锤"): "物理范围：昊天之锤砸向目标，3.3 格内基础伤害 10，击退并减速 2 秒。",
    ("tang_san", "紫极神光"): "魔法直线：紫极神光贯穿目标，2.4 格宽直线内基础伤害 11，附加失明 3 秒。",
    ("bi_dong", "死亡蛛网"): "魔法控制：目标处蛛网 3.4 格内基础伤害 6，施加减速 III 4 秒 + 中毒 4 秒。",
    ("bi_dong", "蛛皇毒刃"): "物理突进：突进挥刃，正前方 72°、5.8 格内基础伤害 6.5，附加中毒 II 2.5 秒。",
    ("bi_dong", "空间撕裂"): "魔法范围：在目标周围连续撕开空间裂隙，每处 2.8 格内基础伤害 7.5，附加反胃 3 秒 + 虚弱 3 秒。",
    ("bi_dong", "死亡蛛皇·真身"): "【狂暴限定】自身强化 14 秒（力量 II + 速度 II + 抗性 II），并连续释放 8.6 格范围魔法伤害 9（中毒 II 5 秒 + 减速 II 3 秒）与 9.8 格范围魔法伤害 8（中毒 II 4 秒）。",
    ("bi_dong", "教皇审判"): "魔法审判：目标处落下审判光柱 2.4 格内基础伤害 6.5，附加虚弱 3 秒；随后追加 6.6 格基础伤害 8、减速 II 3 秒。",
}
for key, bd in boss_defs.items():
    for sk in bd["skills"]:
        assert (key, sk["name"]) in BS, f"missing boss skill desc {key}/{sk['name']}"

# ====================== 组装文档 ======================
L = []
A = L.append

A("# 《斗罗大陆》V1.2.5 完整说明文档")
A("")
A("> 对应整合包：**渐渐的斗罗之旅 V1.2.5 测试版** ｜ 模组 **mod 1.12.0** ｜ 数据包 **v34（Boss 血量 ×25）** ｜ 更新日期：2026-12-22")
A("> 本文档包含：V1.2.5 更新说明、16 武魂 × 10 魂技完整说明（共 160 条）、13 位 Boss 血量与魂技说明、完整作弊指令大全。")
A("")

# ---- 一、V1.2.5 更新 ----
A("## 一、V1.2.5 更新内容")
A("")
A("### 1. Boss 血量提升至原先的 25 倍")
A("")
A("- 13 位 Boss 的基础血量全部提升为原先的 **25 倍**，`spawn_*.mcfunction`（剧情/挑战入口）与 `do_*.mcfunction`（强制召唤）两条路径的 `generic.max_health` 与初始 `Health` 均已同步修改。")
A("- 破解原版血量属性上限：原版 1.20.1 的 `generic.max_health` 硬上限为 **1024**，会截断高血量 Boss；新增 `ClampedEntityAttributeMixin` 将该属性上限放宽至 **65536**，随 `douluo-ui-1.12.0.jar` 生效，其余属性不受影响。")
A("- 实测校验：直接召唤 23000 血 Ravager 后读取到 `Health=23000.0`、`Max Health=23000.0`，上限放宽已生效；血量最高的唐晨（27500）仍在 65536 上限内。")
A("")
A("| Boss | 原血量 | V1.2.5 血量（×25） |")
A("|---|---|---|")
for key in boss_order:
    sp = spawns[key]
    A(f"| {sp['name']} | {sp['hp'] / 25:g} | **{sp['hp']:g}** |")
A("")
A("### 2. 饱食度永远保持满值（v34 起）")
A("")
A("- 进入游戏后，玩家的**饱食度恒为 20（满鸡腿）**、**饱和度恒为 20**、**消耗度恒为 0**。")
A("- 奔跑、跳跃、冲刺、攻击、自然回血、受到饥饿效果、吃腐肉/蜘蛛眼、喝被判定的劣质食物等任何途径都无法降低饱食度，也无法累积消耗度。")
A("- 旧存档若原本饱食度不满，进服后的第一个 tick 会自动补满，HUD 鸡腿图标保持全满；自然生命恢复不受影响（饱食度 ≥ 18 照常回血）。")
A("- 该效果由服务端 + 客户端通用 Mixin（`HungerManagerMixin`）实现，不依赖药水效果，不占用状态效果栏、不显示药水图标，也不会被牛奶清除。")
A("")
A("### 3. 性能优化（v34 起）")
A("")
A("服务端与数据包在不改变玩法、特效和数值的前提下做了以下节流：")
A("")
A("| 优化项 | 优化前 | 优化后 | 效果 |")
A("|---|---|---|---|")
A("| Boss 战场 `arena_tick` | 每 tick 固定 11 条命令（含 2 次全场 Boss 实体查询） | 仅在 `#arena dl_arena_busy=1` 时执行；战场空闲时只做 1 条阶段复位 | 非 Boss 战期间战场模块零实体查询，整服每 tick 少 11 条命令 |")
A("| 武魂模型/旧特效清理 | `wuhun/tick` 每 tick 对主世界/杀戮之都/斗场做 9 条全维度 `item_display` 查询（180 条/秒） | 迁到 `wuhun/cleanup` 每秒执行一次 | 清理开销降低约 95%，模型跟随仍每 tick 平滑更新 |")
A("| 剧情/NPC 靠近扫描 `story/scan` | 每 tick 每名玩家执行 29 条命令（580 条/秒/人） | 每 5 tick 执行一次（0.25 秒内必刷新） | 每名玩家少 464 条命令/秒，靠近对话几乎无感延迟 |")
A("| 魂师面板数值包（`douluoui:stats`） | 每 5 tick 每名玩家无条件发送 35 个 int | 缓存上次数值，仅变化时发送 | 挂机/跑图时 4 包/秒 → 0 包/秒，联机与客户端 HUD 开销更低 |")
A("| Boss 血条同步包 | 每 10 tick 每名玩家无条件发送 | 仅在最近 Boss 的实体 id 或名字变化时发送 | 非战斗/持续战斗中避免重复包 |")
A("| 荣耀封号表同步 | 每 20 tick 向所有 UI 客户端广播整张表 | 缓存每名玩家已收到的签名，称号变化/新玩家进服才发 | 无人变更封号时 1 包/秒 → 0 包/秒；改名/进出仍即时同步 |")
A("")
A("> 说明：以上为按函数/代码路径折算的命令与数据包数量；战斗时的魂技演出、粒子、3D 精模、方块破坏与 160 魂技数值均未削弱。")
A("")
A("### 4. 验证结果（v34）")
A("")
A("- 服务端探针 T0（饱食度）：普通状态 20/20.0/0.0；施加 **饥饿 255 级** 3 秒后仍为 20/20.0/0.0；用指令强设 `foodLevel=2, saturation=0` 后 1 秒内自动恢复 20/20.0/0.0；加速效果下同样保持不变。")
A("- 探针 T1（优化分支）：`dl_arena_busy=0` 时 `dl_arena_stage` 自动归 0；置 `busy=1` 且无人时下一 tick 自动复位为 0；手动执行 `story/scan`、`pvp/check`、`wuhun/cleanup` 均正常返回。")
A("- 探针 T2（魂技回归）：16 武魂 × 10 槽共 160 个魂技逐一触发，**160/160 蓝耗与冷却全部正确**，无缺失；日志中无函数加载、解析、命令报错与 Mixin 异常（仅有既有的离线认证超时日志）。")
A("")
A("### 5. 基础操作速览")
A("")
A("- `G`：召唤 / 收回武魂与魂环；`C`：打开 / 关闭魂师面板（魂技详情、封号、打坐）；`R`（长按）：10 槽魂技侧边栏，滚轮或数字键选择，松开释放。")
A("- 数字键 `1~9、0`：直接释放第 1~10 魂技（可在按键设置改键）。")
A("- 第 5~9 魂技：需先吸收对应第 N 魂环并达到魂力门槛；第 10 魂技「神技」：吸满九环后自动解锁。")
A("- 魂技蓝耗（8/12/18/30/36/44/52/62/78/100）与冷却（2/4/6/10/14/17/20/24/30/40 秒）按槽位递增；C 面板与详情弹窗伤害显示为**单次命中最高一段**（与 1.20.1 受击无敌帧下的实战单目标伤害一致）。")
A("")

# ---- 二、武魂魂技 ----
A("## 二、16 武魂 × 10 魂技完整说明（共 160 条）")
A("")
A("> 表中「效果」与游戏内 C 面板同源，由 160 个魂技函数实际参数解析生成；伤害为未乘魂师面板倍率、魂环年份倍率前的基础值。「单次命中最高一段」是 1.20.1 同一 tick 多次受击只结算最高一段后的真实有效伤害。")
A("")
A("### 武魂总览")
A("")
A("| 编号 | 武魂 | 定位 | 属性 | 武魂简介 |")
A("|---|---|---|---|---|")
for w in DD.WUHUN:
    key = f"{w['id']}_1"
    elem = descs[key][0].split("｜")[0].replace("属性·", "")
    A(f"| {w['id']} | {w['name']} | {DIR_NAME[w.get('dir', 1)]} | {elem} | {w.get('desc', '')} |")
A("")

for w in DD.WUHUN:
    wid = w["id"]
    elem = descs[f"{wid}_1"][0].split("｜")[0].replace("属性·", "")
    A(f"### {wid}. {w['name']}（{DIR_NAME[w.get('dir', 1)]} · {elem}）")
    A("")
    A(f"> {w.get('desc', '')}")
    A("")
    A("| 槽位 | 魂技名称 | 蓝耗 | 冷却 | 效果（单次命中最高伤害 / 控制 / 增益 / 领域 / 位移） |")
    A("|---|---|---|---|---|")
    for s in range(1, 11):
        eff = "；".join(x.strip() for x in descs[f"{wid}_{s}"])
        A(f"| {s} | {w['skills'][s - 1]} | {COST[s]} | {CD_TICKS[s] // 20}s | {eff} |")
    A("")
    A("**魂技典故：**")
    A("")
    for s in range(1, 11):
        A(f"- **{s}·{w['skills'][s - 1]}**：{lore[wid][s - 1]}")
    A("")

# ---- 三、Boss ----
A("## 三、13 位 Boss 血量与魂技说明")
A("")
A("### Boss 总览")
A("")
A("| 序号 | Boss | 所在地点 | 挑战要求 | 原血量 | 25 倍血量 | 基础攻击 | 奖励 | 挑战入口 |")
A("|---|---|---|---|---|---|---|---|---|")
for i, key in enumerate(boss_order, 1):
    sp = spawns[key]
    ch = challenges[sp["name"]]
    hp = f"{sp['hp']:g}"
    hp_orig = f"{sp['hp'] / 25:g}"
    atk = f"{sp['atk']:g}"
    A(f"| {i} | {sp['name']} | {ch['loc']} | {ch['req']} | {hp_orig} | **{hp}** | {atk} | {ch['reward']} | `/trigger dl_trigger set {ch['trigger']}` |")
A("")
A("**通用机制：**")
A("")
A("- Boss 进入战场后有 20 tick 准备 + 70 tick 保护期，期间不会出手；Boss 顶部会显示固定血条、名字与伤害数值。")
A("- Boss 生命以下表生成函数中的 `generic.max_health` 为准（V1.2.5 已统一为原血量 ×25）；基础攻击为 `generic.attack_damage`（实际伤害受玩家护甲、抗性效果影响）。")
A("- **狂暴阶段**：Boss 生命降至 35% 及以下时进入狂暴（若正在施法，则等当前技能结束），所有技能冷却缩短为原来的 **72%**，并解锁标有【狂暴限定】的专属魂技。")
A("- 「冷却」「总时长」「射程」均取自 `BossSkillManager` 的真实技能配置；「射程」为开始选招的最近~最远距离（格），不是技能命中半径，命中范围见效果说明。")
A("")

for i, key in enumerate(boss_order, 1):
    sp = spawns[key]
    bd = boss_defs[key]
    ch = challenges[sp["name"]]
    A(f"### {i}. {sp['name']}")
    A("")
    A(f"- **所在地点**：{ch['loc']} ｜ **挑战要求**：{ch['req']}")
    A(f"- **挑战入口**：`/trigger dl_trigger set {ch['trigger']}` ｜ **强制召唤**：`/function douluo:gameplay/boss/do_{key}`")
    A(f"- **讨伐奖励**：{ch['reward']}")
    A(f"- **当前属性**：生命 **{sp['hp']:g}**（原 {sp['hp'] / 25:g} × 25） ｜ 攻击 **{sp['atk']:g}** ｜ 移速 **{sp['spd']:g}** ｜ 抗击退 **{sp['kb']:g}**")
    A(f"- **狂暴机制**：生命 ≤ 35% 进入狂暴，全技能冷却 ×0.72" + ("；解锁【" + "、".join(sk["name"] for sk in bd["skills"] if sk["enrage"]) + "】" if any(sk["enrage"] for sk in bd["skills"]) else "（无专属狂暴技）") + "。")
    A("")
    A("| 技能 | 类型 | 冷却 | 总时长 | 射程 | 效果说明 |")
    A("|---|---|---|---|---|---|")
    for sk in bd["skills"]:
        rng = f"{sk['min']:g}~{sk['max']:g} 格"
        typ = "狂暴限定" if sk["enrage"] else "常规"
        A(f"| **{sk['name']}** | {typ} | {sk['cd']:g}s | {sk['total']}t（{sk['total'] / 20:.1f}s） | {rng} | {BS[(key, sk['name'])]} |")
    A("")

# ---- 四、作弊指令 ----
A("## 四、作弊指令大全")
A("")
A("> 以下内容与游戏内「玩法说明 → 作弊指令大全」9 页完全同步，包含全部数据包函数、`/trigger dl_trigger`、计分板与模组指令；点击游戏内对应条目可直接执行。")
A("")
cheat = CHEAT_MD.read_text(encoding="utf-8").strip().splitlines()
for line in cheat:
    if line.startswith("#"):
        A("##" + line)
    else:
        A(line)
A("")

doc = "\n".join(L).rstrip() + "\n"
OUT.write_text(doc, encoding="utf-8", newline="\n")
OUT_DIST.write_text(doc, encoding="utf-8", newline="\n")
print("written", OUT, len(doc), "chars", len(L), "lines")
print("bosses:", len(boss_order), "boss skills:", total_boss_skills, "wuhun skills:", len(descs))

# ====================== 更新主玩法说明 / 启动说明 ======================
MD = DIST / "斗罗大陆_V1.20玩法说明.md"
md = MD.read_text(encoding="utf-8")
md = md.replace("本文件对应 V1.20 测试版（mod 1.10.0）", "本文件对应 V1.20 测试版（mod 1.11.0 / 数据包 v34）", 1)
md = md.replace("本文件对应 V1.20 测试版（mod 1.11.0 / 数据包 v34）", "本文件对应 V1.20 测试版（mod 1.12.0 / 数据包 v34 · Boss 血量 ×25）", 1)
v34_md = """### v34 饱食度常满与性能优化（mod 1.11.0 / 数据包 v34）

1. **饱食度永远满值**：服务端 + 客户端通用 Mixin（`HungerManagerMixin`）锁定饱食度 20、饱和度 20、消耗度 0；奔跑、跳跃、攻击、自然回血、饥饿效果、腐肉等均不会降低饱食度；旧存档低饱食度进服自动补满，不占药水效果栏，也不会被牛奶清除；自然回血照常生效。
2. **数据包 tick 节流**：Boss 战场 `arena_tick` 仅在 `#arena dl_arena_busy=1` 时执行（空闲时每 tick 少 11 条命令、2 次全场 Boss 查询）；武魂模型/旧特效清理从每 tick 9 条全维度查询改为每秒 1 次（-95%）；靠近 NPC/剧情扫描 `story/scan` 由每 tick（29 条命令）改为每 5 tick 一次（-80%，提示延迟 ≤0.25 秒）；模型跟随与魂技演出仍每 tick 正常更新。
3. **同步包差分缓存**：魂师面板数值包（每 5 tick 35 个 int）、Boss 血条包（每 10 tick）、荣耀封号表（每 20 tick）均改为「值变化才发送」，挂机/跑图时重复包降为 0，称号变更/新玩家进服/重连仍即时同步。
4. **验证**：服务端探针确认——饥饿 255 级 3 秒、强设 foodLevel=2/saturation=0 后 1 秒内、加速状态下，饱食度/饱和度/消耗度均保持 20/20.0/0.0；`dl_arena_busy=0` 时阶段自动归 0，`busy=1` 无人时自动复位；160/160 魂技蓝耗与冷却全部通过；无函数加载、解析、命令与 Mixin 报错。
5. 完整独立说明文档见整合包根目录《斗罗大陆_V1.2.5完整说明文档.md》（含 16 武魂 × 10 魂技全部 160 条说明、13 位 Boss 血量与魂技、全部作弊指令）。

"""
v125_md = f"""### V1.2.5 Boss 血量 ×25（mod 1.12.0 / 数据包 v34）

1. **13 位 Boss 血量全部提升至原先的 25 倍**：`spawn_*.mcfunction`（剧情/挑战入口）与 `do_*.mcfunction`（强制召唤）两条路径的 `generic.max_health` 与初始 `Health` 同步修改。

| Boss | 原血量 | V1.2.5 血量（×25） |
|---|---|---|
""" + "\n".join(f"| {spawns[k]['name']} | {spawns[k]['hp'] / 25:g} | **{spawns[k]['hp']:g}** |" for k in boss_order) + """

2. **突破原版血量属性上限**：原版 1.20.1 的 `generic.max_health` 硬上限为 1024，会截断高血量 Boss；新增 `ClampedEntityAttributeMixin` 将该属性上限放宽至 **65536**（随 `douluo-ui-1.12.0.jar` 生效），其余属性不受影响。实测直接召唤 23000 血 Ravager，读取 `Health=23000.0`、`Max Health=23000.0`，上限放宽生效。
3. 完整独立说明文档见整合包根目录《斗罗大陆_V1.2.5完整说明文档.md》（含 16 武魂 × 10 魂技全部 160 条说明、13 位 Boss 血量与魂技、全部作弊指令）。

"""
if "### v34 饱食度常满与性能优化" not in md:
    anchor = "### v33 十重魂技强度曲线"
    assert anchor in md
    md = md.replace(anchor, v34_md + anchor, 1)
if "### V1.2.5 Boss 血量 ×25" not in md:
    anchor = "### v34 饱食度常满与性能优化"
    assert anchor in md
    md = md.replace(anchor, v125_md + anchor, 1)
MD.write_text(md, encoding="utf-8", newline="\n")

TXT = DIST / "启动与联机说明.txt"
t = TXT.read_text(encoding="utf-8")
if "十二、v34 饱食度常满与性能优化" not in t:
    add = """

十二、v34 饱食度常满与性能优化（mod 1.11.0 / 数据包 v34）
1. 饱食度永远满值：饱食度恒 20、饱和度恒 20、消耗度恒 0，奔跑/跳跃/战斗/自然回血/饥饿效果/腐肉都不会降低；旧存档进服自动补满；不占药水效果栏、不会被牛奶清除
2. 性能优化：Boss 战场空闲时不再每 tick 查询实体（arena_tick 仅在占用时运行）；武魂模型清理改为每秒 1 次；NPC 剧情扫描由每 tick 改为每 5 tick（0.25 秒内刷新）；魂师面板/Boss 血条/封号表同步包均改为「值变化才发送」，挂机时重复包为 0；魂技、粒子、3D 精模与方块破坏不变
3. 服务端探针验证：饱食度/饱和度/消耗度在饥饿 255 级与强制低值下保持 20/20.0/0.0；160/160 魂技蓝耗冷却全部通过；无数据包/函数/Mixin 报错
4. 整合包根目录新增《斗罗大陆_V1.2.5完整说明文档.md》：含 16 武魂×10 魂技全部 160 条说明、13 位 Boss 血量与魂技说明、全部作弊指令
"""
    t = t.rstrip("\n") + add
if "十三、V1.2.5 Boss 血量 ×25" not in t:
    add125 = """

十三、V1.2.5 Boss 血量 ×25（mod 1.12.0 / 数据包 v34）
1. 13 位 Boss 血量全部提升为原先的 25 倍（泰坦巨猿 8500、天青牛蟒 9000、冰碧帝皇蝎 11500、深海魔鲸王 14000、胡列娜 7000、邪月 7500、焱 6500、古榕 13000、唐昊 18000、波塞西 21500、唐晨 27500、唐三 10500、比比东 23000）；spawn 与 do 两条召唤路径的 max_health 与初始 Health 已同步
2. 新增 ClampedEntityAttributeMixin 将原版 generic.max_health 硬上限 1024 放宽至 65536（douluo-ui-1.12.0.jar），其余属性不变；实测 23000 血 Ravager 可正常保持
3. 整合包根目录新增《斗罗大陆_V1.2.5完整说明文档.md》：包含 16 武魂×10 魂技全部 160 条说明、13 位 Boss 当前血量与魂技说明、全部作弊指令
"""
    t = t.rstrip("\n") + add125
TXT.write_text(t, encoding="utf-8", newline="\n")
print("updated gameplay md & launch txt")