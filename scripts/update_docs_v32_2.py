# -*- coding: utf-8 -*-
"""v32.2 文档补充：斗罗大陆主题主界面 Douluo_Title 资源包。"""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
MD = DIST / "斗罗大陆_V1.20玩法说明.md"
TXT = DIST / "启动与联机说明.txt"

MD_PATCH = """### v32.2 斗罗大陆主题主界面 · Douluo_Title 资源包（mod 1.10.0 / 数据包 v30）

1. 主菜单背景改为「落日对决」斗罗大陆主题图（昊天锤 vs 蓝银皇/六翼天使武魂虚影、漫天金色魂环、落日森林），1920×1080，带轻微暗角与按钮区柔化压暗，菜单文字保持清晰可读
2. 主标题改为金箔立体书法「渐渐的斗罗之旅」（1024×256 透明贴图，含金光晕、深色立体挤出、细金边与星屑装饰），替换原版 EXCALIBUR 标题字；同时隐藏原 EXCALIBUR / JAVA EDITION 副标题残留
3. 闪烁标语（Splash）改为 20 条斗罗主题彩蛋（如「蓝银皇，缠绕！」「昊天锤，乱披风！」「十万年魂环，等你来拿！」「 Prepare for Douluo! 」等），替换原包 Prepare for battle!
4. 实现方式：新增独立资源包 `resourcepacks/Douluo_Title.zip`（pack_format 15），追加在 `options.txt` 的 resourcePacks 列表最后（最高优先级），覆盖 `textures/gui/title/background/panorama_overlay.png`、`textures/gui/title/minecraft.png`、`textures/gui/title/edition.png`、`texts/splashes.txt`，不改动 Excalibur 原包与任何模组代码；已随整合包内 options.txt 默认启用
5. 已用正式客户端真实启动到标题页并截屏验证（1920×1080、FPS 60、资源包按顺序加载无报错）；预览图见 `主界面预览_渐渐的斗罗之旅.png`
6. 以后想换背景：把新图重命名为 `panorama_overlay.png`（任意 16:9 分辨率 PNG）替换 `Douluo_Title.zip` 内 `assets/minecraft/textures/gui/title/background/panorama_overlay.png` 即可；想恢复原 EXCALIBUR 标题页，只需在「选项 → 资源包」把 Douluo 主题主界面移到左侧禁用

"""
md = MD.read_text(encoding="utf-8")
if "### v32.2 斗罗大陆主题主界面" not in md:
    anchor = "### v31 魂师面板 · 魂技效果标注（mod 1.10.0 / 数据包 v30）"
    assert anchor in md
    md = md.replace(anchor, MD_PATCH + anchor, 1)
    MD.write_text(md, encoding="utf-8", newline="\n")

t = TXT.read_text(encoding="utf-8")
if "十、v32.2 斗罗大陆主题主界面" not in t:
    add = """

十、v32.2 斗罗大陆主题主界面（Douluo_Title 资源包）
1. 主菜单已换成斗罗大陆「落日对决」主题背景（昊天锤 VS 蓝银皇/六翼天使，落日森林与金色魂环），主标题为金色书法「渐渐的斗罗之旅」，闪烁标语也全部换成斗罗彩蛋
2. 由独立资源包 resourcepacks/Douluo_Title.zip 提供并已默认启用（options.txt 资源包列表最后一项，优先级最高）；不需要改模组或 Excalibur 原包，不影响存档、联机与性能
3. 想关闭/恢复原 Excalibur 标题页：游戏内「选项 → 资源包」把「渐渐的斗罗之旅 · 斗罗大陆主题主界面」移到左侧禁用并应用即可
4. 想换别的背景图：把新图（建议 16:9）转成 PNG，重命名 panorama_overlay.png，替换 Douluo_Title.zip 里的 assets/minecraft/textures/gui/title/background/panorama_overlay.png 即可
"""
    TXT.write_text(t.rstrip("\n") + add, encoding="utf-8", newline="\n")
print("docs v32.2 updated")