# -*- coding: utf-8 -*-
"""v30 文档更新：玩法说明追加 v30 修复补丁章节；作弊指令部分替换为重新生成的 160 条令牌版；联机说明追加 v30 摘要。"""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
MD = DIST / "斗罗大陆_V1.20玩法说明.md"
TXT = DIST / "启动与联机说明.txt"
CHEATS_MD = ROOT / "work_gameplay" / "docs" / "help_cheats.md"

md = MD.read_text(encoding="utf-8")
t = TXT.read_text(encoding="utf-8")

V30_MD = """### v30 修复补丁（mod 1.10.0 / 数据包 v30）

45. **修复按 G 无法收回武魂与魂环（v29 复现）**：v29 在重新生成数据包时把 `wuhun/toggle` 回退成了旧模板（收回的同一 tick 又被立刻重新开启）。现已恢复 v22 的 `dl_wuhun_toggling` 标志位逻辑，按 G 可在「开启 ↔ 收回」之间正常切换：收回时卸下武魂模型、收起魂环并清除附体效果。服务端探针连续 4 次 `trigger 31` 结果为 开 / 收 / 开 / 收，`dl_wuhun_on` 与模型实体数均正确（1 / 0 / 1 / 0）。
46. **魂力（蓝条）自然恢复速度 ×2**：`mana/tick` 的恢复周期由 20 tick（1 点 / 秒）改为 10 tick，即 **1 点 / 0.5 秒**（每秒回复 2 点，上限公式 `20 + 魂力等级 × 2` 不变）。探针实测：清空魂力后 2 秒回复 4 点。
47. **数据包回滚修复**：v29 重生成时一并回退的 v22~v28 修复已全部还原并保留 v29 十魂技内容 —— 修炼 ×3（普通 +3 修为 / 玄天功 +15 修为）、前四魂技强化后的伤害与射程、16 张魂兽掉落表、彻底移除猎魂令（含作弊指令条目）、Boss 模型 CMD 4188 与旧模型清理、魂环越级 2 秒退回、对话 UI 文案等；160 条魂技令牌与 10 槽 UI 保持不变。
48. **探针回归**：普通修炼 +3、玄天功 +15、第 1 魂技正常施放并进入冷却、`/reload` 无函数加载错误（无 Failed to load function / Unknown function / ERROR / Exception）。
49. **数据包生成器同步修补**：`gen_datapack.py` 中 `wuhun/toggle`、`wuhun/off`、`meditate/do` 与 `mana/tick` 模板已同步为修复后的写法，避免以后重新生成数据包时再次把 G 键与魂力恢复速度改回旧版。

"""

if "### v30 修复补丁" not in md:
    anchor = "### mod 1.9.1 魂兽年份个体化（v28）"
    assert anchor in md, "MD 缺少 v28 锚点"
    md = md.replace(anchor, V30_MD + anchor, 1)

# 作弊指令部分整体替换为最新生成的 160 条版本
cheats = CHEATS_MD.read_text(encoding="utf-8")
c_start = cheats.find("## 作弊指令 · 基础开关与觉醒")
assert c_start >= 0, "help_cheats.md 缺少章节锚点"
cheat_body = cheats[c_start:].strip()
m_start = md.find("## 作弊指令 · 基础开关与觉醒")
if m_start < 0:
    m_start = md.find("## 作弊指令・基础开关与觉醒")
assert m_start >= 0, "MD 缺少作弊指令章节锚点"
md = md[:m_start].rstrip("\n") + "\n\n" + cheat_body + "\n"
MD.write_text(md, encoding="utf-8", newline="\n")

V30_TXT = """
七、v30 修复补丁（mod 1.10.0 / 数据包 v30）
1. 修复按 G 无法收回武魂和魂环：恢复 wuhun/toggle 的 dl_wuhun_toggling 标志位逻辑，按 G 可正常在开启/收回之间切换（收回时一并卸下武魂模型、收起魂环、清除附体效果）
2. 魂力（蓝条）自然恢复速度加快一倍：由 1 点/秒（20 tick 1 点）改为 1 点/0.5 秒（10 tick 1 点，每秒 2 点）
3. 同步还原 v29 重生成数据包时回退的 v22~v28 修复（修炼 +3/+15、前四魂技伤害射程、16 张魂兽掉落表、无猎魂令残留、Boss 清理与魂环越级退回等），保留 v29 十魂技全部内容（160 魂技 / 160 条魂技令牌 / 10 槽 UI）
4. 已通过服务端探针回归验证（G 键 4 次开关 1/0/1/0、魂力 2 秒回 4 点、修炼 +3/+15、第 1 魂技正常施放、无函数加载报错）
"""
if "七、v30 修复补丁" not in t:
    t = t.rstrip("\n") + "\n" + V30_TXT
TXT.write_text(t, encoding="utf-8", newline="\n")
print("docs v30 updated: md", len(md), "chars | txt", len(t), "chars")