# -*- coding: utf-8 -*-
import shutil
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
REPO = ROOT / "work_gameplay" / "git_repo_v133"
items = [
    (ROOT / "斗罗大陆_V1.3.3完整说明文档.md", "docs/斗罗大陆_V1.3.3完整说明文档.md"),
    (ROOT / "work_uimod" / "src", "mod/src"),
    (ROOT / "work_uimod" / "build.gradle", "mod/build.gradle"),
    (ROOT / "work_uimod" / "gradle.properties", "mod/gradle.properties"),
    (ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.2.jar", "mod/build/douluo-ui-1.17.2.jar"),
    (ROOT / "work_gameplay" / "datapack" / "douluo_gameplay", "datapack/douluo_gameplay"),
    (ROOT / "work_gameplay" / "ftbquests" / "quests", "ftbquests/quests"),
    (ROOT / "work_gameplay" / "dist" / "Douluo_Motion.zip", "resourcepacks/Douluo_Motion.zip"),
    (ROOT / "work_gameplay" / "scripts", "scripts"),
]
for src, rel in items:
    dst = REPO / rel
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    elif src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
    else:
        print("MISSING", src)
# 清理旧版 1.17.1 jar，仓库只保留当前版本构建产物
old_jar = REPO / "mod/build/douluo-ui-1.17.1.jar"
if old_jar.exists():
    old_jar.unlink()
print("synced")
rp = REPO / "README.md"
t = rp.read_text(encoding="utf-8")
if "## V1.3.3 第二批更新" not in t:
    t = t.replace("## 整合包大文件", """## V1.3.3 第二批更新

- 160 魂技单伤害源（78 个去重、29 个补魂力弹）与高环递增（1.00→1.65）；七杀剑专项数值表
- 10 个高抗性技能免伤窗口收窄；13 位 Boss 血量重排（胡列娜改中性载体 vindicator）
- 多人血量倍率 `1 + 0.70×(N−1)`（修复服务端玩家计数漏计），等级动态难度（`/tag @s add dl_dyn_challenge`）
- 兽武魂附体 `dl_possessing` 与真身 `dl_zhen_on` 拆分（15s / 60s 冷却，伤害 ×1.20）
- 逐环属性：主属性 100%、其余属性 30%；C 面板显示主属性与说明
- 回蓝：每秒额外 `floor(等级/20)`（80 级约 6/s）
- Boss 伤害 ×0.55，阶段倍率 1.08 / 狂暴 1.10；文档新增第十七章
- 探针：`probe_v132.py` 与 `probe_v133_batch2.py` 均 **RESULT: ALL PASS**

## 整合包大文件""")
    rp.write_text(t, encoding="utf-8")
print("synced")
