# -*- coding: utf-8 -*-
from pathlib import Path
import re

p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\build_mrpack_v129.py")
s = p.read_text(encoding="utf-8")
s = s.replace("V1.2.8 测试版 mrpack（mod 1.14.0 / 数据包 v37 / 资源包 V1.2.7）", "V1.2.9 测试版 mrpack（mod 1.15.0 / 数据包 v38 / 资源包 V1.2.7）")
s = s.replace("渐渐的斗罗之旅V1.2.8测试版.mrpack", "渐渐的斗罗之旅V1.2.9测试版.mrpack")
s = s.replace('"versionId": "1.2.8-test-v37"', '"versionId": "1.2.9-test-v38"')
s = s.replace('"name": "渐渐的斗罗之旅V1.2.8测试版"', '"name": "渐渐的斗罗之旅V1.2.9测试版"')
summary = ('"summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.9 测试版（mod 1.15.0 / 数据包 v38 / 资源包 V1.2.7）：'
           '性能优化（默认光影改为兼容 1.20.1 的 BSL v10.1.9、maxShadowRenderDistance=16、视距 10、模拟距离 8、实体阴影关、实体渲染距离 0.8；'
           '任务指引布局缓存、怪物血条 4 tick 缓存、状态 HUD 120ms 计分板缓存、魂兽走势 4 tick 维护、数据包 4016 废号 NBT 清理仅进服前 2 秒）；'
           '任务指引 HUD 全透明缩小（0.70 倍、逻辑宽度 150、1px 描边+阴影、锚点 x=4/y=154 紧贴小地图下方，按 K 显隐）；'
           '保留 V1.2.8 任务书《神位传承·海神九考》11 任务、杀神领域完全觉醒、魂兽生态分层与 11 个隐藏进度；'
           '保留海神九考与海神神位传承、杀神领域、魂兽生态降密分层、15 位剧情 NPC 与主线《蚀魂暗线》、13 位 Boss 血量×25、饱食度常满、'
           '16 武魂×10 魂技（160 魂技/96 个 3D 精模）、魂环年份与属性体系；附《斗罗大陆_V1.2.9完整说明文档.md》（160 魂技 + 13 Boss + 全部作弊指令）。",')
s = re.sub(r'    "summary": ".*?",\n', '    ' + summary + '\n', s, count=1, flags=re.S)
s = s.replace("has 1.14.0 jar", "has 1.15.0 jar").replace("mods/douluo-ui-1.14.0.jar", "mods/douluo-ui-1.15.0.jar")
s = s.replace("has old 1.13.0 jar", "has old 1.14.0 jar").replace("mods/douluo-ui-1.13.0.jar", "mods/douluo-ui-1.14.0.jar")
s = s.replace("has V1.2.8 full doc", "has V1.2.9 full doc").replace("斗罗大陆_V1.2.8完整说明文档.md", "斗罗大陆_V1.2.9完整说明文档.md")
s = s.replace("pack.mcmeta has v37", "pack.mcmeta has v38").replace('"v37" in dp', '"v38" in dp')
s = s.replace("overrides/mods/douluo-ui-1.14.0.jar", "overrides/mods/douluo-ui-1.15.0.jar")
p.write_text(s, encoding="utf-8", newline="\n")
print("patched build script")