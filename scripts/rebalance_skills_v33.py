# -*- coding: utf-8 -*-
"""v33 魂技体系重平衡：让 16 武魂 × 10 槽位形成随蓝耗/冷却递增的强度曲线。

规则（只升不降，保留每个武魂定位与魂技特色）：
1. 直接伤害：强攻 / 敏攻 / 控制 / 辅助 / 食物 五套槽位曲线；同一武魂内有伤害的槽位严格递增。
   1.20.1 同一 tick 内多段 /damage 命中同一目标会被无敌帧只结算最高一段，因此额外保证每个魂技的
   “单次命中最高伤害”也严格按槽位递增（与 C 面板显示的最高单段伤害一致），避免多段技能实战倒挂。
2. 增益/治疗：自身与友方的力量/抗性/吸收/再生/速度/跳跃/生命提升按槽位提高等级与持续时间。
3. 控制/减益：敌方负面效果与滞留领域按槽位提高等级、持续时间、半径。
4. 范围与位移：团队增益半径、突进距离、击飞高度按槽位提高下限。
5. 蓝耗/冷却维持 8..100 / 2..40 秒不变，让“更高消耗 = 更强效果”成立。

执行后会重算并校验 160 个函数；原始函数备份到 work_gameplay/backup/pre_v33_skills_rebalance。
"""
import io
import math
import re
import shutil
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(r"D:\Users\32088\桌面\mc")
SCRIPTS = ROOT / "work_gameplay" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from dl_data import WUHUN  # noqa: E402
import gen_skill_descs as gsd  # noqa: E402

DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "skills"
PACK_META = DP.parents[3] / "pack.mcmeta"
BACKUP = ROOT / "work_gameplay" / "backup" / "pre_v33_skills_rebalance"

# ---------- 1. 直接伤害目标曲线（按槽位 1..10，单位为基础伤害合计） ----------
DMG_CURVE = {
    1: [46, 60, 74, 94, 112, 132, 156, 182, 212, 250],   # 强攻系
    2: [42, 56, 70, 90, 108, 128, 150, 176, 206, 242],    # 敏攻系
    3: [30, 42, 56, 74, 90, 106, 122, 140, 160, 185],     # 控制系
    4: [0, 0, 0, 0, 0, 24, 32, 42, 54, 72],               # 辅助系（治疗/增益为主，伤害为辅）
    5: [0, 0, 0, 0, 0, 22, 30, 38, 48, 64],               # 食物系
}

# ---------- 2. 增益等级下限（1 级 = Amplifier 0） ----------
BUFF_LVL_FLOOR = {
    "strength":     [2, 2, 3, 3, 3, 4, 4, 4, 5, 5],
    "resistance":   [2, 2, 2, 3, 3, 3, 3, 3, 4, 4],       # 上限 4（80% 减伤，避免永久无敌）
    "absorption":   [2, 2, 3, 3, 4, 4, 4, 5, 5, 6],
    "regeneration": [1, 2, 2, 3, 3, 3, 4, 4, 5, 5],
    "speed":        [2, 2, 2, 3, 3, 3, 4, 4, 4, 5],
    "jump_boost":   [2, 2, 2, 3, 3, 3, 3, 4, 4, 4],
    "health_boost": [1, 2, 2, 3, 3, 3, 4, 4, 4, 5],
    "instant_health": [2, 2, 3, 3, 3, 4, 4, 4, 5, 5],
}
BUFF_SEC_FLOOR = [6, 8, 10, 12, 14, 15, 16, 17, 18, 20]
BUFF_SEC_SKIP = {"instant_health", "saturation"}
TEAM_RAD_FLOOR = [12, 13, 14, 15, 16, 16, 17, 17, 18, 20]

# ---------- 3. 敌方减益下限 ----------
NEG_EFFS = {"poison", "wither", "slowness", "weakness", "blindness", "nausea", "hunger", "levitation", "mining_fatigue"}
NEG_LVL_FLOOR = [1, 2, 2, 3, 3, 4, 4, 4, 5, 5]
NEG_SEC_FLOOR = [4, 5, 5, 6, 7, 8, 8, 9, 10, 12]
NEG_LVL_CAP = {"slowness": 7, "weakness": 6, "poison": 6, "wither": 5,
               "blindness": 3, "nausea": 3, "hunger": 4, "levitation": 2, "mining_fatigue": 4}

# ---------- 4. 滞留领域与位移下限 ----------
CLOUD_SEC_FLOOR = [4, 5, 6, 6, 7, 7, 8, 8, 9, 10]
CLOUD_RAD_FLOOR = [3.0, 3.2, 3.4, 3.6, 3.8, 4.0, 4.2, 4.4, 4.6, 5.0]
DASH_FLOOR = [5.0, 6.0, 7.0, 8.0, 10.0, 9.0, 10.0, 11.0, 12.0, 14.0]
LAUNCH_FLOOR = [0.8, 1.0, 1.2, 1.4, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2]

ID_EFF = {2: "slowness", 4: "mining_fatigue", 9: "nausea", 15: "blindness", 18: "weakness",
          19: "poison", 20: "wither", 24: "glowing", 25: "levitation"}
EFF_ID = {v: k for k, v in ID_EFF.items()}


def fmt(v, nd=1):
    """紧凑数字：整数去掉 .0，最多保留 nd 位小数。"""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.{nd}f}".rstrip("0").rstrip(".")


def ceil_half(x):
    return math.ceil(x * 2 - 1e-9) / 2.0


def round_half(x):
    return math.floor(x * 2 + 0.5 + 1e-9) / 2.0


def backup_once():
    if BACKUP.exists():
        return
    BACKUP.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DP, BACKUP / "skills")
    if PACK_META.exists():
        shutil.copy2(PACK_META, BACKUP / "pack.mcmeta")
    print("backup ->", BACKUP)


def dmg_targets(wid, wdir, raws):
    curve = DMG_CURVE[wdir]
    targets = [0.0] * 10
    prev_t = 0.0
    has_prev = False
    for i in range(10):
        raw = raws[i]
        if raw <= 0:
            continue
        t = max(raw, float(curve[i]))
        if has_prev and i > 0 and curve[i - 1] > 0:
            t = max(t, prev_t * curve[i] / curve[i - 1])
        t = ceil_half(t)
        targets[i] = t
        prev_t = t
        has_prev = True
    return targets


def build_new_amounts(raw_amts, target):
    n = len(raw_amts)
    total = sum(raw_amts)
    if n > 1 and len(set(round(x, 3) for x in raw_amts)) == 1:
        per = ceil_half(target / n)
        return [per] * n
    f = target / total
    new = [max(0.5, round_half(a * f)) for a in raw_amts]
    imax = max(range(n), key=lambda k: raw_amts[k])
    new[imax] = max(0.5, round_half(new[imax] + (target - sum(new))))
    # 万一最大项调整后仍有余差，微调最后一项
    diff = round_half(target - sum(new))
    if abs(diff) > 1e-9:
        imax2 = max(range(n), key=lambda k: new[k])
        new[imax2] = max(0.5, new[imax2] + diff)
    return new


def transform_buff(sec, amp, eff, slot):
    """自身/友方增益：等级与持续时间只升不降。"""
    lvl = amp + 1
    floor_tbl = BUFF_LVL_FLOOR.get(eff)
    if floor_tbl is not None:
        # 只升不降：低于槽位下限才提升，且不超过安全上限（避免早期已超标的免疫级抗性继续上探）
        cap = {"resistance": 4, "strength": 5, "absorption": 6, "regeneration": 5,
               "speed": 5, "jump_boost": 4, "health_boost": 5, "instant_health": 5}.get(eff, 99)
        lvl = max(lvl, min(floor_tbl[slot], cap))
        amp = lvl - 1
    if eff not in BUFF_SEC_SKIP:
        sec = max(sec, BUFF_SEC_FLOOR[slot])
    return sec, amp


def transform_neg(sec, amp, eff, slot):
    """敌方负面效果：等级与持续时间只升不降。"""
    lvl = max(amp + 1, NEG_LVL_FLOOR[slot])
    cap = NEG_LVL_CAP.get(eff, 6)
    lvl = min(lvl, max(cap, amp + 1))  # 绝不降低原本已超过上限的效果
    sec = max(sec, NEG_SEC_FLOOR[slot])
    return sec, lvl - 1


def transform_cloud(line, slot):
    m = re.search(r"\{Duration:(\d+),WaitTime:(\d+),ReapplicationDelay:(\d+),Radius:([\d.]+)f,Effects:\[(.*)\]\}$", line)
    if not m:
        return line, False
    dur = max(int(m.group(1)), CLOUD_SEC_FLOOR[slot] * 20)
    wait, reap = m.group(2), m.group(3)
    rad = max(float(m.group(4)), CLOUD_RAD_FLOOR[slot])
    effs = m.group(5)

    def repl_eff(em):
        eid = int(em.group(1))
        amp = int(em.group(2))
        edur = int(em.group(3))
        eff = ID_EFF.get(eid)
        if eff in NEG_EFFS:
            _, amp = transform_neg(0, amp, eff, slot)
        edur = max(edur, dur)
        return f"{{Id:{eid}b,Amplifier:{amp}b,Duration:{edur}}}"

    effs2, n = re.subn(r"\{Id:(\d+)b,Amplifier:(\d+)b,Duration:(\d+)\}", repl_eff, effs)
    if n == 0:
        return line, False
    new = line[:m.start()] + f"{{Duration:{dur},WaitTime:{wait},ReapplicationDelay:{reap},Radius:{rad:.2f}f,Effects:[{effs2}]}}" + line[m.end():]
    return new, True


def process_skill(wid, slot, lines, target):
    # 先取原始伤害列表（与 gen_skill_descs.parse_skill 顺序一致）
    dmg_re = re.compile(r"(damage @s )([\d.]+)( )")
    raw_amts = []
    matches = []
    for li, line in enumerate(lines):
        for mm in dmg_re.finditer(line):
            raw_amts.append(float(mm.group(2)))
            matches.append((li, mm.start(), mm.end(), mm))
    new_amts = build_new_amounts(raw_amts, target) if raw_amts else []

    # 按行号分组替换伤害数字
    dmg_by_line = {}
    for (li, st, en, mm), val in zip(matches, new_amts):
        dmg_by_line.setdefault(li, []).append((st, en, val))

    out = []
    st_i = slot - 1  # 0-based
    sec_floor = BUFF_SEC_FLOOR[st_i]
    rad_floor = TEAM_RAD_FLOOR[st_i]
    for li, line in enumerate(lines):
        s = line.rstrip("\n")
        # 1) 直接伤害数值
        if li in dmg_by_line:
            parts = []
            pos = 0
            for st, en, val in dmg_by_line[li]:
                parts.append(s[pos:st])
                parts.append(f"damage @s {fmt(val)} ")
                pos = en
            parts.append(s[pos:])
            s = "".join(parts)

        # 2) effect give
        if s.startswith("effect give "):
            m = re.match(r"^effect give (\S+) minecraft:([a-z_]+) (\d+) (\d+)(.*)$", s)
            if m:
                tgt, eff, sec_s, amp_s, tail = m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(5)
                sec, amp = sec_s, amp_s
                if tgt == "@s":
                    if eff in BUFF_LVL_FLOOR or eff in {"fire_resistance", "slow_falling", "invisibility", "saturation"}:
                        sec, amp = transform_buff(sec, amp, eff, st_i)
                elif tgt.startswith("@a"):
                    if eff in BUFF_LVL_FLOOR or eff in {"fire_resistance", "slow_falling", "invisibility", "saturation"}:
                        sec, amp = transform_buff(sec, amp, eff, st_i)
                    rm = re.search(r"distance=\.\.([\d.]+)", tgt)
                    if rm:
                        nr = max(float(rm.group(1)), rad_floor)
                        tgt = tgt[:rm.start(1)] + fmt(nr) + tgt[rm.end(1):]
                elif tgt.startswith("@e"):
                    if eff in NEG_EFFS:
                        sec, amp = transform_neg(sec, amp, eff, st_i)
                s = f"effect give {tgt} minecraft:{eff} {sec} {amp}{tail}"

        # 3) effect clear 团队半径
        elif s.startswith("effect clear @a["):
            rm = re.search(r"distance=\.\.([\d.]+)", s)
            if rm:
                nr = max(float(rm.group(1)), rad_floor)
                s = s[:rm.start(1)] + fmt(nr) + s[rm.end(1):]

        # 4) 滞留领域 AEC
        elif "area_effect_cloud" in s:
            s2, ok = transform_cloud(s, st_i)
            if ok:
                s = s2

        # 5) 突进/瞬移
        if "run tp @s ~ ~ ~" in s:
            dm = re.search(r"positioned \^ \^ \^([\d.]+) run tp @s ~ ~ ~$", s)
            if dm:
                nd = max(float(dm.group(1)), DASH_FLOOR[st_i])
                s = s[:dm.start(1)] + fmt(nd) + s[dm.end(1):]

        # 6) 击飞高度
        lm = re.search(r"run tp @s ~ ~([\d.]+) ~$", s)
        if lm and "^" not in s:
            nh = max(float(lm.group(1)), LAUNCH_FLOOR[st_i])
            s = s[:lm.start(1)] + fmt(nh, 2) + s[lm.end(1):]

        out.append(s)
    return out


def effective_max_targets(cur_maxes, curve):
    """按“单次命中最高伤害”计算各槽位下限（只升不降，保持相邻成长比例）。"""
    targets = [0.0] * 10
    prev_t = 0.0
    has_prev = False
    for i, cur in enumerate(cur_maxes):
        if cur <= 0:
            continue
        t = max(cur, float(curve[i]))
        if has_prev and curve[i] > 0 and curve[i - 1] > 0:
            t = max(t, prev_t * curve[i] / curve[i - 1])
        t = ceil_half(t)
        targets[i] = t
        prev_t = t
        has_prev = True
    return targets


def lift_effective_max(lines, target):
    """把当前最大的一段伤害抬到 target（不动其余小段），返回 (新行列表, 最终最高单段)。"""
    dmg_re = re.compile(r"(damage @s )([\d.]+)( )")
    matches = []
    for li, line in enumerate(lines):
        for mm in dmg_re.finditer(line):
            matches.append((li, mm, float(mm.group(2))))
    if not matches:
        return lines, 0.0
    cur = max(v for _, _, v in matches)
    if target <= cur + 1e-6:
        return lines, cur
    li, mm, _ = max(matches, key=lambda x: x[2])
    out = list(lines)
    out[li] = out[li][:mm.start()] + f"damage @s {fmt(target)} " + out[li][mm.end():]
    return out, target


def main():
    backup_once()
    base_dir = BACKUP / "skills"
    changed_files = 0
    for w in WUHUN:
        wid, wdir = w["id"], w["dir"]
        base_lines = []
        for s in range(1, 11):
            p = base_dir / f"w{wid}_s{s}.mcfunction"
            base_lines.append(p.read_text(encoding="utf-8").splitlines())
        dmg_re = re.compile(r"damage @s ([\d.]+) ")
        base_vals = [[float(m.group(1)) for line in bl for m in dmg_re.finditer(line)] for bl in base_lines]
        raws = [sum(v) for v in base_vals]
        sum_targets = dmg_targets(wid, wdir, raws)
        transformed = [process_skill(wid, i + 1, base_lines[i], sum_targets[i]) for i in range(10)]
        # 无敌帧：同一 tick 同一目标只结算最高一段，按“最高单段”再做一次只升不降的槽位曲线
        cur_maxes = [max(v) if v else 0.0 for v in
                     ([float(m.group(1)) for line in tl for m in dmg_re.finditer(line)] for tl in transformed)]
        eff_targets = effective_max_targets(cur_maxes, DMG_CURVE[wdir])
        final_maxes = []
        for i in range(10):
            fl, mx = lift_effective_max(transformed[i], eff_targets[i])
            path = DP / f"w{wid}_s{i + 1}.mcfunction"
            old_txt = path.read_text(encoding="utf-8") if path.exists() else ""
            new_txt = "\n".join(fl) + "\n"
            if new_txt != old_txt:
                path.write_text(new_txt, encoding="utf-8")
                changed_files += 1
            final_maxes.append(mx)
        print(f"w{wid:02d} {w['name']}({wdir}): raw_sum={raws} -> max_hit={[fmt(x) for x in final_maxes]}")

    # 静态自检：有伤害的槽位最高单段必须非递减，且最高槽为全武魂最高（或无伤害）
    for w in WUHUN:
        wid, wdir = w["id"], w["dir"]
        vals = []
        for s in range(1, 11):
            txt = (DP / f"w{wid}_s{s}.mcfunction").read_text(encoding="utf-8")
            ds = [float(x) for x in re.findall(r"damage @s ([\d.]+) ", txt)]
            vals.append(max(ds) if ds else 0.0)
        for i in range(1, 10):
            if vals[i] > 0 and vals[i - 1] > 0 and vals[i] + 1e-6 < vals[i - 1]:
                raise RuntimeError(f"w{wid} 最高单段倒挂: s{i}={vals[i-1]} -> s{i+1}={vals[i]}")
        nz = [v for v in vals if v > 0]
        if nz and abs(vals[-1] - max(nz)) > 1e-6:
            raise RuntimeError(f"w{wid} 第10槽最高单段不是最高: {vals}")

    # pack.mcmeta 描述更新
    if PACK_META.exists():
        txt = PACK_META.read_text(encoding="utf-8")
        txt = re.sub(r'"description":"[^"]*"', '"description":"斗罗大陆 v33 玩法数据包（十重魂技强度曲线：蓝耗/冷却越高，伤害·控制·增益·位移越强）"', txt, count=1)
        PACK_META.write_text(txt, encoding="utf-8")

    print("changed files:", changed_files)
    print("DONE")


if __name__ == "__main__":
    main()