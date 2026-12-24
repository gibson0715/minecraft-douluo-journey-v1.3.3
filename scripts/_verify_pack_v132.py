# -*- coding: utf-8 -*-
import io, json, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
OUT = ROOT / "渐渐的斗罗之旅V1.3.2测试版.mrpack"
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    aw = z.read(base + "shalu/arena_win_player.mcfunction").decode("utf-8")
    assert "dl_shalu_kills 15" in aw and "dl_shalu_kills 25" in aw
    assert not any("rc_boss_token" in x or "/boss/use_" in x or "/refund/bt_" in x for x in names)
    hr = z.read(base + "shalu/hellroad/entry.mcfunction").decode("utf-8")
    assert "dl_hr_need_leave" in hr and "dx=24,dy=24,dz=60" in hr
    fl = z.read(base + "shalu/hellroad/fail.mcfunction").decode("utf-8")
    assert "tag @s add dl_hr_need_leave" in fl
    hlp = z.read("overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/shalu/help.mcfunction").decode("utf-8")
    assert "挑战令" not in hlp
    nch = len([x for x in names if x.startswith("overrides/config/ftbquests/quests/chapters/") and x.endswith(".snbt")])
    print("ftb chapters in pack:", nch); assert nch == 13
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
    # 抽查数据包与 DIST 中同步副本一致
    import hashlib
    d1 = hashlib.sha256(z.read(base + "shalu/hellroad/entry.mcfunction")).hexdigest()
    d2 = hashlib.sha256((DIST / "saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/shalu/hellroad/entry.mcfunction").read_bytes()).hexdigest()
    print("entry hash matches DIST:", d1 == d2); assert d1 == d2
print("V1.3.1 mrpack kept:", (ROOT / "渐渐的斗罗之旅V1.3.1测试版.mrpack").exists(), "| V1.3.2 PCL zip exists:", (ROOT / "渐渐的斗罗之旅V1.3.2测试版_PCL.zip").exists())
print("VERIFY OK")
