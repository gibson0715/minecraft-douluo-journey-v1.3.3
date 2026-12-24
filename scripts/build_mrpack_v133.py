import json, time, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.3测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")
DESC = ("我的世界整合包：渐渐的斗罗之旅V1.3.3测试版（创作人 渐渐 / 特效与审核 Terence）。"
        "Minecraft 1.20.1 Fabric，mod 1.17.2 / 数据包 v40 / 资源包 V1.3.3。"
        "第一批：战力系统补字段与公式校准，160 个 playerAnimator 动作资源包 Douluo_Motion.zip 与 action 播放、纯粒子特效、skill_cast 事件。"
        "第二批：160 魂技单伤害源与高环递增、七杀剑专项表、13 位 Boss 血量重排、多人血量 1+0.70×(N-1)、兽武魂附体/真身拆分、逐环属性与等级回蓝、Boss 伤害×0.55。"
        "第三批：四个副本（Boss 战场/海神九考/唐门秘境/杀戮之都）新增 L 键与界面按钮退出；修复海神九考返回主世界卡顿（杂物定时清理、Boss 战场 forceload 2401→169 区块、海神领域降频）；"
        "长按 R 魂技侧栏新增冷却进度条与剩余秒数；海神神装重做为自定义四件套（旧下界合金版自动迁移）；说明文档重排为玩家手册/附录/作弊指令完整版/版本记录四部分。"
        "附《斗罗大陆_V1.3.3完整说明文档.md》。")
index = {"formatVersion": 1, "game": "minecraft", "versionId": "1.3.3-test-v42", "name": "我的世界整合包：渐渐的斗罗之旅V1.3.3测试版",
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
