# 七杀剑 · 追隙　补返撩预按与挥空开发交接 R277–R290

先读 [十四条已定需求](已定需求.md)，再读 [动作、计时、素材来源和接入说明](接入说明.md)。实现者先看接入说明第 11 节和 `src/reserve`。R277 保留新版火花。R278 只接受弹开以后新按下的攻击。R279 刺入与抽回共用一次命中。R280 轻敌收胸后滑，肩随剑尖再站稳。R281 回刺命中，下一次点按接返撩。R282 扎空，下一次点按从平刺重起。R283 极硬甲弹开，闪到侧面才接返撩。R284 途中预按一次，按实际落点决定下一剑。R285 落地时对手已转来，重新平刺。R286 返撩出刃后对方转身，打中极硬甲仍为返撩，按返撩的一成伤害弹开。R287 第二次被弹开后可以再绕侧补一次返撩，第三次弹开断连。R288 补返撩打中外露裂痕才接截月，普通鲸甲下一次平刺。R289 补返撩出刃后能预按一次，接触结果决定出什么，第三弹清空。R290 彻底挥空，必须重新点按才出平刺。

## 公开版先从这里开始

[《追隙》预按练习](../practice/reserve/index.html) · [评审原声慢放](../clips/D05-289-290-reserve.mp4?raw=1) · [32 段对照](../clips/README.md) · [完整复现步骤](../reproduce.md)

先用浏览器直接打开练习。需要重建时进入本目录运行下面第一行，使用一个新的输出目录。已配好 Playwright 与 Chromium 时再跑第二行。最后一行是可选录制，需要 FFmpeg 等依赖。

~~~powershell
python -X utf8 -B public_build.py "..\..\replay-pages"
python -X utf8 -B test_reserve.py "..\..\replay-pages"
python -X utf8 -B record_public.py "..\..\replay-pages" reserve "..\..\take-reserve"
~~~

- 公开版的 10 个练习页使用 public_media.py 绘制的火花和 timbre/sounds 中的 21 条独立合成的短音效。听手感请切换格挡、入肉、击甲和挥空。timbre/impact.py 供另做音色变体。data/public-pages.json 是公开页的 SHA-256。
- 录制输出 cut.mp4 使用上述交互音效。Release 的 10 段成片保留各自此前的评审混音，接触与分镜时间一致。要复核评审声音，看 [音轨核对表](../checks/audio.json)。想在相同分镜的复录上听旧声，用下方复现说明中的 review_audio.py。正式动作若改了接触时刻，就要重新对齐声音。
- 下文提到的 data/pages.json、tests 下的早期成片摘要、原附件审计和 rebuild.py 只用于已有原件的本地对照。它们不校验公开新页面。公开版路径不需要任何私有附件。发布物不含原始打斗包、提取的音源、原图集、动画 XML、个人存档或 MC 模组。

## 入口顺序

| 路径 | 用途 |
|---|---|
| `src/reserve` | 《追隙》预按版。先看 angle.js 的 retryTap、settleIntent 和 ui.js 的 advance，再对照 java/LastRetry.java 以及 java/PivotContact.java。 |
| `src/retry` | 《追隙》。从第二次弹开开始接手。先看 `angle.js` 中的 settleRetry、retryTap、atPlate 和 `java/LastRetry.java`。 |
| `src/pivot` | 《转锋》。沿用 src/angle 的骨架和材质，覆盖角度、动作、界面与试样脚本。优先看落脚当刻的正甲朝向与出剑之后的实际接触。 |
| `src/angle` | 《折锋》。angle.js 负责甲面检查、弹刀与落地判定，armor.js 画甲，draw.js 管动作显示和机位，ui.js 管输入和回放。 |
| `src/link` | 《连锋》。从 chain.js 看两条续招路径，draw.js 看动作和表现，ui.js 看手动试剑。 |
| `src/settle` | 《承势》。先看正面回刺的四个定格，再切换原动作与新动作。 |
| `src/drawout` | 回锋版普通回刺。follow.js 求首次退出，pierce.js 只消费表现，blood.js 负责侧击和暴击、破韧。 |
| `src/second` | 第二拍机制，早按、左绕右绕、挥空和受阻。可同帧看前一版与新血迹。 |
| `src/contact` | 接刀、三连、旧新火花与三种局部时间。 |
| `src/riposte` | 仅用于回看历史动作。旧版早按缓存和九条血线已废止。 |
| `src/rig.js`、`src/stage.js` | 共用自制练习角色几何、运动和渲染。公开版重建时注入程序图集与独立合成音效。 |
| `data/acceptance.json` | 已定条目与反例。所有游戏验收状态仍为未验证。 |
| `data/guard-windows.csv`、`data/riposte.csv` | 振刀和派生攻击来源对照。 |
| `data/voices.csv`、`layout.json`、`rip.json` | 21 条混音与 28 个去重样本。 |
| `data/cuts.json`、`marks.json` | 第二拍分镜与本地动画时刻。return- 前缀对应回锋，settle- 对应承势，link- 对应连锋，angle- 对应折锋，pivot- 对应转锋，retry- 对应追隙，reserve- 对应预按版。 |
| `java` | 使用游戏现有 GuardRules 的独立示例。ContactFeedback 管表现，SecondBeat 管反击新按键和两拍血迹。RiposteLink 只决定正面回刺后的下一次普通攻击。FlankTrace 仅供静止练习目标的几何判例。活动目标看 PivotContact，最后一次补返撩看 LastRetry。 |
| `tests` | 两个本地版本的 Java 文本结果、几何扫描和十段视频的分镜、声音事件与摘要。reserve-film 对应追隙预按版，retry-film 对应追隙，pivot-film 对应转锋，angle-film 对应折锋，link-film 对应连锋，settle-film 对应承势，return-film 对应回锋，latest-film 对应第二拍，prior-film 对应卸锋初稿，first-film 对应接锋。 |
| `SHA256SUMS.txt` | 本包各文件摘要，清单自身除外。 |

## 无需素材即可跑的检查

先进入 rpg-v0.5 下的 duel 目录。以下命令均从这里执行，例子里的路径请换成所用游戏源码目录。Node 检查不需要下载 npm 包。Java 示例只在临时目录编译，绝不复制到游戏目录。

```powershell
node .\verify.cjs
node .\verify_link.cjs
node .\verify_angle.cjs
node .\verify_pivot.cjs
node .\verify_retry.cjs
node .\verify_reserve.cjs
python .\test_java.py "项目目录\mod\src\main\java\com\douluo\ui\GuardRules.java"
```

Node 参考输出见 `tests/geometry.txt`、`tests/link.txt` 和 `tests/angle.txt`。两套原 GuardRules 均应得到 TestContact 31 条、TestBeat 33 条、TestLink 30 条、TestDeflect 39 条、TestPivot 28 条、TestRetry 28 条和 TestReserve 23 条通过，每版共 212 条独立示例检查。换分支后若 GuardRules 的签名或规则变化，核对新定义，不能为了让测试变绿把旧类覆盖回去。

活动目标的对照输出另见 tests/pivot.txt。核对同一组输入和落点、轻重来刀、左右镜像、转身时序及实际触甲次数。

最后一次补返撩的检查见 `tests/retry.txt`，覆盖两种来刀、左右换位、第三次弹开、实际裂痕和不再点按。

预按版的离线几何测试见 `tests/reserve.txt`，覆盖两种来刀、同一按键时序的四种结算、提前点按、重复点按、挥空重按和接触音次数。

## 可选 · 持有原附件时对照旧稿

本机验证使用 Python 3.12.8、NumPy 2.4.6、SciPy 1.18.1、Node 24.21.0、JDK 的 release 17。审计脚本只要 Python 标准库。旧稿重建需要 NumPy 和 SciPy，公开练习页重建只需 Python 标准库。浏览器检查另用 Playwright 1.66.0 与本地 Chromium。录制还用 imageio-ffmpeg 0.6.0、psutil 7.2.2、微软雅黑。这里没有自动安装、联网或改游戏的步骤。

```powershell
$pack = "..\打斗素材交接包(1).zip"
python .\audit.py $pack ".\table-check"
python .\rebuild.py $pack ".\pages"
python .\test_ui.py ".\pages"
python .\test_link.py ".\pages"
python .\test_angle.py ".\pages"
python .\test_pivot.py ".\pages"
python .\test_retry.py ".\pages"
python .\test_reserve.py ".\pages"
python .\record_preview.py ".\pages" reserve ".\video-reserve"
python .\record_preview.py ".\pages" retry ".\video-retry"
python .\record_preview.py ".\pages" pivot ".\video-pivot"
python .\record_preview.py ".\pages" angle ".\video-angle"
python .\record_preview.py ".\pages" link ".\video-link"
python .\record_preview.py ".\pages" settle ".\video-settle"
python .\record_preview.py ".\pages" drawout ".\video-return"
python .\record_preview.py ".\pages" second ".\video-second"
```

使用空输出目录。录制目录需是新路径。未安装默认 Chromium 时，将本进程环境变量 `BROWSER_PATH` 指向本机可用的 Chromium 可执行文件。运行低内存检查时会等可用内存恢复。一次跑一段，机器吃紧可先用 `pages/reserve/index.html`。

* audit 对附件本身做 SHA-256 核对，再逐个核对内部 3444 份清单并生成两张对照表。文件名可变，内容必须匹配已审版本。遇到改版原件时先重新审查，不能把同名原始包冒充第二版。
* rebuild 按混音配方与图集名生成本地 mix 和十个可双击的 HTML。逐个对照 `data/pages.json`。不需要本地 HTTP 服务器。点播放才能有声音。输出张贴前留意原始音画素材的使用范围。
* test_ui 在离线浏览器中检查速度、早按、按住、松开重按、真实 F 和 J 输入、四个受力定格的同帧往返、三个血迹查看点、血迹关闭和挥空。计时检查受计算机负载影响，失败先看实际按键时刻与帧号，不要放宽第二拍门槛。
* test_link 在本地离线页实测 J 键与鼠标点按。包含命中接返撩、挥空接平刺、早按不追、按住不追、切镜头不挪时刻和四个镜头的血迹强度对照。对照视频为脚本编排的演示，手动输入由本项独立检查。
* test_angle 读取折锋重建页，分别实测空地、左墙、右闪、原地与即时防御。额外核对长按、途中二次点按、落地后点按、按键释放、对手躲开、镜头与窄屏。
* test_pivot 验证提前与迟转两种左右侧闪、预按一次、撞墙、原地、即时防御、七个机位和窄屏。重建对照图时将 record/pivot_poster.py 复制到已录制的 video-pivot 目录并在该目录运行，使用同目录的 lab.py 和 index.html。
* test_retry 从第二次弹开接手。右闪击中裂痕，左闪打中完整甲，对手回身触发第三弹。检查手动预按、重复按键、守势与无后续输入。重建对照图可把 record/retry_poster.py 复制到 video-retry 目录后运行。
* test_reserve 先选择四种练习，补返撩出刃期间预按，测试重复输入、挥空后保持收势和松开重按。再关掉自动侧闪，验证手动 D、J、J。重建对照图可把 record/reserve_poster.py 复制到 video-reserve 目录后运行。
* record_preview 生成 1280×812、60 fps 的 H.264 和 48 kHz AAC。每段目录里的 cut.mp4 是有声片，silent.mp4 是中间文件。录制按既定按键轨迹渲染。先验静音画面，再按相同时间轴加音频，最后比较加声前后解码图像。字体、显卡、编码器变化会影响二进制摘要。
* 录制脚本是定版试样的复跑入口。修改动作后同步更新实际页面、录制分镜和 marks 里的新接触时刻，重新审画面、重新导出，不能拿旧声音轨套新动作。

## 交付边界

目前可复现的是本地 WebGL 试样、脚本与独立状态检查。它们不代表游戏网络、武魂同步、打击伤害、光影兼容或低端性能已通过。确定对应 MC 构建后，在真实入口对照接入说明的第 06 至 11 节补测。回退时可以单独关闭新表现或撤回新输入适配，不要回滚其他人的游戏改动。
