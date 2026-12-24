# -*- coding: utf-8 -*-
"""V1.3.0：FTB Quests 章节内的原版经验奖励（type: "xp"）1:1 转换为魂师修为
- 奖励类型改为 command：/function douluo:gameplay/train/qt_exp_<N>（elevate_perms: true, silent: true）
- 为每个出现的数值 N 生成 data/douluo/functions/gameplay/train/qt_exp_<N>.mcfunction
运行：python apply_v1301_ftb_xp.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.join(HERE, "..")
QUEST_DIR = os.path.join(MC, "ftbquests", "quests", "chapters")
TRAIN_DIR = os.path.join(MC, "datapack", "douluo_gameplay", "data", "douluo", "functions", "gameplay", "train")

PAT = re.compile(r'\{ id: "([0-9A-Fa-f]+)", type: "xp", xp: (\d+)(?:, auto: "disabled")? \}')


def main():
    values = set()
    total = 0
    for fn in sorted(os.listdir(QUEST_DIR)):
        if not fn.endswith(".snbt"):
            continue
        p = os.path.join(QUEST_DIR, fn)
        s = open(p, encoding="utf-8").read()

        def repl(m):
            nonlocal_total[0] += 1
            values.add(int(m.group(2)))
            return ('{ id: "%s", type: "command", command: "/function douluo:gameplay/train/qt_exp_%s", '
                    'elevate_perms: true, silent: true, auto: "disabled" }' % (m.group(1), m.group(2)))

        nonlocal_total = [0]
        s2, n = PAT.subn(repl, s)
        if n:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(s2)
        total += n
        print("%-28s %3d xp rewards -> command" % (fn, n))

    for v in sorted(values):
        content = "\n".join([
            "# V1.3.0：FTB 任务奖励 %d 点原版经验 → 1:1 转为魂师修为（由 FTB 任务书 command 奖励以玩家身份调用）" % v,
            "scoreboard players set #gain_award dl_tmp %d" % v,
            "function douluo:gameplay/train/gain_award",
        ]) + "\n"
        with open(os.path.join(TRAIN_DIR, "qt_exp_%d.mcfunction" % v), "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print("total converted:", total, "distinct values:", len(values), sorted(values))


if __name__ == "__main__":
    main()