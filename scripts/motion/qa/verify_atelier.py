"""Check V1.4.2 delivery records offline. This command does not boot the game."""
import argparse
import csv
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AUTHOR = ROOT / "preview" / "作者资料"
DATA = ROOT / "docs" / "atelier" / "验收数据"
COMBAT = ROOT / "mod/src/main/resources/data/douluoui/combat.json"
WORLD = "overrides/saves/斗罗大陆/"
PACK = "f8ed0a20935cbc9ddbf7c332a033f11df60aad2db1f895059a3f27d1c3dc9833"
JAR = "445bc93c0b79dfcc126ba705faf8453b35851a3cd722cf82e99e431a90be2943"
GAMEPLAY = "9c53e4899805be225595ed15aa857a1d193fbf79918f4b1a67bb835e780271de"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def table(path, size):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    check(len(rows) == size, str(path))
    return rows


def contracts():
    book = json.loads(COMBAT.read_text("utf8"))
    weapons = {w["wid"]: w for w in book["weapons"]}
    skills = {(w["wid"], s["slot"]): s for w in weapons.values() for s in w["skills"]}
    ids = {(w, s) for w in range(1, 17) for s in range(1, 11)}
    check(skills.keys() == ids, "weapon or slot missing")
    by_name = {v["name"]: k for k, v in weapons.items()}
    for name in ("01_魂技与判定_160.csv", "02_动作与演出_160.csv"):
        seen = set()
        for row in table(AUTHOR / name, 160):
            k = by_name[row["武魂"]], int(row["编号"])
            ref = skills[k]
            check(k not in seen and row["魂技"] == ref["name"], (name, k))
            seen.add(k)
            if name.startswith("01"):
                damage = ref["damage"]
                expected = (damage["perHit"], damage["hits"], damage["intervalTicks"],
                            damage["dotPerSecond"], damage["dotSeconds"], ref["echo"],
                            ref["targetCap"], ref["secondaryPct"], ref["mp"],
                            ref["cdTicks"] / 20, ref["startupTicks"])
                fields = ("每段基础", "直接段数", "段间隔_刻", "持续每秒", "持续秒", "回响",
                          "最多目标", "次目标百分比", "魂力消耗", "冷却_秒", "前摇_刻")
                check(row["标识"] == ref["id"] and
                      tuple(float(row[c]) for c in fields) == expected, (name, k))
        check(seen == ids, name)
    basics = table(AUTHOR / "03_普攻与资源_16.csv", 16)
    check({r["武魂"] for r in basics} == by_name.keys(), "weapon coverage")
    for row in basics:
        basic = weapons[by_name[row["武魂"]]]["basic"]
        check(tuple(float(row[c]) for c in ("普攻基础", "攻击间隔_刻", "普攻距离")) ==
              (basic["base"], basic["ticks"], basic["reach"]), row["武魂"])
    bosses = {b["id"]: b for b in book["bosses"]}
    # Trial.id names the function, while CombatBook.Trial.key() reads the scene.
    bosses.update({b["scene"]["key"]: b for b in book["additional"]})
    rows = table(AUTHOR / "04_首领与试炼_35.csv", 35)
    check({r["场次标识"] for r in rows} == bosses.keys(), "battle ids")
    for row in rows:
        b = bosses[row["场次标识"]]
        hp = "生存制" if b.get("survival") else str(b["hp"])
        check((row["战斗"], int(row["参考级"]), row["参考总生命"]) ==
              (b["name"], b["refLevel"], hp), b["id"])
    print("PASS combat references, 160 skills, 16 basic attacks and 35 opponents")
    return skills


def lighting(skills):
    verdicts = Counter()
    seen = set()
    for row in table(DATA / "BSL-160.csv", 160):
        w, slot = int(row["weapon"]), int(row["slot"])
        k = (w, slot)
        tag = f"w{w:02d}-s{slot:02d}"
        check(row["id"] == tag and k not in seen and row["name"] == skills[k]["name"], tag)
        seen.add(k)
        check(row["configured_shader"] == "BSL_v10.1.9.zip" and
              row["iris"] == row["modeled"] == row["surface_any"] == "true", tag)
        check(row["world_sky"] == row["world_block"] == "0" and row["night_vision"] == "false", tag)
        check(int(row["pre_tick"]) < int(row["exposure_tick"]) < int(row["post_tick"]), tag)
        limit = float(row["threshold"])
        check(abs(limit - max(2.5, float(row["noise90"]) + 1.5, float(row["control"]) + 2)) <= .002, tag)
        def lit(name):
            return min(float(row[name + edge]) for edge in ("_left", "_right")) >= limit
        outcome = ("REVIEW_DIM", "FLOOR_ONLY", "WALL_ONLY", "BOTH")[lit("floor") + 2 * lit("wall")]
        check(row["result"] == outcome and float(row["noise90"]) <= 5, tag)
        verdicts[outcome] += 1
    check(seen == skills.keys(), "lighting coverage")
    expected = {"BOTH": 147, "FLOOR_ONLY": 9, "WALL_ONLY": 1, "REVIEW_DIM": 3}
    check(verdicts == expected, ("Atelier.1 lighting distribution changed", dict(verdicts)))
    print("PASS saved screen samples", dict(verdicts))


def environment():
    sites = table(DATA / "地图-45.csv", 45)
    check(len({r["id"] for r in sites}) == len(sites), "site identity")
    check([sum(int(r[k]) for r in sites) for k in ("edits", "goals", "room_bays")] ==
          [603224, 168, 233], "map totals")
    for row in sites:
        for key in ("unreached", "unreached_bays", "lost_guards", "loose",
                    "unattached", "unsupported_fixtures"):
            check(row[key] == "0", (row["id"], key))
    regions = table(DATA / "区域-46.csv", 46)
    check(len({r["path"] for r in regions}) == len(regions) and
          sum(int(r["chunks"]) for r in regions) == 1697, "region totals")
    checks = table(DATA / "单机检查.csv", 63)
    expected = {(s, i + 1) for s, size in (("SCAR", 54), ("DARK", 9)) for i in range(size)}
    check({(r["suite"], int(r["case"])) for r in checks if r["result"] == "PASS"} ==
          expected, "recorded gameplay results")
    print("PASS 45 sites, 46 region records and 63 recorded in-game checks")
    return regions


def digest(stream):
    h = hashlib.sha256()
    for part in iter(lambda: stream.read(256 * 1024), b""):
        h.update(part)
    return h.hexdigest()


def package(path, regions):
    with path.open("rb") as file:
        check(digest(file) == PACK, "This is not V1.4.2")
    with zipfile.ZipFile(path) as z:
        jar = "overrides/mods/douluo-ui-1.18.0-motion.141.atelier.jar"
        gameplay = "overrides/resourcepacks/Douluo_Gameplay.zip"
        for name, sha in [(jar, JAR), (gameplay, GAMEPLAY)] + [(WORLD + x["path"], x["sha256"]) for x in regions]:
            with z.open(name) as stream:
                check(digest(stream) == sha, name)
    print("PASS release SHA-256, embedded jar and 46 packaged region digests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, help="Official Atelier.1 mrpack")
    args = parser.parse_args()
    lighting(contracts())
    regions = environment()
    if args.pack:
        package(args.pack, regions)
