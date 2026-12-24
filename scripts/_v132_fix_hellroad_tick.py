p = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\shalu\hellroad\tick.mcfunction"
s = open(p, encoding="utf-8").read()
old = "execute as @a[tag=dl_hr_active] unless dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/fail"
new = "execute as @a[tag=dl_hr_active] at @s unless dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/fail"
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("tick fixed")
