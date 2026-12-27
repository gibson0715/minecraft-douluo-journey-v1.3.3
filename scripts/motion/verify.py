"""Read-only preview checks, Python 3.10+ with no game instance or external modules."""
import argparse
import collections
import gzip
import hashlib
import json
import re
import zipfile
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def exact(items, size, label):
    result = list(items)
    require(len(result) == size, f"{label}: {len(result)} != {size}")
    return result


def doc(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def names(path):
    text = path.read_text(encoding="utf8").split("STAT_NAMES = {", 1)[1].split("};", 1)[0]
    return re.findall(r'"(dl_\w+)"', text)


def check(root, jar=None):
    mod = root / "mod"
    res = mod / "src/main/resources"
    client = mod / "src/client/resources"
    data = res / "data/douluoui"
    a = res / "assets/douluoui"
    dp = root / "datapack/douluo_gameplay/data/douluo/functions/gameplay"
    balance = doc(data / "combat.json")
    version = re.search(r"(?m)^mod_version=(.+)$", (mod / "gradle.properties").read_text(encoding="utf8"))[1].strip()
    print(f"Checking douluoui {version}")
    for folder in (res, client):
        for p in folder.rglob("*.json"):
            doc(p)
    stats = names(mod / "src/main/java/com/douluo/ui/DouluoUiMod.java")
    require(stats == names(mod / "src/client/java/com/douluo/ui/client/ScoreUtil.java"), "stat order")
    require(stats[-2:] == ["dl_god_skill", "dl_combat"] and "dl_ring7" in stats and len(set(stats)) == len(stats), "missing unlock flags")
    skills, paths = set(), set()
    for i, weapon in enumerate(exact(balance["weapons"], 16, "weapons"), 1):
        require(weapon["wid"] == i, f"weapon index {i}")
        for pattern, head in (("player/%02d.dlp", b"DLP1"), ("forms/%02d.sdp", b"SDP1")):
            f = a / (pattern % i)
            require(f.read_bytes()[:5] == head + bytes([i]), f)
        for slot, skill in enumerate(exact(weapon["skills"], 10, weapon["name"]), 1):
            key = f"w{i}_s{slot}"
            require(skill["slot"] == slot and skill["id"] == key, key)
            require(min(skill["mp"], skill["cdTicks"], skill["startupTicks"]) >= 0, key)
            script = (dp / f"skills/{key}.mcfunction").read_text(encoding="utf8")
            matches = re.findall(r"\brun douluo_scene (\d+) (\d+)\s*$", script, re.M)
            require(matches == [(str(i), str(slot))], key)
            require(not re.search(r"\b(?:damage|summon)\b", script), f"duplicate strike path {key}")
            path = (a / f"motion/{key}.dlm").read_bytes()
            require(path[:6] == b"DLM3" + bytes([i, slot]), f"path id {key}")
            require(path[6] == skill["startupTicks"], f"path timing {key} {path[6]} != {skill['startupTicks']}")
            require((a / f"fx/skill/{i:02d}_{slot:02d}.fx").is_file(), f"Photon {key}")
            skills.add(key)
            paths.add(hashlib.sha256(path[8:]).digest())
    exact(skills, 160, "unique cast ids")
    exact(paths, 160, "unique emitter trajectories")
    exact((a / "motion").glob("*.dlm"), 160, "paths")
    for f in exact((a / "rigs").glob("*.dla"), 39, "animated rigs"):
        require(f.read_bytes()[:4] == b"DLA1", f)
        require(f.with_suffix(".dlrig").read_bytes()[:4] == b"DLR2", f.stem)
    players = res / "assets/dl_motion/player_animation"
    for f in exact(players.glob("basic_*.json"), 288, "body clips"):
        clip = doc(f)
        require(clip["name"] == f.stem and len(clip["emote"]["moves"]) >= 2, f)
    print("PASS stat order, 16 spirits, 160 routes and paths, 288 action clips, 39 animated rigs")
    totals = collections.Counter()
    for f in (a / "fx").rglob("*.fx"):
        payload = gzip.decompress(f.read_bytes())
        require(payload[:1] == b"\x0a", f"invalid project {f}")
        totals[f.parent.name] += 1
    require(totals == dict(skill=160, basic=64, boss=206, bone=6, status=20), str(totals))
    print("PASS 456 Photon projects", dict(totals))
    for p in exact((data / "arenas").glob("site*.dlb"), 13, "arenas"):
        require(gzip.decompress(p.read_bytes()).startswith(b"DLB1"), p)

    def bossfile(key):
        return (dp / f"boss/{key}.mcfunction").read_text(encoding="utf8")

    ids = set()
    years = dict(titan_ape=100000, azure_bull_python=100000, ice_scorpion=399900, deep_sea_whale=1000000)
    require("sort=nearest,limit=7" in bossfile("arena_party"), "team cap")
    for enemy in balance["bosses"]:
        k = enemy["id"]
        if enemy["gate"] is None:
            continue
        lock = bossfile("arena_try_" + k)
        enter = bossfile("arena_enter_" + k)
        leave = bossfile("arena_leave_" + k)
        settle = bossfile("victory_" + k)
        require(f"dl_power matches {enemy['gate']}.." in lock and enemy["gate"] == enemy["refLevel"], f"level {k}")
        n = int(re.search(r"set #arena dl_arena_boss (\d+)", enter)[1])
        ids.add(n)
        require(f"tp @s {8200+512*(n-1)}.5 26 8192.5" in enter, f"battlefield {k}")
        dim = "douluo:slaughter_city" if k == "tang_chen" else "minecraft:overworld"
        require(f"execute in {dim} as @a[tag=dl_in_arena] run tp" in leave and "remove dl_in_arena" in leave, f"return {k}")
        require("boss/arena_party" in enter and "dl_arena_round" in settle, f"missing roster filter {k}")
        require(settle.index("boss/arena_leave_") < settle.index("as @a[tag=dl_arena_prize]"), f"premature grant {k}")
        if k in years:
            item = bossfile("relic_" + k)
            require(item.count("give @s ") == 1 and f"dl_year:{years[k]}," in item, f"ring {k}")
            require("relic_" + k in leave and "relic_" + k in bossfile("relic_restore"), f"missing recovery {k}")
    require(ids == set(range(1, 14)), ids)
    medals = exact((data / "loot_tables/mementos").glob("*.json"), 35, "medals")
    exact((data / "advancements/journal").glob("*.json"), 55, "advancements")
    for f in medals:
        k = f.stem
        badge = doc(data / f"advancements/journal/{k}.json")
        require(badge["rewards"]["loot"] == [f"douluoui:mementos/{k}"], f"link {k}")
        require(doc(f)["pools"][0]["entries"][0]["name"] == f"douluoui:memento_{k}", f"trophy {k}")
        require((a / f"models/item/memento_{k}.json").is_file(), f"model {k}")
    print("PASS 13 gates/returns, party filters, four beast years, 55 advancements, 35 trophies")
    for folder in (root / "datapack").glob("*"):
        if (folder / "pack.mcmeta").exists():
            doc(folder / "pack.mcmeta")
    files = [(p, p.relative_to(f).as_posix()) for f in (res, client) for p in sorted(f.rglob("*")) if p.is_file()]
    with zipfile.ZipFile(root / "resourcepacks/Douluo_Motion.zip") as z:
        motions = {p: z.read(p) for p in z.namelist() if re.fullmatch(r"assets/dl_motion/player_animation/dl_\d\d_\d\d\.json", p)}
        exact(motions, 160, "embedded skills")
        for k, body in motions.items():
            require(json.loads(body)["emote"]["moves"], k)
    if not jar:
        print("Source only. Pass --jar to check the built artifact.")
        return
    with zipfile.ZipFile(jar) as z:
        entries = set(z.namelist())
        require(len(entries) == len(z.infolist()) and z.testzip() is None, "duplicated or corrupt entries")
        require(not any("stage/mix/" in n or n.endswith(("/Studio.class", "/BeastTest.class", "/BookTest.class",
                    "qa.json", ".log", ".mca")) for n in entries), "unexpected test files")
        meta = json.loads(z.read("fabric.mod.json"))
        require(meta["id"] == "douluoui" and meta["version"] == version, "jar version")
        for key in ("main", "client"):
            for name in meta["entrypoints"][key]:
                require(name.replace(".", "/") + ".class" in entries, name)
        for descriptor in meta["mixins"]:
            config = json.loads(z.read(descriptor))
            require(json.loads(z.read(config["refmap"]))["mappings"], descriptor)
            for key in ("mixins", "client"):
                for name in config.get(key, []):
                    require(config["package"].replace(".", "/") + "/" + name + ".class" in entries, name)
        for p, k in files:
            if k == "fabric.mod.json":
                continue
            body, packed = p.read_bytes(), z.read(k)
            if p.suffix in (".json", ".mcmeta", ".vsh", ".fsh", ".glsl", ".txt"):
                body = body.replace(b"\r\n", b"\n")
                packed = packed.replace(b"\r\n", b"\n")
            require(body == packed, f"out-of-sync resource {k}")
        for k, v in motions.items():
            require(z.read(k) == v, k)
    print("PASS jar, resources, embedded motions, entrypoints, mixins and refmaps")
    print("SHA256", hashlib.sha256(jar.read_bytes()).hexdigest(), jar.name)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args.add_argument("--jar", type=Path)
    ns = args.parse_args()
    check(ns.root, ns.jar)
