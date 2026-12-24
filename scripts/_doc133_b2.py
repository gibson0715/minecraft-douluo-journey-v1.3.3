# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\斗罗大陆_V1.3.3完整说明文档.md")
t = p.read_text(encoding="utf-8")
add = """

---

## 十七、V1.3.3 测试版更新内容（长期大改第二批 · 全量平衡与机制落地）

> 按《迭代路线与验收清单》第二批执行，并同步修复探针发现的问题。旧值均保留在 `backup\\v133_pre_batch2_20261224_133447` 与本节偏差记录中。

### 1. 魂技单伤害源与 160 技能数值重排
- **单一伤害源**：160 个 `skills/w*_s*.mcfunction` 中，78 个存在多段 `run damage @s` 直伤的技能仅保留伤害最高的一条，删除其余重复结算；29 个原本没有直伤的技能（含 w13 / w14 / w15 等辅助向武魂）追加「魂力弹」直伤：施法后沿视线 6 格处 4.2 格半径内结算 `18 + 槽位×4` 点魔法伤害（`dl_caster` 标记 + 粒子 + 清除标记，同一目标只结算一次）。
- **高环递增系数**：其余 15 个武魂保留的最高直伤按槽位乘以 `1.00 / 1.06 / 1.12 / 1.18 / 1.25 / 1.32 / 1.40 / 1.48 / 1.56 / 1.65`（保留 1 位小数），高环不再与低环同伤。
- **七杀剑（w5）专项试制表**：
  | 魂技 | 旧值 | 新值 | 备注 |
  |---|---|---|---|
  | s1 七杀斩 | 多段 | 46 | 单段 |
  | s2 剑影双绝 | 多段 | 64 + 64 | 10.5 格半径 3.9 与 17.5 格半径 4.5 两站点，同一目标受击保护只结算一次 |
  | s3 | 多段 | 78 | 单段 |
  | s4 七杀真身 | 多段 + 12s 抗性/速度/力量 | 104 | 自身 speed / strength / resistance 持续时间 12s → **3s** |
  | s5–s10 | 多段/同伤 | 112 / 132 / 156 / 182 / 212 / 250 | 逐环递增 |
- **纯辅助技能**：辅助向武魂虽保留治疗/增益本体，也通过魂力弹获得基础伤害，不再出现「放了技能完全不掉血」；治疗转攻与辅助耗蓝专项仍列为后续批次。

### 2. 免伤窗口收窄（10 个高抗性技能）
| 技能 | 旧效果（resistance） | 新效果 |
|---|---|---|
| w16_s6 | 高幅长时 | 3s · amp4 |
| w13_s8 | 长时 | 6s · amp1 |
| w13_s9 | 长时高幅 | 1s · amp4 |
| w13_s10 | 长时 | 5s · amp1 |
| w15_s8 | 长时 | 6s · amp1 |
| w15_s9 | 长时高幅 | 2s · amp4 |
| w15_s10 | 长时 | 5s · amp1 |
| w14_s9 | 长时高幅 | 3s · amp4 |
| w14_s10 | 长时 | 5s · amp1 |
| w11_s9 | 长时高幅 | 3s · amp4 |

方向不变：高幅（amp4）只留给 1–3 秒短招架窗口，长时（5–6 秒）一律降为 amp1，避免「开技能近乎无敌」。

### 3. 13 位 Boss 血量重排与中性载体
| Boss | 旧 HP | 新 HP | 备注 |
|---|---|---|---|
| 胡列娜 hu_lie_na | 7200 | **2800** | 召唤载体由 `minecraft:witch` 改为 `minecraft:vindicator`（不再刷女巫） |
| 邪月 xie_yue | 8000 | **2800** | |
| 焱 yan | 9500 | **3200** | |
| 唐三 tang_san | 14000 | **4800** | |
| 古榕 gu_rong | 28000 | **9400** | |
| 唐昊 tang_hao | 46000 | **11800** | |
| 波塞西 bo_sai_xi | 78000 | **17000** | |
| 比比东 bi_dong | 96000 | **18600** | |
| 唐晨 tang_chen | 105000 | **23800** | |
| 冰碧帝皇蝎 ice_scorpion | 110000 | **23800** | |
| 泰坦巨猿 titan_ape | 120000 | **23800** | |
| 天青牛蟒 azure_bull_python | 130000 | **23800** | |
| 深海魔鲸王 deep_sea_whale | 180000 | **32500** | |

`spawn_*` 与 `do_*` 两处同步修改 Base 与 Health 属性，避免重载后回弹。全部落在《迭代路线》首测区间内（如胡列娜/邪月 2400–3300、唐三 4100–5600、比比东 16200–21000、魔鲸 27000–38500）。

### 4. 多人血量倍率与动态难度
- **多人倍率**：开场按 Boss 64 格内非旁观/非创造玩家数 `N`（上限 8）锁定：`倍率 = 1 + 0.70 × (N − 1)`。2 人 1.70×，3 人 2.40×，8 人 5.90×。开场后迟到者不会继续抬血；Boss 打上 `dl_boss_n_<N>` 与 `dl_boss_dyn_<百分比>` 标签便于排查。
- **修复计数缺陷**：原先用 `getEntitiesByClass(ServerPlayerEntity.class, box, …)` 在专用服务端会把其他玩家漏计（表现为 2 人仍按 1 人血量）。现改为遍历 `world.getPlayers()` 并按 64 格平方距离筛选；实测 2 人邪月血量 2800 × 1.70 = **4760**。
- **动态挑战**：任一参战者带有 `dl_dyn_challenge` 标记时启用。中位等级向下取整到十级，不低于该 Boss 门槛等级、不高于 90；每高于门槛 10 级，Boss 血量再 +25%（`dynMul = 1 + 0.25 × (有效等级 − 门槛) / 10`），并在 48 格内用 actionbar / 聊天提示当前档位。示例：80 级角色挑战胡列娜（门槛 20）→ 有效等级 80，`dynMul = 2.5`，2800 × 2.5 = **7000**。
- **Boss 门槛等级表**：胡列娜/邪月 20、焱 25、唐三 30、古榕 50、唐昊 60、波塞西 70、比比东 75、唐晨/冰蝎/泰坦/天青 80、深海魔鲸王 90。
- 启用方式：`/tag @s add dl_dyn_challenge`（关闭：`/tag @s remove dl_dyn_challenge`）。

### 5. 附体与真身拆分（不再每秒被清）
- **根因**：`wuhun/tick.mcfunction` 原先每 20 tick 清掉 `dl_possessing` 与 `dl_zhenshining`，导致兽武魂附体与真身在 1 秒内失效。
- **附体**：删除每秒清 `dl_possessing`；9 个兽武魂（2/3/4/6/8/9/11/12/16）的 `on_form_{2,3,4,6,8,9,11,12,16}` 首行主动 `tag @s add dl_possessing`，收回武魂（`wuhun/off`）时统一清理。
- **真身**：新建 `zhen/begin.mcfunction`（施加 `dl_zhen_on`、`dl_zhen_time=300` 即 15 秒、`dl_cd_true=1200` 即 60 秒冷却并 actionbar 提示），重写 `zhen/end.mcfunction` 清除标记；16 个含「真身」字样技能在施法标记后自动触发 `zhen/begin`（冷却中不重复触发）；`wuhun/off` 的清理改为只清 `dl_zhen_on` 且重置 `dl_zhen_time=0`。
- **数值**：真身期间技能伤害与近战伤害 **×1.20**（`LivingEntityMixin` 与 `DouluoUiMod` 两处同步）。

### 6. 逐环属性与混搭收益（RingMeta）
- 新增 `RingMeta.attrAccum` / `ringAttr` / `totalDamageMultiplier`：每个魂环独立判定主属性，**主属性 100% 生效，其余属性按 30% 生效**；`LivingEntityMixin` 的命中属性触发由「只取最高一环」改为 `1..rings` 逐环遍历，非主属性 ×0.30 后结算；`dominantAttribute` 改由 `attrAccum` 计算。
- 客户端 `RingInfoUtil` 新增 `ringStrength(int)` 与 `primarySummary(client)`；C 面板（`CultivatorScreen`）魂环区标题改为「【魂环】主属性名 + 强度 ｜ 其余属性保留 30% ｜ 年份加成 +X%（逐环触发，年份越高越强）」。

### 7. 魂力回复
- `load.mcfunction` 新增 `dl_mana_extra` 计分板；`mana/tick.mcfunction` 每 20 tick（1 秒）按等级段 20/40/60/80 各 +1 蓝，即 **每秒额外回复 `floor(等级/20)` 点**（80 级 +4/s），叠加原 2/s 后 80 级约 **6 蓝/秒**；实测 80 级 5 秒回 31 蓝，符合预期。

### 8. 13 位 Boss 伤害与阶段倍率
- `BossSkillManager.Actor.damageMul()` 改为 `skillDamageMul(key) × 0.55`；二阶段倍率旧值 **1.15 → 1.08**，狂暴倍率旧值 **1.20 → 1.10**；领域伤害（`tickDomain`）已同步吃到 ×0.55 缩减。
- 13 位 Boss 伤害实测校准与死亡回放日志列入后续批次（本轮仅静态与公式校准）。

### 9. 排查与验证
- **专项探针** `probe_v133_batch2.py`：静态 11 项全部 PASS；运行时：
  - `mana_regen_lv80_about_30_in_5s` PASS（5 秒 31 蓝）
  - `zhen_tag_on` / `zhen_timer_300`（实测 274）/ `zhen_cd_1200`（实测 1166）/ `zhen_auto_end_removes_tag` PASS
  - `possess_tag_persists` PASS
  - `hu_lie_na_base_2800_player_not_witch` PASS（2800 血，载体为 v​indicator）
  - `hu_lie_na_dynamic_lv80_7000` PASS（2800 × 2.5 = 7000）
  - `xie_yue_2p_4760` PASS（2 人 2800 × 1.70 = 4760）
  - `no_command_errors` PASS
  - **RESULT: ALL PASS**
- **主探针** `probe_v132.py`：**RESULT: ALL PASS**（无回归）。
- 模组 `douluo-ui-1.17.1.jar`（588 KB 级，第二批 Java 改动）构建成功并四处同步（开发 profile / DIST / server_test / gen6）。

### 10. 性能与卡顿防护（本轮复核）
- `tickMultiScale` 在 `playerScale > 0` 后立即返回，不再每 tick 遍历玩家与标签；仅在 Boss 首次锁定倍率的 tick 做一次 64 格玩家列表扫描。
- `RingMeta` 属性计算按 9 环小数组循环，无集合分配热点；`LivingEntityMixin` 仅在命中时遍历 `1..rings`（≤9 次）。
- `SkillFxManager` 继续使用 `PENDING` 队列延迟合入 ACTIVE，避免迭代中修改集合导致的崩溃与重复粒子；`PureParticleFx` 单次施法尘埃粒子总数 ≤30，5 个站点。
- 动态难度提示按等级档位变化时才广播，不逐 tick 刷屏。
- 数据包真身 hook 只在 16 个真身技能内执行一次 `execute unless score dl_zhen_time matches 1..`，冷却中直接跳过。

### 11. 偏差与遗留记录
- 偏差：`w5_s4` 自身增益由 12s 缩到 3s（按路线意图，旧值记录于此）；Boss 阶段倍率 1.15/1.20 下调为 1.08/1.10；胡列娜召唤载体 `witch → vindicator`。
- 探针修复：多人倍率最初测出 2800（n=1），定位为专用服务端 `getEntitiesByClass(ServerPlayerEntity.class, …)` 不返回其他玩家，改用 `world.getPlayers()` 后通过；同时探针在开战前清理旧 Boss 残留，避免选到上一轮实体。
- 尚未落地（明确保留至后续批次）：12 套四环「真身」迁回七环（旧存档兼容）、C 面板动态挑战勾选按钮（当前用 `/tag`）、百胜截杀失败恢复/单次出场复查、魂骨每 5 匣自选部位与同品质换属性、`.sdp` 点云与 GLSL 点精灵渲染、Better Combat 评估、13 Boss 伤害实测校准与死亡回放、纯辅助耗蓝/治疗转攻。
- 动作与纯粒子为首次接入，实机观感仍请 Terence 审核反馈后微调。
"""
if "## 十七、V1.3.3" not in t:
    p.write_text(t.rstrip() + add, encoding="utf-8")
    print("appended", len(add))
else:
    print("already")
