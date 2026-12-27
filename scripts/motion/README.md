> 当前分支的构建、装包和验收以 [1.4.1 Atelier 交接](../../docs/atelier/交接.md) 为准。下方旧预览的打包步骤只供历史复现。

# 战斗预览开发交接

试玩入口和依赖见[安装页](../../preview/README.md)。当前目录用于维护源码和资源。编译游戏 JAR 只读已经生成的资源，平时改 Java 无需重烘全部模型和工程。

## 先找对文件

| 调整目标 | 维护入口 | 一起核对 |
|---|---|---|
| 伤害、耗蓝、冷却、攻击范围 | [combat.json](../../mod/src/main/resources/data/douluoui/combat.json) | `CombatBook`、`SkillCastController`、`StrikeArea`、`SkillEffects` 与同名 `skills/wN_sM.mcfunction` |
| 16 个武魂的普攻、强化、资源 | `BasicAttacks`、`SpiritStyle`、`Fighter` | `basic.cjs`、`player_skeleton.py`、`PlayerStage` |
| 格挡、闪避、弹刀、处决 | `GuardRules`、`Defense`、`BossBattle` | `CombatInput`、`GuardChecks` 与 H 手册的训练页 |
| 武魂真身和魂环 | `CombatEvents`、`RingLead`、`RingTiming`、`SoulRingAbsorbManager` | `RingStage`、`LooseRings`、`LeadStage`、`MeditationStage` |
| 魂环属性、伤害跳数和控制 | `ElementSystem`、`SkillEffects`、`RingMeta` | 灼烧按来源计时，血条、护盾和临时血分别看 `VitalHud` 与 `Fighter` |
| Boss 动作、形态、血条与换场 | `BossPattern`、`BossBattle`、`EncounterPhase`、`ArenaAtlas` | `BossStage`、`BossTelegraph`、`BodyRig` 及 `boss/arena_*` |
| 首胜、战利品与异常退出 | `ArenaParty`、`SpiritHonors`、`SoulBeastManager` | `boss/victory_*`、`boss/reward_*`、`boss/relic_*` 与成就表 |
| 镜头、状态、热扰动 | `SceneOptions`、`CameraMotion`、`StatusScene`、`GroundImprint` | `FrameBudget`、`SceneDirector`、`PhotonLayer` 及世界渲染钩子 |

服务端 Java 在 [mod/src/main/java/com/douluo/ui](../../mod/src/main/java/com/douluo/ui/)，客户端 Java 在 [mod/src/client/java/com/douluo/ui/client](../../mod/src/client/java/com/douluo/ui/client/)。玩法函数在 [gameplay](../../datapack/douluo_gameplay/data/douluo/functions/gameplay/)。多人时服务器结算时间、位置、消耗和奖励。单人游戏内置同一套逻辑。

### 改数值

- 一个服务器刻通常为 50 毫秒。伤害预算分为直接各段、持续伤害和一次追击。先比较同等级、同魂环、同距离下的首目标完整伤害，再看多目标与控制收益。不要叠加数据包的第二套伤害命令。
- 施法倍率为 `(1 + 等级 × 0.025) × (1 + 魂环加成) × (1 + 魂骨攻击) × (1 + 增伤) × (1 − 虚弱)`。增伤含真身 20% 与连携每层 4%，总计上限 40%。治疗、护盾与控制各自有独立参数。
- 队伍参考级取等级中位数与最低级加五的较小值。主战场普通模式沿用首领参考级，追阶模式取两者中较高值。有效人数上限 8。生命倍率为 `(1 + 0.70 × 额外人数 − 0.16 × 计入辅助数) × 当前级基准 DPS / 参考级基准 DPS`，计入辅助数不超过额外人数。入场后固定，两阶段拆分同一个总预算。
- 首领每段按参考生命百分比、阶段、护甲、抗性、首领虚弱和玩家应对方式折算。玩家 40 刻内的受控首领伤害预算为最大生命的 45%，与自然环境伤害分开。真实生命、原版吸收盾和技能临时血分别展示。可在[战录](../../preview/作者资料/魂师战录.html)中对比普通与追阶两种打法。
- `w6_s10` 的攻击是长 26 格的光束，友军净化与护盾另按施法者周围 26 格、上限 8 人结算。点地混合技的伤害和友方区域使用同一落点。雷霆龙首命中感电目标时抑制 20 刻技能，可打断尚未完成的非红光蓄势，已出手的攻击不回滚。
- `dl_arena_round` 记录玩家获准参加的场次。直接调试传送不等于获得名额。普通战不依赖处决才发奖励。掉线时没有在线参战资格的玩家不会获得其他场次的战利品。

## 检查与构建

下列命令都从仓库根目录执行。Python 3.10 及以上即可进行静态检查与打包。开发构建使用 JDK 17、Gradle 8.8、Fabric Loom 1.7.4。首次走 Gradle 构建时需要正常的依赖源。

```sh
python -X utf8 scripts/motion/verify.py
gradle -p mod --no-daemon build
python -X utf8 scripts/motion/verify.py --jar mod/build/libs/douluo-ui-1.18.0-motion.140.jar
python -X utf8 scripts/motion/handoff.py --jar mod/build/libs/douluo-ui-1.18.0-motion.140.jar update.zip
```

`check` 会执行 `verifyGuard` 和 `verifyCombat`。若直接用已交接 JAR，省略 Gradle 步骤，改用 `preview` 里的文件。检查覆盖完整性、路由、数值规则、数据包与资源匹配。网络时序、多人连接与美术质量需要另做实机检查。交接件具体采用的构建环境与已运行项目见[测试记录](../../preview/测试记录.md)。

## 调动作与粒子

1. 对一招先改 `combat.json` 的时机与范围，再改 `assets/douluo/data/moves.json` 里的姿势轨迹说明。后者保存早期动作稿和参考叙述，以 `combat.json` 为战斗结算依据。
2. 普攻与衔接动作由 `node scripts/motion/basic.cjs` 生成。剑气和发射轨迹用 `node scripts/motion/bake.cjs`，需要 Node 20 以上。随后执行 `python scripts/motion/player_skeleton.py` 生成玩家关节轨迹。保留 `resourcepacks/Douluo_Motion.zip` 中供 Player Animator 使用的 160 份技能动作。
3. 重建主首领及形态用 `atelier.py`，额外试炼用 `trials.py`，武魂装备模型用 `spirits.py`。只有更改相关源数据时才需执行。改变模型尺寸后检查首领骨骼碰撞盒和第一人称手臂。
4. 使用[Photon 创作包](../../preview/Photon_456组可编辑工程与材质.zip)。从 `author/status/water.fxproj` 对照水球的蓄流、交叉旋转、破面与收束。修改一招时复制其工程，保留同名相对路径导出 `.fx`，再检查同一时刻的轮廓、动作与判定。运行资源位置是 `mod/src/main/resources/assets/douluoui/fx`。程序绘制的轨道、体积轮廓、地面反馈和镜头与 Photon 叠加。
5. 批量重制可用 `python scripts/motion/emitters.py photon-export` 生成 `layers.json`。在装有 Photon 的独立开发客户端中把本目录的 `PhotonWriter.java` 放到其编辑器工具源码集，在资源加载结束后于渲染线程每帧调用 `PhotonWriter.pulse()` 直至返回 true。写出器是编辑工具，不装入玩家 JAR。重建材质和运行时分类使用 `materials.py` 和 `silhouettes.py`。
6. 旧模型兼容包可用 `python scripts/motion/fix_pack.py Douluo_Gameplay.zip Douluo_Repair.zip` 从自己的原始资源包生成。脚本只写新路径。需要一起打包时给 `handoff.py` 增加 `--repair Douluo_Repair.zip`。

## 维护战场和地标

`architecture.py` 与 `masonry.py` 生成 13 份 `.dlb`。新战场仅在独立的 `douluo:boss_arena` 平坦维度生成，第一座中心为 (8200, 26, 8200)，每座向东间隔 512 格。四场双阶段战斗的上层 Y 为 118。换场前要验证识别方块、落脚点和唯一胜负标记。旧区域缺少上层时保留当前楼层，不在存档里强行重铺。

```sh
python -B scripts/motion/architecture.py
python -B scripts/motion/towns.py
python -X utf8 -B scripts/motion/estate.py "preview/地标增建/山海舆图.html"
python -X utf8 -B scripts/motion/atlas.py "preview/作者资料"
javac --release 17 -encoding UTF-8 -d build-gallery scripts/motion/WorldGallery.java
jar -cfe WorldGallery.jar WorldGallery -C build-gallery . -C scripts/motion/world towns.dlt
```

地标工具不需要 Minecraft 依赖。使用方法见[地标增建](../../preview/地标增建/README.md)。只把蓝图、源码与通用工具纳入交接。存档、服务器列表、账户信息、游戏日志和本机测试工具留在本地。
