# -*- coding: utf-8 -*-
"""重新打包 V1.3.0 测试版 mrpack（mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0）：DIST 整个目录作为 overrides。"""
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.0测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")
OLD = ROOT / "渐渐的斗罗之旅V1.2.9测试版.mrpack"

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.3.0-test-v39",
    "name": "渐渐的斗罗之旅V1.3.0测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.3.0「方案 D：唐门工坊」测试版（mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0 / Minecraft 1.20.1 Fabric）：原版经验 1:1 转魂师修为 dl_exp（溢出保留）；魂兽修为 max(1,min(500,round(年份×0.01)))、Boss 修为 1000~5000、FTB 115 条经验奖励转修为（新增《第七章·唐门工坊》5 任务，全书 120 任务统一 qt_exp）；战力平衡：玩家成长下调（生命 0.6→0.22/级等，40 级约 32.8 HP）、魂环生命被动降档、魂骨与仙草下调，13 位 Boss 生命/攻击 ×1.15→×1.55（大明二明 ×3.00、技能倍率 ×1.15→×1.55/×2.00），魂兽阶位与年份倍率上调，泰坦巨猿/天青牛蟒门槛 20→80 级；douluo:boss_arena 半径 75 格、高 60 格圆形斗兽场围墙（24 壁柱 + 四向镶金拱门 + 海晶灯顶冠，32 帧分帧），唐门试炼场/药园 60 格高围墙，Boss 场地/维度内禁飞、战后恢复 40 级飞行；唐门秘境（遗址/试炼/冰火两仪眼药园，117 帧分帧构建）、唐门工坊（锻造/炼药 Lv1~10，17 配方：魂骨匣、暗器、绝学、丹药）、魂骨体系（6 部位×4 品质×9 属性、魂骨匣/碎片/旧骨迁移、B 键魂骨技）、仙草与冰火玉露丸、唐门双 Boss；附《斗罗大陆_V1.3.0完整说明文档.md》。V1.3.0 增量：金魂币改金币栏钱包 dl_gold（旧金魂币物品自动入账、152 条奖励合计 15,747 全部改入账、HUD 右上角显示余额、酒馆/工坊从金币栏扣款）；圣魂村新常驻商人万宝商会掌柜·钱通（-1827,66,539，模型 7046）与魂导器阁主·墨衡（-1817,66,545，模型 7047）；商城 UI 三页签（材料 21 种 / 魂导器 5 档 / 旧城商队兑换 20 种，选商品与数量、合计与余额不足提示、服务端校验扣款），旧 16 位村民交易界面自动跳转旧城商队兑换；E 背包左侧魂导器槽位（仅装 1 个，左键安装/打开存储、右键卸下，空间物品死亡不掉落，重启持久化）；五档空间魂导器 明月囊 +20 格 1000 / 乾坤袋 +40 格 1800 / 百宝锦囊 +60 格 2800 / 瀚海乾坤囊 +80 格 3800 / 二十四桥明月夜 +100 格 5000 金魂币（CMD 2450~2454）；服务端增量探针 probe_v1302.py 52 项 OK / FAILURES 0；增量说明见完整文档第十、十一章。2026-12-23 热修（版本号仍为 V1.3.0）：修复魂环生命被动每秒 health_boost 续时导致血条反复回血回不满（改持久最大生命修饰符，档位不变）；卡顿优化（客户端血条 4 tick 缓存、器武魂快速路径、魂兽清扫降频、数据包秒级清理/NPC ensure 降为 5 秒）。",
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
    print("has 1.17.0 jar:", any(x.endswith("mods/douluo-ui-1.17.0.jar") for x in names))
    print("has old 1.15.0 jar:", any(x.endswith("mods/douluo-ui-1.15.0.jar") for x in names))
    print("has old 1.14.0 jar:", any(x.endswith("mods/douluo-ui-1.14.0.jar") for x in names))
    print("has gameplay doc:", "overrides/斗罗大陆_V1.20玩法说明.md" in names, "| has startup txt:", "overrides/启动与联机说明.txt" in names)
    fd = "overrides/斗罗大陆_V1.3.0完整说明文档.md"
    print("has V1.3.0 full doc:", fd in names, "| matches DIST:", (fd in names) and z.read(fd) == (DIST / "斗罗大陆_V1.3.0完整说明文档.md").read_bytes())
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8") if dp_path in names else ""
    print("pack.mcmeta has v39:", "v39" in dp, "| V1.3.0:", "V1.3.0" in dp)
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    for rel in ["tangmen/spawn_trial_boss.mcfunction", "train/gain_award.mcfunction", "train/qt_exp_3000.mcfunction",
                "boss/arena_wall_start.mcfunction", "help_cheats/tangmen.mcfunction",
                "shop/ensure_merchants.mcfunction", "shop/second_tick.mcfunction", "shop/talk_mat_merchant.mcfunction",
                "shop/talk_tool_merchant.mcfunction", "shop/give_tool_1.mcfunction", "shop/give_tool_5.mcfunction",
                "help_cheats/shop.mcfunction"]:
        print("  has", rel, (base + rel) in names)
    dim = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/dimension/tangmen_realm.json"
    pt_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/ring/passive_tick.mcfunction"
    pt = z.read(pt_path).decode("utf-8") if pt_path in names else ""
    print("passive_tick has health_boost:", "health_boost" in pt and not any(l.strip().startswith("#") for l in pt.splitlines() if "health_boost" in l))
    print("has tangmen_realm dimension:", dim in names)
    adv = [x for x in names if "/advancements/gameplay/tangmen/" in x]
    print("tangmen advancements:", len(adv), [a.split("/")[-1] for a in adv])
    chs = [x for x in names if x.startswith("overrides/config/ftbquests/quests/chapters/") and x.endswith(".snbt")]
    print("FTB chapters:", len(chs), "| has tangmen:", any(x.endswith("douluo_tangmen.snbt") for x in chs))
    xp_left = 0
    for c in chs:
        xp_left += z.read(c).decode("utf-8").count('type: "xp"')
    print("xp-type rewards left in FTB:", xp_left)
    rp = "overrides/resourcepacks/Douluo_Gameplay.zip"
    if rp in names:
        with zipfile.ZipFile(io.BytesIO(z.read(rp))) as rz:
            rnames = rz.namelist()
            print("resourcepack zip entries:", len(rnames), "| new models present:",
                  all(any(k in x for x in rnames) for k in ["boss_tangmen_puppet", "soulbone_5_4", "npc_story_lou_gao", "soultool_1", "soultool_5", "npc_story_mat_merchant", "npc_story_tool_merchant"]))
    jn = "overrides/mods/douluo-ui-1.17.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            for cls in ["TangmenManager", "SoulBoneManager", "WorkshopData", "GrowthManager", "BossSkillManager", "QuestGuideHud",
                        "SoulToolData", "SoulToolManager", "CurrencyManager", "ShopData", "ShopLegacyData", "ShopManager",
                        "ShopScreen", "SoulToolScreen"]:
                print("  jar has", cls + ":", any(x.endswith(cls + ".class") for x in jnames))
            print("  jar has InventoryScreenMixin:", any("InventoryScreenMixin" in x for x in jnames))
print("old V1.2.9 exists:", OLD.exists(), OLD.stat().st_size if OLD.exists() else "")