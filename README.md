# 我的世界整合包：渐渐的斗罗之旅 V1.4.1

> **当前版本 V1.4.1（2026-12-27）**：模组 `douluo-ui-1.18.0-motion.140.jar` + 数据包 V1.4.1。本版两大项：① 按 G 双模式完整切换（战斗态/探索态：武魂常驻、屏蔽原版物品与交互、战斗 HUD 双行条替快捷栏、隐藏经验条/任务指引/小地图、锁槽禁背包，仅 G/死亡/睡觉退出）；② 修复 Terence 全面审计首批缺陷（海神九考重建范围与三叉戟、海神一考复位、海神套装渲染、药剂定义、41 个地标传送跨维度、跨维度选择器、战场禁模态商店无敌、武魂武器防吞与崩溃恢复、魂兽与试炼 Boss 同步、饱食度白嫖回血等）。完整记录见 `docs/说明文档/版本记录/V1.4.1.md`。以下为 V1.4.0 / V1.3.5 及更早版本的历史说明，接口和文件说明仍有效，模组版本号与交付包名以 V1.4.1 为准。

**RPG 开发交接 v0.5**　[开发顺序与演示](docs/atelier/rpg-v0.5/README.md) · [R01–R290 总索引](docs/atelier/rpg-v0.5/index.md) · [下载离线包](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/Douluo-RPG-v0.5-R001-290.zip) · [32 段样片](docs/atelier/rpg-v0.5/clips/README.md) · [《追隙》有声慢放](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/D05-289-290-reserve.mp4)

**RPG 开发交接 v0.4**　[给 DeepSeek 的任务与样片](docs/atelier/rpg-v0.4/README.md) · [R01–R205 逐项索引](docs/atelier/rpg-v0.4/index.md) · [下载完整离线包](docs/atelier/rpg-v0.4/DeepSeek-R001-205.zip?raw=1) · [流光破锋七镜慢放](docs/atelier/rpg-v0.4/screens/edge-study.mp4?raw=1)

**开发验收**　[斗罗实机录屏与命中核验](docs/atelier/recording/README.md) · [给 DeepSeek 的操作步骤](docs/atelier/recording/04-task.md) · [七杀剑光影对照](docs/atelier/recording/03-results.md)

## 战斗预览 2 · 1.3.5 分支

**[从这里试装并查看交接](preview/README.md)**　[战斗测试记录](preview/测试记录.md) · [调参与构建](scripts/motion/README.md) · [魂环引导](docs/魂环引导与吸收.md)

预览模组为 `douluo-ui-1.18.0-motion.135.2.jar`，与本分支的玩法数据包配套。请在独立副本试装，原版 `mod/build` 中的 JAR 仅用于比对。下文保留作者的基线说明，其中的旧版本号、摘要和哈希对应升级前的原包。


- **创作人**：渐渐
- **特效与审核**：Terence
- **游戏版本**：Minecraft 1.20.1（Fabric，fabric-loader 0.20.1）
- **模组**：`douluo-ui-1.18.0.jar`（11,263,264 字节，sha256 `8d534bdf900af1012be4964f9d16156e02e52f917c31c6065f43f5b09aa4d648`）
- **数据包**：v135 ｜ **资源包**：V1.3.3（未改）｜ **FTB 任务书**：三轨 13 章
- **整合包版本**：`1.3.5`（V1.3.5 测试版）
- **GitHub**：https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3
- **Gitee**：https://gitee.com/gradually-6517/douluo-journey-v1.3.3

## V1.3.5 更新摘要（完整叙事层 · 视觉小说对话系统重做）

- **客户端 `DialogueScreen` 全面重写**：不暂停世界、镜头保持游戏内视角；屏幕上下各 **8%** 电影黑边；左下磨砂玻璃面板显示说话人、身份、正文与角色立绘；正文 **45 字/秒**逐字显示（`F` / `Ctrl` 4 倍速）；右侧选项按钮宽 **200–300 像素**并随屏幕自适应，正文显示完 **0.05 秒**后开始、每隔 **0.08 秒**依次滑入，滑入完成前不可点击。
- **保留并强化对话无敌**：服务端按活动会话与商城模态窗口判定无敌（不只是界面遮挡），关闭对话/模态后恢复。
- **多页多说话人**：数据包用 `===== 说话人 · 场景 =====` 分页；支持 `H` 历史、`A` 自动、`F` 快进、`1~9` 数字键、空格/回车/右键翻页、`ESC` 关闭、`J` 30 秒内重开最近一次对话并恢复原页与已选状态。
- **服务端对话协议 v2**：`magic, sessionId, flags, revision, n, n × json`；`Session.used[]` 对一次性选项去重，5 tick 去抖 + 8 tick 宽限，重复请求回 `duplicate_one_time`；对话内打开商城，关闭后自动回到原对话节点。
- **Boss 战后后日谈与失败重试**：新增 `BossEpilogues`（13 位 Boss）；13 个 `reward_<key>.mcfunction` 输出 `[[DL_POST_WIN:<key>]]`，0.5 秒后自动弹出胜利后日谈；Boss 战场阵亡 0.5 秒后弹出失败重试对话（重试 / 离开）。
- **新玩家开场独白**：进服约 5 秒、主世界 24 格无敌对生物时自动播放无 NPC 旁白「第一章·血信」。
- **说明文档重排**：旧单文件 `斗罗大陆_V1.3.4完整说明文档.md` 拆分为 `docs/说明文档/`（6 份主题文档 + 7 份分版本记录），旧单文件从根目录、DIST 与仓库移除。
- **性能优化与验证**：沿用 v50 `PerfWatchdog`（`[douluo-perf]`）与局部化 NPC 巡检、HUD/指引缓存、命中盒签名差分；`_probe_v135.py` 静态 + 无头服务端动态全链路 `ALL_PASS`；正式实例 / DIST / `server_test` 三处同步一致。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `docs/说明文档/README.md` | **文档总索引**（按主题导航 + V1.3.5 摘要） |
| `docs/说明文档/01_玩家手册_V1.3.5.md` | 玩家手册：键位、1.5 视觉小说对话系统、武魂、魂环、魂骨、唐门、Boss、杀戮之都、海神九考、商城、FTB、主线、FAQ |
| `docs/说明文档/02_武魂与魂技资料.md` | 16 武魂 × 10 魂技完整表（160 条） |
| `docs/说明文档/03_Boss机制资料.md` | 13 位 Boss 技能与机制详解 |
| `docs/说明文档/04_作弊指令与测试命令.md` | 全部作弊指令（逐条用途）+ V1.3.5 `/douluo_shop`、`arena_try_*`、`/douluo_dialog_test` |
| `docs/说明文档/05_开发维护与验证.md` | 对话协议 v2、服务端/客户端实现、数据包改造、性能优化档案、构建/同步/打包/探针流程 |
| `docs/说明文档/版本记录/` | `V1.3.5.md`、`V1.3.4.md`、`V1.3.3.md`、`V1.3.2.md`、`V1.3.1.md`、`V1.3.0.md`、`更早版本摘要.md` |
| `docs/项目清理与维护文档.md` | 保留版本、清理规则、保留路径索引、注意事项与每次清理/发版记录 |
| `原始数据/` | 从根目录清理出的旧说明文档、重复参考图库压缩包等小体积历史文件归档 |
| `mod/src`, `mod/build.gradle` | 斗罗 UI 模组源码（服务端 + 客户端）与构建脚本 |
| `mod/build/douluo-ui-1.18.0.jar` | 当前已构建模组（对话 v2、`DialogBridge`、`BossEpilogues`、`PerfWatchdog` 等） |
| `datapack/douluo_gameplay` | 玩法数据包（v135：160 魂技、Boss 后日谈标记、多页神位对话、杀戮之都、百胜之路、任务奖励等） |
| `datapack/douluo_teleport` | 世界自带数据包（维度 / 群系 / 传送；含地狱路群系粒子优化） |
| `ftbquests/quests` | FTB 任务书（三轨分章 13 章） |
| `resourcepacks/Douluo_Motion.zip` | 160 个 playerAnimator 动作关键帧资源包 |
| `scripts/` | 同步 `sync_v135.py`、探针 `_probe_v135.py`、打包 `build_mrpack_v135.py` / `build_pcl_v135.py`、文档 `build_docs_v135.py` |
| `docs/外部评审/` | 外部评审《迭代路线与验收清单》等参考文档 |
| `Terence交接包_V1.4.1-V1.5.0/` | **给 Terence（及其 Agent）的 V1.4.1 → V1.5.0 动作表现大改交接包**：`README_先读我.md`、`01_计划书`、`02_模组与工具清单`、`03_项目基线与操作手册`、`04_Duelcraft对照与设计原则`、`mod_manifest.json`、`verify_mods.py` |
| `Terence交接包_V1.4.1-V1.5.0/boss出场动画/` | **13 位 Boss 单人出场动画样片**（12 位新制作 + `唐昊_出场动画_样片_v2.mp4` 验收标准，1080p/30fps/14.8s，每片独立配乐）；说明见该目录 `README_出场动画说明.md`，整包 ZIP 见 Release `terence-handover` |

## 历史版本要点（详见 `docs/说明文档/版本记录/`）

- **V1.3.4（v45~v50 热修）**：修复完成海神九考回主世界几帧（582 重叠村民 + 4,801 未加载杂物）；右键交互改为三维 AABB + 服务端同步命中盒 + `sendMessageToClient` 真正接入 `DialogScreen`；46 张角色立绘；战力公式与 Boss 推荐战力校准；神位后突破 100 级；v50 根治返回主世界约每 6 秒规律卡顿（45 个 `ensure_*` 502 条选择器局部化、唐门维护门控、海神祝福降频）+ 客户端 `PerfWatchdog`。
- **V1.3.3**：综合主线链、三重瓶颈、海神九考九岛链一考一景、右键交互 UI 化、视觉小说初版、觉醒师转盘；副本常驻退出按钮/L 退出与飞行恢复；魂环悬浮拾取按 V/右键 + 盘膝吸收（10/20/30/40/50 秒）；魂技侧栏冷却条；海神神装自定义外观；地狱路群系粒子 0.002 修复规律卡顿；160 魂技单伤害源与高环递增、Boss 数值与多人血量倍率、兽武魂附体/真身拆分。
- **V1.3.2**：魂骨匣 5 碎片合成、挑战令方案 B 彻底删除、杀戮之都百胜之路、战力方案 A（只显示总分）、FTB 任务书三轨 13 章。
- **V1.3.1**：唐门卡顿修复、魂环回血钳制、星斗/猎魂/落日三森林分层、六神位单线剧情与神赐魂环、大明二明判定范围。
- **V1.3.0**：唐门工坊与唐门秘境、金币栏（不占背包）、商城 UI 与商人 NPC、魂导器槽位与空间存储（20~100 格）。

## 整合包大文件与验证

- `.mrpack` 与 PCL `.zip` 约 500 MB+，超过 GitHub / Gitee 普通仓库单文件 100 MB 限制，需通过 Releases / 附件方式发布；本地产物：`渐渐的斗罗之旅V1.3.5测试版.mrpack`、`渐渐的斗罗之旅V1.3.5测试版-PCL.zip`（旧版保留最新 3 个版本：V1.3.5 / V1.3.4 / V1.3.3）。
- 无头服务端探针 `_probe_v135.py`：**ALL_PASS**（静态断言 + 动态：开场独白、对话无敌/解除、一次性选项拒绝、J 重开、商城返回、唐晨两页多说话人、Boss 胜利后日谈、Boss 战场阵亡失败重试、已完成 NPC 回归、无函数报错）。
- 历史清理归档：Releases 的 `raw-data` 标签、仓库 `原始数据/`；清理规则与记录见 `docs/项目清理与维护文档.md`。

## Terence 交接（V1.4.1 → V1.5.0）

- **交接目录**：`Terence交接包_V1.4.1-V1.5.0/`（7 个文档 / 清单 / 校验脚本，与本地 `Terence交接包_V1.4.1-V1.5.0.zip` 内容一致）；根目录 `渐渐的斗罗之旅_V1.4-V1.5动作表现大改计划书.md` 与本包 `01_计划书` 逐字节相同，不重复入库。
- **Boss 出场动画**：`Terence交接包_V1.4.1-V1.5.0/boss出场动画/` 共 13 个 MP4（12 位新制作 + 唐昊 v2 标准），说明见目录内 `README_出场动画说明.md`。
- **整包下载（GitHub Release `terence-handover`）**：`Terence交接包_V1.4.1-V1.5.0.zip`（文档包）与 `Boss出场动画_样片合集_13位.zip`（13 个出片无损合集，479.8 MB）。
- **阅读入口**：先读 `Terence交接包_V1.4.1-V1.5.0/README_先读我.md` → `01_计划书` → `02_模组与工具清单` → `03_项目基线与操作手册`；执行前先跑 `verify_mods.py --check-dist`。
- **模组来源规则（2026-12-26 澄清）**：模组来源不设限制——**可从网上检索下载、可本地调用已有模组、也可自行制作 / 自研 mod（允许借鉴其他整合包思路做成自己的 mod）**，效果优先；`02` 与 `mod_manifest.json` 是已核验的推荐基准，不是“只能使用”的白名单。唯一底线：不直接盗用 Duelcraft 或其他整合包现成素材、不编造不存在的模组或下载地址、禁止安装与 GeckoLib 4.8.6 冲突的 `geckoanimfix`。
- **⚠️ 基线时间差提醒（2026-12-26 上传时核对）**：交接包写于 2026-12-25 晚（当时基线 V1.3.4 / 数据包 v50 / 模组 1.17.2 / commit `dd28ae1`）；其后仓库已推进到 **V1.3.5（数据包 v135 / 模组 `douluo-ui-1.18.0.jar` / commit `75de44e` 起）**，并重排了 `docs/说明文档/`（旧单文件 `斗罗大陆_V1.3.4完整说明文档.md` 已移除）。`01` 计划正文（除 2026-12-26 模组来源规则澄清外）未改动；Terence 的 Agent 在 V1.4.1 打基线 tag 与核对哈希时，请以本仓库当前 `main` 与 `docs/项目清理与维护文档.md` 的 V1.3.5 记录为准（新增能力：视觉小说 `DialogueScreen`、对话协议 v2、Boss 战后后日谈/失败重试、`BossEpilogues` 等），不要回退到 V1.3.4。