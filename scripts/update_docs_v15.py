# -*- coding: utf-8 -*-
"""Generate v15 gameplay manual from v14 manual with accurate v15 changes."""
from pathlib import Path
import re

ROOT = Path(r"D:\Users\32088\桌面\mc")
src = (ROOT / "斗罗大陆_v14玩法说明.md").read_text(encoding="utf-8")

tail = src[src.index("## 四、常驻剧情 NPC 与 Boss 战场"):]

def rep(old, new, count=1):
    global tail
    assert old in tail, "NOT FOUND: " + old[:90]
    tail = tail.replace(old, new, count)

# ---------- 四 ----------
rep("| `titan_ape` | 泰坦巨猿 | 星斗大森林之王（**可挑战**，Lv.20；**6.0 倍巨兽模型**，高约 7.3 格） | `1984, 75, 422`（星斗中心湖东岸） |",
    "| `titan_ape` | 泰坦巨猿 | 星斗大森林之王（**可挑战**，Lv.20；**巨兽模型 scale 17.5，高约 21.2 格**） | `1984, 75, 422`（星斗中心湖东岸） |")
rep("| `azure_bull_python` | 天青牛蟒 | 星斗大森林帝皇（**可挑战**，Lv.20；**6.0 倍巨兽模型**，高约 7.3 格） | `1984, 74, 442`（星斗中心湖东岸） |",
    "| `azure_bull_python` | 天青牛蟒 | 星斗大森林帝皇（**可挑战**，Lv.20；**巨兽模型 scale 17.5，高约 21.0 格，≥20 格要求**） | `1984, 74, 442`（星斗中心湖东岸） |")
rep("> **v14 中心湖巨兽**：泰坦巨猿 `(1984, 75, 422)`、天青牛蟒 `(1984, 74, 442)` 均在中心湖东岸开阔地，模型 `scale = 6.0`、`view_range = 24`；名牌已抬高到模型顶端上方（Y≈82.78 / 81.78）。旧存档遗留的小模型会被 `story/migrate_v14_giants` 自动清除，无需删档。",
    "> **v15 中心湖巨兽**：泰坦巨猿 `(1984, 75, 422)`、天青牛蟒 `(1984, 74, 442)` 均在中心湖东岸开阔地，模型 `scale = 17.5`、`view_range = 128`；按模型包围盒自动计算垂直偏移（名牌位于模型顶端上方），泰坦巨猿约 **21.2 格**、天青牛蟒约 **21.0 格** 高。旧存档遗留的 `dl_sx_model` / `dl_zhen_model` / `dl_wuhun_model` 或没有 `dl_v15` 标签的展示实体（包括湖岸错显示成六翼天使的残影）会在每次 `ensure_titan_ape` / `ensure_azure_bull_python` 执行时被自动清除，随后重建唯一正确的 `dl_v15` 巨兽模型，无需删档。")
rep("   - 玩家落点 `(0.5, 26, 0.5)`，Boss 生成点 `(0.5, 26, 4.5)`；",
    "   - 玩家落点 `(0.5, 26, 0.5)`，Boss 生成点 `(0.5, 26, 14.5)`（正前方 14 格）；")
rep("3. 击败 Boss 后，参战玩家各自领奖，并自动传送回对应 NPC 原位（例如比比东返回 `(3584, 101, 896)`）。\n4. 若中途想放弃：管理员可执行 `/function douluo:gameplay/boss/arena_leave_<key>` 把带 `dl_in_arena` 标记的玩家送回主世界并解除占用；若已经卡住，先执行 `/execute in minecraft:overworld run tp @s 3584 101 896 180 0` 回主世界，再执行 `/function douluo:gameplay/boss/arena_reset` 清场并解除 `#arena dl_arena_busy` 占用。\n5. 旧的「Boss 挑战令」仍保留：`bt_<key>` 补领挑战令，在旧地点右键可在主世界原地点召唤 Boss；也可用 `boss/do_<key>` 直接在主世界面前召唤。新玩法推荐直接对话进 Boss 战场。",
    "3. **v15 防瞬赢状态机**：进入后先 `arena_reset` 清场并进入准备阶段（stage 1，20 tick）→ 下一阶段才在 14.5 格处生成 Boss/锚点/模型（stage 2，70 tick 保护期）→ 保护期结束确认 Boss 已加载后给锚点打 `dl_boss_armed_<key>`（stage 3 正式开战）。`check_victory` 必须同时满足「存在带 armed 标签的锚点」与「Boss 已死亡」，因此传送后同 tick 实体尚未加载、或 Boss 被瞬间清掉都不会误判胜利；正常击败后参战玩家各自领奖并自动传送回对应 NPC 处（泰坦巨猿/天青牛蟒返回中心湖观景落点 `(1966, 71, 422)`，面向巨兽）。\n4. 若中途想放弃：管理员可执行 `/function douluo:gameplay/boss/arena_leave_<key>` 把带 `dl_in_arena` 标记的玩家送回主世界并解除占用；若已经卡住，先在主世界执行 `/function douluo:gameplay/boss/arena_reset` 清场并解除 `#arena dl_arena_busy` 占用。玩家在 Boss 战场掉线/误入且没有 `dl_in_arena` 标记时，`arena_watch` 每秒会把其安全传回小镇 `(1150, 88, -2981)`。\n5. 旧的「Boss 挑战令」仍保留：`bt_<key>` 补领挑战令，在旧地点右键可在主世界原地点召唤 Boss；也可用 `boss/do_<key>` 直接在主世界面前召唤。新玩法推荐直接对话进 Boss 战场。\n6. 战场内整个 `douluo:boss_arena` 维度由模组拦截方块破坏与放置，魂技也不破坏地形；Boss 本体为 `NoAI` 血条载体，不会拆方块。")

# ---------- 七 ----------
rep("## 七、R 键左侧魂技侧边栏（v14 方可梦式重做）",
    "## 七、R 键左侧魂技侧边栏（v14 方可梦式，v15 修正武魂名错位）")
rep("6. 数字键 `1`～`4` 短按仍可直接释放对应魂技；冷却/魂力不足/未解锁均有提示。侧边栏打开期间滚轮事件会被拦截，不会切到原版快捷栏。",
    "6. 数字键 `1`～`4` 短按仍可直接释放对应魂技；冷却/魂力不足/未解锁均有提示。侧边栏打开期间滚轮事件会被拦截，不会切到原版快捷栏。\n7. **v15 名称修正**：`SKILL_NAMES` 由错误的 `[wuhun][slot-1]` 改为 `[wuhun-1][slot-1]`，六翼天使（编号 6）侧边栏显示的即为「圣光斩 / 天使之翼 / 圣光普照 / 六翼天使真身」，与实际释放的魂技完全一致，不再错位显示蓝银草技能名。")

# ---------- 九 ----------
rep("- 觉醒后发放：武魂印记 ×1、魂师徽章 ×1、魂力药剂 ×2、猎魂令 ×1。",
    "- 觉醒后发放：魂师徽章 ×1、魂力药剂 ×2、猎魂令 ×1（v15 已取消武魂印记）。")
old92 = tail[tail.index("### 9.2 武魂印记与武魂真身"):tail.index("### 9.3 魂骨（v13 规则）")]
new92 = """### 9.2 武魂召唤与变身（v15 取消印记，改为 G 键一键开启）

- **统一按键 `G`（一键召唤 / 收回武魂并开启魂环）**：已觉醒后按 `G`，立即召唤武魂并显示魂环；再按一次 `G` 收回魂环与武魂。按键可在「选项 → 控制 → 按键绑定」的 `douluo-ui` 分类里修改（默认名「召唤/收回武魂」）。
- **非器武魂（14 种：蓝电霸王龙、邪火凤凰、白虎、六翼天使、蓝银皇、碧磷蛇皇、幽冥灵猫、奇茸通天菊、死亡蛛皇、鬼魅、七宝琉璃塔、九心海棠、香肠、柔骨兔）——“人直接变成武魂”的变身效果**：
  - 开启后玩家本体进入隐身状态（无粒子、无限时长），在玩家脚底生成并跟随**该武魂自己的 S 级 3D 精模**（`wuhun_<编号>`，2.35～2.6 格高）；玩家外观即武魂本身，不再穿一层铠甲、不会和身体互相穿模；名字牌显示「武魂附体·XXX」。
  - 第一人称下客户端 `WorldRendererMixin` 会隐藏贴身 ≤3.5 格的自身武魂 `item_display`（按 `dl_wuhun_model` 标签 + CMD 1001～1016 双重判定），因此视野完全不被挡；第三人称可看到完整变身模型。`wuhun/tick` 每 60 tick 刷新隐身，并清理旧版 `dl_sx_model` / `dl_zhen_model` 残留。
  - 每个武魂只使用自己那一个模型：**六翼天使（编号 6）统一使用金色天使 `wuhun_6`（金白圣翼，22.2 像素高）**，旧的紫色教皇模型与旧真身副本已彻底废弃，不再出现「附体紫教皇、真身金天使」两套模型放错的问题。
  - 武魂附体提供随等级成长的攻击、护甲、韧性增益（`wuhun/buff`），魂力为 0 时自动解除。
- **器武魂（昊天锤、七杀剑）——召唤武魂作为手持武器**：
  - 按 `G` 后由服务端模组 `WuhunManager` 把主手临时替换为对应 S 级精模武器（雪球载体，`CustomModelData=1001/1005`，NBT `dl_wuhun_weapon`），原主手物品按槽位妥善保存，切快捷栏/收回/退出游戏/关服时自动归还，不会丢物品也不会被当雪球扔出。
  - 手持时：左键轻击、`Shift + 左键` 重击（伤害更高、范围溅射、击退减速、特效更强）；右键被拦截，不再误投掷。
- **辅助 / 食物系**（七宝琉璃塔、九心海棠、香肠）同样按 `G` 变身武魂本体，辅助与补给技能照常按 `1～4` 或侧边栏释放。
- **武魂真身**：即第四魂技（各武魂 5.1 表第四列），吸满第四魂环后按 `4` 或在侧边栏选择释放；不再有独立的 `Shift + 右键` 真身按键、`possess/start` 或 `zhen/start` 指令；旧指令名 `possess/on`、`zhen/on` 仅作为「等同按 G」的兼容入口，`possess/end`、`zhen/end` 等同收回武魂。

"""
tail = tail.replace(old92, new92)

# ---------- 10 ----------
rep("## 十、作弊指令大全（每条注明用途）",
    "## 十、作弊指令大全（每条注明用途 · v15 校对）\n\n> 本章列出整合包内所有玩家可直接输入的斗罗大陆相关作弊指令（数据包 `/function douluo:...`、`/trigger dl_trigger`、计分板与模组 `/douluo_beast`），每条都注明作用。v15 已删除已废弃的武魂印记补领 `items/refund/mark_1..16` 与 `possess/start`、`zhen/start`，请使用 `wuhun/on|off|toggle`；其余指令均已按 v15 数据包逐条核对存在。")
# 10.1 remove mark rows
tail = re.sub(r"^\| `/function douluo:gameplay/items/refund/mark_\d+` .*\n", "", tail, flags=re.M)
rep("> `grant_N` 不会自动写武魂方向 `dl_direction`。",
    "> `grant_N` 会给予该武魂的初始物品（魂师徽章、魂力药剂 ×2、猎魂令 ×1，v15 起不再给武魂印记）。`grant_N` 不会自动写武魂方向 `dl_direction`。")
# 10.2 add wuhun scoreboard line + cooldown wording
rep("| `/scoreboard players set @s dl_direction 1` | 武魂方向设为强攻系（配合 `grant_1/2/3/5/6/10`） |",
    "| `/scoreboard players set @s dl_wuhun 6` | 直接把当前武魂编号设为 6（六翼天使）；编号 1～16 见 5.1 表。只改编号，不补发初始物品，改完按 `G` 或执行 `wuhun/on` 生效 |\n| `/scoreboard players set @s dl_direction 1` | 武魂方向设为强攻系（配合 `grant_1/2/3/5/6/10`） |")
rep("| `/scoreboard players set @s dl_cd_possess 0` | 清除武魂附体冷却 |\n| `/scoreboard players set @s dl_cd_true 0` | 清除武魂真身冷却 |",
    "| `/scoreboard players set @s dl_cd_possess 0` | 清除旧版附体冷却计分项（v15 的 G 键召唤无冷却，保留兼容） |\n| `/scoreboard players set @s dl_cd_true 0` | 清除旧版武魂真身冷却计分项（v15 真身即第四魂技，实际看 `dl_cd_skill4`） |")
rep("### 10.3 魂环、魂技、附体与武魂真身", "### 10.3 魂环、魂技、武魂召唤与变身")
rep("| `/function douluo:gameplay/possess/start` | 强制进入武魂附体（绕过冷却与魂环限制；需先有武魂） |\n| `/function douluo:gameplay/possess/end` | 强制结束武魂附体，清除铠甲/模型与附体 buff |\n| `/function douluo:gameplay/zhen/start` | 强制开启武魂真身 15 秒（绕过第四魂环限制；需先有武魂） |\n| `/function douluo:gameplay/zhen/end` | 提前结束武魂真身，清除真身模型与 buff |",
    "| `/function douluo:gameplay/wuhun/toggle` | **一键召唤/收回武魂并开启魂环（等同按 `G`）**：未开启则按当前武魂变身（非器武魂隐身+专属 S 级精模；昊天锤/七杀剑主手凝成武器），已开启则收回 |\n| `/function douluo:gameplay/wuhun/on` | 强制召唤/开启当前武魂（绕过觉醒检查；按 `dl_wuhun` 编号选择武魂模型/武器） |\n| `/function douluo:gameplay/wuhun/off` | 强制收回武魂：清除 `dl_wuhun_on`/`dl_weapon_on` 标签、移除武魂模型、解除隐身并归还手持武器 |\n| `/function douluo:gameplay/possess/on` | 旧入口兼容：等同 `wuhun/toggle`（按 G） |\n| `/function douluo:gameplay/zhen/on` | 旧入口兼容：等同 `wuhun/toggle`（按 G） |\n| `/function douluo:gameplay/possess/end` | 旧入口兼容：等同 `wuhun/off` 收回武魂 |\n| `/function douluo:gameplay/zhen/end` | 旧入口兼容：等同 `wuhun/off` 收回武魂 |")
# 10.5.4 update descriptions
rep("| `/function douluo:gameplay/boss/arena_reset` | 清除 Boss 战场维度内所有 Boss/模型/锚点、移除所有 `dl_in_arena` 标记并把 `#arena dl_arena_busy` 归零（不负责把玩家传送回主世界，先传送再重置） |",
    "| `/function douluo:gameplay/boss/arena_reset` | 清除 Boss 战场维度内所有 Boss/模型/锚点、移除所有 `dl_in_arena` 标记并把状态机 `busy/stage/timer/retry` 归零（不负责把玩家传送回主世界，先传送再重置） |")
rep("| `/function douluo:gameplay/boss/arena_watch` | 每秒检查用：若战场占用中但已无人带 `dl_in_arena` 或 Boss 已消失，则自动调用 `arena_reset` 清场并解除占用（不负责把玩家传回主世界） |",
    "| `/function douluo:gameplay/boss/arena_watch` | 每秒检查用：若战场占用中但已无人带 `dl_in_arena`，或 stage 3 中 Boss 与锚点都不存在，则自动 `arena_reset` 清场；同时把误留在 `douluo:boss_arena` 且无 `dl_in_arena` 的玩家（如战斗中掉线重连）安全传回主世界 `(1150, 88, -2981)` |")
rep("| `/function douluo:gameplay/boss/arena_leave_<key>` | 强制结束该 Boss 的战场：解除占用、清除 Boss/模型/锚点并把 `dl_in_arena` 玩家传回对应 NPC 处 |",
    "| `/function douluo:gameplay/boss/arena_leave_<key>` | 强制结束该 Boss 的战场：解除占用、清除 Boss/模型/锚点并把 `dl_in_arena` 玩家传回对应 NPC 处（泰坦巨猿/天青牛蟒传回中心湖 `(1966,71,422)`） |")
rep("| `/function douluo:gameplay/boss/spawn_<key>` | 在当前位置直接召唤该 Boss 的血条载体、模型与锚点（`arena_enter_*` 内部使用；手动调用也不会自动传回） |",
    "| `/function douluo:gameplay/boss/spawn_<key>` | 在当前位置直接召唤该 Boss 的血条载体、模型与锚点（`arena_spawn_attempt` 在 Boss 战场内使用；手动调用也不会自动传回） |\n| `/function douluo:gameplay/boss/arena_grace_done` | Boss 战场保护期结束检查：确认 Boss 已加载则给锚点打 `dl_boss_armed_<key>` 进入正式战斗，未加载则重试（内部状态机，手动可调试） |\n| `/function douluo:gameplay/boss/arena_leave_stray` | 把当前无 `dl_in_arena` 标记却身处 Boss 战场的玩家传回主世界小镇 `(1150,88,-2981)`（`arena_watch` 自动调用） |")
rep("| `/function douluo:gameplay/boss/arena_enter_<key>` | 强制进入 Boss 战场（绕过等级/觉醒/占用检查；会把 16 格内玩家带入并召唤对应 Boss） |",
    "| `/function douluo:gameplay/boss/arena_enter_<key>` | 强制进入 Boss 战场（绕过等级/觉醒/占用检查；会把 16 格内玩家带入，经 20 tick 准备 + 70 tick 保护期后生成并武装 Boss） |")
rep("泰坦巨猿 `(1972,74,422)`；天青牛蟒 `(1974,74,436)`；", "泰坦巨猿 `(1966,71,422)`；天青牛蟒 `(1966,71,422)`；")
rep("| `/function douluo:gameplay/story/migrate_v14_giants` | 立即清理旧存档里没有 `dl_v14` 标签的旧版 1.9 倍泰坦巨猿/天青牛蟒 marker、模型与名牌，保留新版 6.0 倍巨兽（每秒自动调用，一般无需手动执行） |",
    "| `/function douluo:gameplay/story/migrate_v14_giants` | 立即清理旧存档里没有 `dl_v14` 标签的旧版泰坦巨猿/天青牛蟒 marker、模型与名牌，保留 v15 的 17.5 倍巨兽（每秒自动调用，一般无需手动执行） |\n| `/function douluo:gameplay/story/ensure_titan_ape` / `ensure_azure_bull_python` | 立即重建中心湖双巨兽（scale 17.5，21 格高），并先清掉 48 格内所有非 `dl_v15` 的旧展示实体（含错显示成六翼天使的残影） |")
# 11 examples
rep("作用：觉醒昊天锤、补强攻方向、升到 99 级，再设 9 环（99 级满足 9 环合法条件，不会被 `fix_illegal_rings` 回退），魂力回满。按 `1`～`4` 放四个专属魂技，长按 `R` 呼出左侧 10 栏魂技侧边栏（滚轮上下选择 / 1～4 直选，松开 `R` 释放），手持印记左键轻击、`Shift + 左键` 重击，右键护体，`Shift + 右键` 武魂真身。",
    "作用：觉醒昊天锤、补强攻方向、升到 99 级，再设 9 环（99 级满足 9 环合法条件，不会被 `fix_illegal_rings` 回退），魂力回满。按 `G` 一键召唤昊天锤并开启魂环（主手出现昊天锤 S 级武器模型，再按 `G` 收回并归还原物品）；左键轻击、`Shift + 左键` 重击；按 `1`～`4` 放四个专属魂技（第四魂技为真身），长按 `R` 呼出左侧 10 栏魂技侧边栏（滚轮上下选择 / 1～4 直选，松开 `R` 释放）。")
rep("作用：觉醒蓝电霸王龙、补强攻方向、升到 40 级（魂宗，等约 1 秒解锁飞行），设 4 环（40 级满足 4 环合法条件）。双击空格起飞，右键披蓝电铠甲附体（魂力 > 0 永久保持），四个魂技与其他武魂完全不同。",
    "作用：觉醒蓝电霸王龙、补强攻方向、升到 40 级（魂宗，等约 1 秒解锁飞行），设 4 环（40 级满足 4 环合法条件）。双击空格起飞，按 `G` 变身蓝电霸王龙武魂本体（隐身+专属 3D 精模，第一人称无遮挡，再按 `G` 收回），四个魂技与其他武魂完全不同。")
old_ex6 = tail[tail.index("### 例 6：直接开武魂真身"):tail.index("## 十二、常见问题（v14）")]
new_ex6 = """### 例 6：火箭体验六翼天使变身与侧栏核对（v15）

```text
/function douluo:gameplay/awaken/grant_6
/scoreboard players set @s dl_direction 1
/scoreboard players set @s dl_power 40
/function douluo:gameplay/level/check
/scoreboard players set @s dl_rings 4
```

作用：直接觉醒六翼天使、40 级 + 4 环（非法环数会被自动回退，确保合法）。按 `G` 立即变身金色天使（`wuhun_6` 金白圣翼模型，玩家本体隐身、第一人称不挡视野），再按 `G` 收回；长按 `R` 打开左侧 10 栏侧边栏，第 1～4 栏应显示「圣光斩 / 天使之翼 / 圣光普照 / 六翼天使真身」，松开释放的也是对应六翼天使魂技。也可用 `/function douluo:gameplay/zhen/start` 的替代：直接按 `4` 释放第四魂技「六翼天使真身」。

### 例 7：魂兽生态与巨兽自测（v15）

```text
/function douluo:tp/xingdou_lake
/douluo_beast list
/douluo_beast spawn dark_gold_bear
/douluo_beast clear
```

作用：传送到星斗中心湖观景落点，面向东岸 21 格高的泰坦巨猿/天青牛蟒；进入森林会立刻在周围 5～30 格高密度补刷魂兽，并持续按上限补充。`/douluo_beast list` 列出 16 种 key，`spawn` 生成带真实碰撞体积的魂兽载体+精模，`clear` 清场。

---

"""
tail = tail.replace(old_ex6, new_ex6)

# FAQ header and new Q/A
rep("## 十二、常见问题（v14）", "## 十二、常见问题（v15）")
rep("- **第一人称还被武魂附体遮挡**：确认替换了 v14 模组 `douluo-ui-1.4.0.jar`（旧 `1.3.0.jar` 已移除）并重启游戏；`F3` 切换到第三人称仍可看到完整模型，第一人称只隐藏自身附体/真身/铠甲模型，不影响其他玩家和魂兽。",
    "- **第一人称还被武魂遮挡**：确认替换了 v15 模组 `douluo-ui-1.5.0.jar`（旧 `1.4.0.jar` 已移除）并重启游戏；按 `G` 变身后玩家本体隐身、第一人称隐藏贴身武魂模型，只显示正常手持物品；`F5` 切第三人称可看到完整变身模型。旧版 `dl_sx_model`/`dl_zhen_model` 每秒自动清理，若还看到紫色教皇残影先 `/reload` 或重进存档。\n- **侧边栏魂技名和武魂对不上**：v15 已修正 `SKILL_NAMES` 索引（`[wuhun-1][slot-1]`），六翼天使显示「圣光斩 / 天使之翼 / 圣光普照 / 六翼天使真身」；若仍显示旧名，确认已加载 v15 数据包并替换 `douluo-ui-1.5.0.jar`。")
rep("- **星斗大森林/中心湖还是看不到魂兽**：确认已装载 v14 数据包与 1.4.0 模组，并用 `/function douluo:tp/xingdou_lake` 到中心湖东岸；进入魂兽区会立刻在 8～28 格内补刷 4 只，森林持续每 0.65 秒补充。若旧存档某片区域已被原版生物占满，等待 1 秒（每 20 tick 自动清剿）；也可用 `/douluo_beast spawn ghost_wolf` 自测精模与掉落，用 `/douluo_beast clear` 清场。魂兽区不再自然生成原版僵尸/苦力怕/牛羊，保留村民、流浪商人、铁傀儡、雪傀儡、已驯服宠物和命名生物。",
    "- **星斗大森林/中心湖还是看不到魂兽**：确认已装载 v15 数据包与 1.5.0 模组，并用 `/function douluo:tp/xingdou_lake` 到中心湖；实体会在进入森林瞬间在周围 5～30 格补刷最多 36 只，之后森林上限 110 只、每 0.2 秒补 9 只（极北上限 50、每 0.36 秒补 7；野外上限 42、每 0.42 秒补 6）。生成判定允许替换草丛/花/雪层，不再因为地面有植被而失败；旧存档原版生物每秒清剿。也可用 `/douluo_beast spawn ghost_wolf` 自测，用 `/douluo_beast clear` 清场。")
rep("- **中心湖看不到泰坦巨猿/天青牛蟒，或只看到很小一只**：v14 已将两只巨兽迁移到中心湖东岸 `(1984,75,422)` 与 `(1984,74,442)` 并放大到 6.0 倍（高约 7.3 格）；靠近 48 格自动补回，旧存档小模型每秒自动清除。也可执行 `/function douluo:gameplay/story/ensure_titan_ape` 与 `/function douluo:gameplay/story/ensure_azure_bull_python` 立即重建，或直接再执行一次 `/function douluo:tp/xingdou_lake`。",
    "- **中心湖巨兽很小、看不见，或湖岸显示成六翼天使**：v15 已将两只巨兽放大到 `scale 17.5`（泰坦巨猿约 21.2 格、天青牛蟒约 21.0 格），位于中心湖东岸 `(1984,75,422)` 与 `(1984,74,442)`；每次 ensure 会先清掉周围 48 格内所有没有 `dl_v15` 标签的旧展示实体（含旧六翼天使残影）再重建唯一模型。靠近 48 格自动补全，也可执行 `/function douluo:gameplay/story/ensure_titan_ape` 与 `ensure_azure_bull_python` 立即重建。\n- **Boss 战场刚进去就直接赢了**：v15 已重写为状态机（清场 → 20 tick 准备 → 生成 Boss/锚点/模型 → 70 tick 保护期 → 检查 Boss 存活后打 `dl_boss_armed_<key>` 才允许胜利判定）。确认加载 v15 数据包；若旧存档卡在占用状态，执行 `/function douluo:gameplay/boss/arena_reset` 后重新对话挑战。\n- **天青牛蟒/泰坦巨猿挑战后回到哪里**：两只巨兽的 Boss 战返回点统一为中心湖观景落点 `(1966, 71, 422)`，面向巨兽，不会落进模型内部或水里。")
rep("- **Boss 战场卡住/无法再次挑战**：先用对应 `/function douluo:gameplay/boss/arena_leave_<key>` 或 `/execute in minecraft:overworld run tp @s <返回坐标> 180 0` 回主世界，再 `/function douluo:gameplay/boss/arena_reset`；若提示占用，再 `/scoreboard players set #arena dl_arena_busy 0`。",
    "- **Boss 战场卡住/无法再次挑战**：先在主世界执行 `/function douluo:gameplay/boss/arena_reset` 清场并归零占用；若仍提示占用，再 `/scoreboard players set #arena dl_arena_busy 0`、`/scoreboard players set #arena dl_arena_stage 0`。掉线重连后若人还在战场里，`arena_watch` 每秒会自动把无 `dl_in_arena` 玩家传回小镇；也可手动执行 `/execute in minecraft:overworld run tp @s 1150 88 -2981 180 0`。")
rep("- **魂兽露出 Husk 本体/手持物**：确认资源包 `Douluo_Gameplay.zip` 已启用并放在资源包列表上方；`F3+T` 重载资源包。Boss、竞技场对手与魂兽都使用无限隐身效果，若看到原版身体请确认已加载 v14 数据包（不是旧版）。",
    "- **魂兽露出 Zoglin/蜘蛛/Husk/劫掠兽本体或手持物**：确认资源包 `Douluo_Gameplay.zip` 已启用并放在资源包列表上方；`F3+T` 重载资源包。v15 魂兽改用带碰撞体积的 `MobEntity` 载体（`Zoglin`/`Spider`/`Husk`/`Ravager`）并清空所有槽位、赋予无限隐身；若看到原版身体请确认已加载 v15 数据包与 1.5.0 模组。")
rep("- **R 键侧边栏没反应/滚轮不能选**：确认已装备 v14 模组 `douluo-ui-1.4.0.jar`；长按 `R` 约 60ms 后在屏幕左侧出现 10 栏卡片，按住不放滚动滚轮切换，松开 `R` 释放；滚轮不灵时也可按 `1`～`4` 直选；选中 5～10 预留栏不会施放。",
    "- **R 键侧边栏没反应/滚轮不能选**：确认已装备 v15 模组 `douluo-ui-1.5.0.jar`；长按 `R` 约 60ms 后在屏幕左侧出现 10 栏卡片，按住不放滚动滚轮切换，松开 `R` 释放；滚轮不灵时也可按 `1`～`4` 直选；选中 5～10 预留栏不会施放。\n- **按 G 没反应/变身或武器没出现**：先确认已觉醒；未觉醒时聊天栏会有红字提示。G 键默认绑定在「选项 → 控制 → 按键绑定 → douluo-ui → 召唤/收回武魂」，若与其它模组冲突请改键；仍可用 `/function douluo:gameplay/wuhun/toggle` 或 `/trigger dl_trigger set 31`。器武魂切换快捷栏时原物品会被安全还回到原槽位。")

preamble = r"""# 《斗罗大陆》v15 玩法说明（含完整作弊指令）

> 适用整合包：渐渐的斗罗之旅 1.10 测试版（`渐渐的斗罗之旅1.10测试版.mrpack`）
> 游戏版本：Minecraft 1.20.1 · Fabric Loader 0.20.1
> 本文在 v14 玩法说明基础上，对应 v15 试玩反馈的 6 类问题逐条重做：第一人称武魂附体遮挡（取消印记，改为 G 键一键召唤/变身/手持武器）、中心湖天青牛蟒模型错成六翼天使且 Boss 战瞬赢、六翼天使紫教皇/金天使两套模型错位、魂兽密度不足且缺少实体碰撞体积、天青牛蟒/泰坦巨猿体型放大到 20 格以上、侧边栏魂技名称与自身武魂错位；并整理全部可用的斗罗大陆作弊指令，每条都注明作用。
> 模组版本：`douluo-ui-1.5.0.jar`（服务端玩法模组 + 客户端 UI 模组已合并）。

---

## 〇、进入 / 离开杀戮之都（先看这里）

| 目的 | 指令 / 方式 | 说明 |
|---|---|---|
| **去杀戮之都（最常用）** | `/function douluo:tp/shalu_city` | 直接传送到杀戮之都独立维度·入口广场 `(0, 40, 338)` |
| 去入口小镇（正常流程） | `/function douluo:tp/shalu_town` | 传送到入口小镇 `(1150, 88, -2982)`；在镇上酒馆喝「血腥玛丽」后正常进入杀戮之都 |
| 管理员完整进入流程 | `/function douluo:shalu/enter` | 走完整进入逻辑：撤销喝酒进度、清除发光、播放转场并送到入口广场 |
| 管理员静默直达 | `/function douluo:shalu/tp_enter` | 不播放转场，直接跨维度送到入口广场 `(0, 40, 338)` |
| **离开杀戮之都（最常用）** | `/function douluo:shalu/leave` | 返回主世界入口小镇 `(1150, 88, -2981)`，并恢复正常状态 |
| 正常离开（不用指令） | 入口广场西侧「归途血门」按钮 | 位置约 `(-41, 40, 320)`，按按钮即可回到入口小镇 |
| 原版写法离开 | `/execute in minecraft:overworld run tp @s 1150 88 -2981 180 0` | 任何维度都能执行，强制跨维度回入口小镇 |
| 原版写法进入 | `/execute in douluo:slaughter_city run tp @s 0 40 338 180 0` | 任何维度都能执行，强制跨维度进杀戮之都入口广场 |
| 杀戮之都内快捷传送 | `/function douluo:gameplay/shalu/tp_arena` | 传送到地狱杀戮场（`0.5, 40, 42`，司仪在前方 `0,40,36`） |
| 杀戮之都内快捷传送 | `/function douluo:gameplay/shalu/tp_market` | 传送到黑市摊位门前（`-249, 40, 259`） |
| 杀戮之都内快捷传送 | `/function douluo:gameplay/shalu/tp_plaza` | 传回入口广场（`0.5, 40, 336`） |
| 查看杀戮之都指引 | `/function douluo:shalu/help` | 聊天栏显示 NPC 位置、竞技场规则、百胜与离开方式 |

> 杀戮之都入口广场：`(0, 40, 338)`；血衣（引路 NPC）：`(0, 40, 334)`；地狱杀戮场司仪：`(0, 40, 36)`；杀戮场中央石雕：`(0, 40, 0)`；对手登场点：`(0.5, 40, 8.5)`；黑市摊位：`(-250, 40, 250)`；黑市老板：`(-250, 40, 257)`；黑市伙计：`(-252, 40, 257)`；杀神祭坛：约 `(0, 18, -1250)`，唐晨在 `(44, 18, -1244)`。

---

## 一、v15 重点修复一览（对应本轮试玩反馈 6 条）

| # | 试玩反馈的问题 | v15 的修复结果 |
|---|---|---|
| 1 | 第一人称视角下武魂附体依旧遮挡视野；不要渲染、取消印记，改一个按键一键召唤武魂+开启魂环，六翼天使这类做变身，昊天锤这类拿在手上 | **取消武魂印记**，新增 `G` 键（`wuhun/toggle`，trigger 31）一键召唤/收回武魂并开启魂环：① **六翼天使等 14 种非器武魂**按 `G` 后玩家本体隐身、脚底直接出现该武魂自己的 S 级精模（`wuhun_<编号>`），玩家外观即武魂本身，不再套一层铠甲渲染，所以不会穿模；第一人称 `WorldRendererMixin` 隐藏贴身 ≤3.5 格武魂模型（按 `dl_wuhun_model` 标签判定），视野完全清晰；② **昊天锤/七杀剑**按 `G` 后由 `WuhunManager` 把主手临时替换为 S 级武器模型（原物品按槽位保存，切栏/收回/退服自动归还），左键轻击、`Shift+左键` 重击，右键不再误投掷。旧的 `dl_sx_model`/`dl_zhen_model`/旧印记模型每 tick 清理 |
| 2 | 中心湖天青牛蟒湖边模型变成六翼天使，进 Boss 战场还没打就直接赢 | **残模型清理**：`ensure_titan_ape` / `ensure_azure_bull_python` 每秒先清除锚点 48 格内所有 `dl_sx_model`/`dl_zhen_model`/`dl_wuhun_model` 以及没有 `dl_v15` 标签的 `item_display`（排除 Boss 模型与魂兽模型），再按 `dl_v15` 标签重建唯一正确的巨兽模型和名牌；**瞬赢修复**：Boss 战场改为状态机（清场 → stage 1 准备 20 tick → stage 2 生成 Boss 后 70 tick 保护期 → 确认 Boss 存活并给锚点打 `dl_boss_armed_<key>` → stage 3 才允许 `check_victory` 判定胜利）；探针已验证未 armed 时不算胜利、armed 后击杀才发奖 |
| 3 | 六翼天使附体是紫色教皇建模、真身才是金色天使，两套模型错位 | 所有 14 种非器武魂统一只使用自己的 `wuhun_<编号>` 模型；**六翼天使（6）统一为金色天使 `wuhun_6`**（金白圣翼，22.2 像素高，变身缩放约 1.67 倍 → 2.35 格高），紫色教皇模型与旧真身副本全部废弃并清理残影；其他武魂同理（蓝电霸王龙 `wuhun_2`、邪火凤凰 `wuhun_3`…）不再出现模型错位 |
| 4 | 魂兽还是太少，森林要很密集、野外接近原版生物量，并且要有实体体积 | 16 种魂兽全部改用**真实 MobEntity 载体**（按体型映射 `Zoglin`/`Spider`/`Husk`/`Ravager`，带碰撞箱、可被攻击、可推动、会受伤死亡；清空全部槽位 + 无限隐身，S 级精模骑乘在载体上并按包围盒补偿挂点），不再是纯装饰/无实体；**密度大幅提升**：森林每玩家 96 格上限 **110 只**、每 **0.2 秒** 尝试补 **9 只**、进入区域瞬间在 5～30 格内一次补刷 **36 只**；极北上限 **50**、每 0.36 秒补 7、进入补 24；野外上限 **42**、每 0.42 秒补 6、进入补 18（取消 30% 跳过）；生成允许替换草/花/雪层并清成空气，解决森林地面有植被导致 22 次尝试全失败的问题；128 格内原版生物持续清剿 |
| 5 | 天青牛蟒太小，至少 20 格 | 泰坦巨猿与天青牛蟒模型 `scale = 17.5`：泰坦巨猿约 **21.2 格**、天青牛蟒约 **21.0 格** 高（站立在中心湖东岸 `(1984,75,422)` / `(1984,74,442)`），按模型包围盒计算垂直偏移，名牌在模型顶端上方，`view_range = 128`；旧小模型与残影自动清除 |
| 6 | 侧边栏显示的魂技名与自身武魂对不上（六翼天使显示蓝银草技能，释放却是六翼天使） | 客户端 `SKILL_NAMES[wuhun - 1][slot - 1]` 修正 1-based/0-based 混用；六翼天使侧边栏第 1～4 栏正确显示「圣光斩 / 天使之翼 / 圣光普照 / 六翼天使真身」，与实际释放完全一致；10 栏布局、长按 R 呼出、滚轮选择、松开释放逻辑不变 |

> v13/v14 的修复全部保留：16 武魂 × 4 独有魂技与专属配色音效模型、吸收一枚魂环只增一环、每 10 级必须吸环才能突破等级上限与修为曲线递增、玄天功修炼 +5/冷却 2 秒、26 位常驻剧情 NPC 与 13 位 Boss 独立战场维度、方可梦式左侧 10 栏魂技侧边栏、杀戮之都 NPC/三档竞技场/任务指引。

---

## 二、按键与基础操作

| 按键 | 作用 |
|---|---|
| `G` | **v15 新增：一键召唤/收回武魂并开启魂环**（可在按键设置 `douluo-ui` 分类改键）。非器武魂 → 人变成武魂本体的变身（隐身 + 专属 S 级精模，第一人称无遮挡）；昊天锤/七杀剑 → 主手凝成 S 级武器模型（再按 G 收回并归还原物品） |
| `C` | 打开魂师面板（武魂立绘、等级、魂力、魂环、修炼按钮） |
| `1` `2` `3` `4` | 直接释放第一～第四魂技（未解锁、冷却中或魂力不足时不生效；第四魂技即武魂真身） |
| 长按 `R`（≥60ms） | 在屏幕左侧呼出 **10 栏魂技侧边栏**（平时隐藏）；保持按住 `R` 用鼠标滚轮上下滚动选择，**松开 R 释放**选中魂技 |
| 鼠标滚轮（侧边栏打开时） | 上滚选上一栏、下滚选下一栏（1～10 循环）；同时支持数字键 `1`～`4` 直选 |
| 左键 | 器武魂（昊天锤、七杀剑）开启后的轻击；普通攻击/交互 |
| `Shift + 左键` | 器武魂重击（伤害更高、范围溅射、击退减速、特效更强） |
| 右键 | 使用物品、吸收魂环、使用挑战令等 |
| 双击空格 | 魂力达到 40 级后可飞行；`Shift` 降落 |
| `L` | 打开 FTB 任务书（斗罗任务书） |
| `=` | Iris 重载光影（已从 `R` 移开，避免与魂技侧边栏冲突） |
| `T` | 打开聊天栏输入指令 |

### 魂力与境界

- 魂力等级 `dl_power`：1～99 级；每级提升生命、护甲、韧性、速度、攻击、抗击退。
- 魂力上限 = `20 + 魂力等级 × 2`；99 级时为 218。
- 魂力自然恢复：每 20 tick（1 秒）恢复 1 点。
- 境界：0～9 魂士，10～19 魂师，20～29 大魂师，30～39 魂尊，40～49 魂宗，50～59 魂王，60～69 魂帝，70～79 魂圣，80～89 魂斗罗，90～99 封号斗罗。
- 40 级解锁飞行：等级达到 40 后等几 tick 自动解锁，双击空格起飞。

---

## 三、魂兽生态与 S 级 3D 精模（v15 高密度 + 实体体积）

### 3.1 生成规则

- **只在主世界**的以下区域自然生成：**星斗大森林（含中心湖 `douluo:xingdou_lake`）**、**猎魂森林**、**落日森林（含冰火两仪眼 `douluo:binghuo`）**、**极北之地 `douluo:jibei`（含原版雪地/冰原/针叶林/积雪针叶林/草甸/冰峰等雪寒群系）**，以及**普通原版野外**（排除海洋、河流、沙滩、深海、蘑菇岛、石岸等水域/特殊群系）。
- 城市、宫殿、宗门、村庄等 `douluo:` 建筑群群系返回 `NONE`，不会自然生成魂兽；普通村民 32 格内不刷，剧情 NPC（含中心湖两只巨兽）保留 12 格净空，避免魂兽卡进 NPC 模型。
- **原版生物彻底让位给魂兽**：`SpawnHelperMixin` 在魂兽区域拦截原版自然生成；`SoulBeastManager` 每 20 tick 清剿魂兽区内残留的原版自然生物（保留带 `dl_` 标签实体、命名生物、村民、流浪商人、铁傀儡、雪傀儡、已驯服宠物/马与所有非 `minecraft:` 模组实体）。魂兽附近 128 格外的游荡魂兽也会被清理，防止远离玩家后堆积。
- **密度分级（每位玩家 96 格统计半径）**：
  - **高密度森林**（星斗大森林/中心湖/猎魂森林/落日森林/冰火两仪眼）：上限 **110 只**，每 **0.2 秒** 尝试补 **9 只**；进入区域瞬间在 **5～30 格** 内一次补刷最多 **36 只**；每次尝试最多 40 次选点，允许把草丛/蕨/花/雪层等可替换植被清成空气后生成。
  - **极北之地**：上限 **50 只**，每 **0.36 秒** 补 **7 只**，进入瞬间补刷 24 只。
  - **普通野外**：上限 **42 只**，每 **0.42 秒** 补 **6 只**，进入瞬间补刷 18 只；接近原版野外生物密度，不再额外跳过生成。
- **实体体积与载体**：魂兽不是单纯的展示模型，而是按体型选择真实 `MobEntity` 载体（`Ravager` 劫掠兽 ≈2.2 格高、`Zoglin` ≈1.4 格、`Spider` ≈0.9 格、`Husk` ≈1.95 格），拥有真实碰撞箱、血量、受击反馈与掉落；载体无限隐身、无限火焰抗性、清空全部装备槽，S 级精模作为乘客骑乘并每 2 tick 同步朝向，模型按包围盒补偿落脚点，不会悬空或陷地。
- **猎魂令**仍可在猎魂森林、星斗大森林、落日森林、皇家狩猎场、极北之地主动召唤对应等级魂兽；但已不再是遇见魂兽的唯一方式，野外/森林本身就会大量出现。

### 3.2 16 种魂兽一览（含载体碰撞箱）

> 档位基础数值：T1 30 血/4 攻，T2 55 血/6.5 攻，T3 95 血/9.5 攻，T4 150 血/13 攻，T5 240 血/17 攻（再乘各自模型缩放与技能）。模型 CMD 均可在资源包中查到。

| 命令 key | 名称 | 档位 | 自然出没区域 | 模型 CMD | 实体载体（碰撞体积） |
|---|---|---|---|---|---|
| `mandala_snake` | 曼陀罗蛇 | T1 | 野外、星斗/落日、猎魂 | 6000 | Zoglin（1.4×1.4 格） |
| `man_face_spider` | 人面魔蛛 | T1 | 野外、星斗/落日、猎魂 | 6001 | Spider（1.4×0.9 格） |
| `ghost_wolf` | 幽冥狼 | T1 | 野外、星斗/落日、猎魂 | 6002 | Zoglin |
| `phoenix_tail_snake` | 凤尾鸡冠蛇 | T2 | 星斗/落日、猎魂 | 6003 | Husk（0.6×1.95 格） |
| `earth_bear` | 大地暴熊 | T2 | 野外、星斗/落日、猎魂 | 6004 | Zoglin |
| `ice_snow_fox` | 冰晶雪狐 | T2 | 猎魂、极北/雪寒群系 | 6005 | Zoglin |
| `amethyst_wing_lion` | 紫晶翼狮 | T3 | 星斗/落日、猎魂 | 6006 | Ravager（1.95×2.2 格） |
| `gale_wolf` | 疾风魔狼 | T3 | 野外、星斗/落日、猎魂 | 6007 | Zoglin |
| `icefield_scorpion` | 冰原冰蝎 | T3 | 极北/雪寒群系 | 6008 | Spider |
| `purple_thunder_eagle` | 紫雷鹰 | T3 | 野外、星斗/落日、猎魂 | 6009 | Ravager |
| `dark_gold_bear` | 暗金恐爪熊 | T4 | 星斗/落日 | 6010 | Ravager |
| `crypt_spider_empress` | 地穴蛛皇 | T4 | 星斗/落日 | 6011 | Ravager |
| `polar_snow_ape` | 极北雪猿 | T4 | 极北/雪寒群系 | 6012 | Ravager |
| `soul_eater_flower` | 噬魂妖花 | T4 | 野外、星斗/落日 | 6013 | Husk |
| `golden_crocodile_king` | 黄金鳄王 | T5 | 仅猎魂令 / 管理员命令（不进自然池，避免新手区刷出 T5） | 6014 | Husk |
| `xuanbing_snake_emperor` | 玄冰蛇皇 | T5 | 极北/雪寒群系 | 6015 | Husk |

### 3.3 魂兽管理指令（服务端模组）

| 指令 | 作用 |
|---|---|
| `/douluo_beast list` | 聊天栏列出 16 个魂兽 key |
| `/douluo_beast spawn <key>` | 在自己当前位置生成 1 只指定魂兽（真实载体 + S 级精模 + 名牌；任何维度可用，方便测试精模/碰撞体积/掉落；例如 `/douluo_beast spawn ghost_wolf`） |
| `/douluo_beast clear` | 清除当前维度内所有魂兽、魂兽载体与魂兽模型 |

---

"""
out = preamble + tail
dst = ROOT / "斗罗大陆_v15玩法说明.md"
dst.write_text(out, encoding="utf-8")
print("written", dst, len(out), "chars")