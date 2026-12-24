from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
old = (DIST / "斗罗大陆_V1.3.1完整说明文档.md").read_text(encoding="utf-8")
head = old.split("\n", 1)[1]
head = head.replace("对应整合包：**渐渐的斗罗之旅 V1.3.1 测试版**", "对应整合包：**渐渐的斗罗之旅 V1.3.3 测试版**")
appendix = """

---

## 十六、V1.3.3 测试版更新内容（长期大改第一批）

> 对应整合包：**我的世界整合包：渐渐的斗罗之旅V1.3.3测试版** ｜ 创作人：**渐渐** ｜ 特效与审核：**Terence** ｜ 模组 mod 1.17.1 ｜ Minecraft 1.20.1 Fabric

### 1. 战力系统修复（方案 C · ① 补同步字段 + ② 公式校准）
- **两端补字段**：服务端 `DouluoUiMod.STAT_NAMES` 与客户端 `ScoreUtil.STAT_NAMES` 同步追加 `dl_combat_power`、`dl_cd_skill5`~`dl_cd_skill10`，修复部分界面战力显示为 0、第 5~10 魂技冷却读不到的问题。
- **公式校准（分项加总，不重复计分）**：`CombatPowerManager` 先把魂骨对 hp / 护甲 / 韧性 / 攻击 / 移速 / 攻速 / 击退的加成从面板属性中扣除，再按权重 `hp×8 + 护甲×16 + 韧性×10 + 攻击×50 + 移速×4000 + 攻速×25 + 击退×100` 计算属性分；魂骨只按品阶分值 `{60,150,400,900,1800}` 计一次，避免旧版「属性分 + 魂骨分」双重计分导致战力虚高。
- 面板只显示总战力；Boss 只显示单人推荐战力（不写分项细则）。

### 2. 七杀剑 × 胡列娜 第一轮修复
- `SkillFxManager` 修复 `ACTIVE` 迭代中 `add` 触发 `ConcurrentModificationException` 的隐患：新增 `PENDING` 队列与 `queueAdd/flushPending`，25 处 `ACTIVE.add` 全部改为 `queueAdd`。
- 技能施法事件广播：新增频道 `douluoui:skill_cast`，服务端在受理施法后向同维度 64 格内玩家广播「实体 + 武魂 ID + 魂技槽位」（派发入口 `notifySkillCast`），客户端消费后驱动动作与粒子。

### 3. 动作与纯粒子接入（用户提供《动作与纯粒子》参考包）
- 新增资源包 **`Douluo_Motion.zip`**：打包 160 个 `dl_motion:dl_XX_YY` playerAnimator v3 关键帧动作（`assets/dl_motion/player_animation/`，pack_format 15），已装入 DIST 与正式实例并在 `options.txt` 启用。
- 新增第三方模组：`player-animation-lib-fabric-1.0.2-rc1+1.20.jar`（玩家动作播放库）、`combatroll-fabric-1.3.3+1.20.1.jar`（翻滚闪避），已同步 DIST 与正式实例。
- 客户端新增 `SkillAnimPlayer`：通过反射调用 playerAnimator `PlayerAnimationRegistry.getAnimation` → `KeyframeAnimationPlayer` → `ModifierLayer` → `addAnimLayer`，释放魂技时按 `wid_slot` 播放对应动作；库缺失时静默跳过。
- 服务端新增 `PureParticleFx`：内置 `moves.json`（160 条招式颜色 / 长度 / 半宽），施法时沿视线在 5 个站点发射 `DustParticleEffect` 纯粒子尘粒（总数 ≤30），不读贴图、不占带宽。

### 4. 数据包 Bug 修复
- **地狱路三关判定死锁**：`gameplay/shalu/hellroad/tick.mcfunction` 原「存在 BOSS 且不存在该关标记」自相矛盾，改为仅 `unless entity @e[type=!minecraft:player,tag=dl_hr_sN]` 时执行 `stageN_clear`，三关可正常连续推进至通关。
- **NPC 推荐等级文案校正**：大明 / 二明 Lv.20 → **Lv.80**，冰碧帝皇蝎 Lv.40 → **Lv.80**，深海魔鲸王 Lv.50 → **Lv.90**，与真实进入门槛一致。
- **百胜进度文案**：`arena_win_player` 中「百胜进度 X / 100」改为「当前胜场积分 X / 100（胜场积分，100 分解锁百胜·杀神）」，与初+1 / 中+5 / 高+10 计分规则一致。

### 5. 验证结果
- 无头服务端探针 `probe_v132.py` 全量通过（**RESULT: ALL PASS**）：服务端启动无报错，竞技场三档属性 / 血怒 / 胜场计分 1·5·10·15 / 首胜里程碑 20 金 / 30 胜截杀布防 / 截杀者顶替 / 地狱路入口·420 秒计时·血煞 1400/13·超时失败 / 地狱路三关可连续通关 / 挑战令函数已删除 / 无数据包运行时错误。
- 模组 `douluo-ui-1.17.1.jar`（含 `SkillAnimPlayer`、`PureParticleFx`）构建成功并三处同步；`Douluo_Motion.zip` 已校验含 160 个动作。
- 说明：七杀剑 / 其余十五武魂单伤害源与数值重排、13 位 Boss 重排、动态难度、附体与真身计时拆分、冰毒按环位、免伤窗口、回蓝、联机血量倍率等《迭代路线》后续批次仍在进行，本测试版先交付第一批可运行修复；动作与纯粒子为首次接入，实机观感请 Terence 审核反馈。

### 6. 版本与打包
- 交付产物：**`渐渐的斗罗之旅V1.3.3测试版.mrpack`**（Modrinth 格式，`versionId 1.3.3-test-v40`）与 **`渐渐的斗罗之旅V1.3.3测试版-PCL.zip`**。
- 仓库：GitHub `gibson0715/douluo-journey-v1.3.3`、Gitee `gradually-6517/douluo-journey-v1.3.3`（公开）。
"""
out = "# 《斗罗大陆》V1.3.3 完整说明文档\n" + head + appendix
for base in [DIST, ROOT / "work_gameplay" / "dist", ROOT, Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")]:
    if base.exists():
        (base / "斗罗大陆_V1.3.3完整说明文档.md").write_text(out, encoding="utf-8")
print("doc", len(out.encode("utf-8")))
