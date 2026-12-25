# 我的世界整合包：渐渐的斗罗之旅 V1.3.4 测试版

- **创作人**：渐渐
- **特效与审核**：Terence
- **游戏版本**：Minecraft 1.20.1（Fabric，fabric-loader 0.20.1）
- **模组**：douluo-ui-1.17.2.jar（含 v50 性能看门狗等全部热修）｜ 数据包 v50 ｜ 资源包 V1.3.3（整合包版本 `1.3.4`，V1.3.4 测试版）
- **GitHub**：https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3
- **Gitee**：https://gitee.com/gradually-6517/douluo-journey-v1.3.3

## 仓库内容

| 路径 | 说明 |
|---|---|
| docs/斗罗大陆_V1.3.4完整说明文档.md | V1.3.4 完整说明文档（含全部玩法、数值、作弊指令与更新记录） |
| docs/项目清理与维护文档.md | 清理规则、保留路径索引、注意事项与每次清理记录（每次发版后更新） |
| 原始数据/ | 从根目录清理出的旧说明文档、重复参考图库压缩包等小体积历史文件归档 |
| mod/src, mod/build.gradle | 斗罗 UI 模组源码（服务端 + 客户端）与构建脚本 |
| mod/build/douluo-ui-1.17.2.jar | 已构建模组（含 SkillAnimPlayer、PureParticleFx、CombatPowerManager 等） |
| datapack/douluo_gameplay | 数据包（160 魂技、Boss、杀戮之都、地狱路、百胜之路、任务奖励等） |
| datapack/douluo_teleport | 世界自带数据包（维度 / 群系 / 传送；V1.3.3 第四批起纳入版本管理，含地狱路群系粒子优化） |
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

## V1.3.3 第二批更新

- 160 魂技单伤害源（78 个去重、29 个补魂力弹）与高环递增（1.00→1.65）；七杀剑专项数值表
- 10 个高抗性技能免伤窗口收窄；13 位 Boss 血量重排（胡列娜改中性载体 vindicator）
- 多人血量倍率 `1 + 0.70×(N−1)`（修复服务端玩家计数漏计），等级动态难度（`/tag @s add dl_dyn_challenge`）
- 兽武魂附体 `dl_possessing` 与真身 `dl_zhen_on` 拆分（15s / 60s 冷却，伤害 ×1.20）
- 逐环属性：主属性 100%、其余属性 30%；C 面板显示主属性与说明
- 回蓝：每秒额外 `floor(等级/20)`（80 级约 6/s）
- Boss 伤害 ×0.55，阶段倍率 1.08 / 狂暴 1.10；文档新增第十七章
- 探针：`probe_v132.py` 与 `probe_v133_batch2.py` 均 **RESULT: ALL PASS**

## V1.3.3 第三批更新

- **四个副本新增退出入口**（Boss 战场 / 海神九考 / 唐门秘境 / 杀戮之都）：副本维度右侧常驻「离开副本 [L] 确认」按钮，ESC 菜单左上角同步显示可点击按钮，按 L 弹出二次确认（`LeaveDungeonScreen` 客户端界面）；也可用 `/trigger dl_trigger set 900`。退出后会按维度清理副本状态、保留神位进度（海神九考保留 `dl_seagod`，仅重置本次运行时计数）。
- **海神九考返回主世界卡顿修复**：
  - 主世界自然杂物定时清理（每 5 秒）：树苗/树枝/种子/雪球/睡莲/花等掉落物超过 10 秒未拾取即清理，苹果/羽毛保留 60 秒；使用 `data get` 读 Age 写入实体计分板再按分数清理（修正实体 `nbt={Age:..}` 不支持区间导致清理失效的问题）。
  - Boss 战场 `forceload` 由 2401 区块缩减至 169 区块（`-6 -6 6 6`）。
  - 海神领域 `ensure_realm` 改为 5 秒一次；`blessing` 延长至 7 秒、粒子 5 秒一次；离开后 `cleanup_on_empty` 清理残余考验生物。
- **魂技冷却可视化**：长按 R 呼出魂技侧栏后，每个魂技增加冷却进度条与剩余秒数，文字/进度条自适应缩放，不超出侧栏范围（此前第 5~10 魂技冷却读不到的问题已在第一批修复）。
- **海神神装外观重做**：新增自定义装备 `douluo:seagod_helmet / chestplate / leggings / boots`（护甲 3/8/6/3、耐久 450/660/620/540、韧性 3.0、击退抗性 0.1），自带自绘海神铠甲材质与物品图标；已完成海神九考的旧存档进入时自动把旧下界合金版海神神装迁移为新版（`seagod/migrate_armor` + `dl_sg_armor_v2` 标记）。
- **说明文档重排**：`docs/斗罗大陆_V1.3.3完整说明文档.md` 重构为四部分——玩家手册（1~13 章）、附录 A/B、附录 D 作弊指令完整版、版本记录（按第三批→更早倒序）；全部作弊指令逐条标注用途。
- **探针**：`probe_v133_batch3.py` **RESULT: ALL PASS**（含退出按钮分发、神装迁移、杂物清理、global/second_tick 完整性）。

## V1.3.3 第四批更新（`1.3.3-test-v43`）

- **修复杀戮之都 / 地狱路规律性卡顿**：地狱路桥面实际群系为 `shalu_city` / `shalu_outskirts`，开阔长桥导致群系环境粒子每秒生成数百至上千个；`douluo_teleport` 中全部 9 个带粒子的杀戮之都群系统一降为 `probability: 0.002`（地狱路实际群系下降约 15 倍，`shalu_hellroad` 0.08 → 0.002 下降约 40 倍），保留稀疏灰烬 / 绯红浮尘氛围。
- **流程**：`douluo_teleport` 纳入 `datapack/douluo_teleport` 版本管理，`scripts/sync_v133c.py` 增加三处同步与粒子概率断言；重新打包 `1.3.3-test-v43` mrpack 与 PCL ZIP。
- **生效提醒**：世界数据包在存档加载时读取，更新后需退回标题界面重新进入存档或重启游戏。
- **验证**：四份存档副本与源目录 JSON / 概率 / 目录树哈希一致；无头服务端启动并进入杀戮之都无 ERROR（`Done (5.181s)`）。

## V1.3.3 第五批更新（`1.3.3-test-v44`，内部 V1.3.4 收尾）

- **魂环悬浮掉落**：魂兽掉落的魂环改为 `InteractionEntity + ItemDisplay` 悬浮光环（1 格高、年份颜色、5 分钟、同世界最多 40 个、60 秒击杀者保护），靠近按 **V** 或右键拾取入包，不再直接进背包或变成原版掉落物。
- **盘膝吸收**：背包右键魂环进入盘膝吸收，魂环在头顶旋转；百年 10s / 千年 20s / 万年 30s / 十万年 40s / 神赐 50s；受击打断且不消耗魂环，可重新开始；神赐魂环自动吸收并支持被打断自动重试；完成后播放收束特效并写入魂环、修为与属性。
- **飞行修复**：修复从副本按 L 返回主世界后无法飞行；`GrowthManager` 增加跨维度后 100 tick 重发飞行能力包与每 40 tick 兜底同步。
- **海神神装模型修复**：补齐四件神装物品模型 JSON 缺失的结尾花括号，修复模型加载失败 / 图标异常。
- **性能优化**：魂环附近视觉 10Hz 更新、远离玩家不写元数据、恢复扫描 40 tick / 32 格；客户端拾取提示 250ms 节流。
- **新增/更新探针**：`_probe_v134_ring.py` 全项 ALL_PASS；`_probe_v134_flight.py` 海神领域 / 直接跨维 / 杀戮之都退出恢复飞行 PASS；`_probe_v134.py` 50 项、`_probe_v134_seagod.py` 16 项、`_probe_v134_plot.py` 19 项 ALL_PASS。

## V1.3.4 更新（`1.3.4` · 卡顿根因与唐晨对话修复，数据包 v45）

- **修复完成海神九考回到主世界只有几帧**：实测正式存档主世界有 **582 个村民**，16 个 `dl_npc_*` 势力 NPC 每个重叠 38~42 份在同一坐标（圣魂村觉醒师 40 份），另有 **4,801 个未加载区块掉落物**（3,397 个 `Age=0`）。根因是 `world_npcs` 在 `load` 时对未加载区块重复 `summon`。
  - 模组新增 `LagGuardManager`：`ENTITY_LOAD` 时带 `dl_npc*` 标签村民同标签 24 格内只保留 1 个；无主自然杂物（树苗/树枝/种子/雪球/睡莲/苹果/羽毛等）加载即丢弃，带自定义 NBT 或 `Owner`/`Thrower`（玩家丢出/投掷器）保留。
  - 数据包：`world_npcs` 16 条召唤加 `if loaded X Y Z`；新增 `perf/dedupe_npcs_near` 每 5 秒清理玩家 64 格内重复 NPC；`pack.mcmeta` 升级 v45。
- **修复右键无法和唐晨对话**：客户端 2.6 格内直接交互（不再要求平视脚下 marker 达到 0.80 点积），魂环拾取跳过 NPC `InteractionEntity`；服务端按命中 NPC 后缀加临时 `dl_click_*` 标签走 46 条 `interact/use_story_clicked` 精确分支，修复串人与无反应。
- **验证**：`_probe_hotfix_v134.py` 全部 PASS（NPC 去重、自然杂物清理、自定义雪球/树苗与玩家 Thrower 树苗保留、唐晨精确点击函数无报错且标签清理）；`_probe_v134.py` 50 项 ALL_PASS（平均 tick 11.7ms）。

## 整合包大文件

`.mrpack` 与 PCL `.zip` 约 528 MB，超过 GitHub / Gitee 普通仓库单文件 100 MB 限制，需通过 Releases / 附件方式发布（本地产物：`渐渐的斗罗之旅V1.3.4测试版.mrpack`、`渐渐的斗罗之旅V1.3.4测试版-PCL.zip`）。

历史版本与清理归档：Releases 的 `raw-data` 标签保存旧整合包压缩归档；仓库 `原始数据/` 保存旧说明文档与重复参考图库 zip；清理规则与记录见 `docs/项目清理与维护文档.md`。

## 验证

无头服务端探针 `probe_v132.py` / `probe_v133_batch3.py` / `_probe_v134.py` / `_probe_v134_seagod.py` / `_probe_v134_plot.py` / `_probe_v134_ring.py` / `_probe_hotfix_v134.py`：**ALL PASS**；`_probe_v134_flight.py` 验证离开副本恢复飞行；第四批地狱路粒子修复以无头服务端启动 + 进入杀戮之都验证（无 ERROR / 解析失败）。
