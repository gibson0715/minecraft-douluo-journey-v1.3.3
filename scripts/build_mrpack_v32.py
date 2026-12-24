# -*- coding: utf-8 -*-
"""重新打包 V1.2.3 测试版 mrpack（mod 1.10.0 / v32）：DIST 整个目录作为 overrides。"""
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.3测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.2.3-test-v33",
    "name": "渐渐的斗罗之旅V1.2.3测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.3 测试版（mod 1.10.0 / 数据包 v30）：v32 重制魂师面板（C 界面）——固定紧凑 620×544 布局、10 魂技单行显示 + 独立「详情 »」按钮、自适应缩放不再溢出屏幕，彻底修复字体重叠与超出界面；新增魂技详情弹窗（16 武魂×10 魂技 160 条原著/原创魂技典故 + 伤害/属性/攻击距离/位移控制/自身与友方加成/敌方减益/领域/地形破坏范围）；新增 90 级 + 第九魂环解锁的荣耀封号系统——魂师面板左侧「设置封号」自定义 1~4 字前缀（如 渐渐 → 渐渐斗罗），服务端校验并 JSON 持久化，所有玩家可见的头顶炫酷流光渐变荣耀称号牌（深蓝金边铭牌 + 呼吸外发光 + 四角金钻）；新增斗罗大陆「落日对决」主题主界面资源包 Douluo_Title（定制金色标题字「渐渐的斗罗之旅」+ 20 条斗罗彩蛋标语，替换 EXCALIBUR 背景/标题并随包默认启用）；保留 v31 魂技效果解析、v30 修复（G 键收回、魂力恢复×2）、v29 十魂技完全体（160 魂技 / 96 个新 S 级 3D 精模 / 方块破坏）、魂环年份与属性体系、十环吸收上限与魂兽生态等全部内容。",
    "files": [],
    "dependencies": {
        "minecraft": "1.20.1",
        "fabric-loader": "0.20.1",
    },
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
        rel = p.relative_to(DIST).as_posix()
        z.write(p, "overrides/" + rel)
        n += 1
        if n % 300 == 0:
            print("packed", n, "files", round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", n, "override files,", round(time.time() - t0, 1), "s")