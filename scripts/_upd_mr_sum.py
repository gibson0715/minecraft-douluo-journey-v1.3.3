# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\build_mrpack_v133.py")
t = p.read_text(encoding="utf-8")
t = t.replace('"versionId": "1.3.3-test-v40"', '"versionId": "1.3.3-test-v41"')
t = t.replace('修复 SkillFxManager 并发修改隐患并广播 skill_cast 施法事件。附《斗罗大陆_V1.3.3完整说明文档.md》。',
 '修复 SkillFxManager 并发修改隐患并广播 skill_cast 施法事件。"\n        "第二批：160 魂技单伤害源与高环递增、七杀剑专项表、10 技能免伤窗口收窄、13 Boss 血量重排（恶魔娜改中性载体）；"\n        "多人血量 1+0.70×(N-1)（修复玩家计数漏计）、等级动态难度；兽武魂附体与真身拆分（15s/60s，伤害×1.20）；"\n        "逐环属性主 100% / 其余 30%；等级回蓝 floor(等级/20)/s（80 级约 6/s）；Boss 伤害×0.55、阶段 1.08/狂暴 1.10。附《斗罗大陆_V1.3.3完整说明文档.md》。')
p.write_text(t, encoding="utf-8")
print("summary updated", "v41" in t)
