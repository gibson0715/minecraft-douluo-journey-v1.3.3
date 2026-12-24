import json, time, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.3测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")
DESC = ("我的世界整合包：渐渐的斗罗之旅V1.3.3测试版（创作人 渐渐 / 特效与审核 Terence）。"
        "Minecraft 1.20.1 Fabric，mod 1.17.1 / 数据包 v40 / 资源包 V1.3.3。"
        "V1.3.3 第一批：战力系统补字段与公式校准（消除魂骨双重计分，修复战力显示 0 / 冷却读不到）；"
        "地狱路三关判定死锁修复；NPC 推荐等级与百胜积分文案校正；"
        "接入 160 个 playerAnimator 动作资源包 Douluo_Motion.zip、player-animation-lib 1.0.2-rc1 与 combatroll 1.3.3 模组；"
        "新增客户端 SkillAnimPlayer 动作播放与服务端 PureParticleFx 纯粒子；"
        "修复 SkillFxManager 并发修改隐患并广播 skill_cast 施法事件。"
        "第二批：160 魂技单伤害源与高环递增、七杀剑专项表、10 技能免伤窗口收窄、13 Boss 血量重排（胡列娜改中性载体）；"
        "多人血量 1+0.70×(N-1)（修复玩家计数漏计）、等级动态难度；兽武魂附体与真身拆分（15s/60s，伤害×1.20）；"
        "逐环属性主 100% / 其余 30%；等级回蓝 floor(等级/20)/s（80 级约 6/s）；Boss 伤害×0.55、阶段 1.08/狂暴 1.10。附《斗罗大陆_V1.3.3完整说明文档.md》。")
index = {"formatVersion": 1, "game": "minecraft", "versionId": "1.3.3-test-v41", "name": "我的世界整合包：渐渐的斗罗之旅V1.3.3测试版",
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
