# -*- coding: utf-8 -*-
"""v20 修复（根因）：1.20.1 的 custom_model_data 覆盖是“阈值(>=)+列表靠后者优先”的匹配，
不是等值匹配。此前 amethyst_shard.json 的 overrides 顺序错乱（4005 夹在中间、4016/4188 追加在队尾），
导致所有 CMD >= 队尾值（4188）的特效 / NPC / 魂兽 / Boss 特效全部被解析成 boss_bi_dong（紫金教皇）。
修复：把 overrides 按 custom_model_data 升序排列（严格递增 => 每个条目对自身 CMD 精确命中），
重建 zip 并同步到正式实例 / 导出目录 / 测试服，然后用 1.20.1 原版解析算法逐条验证。
"""
import json
import re
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
RP = GAMEPLAY / "resourcepack" / "Douluo_Gameplay"
RP_ZIP = GAMEPLAY / "dist" / "Douluo_Gameplay.zip"
AMI = RP / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
JAVA_SRC = ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui"
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
SRV = GAMEPLAY / "server_test"
BACKUP = GAMEPLAY / "backup" / ("pre_v20_" + time.strftime("%Y%m%d_%H%M%S"))
BACKUP.mkdir(parents=True, exist_ok=True)
backup_files = []


def bkp(p: Path, label: str):
    if p.exists():
        shutil.copy2(p, BACKUP / label)
        backup_files.append(label)


# ---------- 0. 备份 ----------
bkp(AMI, "dev_amethyst_shard.json")
bkp(RP_ZIP, "old_Douluo_Gameplay.zip")
bkp(PROFILE / "resourcepacks" / "Douluo_Gameplay.zip", "profile_Douluo_Gameplay.zip")
bkp(DIST / "resourcepacks" / "Douluo_Gameplay.zip", "dist_Douluo_Gameplay.zip")
bkp(SRV / "Douluo_Gameplay.zip", "server_test_Douluo_Gameplay.zip")

# ---------- 1. 排序 ----------
data = json.loads(AMI.read_text(encoding="utf-8"))
ov = data["overrides"]
before = [o["predicate"]["custom_model_data"] for o in ov]
seen = {}
for o in ov:
    k = o["predicate"]["custom_model_data"]
    assert k not in seen, f"duplicate cmd {k}"
    seen[k] = o["model"]
ov_sorted = sorted(ov, key=lambda o: o["predicate"]["custom_model_data"])
data["overrides"] = ov_sorted
AMI.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
after = [o["predicate"]["custom_model_data"] for o in ov_sorted]
print("sorted:", after == sorted(after), "strict:", len(set(after)) == len(after), "n =", len(after))
print("was sorted before:", before == sorted(before))


def resolve(overrides, cmd):
    """1.20.1 原版 ItemOverrides.resolve：baked 数组是 JSON 列表的逆序，第一条 predicate 通过(value >= threshold)者胜出；
    等价于：JSON 列表中【最后一个】custom_model_data <= cmd 的条目。"""
    best = None
    for o in overrides:
        if o["predicate"]["custom_model_data"] <= cmd:
            best = o
    return best["model"] if best else None


# ---------- 2. 重建 zip ----------
tmp_zip = RP_ZIP.with_suffix(".zip.tmp")
n = 0
with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(RP.iterdir()):
        if p.is_file() and p.name != "desktop.ini":
            z.write(p, p.name)
            n += 1
    base = RP / "assets"
    for p in sorted(base.rglob("*")):
        if p.is_file() and p.name != "desktop.ini" and not p.name.startswith("."):
            z.write(p, f"assets/{p.relative_to(base).as_posix()}")
            n += 1
tmp_zip.replace(RP_ZIP)
print("zip built", RP_ZIP.stat().st_size, "bytes,", n, "files")

# ---------- 3. 同步 ----------
for dst in (PROFILE / "resourcepacks" / "Douluo_Gameplay.zip",
            DIST / "resourcepacks" / "Douluo_Gameplay.zip",
            SRV / "Douluo_Gameplay.zip"):
    if dst.parent.exists():
        shutil.copy2(RP_ZIP, dst)
        print("synced ->", dst)

# ---------- 4. 校验（用 zip 里的那份） ----------
z = zipfile.ZipFile(PROFILE / "resourcepacks" / "Douluo_Gameplay.zip")
zz = json.loads(z.read("assets/minecraft/models/item/amethyst_shard.json").decode("utf-8"))
ovs = zz["overrides"]
vals = [o["predicate"]["custom_model_data"] for o in ovs]
assert vals == sorted(vals) and len(set(vals)) == len(vals), "installed zip override list not strictly ascending"
table = {o["predicate"]["custom_model_data"]: o["model"] for o in ovs}

used = set()
for f in DP_GEN.rglob("*.mcfunction"):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r"CustomModelData:(\d+)", t):
        used.add(int(m.group(1)))
for f in JAVA_SRC.glob("*.java"):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r"CustomModelData\",\s*(\d+)|putInt\(\"CustomModelData\",\s*(\d+)\)|spawnRawFx\(w,\s*(\d+)", t):
        for g in m.groups():
            if g:
                used.add(int(g))
# Java fxCmd / 魔改编号自动枚举
for wid in range(1, 17):
    used.add(1000 + wid)
    for kind in range(1, 8):
        used.add(5100 + wid * 10 + kind)
    used.add(5300 + wid)
for base in (5600, 5610, 5620, 5630, 5640, 5650, 5660, 5670, 5680, 5690, 5700, 5710, 5720):
    for k in range(9):
        used.add(base + k)
used |= {5750, 5751, 4188}
used = sorted(c for c in used if c >= 1000)

bad = []
missing = []
for c in used:
    r = resolve(ovs, c)
    exp = table.get(c)
    if exp is None:
        missing.append((c, r))
    elif r != exp:
        bad.append((c, exp, r))
print("used CMDs checked:", len(used), "| mismatches:", len(bad), "| not-in-table:", len(missing))
for b in bad[:20]:
    print("  MISMATCH cmd", b[0], "expect", b[1], "got", b[2])
for m in missing[:20]:
    print("  NOT-IN-TABLE cmd", m[0], "-> resolves to", m[1])

# 关键条目点检
for c in (1006, 4188, 5163, 5165, 5306, 5600, 5728, 5750, 5751, 6000, 6100, 7001, 7026):
    print(f"  cmd {c} -> {resolve(ovs, c)}")
print("BACKUP", BACKUP)