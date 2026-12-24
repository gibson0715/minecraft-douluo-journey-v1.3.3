# -*- coding: utf-8 -*-
"""生成 FTB Quests 任务书 SNBT 文件（config/ftbquests/quests）。"""
import shutil
from pathlib import Path

from dl_quests import CHAPTERS

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "ftbquests" / "quests"

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "chapters").mkdir(parents=True)
(OUT / "reward_tables").mkdir(parents=True)


def s(text):
    text = str(text).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return '"' + text + '"'


def hexid(n):
    return f"{n:016X}"


# ---- 分配 ID ----
chapter_ids = {}
qids = {}
next_obj = 0x5000000000000000


def alloc():
    global next_obj
    next_obj += 1
    return next_obj


for ci, ch in enumerate(CHAPTERS):
    chapter_ids[ch["id"]] = 0x1000000000000000 + ci + 1
    for qi, qu in enumerate(ch["quests"]):
        qid_key = ch["id"] + ":" + qu["qid"]
        if qu["qid"] in qids:
            raise SystemExit("duplicate quest qid: " + qu["qid"])
        qids[qu["qid"]] = 0x2000000000000000 + ci * 0x10000 + qi + 1

# 检查所有依赖存在
for ch in CHAPTERS:
    for qu in ch["quests"]:
        for d in qu["dep"]:
            if d not in qids:
                raise SystemExit(f"missing dependency {d!r} in quest {qu['qid']!r}")


def write_data():
    lines = [
        "{",
        "\tversion: 13",
        "\tdefault_reward_team: false",
        "\tdefault_consume_items: false",
        '\tdefault_autoclaim_rewards: "disabled"',
        '\tdefault_quest_shape: "circle"',
        "\tdefault_quest_disable_jei: false",
        "\temergency_items_cooldown: 0",
        "\tdrop_loot_crates: false",
        "\tdisable_gui: false",
        "\tgrid_scale: 0.55d",
        "\tpause_game: false",
        '\tlock_message: ""',
        '\tprogression_mode: "flexible"',
        "\tdetection_delay: 20",
        "\tdrop_book_on_death: false",
        "\tshow_lock_icons: true",
        "\thide_excluded_quests: false",
        '\ttitle: "斗罗大陆 · 魂师之路"',
        '\ticon: "minecraft:written_book"',
        "}",
    ]
    (OUT / "data.snbt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "chapter_groups.snbt").write_text("{\n\tchapter_groups: []\n}\n", encoding="utf-8")


def task_snbt(task):
    parts = [f'id: "{hexid(alloc())}"', f'type: "{task["type"]}"']
    t = task["type"]
    if t == "advancement":
        parts.append(f'advancement: {s(task["advancement"])}')
        parts.append('criterion: ""')
    elif t == "biome":
        parts.append(f'biome: {s(task["biome"])}')
    elif t == "location":
        parts.append(f'dimension: {s(task.get("dimension", "minecraft:overworld"))}')
        parts.append(f'ignore_dimension: {"true" if task.get("ignore_dimension") else "false"}')
        pos = task["position"]
        size = task["size"]
        parts.append("position: [I; " + ", ".join(str(v) for v in pos) + "]")
        parts.append("size: [I; " + ", ".join(str(v) for v in size) + "]")
    elif t == "kill":
        parts.append(f'entity: {s(task["entity"])}')
        parts.append(f'value: {int(task.get("value", 1))}L')
    elif t == "checkmark":
        pass
    else:
        raise ValueError("unsupported task type: " + t)
    return "{ " + ", ".join(parts) + " }"


def reward_snbt(qu):
    rewards = []
    if qu["reward_items"]:
        rewards.append("{ " + ", ".join([
            f'id: "{hexid(alloc())}"',
            'type: "command"',
            f'command: {s("/function douluo:gameplay/rewards/" + qu["qid"])}',
            "elevate_perms: true",
            "silent: true",
            'auto: "disabled"',
        ]) + " }")
    if qu["xp"] > 0:
        rewards.append("{ " + ", ".join([
            f'id: "{hexid(alloc())}"',
            'type: "xp"',
            f'xp: {int(qu["xp"])}',
            'auto: "disabled"',
        ]) + " }")
    return rewards


def quest_snbt(qu):
    parts = [
        f'id: "{hexid(qids[qu["qid"]])}"',
        f'title: {s(qu["title"])}',
        f'icon: {s(qu["icon"])}',
        f'x: {float(qu["x"]):.1f}d',
        f'y: {float(qu["y"]):.1f}d',
        f'shape: {s(qu["shape"])}',
        f'size: {float(qu["size"]):.1f}d',
    ]
    if qu["optional"]:
        parts.append("optional: true")
    if qu["dep"]:
        parts.append("dependencies: [" + ", ".join('"' + hexid(qids[d]) + '"' for d in qu["dep"]) + "]")
    parts.append("description: [" + ", ".join(s(line) for line in qu["desc"]) + "]")
    parts.append("tasks: [" + task_snbt(qu["task"]) + "]")
    rw = reward_snbt(qu)
    if rw:
        parts.append("rewards: [" + ", ".join(rw) + "]")
    return "{\n" + "".join(f"\t\t\t{p},\n" for p in parts) + "\t\t}"


def write_chapter(ci, ch):
    filename = "douluo_" + ch["id"]
    qstr = ",\n".join("\t\t\t" + quest_snbt(qu) for qu in ch["quests"])
    text = (
        "{\n"
        f'\tid: "{hexid(chapter_ids[ch["id"]])}",\n'
        '\tgroup: "",\n'
        f"\torder_index: {ci},\n"
        f'\tfilename: "{filename}",\n'
        f'\ttitle: {s(ch["title"])},\n'
        f'\ticon: {s(ch["icon"])},\n'
        f"\tquests: [\n{qstr}\n\t],\n"
        "\tquest_links: []\n"
        "}\n"
    )
    (OUT / "chapters" / (filename + ".snbt")).write_text(text, encoding="utf-8")


write_data()
for ci, ch in enumerate(CHAPTERS):
    write_chapter(ci, ch)

nq = sum(len(c["quests"]) for c in CHAPTERS)
print(f"questbook generated: {len(CHAPTERS)} chapters, {nq} quests at {OUT}")