import json, time, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.4测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")
DESC = ("我的世界整合包：渐渐的斗罗之旅V1.3.4测试版（创作人 渐渐 / 特效与审核 Terence）。"
        "Minecraft 1.20.1 Fabric，mod 1.17.2 / 数据包 v50 / 资源包 V1.3.3。"
        "第一批：战力系统补字段与公式校准，160 个 playerAnimator 动作资源包 Douluo_Motion.zip 与 action 播放、纯粒子特效、skill_cast 事件。"
        "第二批：160 魂技单伤害源与高环递增、七杀剑专项表、13 位 Boss 血量重排、多人血量 1+0.70×(N-1)、兽武魂附体/真身拆分、逐环属性与等级回蓝、Boss 伤害×0.55。"
        "第三批：四个副本（Boss 战场/海神九考/唐门秘境/杀戮之都）新增 L 键与界面按钮退出；修复海神九考返回主世界卡顿（杂物定时清理、Boss 战场 forceload 2401→169 区块、海神领域降频）；"
        "长按 R 魂技侧栏新增冷却进度条与剩余秒数；海神神装重做为自定义四件套（旧下界合金版自动迁移）；说明文档重排为玩家手册/附录/作弊指令完整版/版本记录四部分。"
        "第四批：修复杀戮之都·地狱路规律性卡顿——世界数据包 douluo_teleport 全部 9 个带粒子群系统一降至 0.002（原 0.025~0.08），"
        "地狱路实际群系 shalu_city / shalu_outskirts 粒子生成量下降约 15 倍、shalu_hellroad 下降约 40 倍；douluo_teleport 纳入仓库与同步校验。"
        "第五批（v44 收尾）：魂环改为悬浮光环掉落（年份颜色、5 分钟、按 V/右键靠近拾取，不再占背包也不化作原版掉落物）；"
        "右键魂环改为盘膝吸收（百年 10s/千年 20s/万年 30s/十万年 40s/神赐 50s，受击打断不消耗、神赐自动重试）；"
        "修复从副本按 L 返回主世界后无法飞行；修复海神神装四件物品模型 JSON 缺失花括号导致的显示异常；"
        "魂环视觉 10Hz 更新、附近拾取提示 250ms 节流、恢复扫描降至 40 tick/32 格。"
        "V1.3.4（含 v45 卡顿/NPC 交互热修）：修复完成海神九考回到主世界只有几帧——正式存档 16 个势力 NPC 每个叠 38~42 份共 582 村民 + 未加载区块 4801 个自然掉落物；"
        "模组加载时自动去重重复 NPC（dl_npc* 同标签 24 格保留 1 个）、丢弃无主自然杂物（保留玩家丢弃/Thrower 与金魂币等自定义物品），"
        "数据包 NPC 召唤加 if loaded 守卫并每 5 秒清理近处重复 NPC；修复无法和唐晨等剧情 NPC 对话（2.6 格内直接命中、魂环拾取不抢 NPC、按命中标签走 46 条精确 use_story_clicked 分支）。"
        "v46：NPC 右键改根节点+竖直交互列、中立魂兽 NoAI 站桩、清理/去重迁入 LagGuardManager。"
        "v47：右键交互彻底改为三维 AABB 碰撞盒射线（普通 NPC 半宽 0.48、线索 0.40、大明二明半宽 10 格且 27 格可点）+ 服务端 UseBlock/UseItem 双兜底；"
        "圣魂村老杰克/阿七/钱通/墨衡/觉醒师与 3 处线索不再串选或误进商城；已完成任务的线索弹出「调查痕迹」对话；"
        "正式存档实体 5248→359（清 4602 无主自然杂物、246 重复村民、41 孤儿魂兽模型），进服全量清扫已加载实体。"
        "v48：服务端每秒同步 NPC 命中盒（NPC_BOXES_CHANNEL）让客户端不再依赖拿不到的命令标签，普通 NPC 半宽 0.55+宽松吸附；"
        "修复 ServerPlayerEntityMixin 拦截 sendMessageToClient，所有 tellraw 对话真正弹出视觉小说 DialogScreen（不再刷聊天栏）。"
        "v49：视觉小说 46 张角色立绘（Boss 图库 11 + 武魂图库 11 + 网上检索补齐 23 + 圣魂村线索场景 1）；"
        "战力公式改为等级×20+面板全属性（不再回减魂骨）+神位 1500 等，神位满配实测 10679→100 级 10714；全部 Boss 推荐战力下调至最高 8000（同步数据包与 FTB 任务书）；"
        "取得神位且九环圆满后等级上限突破 99→100 级（百级成神、神级境界、level_100 成就）。"
        "v50：根治从唐门/海神九考回主世界后每隔约 6 秒规律卡顿——45 个 NPC 巡检 ensure 共 502 条全维度 @e 选择器改为锚点 48 格局部扫描，唐门秘境每秒维护拆到 realm_tick 并加玩家门控，海神祝福改为每 3 秒续期、粒子每 6 秒一次；"
        "客户端新增 [douluo-perf] 性能看门狗（切维度记录/单帧卡顿 hiccup 与 GC 统计/30 秒帧报告），状态 HUD 与任务指引坐标行缓存、怪物血条复用集合、NPC 命中盒签名差分。"
        "附《斗罗大陆_V1.3.4完整说明文档.md》。")
index = {"formatVersion": 1, "game": "minecraft", "versionId": "1.3.4", "name": "我的世界整合包：渐渐的斗罗之旅V1.3.4测试版",
         "summary": DESC, "files": [], "dependencies": {"minecraft": "1.20.1", "fabric-loader": "0.20.1"}, "overrides": "overrides"}
t0=time.time(); n=0
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    z.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=1).encode("utf-8"))
    for p in sorted(DIST.rglob("*")):
        if not p.is_file(): continue
        if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"): continue
        z.write(p, "overrides/" + p.relative_to(DIST).as_posix()); n += 1
        if n % 500 == 0: print("packed", n, round(time.time()-t0,1), flush=True)
TMP.replace(OUT)
print("MRPACK DONE", OUT.name, OUT.stat().st_size, "files", n, round(time.time()-t0,1))
