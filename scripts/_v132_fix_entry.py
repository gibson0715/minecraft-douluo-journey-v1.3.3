p = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\shalu\hellroad\entry.mcfunction"
s = open(p, encoding="utf-8").read()
old = "x=-8,y=38,z=-250,dx=16,dy=8,dz=44"
new = "x=-12,y=26,z=-260,dx=24,dy=24,dz=60"
assert old in s
s = s.replace(old, new).replace("（x -8..8, y 38..46, z -250..-206）", "（桥南端 x -12..12, y 26..50, z -260..-200）")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("entry widened")
