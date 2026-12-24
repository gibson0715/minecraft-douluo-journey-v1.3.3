# -*- coding: utf-8 -*-
p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\_v132_quests.py"
s = open(p, encoding="utf-8").read()

old = """def god_quest(qid, title, icon, x, y, dep, desc, task_id, task_type, adv=None, reward_exp=None, shape="circle"):
    q = dict(id=qid, title=title, icon=icon, x=x, y=y, shape=shape, deps=[dep] if dep else None, desc=desc,
             tasks=[adv_task(task_id, adv)] if task_type == "adv" else [chk_task(task_id)],
             rewards=[exp_reward(task_id[:-1] + "F" if False else str(int(task_id, 16) + 1).zfill(16).upper(), reward_exp)] if reward_exp else [])
    return qblock(q).strip("\\n")"""
new = """def god_quest(qid, title, icon, x, y, dep, desc, task_id, task_type, adv=None, reward_exp=None, shape="circle", reward_id=None):
    q = dict(id=qid, title=title, icon=icon, x=x, y=y, shape=shape, deps=[dep] if dep else None, desc=desc,
             tasks=[adv_task(task_id, adv)] if task_type == "adv" else [chk_task(task_id)],
             rewards=[exp_reward(reward_id, reward_exp)] if (reward_exp and reward_id) else [])
    return qblock(q).strip("\\n")"""
assert old in s
s = s.replace(old, new)

old_old = """old_blocks = {}
for m in re.finditer(r'\\t\\t\\{\\n\\t\\t\\tid: "(20000000000A000[1-9A-B])".*?\\n\\t\\t\\t\\},\\n', old_sg, re.S):
    old_blocks[m.group(1)] = m.group(0)"""
new_old = """old_blocks = {}
for m in re.finditer(r'\\n[ \\t]*\\{\\n[ \\t]*id: "(20000000000A000[1-9A-B])".*?\\n[ \\t]*\\},\\n', old_sg, re.S):
    old_blocks[m.group(1)] = m.group(0)
print("old sea god blocks:", len(old_blocks))"""
assert old_old in s, "oldblocks miss"
s = s.replace(old_old, new_old)

old_re = """    blk = re.sub(r'\\t\\t\\tx: -?[0-9.]+d,', '\\t\\t\\tx: 6.0d,', blk)
    blk = re.sub(r'\\t\\t\\ty: -?[0-9.]+d,', '\\t\\t\\ty: %.1fd,' % y, blk)"""
new_re = """    blk = re.sub(r'([ \\t]+)x: -?[0-9.]+d,', r'\\1x: 6.0d,', blk, count=1)
    blk = re.sub(r'([ \\t]+)y: -?[0-9.]+d,', r'\\1y: %.1fd,' % y, blk, count=1)"""
assert old_re in s, "re miss"
s = s.replace(old_re, new_re)

# fix ascend patch block
start = s.index("for gid, fn, zh in GODS:")
end = s.index("print(\"adv + grants done\")")
new_block = '''GIDNUM = {"asura": 2, "angel": 3, "rakshasa": 4, "food": 5, "jiucai": 6}
for gid, fn, zh in GODS:
    with open(os.path.join(ADV, "god", gid + ".json"), "w", encoding="utf-8") as f:
        f.write('{"criteria":{"granted":{"trigger":"minecraft:impossible"}}}\\n')
    p = os.path.join(GODF, fn + ".mcfunction")
    s = open(p, encoding="utf-8").read()
    n = GIDNUM[gid]
    grant = "execute if score @s dl_god_done matches 0 if score @s dl_god_id matches %d run advancement grant @s only douluo:gameplay/god/%s" % (n, gid)
    fin = "execute if score @s dl_god_done matches 0 if score @s dl_god_id matches %d run function douluo:gameplay/god/finalize" % n
    if grant not in s:
        assert fin in s, fn
        s = s.replace(fin, grant + "\\n" + fin)
        open(p, "w", encoding="utf-8", newline="\\n").write(s)
'''
s = s[:start] + new_block + s[end:]
open(p, "w", encoding="utf-8").write(s)
print("patched script")
