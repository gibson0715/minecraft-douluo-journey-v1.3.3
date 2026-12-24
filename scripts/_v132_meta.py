# -*- coding: utf-8 -*-
import json, io
dp = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\pack.mcmeta"
s = open(dp, encoding="utf-8").read()
s = s.replace("斗罗大陆 v40 玩法数据包（V1.3.1 修复版：修复唐门重复 NPC 实体堆积导致的严重卡顿；魂骨技改为长按 B 呼出侧栏、滚轮选部位松开释放；V1.3.0 唐门秘境独立维度 / 唐门遗址、试炼场、冰火两仪眼药园 / 楼高·守碑人·独孤博 3 位 NPC 与唐门剧情线 / 唐门试炼守关者与药园守护兽双 Boss / 任务指引 / 16 武魂 160 魂技 / 13 Boss 完整保留）",
              "斗罗大陆 v40 玩法数据包（V1.3.2：魂骨 5 碎片融合魂骨匣·五档概率、百万年魂骨、挑战令彻底移除、杀戮之都百胜之路（胜场 1/5/10 + 六里程碑 + 三次地狱场主截杀 + 地狱路三段试炼 + 唐晨演出）、战力系统与 Boss 推荐战力、任务书序章/主线·夜溟卷/地区三轨分章与六神位、性能节流）")
open(dp, "w", encoding="utf-8", newline="\n").write(s)
rp = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\pack.mcmeta"
s = open(rp, encoding="utf-8").read()
i = s.index("§6斗罗大陆 V1.3.1"); j = s.index("\"", i)
s = s[:i] + "§6斗罗大陆 V1.3.2 玩法资源包 §7· 唐门秘境 / 唐门工坊与魂骨系统 / 百万年魂骨与随机魂骨匣图标 / 楼高·守碑人·独孤博 NPC 与机关傀·冰火毒蛟模型 / 金币栏商城与五档魂导器图标 / 商人钱通·墨衡 NPC 模型" + s[j:]
open(rp, "w", encoding="utf-8", newline="\n").write(s)
print(open(dp, encoding="utf-8").read()[:120])
print(open(rp, encoding="utf-8").read())
