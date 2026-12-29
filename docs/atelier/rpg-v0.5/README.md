# 斗罗之旅 · RPG 开发交接 v0.5

**[下载离线交接包](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/Douluo-RPG-v0.5-R001-290.zip)**　·　[直接看《追隙》有声慢放，17.62 秒](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/D05-289-290-reserve.mp4)　·　[32 段样片与声音标记](clips/README.md)

解压后双击 `rpg-v0.5/index.html`。先看《追隙》，再点「打开练习页」。选择「对手退开」，看见「出刃可预按」时点一次 J，等它收剑。下一轮重复操作，在挥空后松开再点一次 J。只有第二轮会重新出平刺。

[![追隙 · 同一按键在四种接触结果下的对照](screens/reserve.jpg)](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/D05-289-290-reserve.mp4)

## 要改什么，怎样验收

| 要做的事 | 从哪里开始 |
|---|---|
| 交给 DeepSeek 分步接入 | [开发顺序与不能改的规则](00-start.md) · [复跑说明](reproduce.md) |
| 找到任意编号 | [R01–R290 索引](index.md) · [本轮 85 项正文](rules-206-290.md) · [上轮 R01–R205](../rpg-v0.4/README.md) |
| 把需求分给研发和测试 | [逐项验收表](acceptance.tsv) · [机读需求](requirements.json) · [本轮验收细目](studio/docs/验收索引.md) |
| 复现振刀、切入、弹刀与续剑 | [动作与判定](duel/接入说明.md) · [代码、测试与公开重建](duel/README.md) · [声音一致性](checks/audio.json) |
| 接入第一人称与三连 | [剑气和持剑手](blade/README.md) · [平刺、返撩、截月](combo/README.md) |
| 查不同武魂、首领与材质 | [435 条动作或伤害来源](studio/catalog/actions.tsv) · [接触、退场、跟随和护法的实现参考](studio/README.md) |

## 进度边界

本次增加 R206–R290，前 205 项保留原路径。435 行包含连段、衍生伤害和试炼来源，用于查表。实际完成情况须按构建、场景和实测记录填写。未定问题仍标在实施页，尤其是 R274 的低檐策略次序和 R276 的已戴镯起手。

32 段视频合计约 9 分 10 秒。离线包自带《追隙》预按版和 10 个振刀练习页，其他新片按需下载。10 段振刀成片保留此前评审的声音，交互页按实际命中实时触发独立合成音效。早期《卸锋》只看动作，反击输入以 R278 的第二拍为准。

直接用 Git 的同学，在仓库根目录打开 `docs/atelier/rpg-v0.5/index.html`。在 GitHub 网页上点 HTML 默认看源码，完整交互请下载或拉取。保留两个版本的目录层级，旧编号才能定位到原文。

这份交接包含离线演示、实验代码、测试和说明。没有改动游戏运行代码、存档或正式版发布。MC 客户端、联机同步与实际伤害仍需在接入后验证。复跑前可用 [SHA-256 清单](SHA256SUMS.txt) 核对文件。

[唐门后续灵感](00-start.md#tangmen) 留作身法参考。体力条另起一轮，本版编号到 R290 为止。
