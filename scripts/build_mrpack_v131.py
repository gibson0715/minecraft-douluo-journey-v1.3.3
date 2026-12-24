# -*- coding: utf-8 -*-
"""重新打包 V1.3.1 测试版 mrpack（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.1）：DIST 整个目录作为 overrides。"""
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.1测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

DESC = (
    "斗罗大陆主题开放世界 RPG 整合包 V1.3.1（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.1 / Minecraft 1.20.1 Fabric）。"
    "V1.3.1 修复：① 进入唐门极其卡顿——清理旧存档唐门维度 1874 个重复 NPC 实体（独孤博重复 607 套），"
    "second_tick 的 NPC 自愈改为每 5 秒且仅玩家在唐门 48 格内执行，ensure_realm 已建好走快速路径，"
    "去掉唐门大范围 forceload，并禁用 v1.7 遗留的启动 dedupe 强制加载/卸载 25 个区块迁移；实测首次/二次进入唐门 0 次 Can't keep up。"
    "② 修复不能飞行——GrowthManager 每 tick 判定 Boss 战场 / 唐门战斗 / dl_nofly 禁飞，离开禁飞区后觉醒且 ≥40 级立即恢复 allowFlying，过期标签自动清理。"
    "③ 魂骨技改为长按 B（≥60ms）在左侧呼出六部位侧栏（同时隐藏任务指引 HUD），滚轮循环选择或数字键 1~6 直选，松开 B 释放选中部位，快速点按不释放，解决按键重复；8 秒冷却与各部位效果不变。"
    "V1.3.0 内容完整保留：原版经验 1:1 转修为、魂兽/Boss/FTB 奖励转修为、Boss 与魂兽梯度加强、玩家整体削弱、大明二明 80 级门槛、"
    "半径 75 高 60 格斗兽场围墙与 Boss 场地禁飞、唐门秘境（遗址/试炼场/冰火两仪眼药园）与唐门工坊、魂骨体系、160 条魂技、"
    "金魂币钱包 dl_gold、商城 UI 与五档魂导器（20~100 格，1000~5000 金魂币）与 E 背包魂导器槽位。附《斗罗大陆_V1.3.1完整说明文档.md》。"
)

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.3.1-test-v40",
    "name": "渐渐的斗罗之旅V1.3.1测试版",
    "summary": DESC,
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
        if n % 400 == 0:
            print("packed", n, "files", round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", n, "override files,", round(time.time() - t0, 1), "s")
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
    names = z.namelist()
    idx = json.loads(z.read("modrinth.index.json").decode("utf-8"))
    print("testzip:", bad, "entries:", len(names), "versionId:", idx["versionId"], "name:", idx["name"])
    jars = [x for x in names if x.endswith(".jar") and "douluo-ui-" in x]
    print("douluo jars:", jars)
    assert jars == ["overrides/mods/douluo-ui-1.17.1.jar"], jars
    fd = "overrides/斗罗大陆_V1.3.1完整说明文档.md"
    print("has V1.3.1 full doc:", fd in names, "| matches DIST:", (fd in names) and z.read(fd) == (DIST / "斗罗大陆_V1.3.1完整说明文档.md").read_bytes())
    assert fd in names and z.read(fd) == (DIST / "斗罗大陆_V1.3.1完整说明文档.md").read_bytes()
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8")
    print("pack.mcmeta has v40:", "v40" in dp, "| V1.3.1:", "V1.3.1" in dp)
    assert "v40" in dp and "V1.3.1" in dp
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    ld = z.read(base + "load.mcfunction").decode("utf-8")
    tld = z.read(base + "tangmen/load.mcfunction").decode("utf-8")
    st = z.read(base + "tangmen/second_tick.mcfunction").decode("utf-8")
    print("load disables v17 dedupe:", "#v17_dedupe dl_tick 1000" in ld)
    print("tangmen load no forceload add:", "forceload add" not in tld and "forceload remove all" in tld)
    print("second_tick gated:", "#tm_chk" in st or "distance=..48" in st)
    assert "#v17_dedupe dl_tick 1000" in ld and "forceload add" not in tld
    rp = "overrides/resourcepacks/Douluo_Gameplay.zip"
    with zipfile.ZipFile(io.BytesIO(z.read(rp))) as rz:
        rn = rz.namelist()
        rmeta = rz.read("pack.mcmeta").decode("utf-8")
        print("RP entries:", len(rn), "| meta V1.3.1:", "V1.3.1" in rmeta)
        assert "V1.3.1" in rmeta
    with zipfile.ZipFile(io.BytesIO(z.read("overrides/mods/douluo-ui-1.17.1.jar"))) as jz:
        jn = jz.namelist()
        for cls in ["GrowthManager", "SoulBoneManager", "DouluoUiMod"]:
            assert any(x.endswith(cls + ".class") for x in jn), cls
        print("jar classes ok; client present:", any("DouluoUiClient.class" in x for x in jn))
print("old V1.3.0 mrpack kept:", (ROOT / "渐渐的斗罗之旅V1.3.0测试版.mrpack").exists())