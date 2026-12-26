# 先读我 · 《渐渐的斗罗之旅》V1.4.1 → V1.5.0 动作大改交接说明

> 交接对象：Terence（及其 Agent）  
> 发出方：助手（本交接包交付时**没有执行任何版本更新代码改动**）  
> 日期：2026-12-25  
> 适用工程：`D:\Users\32088\桌面\mc` · Minecraft 1.20.1 Fabric · 基线 V1.3.4 测试版（数据包 v50 / 模组 1.17.2 / 资源包 V1.3.3）  
> 本包定位：**计划书 + 精确模组工具信息 + 项目操作手册 + 校验脚本**；按 渐渐 要求，**不包含下载好的模组 jar、Gradle / JDK 安装包或游戏文件**，由 Terence 的 Agent 按清单自行下载并校验。

---

## 1. 阅读顺序（不要跳）

1. **本文件**：角色、边界、最先做什么。
2. **`01_计划书_V1.4.1到V1.5.0动作表现大改.md`**：完整分版本计划（V1.4.1 → V1.4.16 → V1.5.0），每个版本的步骤、文件、探针、审核点。**这是唯一执行依据。**
3. **`02_模组与工具清单.md`**：GeckoLib / Better Combat / Better Combat Particle 的精确版本、URL、大小、SHA-1、SHA-512、依赖、许可、禁止项；JDK / Gradle / Python / Git / Blockbench 的路径与官方下载地址。
4. **`03_项目基线与操作手册.md`**：目录、构建流程、版本号检查、脚本改造、探针、GitHub / Gitee 推送、Release、备份清理与已知坑。
5. **`04_Duelcraft对照与设计原则.md`**：为什么这么设计、不照搬什么、边界在哪。
6. **`mod_manifest.json` + `verify_mods.py`**：机器可读模组清单与下载校验脚本（先跑 `--check-dist` 看 PASS，再用 `--download` 取新模组）。

> 根目录 `D:\Users\32088\桌面\mc\渐渐的斗罗之旅_V1.4-V1.5动作表现大改计划书.md` 与本包 `01` 内容一致，方便直接在项目根目录查看。

---

## 2. 已经由 渐渐 拍板的事（按此执行，不再重复询问）

1. **加入「后摇取消 + 魂技连携」**（V1.4.9）：4 秒窗口、最多 3 层、每层 +4%、封顶 +12%，持续 6 秒无技能清空，受击不清空；数值可配置为 0。
2. **加入「极境挑战」**（V1.4.15）：唐三 / 比比东 / 深海魔鲸王 3 位；击败对应 Boss 后解锁；奖励只给称号 / 图鉴 / 外观光效，不加战力数值；沿用右键 UI，不回到聊天框。
3. **模组来源不限，效果优先**：
   - **GeckoLib 4.8.6（MIT）必须**：V1.4.2 临时 profile 冒烟，V1.4.11 起正式进包，用于 Boss / 魂兽真骨骼动作。
   - **Better Combat 1.9.0+1.20.1（候选）**：V1.4.2 做隔离兼容性评估；只有“无冲突 + 分发许可允许”才进默认包，否则不进（并在报告记录）。许可证为 All Rights Reserved，**不要未经确认把 jar 提交到 Git 或打进 PCL ZIP**。
   - **Better Combat Particle 0.0.6（可选）**：Better Combat 纳入后再评估，不要阻塞发布。
   - **绝对禁止安装 `geckoanimfix` / `GeckoLibIrisCompat 1.0.0`**：GeckoLib 4.8.6 的 `fabric.mod.json` 明确 `breaks: {"geckoanimfix":"*"}`。
   - **模组来源没有限制（用户已多次明确）**：可从网上检索下载、可本地调用已有模组、也可自行制作 / 自研 mod（借鉴参考其他整合包的 mod 做成自己的 mod 同样允许）——效果优先，怎样能达到最好的效果就怎么来。不必因为不在上述清单里就放弃更好的方案；新找的 / 本地调用的 / 自研的模组，把准确信息（名称、版本、来源或自研说明、许可）补进 `02` 与 `docs/v14_progress.md` 即可，不存在“必须先请示才能用其他模组”的门槛。
4. **发布节奏**：V1.4 阶段成果（**V1.4.10**）与最终版 **V1.5.0** 分别对外发 GitHub Release（Gitee 同步仓库 / tag / 可用则同步 Release）。其余 V1.4.1–V1.4.9、V1.4.11–V1.4.16 是**内部可运行里程碑**：打 Git tag、过探针、更新进度日志，不对外发 Release。若 渐渐 之后要求某个小版本也公开发布，只在对应里程碑加打包步骤，不改变开发顺序。
5. **明确不做**：玩家格挡 / 盾反 / 弹反 / 精准弹反；Boss 韧性条 / 削韧 / 破防 / 处决窗口；Forge / Epic Fight 迁移；不直接盗用 Duelcraft 或其他整合包现成素材（允许借鉴其思路后自行制作模组 / 模型 / 动画 / 贴图 / 音效）；不得编造不存在的模组或下载地址。

---

## 3. 角色与决策边界

| 角色 | 负责 | 说明 |
|---|---|---|
| 渐渐 | 需求最终拍板、试玩、验收 | 大方向、数值体系、对外发布最终确认 |
| Terence | 特效指导、特效修改、动作 / 战斗表现审核 | 在每个审核节点给通过 / 修改意见；可调整特效与动作审美 |
| Terence 的 Agent（你） | 按 `01` 计划实施开发、构建、探针、性能优化、文档、打包、推送、发布 | 每个里程碑结束向 Terence 汇报；拿不准或触及红线先问，不要擅自扩大范围 |

**你必须先停下来的情况：**

- 实际基线（版本 / 文件 / 哈希 / 结构）与 `01` / `03` 记录不一致，且会影响计划可行性；
- 要改伤害、冷却、魂力、Boss 血量 / 阶段阈值、任务进度、存档 NBT 语义、默认模组列表，但计划里没写；
- 要引入来源不明或无授权使用的素材，或无法确认适配版本 / 许可的模组（**网上检索、本地调用、自行制作 / 自研模组都不在此列**，按效果优先直接评估采用，并把准确信息补进 `02` 与 `docs/v14_progress.md` 即可）；
- 模组下载哈希不符 / 找不到官方版本 / GeckoLib 与光影崩溃原因不明；
- 发现 V1.3.4 历史修复回归（副本退出不能飞、周期卡顿、右键交互失效等）；
- 发布前 Token 缺失 / GitHub 或 Gitee 权限不足，或需要对外公开未验收的包。

---

## 4. 最先执行的 30 分钟（V1.4.1 开始前）

1. 通读 `03` 第 1–3 节，核对目录存在（`D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133`、`work_uimod`、DIST、`server_test`）。
2. 打开 PowerShell，确认工具：
   - JDK 17：`& "D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe" -version`（应 17.x；不要用 PATH 的 JDK 8）；
   - Gradle：`work_uimod\tools\gradle-8.8\bin\gradle.bat --version`（先设 `$env:JAVA_HOME`）；
   - Python `python -X utf8 --version`；Git `git --version`。
3. 在交接包目录跑：
   ```powershell
   python -X utf8 .\verify_mods.py --check-dist
   ```
   预期 4 个既有依赖全部 PASS（Fabric API、Cloth Config、playerAnimator、Combat Roll）。
4. 确认 Git 状态：`git -C "D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133" status --short`；基线 `main` 应为 `dd28ae1`。
5. 按 `01` 的 **V1.4.1** 开始：打 `baseline-v1.3.4-v50` tag、跑 `_probe_v134_v50.py` 并记录 ALL_PASS、导出 160 / 53 / 魂兽清单、写时间轴规范与校验器、收编动作规范源。**不要先改游戏伤害或直接重写 160 技能。**
6. V1.4.2 需要新模组时，再执行：
   ```powershell
   python -X utf8 .\verify_mods.py --dir "D:\Users\32088\桌面\mc\work_gameplay\downloads\v14_mods" --download --groups new_required,new_candidate
   ```
   校验通过后才拷入临时测试实例；**不要**把 `geckoanimfix` 拷进去。

---

## 5. 每个里程碑的交付格式（给 Terence 审核）

每个版本结束，在你的汇报里固定给出：

1. 版本号（实际模组 / 数据包 / 资源包）与 Git commit / tag；
2. 本版本完成内容 vs 计划清单（偏差项单独列出并说明原因）；
3. 探针输出摘要（必须是 ALL_PASS，或明确 FAIL 项与处理）；
4. 性能数据（FPS / MSPT / hiccup / 内存；发版节点必填）；
5. 给 Terence 审核用的录屏 / 关键帧图 / 动作清单（动作批次 V1.4.3–V1.4.6、表现层 V1.4.8、旗舰 Boss V1.4.11、演出 V1.4.13、极境 V1.4.15 必填）；
6. 已知问题与回滚方式；
7. 是否需要 渐渐 / Terence 做决定的问题（没有就写“无”）。

**发版额外交付**：mrpack + PCL ZIP + 说明文档 + 哈希清单 + GitHub Release 验证结果 + 清理与维护文档更新记录。

---

## 6. 本交接包文件清单

| 文件 | 说明 |
|---|---|
| `README_先读我.md` | 本文件 |
| `01_计划书_V1.4.1到V1.5.0动作表现大改.md` | 完整分版本执行计划（与根目录计划书一致） |
| `02_模组与工具清单.md` | 模组 / 工具的精确版本、官方 URL、SHA、依赖、许可、禁止项 |
| `03_项目基线与操作手册.md` | 路径、构建、同步、探针、打包、Git / Release、清理规则 |
| `04_Duelcraft对照与设计原则.md` | 设计依据、我方不足、取舍边界 |
| `mod_manifest.json` | 机器可读模组清单（GeckoLib / Better Combat / Better Combat Particle / `geckoanimfix` 禁止项 / 4 个既有依赖） |
| `verify_mods.py` | 标准库校验 / 可选下载脚本（大小 + SHA-1 + SHA-512；不内置任何 jar） |

---

## 7. 一句话总结

**从 V1.4.1 开始，严格按 `01` 的 16 个里程碑（V1.4.1…V1.4.16）+ V1.5.0 顺序推进；每个里程碑过探针、打 tag、更新进度日志；只在 V1.4.10 与 V1.5.0 对外发 Release；模组和工具按 `02` + `mod_manifest.json` 下载校验，不准下错、不准装 `geckoanimfix`；每次交付先给 Terence 审核，最终由 渐渐 验收。**