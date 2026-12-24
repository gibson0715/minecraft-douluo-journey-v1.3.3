# -*- coding: utf-8 -*-
"""打包 V1.3.2 测试版 mrpack（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.2）：DIST 整个目录作为 overrides。
按用户要求本轮只打 mrpack，不生成 PCL ZIP。"""
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.2测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

DESC = (
    "斗罗大陆主题开放世界 RPG 整合包 V1.3.2（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.2 / Minecraft 1.20.1 Fabric）。"
    "V1.3.2 更新：① 魂骨 5 碎片右键融合「魂骨匣」（未定品阶），开启按 40% 百年 / 30% 千年 / 15% 万年 / 10% 十万年 / 5% 百万年 掷品质；"
    "百万年魂骨属性与魂骨技为百年×6（CMD 2424~2429 百万年六部位、2430~2434 魂骨匣、2435 随机匣），删除工坊旧百年魂骨匣配方。"
    "② 挑战令牌方案 B：彻底删除挑战令相关物品/使用/退令函数与商店商品（旧挑战令指令失效），Boss 统一由 NPC 对话挑战。"
    "③ 杀戮之都·百胜之路：胜场计分 初+1/中+5/高+10，地狱场主截杀（30/60/90 胜：赤瞳 +15 / 血魇 +20 / 阎罗 +25 及奖励），"
    "三档对手强化（血奴 400/7、血斗士 1750/13、血修罗 4500/21）+ 血怒，六里程碑（首胜/10/30/50/70/90 胜）奖励与成就，"
    "地狱路三段 Boss Rush + 7 分钟限时（血煞 1400/13 → 血瞳魔 3000/19 → 镇路阎将 6000/26）+ 通关奖励，唐晨专属演出。"
    "④ 战力系统方案 A：魂师面板只显示总战力（dl_combat_power），Boss 只显示单人推荐战力。"
    "⑤ FTB 任务书三轨分章「序章 / 主线·夜溟卷 / 地区」共 13 章、550 唯一 ID，神位章六线（海神+5 神位成就）。"
    "⑥ 卡顿优化（second_tick 二级节流、地狱路关卡区块临时强加载自动清理）。附《斗罗大陆_V1.3.1完整说明文档.md》（含第十五章 V1.3.2）。"
)

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.3.2-test-v40",
    "name": "渐渐的斗罗之旅V1.3.2测试版",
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
    assert bad is None
    jars = [x for x in names if x.endswith(".jar") and "douluo-ui-" in x]
    print("douluo jars:", jars)
    assert jars == ["overrides/mods/douluo-ui-1.17.1.jar"], jars
    fd = "overrides/斗罗大陆_V1.3.1完整说明文档.md"
    dbytes = (DIST / "斗罗大陆_V1.3.1完整说明文档.md").read_bytes()
    print("has full doc:", fd in names, "| matches DIST:", (fd in names) and z.read(fd) == dbytes, "| has V1.3.2 chapter:", b"V1.3.2" in dbytes)
    assert fd in names and z.read(fd) == dbytes and b"## \xe5\x8d\x81\xe4\xba\x94\xe3\x80\x81V1.3.2" in dbytes
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8")
    print("pack.mcmeta has v40:", "v40" in dp, "| V1.3.2:", "V1.3.2" in dp)
    assert "v40" in dp and "V1.3.2" in dp
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    aw = z.read(base + "shalu/arena_win_player.mcfunction").decode("utf-8")
    assert "dl_shalu_kills 15" in aw and "dl_shalu_kills 25" in aw
    assert not any("rc_boss_token" in x or "/boss/use_" in x or "/refund/bt_" in x for x in names)
    hr = z.read(base + "shalu/hellroad/entry.mcfunction").decode("utf-8")
    assert "dl_hr_need_leave" in hr and "dx=24,dy=24,dz=60" in hr
    fl = z.read(base + "shalu/hellroad/fail.mcfunction").decode("utf-8")
    assert "tag @s add dl_hr_need_leave" in fl
    assert "挑战令" not in z.read("overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/shalu/help.mcfunction").decode("utf-8")
    nch = len([x for x in names if x.startswith("overrides/config/ftbquests/quests/chapters/") and x.endswith(".snbt")])
    print("ftb chapters in pack:", nch)
    assert nch == 13, nch
    rp = "overrides/resourcepacks/Douluo_Gameplay.zip"
    with zipfile.ZipFile(io.BytesIO(z.read(rp))) as rz:
        rn = rz.namelist()
        rmeta = rz.read("pack.mcmeta").decode("utf-8")
        print("RP entries:", len(rn), "| meta V1.3.2:", "V1.3.2" in rmeta)
        assert "V1.3.2" in rmeta
        assert any("bonebox_random.json" in x for x in rn) and any("soulbone_0_5.json" in x for x in rn)
    with zipfile.ZipFile(io.BytesIO(z.read("overrides/mods/douluo-ui-1.17.1.jar"))) as jz:
        jn = jz.namelist()
        for cls in ["CombatPowerManager", "SoulBoneManager", "SoulBoneData", "DouluoUiMod"]:
            assert any(x.endswith(cls + ".class") for x in jn), cls
        print("jar classes ok; client present:", any("DouluoUiClient.class" in x for x in jn))
print("V1.3.1 mrpack kept:", (ROOT / "渐渐的斗罗之旅V1.3.1测试版.mrpack").exists(), "| V1.3.2 PCL zip exists (should be False):", (ROOT / "渐渐的斗罗之旅V1.3.2测试版_PCL.zip").exists())
