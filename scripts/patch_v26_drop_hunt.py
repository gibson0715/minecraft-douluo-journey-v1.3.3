# -*- coding: utf-8 -*-
"""v26：全量删除「猎魂令 / 猎魂令召唤」设定（用户要求：删去猎魂令这个设定，感觉没什么用）。

处理内容：
  1) awaken/grant_*.mcfunction：删掉发放猎魂令的 give 行；文案去掉「猎魂令×1」
  2) rewards/*.mcfunction：删掉发放猎魂令的 give 行
  3) setup/world_npcs.mcfunction：从各 NPC 的 Offers.Recipes 中移除出售 猎魂令(2212) 的配方
  4) items/right_click.mcfunction：删掉 2212 → rc_hunt 的分支
  5) items/rc_hunt.mcfunction、items/refund/common_hunt_token.mcfunction、hunt/ 整个目录：删除
  6) load.mcfunction / player/tick.mcfunction / player/first_join.mcfunction：删掉 dl_cd_hunt 计分项
  7) help / help_cheats / story / shalu 文档文案：删掉猎魂令描述；顺带更新修炼 ×3 的文案
  8) 资源包：snowball 覆盖项里的 2212 → hunt_token 模型删除
  9) CultivatorScreen.java：猎魂令相关引导文案改写
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo"
G = DP / "functions" / "gameplay"
RP = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
JAVA_SCREEN = ROOT / "work_uimod" / "src" / "client" / "java" / "com" / "douluo" / "ui" / "client" / "CultivatorScreen.java"

TOKEN_RE = re.compile(r"CustomModelData:2212|猎魂令")


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, s):
    p.write_text(s, encoding="utf-8", newline="\n")


def drop_lines(p, patterns):
    """删除包含任一 pattern 的整行，返回删除行数。"""
    lines = read(p).splitlines()
    kept = [l for l in lines if not any(pat in l for pat in patterns)]
    n = len(lines) - len(kept)
    if n:
        write(p, "\n".join(kept) + "\n")
    return n


report = []

# ---------- 1) awaken/grant_*.mcfunction ----------
for p in sorted((G / "awaken").glob("grant_*.mcfunction")):
    s = read(p)
    lines = [l for l in s.splitlines() if "CustomModelData:2212" not in l]
    s2 = "\n".join(lines) + "\n"
    s2 = s2.replace("已发放：魂师徽章、魂力药剂×2、猎魂令×1。", "已发放：魂师徽章、魂力药剂×2。")
    if s2 != s:
        write(p, s2)
        report.append(f"[awaken] {p.name}: 删除猎魂令发放行/文案")

# ---------- 2) rewards ----------
for p in sorted((G / "rewards").glob("*.mcfunction")):
    n = drop_lines(p, ["CustomModelData:2212", "猎魂令"])
    if n:
        report.append(f"[rewards] {p.name}: 删 {n} 行")

# ---------- 3) setup/world_npcs.mcfunction：移除卖猎魂令的配方 ----------
p = G / "setup" / "world_npcs.mcfunction"
s = read(p)
removed = 0


def strip_token_recipes(text):
    global removed
    out = []
    i = 0
    while True:
        j = text.find("{buy:", i)
        if j < 0:
            out.append(text[i:])
            break
        # 配对大括号
        depth = 0
        k = j
        while k < len(text):
            c = text[k]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    k += 1
                    break
            k += 1
        block = text[j:k]
        if "CustomModelData:2212" in block:
            removed += 1
            # 连同前面的 ',' 一起删
            seg = text[i:j]
            if seg.rstrip().endswith(","):
                seg = seg[: seg.rstrip().rfind(",")] + seg[len(seg.rstrip()):]
            out.append(seg)
            i = k
        else:
            out.append(text[i:k])
            i = k
    return "".join(out)


s2 = strip_token_recipes(s)
if removed:
    write(p, s2)
    # 校验：每一行仍以 "run summon minecraft:villager" 开头且 Offers JSON 配方数是 2 的倍数字符串，简单检查花括号平衡
    for ln in s2.splitlines():
        if "Offers:{Recipes:[" in ln:
            assert ln.count("{") == ln.count("}"), "brace mismatch: " + ln[:80]
            assert ln.count("[") == ln.count("]"), "bracket mismatch: " + ln[:80]
    report.append(f"[world_npcs] 移除 {removed} 条猎魂令商店配方")

# ---------- 4) items/right_click.mcfunction ----------
n = drop_lines(G / "items" / "right_click.mcfunction", ["2212", "rc_hunt"])
if n:
    report.append(f"[items/right_click] 删 {n} 行")

# ---------- 5) 删除文件 / 目录 ----------
for rel in ["items/rc_hunt.mcfunction", "items/refund/common_hunt_token.mcfunction"]:
    p = G / rel
    if p.exists():
        p.unlink()
        report.append(f"[del] {rel}")
p = G / "hunt"
if p.exists():
    shutil.rmtree(p)
    report.append("[del] hunt/ 整个目录（use_token/locate/do/tier1..5）")

# ---------- 6) dl_cd_hunt 计分项 ----------
for rel, pats in [
    ("load.mcfunction", ["dl_cd_hunt"]),
    ("player/tick.mcfunction", ["dl_cd_hunt"]),
    ("player/first_join.mcfunction", ["dl_cd_hunt"]),
]:
    n = drop_lines(G / rel, pats)
    if n:
        report.append(f"[{rel}] 删 {n} 行 dl_cd_hunt")

# ---------- 7) 文案 ----------
def sub(p, pairs, must=False):
    s = read(p)
    s2 = s
    for a, b in pairs:
        if a not in s2 and must:
            report.append(f"[WARN] {p.name}: 未找到片段 {a[:30]}")
        s2 = s2.replace(a, b)
    if s2 != s:
        write(p, s2)
        report.append(f"[text] {p.name} 更新")


sub(G / "help_cheats" / "items.mcfunction", [], must=False)
lines = [l for l in read(G / "help_cheats" / "items.mcfunction").splitlines() if "common_hunt_token" not in l]
write(G / "help_cheats" / "items.mcfunction", "\n".join(lines) + "\n")
report.append("[help_cheats/items] 删除猎魂令条目")

sub(G / "help_cheats" / "basic.mcfunction", [
    ("并发放 魂师徽章×1、魂力药剂×2、猎魂令×1；", "并发放 魂师徽章×1、魂力药剂×2；"),
], must=False)
drop_lines(G / "help_cheats" / "level.mcfunction", ["dl_cd_hunt"])
report.append("[help_cheats/level] 删除 dl_cd_hunt 条目")

sub(G / "help.mcfunction", [
    ("；也可在指定地点用猎魂令召唤或与剧情 NPC 对话。击杀魂兽掉落魂环。",
     "；魂兽大多为中立生物（仅人面魔蛛、冰原冰蝎、暗金恐爪熊、地穴蛛皇、噬魂妖花 5 种天生敌对），被打后才会反击。击杀魂兽可获得经验、魂环与替代原版生物的掉落物。"),
    ("猎魂令可额外召唤魂兽，击杀掉落魂环。", "主世界已不再生成原版生物，原版掉落物改由击杀魂兽获得，击杀魂兽也会获得经验。"),
    ("普通每次 +1 修为（冷却 4 秒），习得玄天功后每次 +5 修为（冷却 2 秒）。",
     "普通每次 +3 修为（冷却 4 秒），习得玄天功后每次 +15 修为（冷却 2 秒）。"),
    ("玄天功：每次修炼修为 +5、冷却 2 秒。", "玄天功：每次修炼修为 +15、冷却 2 秒。"),
])

sub(DP / "functions" / "shalu" / "help.mcfunction", [
    ("购买疗伤药、解毒药、猎魂令、魂骨碎片", "购买疗伤药、解毒药与魂骨碎片"),
])
sub(G / "story" / "talk_shalu_guide.mcfunction", [
    ("购买疗伤药、解毒剂与猎魂令；", "购买疗伤药与解毒剂；"),
])
sub(G / "story" / "talk_shalu_broker.mcfunction", [
    ("交易疗伤药、解毒药、猎魂令与魂骨碎片", "交易疗伤药、解毒药与魂骨碎片"),
])

# ---------- 8) 资源包 ----------
sp = RP / "assets" / "minecraft" / "models" / "item" / "snowball.json"
data = json.loads(read(sp))
ovs = [o for o in data["overrides"] if o["predicate"].get("custom_model_data") != 2212]
if len(ovs) != len(data["overrides"]):
    data["overrides"] = ovs
    write(sp, json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    report.append("[rp] snowball.json 移除 2212 → hunt_token")
ht = RP / "assets" / "douluo" / "models" / "item" / "hunt_token.json"
if ht.exists():
    ht.unlink()
    report.append("[rp] 删除 hunt_token.json 模型")

# ---------- 9) CultivatorScreen.java ----------
js = read(JAVA_SCREEN)
js2 = js.replace(
    "觉醒后在弹出的界面中点击方向选项，即可获得猎魂令；按 G 一键召唤/收回武魂并开启魂环。",
    "觉醒后在弹出的界面中点击方向选项即可完成觉醒；按 G 一键召唤/收回武魂并开启魂环。",
).replace(
    "① 任务书领「猎魂令」→ ② 星斗/猎魂/落日森林、极北之地或主世界野外击败魂兽 → ③ 拾取魂环 → ④ 右键吸收",
    "① 前往森林/野外寻找魂兽 → ② 击败魂兽拾取魂环 → ③ 右键吸收魂环 → ④ 继续修炼突破等级上限",
).replace(
    "觉醒礼包会直接赠送 1 枚猎魂令，用于召唤第一只魂兽。",
    "森林中魂兽极多（部分种类天生敌对），击败即可获得魂环与经验。",
)
if js2 != js:
    write(JAVA_SCREEN, js2)
    report.append("[java] CultivatorScreen.java 文案更新")

# ---------- 全量残留检查 ----------
leftover = []
for base in [DP, ROOT / "work_uimod" / "src"]:
    for f in base.rglob("*"):
        if f.is_file() and f.suffix in (".mcfunction", ".json", ".java"):
            try:
                t = read(f)
            except Exception:
                continue
            if "猎魂令" in t or "CustomModelData:2212" in t or "22,212" in t:
                leftover.append(f"{f}: 猎魂令")
            if f.suffix == ".mcfunction" and ("dl_cd_hunt" in t or "gameplay/hunt/" in t or "common_hunt_token" in t):
                leftover.append(f"{f}: 残留引用")

print("\n".join(report))
print("-------- leftover --------")
print("\n".join(leftover) if leftover else "(none)")