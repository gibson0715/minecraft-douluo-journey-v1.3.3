# -*- coding: utf-8 -*-
"""v32.1 文档补充：修复自己头顶不显示封号。"""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
MD = DIST / "斗罗大陆_V1.20玩法说明.md"
TXT = DIST / "启动与联机说明.txt"

MD_PATCH = """60. **v32.1 热修复（自己头顶看不到封号）**：排查确认封号同步与 UI 正常，根因是原版 `LivingEntityRenderer.hasLabel` 对「摄像机实体（自己）」直接返回 false——单人/第三人称下自己的名牌原本就不会进入渲染流程（其他玩家其实能看见）。现新增 `LivingEntityRendererMixin`：当自己拥有封号、处于第三人称（F5）、未被隐身且 HUD 开启时放行自己的名牌，再由 `PlayerEntityRendererMixin` 改绘荣耀称号牌。注意：第一人称视角下看不到自己头顶称号属于正常现象，按 F5 切到第三人称即可看到自己的「✦ XX斗罗 ✦」铭牌；其他玩家在任何视角都能看到你的称号。

"""
md = MD.read_text(encoding="utf-8")
if "60. **v32.1 热修复" not in md:
    anchor = "### v31 魂师面板 · 魂技效果标注（mod 1.10.0 / 数据包 v30）"
    assert anchor in md
    md = md.replace(anchor, MD_PATCH + anchor, 1)
    MD.write_text(md, encoding="utf-8", newline="\n")

t = TXT.read_text(encoding="utf-8")
if "6. 修复自己头顶看不到封号" not in t:
    t = t.rstrip("\n") + "\n6. 修复自己头顶看不到封号：原因原版不会渲染摄像机实体自己的名牌；现第三人称（F5）下自己也能看到 ✦ XX斗罗 ✦ 流光铭牌，第一人称看不到自己头顶属正常，其他玩家任何视角可见\n"
    TXT.write_text(t, encoding="utf-8", newline="\n")
print("docs v32.1 updated")