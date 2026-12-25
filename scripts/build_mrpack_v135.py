# -*- coding: utf-8 -*-
"""V1.3.5 mrpack 打包：把 DIST 全量作为 overrides，版本 1.3.5。"""
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.5测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

DESC = (
    "我的世界整合包：渐渐的斗罗之旅V1.3.5测试版（创作人 渐渐 / 特效与审核 Terence）。"
    "Minecraft 1.20.1 Fabric，模组 douluo-ui-1.18.0 / 数据包 v135 / 资源包 V1.3.3。"
    "V1.3.5 完整叙事层：客户端视觉小说 DialogueScreen 全面重写——世界不暂停、游戏内视角、上下 8% 电影黑边、"
    "左下磨砂玻璃面板显示说话人/身份/正文与角色立绘、正文 45 字/秒逐字显示（F/Ctrl 4 倍速）；"
    "右侧选项按钮宽 200–300 像素并随屏幕自适应，正文显示完 0.05 秒后开始、每隔 0.08 秒依次滑入；"
    "保留并强化对话无敌（服务端会话 + 商城模态判定）。服务端对话协议 v2（magic/sessionId/flags/revision/n×json），"
    "一次性选项 used[] 服务端校验、5 tick 去抖 + 8 tick 宽限、J 30 秒重开最近对话、关闭商城回到原对话节点；"
    "多页多说话人（5 个神位对话与主线开场）；新增 BossEpilogues 13 位 Boss 胜利后日谈与 Boss 战场阵亡失败重试对话；"
    "新玩家开场独白。说明文档重排为说明文档/ 主题 + 分版本 14 份；保留 v50 性能看门狗与全部卡顿优化。"
)
index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.3.5",
    "name": "我的世界整合包：渐渐的斗罗之旅V1.3.5测试版",
    "summary": DESC,
    "files": [],
    "dependencies": {"minecraft": "1.20.1", "fabric-loader": "0.20.1"},
    "overrides": "overrides",
}

t0 = time.time()
n = 0
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    z.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=1).encode("utf-8"))
    for p in sorted(DIST.rglob("*")):
        if not p.is_file():
            continue
        if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"):
            continue
        z.write(p, "overrides/" + p.relative_to(DIST).as_posix())
        n += 1
        if n % 500 == 0:
            print("packed", n, round(time.time() - t0, 1), flush=True)
TMP.replace(OUT)
print("MRPACK DONE", OUT.name, OUT.stat().st_size, "files", n, round(time.time() - t0, 1))