# -*- coding: utf-8 -*-
"""Generate v16 gameplay manual from v15 manual with accurate v16 changes."""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
src = (ROOT / "斗罗大陆_v15玩法说明.md").read_text(encoding="utf-8")
s = src


def rep(old, new, count=-1):
    global s
    assert old in s, "NOT FOUND: " + old[:100]
    s = s.replace(old, new, count)


# ---------- 封面 / 版本 ----------
rep("# 《斗罗大陆》v15 玩法说明（含完整作弊指令）", "# 《斗罗大陆》v16 玩法说明（含完整作弊指令）")
rep(
    "> 本文在 v14 玩法说明基础上，对应 v15 试玩反馈的 6 类问题逐条重做：第一人称武魂附体遮挡（取消印记，改为 G 键一键召唤/变身/手持武器）、中心湖天青牛蟒模型错成六翼天使且 Boss 战瞬赢、六翼天使紫教皇/金天使两套模型错位、魂兽密度不足且缺少实体碰撞体积、天青牛蟒/泰坦巨猿体型放大到 20 格以上、侧边栏魂技名称与自身武魂错位；并整理全部可用的斗罗大陆作弊指令，每条都注明作用。",
    "> 本文在 v15 玩法说明基础上，对应 v16 实机反馈的 3 类问题逐条修复：开启武魂（六翼天使等）变身后自己/别人都看不见模型、主世界中心湖泰坦巨猿/天青牛蟒仍显示成紫色教皇且有三份重复模型、进入 Boss 战场后长按 R 被传回主世界且 Boss 原地转圈/不攻击/玩家打不到/无实体体积；并保留 v15/v14/v13 全部玩法与**完整作弊指令，每条都注明作用**。",
)
rep("> 模组版本：`douluo-ui-1.5.0.jar`（服务端玩法模组 + 客户端 UI 模组已合并）。",
    "> 模组版本：`douluo-ui-1.6.0.jar`（服务端玩法模组 + 客户端 UI 模组已合并）。")

# ---------- 一、v16 重点修复一览 ----------
start = s.index("## 一、v15 重点修复一览（对应本轮试玩反馈 6 条）")
end = s.index("## 二、按键与基础操作", start)
new_sec1 = """## 一、v16 重点修复一览（对应本轮实机反馈 3 条）

| # | 实机反馈的问题 | v16 的修复结果 |
|---|---|---|
| 1 | 开启武魂后六翼天使形态变成透明的，自己看不见、别人也看不见 | **根因**：中心湖 `ensure_titan_ape` / `ensure_azure_bull_python` 每秒执行的清理里包含 `kill @e[type=minecraft:item_display,tag=dl_wuhun_model,...]`（48 格内），把玩家的变身模型当残影杀掉了；玩家本体又处于隐身状态 → 模型消失即“全透明”。**修复**：删除所有对 `dl_wuhun_model` 的误杀（连同 `migrate_v14_giants` 内的同类行）；变身模型全部加 `dl_v15` 标签；`wuhun/tick` 改为只清理**远离任何已变身玩家 6 格**的孤儿模型（多人联机不再误杀队友模型），并在 5 格内模型缺失时自动补回。现在自己/队友都能看到完整变身模型，第一人称仍隐藏贴身模型所以不挡视野。 |
| 2 | 主世界中心湖泰坦巨猿/天青牛蟒仍显示成紫色教皇，且有三份重复模型 | **根因**：旧存档中心湖有 3 份重复的 `dl_story_model_titan_ape`/`azure_bull_python`，CMD 仍是旧编号 7020/7021；`load` 每次重载又调用 `world_story_npcs` 继续叠加；仅“保留最近一份”可能留下旧 CMD 模型。**修复**：`load` 不再调用 `world_story_npcs`；`story/dedupe_giants_load` 与每次 `ensure_*` 对 marker/模型/名牌去重（只留 1 份），并把幸存模型的 `CustomModelData` 强制校正为 **4001/4002**、`scale` 校正为 17.5；剧情 NPC 表也改用 4001/4002，与 Boss 战场使用**完全同一套 `boss_1`/`boss_2` S 级巨兽模型**（44/47 个立方元素，高约 21.2/21.0 格），旧 7020/7021 编号不再使用。 |
| 3 | 进 Boss 战场后长按 R 直接被传回主世界；Boss 原地转圈不攻击；玩家打不到它；没有实体体积 | **根因一（被传回）**：正式存档难度是和平（Peaceful），所有 Monster 类魂兽/Boss 载体被原版瞬间清除，`arena_arm_dispatch` 找不到 Boss → 连续重试失败后 `arena_abort` 把玩家传回主世界，看起来像“长按 R 退出”。**修复**：数据包 `load` 与每秒 `second_tick` 执行 `difficulty normal`，模组 1.6.0 在服务端 tick 再独立兜底：发现和平难度立刻改回普通（手动切和平也会下一 tick 自动恢复）；`arena_retry` 重试上限由 4 提到 8，避免偶发加载慢就取消挑战。**根因二（原地转圈）**：`models_tick` 对每个 Boss 模型每 tick 执行 `tp ... ~1.6 ~`，在载体朝向基础上再加 90° 狂转；**修复**：改为 `tp @e[item_display,tag=dl_boss_model_<key>] ~ ~<dy> ~ ~ ~`，模型只同步载体朝向、不再自转。**根因三（没体积/打不到/不攻击）**：泰坦巨猿/天青牛蟒原用劫掠兽载体，碰撞箱仅 1.95×2.2 格，远小于 21 格模型且 `NoAI` 不会动；**修复**：两只巨兽改用 `minecraft:magma_cube` + `Size:40`，碰撞箱约 **20.8×20.8×20.8 格**（完整覆盖巨兽模型，玩家能真实碰撞、近战能打到）；`arena_tick` 每 tick 让它们面向玩家、距离 >13 格时缓慢逼近，15 格内触发巨兽攻击伤害；其余 11 位 Boss 去掉 `NoAI` 恢复原生 AI，会主动追击并攻击玩家；R 键侧边栏在 Boss 战场照常可用。 |

> v15/v14/v13 的修复全部保留：取消武魂印记改为 G 键一键召唤/变身/手持武器、16 武魂 × 4 独有魂技与专属配色音效模型、吸收一枚魂环只增一环、每 10 级必须吸环才能突破等级上限与修为曲线递增、玄天功修炼 +5/冷却 2 秒、26 位常驻剧情 NPC 与 13 位 Boss 独立战场维度（禁破坏方块）、方可梦式左侧 10 栏魂技侧边栏、高密度魂兽生态（森林 110、极北 50、野外 42，含真实碰撞体积）、杀戮之都 NPC/三档竞技场/任务指引。

---

"""
s = s[:start] + new_sec1 + s[end:]

# ---------- 三、魂兽生态 ----------
rep("## 三、魂兽生态与 S 级 3D 精模（v15 高密度 + 实体体积）",
    "## 三、魂兽生态与 S 级 3D 精模（v15 高密度 + 实体体积，v16 和平难度兜底）")
rep("- **猎魂令**仍可在猎魂森林、星斗大森林、落日森林、皇家狩猎场、极北之地主动召唤对应等级魂兽；但已不再是遇见魂兽的唯一方式，野外/森林本身就会大量出现。",
    "- **猎魂令**仍可在猎魂森林、星斗大森林、落日森林、皇家狩猎场、极北之地主动召唤对应等级魂兽；但已不再是遇见魂兽的唯一方式，野外/森林本身就会大量出现。\n- **v16 和平难度兜底（很重要）**：全部魂兽与 Boss 载体都属于原版 `Monster` 类，和平难度下会被系统瞬间清除，导致森林里“一只魂兽都没有”、Boss 战场找不到 Boss。v16 在数据包 `load`、每秒全局 tick 与模组服务端 tick 三处自动执行/维持**普通难度**；即使你在设置里手动切到和平，下一 tick 也会自动改回普通。想保留魂兽与 Boss，请不要再手动切和平。")

# ---------- 四、中心湖巨兽与 Boss 战场 ----------
rep("> **v15 中心湖巨兽**：泰坦巨猿 `(1984, 75, 422)`、天青牛蟒 `(1984, 74, 442)` 均在中心湖东岸开阔地，模型 `scale = 17.5`、`view_range = 128`；按模型包围盒自动计算垂直偏移（名牌位于模型顶端上方），泰坦巨猿约 **21.2 格**、天青牛蟒约 **21.0 格** 高。旧存档遗留的 `dl_sx_model` / `dl_zhen_model` / `dl_wuhun_model` 或没有 `dl_v15` 标签的展示实体（包括湖岸错显示成六翼天使的残影）会在每次 `ensure_titan_ape` / `ensure_azure_bull_python` 执行时被自动清除，随后重建唯一正确的 `dl_v15` 巨兽模型，无需删档。",
    "> **v16 中心湖巨兽（统一模型 + 去重）**：泰坦巨猿 `(1984, 75, 422)`、天青牛蟒 `(1984, 74, 442)` 均在中心湖东岸开阔地，模型 `scale = 17.5`、`view_range = 128`；泰坦巨猿约 **21.2 格**、天青牛蟒约 **21.0 格** 高。两只巨兽的模型 CMD 统一为 **4001 / 4002**（与 Boss 战场完全同一套 `boss_1` / `boss_2` 模型），每次靠近 48 格触发 `ensure_titan_ape` / `ensure_azure_bull_python` 时：① 对 marker、模型、名牌分别去重，只保留离标准坐标最近的一份并删除多余副本；② 把幸存模型的 `CustomModelData` 与 `scale` 强制校正为 4001/4002、17.5；③ 清理旧残影时**只清 `dl_sx_model` / `dl_zhen_model` / 旧版 `dl_story_model`（无 `dl_v15`）**，不再清除 `dl_wuhun_model`，不会再把玩家的变身武魂模型杀掉。旧存档无需删档，读档后自动修复。")

rep("3. **v15 防瞬赢状态机**：进入后先 `arena_reset` 清场并进入准备阶段（stage 1，20 tick）→ 下一阶段才在 14.5 格处生成 Boss/锚点/模型（stage 2，70 tick 保护期）→ 保护期结束确认 Boss 已加载后给锚点打 `dl_boss_armed_<key>`（stage 3 正式开战）。`check_victory` 必须同时满足「存在带 armed 标签的锚点」与「Boss 已死亡」，因此传送后同 tick 实体尚未加载、或 Boss 被瞬间清掉都不会误判胜利；正常击败后参战玩家各自领奖并自动传送回对应 NPC 处（泰坦巨猿/天青牛蟒返回中心湖观景落点 `(1966, 71, 422)`，面向巨兽）。",
    "3. **v15 防瞬赢状态机（v16 增强重试）**：进入后先 `arena_reset` 清场并进入准备阶段（stage 1，20 tick）→ 下一阶段才在 14.5 格处生成 Boss/锚点/模型（stage 2，70 tick 保护期）→ 保护期结束确认 Boss 已加载后给锚点打 `dl_boss_armed_<key>`（stage 3 正式开战）。`check_victory` 必须同时满足「存在带 armed 标签的锚点」与「Boss 已死亡」，因此传送后同 tick 实体尚未加载、或 Boss 被瞬间清掉都不会误判胜利；正常击败后参战玩家各自领奖并自动传送回对应 NPC 处（泰坦巨猿/天青牛蟒返回中心湖观景落点 `(1966, 71, 422)`，面向巨兽）。v16 起如果 Boss 生成后未稳定锚定，`arena_retry` 最多连续重试 **8 次**（原 4 次）才取消并传送回主世界；加上和平难度已自动恢复普通，正常不会再出现“进去约 5 秒就被传回主世界”的情况。")
rep("6. 战场内整个 `douluo:boss_arena` 维度由模组拦截方块破坏与放置，魂技也不破坏地形；Boss 本体为 `NoAI` 血条载体，不会拆方块。",
    "6. **v16 真实可战斗的 Boss 实体**：整个 `douluo:boss_arena` 维度由模组拦截方块破坏与放置，魂技也不破坏地形，**任何人都不能破坏/放置战场方块**。Boss 不再是无碰撞的展示体：\n   - **泰坦巨猿 / 天青牛蟒**：载体为 `minecraft:magma_cube`，`Size:40`，碰撞箱约 **20.8×20.8×20.8 格**，完整覆盖 21 格巨兽模型；设为 `NoAI` 防止岩浆怪乱跳/分裂，由 `arena_tick` 每 tick 驱动——始终面向玩家，距离 >13 格时以每 tick 0.10 格缓慢逼近玩家，靠近后停留在玩家近战距离内；泰坦巨猿在 15 格内额外造成 5 点巨力拍击伤害，天青牛蟒保留范围雷击伤害。玩家普通攻击/魂技可直接命中这个巨大碰撞箱。\n   - **其余 11 位 Boss**：全部去掉 `NoAI`，使用 `Ravager` / `Witch` / `Vindicator` / `Blaze` / `Stray` / `Evoker` / `WitherSkeleton` / `ElderGuardian` 原生 AI，会主动追击并攻击玩家，可被击退、可被正常击杀。\n   - **模型不再自转**：`models_tick` 只把模型位置/朝向同步到载体（`~ ~<dy> ~ ~ ~`），不再叠加每 tick 90° 的 `~1.6` 旋转；Boss 只会随载体自然转向。")

# ---------- 九、武魂变身可见性 ----------
rep("- **武魂真身**：即第四魂技（各武魂 5.1 表第四列），吸满第四魂环后按 `4` 或在侧边栏选择释放；不再有独立的 `Shift + 右键` 真身按键、`possess/start` 或 `zhen/start` 指令；旧指令名 `possess/on`、`zhen/on` 仅作为「等同按 G」的兼容入口，`possess/end`、`zhen/end` 等同收回武魂。",
    "- **武魂真身**：即第四魂技（各武魂 5.1 表第四列），吸满第四魂环后按 `4` 或在侧边栏选择释放；不再有独立的 `Shift + 右键` 真身按键、`possess/start` 或 `zhen/start` 指令；旧指令名 `possess/on`、`zhen/on` 仅作为「等同按 G」的兼容入口，`possess/end`、`zhen/end` 等同收回武魂。\n- **v16 变身可见性修复**：变身模型带 `dl_v15` 标签，中心湖巨兽的清理函数不再误杀 `dl_wuhun_model`；`wuhun/tick` 仅在模型距离所有已变身玩家都超过 6 格时才把它当孤儿清理，5 格内模型丢失会立刻自动补建；`wuhun/off` 按 10 格范围清除自己的模型。因此按 `G` 变身后，**自己（第三人称）与队友/其他玩家都能看到完整变身模型**；第一人称仍隐藏贴身模型，不会遮挡视野或穿模。若仍看不到，执行 `/function douluo:gameplay/wuhun/off` 再按 `G`，或 `/function douluo:gameplay/wuhun/model_dispatch` 强制重建。")

# ---------- 十、作弊指令 ----------
rep("## 十、作弊指令大全（每条注明用途 · v15 校对）", "## 十、作弊指令大全（每条注明用途 · v16 校对）")
rep("> 本章列出整合包内所有玩家可直接输入的斗罗大陆相关作弊指令（数据包 `/function douluo:...`、`/trigger dl_trigger`、计分板与模组 `/douluo_beast`），每条都注明作用。v15 已删除已废弃的武魂印记补领 `items/refund/mark_1..16` 与 `possess/start`、`zhen/start`，请使用 `wuhun/on|off|toggle`；其余指令均已按 v15 数据包逐条核对存在。",
    "> 本章列出整合包内所有玩家可直接输入的斗罗大陆相关作弊指令（数据包 `/function douluo:...`、`/trigger dl_trigger`、计分板与模组 `/douluo_beast`），**每条都注明作用**。v15 已删除废弃的武魂印记补领 `items/refund/mark_1..16` 与 `possess/start`、`zhen/start`，请使用 `wuhun/on|off|toggle`；v16 新增剧情巨兽去重入口 `story/dedupe_giants_load`，并把 `/difficulty` 自动维持为普通（见 10.0）。其余指令均已按 v16 数据包逐条核对存在。")
rep("3. 本清单覆盖全部**玩家可直接使用的作弊入口**：武魂、等级、修为、魂环魂技、附体真身、物品补领、Boss、Boss 战场管理、传送、杀戮之都、NPC 修复、标签与计分板、魂兽模组命令。数据包内部每 tick 调用的 AI、模型、子技能函数（如 `ability_*`、`model_*`、`w*_s*`、`spawn_*` 的常规调用）不属于玩家作弊入口，已在对应管理项单独注明。",
    "3. 本清单覆盖全部**玩家可直接使用的作弊入口**：武魂、等级、修为、魂环魂技、武魂召唤/变身、物品补领、Boss、Boss 战场管理、传送、杀戮之都、NPC 修复、标签与计分板、魂兽模组命令。数据包内部每 tick 调用的 AI、模型、子技能函数（如 `ability_*`、`model_*`、`w*_s*`、`spawn_*` 的常规调用）不属于玩家作弊入口，已在对应管理项单独注明。\n4. **v16 难度提示**：不要手动把存档切到和平难度——模组与数据包会自动把它改回普通；若你确实需要和平，请先在模组配置/卸载模组前暂停游戏，否则下一 tick 就会恢复普通。控制台/聊天栏执行 `/difficulty` 可查看当前难度。")

rep("| `/function douluo:gameplay/story/ensure_<key>` | 补全缺失的指定剧情 NPC（`marker` + 精模 + 名牌；若已存在则不动）。`<key>` 即 4.1 表 26 个 key，例如 `/function douluo:gameplay/story/ensure_bi_dong`、`ensure_shalu_emcee`、`ensure_shalu_broker`、`ensure_shalu_guide`；中心湖巨兽可单独用 `ensure_titan_ape` / `ensure_azure_bull_python` 立即补回 |",
    "| `/function douluo:gameplay/story/ensure_<key>` | 补全/修复指定剧情 NPC（`marker` + 精模 + 名牌）：若同一 NPC 存在重复副本只保留离标准坐标最近的一份，并把幸存模型 CMD/缩放校正为标准值（中心湖双巨兽固定为 4001/4002、17.5）；缺失则补建。`<key>` 即 4.1 表 26 个 key，例如 `ensure_bi_dong`、`ensure_shalu_emcee`、`ensure_shalu_broker`、`ensure_shalu_guide`；中心湖巨兽可单独用 `ensure_titan_ape` / `ensure_azure_bull_python` 立即修复 |")
rep("| `/function douluo:gameplay/story/migrate_v14_giants` | 立即清理旧存档里没有 `dl_v14` 标签的旧版泰坦巨猿/天青牛蟒 marker、模型与名牌，保留 v15 的 17.5 倍巨兽（每秒自动调用，一般无需手动执行） |",
    "| `/function douluo:gameplay/story/migrate_v14_giants` | 清理旧存档里没有 `dl_v15` 标签的旧版泰坦巨猿/天青牛蟒 marker、模型与名牌，并清理旧 `dl_sx_model` / `dl_zhen_model` 残影；v16 起只在 `load` 时调用一次（不再每 20 tick 重复调用），也不会再误杀玩家武魂模型 |\n| `/function douluo:gameplay/story/dedupe_giants_load` | **v16 新增**：读档时对中心湖泰坦巨猿/天青牛蟒的 marker、模型、名牌去重（每组只保留最近 1 份），并把幸存模型 `CustomModelData`/`scale` 校正为 4001/4002、17.5；`load` 自动调用，也可手动执行修复重复模型 |")
rep("| `/function douluo:gameplay/story/ensure_titan_ape` / `ensure_azure_bull_python` | 立即重建中心湖双巨兽（scale 17.5，21 格高），并先清掉 48 格内所有非 `dl_v15` 的旧展示实体（含错显示成六翼天使的残影） |",
    "| `/function douluo:gameplay/story/ensure_titan_ape` / `ensure_azure_bull_python` | 立即修复中心湖双巨兽（scale 17.5，21 格高，CMD 4001/4002 与 Boss 战场同模型）：先去重并校正 CMD/缩放，再补建缺失项；只清理旧 `dl_sx_model`/`dl_zhen_model`/非 `dl_v15` 剧情模型，**不再清除 `dl_wuhun_model` 武魂变身模型** |")
rep("| `/function douluo:gameplay/setup/world_story_npcs` | 立即重建全部 26 位剧情 NPC 与中心湖巨兽（`load` 自动执行，卡住时可手动） |",
    "| `/function douluo:gameplay/setup/world_story_npcs` | 立即补全全部 26 位剧情 NPC 与中心湖巨兽（按 `unless entity` 只补缺失项；v16 起 `load` **不再自动调用**，日常由靠近 48 格的 `ensure_*` 与 `dedupe_giants_load` 维护，避免重复实体；卡住时可手动） |")
rep("| `/function douluo:gameplay/global/second_tick` | 调试：立刻执行一次每秒全局逻辑（悬赏结算、Boss 技能/胜利检测、NPC 补全、战场检查、非法环数修复；一般不用手动调） |",
    "| `/function douluo:gameplay/global/second_tick` | 调试：立刻执行一次每秒全局逻辑（强制 `difficulty normal`、悬赏结算、Boss 技能/胜利检测、NPC 补全与中心湖巨兽去重、战场检查、非法环数修复；一般不用手动调） |")

# ---------- 十二、常见问题 ----------
rep("## 十二、常见问题（v15）", "## 十二、常见问题（v16）")
rep("- **第一人称还被武魂遮挡**：确认替换了 v15 模组 `douluo-ui-1.5.0.jar`（旧 `1.4.0.jar` 已移除）并重启游戏；按 `G` 变身后玩家本体隐身、第一人称隐藏贴身武魂模型，只显示正常手持物品；`F5` 切第三人称可看到完整变身模型。旧版 `dl_sx_model`/`dl_zhen_model` 每秒自动清理，若还看到紫色教皇残影先 `/reload` 或重进存档。",
    "- **变身后自己/别人看不见（透明）**：v16 已修复中心湖清理函数误杀 `dl_wuhun_model` 的问题（v15 遗留），并改为只清理远离玩家 6 格的孤儿模型；请确认已替换 v16 数据包与 `douluo-ui-1.6.0.jar` 后重启游戏。按 `G` 变身后第一人称只隐藏贴身模型防遮挡，`F5` 切第三人称或由队友观察可看到完整金色六翼天使等变身模型；若仍异常，先 `/function douluo:gameplay/wuhun/off` 再按 `G`，或 `/function douluo:gameplay/wuhun/model_dispatch`。")
rep("- **中心湖巨兽很小、看不见，或湖岸显示成六翼天使**：v15 已将两只巨兽放大到 `scale 17.5`（泰坦巨猿约 21.2 格、天青牛蟒约 21.0 格），位于中心湖东岸 `(1984,75,422)` 与 `(1984,74,442)`；每次 ensure 会先清掉周围 48 格内所有没有 `dl_v15` 标签的旧展示实体（含旧六翼天使残影）再重建唯一模型。靠近 48 格自动补全，也可执行 `/function douluo:gameplay/story/ensure_titan_ape` 与 `ensure_azure_bull_python` 立即重建。",
    "- **中心湖巨兽显示成紫色教皇/有三份重复模型**：v16 已把中心湖双巨兽统一为与 Boss 战场相同的 `boss_1`/`boss_2` 模型（CMD 4001/4002，scale 17.5，高约 21.2/21.0 格），并在 `load` 与近距离 `ensure_*` 时自动去重、强制校正 CMD/缩放；旧 7020/7021 编号与 `world_story_npcs` 的重复召唤已从 `load` 移除。靠近中心湖 `(1984,75,422)` / `(1984,74,442)` 48 格内自动修复，也可手动执行 `/function douluo:gameplay/story/dedupe_giants_load`、`ensure_titan_ape`、`ensure_azure_bull_python`。")
rep("- **Boss 战场刚进去就直接赢了**：v15 已重写为状态机（清场 → 20 tick 准备 → 生成 Boss/锚点/模型 → 70 tick 保护期 → 检查 Boss 存活后打 `dl_boss_armed_<key>` 才允许胜利判定）。确认加载 v15 数据包；若旧存档卡在占用状态，执行 `/function douluo:gameplay/boss/arena_reset` 后重新对话挑战。",
    "- **Boss 战场刚进去就直接赢了 / 打完没赢**：状态机规则：清场 → 20 tick 准备 → 生成 Boss/锚点/模型 → 70 tick 保护期 → 确认为 Boss 打卡 `dl_boss_armed_<key>` 后才允许胜利判定。若旧存档卡在占用状态，执行 `/function douluo:gameplay/boss/arena_reset` 后重新对话挑战。\n- **进 Boss 战场几秒后被传回主世界 / 长按 R 退出**：根因是存档处于和平难度导致 Boss 被清除、重试耗尽后 `arena_abort` 送回主世界。v16 已自动维持普通难度（数据包 `difficulty normal` + 模组 1.6.0 每 tick 兜底），重试上限提到 8 次；请确认已装 1.6.0 模组与 v16 数据包。\n- **Boss 原地转圈 / 不攻击 / 打不到 / 没有实体体积**：v16 已删除模型每 tick `~1.6` 的自转；泰坦巨猿/天青牛蟒改为 `magma_cube Size:40`（碰撞箱约 20.8 格，覆盖整只巨兽，`arena_tick` 驱动面向+逼近+15 格内拍击），其余 11 位 Boss 去掉 `NoAI` 恢复原生追击 AI；现在可以正常碰撞、被击退、近战/魂技命中并击杀。")
rep("- **星斗大森林/中心湖还是看不到魂兽**：确认已装载 v15 数据包与 1.5.0 模组，并用 `/function douluo:tp/xingdou_lake` 到中心湖；实体会在进入森林瞬间在周围 5～30 格补刷最多 36 只，之后森林上限 110 只、每 0.2 秒补 9 只（极北上限 50、每 0.36 秒补 7；野外上限 42、每 0.42 秒补 6）。生成判定允许替换草丛/花/雪层，不再因为地面有植被而失败；旧存档原版生物每秒清剿。也可用 `/douluo_beast spawn ghost_wolf` 自测，用 `/douluo_beast clear` 清场。",
    "- **星斗大森林/中心湖还是看不到魂兽**：首先确认难度不是和平——v16 已自动把和平改回普通（聊天栏可用 `/difficulty` 查看，必须为 Normal）；确认已装载 v16 数据包与 1.6.0 模组，并用 `/function douluo:tp/xingdou_lake` 到中心湖；实体会在进入森林瞬间在周围 5～30 格补刷最多 36 只，之后森林上限 110 只、每 0.2 秒补 9 只（极北上限 50、每 0.36 秒补 7；野外上限 42、每 0.42 秒补 6）。生成判定允许替换草丛/花/雪层，不再因为地面有植被而失败；旧存档原版生物每秒清剿。也可用 `/douluo_beast spawn ghost_wolf` 自测，用 `/douluo_beast clear` 清场。")
rep("- **魂兽露出 Zoglin/蜘蛛/Husk/劫掠兽本体或手持物**：确认资源包 `Douluo_Gameplay.zip` 已启用并放在资源包列表上方；`F3+T` 重载资源包。v15 魂兽改用带碰撞体积的 `MobEntity` 载体（`Zoglin`/`Spider`/`Husk`/`Ravager`）并清空所有槽位、赋予无限隐身；若看到原版身体请确认已加载 v15 数据包与 1.5.0 模组。",
    "- **魂兽露出 Zoglin/蜘蛛/Husk/劫掠兽本体或手持物**：确认资源包 `Douluo_Gameplay.zip` 已启用并放在资源包列表上方；`F3+T` 重载资源包。魂兽使用带碰撞体积的 `MobEntity` 载体（`Zoglin`/`Spider`/`Husk`/`Ravager`）并清空所有槽位、赋予无限隐身；若看到原版身体请确认已加载 v16 数据包与 1.6.0 模组。")
rep("- **R 键侧边栏没反应/滚轮不能选**：确认已装备 v15 模组 `douluo-ui-1.5.0.jar`；长按 `R` 约 60ms 后在屏幕左侧出现 10 栏卡片，按住不放滚动滚轮切换，松开 `R` 释放；滚轮不灵时也可按 `1`～`4` 直选；选中 5～10 预留栏不会施放。",
    "- **R 键侧边栏没反应/滚轮不能选**：确认已装备 v16 模组 `douluo-ui-1.6.0.jar`；长按 `R` 约 60ms 后在屏幕左侧出现 10 栏卡片，按住不放滚动滚轮切换，松开 `R` 释放；滚轮不灵时也可按 `1`～`4` 直选；选中 5～10 预留栏不会施放。Boss 战场内同样可用。")
rep("- **NPC 不见了**：靠近对应坐标 48 格自动补回；也可 `/function douluo:gameplay/story/ensure_<key>`（例如 `ensure_bi_dong`、`ensure_shalu_emcee`）。",
    "- **NPC 不见了 / 出现多个重复 NPC**：靠近对应坐标 48 格自动补回并去重；也可 `/function douluo:gameplay/story/ensure_<key>`（例如 `ensure_bi_dong`、`ensure_shalu_emcee`），中心湖双巨兽还可手动 `/function douluo:gameplay/story/dedupe_giants_load`。")

# 历史版本号统一到当前版本（只替换安装/模组版本表述）
s = s.replace("douluo-ui-1.5.0.jar", "douluo-ui-1.6.0.jar")
s = s.replace("1.5.0 模组", "1.6.0 模组")
s = s.replace("v15 数据包", "v16 数据包")
s = s.replace("v15 模组", "v16 模组")
s = s.replace("已装载 v16 数据包与 1.6.0 模组", "已装载 v16 数据包与 1.6.0 模组")

dst = ROOT / "斗罗大陆_v16玩法说明.md"
dst.write_text(s, encoding="utf-8")
print("written", dst, len(s), "chars")

# 校验文档内所有 /function douluo:... 都能在数据包中找到
import re
ROOT_DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data"
ROOT_TP = ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data"
missing = []
seen = set()
for m in re.finditer(r"/function (douluo:[a-z0-9_/\-]+)", s):
    fn = m.group(1)
    if fn in seen:
        continue
    seen.add(fn)
    ns, rest = fn.split(":", 1)
    p = ROOT_DP / ns / "functions" / (rest + ".mcfunction")
    p2 = ROOT_TP / ns / "functions" / (rest + ".mcfunction")
    if not p.exists() and not p2.exists():
        missing.append(fn)
print("doc functions:", len(seen), "missing:", missing)