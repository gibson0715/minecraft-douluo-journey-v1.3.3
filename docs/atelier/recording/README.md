# 斗罗之旅 · DeepSeek 实机录屏与命中核验

先在真正的斗罗战斗态里完成一次出招，再用第二遍侧拍解释武器轨迹。最后把靶子移到身后，验证同一招哪些位置打不到。

![七杀剑第二魂技的实机侧拍，人物和目标同时入镜](evidence/side.jpg)

*本地 1.4.2 Impact.1，七杀剑「剑气纵横」，Iris + BSL。上图是侧拍实录的第 181 帧，帧序号从 0 开始。它展示构图。扣血数据见下表。*

[① 安装与录制](01-start.md) · [② 接进现有自动验收脚本](02-integration.md) · [③ 对照数据及开光影缺剑](03-results.md) · [④ 复制给 DeepSeek](04-task.md)

## 先把这份目录拿全

在仓库默认分支 `main` 的 `docs/atelier/recording`。已有工作区不必切分支或覆盖本地修改。可以从空目录做一次独立的稀疏检出。

```powershell
git clone --sparse --filter=blob:none --depth 1 --single-branch --branch main https://github.com/gibson0715/minecraft-douluo-journey-v1.3.3.git douluo-capture
git -C douluo-capture sparse-checkout set docs/atelier/recording
Set-Location .\douluo-capture\docs\atelier\recording
python -B -X utf8 .\doctor.py
```

缺依赖见 [启动说明](01-start.md)。拿到文件后先核对 `SHA256SUMS.txt`，再放入测试实例。游戏模组、数据包、光影和录屏工具分别管理。示范数据来自指定的本地测试构建，当前分支里的游戏版本可能不同。

## 最短录制路径

1. 只把 [录屏器 JAR](atelier-capture-1.0.0-mc1.20.1.jar) 放进独立 Fabric 1.20.1 客户端的 `mods`。把 [doctor.py](doctor.py) 打印的两条 JVM 参数填入该实例。默认不开录。只支持本机未开放局域网的单人世界。
2. 模组、数据包和装备就绪后，保持第一人称，按 **Ctrl + F8** 开拍。等收招完成再按一次。用日志里的 `[DLREC] SAVED` 确认保存。模组不采集桌面或音频。
3. 重置同一用例。避开人物右侧的柱子，隐藏 HUD 后用 **Ctrl + F9** 录侧面。两次分开跑。正面看手和 HUD，侧面看人物、武器、目标及地面。
4. 对每个录制文件夹运行 `python -B -X utf8 .\finish.py "该次录制文件夹"`。交付 `review.mp4` 和 `review.json`。中间的 `raw.mp4` 还没有恢复真实时间。
5. 核对 [技能事件表](evidence/cases.tsv)。每一行要能回答技能是否被受理、目标是否仍在场、是否实际掉血。**静音片的音效一栏填「未测」。**

## 避免两个看起来像成功的错误

| 测试 | 一魂技 | 二魂技 | 四魂技 |
|---|---:|---:|---:|
| 尸壳位于正面 3.55 格，目标实际损失生命 | 350.67 | 507.40 | 987.97 |
| 尸壳位于身后 2.40 格，目标实际损失生命 | 0 | 0 | 987.97 |

- **扣蓝不代表命中。** 背后靶也会让前两招扣蓝并启动冷却。扇形和直线向前打空，只有以自身为中心的剑阵覆盖背后。盔甲架在该构建中被敌对目标过滤，不能拿它验收魂技伤害。
- **命中不代表显示合格。** 此次试验中，BSL 开启时第一人称只有双手，关闭光影后剑与臂甲恢复，伤害未变。独立测试把武魂接入手部缓冲后，开 BSL 也能看到剑。[三张实机对照及排查位置](03-results.md) 已列出。录屏工具本身不改斗罗战斗代码。

## 文件分工

| 文件 | 用途 |
|---|---|
| [source](source/) | 录屏模组源码与独立 Loom 工程。最终帧读回、后台编码、手动热键、固定机位。 |
| [automation/ShotProbe.java](automation/ShotProbe.java) | 供已有 QA 脚本引用，观察单一目标血量，不生成目标，不修改战斗。 |
| [doctor.py](doctor.py) · [requirements.txt](requirements.txt) | 检查依赖、编码、异常时间戳及旧文件保护。 |
| [finish.py](finish.py) | 按原始毫秒重新封装，完整解码核对时长和帧数，导出卡顿位置。 |
| [evidence](evidence/) | 从本次实机录像取出的五张对照帧、五份帧时间报告与 15 次施法的精简记录。 |

此目录不含玩家世界、原始聊天视频、登录信息、FFmpeg、光影文件或整合包。教程和预编译录屏器用于开发验收，避免混入玩家发布包。
