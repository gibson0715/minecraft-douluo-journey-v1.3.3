# -*- coding: utf-8 -*-
"""V1.3.0 附加：douluo:boss_arena 斗兽场式圆形围墙（半径 75、高 60：y=26..85）分帧构建生成器
- 输出到 data/douluo/functions/gameplay/boss/arena_wall/cNNN.mcfunction + arena_wall_start / arena_wall_step
- 并在 gameplay/tick.mcfunction 末尾追加幂等驱动（# v1301_arena_wall_begin 标记）
运行：python gen_v1301_arena_wall.py
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "datapack", "douluo_gameplay", "data", "douluo", "functions")
GAMEPLAY = os.path.join(ROOT, "gameplay")
OUT_DIR = os.path.join(GAMEPLAY, "boss", "arena_wall")
DIM = "execute in douluo:boss_arena run "

Y0 = 26            # 地面顶 y=25（smooth_stone），墙体从 y=26 起
Y_TOP = 85         # 60 格高：26..85
R_IN, R_OUT = 75.0, 77.0   # 主墙体（内半径 75，厚 2~3 格）
CHUNK = 120


def ring(r_in, r_out, y1, y2, block):
    """环形带 r_in<=r<r_out 在 y1..y2 的 fill 命令（按 x 列切片，z 正负两侧各一条）"""
    lines = []
    R = int(math.ceil(r_out))
    for x in range(-R, R + 1):
        rem_out = r_out * r_out - x * x
        if rem_out <= 0:
            continue
        z_hi = int(math.floor(math.sqrt(rem_out)))
        rem_in = r_in * r_in - x * x
        z_lo = 0 if rem_in <= 0 else int(math.ceil(math.sqrt(rem_in)))
        if z_hi < z_lo:
            continue
        if z_lo == 0:
            if z_hi >= 1:
                lines.append(f"{DIM}fill {x} {y1} {-z_hi} {x} {y2} -1 {block}")
            lines.append(f"{DIM}fill {x} {y1} 0 {x} {y2} {z_hi} {block}")
        else:
            lines.append(f"{DIM}fill {x} {y1} {-z_hi} {x} {y2} {-z_lo} {block}")
            lines.append(f"{DIM}fill {x} {y1} {z_lo} {x} {y2} {z_hi} {block}")
    return lines


def build_lines():
    L = []
    # ---------- 墙体分层（斗兽场式：基座 / 鎏金腰线 / 主墙 / 中腰线 / 上檐 / 上层廊墙 / 顶冠） ----------
    bands = [
        # (r_in, r_out, y1, y2, block)
        (75, 79, 26, 28, "minecraft:polished_blackstone_bricks"),     # 基座（外扩到 r=79）
        (75, 79, 29, 29, "minecraft:gilded_blackstone"),              # 鎏金腰线
        (75, 77, 30, 72, "minecraft:polished_blackstone_bricks"),     # 主墙
        (75, 78, 51, 51, "minecraft:polished_blackstone"),            # 中腰线（下）
        (75, 78, 52, 52, "minecraft:chiseled_polished_blackstone"),   # 中腰线（上）
        (75, 78, 73, 74, "minecraft:polished_blackstone"),            # 上檐
        (75, 79, 75, 75, "minecraft:gilded_blackstone"),              # 鎏金腰线
        (75, 78, 76, 82, "minecraft:polished_blackstone_bricks"),     # 上层廊墙
        (75, 80, 83, 83, "minecraft:polished_blackstone"),            # 顶檐
        (75, 80, 84, 84, "minecraft:chiseled_polished_blackstone"),
        (75, 79, 85, 85, "minecraft:polished_blackstone"),            # 顶冠（60 格顶 y=85）
    ]
    for (ri, ro, y1, y2, blk) in bands:
        L += ring(ri, ro, y1, y2, blk)

    # ---------- 24 根壁柱（每 15° 一组）：内侧扶壁 + 主墙面 2 列 + 外侧 1 列 ----------
    pil_angles = [i * 15.0 for i in range(24)]
    for a_deg in pil_angles:
        a = math.radians(a_deg)
        ca, sa = math.cos(a), math.sin(a)
        # 内侧扶壁（r≈74.3，从地面起，顶 y=75 海晶灯）
        ix, iz = int(round(74.3 * ca)), int(round(74.3 * sa))
        L.append(f"{DIM}fill {ix} 26 {iz} {ix} 74 {iz} minecraft:chiseled_polished_blackstone")
        L.append(f"{DIM}setblock {ix} 75 {iz} minecraft:sea_lantern")
        # 主墙壁柱（y=30..73）
        for rr in (75.6, 76.9, 78.6):
            px, pz = int(round(rr * ca)), int(round(rr * sa))
            L.append(f"{DIM}fill {px} 30 {pz} {px} 73 {pz} minecraft:chiseled_polished_blackstone")
        # 上层廊墙壁柱（y=76..82）
        for rr in (75.6, 78.2):
            px, pz = int(round(rr * ca)), int(round(rr * sa))
            L.append(f"{DIM}fill {px} 76 {pz} {px} 82 {pz} minecraft:chiseled_polished_blackstone")
        # 顶冠灯（y=85 海晶灯）
        for rr in (75.6, 78.2):
            px, pz = int(round(rr * ca)), int(round(rr * sa))
            L.append(f"{DIM}setblock {px} 85 {pz} minecraft:sea_lantern")

    # ---------- 四向大型金饰拱门（北/东/南/西 0°/90°/180°/270° 墙面上：鎏金门柱 7 格宽 × y=30..44，顶上一排海晶灯） ----------
    for a_deg in (0, 90, 180, 270):
        a = math.radians(a_deg)
        ca, sa = math.cos(a), math.sin(a)
        tx, tz = -sa, ca
        for k in range(-3, 4):
            for rr in (75.6, 76.6):
                px, pz = int(round(rr * ca + tx * k)), int(round(rr * sa + tz * k))
                L.append(f"{DIM}fill {px} 30 {pz} {px} 44 {pz} minecraft:gilded_blackstone")
                L.append(f"{DIM}setblock {px} 45 {pz} minecraft:sea_lantern")
    return L


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    lines = build_lines()
    chunks = [lines[i:i + CHUNK] for i in range(0, len(lines), CHUNK)]
    n = len(chunks)
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.startswith("c") and f.endswith(".mcfunction"):
            os.remove(os.path.join(OUT_DIR, f))
    for i, ch in enumerate(chunks, 1):
        w(os.path.join(OUT_DIR, "c%03d.mcfunction" % i),
          "# V1.3.1 Boss 竞技场围墙 分帧 %d/%d\n" % (i, n) + "\n".join(ch))

    w(os.path.join(GAMEPLAY, "boss", "arena_wall_start.mcfunction"), "\n".join([
        "# V1.3.1 Boss 竞技场斗兽场围墙（半径 75 / 高 60：y=26..85）分帧构建启动",
        "# v1303 修复只建一半：先按方块坐标 -96 -96 至 95 95 强制加载整圈区块（区块 -6..5），等待 40 tick 区块加载完成后再分帧填充",
        "scoreboard players set #awall dl_tmp 1",
        "scoreboard players set #awall_wait dl_tmp 40",
        "execute in douluo:boss_arena run forceload add -96 -96 95 95",
    ]) + "\n")

    w(os.path.join(GAMEPLAY, "boss", "arena_wall_wait.mcfunction"), "\n".join([
        "# v1303 等待 forceload 区块全部加载完成（40 tick = 2 秒）",
        "scoreboard players remove #awall_wait dl_tmp 1",
        "execute if score #awall_wait dl_tmp matches ..0 run scoreboard players set #awall_wait dl_tmp 0",
    ]) + "\n")

    step = ["# V1.3.1 竞技场围墙分帧驱动：等待区块加载后每 tick 执行一段 cNNN；完成后移除 forceload 并置完成标记"]
    for i in range(1, n + 1):
        step.append("execute if score #awall dl_tmp matches %d run function douluo:gameplay/boss/arena_wall/c%03d" % (i, i))
    step += [
        "execute if score #awall dl_tmp matches 1.. run scoreboard players add #awall dl_tmp 1",
        "execute if score #awall dl_tmp matches %d.. in douluo:boss_arena run forceload remove -96 -96 95 95" % (n + 1),
        "execute if score #awall dl_tmp matches %d.. in douluo:boss_arena run forceload add -16 -16 32 32" % (n + 1),
        "execute if score #awall dl_tmp matches %d.. run scoreboard players set #awall_done dl_tmp 1" % (n + 1),
        "execute if score #awall dl_tmp matches %d.. run scoreboard players set #awall dl_tmp 0" % (n + 1),
    ]
    w(os.path.join(GAMEPLAY, "boss", "arena_wall_step.mcfunction"), "\n".join(step) + "\n")

    # tick.mcfunction 钩子（幂等；旧版区块存在时整块替换为 v1303 版本）
    tick_path = os.path.join(GAMEPLAY, "tick.mcfunction")
    s = open(tick_path, encoding="utf-8").read()
    block = "\n".join([
        "# v1301_arena_wall_begin",
        "execute if score #awall dl_tmp matches 1.. if score #awall_wait dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_wait",
        "execute if score #awall dl_tmp matches 1.. unless score #awall_wait dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_step",
        "execute in douluo:boss_arena positioned 0 26 0 if entity @a[distance=..150] unless score #awall dl_tmp matches 1.. unless score #awall_done dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_start",
        "# v1301_arena_wall_end",
    ])
    if "# v1301_arena_wall_begin" in s and "# v1301_arena_wall_end" in s:
        a = s.index("# v1301_arena_wall_begin")
        b = s.index("# v1301_arena_wall_end")
        end = b + len("# v1301_arena_wall_end")
        s = s[:a] + block + s[end:]
        if not s.endswith("\n"):
            s += "\n"
    else:
        s = s.rstrip("\n") + "\n" + block + "\n"
    w(tick_path, s)
    print("arena wall: %d lines, %d chunks" % (len(lines), n))


if __name__ == "__main__":
    main()