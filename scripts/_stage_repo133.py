import shutil
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
REPO = ROOT / "work_gameplay" / "git_repo_v133"
if REPO.exists(): shutil.rmtree(REPO)
REPO.mkdir(parents=True)
items = [
    (ROOT / "斗罗大陆_V1.3.3完整说明文档.md", "docs/斗罗大陆_V1.3.3完整说明文档.md"),
    (ROOT / "work_uimod" / "src", "mod/src"),
    (ROOT / "work_uimod" / "build.gradle", "mod/build.gradle"),
    (ROOT / "work_uimod" / "gradle.properties", "mod/gradle.properties"),
    (ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.1.jar", "mod/build/douluo-ui-1.17.1.jar"),
    (ROOT / "work_gameplay" / "datapack" / "douluo_gameplay", "datapack/douluo_gameplay"),
    (ROOT / "work_gameplay" / "ftbquests" / "quests", "ftbquests/quests"),
    (ROOT / "work_gameplay" / "dist" / "Douluo_Motion.zip", "resourcepacks/Douluo_Motion.zip"),
    (ROOT / "work_gameplay" / "scripts", "scripts"),
    (ROOT / "work_gameplay" / "external_review_20261224" / "迭代路线与验收清单.md", "docs/外部评审/迭代路线与验收清单.md"),
    (ROOT / "work_gameplay" / "external_review_20261224" / "平衡评估与改版建议.md", "docs/外部评审/平衡评估与改版建议.md"),
]
for src, rel in items:
    dst = REPO / rel
    if src.is_dir(): shutil.copytree(src, dst)
    elif src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
    else: print("MISSING SRC", src)
README = """# 我的世界整合包：渐渐的斗罗之旅 V1.3.3 测试版

- **创作人**：渐渐
- **特效与审核**：Terence
- **游戏版本**：Minecraft 1.20.1（Fabric，fabric-loader 0.20.1）
- **模组**：douluo-ui-1.17.1.jar ｜ 数据包 v40 ｜ 资源包 V1.3.3

## 仓库内容

| 路径 | 说明 |
|---|---|
| docs/斗罗大陆_V1.3.3完整说明文档.md | V1.3.3 完整说明文档（含全部玩法、数值、作弊指令与更新记录） |
| mod/src, mod/build.gradle | 斗罗 UI 模组源码（服务端 + 客户端）与构建脚本 |
| mod/build/douluo-ui-1.17.1.jar | 已构建模组（含 SkillAnimPlayer、PureParticleFx、CombatPowerManager 等） |
| datapack/douluo_gameplay | 数据包（160 魂技、Boss、杀戮之都、地狱路、百胜之路、任务奖励等） |
| ftbquests/quests | FTB 任务书（三轨分章 13 章） |
| resourcepacks/Douluo_Motion.zip | 160 个 playerAnimator 动作关键帧资源包 |
| scripts/ | 同步、探针验证、打包与文档生成脚本 |
| docs/外部评审/ | 外部评审《迭代路线与验收清单》等参考文档 |

## V1.3.3 第一批更新

- 战力系统补字段 + 公式校准（消除魂骨双重计分，修复战力显示 0 与第 5~10 魂技冷却读不到）
- 地狱路三关判定死锁修复；NPC 推荐等级文案校正；百胜积分文案校正
- 接入 Douluo_Motion 动作资源包、player-animation-lib 1.0.2-rc1、combatroll 1.3.3
- 新增 SkillAnimPlayer 动作播放、PureParticleFx 纯粒子、skill_cast 施法事件广播
- SkillFxManager 并发修改隐患修复（PENDING 队列）

## 整合包大文件

`.mrpack` 与 PCL `.zip` 约 528 MB，超过 GitHub / Gitee 普通仓库单文件 100 MB 限制，需通过 Releases / 附件方式发布（本地产物：`渐渐的斗罗之旅V1.3.3测试版.mrpack`、`渐渐的斗罗之旅V1.3.3测试版-PCL.zip`）。

## 验证

无头服务端探针 `probe_v132.py`：**RESULT: ALL PASS**。
"""
(REPO / "README.md").write_text(README, encoding="utf-8")
print("staged files:", sum(1 for _ in REPO.rglob("*") if _.is_file()))
