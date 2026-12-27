# 斗罗 1.4.1 地标建筑与山道复现记录


## 来源与范围

唐家三少《斗罗大陆》是设定参考。游戏地图底本由用户提供。新增方块场景与生成器由 Codex 地图实施者 towns140 编写。剧中信息和本地图设计分列如下。原著章节链接供核查设定，未提取动画、插画或其他游戏模型。文本中的方位、格数、间距和亮度是本地图的设计值。

基线为仓库 `e18fb6613bc68ae7952d2049120ec4ef9507c215` 与 1.4.1 公开初始世界，Java 版 1.20.1，Anvil DataVersion 3465。施工依赖地形、朝向和 NPC 脚本。不要覆盖玩家世界。

| 书中依据 | 本地图处理 |
| --- | --- |
| [第一章](https://www.kanunu8.com/book6/douluodalu/84986.html)与[第二章](https://www.kanunu8.com/book6/douluodalu/84987.html)的圣魂村铁匠铺、六石觉醒仪式 | 以炉膛、工作台、木料和黑石阵区分作坊与觉醒室。村碑、题牌和夜灯是本地图的识别标志。 |
| [第十七章](https://www.kanunu8.com/book6/douluodalu/85004.html)的史莱克招生点设在普通村庄，带木牌和小贩 | 保留木屋和泥路，补招生摊、香肠车、器材、教室和考核场。 |
| [第五十八章](https://www.bidutuijian.com/books/douluodalu/059.html)的天斗皇家学院有明黄院墙、琉璃瓦和林荫路 | 新建低墙侧廊、训练庭，原塔楼仍作教学空间。原塔堵住的路已打通。 |
| [第一百四十二章](https://www.bidutuijian.com/books/douluodalu/143.html)的月轩为五层，入口有影壁、桌案、两侧楼梯 | 利用底图已有七块楼板，首层至五层接通左右双梯，五层上方两块改成环廊。大琴立面属创作。 |
| [第二十二章](https://www.kanunu8.com/book6/douluodalu/85010.html)与[七宝琉璃宗设定](https://bkso.baidu.com/item/%E4%B8%83%E5%AE%9D%E7%90%89%E7%92%83%E5%AE%97/8596719) | 借武魂的七层塔意象重做塔楼。各层可经折梯进入，议事席、彩檐、塔院均为地图设计。 |
| [第八十章](https://www.biquge2026.com/book/douluodalu/85.html)、[第一百二十一章](https://www.bidutuijian.com/books/douluodalu/122.html)和[第二百八十七章](https://www.tianyabooks.com/net/douluodalu1/60355.html)分别涉及教皇令、武魂城及六翼天使 | 从城墙六徽取意，在长阶下方和殿门集中配置剑、锤、冠、人、龙、菊。巨拱、侧廊阅览席、六翼后殿、吊灯和圆顶为地图构图。 |
| [第一百四十六章](https://www.bidutuijian.com/books/douluodalu/147.html)、[第一百四十七章](https://www.bidutuijian.com/books/douluodalu/148.html)和[第一百四十九章](https://www.bidutuijian.com/books/douluodalu/150.html)有五座山峰、铁索、运料、寒霜、灰石堡、五米门和前后院 | 从昊山村东北折返上山，跨四段悬索走到第五座山顶。为步行安全扩大桥面，设护栏、承重横梁和双缆。主门净高五格，题字由逐格石刻绘制。营房、餐厅、铸造工位与室外操练台属扩写。 |
| [第一百八十四章](https://www.bidutuijian.com/books/douluodalu/185.html)写到庚辛城铁匠协会总会五层分工 | 底图旧炉房保留，在空置地块增设五层分厅。按金属交易、稀有金属、考核、贵宾拍卖、办公自下而上配置，附折梯和锤形门徽。 |
| [第一百三十五章](https://www.bidutuijian.com/books/douluodalu/136.html)的暗色城墙和紫月 | 杀戮城门采用悬挂式紫月装置，杀戮场、黑市、祭台与小镇分别补看台、铺面、悬索和酒馆。 |
| [第二百二十章](https://www.bidutuijian.com/books/douluodalu/221.html)、[第二百二十六章](https://www.kanunu8.com/book6/douluodalu/85243.html)、[第二百五十二章](https://www.bidutuijian.com/books/douluodalu/253.html)有白玉石柱、登山千零一级、无窗殿、外围七台和中央三层台 | 旧地图海拔差仅四十多格。两翼各布置缩尺折阶，四边各二十七颗珠灯属创作，未将一百零八根柱子认定为原著数量。三叉戟的造型、墙面浪纹和海马浮雕为体素改编。 |

## 复现与上游合并

以下命令从仓库根目录运行。样机 Python 3.12.8，NumPy 2.4.6，SciPy 1.18.1，nbtlib 2.0.4，另需 Pillow。保留 Python 默认断言，禁用 `-O`。输出世界和报告均写入新目录，不写入原世界。

```powershell
$src = "scripts/motion/world_interior"
$qa = "../rebuild"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
New-Item -ItemType Directory -Path $qa
$base = "../pristine/overrides/saves/斗罗大陆"
python "$src/build.py" $base "$qa/final.json" --output "$qa/output/斗罗大陆"
python "$src/inspect_map.py" "$qa/output/斗罗大陆" "$qa/final.json" $qa
```

- 复现发行版时，从原包提取初始世界。不要复用旧地图的缓存。
- 带 `--sites haoshan haotian` 且省略 `--output` 可单独试算。若需写入仅供预览的局部区域，在 Python 中用 `build.generate(root, cache, keys, True)` 返回编辑字典和测量结果，再用 `world_io.write_copy(root.resolve(), new_dir.resolve(), edits, True)`。同一组地标保持 `towns.SITES` 顺序。局部预览不是发布存档。
- 涉及新后置场景时，在同一份原始世界上注册新的 `build.refine` 包装函数，先调用原函数，再修改本站空间。使用 `form.lay` 时保留 `s.keep`。若替换已有目标，必须同步更新测试落脚点。所有逻辑在 `support.settle` 及 `world_io.write_copy` 前完成。地图集成只取当前报告 `regions` 所列文件。
- 昊天山道占用的路径超出两端 161 格测量边界。连接点从昊山村 `(2958,82,-1926)` 开始，经 `(3004,141,-1949)`、`(3096,146,-1927)`、`(3190,149,-1945)`、`(3276,151,-1962)` 进入 `(3276,150,-2018)`。桥面中央每步检查地板、三格净高与相邻高差，两端再接普通地标的步行检查。

## 1.4.1 离线复核

45 个地标视窗会修改 603,224 格，分布在 1,697 个区块、46 张区域文件内。世界写入器逐区块读回，比对调色板、新旧方块和区块信息。打包时对 46 张区域文件再核对 SHA-256 清单，初始 level.dat 直接取自上游。

生成器记录 168 处目标点和 233 处作坊接近点，未发现不可达项，原本可达的脚本保护点没有丢失。六面检查未报告悬空簇或无支撑的附属物。唐门折梯通过东侧的三处精确接点加固，保留头顶通道。检查模型取两格净高、最多一格高差，不能替代玩家实际走通全部剧情。
