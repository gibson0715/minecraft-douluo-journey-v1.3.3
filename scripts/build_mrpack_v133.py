import json, time, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.4测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")
DESC = ("我的世界整合包：渐渐的斗罗之旅V1.3.4测试版（创作人 渐渐 / 特效与审核 Terence）。"
        "Minecraft 1.20.1 Fabric，mod 1.17.2 / 数据包 v45 / 资源包 V1.3.3。"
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
