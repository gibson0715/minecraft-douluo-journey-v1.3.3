# -*- coding: utf-8 -*-
from pathlib import Path
doc = Path(r"D:\Users\32088\桌面\mc\斗罗大陆_V1.3.1完整说明文档.md")
s = doc.read_text(encoding="utf-8")
s = s.replace("灵魂骨匣（老存档的指定品质匣 CMD 2430~2434）仍保留，右键直接开出对应品质。", "旧的指定品质魂骨匣（CMD 2430~2434）仍保留，右键直接开出对应品质。")
s = s.replace("- **Boss 只显示单人推荐战力**（与各地 NPC 对话的「挑战信息」里显示，不做多人倍率换算）。13 位 Boss 推荐战力：", "- **Boss 只显示单人推荐战力**（与各地 NPC 对话的「挑战信息」里显示，不做多人倍率换算）。13 位主 Boss 与唐门 2 位守关 Boss 推荐战力：")
doc.write_text(s, encoding="utf-8", newline="\n")
print("doc polished")
