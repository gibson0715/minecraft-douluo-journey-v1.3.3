# -*- coding: utf-8 -*-
"""从数据包 160 个魂技函数中解析真实数值（伤害/攻击距离/自身与友方加成/敌方效果/属性等），
生成魂师面板（C 界面）每个魂技下方的效果标注，并输出 Java 数据类 SkillEffectInfo.java。

解析来源：work_gameplay/datapack/douluo_gameplay/.../gameplay/skills/w{1..16}_s{1..10}.mcfunction
"""
import io
import json
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = Path(r"D:\Users\32088\桌面\mc")
SCRIPTS = ROOT / "work_gameplay" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from dl_data import WUHUN  # noqa: E402

DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "skills"
OUT_JAVA = ROOT / "work_uimod" / "src" / "client" / "java" / "com" / "douluo" / "ui" / "client" / "SkillEffectInfo.java"

ELEM_CN = {
    "metal": "金", "lightning": "雷霆", "fire": "火", "holy": "圣光", "nature": "生命",
    "poison": "毒", "shadow": "暗影", "support": "辅助", "food": "食物", "agile": "敏攻",
}
EFF_CN = {
    "speed": "速度", "slowness": "减速", "haste": "急迫", "strength": "力量",
    "instant_health": "瞬间治疗", "instant_damage": "瞬间伤害", "jump_boost": "跳跃提升",
    "nausea": "反胃", "regeneration": "生命恢复", "resistance": "抗性提升", "fire_resistance": "抗火",
    "invisibility": "隐身", "blindness": "失明", "night_vision": "夜视", "hunger": "饥饿",
    "weakness": "虚弱", "poison": "中毒", "wither": "凋零", "health_boost": "生命提升",
    "absorption": "伤害吸收", "saturation": "饱和", "glowing": "发光", "levitation": "漂浮",
    "slow_falling": "缓降", "mining_fatigue": "挖掘疲劳",
}
# 面板里使用的紧凑名称（玩家一眼看懂）
EFF_SHORT = {
    "speed": "速度", "slowness": "减速", "haste": "急迫", "strength": "力量",
    "instant_health": "治疗", "instant_damage": "瞬伤", "jump_boost": "跳跃",
    "nausea": "反胃", "regeneration": "再生", "resistance": "抗性", "fire_resistance": "抗火",
    "invisibility": "隐身", "blindness": "失明", "night_vision": "夜视", "hunger": "饥饿",
    "weakness": "虚弱", "poison": "中毒", "wither": "凋零", "health_boost": "生命",
    "absorption": "吸收", "saturation": "饱和", "glowing": "发光", "levitation": "漂浮",
    "slow_falling": "缓降", "mining_fatigue": "挖掘疲劳",
}
# 悬浮文字云的 Id -> 效果名（1.20.1 状态效果数字 ID）
ID_EFF = {
    1: "speed", 2: "slowness", 3: "haste", 5: "strength", 6: "instant_health", 7: "instant_damage",
    8: "jump_boost", 9: "nausea", 10: "regeneration", 11: "resistance", 12: "fire_resistance",
    14: "invisibility", 15: "blindness", 16: "night_vision", 17: "hunger", 18: "weakness",
    19: "poison", 20: "wither", 21: "health_boost", 22: "absorption", 23: "saturation",
    24: "glowing", 25: "levitation", 28: "slow_falling",
}
NEG_EFFS = {"poison", "wither", "slowness", "weakness", "blindness", "nausea", "hunger", "levitation", "mining_fatigue"}
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def roman(lvl):
    if 0 <= lvl < len(ROMAN):
        return ROMAN[lvl]
    return str(lvl)


def fmt_num(x):
    if abs(x - round(x)) < 1e-6:
        return str(int(round(x)))
    s = f"{x:.1f}"
    return s.rstrip("0").rstrip(".")


def parse_skill(wid, slot):
    lines = (DP / f"w{wid}_s{slot}.mcfunction").read_text(encoding="utf-8").splitlines()
    d = {
        "dmg": [], "self": [], "team": [], "enemy": [], "aec": [],
        "clr_self": [], "clr_team": [], "dash": 0.0, "pull": None, "launch": None, "selftp": [],
    }
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if "particle" in s or s.startswith(("title", "playsound", "tag ", "function ", "advancement")) or "schedule " in s:
            continue
        if " run damage " in s or "damage @s " in s:
            m = re.search(r"damage (@s|@e\[[^\]]*\]) ([\d.]+) (\S+)", s)
            amt, dtype = float(m.group(2)), m.group(3).split(":")[-1]
            dm = re.search(r"distance=\.\.([\d.]+)", s)
            rad = float(dm.group(1)) if dm else 0.0
            pm = re.search(r"positioned \^ \^ \^([\d.]+)", s)
            fwd = float(pm.group(1)) if pm else None
            d["dmg"].append({"amt": amt, "type": dtype, "rad": rad, "fwd": fwd})
        elif s.startswith("effect give "):
            m = re.match(r"effect give (\S+) minecraft:([a-z_]+) (\d+) (\d+)", s)
            tgt, eff, sec, amp = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
            lvl = amp + 1
            if tgt == "@s":
                d["self"].append({"eff": eff, "lvl": lvl, "sec": sec})
            elif tgt.startswith("@a"):
                dm = re.search(r"distance=\.\.([\d.]+)", tgt)
                d["team"].append({"eff": eff, "lvl": lvl, "sec": sec, "rad": float(dm.group(1)) if dm else 0.0})
            else:
                dm = re.search(r"distance=\.\.([\d.]+)", tgt)
                d["enemy"].append({"eff": eff, "lvl": lvl, "sec": sec, "rad": float(dm.group(1)) if dm else 0.0})
        elif s.startswith("effect clear "):
            m = re.match(r"effect clear (\S+) minecraft:([a-z_]+)", s)
            tgt, eff = m.group(1), m.group(2)
            (d["clr_self"] if tgt == "@s" else d["clr_team"]).append(eff)
        elif "summon minecraft:area_effect_cloud" in s:
            fw = float(re.search(r"positioned \^ \^ \^([\d.]+)", s).group(1))
            rad = float(re.search(r"Radius:([\d.]+)f", s).group(1))
            dur = int(re.search(r"Duration:(\d+)", s).group(1)) // 20
            effs = re.findall(r"Id:(\d+)b,Amplifier:(\d+)b,Duration:(\d+)", s)
            d["aec"].append({
                "fwd": fw, "rad": rad, "sec": dur,
                "effs": [{"eff": ID_EFF[int(i)], "lvl": int(a) + 1, "sec": int(dur) // 20} for i, a, dur in effs],
            })
        elif "run tp @s" in s or s.startswith("tp @s"):
            if "facing entity" in s:
                dist = float(re.search(r"run tp @s \^ \^ \^([\d.-]+)", s).group(1))
                rad = float(re.search(r"distance=\.\.([\d.]+)", s).group(1))
                d["pull"] = {"rad": rad, "dist": dist}
            elif re.match(r"tp @s \^ \^([\d.-]+) \^([\d.-]+)", s):
                m = re.match(r"tp @s \^ \^([\d.-]+) \^([\d.-]+)", s)
                d["selftp"].append((float(m.group(1)), float(m.group(2))))
            elif "rotated ~ 0 positioned" in s:
                dist = float(re.search(r"\^ \^ \^([\d.]+)", s).group(1))
                d["dash"] = max(d["dash"], dist)
            else:
                m = re.search(r"run tp @s ~ ~([\d.-]+) ~", s)
                if m:
                    rad = float(re.search(r"distance=\.\.([\d.]+)", s).group(1))
                    d["launch"] = {"rad": rad, "dist": float(m.group(1))}
    return d


DTYPE_TAG = {"on_fire": "灼烧", "in_fire": "灼烧", "lightning_bolt": "雷击"}


def fmt_damage(d):
    """面板显示“单次命中的最高一段伤害”。

    1.20.1 同一 tick 内同一目标多次 /damage 会被受击无敌帧只结算最高一段（较小段被吞），
    因此若按各行累加会虚标；这里取最大单段，与实战单目标伤害一致。
    """
    hits = d["dmg"]
    if not hits:
        return None
    top = max(h["amt"] for h in hits)
    top_types = {h["type"] for h in hits if abs(h["amt"] - top) < 1e-6}
    tag = ""
    for t in top_types:
        if t in DTYPE_TAG:
            tag = f"（{DTYPE_TAG[t]}）"
            break
    return f"**{fmt_num(top)}**{tag}"


def fmt_groups(items, hp_mode=False):
    """按持续时间分组：[{eff,lvl,sec}] -> '力量IV、抗性III 18s'。瞬间治疗换算 HP。"""
    groups = []
    for it in items:
        eff, lvl, sec = it["eff"], it["lvl"], it["sec"]
        if eff == "instant_health":
            name = f"治疗{roman(lvl)}({4 * (1 << (lvl - 1))}HP)"
            groups.append(((0, name), [name]))
            continue
        if eff == "saturation":
            name = "饱和" + (roman(lvl) if lvl > 1 else "")
            groups.append(((0, name), [name]))
            continue
        name = EFF_SHORT[eff] + ("" if (eff == "glowing" and lvl == 1) else roman(lvl))
        placed = False
        for key, names in groups:
            if key == sec:
                names.append(name); placed = True; break
        if not placed:
            groups.append((sec, [name]))
    parts = []
    for sec, names in groups:
        if any(n.startswith("治疗") or n.startswith("饱和") for n in names):
            parts.append("、".join(names))
        else:
            parts.append("、".join(names) + f" {sec}s")
    return parts


def fmt_cleanse(effs):
    if not effs:
        return None
    uniq = sorted(set(effs))
    if set(uniq) >= NEG_EFFS - {"mining_fatigue"} or len(uniq) >= 8:
        return "净化全部负面"
    return "净化" + "/".join(EFF_SHORT[e] for e in uniq)


def compute_range(d):
    """返回 (最远攻击/作用距离, 主要来源说明或 None)。"""
    reaches = []
    if d["dash"] > 0:
        base = d["dash"]
    else:
        base = 0.0
    for h in d["dmg"]:
        reaches.append((h["fwd"] or 0.0) + h["rad"] + base)
    for e in d["enemy"]:
        reaches.append(e["rad"] + base)
    for e in d["team"]:
        reaches.append(e["rad"])
    for a in d["aec"]:
        reaches.append(a["fwd"] + a["rad"] + base)
    if d["pull"]:
        reaches.append(d["pull"]["rad"] + base)
    if d["launch"]:
        reaches.append(d["launch"]["rad"] + base)
    if not reaches:
        return None
    return max(reaches)


def build_entry(wid, slot):
    w = next(x for x in WUHUN if x["id"] == wid)
    attr = ELEM_CN.get(w["element"], w["element"])
    d = parse_skill(wid, slot)
    segs = [f"属性·{attr}"]
    dmg = fmt_damage(d)
    if dmg:
        segs.append(f"伤害 {dmg}")
    rng = compute_range(d)
    if dmg:
        if rng is not None:
            segs.append(f"攻击距离 {fmt_num(rng)}格")
    elif rng is not None:
        segs.append(f"作用范围 {fmt_num(rng)}格")
    else:
        segs.append("范围 自身")
    # 位移与控制（提前，避免换行后孤零零掉到第三行）
    if d["dash"] > 0:
        segs.append(f"突进{fmt_num(d['dash'])}格")
    if d["launch"]:
        segs.append("击飞")
    if d["pull"]:
        segs.append(f"拉拽{fmt_num(d['pull']['dist'])}格")
    for up, back in d["selftp"]:
        segs.append(f"腾空后跃{fmt_num(-back)}格" if back < 0 else f"腾空{fmt_num(up)}格")
    # 净化并入对应目标段（友方/自身）
    cs = fmt_cleanse(d["clr_self"])
    ct = fmt_cleanse(d["clr_team"])
    if d["self"] or cs:
        parts = ([cs] if cs else []) + fmt_groups(d["self"])
        segs.append("自身: " + "，".join(parts))
    if d["team"] or ct:
        parts = ([ct] if ct else []) + fmt_groups(d["team"])
        segs.append("友方: " + "，".join(parts))
    if d["enemy"]:
        segs.append("敌方: " + fmt_cleanse_sep(fmt_groups(d["enemy"])))
    # 领域：同一次施放的多个滞留云合并展示
    aecs = {}
    for a in d["aec"]:
        key = (a["fwd"], a["rad"], a["sec"])
        aecs.setdefault(key, [])
        for e in a["effs"]:
            nm = EFF_SHORT[e["eff"]] + ("" if (e["eff"] == "glowing" and e["lvl"] == 1) else roman(e["lvl"]))
            if nm not in aecs[key]:
                aecs[key].append(nm)
    for (fw, rad, sec), names in aecs.items():
        segs.append(f"领域(半径{fmt_num(rad)}格·{sec}s): " + "、".join(names))
    return segs


def fmt_cleanse_sep(parts):
    return "，".join(parts)


def est_width(s):
    s2 = s.replace("**", "")
    w = 0.0
    for ch in s2:
        o = ord(ch)
        if o >= 0x2E80 or ch in "·—":
            w += 9.0
        elif ch in " ｜|":
            w += 4.0
        else:
            w += 6.0
    return w


def strip_md(s):
    return s.replace("**", "")


def wrap_segs(segs, max_w=468.0):
    """按 ' ｜ ' 分隔符把段落到至多 2 行，尽量均衡。"""
    if est_width("｜".join(segs)) <= max_w:
        return ["｜".join(segs)]
    # 贪心换行
    lines = []
    cur = ""
    for seg in segs:
        cand = seg if not cur else cur + "｜" + seg
        if est_width(cand) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur); cur = seg
    if cur:
        lines.append(cur)
    return lines


if __name__ == "__main__":
    data = {}
    maxlines = 0
    for wid in range(1, 17):
        for slot in range(1, 11):
            segs = build_entry(wid, slot)
            lines = wrap_segs(segs)
            data[(wid, slot)] = {"segs": segs, "lines": lines, "widths": [round(est_width(l)) for l in lines]}
            maxlines = max(maxlines, len(lines))
    # 打印审阅
    for wid in range(1, 17):
        for slot in range(1, 11):
            e = data[(wid, slot)]
            print(f"== w{wid} s{slot}  w={e['widths']} n={len(e['lines'])}")
            for l in e["lines"]:
                print("   ", strip_md(l))
    print("MAX LINES:", maxlines)
    # 写 JSON 供后续生成 Java
    # 输出 Java 数据类
    wuhun_names = {w["id"]: w["name"] for w in WUHUN}
    def jstr(s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    jlines = []
    jlines.append("package com.douluo.ui.client;")
    jlines.append("")
    jlines.append("/**")
    jlines.append(" * 魂师面板（C 界面）每个魂技的效果标注（属性 / 伤害 / 攻击距离 / 自身与友方加成 / 敌方效果 / 领域 / 位移等）。")
    jlines.append(" * 由 work_gameplay/scripts/gen_skill_descs.py 从数据包 160 个魂技函数解析生成，数值与实战一致，勿手改。")
    jlines.append(" */")
    jlines.append("public final class SkillEffectInfo {")
    jlines.append("    private SkillEffectInfo() {")
    jlines.append("    }")
    jlines.append("")
    jlines.append("    private static final String[] NONE = new String[0];")
    jlines.append("")
    # v32：武魂属性（16 个武魂按 id 1..16）
    attrs = [ELEM_CN.get(next(x for x in WUHUN if x["id"] == wid)["element"], "未知") for wid in range(1, 17)]
    jlines.append("    /** 武魂属性（索引 0 对应武魂 id 1）。 */")
    jlines.append("    private static final String[] ATTRIBUTES = { " + ", ".join(jstr(a) for a in attrs) + " };")
    jlines.append("")
    # v32：各槽位野外方块破坏范围（与 DouluoUiMod.processBreakMarker 的槽位分级一致）
    breaks = ["半径2.0格 / 深度1层", "半径2.8格 / 深度2层", "半径3.6格 / 深度2层", "半径5.0格 / 深度3层",
              "半径5.6格 / 深度3层", "半径6.2格 / 深度3层", "半径6.8格 / 深度4层", "半径7.4格 / 深度4层",
              "半径8.0格 / 深度5层", "半径8.8格 / 深度5层"]
    jlines.append("    /** 各魂技槽位在野外造成的方块破坏范围（索引 0 对应第 1 魂技）。 */")
    jlines.append("    private static final String[] BREAK_INFO = { " + ", ".join(jstr(b) for b in breaks) + " };")
    jlines.append("")
    jlines.append("    public static String attribute(int wuhun) {")
    jlines.append("        if (wuhun < 1 || wuhun > ATTRIBUTES.length) {")
    jlines.append("            return \"未知\";")
    jlines.append("        }")
    jlines.append("        return ATTRIBUTES[wuhun - 1];")
    jlines.append("    }")
    jlines.append("")
    jlines.append("    public static String breakInfo(int slot) {")
    jlines.append("        if (slot < 1 || slot > BREAK_INFO.length) {")
    jlines.append("            return \"\";")
    jlines.append("        }")
    jlines.append("        return BREAK_INFO[slot - 1];")
    jlines.append("    }")
    jlines.append("")
    jlines.append("    /** 行索引：武魂 id 1..16；列索引：魂技槽位 1..10；值为该魂技的效果标注（1~3 行）。 */")
    jlines.append("    private static final String[][][] LINES = {")
    for wid in range(1, 17):
        jlines.append("            { // " + str(wid) + " " + wuhun_names[wid])
        for slot in range(1, 11):
            e = data[(wid, slot)]
            items = ", ".join(jstr(strip_md(l)) for l in e["lines"])
            jlines.append("                    { " + items + " },")
        jlines.append("            },")
    jlines.append("    };")
    jlines.append("")
    jlines.append("    /** 返回指定武魂、指定槽位的效果标注行；未觉醒/越界返回空数组。 */")
    jlines.append("    public static String[] lines(int wuhun, int slot) {")
    jlines.append("        if (wuhun < 1 || wuhun > LINES.length || slot < 1 || slot > 10) {")
    jlines.append("            return NONE;")
    jlines.append("        }")
    jlines.append("        return LINES[wuhun - 1][slot - 1];")
    jlines.append("    }")
    jlines.append("}")
    OUT_JAVA.write_text("\n".join(jlines) + "\n", encoding="utf-8")
    print("wrote", OUT_JAVA, "lines:", len(jlines))

    (SCRIPTS / "_skill_descs.json").write_text(json.dumps(
        {f"{w}_{s}": [strip_md(l) for l in data[(w, s)]["lines"]] for w in range(1, 17) for s in range(1, 11)},
        ensure_ascii=False, indent=1), encoding="utf-8")