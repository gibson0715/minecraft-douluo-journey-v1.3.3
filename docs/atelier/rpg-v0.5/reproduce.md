# 复现《追隙》和这批离线演示

[交接首页](README.md) · [开发顺序](00-start.md) · [32 段视频](clips/README.md) · [声音清单](checks/audio.json) · [上一轮复跑](../rpg-v0.4/README.md)

## 只想看动作或听原来的声音

1. [下载交接包](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/download/rpg-handoff-v0.5/Douluo-RPG-v0.5-R001-290.zip)，解压到一个新目录。保留 `rpg-v0.4` 和 `rpg-v0.5` 两个并排的文件夹。克隆仓库的开发者从 `docs/atelier` 进入同样两层目录。
2. 双击 `rpg-v0.5/index.html`，离线即可检索 290 项。默认选 R290。点「看对照慢放」播放 17.62 秒有声视频。若浏览器不支持 H.264 / AAC，直接用本机播放器打开 [随包视频](clips/D05-289-290-reserve.mp4)。另 31 段在 [发布页](https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3/releases/tag/rpg-handoff-v0.5)。
3. 点「打开练习页」。在「自己预按」切换四种场景。先保持「自动右闪和补返撩」勾选，出刃提示亮起后点一下 J。按住不会再出一剑。取消勾选，等第二次弹开后点 D 或 A，途中点一次 J，再等补返撩出刃后点第二次 J。可选第一人称、越肩与俯视对照。F 防御，空格暂停，左右方向键逐帧看。
4. 首次发声要在网页里有一次主动操作。成片使用评审混音，网页使用独立合成的声音，二者分开验。网页的视觉动作按时间倍率回放，格挡、踏步、入肉、触甲等短音色在各自事件处响起。未接触不能响入肉声。听时保持系统音量不变，先用《追隙》里同一机位的实中和挥空作对照。

| 成片内时间 | 要看或听的事件 |
|---|---|
| 0.00 秒 | 提前登记一次，命中裂痕后接截月 |
| 3.87 秒 | 命中完整侧甲，金属接触后回平刺 |
| 6.43 秒 | 同一预按的时机对照 |
| 10.45 秒 | 第三次被弹开，旧输入不再出招 |
| 12.53 秒 | 补返撩挥空，保留风声，收剑 |
| 14.73 秒 | 重新点普攻，出平刺，重新判距离 |

表内为剪辑时刻。移植要读施放和碰撞事件，不能用影片秒数驱动游戏战斗。

## 离线检查

以下命令从 `rpg-v0.5` 目录运行。检查不需要账号、私有打斗包或游戏存档。此轮环境为 Windows、Python 3.12、Node 24、JDK 21，Java 源码目标 17。先不带 `-O` 运行，保留脚本断言。

~~~powershell
python -X utf8 -B checks/verify.py
python -X utf8 -B ../rpg-v0.4/checks/verify.py
python -X utf8 -B studio/verify_kit.py
Get-ChildItem -LiteralPath duel -Filter "verify*.cjs" | ForEach-Object {
    node $_.FullName
    if ($LASTEXITCODE -ne 0) { throw $_.Name }
}
~~~

首条只依赖 Python 标准库，检查版本内摘要、编号、验收表、链接、公开练习页、音效文件与随包视频。若已把 32 个视频全部放在一个目录，可在首条命令尾部追加该目录路径核对全部摘要。不要把同名错版文件混用。

Java 的振刀示例另读仓库真实的 GuardRules.java。从 Git 检出目录中执行以下命令。仅有 ZIP 时可以直接看 [基线记录](duel/tests/3e2faa8.txt) 或指定自己仓库的真实路径。控制类源码与测试只在临时目录一起编译。

~~~powershell
python -X utf8 -B duel/test_java.py ../../../mod/src/main/java/com/douluo/ui/GuardRules.java
~~~

七组示例分别为 31、33、30、39、28、28、23，共 212 项。基线 GuardRules.java 的本地 SHA-256 为 `7eece62dbb63ae7a38fd520f59874e259c6988e07985111ed07d4f9e58dd851c`。遇到换行符差异先比较文本。若 API 已变，按目标版适配示例。

## 自己生成公开页和录屏

公开页已附上，观看不需要安装工具。重建 10 个页面只用 Python 标准库。浏览器测试另需 Playwright 和 Chromium，脚本接受当前进程的 BROWSER_PATH 指向已安装的兼容 Chromium。重录需要 NumPy、psutil、imageio-ffmpeg 和可用的中文字体。使用新的空输出目录，按下列顺序执行，不要覆盖原网页。

~~~powershell
python -X utf8 -B duel/public_build.py ../my-pages
python -X utf8 -B duel/test_reserve.py ../my-pages
python -X utf8 -B duel/record_public.py ../my-pages reserve ../my-take
python -X utf8 -B duel/review_audio.py clips --scene reserve
~~~

- `my-pages` 包含 10 个页面与 mix 文件夹。`my-take/movie.json` 是重绘帧数与分镜，`silent.mp4` 是《追隙》的静音画面，`cut.mp4` 按网页声音配音，`finalmovie.json` 记录事件与同步结果。录制只处理本地演示，不捕获桌面或麦克风。其它场景名见 [公开页清单](duel/data/public-pages.json)。
- 复核旧混音时，最后一行先验证随包视频字节、视频流、AAC 音轨和解码 PCM。校验全部 10 段评审混音可改用 `python -X utf8 -B duel/review_audio.py 视频目录 --all`。核对时使用与制片一致的 FFmpeg 版本，解码器版本变化可能影响 PCM。
- 只有在页面、分镜、帧数和画面流与本次发布一致时，才可以把评审声音无损合回刚重录的《追隙》。命令如下。不同显卡、字体和编码器可能让逐帧结果发生变化。校验失败时保留当前重录，使用随包成片核对声音，再按新的真实接触时刻配音。

~~~powershell
python -X utf8 -B duel/review_audio.py clips --scene reserve --render ../my-take --output ../my-review.mp4
~~~

## 浏览器和例外情况

~~~powershell
python -X utf8 -B checks/test_portal.py
python -X utf8 -B checks/test_blade.py
python -X utf8 -B studio/verify_kit.py --ui
foreach ($part in "ui","link","angle","pivot","retry","reserve") {
    python -X utf8 -B "duel/test_$part.py" practice
    if ($LASTEXITCODE -ne 0) { throw $part }
}
~~~

首页覆盖桌面与两种窄屏、按编号和主题查找、无结果恢复、播放或本机播放器入口，以及进入《追隙》。其余测试覆盖剑气、三连、退场、护法、跟随、振刀和续招。建议一次只开一个重录进程。网页空白时先确认解压完整、同目录依赖未移动、浏览器支持 WebGL 2。若只对照动作，可直接用 MP4。

## 怎样交回游戏验证结果

复制 [验收表](acceptance.tsv)，保留编号，填入实际测试的提交号、MC 版本、单人或联机、武魂、目标、输入时刻、观察结果和证据路径。复现失败就记失败或阻塞。尤其要对照服务器实际伤害、重复输入、第三弹、挥空、角色掉线、同年魂环的唯一归属，以及关闭演出后是否仍只结算一次。网页与独立 Java 用例都不能替代这一步。
