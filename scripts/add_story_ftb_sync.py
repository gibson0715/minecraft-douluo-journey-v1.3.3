# -*- coding: utf-8 -*-
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo"
advdir = DP / "advancements" / "gameplay" / "story"
advdir.mkdir(parents=True, exist_ok=True)
for i in range(1, 16):
    (advdir / f"s{i}.json").write_text(
        '{"criteria":{"granted":{"trigger":"minecraft:impossible"}}}', encoding="utf-8")

fn = DP / "functions" / "gameplay" / "storyline"
fn.mkdir(parents=True, exist_ok=True)
(fn / "ftb_sync.mcfunction").write_text(
    "scoreboard players add @s dl_ftb_story 0\n"
    "execute if score @s dl_story matches 1.. if score @s dl_story > @s dl_ftb_story "
    "run function douluo:gameplay/storyline/ftb_grant\n", encoding="utf-8")

lines = [f"execute if score @s dl_story matches {i}.. run advancement grant @s only douluo:gameplay/story/s{i}"
         for i in range(1, 16)]
lines.append("scoreboard players operation @s dl_ftb_story = @s dl_story")
(fn / "ftb_grant.mcfunction").write_text("\n".join(lines) + "\n", encoding="utf-8")

load = DP / "functions" / "gameplay" / "load.mcfunction"
txt = load.read_text(encoding="utf-8")
if "dl_ftb_story" not in txt:
    txt += "scoreboard objectives add dl_ftb_story dummy\n"
    load.write_text(txt, encoding="utf-8")

st = DP / "functions" / "gameplay" / "global" / "second_tick.mcfunction"
txt = st.read_text(encoding="utf-8")
if "storyline/ftb_sync" not in txt:
    txt = txt.replace("function douluo:gameplay/skills/cloud_3a\n",
                      "function douluo:gameplay/skills/cloud_3a\n"
                      "execute as @a run function douluo:gameplay/storyline/ftb_sync\n", 1)
    st.write_text(txt, encoding="utf-8")
print("story advancements + ftb sync ready")