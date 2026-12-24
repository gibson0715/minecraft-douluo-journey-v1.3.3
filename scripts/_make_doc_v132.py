# -*- coding: utf-8 -*-
from pathlib import Path
root = Path(r"D:\Users\32088\桌面\mc")
src = root / "斗罗大陆_V1.3.1完整说明文档.md"
dst = root / "斗罗大陆_V1.3.2完整说明文档.md"
lines = src.read_text(encoding="utf-8").splitlines()
# 保留原正文（从第一个 "## 一、" 开始），只重写顶部说明块
idx = next(i for i, l in enumerate(lines) if l.startswith("## 一、"))
body = "\n".join(lines[idx:])
header = """# 《斗罗大陆》V1.3.2 完整说明文档

> 对应整合包：**渐渐的斗罗之旅 V1.3.2 测试版** ｜ 模组 **mod 1.17.1** ｜ 数据包 **v40（V1.3.2）** ｜ 资源包 **V1.3.2** ｜ 更新日期：2026-12-24
> 本文档包含：**V1.3.2 当前版本内容见第十五章**（魂骨 5 碎片融合五档概率魂骨匣与百万年魂骨、挑战令牌彻底删除、杀戮之都百胜之路与地狱路三段 Boss Rush、战力系统与 Boss 推荐战力、FTB 任务书「序章 / 主线·夜溟卷 / 地区」三轨分章与六神位成就、性能节流与地狱路入口修复、全部作弊指令变更与验证结果）；第一~十四章为历史版本内容（V1.3.1：唐门卡顿根因修复、40 级飞行修复与禁飞、魂骨技长按 B 侧栏；V1.3.1 追加：魂力修为分段上调、三大森林 1.5 倍三层分级、技能负面不再影响自身、十万年以上魂环年份、Boss 方案甲三阶段与多人血量、六神位单线剧情与金色神赐魂环、大明二明近战判定、主线任务书重写；V1.3.0 及更早：唐门工坊与秘境、魂骨体系与仙草、16 武魂 × 10 魂技 160 条、13 位 Boss、商城 UI 与五档魂导器、金币栏、唐门 160 条魂技等）。
> **版本号说明**：V1.3.2 由用户指定；冲突处以第十五章（当前版本）为准，旧章节中的挑战令相关指令已失效。

"""
dst.write_text(header + body + "\n", encoding="utf-8", newline="\n")
print("written", dst, dst.stat().st_size)
print("\n".join(dst.read_text(encoding="utf-8").splitlines()[:5])[:400])
