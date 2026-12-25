# -*- coding: utf-8 -*-
"""V1.3.5 说明文档拆分：把旧《V1.3.4完整说明文档》按主题 + 版本拆到 `说明文档/`。
规则：
- 玩家手册只保留 1~11 章与 FAQ（原第十二章性能优化移入开发维护文档）；
- 附录 A / B / D 各自独立成册，作弊指令一条不删；
- 版本记录按版本拆成独立文件；
- 输出同时镜像到 DIST/说明文档（旧单文件由 sync_v135.py 移入备份并移除）。"""
from pathlib import Path
import shutil

ROOT = Path(r"D:\Users\32088\桌面\mc")
OLD = ROOT / "斗罗大陆_V1.3.4完整说明文档.md"
OUT = ROOT / "说明文档"
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
JAR_NAME = "douluo-ui-1.18.0.jar"
JAR_SIZE = "11,263,264"
JAR_SHA = "8d534bdf900af1012be4964f9d16156e02e52f917c31c6065f43f5b09aa4d648"
GH = "https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3"
GITEE = "https://gitee.com/gradually-6517/douluo-journey-v1.3.3"

lines = OLD.read_text(encoding="utf-8").splitlines()


def find(prefix: str, start: int = 0) -> int:
    for i in range(start, len(lines)):
        if lines[i].startswith(prefix):
            return i
    raise SystemExit(f"anchor not found: {prefix}")


def clean(block):
    b = list(block)
    while b and (not b[-1].strip() or b[-1].strip() == "---"):
        b.pop()
    return "\n".join(b).rstrip()


def block(start_prefix: str, end_prefix: str) -> str:
    i = find(start_prefix)
    j = find(end_prefix, i + 1)
    return clean(lines[i:j])


def block_from(start_prefix: str, end_prefix: str, inner_start: str) -> str:
    """从 start_prefix 所在片段里，从 inner_start 开始截取到 end_prefix（用于丢掉旧导语）。"""
    i = find(inner_start, find(start_prefix))
    j = find(end_prefix, i + 1)
    return clean(lines[i:j])


# ---------------------------------------------------------------- 版本记录
ver_dir = OUT / "版本记录"
ver_files = {
    "V1.3.4.md": ("## V1.3.4 · v50 修订", "## V1.3.3 大改"),
    "V1.3.3.md": ("## V1.3.3 大改", "## V1.3.2 · 魂骨匣"),
    "V1.3.2.md": ("## V1.3.2 · 魂骨匣", "## V1.3.1 · 唐门卡顿"),
    "V1.3.1.md": ("## V1.3.1 · 唐门卡顿", "## V1.3.0 · 唐门工坊"),
    "V1.3.0.md": ("## V1.3.0 · 唐门工坊", "## 更早版本摘要"),
    "更早版本摘要.md": ("## 更早版本摘要", None),
}
ver_blocks = {}
for fname, (sp, ep) in ver_files.items():
    i = find(sp)
    if ep:
        j = find(ep, i + 1)
        ver_blocks[fname] = clean(lines[i:j])
    else:
        ver_blocks[fname] = clean(lines[i:])
    assert len(ver_blocks[fname]) > 500, fname

# ---------------------------------------------------------------- 01 玩家手册
ch1 = block("## 第一章 基础操作、界面与副本退出", "## 第二章 觉醒与 16 种武魂")
ch2_11 = block("## 第二章 觉醒与 16 种武魂", "## 第十二章 性能优化与卡顿防治")
ch13 = block("## 第十三章 常见问题 FAQ", "# 第二部分 · 数据资料")

ch1 = ch1.replace(
    "| **J** | 重新打开最近一次对话 | 误关 NPC 对话后不用重新找 NPC |",
    "| **J** | 重新打开最近一次对话 | 关闭对话后 30 秒内按 J 可恢复原页与原节点；对话中另可按 H 历史、A 自动、F 快进 |",
)
ch1 = ch1.replace("选项显示在屏幕底部", "选项显示在屏幕右侧并依次滑入（V1.3.5）")
ch1 = ch1.replace(
    "误关对话可按 **J** 重新打开最近一次对话。",
    "误关对话可在 30 秒内按 **J** 重新打开最近一次对话（V1.3.5 全新视觉小说界面详见 1.5）。",
)

DIALOG_15 = """
### 1.5 全新视觉小说对话系统（V1.3.5 重做）

与 NPC、线索或 Boss 右键交互后进入视觉小说对话层（不再把对话刷到聊天栏）：

- **世界不暂停、镜头保持游戏内视角**：对话时仍能看见角色与场景，世界继续运转；但对话与交互界面打开期间角色处于**无敌状态**（由服务端会话判定，不只是界面遮挡；对话内商城与觉醒界面同样生效）。
- **上下电影黑边**：屏幕顶部、底部各一条占屏幕高度 **8%** 的纯黑边。
- **左下磨砂玻璃面板**：显示当前页标题（说话人）、身份与正文；正文以 **45 字/秒** 逐字显示。角色立绘在面板上方的小画框中显示（未匹配立绘时显示姓名首字徽记）。
- **右侧选项按钮**：宽度随屏幕自适应，保持在 **200–300 像素**；正文全部显示完 **0.05 秒**后开始，每隔 **0.08 秒**依次从左滑入（单次滑入 0.17 秒），滑入完成前不可点击，避免误触。
- **多页多说话人**：一段剧情可包含多页、多位说话人，标题由 `===== 说话人 · 场景 =====` 分段；上一页看过的内容会记入历史。
- **翻页与快进**：鼠标右键 / 空格 / 回车 / → 翻到下一页（当前页未显示完时先补全正文）；`F` 或按住 `Ctrl` 开启 **4 倍速**快进；`A` 自动播放（正文显示完后约 0.8 秒自动翻页）；`H` 打开对话历史回看。
- **选择**：鼠标点击选项，或按数字键 **1~9** 选择对应选项（同样需等选项滑入完成）。
- **关闭与重开**：`ESC` 关闭对话；**30 秒内**按 **J** 可重新打开刚才的对话并恢复之前的页与已选状态，不用重新找 NPC。
- **一次性选项（服务端校验）**：任务节点、领奖、Boss 开战等一次性选项点过即消耗；连续点击有 5 tick 去抖与 8 tick 宽限，重复请求会被服务端拒绝，不会重复领奖或重复触发。
- **对话内打开商城**：关闭商城会自动回到打开商城前的对话页与原节点，不会丢失剧情进度。
- **Boss 战后与战败**：击败 13 位 Boss 任一位后约 0.5 秒自动弹出该 Boss 的**胜利后日谈**；在 Boss 战场阵亡后约 0.5 秒弹出**失败重试**对话，可直接重试或先离开。
- **开场独白**：新玩家进入主世界约 5 秒、附近 24 格无敌对生物时会自动触发一段无 NPC 的旁白开场，引导前往圣魂村。
"""

FAQ_EXTRA = """

**Q24：V1.3.5 的视觉小说对话界面改成什么样了？**
A：对话时世界不暂停、镜头保持游戏内视角；屏幕上下各 8% 电影黑边，左下磨砂玻璃面板显示说话人、身份与正文，正文 45 字/秒逐字显示；右侧选项按钮宽 200–300 像素，正文显示完 0.05 秒后开始、每隔 0.08 秒依次滑入；保留角色立绘，对话期间角色仍然无敌。支持多页多说话人、H 历史、A 自动、F 快进（Ctrl 同效）、1~9 数字键、空格/回车/右键翻页、ESC 关闭、J 在 30 秒内重开上一段对话；点开商城后关闭会回到原对话节点。

**Q25：对话里已经点过的选项还能再点吗？**
A：任务节点、领奖、开战等一次性选项点过即消耗，重复点击会被服务端拒绝（不会重复领奖或重复触发）。已完成的 NPC 剧情仍可右键回访，看到的是日常对话或进度提示；想回忆之前说过什么可按 H 查看历史，或 30 秒内按 J 重开最近的对话。
"""

PLAYER_HEAD = f"""# 《渐渐的斗罗之旅》V1.3.5 测试版 · 玩家手册

> **整合包**：我的世界整合包：渐渐的斗罗之旅V1.3.5测试版 ｜ **创作人**：渐渐 ｜ **特效与审核**：Terence
> **运行环境**：Minecraft 1.20.1 · Fabric（fabric-loader 0.20.1）｜ **模组** `{JAR_NAME}`（{JAR_SIZE} 字节）｜ **数据包** v135 ｜ **资源包** V1.3.3 ｜ **FTB 任务书** 三轨 13 章
> **更新日期**：2026-12-25 ｜ 本文档只讲玩法；技术实现与性能优化见 `05_开发维护与验证.md`，Boss/魂技资料、作弊指令与历史版本见同目录其他分册。

---
"""

player = PLAYER_HEAD + "\n" + ch1 + "\n" + DIALOG_15 + "\n---\n\n" + ch2_11 + "\n\n---\n\n" + ch13 + FAQ_EXTRA + "\n"
for old, new in [
    ("douluo-ui-1.17.2.jar", JAR_NAME),
    ("11,230,830 字节（sha256 前缀 `a15af0e59146afcc`）", f"{JAR_SIZE} 字节（sha256 前缀 `8d534bdf900af101`）"),
    ("11,235,665 字节（sha256 前缀 `5038f2343c58fede`）", f"{JAR_SIZE} 字节（sha256 前缀 `8d534bdf900af101`）"),
    ("数据包描述含 `v49`", "数据包描述含 `v135`"),
    ("含「v50」", "含「v135」"),
    ("详见第十二章 12.1c", "详见 `05_开发维护与验证.md` 12.1c"),
    ("详见 12.1f", "详见 `05_开发维护与验证.md` 12.1f"),
    ("按第十二章措施修复", "按 `05_开发维护与验证.md` 的性能优化措施修复"),
    ("对话框底部有可点选项", "右侧有可点选项"),
]:
    player = player.replace(old, new)

# ---------------------------------------------------------------- 02 武魂与魂技
app_a = block("## 附录 A：16 武魂", "## 附录 B：13 位 Boss")
app_a = app_a.replace("见版本记录 V1.3.3 第二批第 1 节", "见 `版本记录/V1.3.3.md` 第二批第 1 节")
skills_doc = f"""# 武魂与魂技资料（V1.3.5）

> 来源：V1.3.5 说明文档分册 · 玩法数值资料 ｜ 与游戏内 160 条魂技函数同源。
> 数值基准为 V1.3.3 第二批「单伤害源 + 高环递增」；V1.3.4 / V1.3.5 未改制武魂与魂技数值（V1.3.5 改动集中在对话叙事层）。

---

{app_a}
"""

# ---------------------------------------------------------------- 03 Boss 资料
app_b = block("## 附录 B：13 位 Boss", "# 第三部分 · 作弊指令大全")
app_b = app_b.replace("以第六章 6.2 表格为准", "以 `01_玩家手册_V1.3.5.md` 第六章 6.2 表格为准")
boss_doc = f"""# Boss 机制资料（V1.3.5）

> 来源：V1.3.5 说明文档分册 · 玩法数值资料 ｜ 当前血量、推荐战力与奖励以 `01_玩家手册_V1.3.5.md` 第六章 6.2 为准。
> V1.3.5 为 13 位 Boss 增加了战后自动后日谈与战场阵亡失败重试对话（剧情层，不改 Boss 数值）。

---

{app_b}
"""

# ---------------------------------------------------------------- 04 作弊指令
app_d = block_from("## 附录 D：作弊指令大全", "# 第四部分 · 版本更新记录", "### 斗罗大陆 · 作弊指令大全")
cheat_doc = f"""# 作弊指令与测试命令（V1.3.5 · 完整版）

> **使用前提**：以下指令用于作弊 / 测试，正常游玩不需要；单人世界需创建时允许作弊，联机需 OP 权限（权限等级 2）。每条数据包函数、`/trigger dl_trigger`、计分板与模组指令后均已标注用途。
> 本册完整保留原《V1.3.4 完整说明文档》附录 D 的全部条目；历史条目中的“挑战令”等已下线系统仅作调试参考，正常玩法以玩家手册为准。
> 使用前请确认模组 `{JAR_NAME}`（{JAR_SIZE} 字节，sha256 前缀 `8d534bdf900af101`）与数据包 **v135** 已生效。

## V1.3.5 新增 / 相关测试命令

| 命令 | 用途 |
|---|---|
| `/douluo_shop mats` | 直接打开「万宝商会 · 材料」商店界面（测试商品/补购材料；需 OP） |
| `/douluo_shop tools` | 直接打开「魂导器阁」商店界面（测试/补购魂导器；需 OP） |
| `/function douluo:gameplay/boss/arena_try_<key>` | 直接重试对应 Boss 挑战；`<key>` 可为 `titan_ape`（泰坦巨猿）、`azure_bull_python`（天青牛蟒）、`ice_scorpion`（冰碧帝皇蝎）、`deep_sea_whale`（深海魔鲸王）、`hu_lie_na`（胡列娜）、`xie_yue`（邪月）、`yan`（焱）、`gu_rong`（古榕）、`tang_hao`（唐昊）、`bo_sai_xi`（波塞西）、`tang_chen`（唐晨）、`tang_san`（唐三）、`bi_dong`（比比东）。Boss 战场阵亡后的“失败重试”对话即调用这些函数 |
| `/douluo_dialog_test <player> info` | **仅测试服**（服务端启动加 `-Ddouluo.test.forceUiClient=true` 时注册）：查看目标玩家当前对话/模态/无敌/已用选项/关闭会话等调试状态 |
| `/douluo_dialog_test <player> choice <idx>` | **仅测试服**：模拟玩家选择当前对话第 `idx` 个选项（从 0 开始），走服务端会话校验 |
| `/douluo_dialog_test <player> choice_session <sid> <idx>` | **仅测试服**：对指定 `sessionId` 模拟选项选择，用于验证旧会话/重复选项被拒绝 |
| `/douluo_dialog_test <player> reopen <sid>` | **仅测试服**：模拟 30 秒内按 J 重开指定已关闭对话 |
| `/douluo_dialog_test <player> modal_open` / `modal_close` | **仅测试服**：模拟打开/关闭对话内商城模态窗口，验证无敌状态切换 |
| `/douluo_dialog_test <player> close` | **仅测试服**：模拟关闭当前对话（用于测试 J 重开与无敌解除） |
| `/douluo_dialog_test <player> fake_death` / `fake_respawn` | **仅测试服**：模拟 Boss 战场阵亡/重生，验证 0.5 秒后失败重试对话 |

> 说明：`/douluo_dialog_test` 只在服务端启动参数带 `-Ddouluo.test.forceUiClient=true` 时注册，普通整合包服务端中不可用，不会影响正常游戏。

---

{app_d}
"""

# ---------------------------------------------------------------- 05 开发维护
perf = block("## 第十二章 性能优化与卡顿防治", "## 第十三章 常见问题 FAQ")
first_nl = perf.find("\n")
perf_body = perf[first_nl + 1:].lstrip("\n")

DEV_HEAD = f"""# 开发维护与验证（V1.3.5）

> 适用：V1.3.5 测试版（`versionId 1.3.5`）｜模组 `{JAR_NAME}`（{JAR_SIZE} 字节，sha256 `{JAR_SHA}`）｜数据包 **v135**｜资源包 V1.3.3｜FTB 任务书 13 章
> 仓库：GitHub {GH} ｜ Gitee {GITEE}
> 本册面向后续开发 / 接手：对话协议、服务端会话与数据包标记、客户端界面实现、性能优化、构建/同步/打包/探针流程、文档维护规则。

---

## 一、V1.3.5 视觉小说对话系统（完整叙事层）

### 1.1 设计目标与玩家规格

- 借鉴 Duelcraft 1.0.5FIX 的对话交互并融合用户拍板：**完整叙事层**、版本号 **V1.3.5**、**保留角色立绘**。
- 客户端 `DialogueScreen`（源码 `DialogScreen.java`）：不调用 `super.render`，`shouldPause()` 返回 `false`，**世界不暂停、镜头保持游戏内视角**。
- 屏幕上下各 `round(height * 0.08)` 的纯黑边（8%）；左下磨砂玻璃面板显示说话人、身份、正文；角色立绘 220×184 嵌在面板上方小画框内，未匹配时显示姓名首字徽记。
- 正文 **45 字/秒**（`CHARS_PER_SECOND = 45f`）逐字显示；`F` 或按住 `Ctrl` 为 4 倍速。
- 选项按钮宽 `MathHelper.clamp(round(width * 0.29f), 200, 300)`（极窄屏保底 160，保证不超出屏幕）；正文显示完 **50 ms** 后开始、每项间隔 **80 ms** 依次滑入，单次滑入 **170 ms**，滑入完成前不可点击。
- 支持多页多说话人：数据包用 `===== 标题 =====` 分页 / 换说话人；页面解析与正文换行在 `init` 时一次性预计算，渲染阶段仅按打字机进度绘制可见字符。
- 按键：`H` 历史（再按 H/ESC 关闭）、`A` 自动播放（正文显示完 800 ms 后自动翻页）、`F` 快进、`1~9` 数字键选项、空格/回车/小键盘回车/→/鼠标右键翻页、鼠标左键点选项、`ESC` 关闭。
- 关闭与重开：`J` 在没有界面时可用最近一次快照重开，30 秒窗口（`REOPEN_WINDOW_TICKS = 600`）；快照记录 `sessionId/flags/pageIndex/lines/usedOptions/createdAtMs`。
- 商店往返：从选项打开商城时 `ShopScreen.close()` 消费 `shopReturnSnapshot`，重新 `new DialogScreen(ret)` 并发送 `sendDialogReopen(sessionId)`，回到原对话页与原节点；无快照时发送 `sendDialogModalClose()` 并清空界面。

### 1.2 服务端会话与协议 v2（`DialogBridge.java`）

- 协议魔数 `DIALOG_PROTOCOL_MAGIC = 0x444C4F47`；v2 数据包顺序：`magic, sessionId, flags, revision, n, n × json`，同时兼容旧版收包。
- `ACTIVE_SESSIONS` / `LAST_CLOSED_SESSIONS`：同一玩家仅一个活动会话；每次开启递增 `sessionId` 与 `revision`；关闭后保留 30 秒重开窗口。
- 一次性选项：`Session.used[]` 记录已用全局选项索引；`handleChoice` 在服务端校验 `sessionId`、`revision`、索引范围、是否用过、防抖窗口，再执行会话内命令；重复请求回 `choice_reject reason=duplicate_one_time|stale_session|debounce`。
- 时序常量：`CHOICE_DEBOUNCE_TICKS = 5`（防双击）、`CHOICE_GRACE_TICKS = 8`（选项执行后等待新对话/商城的宽限）、`REOPEN_WINDOW_TICKS = 600`、`POST_BATTLE_WINDOW_TICKS = 600`。
- 无敌：对话活动或模态窗口（`noteModalOpen` / `modalClose`）期间，服务端取消玩家受到伤害；探针实测 `damage mp1 2 minecraft:generic` 返回 `Target is invulnerable to the given damage type`，关闭对话后恢复可受伤。
- 对话内商城：`ShopManager.openShop` 发包前调用 `DialogBridge.noteModalOpen(player)`；关闭商城后由客户端返回原会话或发送 `DIALOG_MODAL_CLOSE_CHANNEL` 清空模态/无敌状态。
- 剧情回访：46 个 NPC 的 `talk_*` 至少保留无条件日常台词与可点按钮；已完成线索走 `clue_done_chat.mcfunction`；不再出现“做完任务就不能交互”。

### 1.3 战后后日谈、失败重试与开场独白

- `BossEpilogues.java` 内置 13 位 Boss 数据（key：`titan_ape, azure_bull_python, ice_scorpion, deep_sea_whale, hu_lie_na, xie_yue, yan, gu_rong, tang_hao, bo_sai_xi, tang_chen, tang_san, bi_dong`）与胜利/失败文案。
- 13 个 `gameplay/boss/reward_<key>.mcfunction` 末尾输出标记 `[[DL_POST_WIN:<key>]]`；`DialogBridge.processPending` 识别并摘除该标记，0.5 秒后弹出对应 Boss 的胜利后日谈（30 秒内有效）。
- `ServerLivingEntityEvents.AFTER_DEATH`（Boss 战场阵亡）与 `ServerPlayerEvents.AFTER_RESPAWN`：0.5 秒后弹出失败重试对话，选项调用 `BossEpilogues.retryCommand()`（`function douluo:gameplay/boss/arena_try_<key>`）或离开。
- `onPlayerJoin`：进服 5 秒后，对未觉醒、位于主世界、24 格内无 HostileEntity、无待处理/活动会话的玩家发送开场独白（最多 4 次重试，每次 +40 tick），无 NPC 也能开场。
- 数据包多页/多说话人改造：5 个神位对话页头（唐晨·修罗、比比东·罗刹、千仞雪·天使、奥斯卡·食神、宁荣荣·九彩神女）、`storyline/start.mcfunction`（老杰克·圣魂村村长）、`storyline/start_apply.mcfunction`（旁白·第一章·血信）。

### 1.4 测试与调试命令

- 仅在服务端加 `-Ddouluo.test.forceUiClient=true` 时注册 `/douluo_dialog_test <player> info|choice <idx>|choice_session <sid> <idx>|reopen <sid>|modal_open|modal_close|close|fake_death|fake_respawn`；普通服务端不注册。
- 探针脚本 `work_gameplay/scripts/_probe_v135.py` 覆盖静态断言 + 无头服务端动态全链路，最近一次输出 `=== V1.3.5 PROBE: ALL_PASS ===`。
- 关键时序经验（写进了探针注释）：`gameplay/player/extra_tick.mcfunction` 会在非 `douluo:boss_arena` 维度且带 `dl_in_arena` 时立刻调用 `arena_left_player` 移除标签，所以 Boss 战场阵亡测试必须在同一 tick 内先 `tag mp1 add dl_in_arena` 再 `execute as mp1 in douluo:boss_arena run tp @s 0.5 26 0.5`。

### 1.5 本版性能考量

- 对话界面不暂停、不重建世界；页面分段、`OrderedText` 换行、选项自动换行均在 `init()` 预计算并缓存，打字机只控制绘制字符数，不逐帧重新排版。
- 选项滑入/自动翻页基于时间戳计算，无每帧创建粒子/实体；对话会话、已关闭会话在服务端按 tick 过期清理（30 秒后移除），不会长期占用内存。
- 保留 V1.3.4 v50 的 `PerfWatchdog`（`[douluo-perf]` 单帧/GC/30 秒帧报告）、局部化 NPC 巡检、客户端 HUD/任务指引缓存、NPC 命中盒签名差分等优化；本次改动不引入新的周期全服扫描或常驻实体。

---

## 二、性能优化与卡顿防治（V1.3.4 第十二章存档）

{perf_body}

---

## 三、V1.3.5 构建、同步、打包与验证

### 3.1 构建（Windows / PowerShell）

```powershell
$env:JAVA_HOME='C:\\Program Files\\Java\\jdk-21'
Set-Location 'D:\\Users\\32088\\桌面\\mc\\work_uimod'
& 'D:\\Users\\32088\\桌面\\mc\\work_uimod\\tools\\gradle-8.8\\bin\\gradle.bat' build --offline --console=plain *> 'D:\\Users\\32088\\桌面\\mc\\work_uimod\\build_v135.log'
```

- 产物：`work_uimod\\build\\libs\\{JAR_NAME}`（{JAR_SIZE} 字节，sha256 `{JAR_SHA}`）。
- `gradle.properties` 中 `mod_version=1.18.0`，`fabric.mod.json` 描述为 V1.3.5 视觉小说对话系统。

### 3.2 自动化探针

```powershell
Set-Location 'D:\\Users\\32088\\桌面\\mc\\work_gameplay\\scripts'
python _probe_v135.py *> 'D:\\Users\\32088\\桌面\\mc\\work_gameplay\\scripts\\probe_v135.out.txt'
```

- 无头服务端：`work_gameplay\\server_test`（Fabric 1.20.1，`-Ddouluo.test.forceUiClient=true`），使用假玩家 `mp1`；约 25–40 秒启动。
- 已覆盖：协议 v2 字段/常量/像素宽度/8% 黑边/45 字/秒/50ms+80ms/立绘/按键；开场独白 5 秒触发；对话中无敌、关闭后可受伤；一次性选项去重 `duplicate_one_time`、8 tick 宽限、J 重开恢复；商店返回原节点与模态清空；唐晨两页多说话人 `(7,6,1)`；`[[DL_POST_WIN:titan_ape]]` 后日谈 session=7；Boss 战场阵亡失败重试 session=8（options=2）；已完成 NPC 回归；无运行时函数报错。
- 结果：`=== V1.3.5 PROBE: ALL_PASS ===`。

### 3.3 同步（正式实例 / DIST / server_test）

```powershell
Set-Location 'D:\\Users\\32088\\桌面\\mc\\work_gameplay\\scripts'
python sync_v135.py
```

`sync_v135.py` 行为：备份旧数据包/资源包/模组/文档 → 同步 `douluo_gameplay`、`douluo_teleport`、资源包 zip、模组 `{JAR_NAME}`（移除旧 `douluo-ui-*.jar`）、FTB 13 章到正式实例 / DIST / `server_test` → 同步 `说明文档/` 到 DIST 与仓库 `docs/说明文档`、把旧单文件说明文档移出 DIST/根目录（备份留存）→ 校验树哈希 / sha256 / pack v135 / 13 章 / 文档一致性 → `work_gameplay/backup` 只保留最新 1 份。

### 3.4 打包与清理

```powershell
python build_mrpack_v135.py
python build_pcl_v135.py
```

- `渐渐的斗罗之旅V1.3.5测试版.mrpack`（`versionId 1.3.5`、`minecraft:1.20.1`、`fabric-loader:0.20.1`，`overrides/` 为 DIST 全量，含 `说明文档/`）。
- `渐渐的斗罗之旅V1.3.5测试版-PCL.zip`（可直接拖入 PCL 的整合目录压缩包）。
- 按长期规则：整合包只保留最新 3 个版本（V1.3.5 / V1.3.4 / V1.3.3，mrpack + PCL ZIP 共 6 个文件），V1.3.2 旧包删除；旧单文件说明文档归档后移除；`work_gameplay/backup` 只留 1 份；`项目清理与维护文档.md` 登记清理记录。

---

## 四、文档维护规则（V1.3.5 起）

- 根目录 `说明文档/` 为唯一现行文档目录，DIST 与仓库 `docs/说明文档/` 保持逐字节同步：
  - `README.md`：总索引与版本摘要
  - `01_玩家手册_V1.3.5.md`：玩家手册（1~11 章 + 1.5 对话系统 + FAQ）
  - `02_武魂与魂技资料.md`、`03_Boss机制资料.md`：数据资料
  - `04_作弊指令与测试命令.md`：全部作弊指令 + V1.3.5 测试命令（逐条用途）
  - `05_开发维护与验证.md`：技术实现、性能优化、构建/同步/打包/探针、文档规则
  - `版本记录/V1.3.5.md`、`V1.3.4.md`、`V1.3.3.md`、`V1.3.2.md`、`V1.3.1.md`、`V1.3.0.md`、`更早版本摘要.md`
- 每次版本更新：先更新对应 `版本记录/<版本>.md` 与 `README.md`，若改玩法则同步玩家手册；改 jar/数据包/资源包则更新 `01` 顶部元信息与 FAQ 中的 jar 大小/sha 前缀；打包前运行 `build_docs_v135.py`（或后续版本的同类脚本）重新镜像到 DIST。
- `项目清理与维护文档.md` 记录保留版本、保留路径、清理记录、踩坑注意事项；每次发版后同步到仓库 `docs/`。
- 旧单文件 `斗罗大陆_V1.3.4完整说明文档.md` 不再在根目录/DIST 保留，历史内容已拆分归档到本目录与 Git 历史。
"""

# ---------------------------------------------------------------- 总索引 README
README = f"""# 《渐渐的斗罗之旅》V1.3.5 测试版 · 说明文档总索引

> **整合包**：我的世界整合包：渐渐的斗罗之旅V1.3.5测试版（`versionId 1.3.5`）｜ **创作人**：渐渐 ｜ **特效与审核**：Terence
> **运行环境**：Minecraft 1.20.1 · Fabric（fabric-loader 0.20.1）｜ **模组** `{JAR_NAME}`（{JAR_SIZE} 字节，sha256 前缀 `8d534bdf900af101`）｜ **数据包** v135 ｜ **资源包** V1.3.3 ｜ **FTB 任务书** 13 章
> **仓库**：GitHub {GH} ｜ Gitee {GITEE}
> **更新日期**：2026-12-25

## 按主题查找文档

| 文档 | 内容 | 适合谁看 |
|---|---|---|
| `01_玩家手册_V1.3.5.md` | 键位、副本退出、**V1.3.5 视觉小说对话系统**、16 武魂、魂环/魂骨、唐门、13 Boss、杀戮之都、海神九考、商城魂导器、FTB 任务、主线、FAQ | 第一次玩 / 查玩法 |
| `02_武魂与魂技资料.md` | 16 武魂 × 10 魂技 = 160 条完整机制、动作与特效说明 | 查魂技资料 |
| `03_Boss机制资料.md` | 13 位 Boss 技能、射程、冷却与机制详解 | 查 Boss 攻略 |
| `04_作弊指令与测试命令.md` | 全部数据包函数、`/trigger dl_trigger`、计分板与模组指令（逐条用途）+ V1.3.5 对话/商店测试命令 | 测试 / 排障 |
| `05_开发维护与验证.md` | V1.3.5 对话协议 v2、服务端会话、数据包改造、性能优化档案、构建/同步/打包/探针命令、文档规则 | 后续开发 / 接手维护 |
| `版本记录/V1.3.5.md` | 当前版本完整更新记录 | 看本次改了什么 |
| `版本记录/V1.3.4.md` | V1.3.4 及 v45~v50 热修记录 | 查历史 |
| `版本记录/V1.3.3.md` ~ `更早版本摘要.md` | 更早版本更新记录（按版本分文件） | 查历史 |
| 根目录 `项目清理与维护文档.md` | 保留版本、必须保留路径、清理规则、注意事项与每次清理/发版记录 | 维护 / 清理前必读 |

## V1.3.5 更新摘要（完整叙事层）

- **客户端视觉小说 `DialogueScreen` 全面重写**：世界不暂停、镜头留在游戏内视角；上下各 **8%** 电影黑边；左下磨砂玻璃面板显示说话人、身份、正文与角色立绘；正文 **45 字/秒**逐字显示；右侧选项按钮宽 **200–300 像素**并随屏幕自适应，正文显示完 **0.05 秒**后开始、每隔 **0.08 秒**依次滑入；滑入完成前不可点击。
- **保留并强化对话无敌**：对话会话与对话内商城模态窗口期间，服务端判定角色无敌；关闭后恢复。
- **多页多说话人**：15 处以上剧情对话改为 `===== 标题 =====` 分页；支持 `H` 历史、`A` 自动、`F`/`Ctrl` 4 倍速快进、`1~9` 数字键、空格/回车/右键翻页、`ESC` 关闭、`J` 30 秒内重开最近一次对话并恢复页/已选状态。
- **服务端协议 v2**：`magic, sessionId, flags, revision, n, n × json`；一次性选项由服务端 `used[]` 记录并校验，重复点击被拒绝（5 tick 去抖 + 8 tick 宽限）；对话内打开商城关闭后自动回到原对话节点。
- **Boss 战后后日谈与失败重试**：13 位 Boss 击败后约 0.5 秒自动弹出胜利后日谈；Boss 战场阵亡后约 0.5 秒弹出失败重试对话（重试 / 离开）。
- **新玩家开场独白**：进服约 5 秒、主世界 24 格无敌对生物时自动播放无 NPC 旁白，引导前往圣魂村。
- **说明文档重排**：原 `斗罗大陆_V1.3.4完整说明文档.md` 拆分为本目录 6 份主题文档 + 7 份分版本记录，不再混在一起；旧单文件从根目录与分发包中移除。
- **验证**：`_probe_v135.py` 静态 + 无头服务端动态全链路 `ALL_PASS`；正式实例 / DIST / `server_test` 同步校验一致；提供 `.mrpack` 与 PCL `.zip` 双包。

## 交付与验证

- 当前模组：`{JAR_NAME}`（{JAR_SIZE} 字节，sha256 前缀 `8d534bdf900af101`）；数据包 `pack.mcmeta` 含 `v135`；资源包 `Dueluo_Gameplay.zip` 保持 V1.3.3 内容；FTB 13 章。
- 当前版本交付包：`渐渐的斗罗之旅V1.3.5测试版.mrpack`、`渐渐的斗罗之旅V1.3.5测试版-PCL.zip`（打包详情与 sha256 见 `项目清理与维护文档.md` 的 V1.3.5 记录）。
- 旧版本（V1.3.4 / V1.3.3）仍保留 mrpack + PCL ZIP 作为回退；V1.3.2 及更早整合包按「只保留最新 3 个版本」规则清理。
""".replace("Dueluo_Gameplay.zip", "Douluo_Gameplay.zip")


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print(f"WROTE {path.relative_to(ROOT)}  {path.stat().st_size} bytes")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write(OUT / "README.md", README)
    write(OUT / "01_玩家手册_V1.3.5.md", player)
    write(OUT / "02_武魂与魂技资料.md", skills_doc)
    write(OUT / "03_Boss机制资料.md", boss_doc)
    write(OUT / "04_作弊指令与测试命令.md", cheat_doc)
    write(OUT / "05_开发维护与验证.md", DEV_HEAD)
    write(ver_dir / "README.md", """# 版本记录总览（按版本拆分）

| 文件 | 内容 |
|---|---|
| `V1.3.5.md` | 当前版本：完整叙事层视觉小说对话系统（dialogue v2、Boss 后日谈/失败重试、开场独白、文档拆分） |
| `V1.3.4.md` | V1.3.4 及 v45/v46/v47/v48/v49/v50 热修 |
| `V1.3.3.md` | V1.3.3 大改（原内部 V1.3.4）与第一~第四批 |
| `V1.3.2.md` | 魂骨匣、挑战令删除、百胜之路、战力、任务书三轨 |
| `V1.3.1.md` | 唐门卡顿/飞行修复与追加调整 |
| `V1.3.0.md` | 唐门工坊、修为与金币栏、商城与魂导器 |
| `更早版本摘要.md` | V1.2.5 ~ V1.2.9 摘要 |
""")
    for fname, text in ver_blocks.items():
        title = fname[:-3]
        body = f"# {title} 版本记录\n\n> 归档自旧《斗罗大陆_V1.3.4完整说明文档》第四部分；历史数值仅代表当时版本，当前数值以 `01_玩家手册_V1.3.5.md` 为准。\n\n---\n\n{text}\n"
        write(ver_dir / fname, body)
    write(ver_dir / "V1.3.5.md", V135_RECORD)

    # 镜像到 DIST
    dist_dir = DIST / "说明文档"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    shutil.copytree(OUT, dist_dir)
    print("MIRRORED ->", dist_dir)
    print("DONE docs files:", sum(1 for p in OUT.rglob("*") if p.is_file()))


V135_RECORD = f"""# V1.3.5 版本记录（2026-12-25 · 完整叙事层：视觉小说对话系统全面重做）

> **版本信息**：对外版本号 **V1.3.5 测试版**（`versionId 1.3.5`）｜ 模组 `{JAR_NAME}`（**{JAR_SIZE} 字节**，sha256 `{JAR_SHA}`）｜ 数据包 **v135** ｜ 资源包 V1.3.3（未改）｜ FTB 任务书 13 章（未改）｜ 交付 `.mrpack` + PCL `.zip` 双包。
> 分工：全部制作由助手完成，Terence 提供意见与特效修改并负责特效与审核，创作人 渐渐。
> 决策：用户拆解 Duelcraft 1.0.5FIX 后要求“这一段由你来做”，并拍板 ① 完整叙事层（推荐）；② 版本号 V1.3.5；③ 保留立绘（推荐）。

## 一、客户端：视觉小说 `DialogueScreen` 全面重写

- **世界不暂停、游戏内视角**：`shouldPause()` 返回 `false`，不调用 `super.render`，不绘制全屏遮罩；对话期间仍可见游戏世界。
- **电影黑边**：屏幕顶部与底部各一条占屏幕高度 **8%** 的黑边（`barH = max(1, round(height * 0.08f))`）。
- **左下磨砂玻璃面板**：面板显示说话人标题、身份、正文；角色立绘保留在面板上方小画框（220×184，金框 + 姓名/身份）；未匹配立绘时显示姓名首字菱形徽记，不再只有开头第一个字。
- **正文 45 字/秒逐字显示**：`CHARS_PER_SECOND = 45f`；`F` 或按住 `Ctrl` 切换 4 倍速快进。
- **右侧选项**：宽度 `clamp(round(width * 0.29f), 200, 300)` 随屏幕自适应；正文全部显示完 **0.05 秒**后开始，每隔 **0.08 秒**依次滑入（单次 0.17 秒）；滑入完成前不可点击。
- **多页多说话人**：支持 `===== 标题 =====` 分段；页面、`OrderedText` 换行与选项换行在 `init()` 预计算缓存，打字机仅控制可见字符数。
- **完整键盘/鼠标操作**：
  - `H`：打开/关闭对话历史（历史打开时 H 或 ESC 关闭）
  - `A`：自动播放开关（正文显示完约 0.8 秒自动翻页）
  - `F` / `Ctrl`：快进（4 倍速）
  - `1~9`：选择当前页对应选项（需正文与选项滑入完成）
  - 空格 / 回车 / 小键盘回车 / → / 鼠标右键：补全正文或翻下一页
  - 鼠标左键：点击选项
  - `ESC`：关闭对话
  - `J`：没有界面时，**30 秒内**重开最近一次对话并恢复之前的页与已选状态
- **保留对话无敌**：服务端根据活动会话/商城模态状态取消伤害，不只是界面遮挡；对话内商城与觉醒界面同样生效。

## 二、服务端：对话协议 v2 与会话校验

- `DialogBridge` 协议升级 v2：`DIALOG_PROTOCOL_MAGIC = 0x444C4F47`，包顺序 `magic, sessionId, flags, revision, n, n × json`；客户端兼容旧版收包。
- `ACTIVE_SESSIONS` / `LAST_CLOSED_SESSIONS`：会话 id 与 revision 递增；关闭后 30 秒内可重开；每 tick 清理过期会话。
- **一次性选项由服务端校验**：`Session.used[]` 记录已用选项；`handleChoice` 校验会话、revision、索引与是否已用；`CHOICE_DEBOUNCE_TICKS = 5`（5 tick 去抖）、`CHOICE_GRACE_TICKS = 8`（8 tick 宽限）、`REOPEN_WINDOW_TICKS = 600`、`POST_BATTLE_WINDOW_TICKS = 600`；重复请求返回 `choice_reject ... reason=duplicate_one_time|stale_session|debounce`。
- **对话内商城往返**：`ShopManager.openShop` 前调用 `DialogBridge.noteModalOpen(player)`；客户端 `ShopScreen.close()` 若有 `shopReturnSnapshot` 则重建 `DialogScreen(ret)` 并 `sendDialogReopen`，回到原对话页与原节点；否则发送模态关闭包清除无敌。
- **NPC 完成剧情后可回访**：46 个 NPC 的 `talk_*` 与已完成线索 `clue_done_chat.mcfunction` 均保留可交互台词。
- **战败重试**：`AFTER_DEATH` / `AFTER_RESPAWN` 在 Boss 战场阵亡后 0.5 秒弹出失败重试对话（选项：重试 / 离开）。

## 三、Boss 后日谈与开场独白

- 新增 `BossEpilogues.java`：13 位 Boss（`titan_ape, azure_bull_python, ice_scorpion, deep_sea_whale, hu_lie_na, xie_yue, yan, gu_rong, tang_hao, bo_sai_xi, tang_chen, tang_san, bi_dong`）各自的胜利后日谈与失败文案；`retryCommand()` 指向 `function douluo:gameplay/boss/arena_try_<key>`。
- 13 个 `gameplay/boss/reward_<key>.mcfunction` 末尾输出 `[[DL_POST_WIN:<key>]]`；`DialogBridge.processPending` 识别摘除后 0.5 秒自动弹出胜利后日谈。
- 新玩家开场独白：`onPlayerJoin` 5 秒后，对未觉醒、主世界、24 格内无 HostileEntity 且无活动/待处理会话的玩家弹出无 NPC 旁白「第一章·血信」，最多重试 4 次、每次 +40 tick。
- 数据包多页多说话人：5 个神位对话（唐晨·修罗神位传承、比比东·罗刹神位传承、千仞雪·天使神位传承、奥斯卡·食神位传承、宁荣荣·九彩神女位传承）与 `storyline/start.mcfunction`（老杰克·圣魂村村长）、`start_apply.mcfunction`（旁白·第一章·血信）改为分页标题。

## 四、说明文档重排

- 旧合并文档 `斗罗大陆_V1.3.4完整说明文档.md`（4433 行）拆分为 `说明文档/`：
  - `README.md`（总索引）
  - `01_玩家手册_V1.3.5.md`（新增 1.5 视觉小说对话系统；FAQ 增 Q24/Q25；jar 元信息更新为 1.18.0）
  - `02_武魂与魂技资料.md`、`03_Boss机制资料.md`（完整保留）
  - `04_作弊指令与测试命令.md`（原附录 D 一条不删，逐条用途；新增 V1.3.5 的 `/douluo_shop`、`arena_try_*`、`/douluo_dialog_test` 说明）
  - `05_开发维护与验证.md`（对话协议、服务端实现、数据包改造、性能优化档案、构建/同步/打包/探针命令、文档规则）
  - `版本记录/` 按版本拆分：`V1.3.5.md`、`V1.3.4.md`、`V1.3.3.md`、`V1.3.2.md`、`V1.3.1.md`、`V1.3.0.md`、`更早版本摘要.md`
- 根目录旧单文件、DIST 旧单文件移除（备份后清理）；`项目清理与维护文档.md` 更新保留规则与记录。

## 五、验证

- 构建：Gradle `build --offline` 成功，产物 `{JAR_NAME}` {JAR_SIZE} 字节，sha256 `{JAR_SHA}`。
- 探针 `_probe_v135.py`：`=== V1.3.5 PROBE: ALL_PASS ===`
  - 静态：对话协议 v2/魔数、45 字/秒、50ms + 80ms 滑入、200–300px 宽度、世界不暂停、8% 黑边、立绘、H/A/F/1–9/空格/ESC、一次性选项/防抖/模态、商城返回原节点、开场独白、战败重试、13 Boss 后日谈、数据包 v135、13 个 reward 标记、5 个神位页头、开场多说话人、53 个 ensure 局部化、`PerfWatchdog` 与 `[douluo-perf]`。
  - 动态（无头 `server_test` + `-Ddouluo.test.forceUiClient=true`）：进服 5s 开场独白 `session=1`；对话中 `damage mp1 2 minecraft:generic` 返回无敌，关闭后正常受伤；一次性选项 `duplicate_one_time` 被拒；`modal_close` 清空 active/invincible；`talk_tang_chen` 两页多说话人 `(7,6,1)`；`[[DL_POST_WIN:titan_ape]]` 触发 `post_win_scheduled` → 后日谈 `session=7`；Boss 战场阵亡 `arena_death player=mp1 boss=1` → 失败对话 `session=8 options=2`；已完成 NPC 回归 `regression_npc_lougao_single` 数量=1；无运行时函数报错。
- 同步：`sync_v135.py` 三处（正式实例 / DIST / `server_test`）数据包、`douluo_teleport`、资源包、jar、FTB 13 章与 `说明文档/` 校验一致。
- 打包：`渐渐的斗罗之旅V1.3.5测试版.mrpack`（`versionId 1.3.5`）与 `渐渐的斗罗之旅V1.3.5测试版-PCL.zip`；大小、sha256 与清理记录见 `项目清理与维护文档.md`。
"""

if __name__ == "__main__":
    main()