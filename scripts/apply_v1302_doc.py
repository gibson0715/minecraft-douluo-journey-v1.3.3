# -*- coding: utf-8 -*-
"""V1.3.0 增量（金币栏 / 商人与商城 / 魂导器）文档补丁：
- 根目录 & DIST《斗罗大陆_V1.3.0完整说明文档.md》：更新页眉摘要，追加「十、金币栏·商人与商城·魂导器」与「十一、增量探针验证结果」章节
- DIST《斗罗大陆_V1.20玩法说明.md》：在 V1.3.0 段落内追加「V1.3.0 增量」小节
- DIST《启动与联机说明.txt》：追加「十九、V1.3.0 增量」
"""
import re
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
DOC = ROOT / "斗罗大陆_V1.3.0完整说明文档.md"
DOC_DIST = DIST / "斗罗大陆_V1.3.0完整说明文档.md"
PLAY = DIST / "斗罗大陆_V1.20玩法说明.md"
START = DIST / "启动与联机说明.txt"
BAK = ROOT / "backup" / ("pre_v1302_docs_" + time.strftime("%Y%m%d_%H%M%S"))
BAK.mkdir(parents=True, exist_ok=True)
for p in (DOC, DOC_DIST, PLAY, START):
    if p.exists():
        shutil.copy2(p, BAK / p.name)

BEGIN = "<!-- v1302_begin -->"
END = "<!-- v1302_end -->"

# ------------------------------------------------------------------ 文档正文
SEC_TEN = r"""
## 十、V1.3.0 增量：金币栏 · 商人与商城 · 魂导器

> 本增量仍属于 **V1.3.0**（版本号未改：整合包 `渐渐的斗罗之旅V1.3.0测试版` / 模组 `douluo-ui-1.17.0.jar` / 数据包 **v39** 原版本号未升 / 资源包 V1.3.0）。以下改动与「一」~「九」章节的唐门工坊、修为、战力平衡、竞技场内容并行生效。

### 1. 金币栏（金魂币不再占背包）

- **货币改为钱包计分板**：金魂币不再以雪球物品（旧 CMD 2201）形式放在背包里，而是记录在记分板 `dl_gold` 上，屏幕**右上角**新增金色「金魂币 N」余额栏（与左下角魂师信息、已装魂导器行并列显示），1 枚金魂币 = `dl_gold` 的 1 分。
- **旧物品自动入账**：旧存档 / 奖励残留的金魂币物品由模组每 10 tick 扫描背包，自动折算为 `dl_gold` 余额并删除物品（聊天栏行动条提示「背包中的 N 枚金魂币已自动存入金币栏」）。因此不再需要担心 16 个一组的堆叠占格问题。
- **数据包全部奖励改为入账**：数据包内 **152 条**金魂币 `give` 奖励已全部改写为 `scoreboard players add @s dl_gold N`，覆盖剧情、Boss 讨伐、悬赏、酒馆找零、唐门药园采集、唐门工坊任务奖励等，合计金额 **15,747 金魂币**（与改写前完全等值）。
- **酒馆购买改写**：`gameplay/storyline/tavern_buy.mcfunction`（血腥玛丽 1 金魂币）原逻辑为检测并扣除背包里的金魂币物品，现改为检查 `@s dl_gold ≥ 1` → `scoreboard players remove @s dl_gold 1` → 发放血腥玛丽；余额不足时拒绝并提示。
- **工坊与通用兑换**：`gameplay/items/refund/common_coin_gold.mcfunction` 改为 `scoreboard players add @s dl_gold 1`；唐门工坊制作配方中需要金魂币的条目（`WorkshopScreen` / `ProfessionManager`）改为读取并扣除 `dl_gold`。
- **相关计分板**：`dl_gold`（金魂币余额，虚拟货币不设上限，受 int 上限约束）、`dl_tool`（已安装魂导器档位 0~5，0 = 空槽）。

### 2. 商人 NPC 与商城 UI

- **两位新常驻商人（圣魂村）**：靠近圣魂村时 `gameplay/shop/second_tick` 自动调用 `gameplay/shop/ensure_merchants` 全量保持 / 清理 / 补建（不会重复刷出）：

| 商人 | 身份 | 常驻坐标（主世界） | 模型 CMD | 交互 |
|---|---|---|---|---|
| **万宝商会掌柜 · 钱通** | 材料商人（天斗城·万宝商会） | **(-1827, 66, 539)** | 紫水晶碎片 CMD **7046**（金褐锦袍、圆帽、红披风） | 走近 5 格出现 `[与万宝商会掌柜·钱通对话]`，点击对话后点「打开万宝商会 · 材料商城」→ `/douluo_shop mats` |
| **魂导器阁主 · 墨衡** | 魂导器商人（星罗城·魂导器阁） | **(-1817, 66, 545)** | 紫水晶碎片 CMD **7047**（深紫长袍、银发、魂导蓝光） | 走近 5 格出现 `[与魂导器阁主·墨衡对话]`，点击对话后点「打开魂导器阁 · 魂导器商城」→ `/douluo_shop tools` |

- NPC 由 `marker`（`dl_story_npc` + `dl_story_mat_merchant` / `dl_story_tool_merchant` + `dl_v1302`）+ `item_display`（`dl_story_model_*`）+ `text_display`（`dl_story_name_*`，名牌「万宝商会掌柜 · 钱通 / 天斗城 · 万宝商会 | 材料商人」等）三件套组成；剧情扫描 `story/scan` 新增 144（钱通）/ 145（墨衡），`story/prompt_show` 新增对话提示，`story/talk_dispatch` 分发到 `gameplay/shop/talk_mat_merchant` / `talk_tool_merchant`。
- **商城 UI（`ShopScreen`，620×440 逻辑像素，自适应缩放）**：
  - 顶部三个页签：**万宝商会 · 材料** / **魂导器阁 · 魂导器** / **旧城商队 · 兑换**；右上角显示「金币栏余额：N 金魂币」。
  - 左侧商品列表（每页 10 行，可翻页）：物品图标、名称、单价；右侧详情面板：图标、名称、单价说明、描述、数量调节按钮 **[−10] [−1] [× N] [+1] [+10] [+64] [最大] [重置]**、合计金额、购买后余额 / 还差多少、**[⚒ 购 买 ⚒]** 按钮（余额不足时显示「金魂币不足」且不可购买）。
  - 购买数量范围 1~9999；服务端 `ShopManager.handleBuy` 二次校验商品编号、数量、金币余额与 int 溢出，扣款后按物品最大堆叠分批发放（背包满则掉在脚下），聊天栏提示购买结果与余额；确认购买后发送 `douluo-ui:shop_buy` 网络包并在服务端扣款，客户端无法伪造余额。
- **旧版 16 位村民商人兼容（旧城商队 · 兑换）**：旧版各城原版村民的交易以金魂币物品结算，金币栏改革后原版交易界面无法付款。现客户端在打开原版村民交易界面（`MerchantScreen`）时自动切换为新商城的「**旧城商队 · 兑换**」页签（`ScreenEvents.AFTER_INIT` 监听，无需改村民实体），**商品、价格、每份件数沿用旧交易**，改为从金币栏扣款。共 **20 种**商品（见下表 ID 27~46）；旧「魂导器·储物戒」（CMD 2213）已下架（魂导器统一由魂导器阁出售）；魂环结晶 / 魂骨碎片不再由旧商队出售，统一在万宝商会材料商城购买，避免两套价格冲突。

### 3. 商品与定价（金魂币，均从金币栏扣款）

#### 3.1 万宝商会 · 材料（商品编号 1~21）

| 编号 | 商品 | 单价（金魂币） | 编号 | 商品 | 单价（金魂币） |
|---|---|---|---|---|---|
| 1 | 木棍 | 2 | 12 | 钻石 | 35 |
| 2 | 线 | 3 | 13 | 绿宝石 | 12 |
| 3 | 羽毛 | 2 | 14 | 黑曜石 | 10 |
| 4 | 皮革 | 6 | 15 | 铁块 | 70 |
| 5 | 煤炭 | 3 | 16 | 金块 | 140 |
| 6 | 铁锭 | 8 | 17 | 钻石块 | 300 |
| 7 | 铜锭 | 5 | 18 | 普通药草（CMD 2330） | 20 |
| 8 | 金锭 | 16 | 19 | 冰火灵液（CMD 2335） | 35 |
| 9 | 红石粉 | 5 | 20 | 魂环结晶（CMD 2217） | 60 |
| 10 | 青金石 | 6 | 21 | 魂骨碎片（CMD 2218） | 90 |
| 11 | 下界石英 | 8 |  |  |  |

- **定价思路**：以数据包金魂币总产出 15,747 为参照，日常基础材料（木棍 / 线 / 羽毛 / 煤炭 / 铜锭 / 红石）2~5 金；常用金属与宝石（皮革 / 铁锭 / 金锭 / 青金石 / 下界石英 / 钻石 / 绿宝石 / 黑曜石）6~35 金；压缩块按 9 倍原料并略让利（铁块 70 ≈ 9×8−2、金块 140 ≈ 9×16−4、钻石块 300 ≈ 9×35−15）；炼药 / 魂导材料普通药草 20、冰火灵液 35、魂环结晶 60、魂骨碎片 90。玩家无需挖矿，做一套基础装备或炼一炉药的成本约几十到百余金魂币，与 Boss（20~300 金）及任务奖励匹配，既不会轻易通胀，也不至于买不起。

#### 3.2 魂导器阁 · 魂导器（商品编号 22~26，仅此商店出售）

| 编号 | 魂导器 | 存储空间 | 售价（金魂币） | 物品 CMD | 造型与说明 |
|---|---|---|---|---|---|
| 22 | **明月囊** | **+20 格** | **1000** | 2450 | 素白月蓝小囊，月牙纹与银蓝系带；「以明月清辉淬丝的随身小囊」 |
| 23 | **乾坤袋** | **+40 格** | **1800** | 2451 | 棕金锦袋，乾坤双鱼金纹；「以千年蚕丝织就的储物袋」 |
| 24 | **百宝锦囊** | **+60 格** | **2800** | 2452 | 青蓝织锦、金线星点、红宝珠与月牙；「锦纹流光，百宝可纳」 |
| 25 | **瀚海乾坤囊** | **+80 格** | **3800** | 2453 | 深海蓝紫大囊、三叠浪纹与乾坤珠；「纳瀚海之浩渺」 |
| 26 | **二十四桥明月夜** | **+100 格** | **5000** | 2454 | 金白流光锦囊、玉拱桥、双月与星辉；传奇魂导器，全长空间最大的一件 |

- **珍贵度与定价**：魂导器为稀缺空间类魂导器，最低档 1000、最高档 5000 金魂币，五档每档 +20 格容量、价格梯度 1000 / 1800 / 2800 / 3800 / 5000；按单格价格（50 / 45 / 46.7 / 47.5 / 50 金/格）基本等值，越贵越偏收藏与顶级容量，不做免费的容量白嫖。
- **不可制作**：五档魂导器仅能通过魂导器阁商城购买；唐门工坊 17 条配方未加入魂导器。
- **物品模型**：`snowball.json` 追加 `CustomModelData 2450~2454` → `douluo:item/soultool_1~5`；资源包 `assets/douluo/textures/item/soultool_1..5.png` + 同名 item 模型 json 已生成（16×16 像素手绘风）。

#### 3.3 旧城商队 · 兑换（商品编号 27~46，沿用旧村民交易价格）

| 编号 | 商品 | 价格（金/份） | 每份件数 | 物品 CMD | 编号 | 商品 | 价格（金/份） | 每份件数 | 物品 CMD |
|---|---|---|---|---|---|---|---|---|---|
| 27 | 武魂觉醒石 | 5 | 1 | 2210 | 37 | 冰碧帝皇蝎挑战令 | 50 | 1 | 2233 |
| 28 | 魂师徽章 | 4 | 1 | 2211 | 38 | 深海魔鲸王挑战令 | 60 | 1 | 2234 |
| 29 | 魂力药剂 | 5 | 1 | 2214 | 39 | 胡列娜挑战令 | 15 | 1 | 2235 |
| 30 | 疗伤药 | 2 | 2 | 2215 | 40 | 邪月挑战令 | 15 | 1 | 2236 |
| 31 | 解毒剂 | 2 | 2 | 2216 | 41 | 焱挑战令 | 15 | 1 | 2237 |
| 32 | 唐门·诸葛神弩箭匣 | 4 | 8 | 2219 | 42 | 古榕挑战令 | 50 | 1 | 2238 |
| 33 | 仙草·绮罗郁金香 | 60 | 1 | 2220 | 43 | 唐昊挑战令 | 80 | 1 | 2239 |
| 34 | 悬赏令 | 2 | 1 | 2221 | 44 | 波塞西挑战令 | 100 | 1 | 2240 |
| 35 | 泰坦巨猿挑战令 | 20 | 1 | 2231 | 45 | 唐晨挑战令 | 150 | 1 | 2241 |
| 36 | 天青牛蟒挑战令 | 20 | 1 | 2232 | 46 | 唐三挑战令 | 35 | 1 | 2242 |

- 旧城商队商品直接使用原版村民 Offers 的完整物品 NBT（`ShopLegacyData` 由脚本从 `world_npcs.mcfunction` 括号配平提取），名称 / 描述与数据包发放完全一致；多件装商品显示「单价 X 金魂币 / 份（每份 N 件）」，购买 qty 份即获得 N×qty 件，合计 = 单价 × 份数。
- 与材料商城重叠的物品（魂环结晶、魂骨碎片）已从旧城商队下架，只保留材料商城定价；旧储物戒下架，不再与五档魂导器混淆。

### 4. 魂导器槽位与存储空间

- **E 背包专属槽位**：打开人物背包界面（`InventoryScreen`，默认 E）时，在 GUI 左侧（`x−26, y+62`）绘制 24×35 的「魂导器」槽位底板 + 已装魂导器图标 + 悬浮提示（名称、+N 格、已用格数、操作提示）。**全角色只能安装 1 个魂导器**：已安装时再安装会被拒绝并提示先右键槽位卸下。
- **操作方式**：
  - **左键槽位（空槽）**：从背包安装——优先主手魂导器，否则自动选择背包中最高档的一件魂导器并消耗 1 件，写入 `dl_tool = 档位`，持久化到世界存档 `douluo_soultool.dat`；
  - **左键槽位（已装）**：打开**魂导器存储界面**（`SoulToolScreen`，202×312）：5×9=45 格/页，按容量分页；显示魂导器名称、容量、已用/总格数；下方为玩家背包 3 行 + 快捷栏，便于整理。
  - **存储界面操作**：左键存/取整组（同类物品自动先叠到已有堆再占空格，支持带 NBT 的魂导器 / 魂骨 / 装备精确区分）、右键存/取一半、**[全部取出]** 一键把空间内全部物品退回背包（满则掉落在脚下）、`ESC` / × 关闭。存储空间内物品**死亡不掉落**（保存在角色魂导器数据中）。
  - **右键槽位**：卸下魂导器——存储空间内全部物品退回背包（满则掉在脚下），回收 1 件对应魂导器物品，`dl_tool` 清零并持久化；
  - **手持魂导器右键**：未安装时可直接安装（优先主手）；已安装则提示已安装，不重复消耗。
  - 容量升级 / 降级的切换（如卸下后装另一档）按新档位槽位数保留可容纳的物品，超出部分由卸下流程退回背包。
- **存储界面网络协议**：打开/刷新由服务端 `douluoui:tool_sync` 下发档位、容量与物品 NBT；客户端 `douluoui:tool_slot`（action 0 安装 /1 打开 /2 卸下）与 `douluoui:tool_action`（action 0 存入 /1 取出一组或半组 /2 全部取出，index 槽位，half 半组标记）请求，均在服务端校验权限、档位与下标后执行并回发同步。
- **双端显示**：右上角 HUD 在金币栏下方（或并列）显示「魂导器 名称 +N格」；未安装时不显示该行。HUD 改动均在客户端渲染，不影响服务端进度。

### 5. 新增 / 改动文件清单（增量）

| 类别 | 文件 |
|---|---|
| 模组新增（common） | `SoulToolData.java`、`SoulToolManager.java`、`CurrencyManager.java`、`ShopData.java`、`ShopLegacyData.java`、`ShopManager.java` |
| 模组新增（client） | `SoulToolClientData.java`、`SoulToolScreen.java`、`ShopScreen.java`、`mixin/InventoryScreenMixin.java`、`mixin/HandledScreenAccessor.java` |
| 模组修改 | `CustomItems.java`（五档魂导器物品名/描述/颜色、CMD 2450~2454 接管）、`TangmenManager.java`（右键魂导器调用 `SoulToolManager.handleItemUse`）、`ProfessionManager.java`（工坊金魂币走金币栏）、`DouluoUiMod.java`（4 个新频道、`/douluo_shop`、调试命令、tick/lifecycle、STAT_NAMES 追加 `dl_gold`/`dl_tool`）、`ScoreUtil.java`、`WorkshopScreen.java`、`DouluoUiClient.java`（接收器、HUD、旧村民跳转） |
| 资源包 | `soultool_1..5.png` / `.json`、`snowball.json`（2450~2454）、`npc_story_mat_merchant` / `npc_story_tool_merchant` 人形模型、`amethyst_shard.json`（7046/7047）、`pack.mcmeta` 描述 |
| 数据包 | `gameplay/load.mcfunction`（`dl_gold`/`dl_tool`）、152 条金魂币奖励改 `scoreboard players add @s dl_gold N`、`storyline/tavern_buy.mcfunction`、`items/refund/common_coin_gold.mcfunction`、`gameplay/shop/*`（`second_tick` / `ensure_merchants` / `talk_mat_merchant` / `talk_tool_merchant` / `give_tool_1..5`）、`global/second_tick.mcfunction`、`story/scan.mcfunction`、`story/prompt_show.mcfunction`、`story/talk_dispatch.mcfunction`、`help.mcfunction`、`help_cheats.mcfunction`、`help_cheats/shop.mcfunction`、`help_cheats/items.mcfunction` |

### 6. 新增 / 可用指令与作弊条（完整列出并标注用途）

#### 6.1 玩家可用（聊天栏 / 命令方块，单机需允许作弊，联机需 OP）

| 指令 | 作用 |
|---|---|
| `/douluo_shop` 或 `/douluo_shop mats` | 打开「万宝商会 · 材料」商城界面（默认） |
| `/douluo_shop tools` | 打开「魂导器阁 · 魂导器」商城界面 |
| `/scoreboard players add @s dl_gold <数值>` | 给自己金币栏加金魂币（作弊 / 测试用；`<数值>` 为正整数） |
| `/scoreboard players set @s dl_gold <数值>` | 直接设置自己金币栏余额（作弊 / 测试用；0 为清零） |
| `/scoreboard players set @s dl_tool <0~5>` | 设置魂导器档位（仅存档标记；正常玩法用背包槽位安装 / 卸下，不建议手改） |
| `/function douluo:gameplay/items/refund/common_coin_gold` | 金币栏 +1 金魂币（原通用货币发放函数，已改为入钱包） |
| `/function douluo:gameplay/shop/give_tool_1` | 获得 1 件「明月囊」（+20 格，CMD 2450），放入背包后可在 E 界面左侧槽位左键安装 |
| `/function douluo:gameplay/shop/give_tool_2` | 获得 1 件「乾坤袋」（+40 格，CMD 2451） |
| `/function douluo:gameplay/shop/give_tool_3` | 获得 1 件「百宝锦囊」（+60 格，CMD 2452） |
| `/function douluo:gameplay/shop/give_tool_4` | 获得 1 件「瀚海乾坤囊」（+80 格，CMD 2453） |
| `/function douluo:gameplay/shop/give_tool_5` | 获得 1 件「二十四桥明月夜」（+100 格，CMD 2454） |
| `/function douluo:gameplay/help` | 打开玩法说明（新增 ㉙ 金币栏 / ㉚ 商人 NPC 与商城 / ㉛ 魂导器 三条说明与「打开商城 · 金币栏 · 魂导器作弊指令」按钮） |
| `/function douluo:gameplay/help_cheats/shop` | 打开本增量作弊页：一键 +100 / +1000 / +5000 金魂币、金币栏清零、传送到圣魂村商人广场（-1822.5 66 542.5）、打开两个商城界面、获得五档魂导器 |
| `/function douluo:gameplay/help_cheats` | 作弊指令总目录（新增 ⑬ 金币栏 · 商城 · 魂导器入口） |
| `/function douluo:gameplay/shop/ensure_merchants` | 立即补建 / 去重两位商人 NPC（一般无需手动执行，靠近圣魂村自动保持） |
| `/function douluo:gameplay/shop/talk_mat_merchant` | 直接执行钱通的对话文本（正常由靠近后点击对话按钮 / `dl_trigger 144` 触发） |
| `/function douluo:gameplay/shop/talk_tool_merchant` | 直接执行墨衡的对话文本（正常由 `dl_trigger 145` 触发） |
| `/trigger dl_trigger set 144` | 与万宝商会掌柜·钱通对话（需在圣魂村钱通 5 格内，靠近后提示出现方可点） |
| `/trigger dl_trigger set 145` | 与魂导器阁主·墨衡对话（需在墨衡 5 格内） |

#### 6.2 服务端调试指令（仅在 JVM 启动参数 `-Ddouluo.v1302.debug=true` 时注册，供自动化探针使用；正常整合包 / 正式实例默认**未注册**，不属于玩家作弊指令）

| 调试指令 | 作用 |
|---|---|
| `/douluobuy <玩家> <商品编号> <数量>` | 走真实 `ShopManager.handleBuy` 流程（校验余额 / 扣款 / 发货），用于验证商城购买；商品编号见上表 1~46 |
| `/douluogold add <玩家> <数量>` | 金币栏加钱（走 `CurrencyManager.addGold`，带上限保护） |
| `/douluogold set <玩家> <数量>` | 直接设置金币栏余额（0~100000000） |
| `/douluotool install <玩家> <档位 1~5>` | 不走背包直接安装指定档位魂导器（写入 `dl_tool` 并持久化），用于验证五档容量 |
| `/douluotool uninstall <玩家>` | 卸下魂导器：退回空间物品 + 回收 1 件魂导器物品并清空 `dl_tool` |
| `/douluotool deposit <玩家> <背包槽位 0~40> [half]` | 把玩家指定背包槽位物品整组（或一半，向上取整）存入魂导器空间，用于验证存入 / 自动叠堆 / 半组存入 |
| `/douluotool withdraw <玩家> <存储槽位 0~200> [half]` | 从存储空间指定槽位取出一组（或一半）到玩家背包，用于验证取出 / 半组取出 |
| `/douluotool takeall <玩家>` | 一键取出存储空间全部物品，用于验证「全部取出」 |
| `/douluotool info <玩家>` | 输出 `tier=<档位> cap=<容量> used=<已用格> items=<物品总数>`，用于验证五档容量（20/40/60/80/100）、存取计数与重启持久化 |

### 7. 未改动 / 注意事项

- **版本号**：整合包名 `渐渐的斗罗之旅V1.3.0测试版`、mrpack 文件同名覆盖、模组 1.17.0、数据包 pack.mcmeta v39 均保持不变，未按增量改版本号（按用户要求「以后版本号我说改再改」）。
- **未合并的旧问题**：唐门秘境令 Java 传送落点仍为 `douluo:tangmen_realm` 的 `(0.5, -16, 24.5)`，数据包入口 / 任务指引写 `26.5`、守碑人在 `18`；本轮用户表示「无所谓」，未改动。
- **旧村民 NPC**：旧版 16 位村民实体及其 Offers NBT 未删除，客户端打开其交易界面会自动跳转「旧城商队 · 兑换」商城页；若使用无 `douluo-ui` 模组的客户端，则仍会看到旧交易界面且无法用金币物品付款（整合包自带该模组，正常无需担心）。
- **客户端 UI 验证范围**：专用服务端探针验证了服务端购买扣款 / 发货、魂导器安装持久化 / 存取 / 五档容量 / 重启保持、旧物品自动入账、酒馆扣款、商人 NPC 生成与剧情触发；`ShopScreen`、`SoulToolScreen`、`InventoryScreenMixin` 槽位、旧村民 `MerchantScreen` 跳转属于客户端渲染 / 交互，已通过编译与 mixin refmap 检查，但未在带图形界面的客户端中逐项点测，实机若遇界面坐标或点击区域偏差需按截图微调。
"""

SEC_ELEVEN = r"""
## 十一、V1.3.0 增量服务端验证结果（`probe_v1302.py`，数据包 v39 / 模组 1.17.0）

- **结果：exit 0，52 项检查全部 OK，`FAILURES: 0`；数据包 / 函数加载错误 0，运行期命令错误 0，模组运行期异常 0（两阶段：正常启动 + 重启后持久化）。**
- **探针方式**：Fabric 专用服务端（`work_gameplay/server_test`）以 `-Ddouluo.v1302.debug=true` 启动，假玩家 `v37bot` 执行真实命令与数据包 / 模组函数。
- **覆盖项（全部 OK）**：
  - 加载与计分板：无函数 / 解析 / 战利品表加载错误；`dl_gold`、`dl_tool` 目标存在。
  - 奖励与钱包：`tangmen/ftb_enter` 奖励使 `dl_gold 0 → 20` 且不产生旧金魂币物品；`give snowball{CustomModelData:2201} 7` 在 1 秒内自动入账（100 → 107）并删除旧物品；旧物品计数 = 0。
  - 酒馆 `tavern_buy`：`dl_gold=5` 购买后变 4 且获得血腥玛丽 ×1；`dl_gold=0` 时拒绝购买且不产生物品、不出现负数（全程不再依赖旧 2201 物品）。
  - `/douluobuy` 商城：木棍 ×3（id1，2 金）扣 6（100→94）发货 3；余额 5 买 3 根被拒且余额不变；魂导器 id22「明月囊」扣 1000（5000→4000）得到 CMD 2450×1；id26「二十四桥明月夜」扣 5000（6000→1000）得到 CMD 2454×1；旧城商队 id27 武魂觉醒石 ×2 扣 10 得 CMD 2210×2；id30 疗伤药 1 份（2 件）扣 2 得 CMD 2215×2；id32 诸葛神弩箭匣 1 份（8 件）扣 4 得 CMD 2219×8；不存在的商品 id 999 被拒不扣款。
  - `/douluotool` 魂导器：tier1 安装后 `dl_tool=1`、`cap=20`；存入整组钻石 5 → `used=1 items=5`，背包钻石 0；取出 → `used=0 items=0`，背包钻石 5；7 颗钻石半组存入（向上取整 4）→ `items=4`、背包余 3，`takeall` 后背包 7、`used=0 items=0`；五档逐一安装容量校验 `tier=1..5` → `cap=20/40/60/80/100` 全部符合；tier5 存入 3 颗钻石后停服重启。
  - 重启持久化：重启后 `douluotool info` 仍为 `tier=5 cap=100 used=1 items=3`、`dl_tool=5`；`withdraw` 取回钻石 3；`uninstall` 后 `tier=0`、`dl_tool=0` 且背包回收 CMD 2454「二十四桥明月夜」×1。
  - 商人 NPC 与剧情接入：玩家位于圣魂村时 `second_tick` 自动触发 `ensure_merchants`，两位商人的 `marker` / `item_display` / `text_display` 共 6 个实体全部存在；手动重复调用两次后按 tag 统计仍各只有 1 个 marker（无重复实体）；靠近钱通时 `dl_story_near=144`、靠近墨衡时 `dl_story_near=145`；触发 `dl_trigger 144/145` 与 `talk_*` / `help_cheats/shop` / `help` / `help_cheats` 函数执行无命令错误；`give_tool_5` 发放 CMD 2454 成功。
  - 旧城商队 SNBT 客户端解析：`ShopData.previewStack` / `ShopManager.giveGoods` 使用 `StringNbtReader.parse` 的旧商品 NBT 在服务端购买流程中解析正常（上述 id27/30/32 发货已验证）；客户端预览由同一 `ShopData.previewStack` 解析，未经图形界面实机点测。
- **未覆盖（如实说明）**：`ShopScreen` / `SoulToolScreen` / `InventoryScreen` 魂导器槽位点击 / 旧村民 `MerchantScreen` 跳转等客户端 GUI 渲染与鼠标交互未在专用服务端中执行（仅编译、mixin refmap、类文件存在性校验通过）；正式进游戏若需微调界面坐标 / 提示换行请以实机截图为准。
- 探针源代码：`work_gameplay/scripts/probe_v1302.py`；原始输出：`work_gameplay/probe_v1302_out.txt`；服务端日志：`work_gameplay/server_test/probe_v1302_run1.log`、`probe_v1302_run2.log`。
"""

SEC_TWELVE = r"""
## 十二、优化补丁（版本号仍为 V1.3.0）

> 在不改版本号、不改数值与功能入口的前提下进行的一轮客户端 / 服务端性能与健壮性优化。

1. **商城界面性能**：商品图标按商品编号缓存，旧城商队 20 种带 NBT 商品不再每帧 `StringNbtReader.parse` 解析 SNBT；金币栏余额标签压缩为「金币栏：N 金魂币」并做防重叠定位（x ≥ 440）。
2. **旧村民交易跳转清理**：客户端切到「旧城商队·兑换」前先按原版流程关闭 `MerchantScreen` 容器并还原玩家容器，商城 `close()` 也补充村民容器清理，避免残留幽灵交易栏 / 物品不同步。
3. **商城购买原子化**：`ShopManager.handleBuy` 先将整笔订单物品全部构造并校验（含旧城商队 NBT、CMD 商品、原版物品 ID），确认可发放后才扣 `dl_gold`；商品数据异常时提示且不扣款；无 UI 客户端提示改为引导使用整合包客户端（不再误提示未注册的调试指令）。
4. **魂导器数据落盘**：`SoulToolManager` 连续存入 / 取出改为 dirty 标记 + 每 20 tick 批量保存（安装 / 卸载 / 调试安装仍立即保存；退服 / 停服强制落盘）；保存改为「先写 `.tmp` 再原子替换」，降低主线程连续磁盘写与崩溃时半截 NBT 风险。
5. **魂导器降档保护**：换档 / 手改 `dl_tool` 导致容量变小时，超出新容量的物品改为退回玩家（背包满则掉落脚下），不再静默丢失；魂导器存储界面增加其它按键保护，只响应左键与右键。
6. **商人 NPC 常驻逻辑**：`gameplay/shop/second_tick` 改为「六件实体（两套 marker / model / text_display）任一缺失时才调用 ensure_merchants」，不再每名玩家每秒全量扫描并 kill / summon，减少实体与命令开销。
7. **正式存档站位复核（只读 NBT 检查）**：钱通 (-1827,66,539) 脚下 y=65 为土径 / 泥土 / 草方块，墨衡 (-1817,66,545) 脚下 y=65 为草方块 / 土径；两者 y=66~68 均为空气，头顶空间足够，无建筑重叠。
8. **验证**：重新编译 `douluo-ui-1.17.0.jar`（447,497 B），同步 4 处实例与文档；清理测试端旧计分板后重跑 `probe_v1302.py`：**52 项全部 OK，FAILURES 0**（含重启持久化）。版本号保持 V1.3.0 / 数据包 v39 / 模组 1.17.0 不变。
"""

# ------------------------------------------------------------------ 1. 主文档
t = DOC.read_text(encoding="utf-8")
# 去掉旧的增量块（幂等）
t = re.sub(r"\n?" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "\n", t, flags=re.S)
# 更新页眉第 3 行摘要（只加一次）
old_line = "> 本文档包含：V1.3.0 更新内容（原版经验 1:1 转修为、魂兽 / Boss / FTB 奖励转修为、Boss 与魂兽梯度加强、玩家削弱、大明二明门槛 80 级、60 格高竞技场围墙、Boss 场地禁飞与战后恢复飞行、唐门秘境分帧构建）"
new_line = "> 本文档包含：V1.3.0 更新内容（原版经验 1:1 转修为、魂兽 / Boss / FTB 奖励转修为、Boss 与魂兽梯度加强、玩家削弱、大明二明门槛 80 级、60 格高竞技场围墙、Boss 场地禁飞与战后恢复飞行、唐门秘境分帧构建、**金币栏钱包 / 商人与商城 UI / 魂导器五档与 E 背包安装槽**）"
if old_line in t:
    t = t.replace(old_line, new_line, 1)
# 文末追加
if not t.endswith("\n"):
    t += "\n"
t += "\n" + BEGIN + "\n" + SEC_TEN.strip("\n") + "\n" + SEC_ELEVEN.strip("\n") + "\n" + SEC_TWELVE.strip("\n") + "\n" + END + "\n"
DOC.write_text(t, encoding="utf-8")
DOC_DIST.write_text(t, encoding="utf-8")
print("DOC updated:", len(t), "chars")

# ------------------------------------------------------------------ 2. 玩法说明
p = PLAY.read_text(encoding="utf-8")
p = re.sub(r"\n?" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "\n", p, flags=re.S)
old_sum = "> 本文件对应 V1.20 测试版（V1.3.0 唐门工坊：mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0 · 原版经验转修为 + 魂兽/Boss 梯度加强 + 玩家削弱 + 60 格竞技场围墙与禁飞 + 唐门工坊/魂骨/秘境；"
new_sum = "> 本文件对应 V1.20 测试版（V1.3.0 唐门工坊 + 金币栏/商城/魂导器增量：mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0 · 原版经验转修为 + 魂兽/Boss 梯度加强 + 玩家削弱 + 60 格竞技场围墙与禁飞 + 唐门工坊/魂骨/秘境 + 金币栏钱包 / 商人与商城 UI / 五档魂导器与 E 背包槽位；"
if old_sum in p:
    p = p.replace(old_sum, new_sum, 1)
# 在 V1.3.0 段落末（「完整独立说明文档」一行后）插入增量小节
anchor = "8. **完整独立说明文档**见整合包根目录《斗罗大陆_V1.3.0完整说明文档.md》（含 V1.3.0 全部数值表、唐门 / 魂骨 / 修为体系、160 魂技、13 Boss 与全部作弊指令）。"
add = anchor + "\n\n" + BEGIN + r"""
#### V1.3.0 增量 · 金币栏 · 商人与商城 · 魂导器（mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0）

1. **金币栏钱包（金魂币不占背包）**：金魂币改为记分板 `dl_gold`，屏幕右上角显示「金魂币 N」余额栏；旧金魂币物品每 10 tick 自动折算入账并删除；数据包 152 条金魂币奖励全部改为 `scoreboard players add @s dl_gold N`（合计 15,747，等值）；酒馆血腥玛丽（1 金魂币）和唐门工坊消耗金魂币均改为从金币栏扣款。
2. **商人 NPC 与商城 UI**：圣魂村新增两位常驻商人——**万宝商会掌柜·钱通**（材料商人，-1827,66,539，模型 CMD 7046）与**魂导器阁主·墨衡**（魂导器商人，-1817,66,545，模型 CMD 7047）。靠近后点击对话按钮打开对话，点「打开商城」进入 **商城 UI（ShopScreen）**：三个页签（万宝商会·材料 / 魂导器阁·魂导器 / 旧城商队·兑换），左侧分页商品列表、右侧详情与数量调节（-10/-1/+1/+10/+64/最大/重置），显示合计与余额不足提示；购买由服务端校验余额并扣 `dl_gold`，支持批量 1~9999 件。命令：`/douluo_shop mats`、`/douluo_shop tools`。
3. **材料商城（21 种，编号 1~21）**：木棍 2、线 3、羽毛 2、皮革 6、煤炭 3、铁锭 8、铜锭 5、金锭 16、红石粉 5、青金石 6、下界石英 8、钻石 35、绿宝石 12、黑曜石 10、铁块 70、金块 140、钻石块 300、普通药草 20、冰火灵液 35、魂环结晶 60、魂骨碎片 90（单位：金魂币）。
4. **魂导器阁（5 档，编号 22~26，仅此处出售）**：明月囊 +20 格 / 1000（CMD 2450）；乾坤袋 +40 格 / 1800（2451）；百宝锦囊 +60 格 / 2800（2452）；瀚海乾坤囊 +80 格 / 3800（2453）；**二十四桥明月夜 +100 格 / 5000**（2454）。图标与模型已生成并注册在 `snowball.json` 2450~2454。
5. **E 背包魂导器槽位（只能装 1 个）**：背包界面左侧新增 24×35 魂导器槽（`InventoryScreenMixin`）。空槽左键从背包安装（优先主手 / 最高档并消耗 1 件）；已装左键打开 **魂导器存储界面（SoulToolScreen）**：5×9 格/页分页、左键整组存取、右键半组存取、全部取出、ESC 关闭；右键槽位卸下并退回空间物品 + 回收魂导器物品；空间内物品死亡不掉落；重启 / 重登持久化到 `douluo_soultool.dat`。手持魂导器右键也可安装。
6. **旧村民商人兼容**：旧版 16 位原版村民（交易用金魂币物品）打开交易界面时自动跳转新商城「旧城商队 · 兑换」页（20 种商品，编号 27~46，沿用旧价与每份件数，如挑战令 15~150、疗伤药 2 金/2 件、觉醒石 5 等）；旧储物戒与旧重复定价的魂环结晶 / 魂骨碎片已从旧城商队下架。
7. **作弊 / 快捷指令**：`/function douluo:gameplay/help_cheats/shop`（金币栏 +100/+1000/+5000、清零、传送圣魂村商人广场、打开商城、获得五档魂导器）；`/function douluo:gameplay/shop/give_tool_1..5`；`/function douluo:gameplay/items/refund/common_coin_gold`（金币栏 +1）；`/scoreboard players set @s dl_gold <数值>`；玩法说明与作弊目录已同步（help ㉙㉚㉛、作弊 ⑬）。
8. **版本与验证**：版本号保持 **V1.3.0**（整合包同名 mrpack 覆盖、模组 1.17.0、数据包 v39 未升）。服务端增量探针 `probe_v1302.py`：**52 项全部 OK，FAILURES 0**（含重启持久化）；客户端 GUI 仅编译与 mixin 映射校验，未图形界面点测。详细表与调试命令见根目录《斗罗大陆_V1.3.0完整说明文档.md》第十、十一章。
""" + END
if anchor in p:
    p = p.replace(anchor, add, 1)
else:
    p = p.rstrip() + "\n\n" + BEGIN + "\n" + add + "\n" + END + "\n"
PLAY.write_text(p, encoding="utf-8")
print("PLAY updated:", len(p), "chars")

# ------------------------------------------------------------------ 3. 启动与联机说明
s = START.read_text(encoding="utf-8")
s = re.sub(r"\n?" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "\n", s, flags=re.S)
if not s.endswith("\n"):
    s += "\n"
s += "\n" + BEGIN + r"""
十九、V1.3.0 增量：金币栏 · 商人与商城 · 魂导器（版本号保持 V1.3.0 / mod 1.17.0 / 数据包 v39 未升 / 资源包 V1.3.0）
1. 金币栏钱包：金魂币不再占背包，余额记在 dl_gold 并显示在屏幕右上角「金魂币 N」；旧金魂币物品自动入账；数据包 152 条奖励（合计 15,747 金）改为直接入账；酒馆买酒与工坊消耗从金币栏扣款
2. 圣魂村新常驻商人：万宝商会掌柜·钱通（材料，-1827,66,539，模型 CMD 7046）与魂导器阁主·墨衡（魂导器，-1817,66,545，模型 CMD 7047）；走近点对话按钮 →「打开商城」进入商城 UI（/douluo_shop mats|tools）
3. 商城 UI：三页签（材料 21 种 / 魂导器 5 档 / 旧城商队兑换 20 种），选商品与数量（-10/-1/+1/+10/+64/最大/重置），合计与余额不足提示，服务端校验扣款发货；旧 16 位村民商人点开自动跳转「旧城商队·兑换」页（沿用旧价）
4. 魂导器：E 背包界面左侧新增魂导器槽位（只能装 1 个）：左键空槽从背包装，已装左键打开存储界面（整组/半组存取、全部取出、分页），右键槽位卸下并退回物品与魂导器；空间内物品死亡不掉落，重启持久化
5. 五档魂导器（仅魂导器阁出售）：明月囊 +20 格 1000 / 乾坤袋 +40 格 1800 / 百宝锦囊 +60 格 2800 / 瀚海乾坤囊 +80 格 3800 / 二十四桥明月夜 +100 格 5000（金魂币）；图标为新建像素风囊袋（CMD 2450~2454）
6. 作弊与帮助已同步：/function douluo:gameplay/help_cheats/shop、/function douluo:gameplay/shop/give_tool_1..5、/scoreboard players set @s dl_gold <数值>；help 新增 ㉙㉚㉛
7. 服务端增量探针 probe_v1302.py：52 项全部 OK / FAILURES 0（含重启持久化、五档容量 20/40/60/80/100、NPC 生成与 144/145 触发）；客户端 GUI 仅编译与 mixin 映射校验，未图形界面点测
8. 版本号按要求保持 V1.3.0 不变，mrpack 同名覆盖：渐渐的斗罗之旅V1.3.0测试版.mrpack；完整说明见根目录《斗罗大陆_V1.3.0完整说明文档.md》第十、十一章
""" + END + "\n"
START.write_text(s, encoding="utf-8")
print("START updated:", len(s), "chars")
print("BACKUP:", BAK)
print("SEC_TEN len:", len(SEC_TEN), "SEC_ELEVEN len:", len(SEC_ELEVEN))