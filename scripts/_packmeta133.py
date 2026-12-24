from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\pack.mcmeta")
t = p.read_text(encoding="utf-8")
t = t.replace("斗罗大陆 v40 玩法数据包（V1.3.2：", "斗罗大陆 v40 玩法数据包（V1.3.3 测试版·第二批：单技能单一伤害源、高环递增、七杀剑/胡列娜首轮 2800 HP、13 首领血量重排、免伤窗口收窄、回蓝+floor(等级/20)、真身 15s/60s×1.20、附体加成、逐环属性触发；含 V1.3.2：")
p.write_text(t, encoding="utf-8")
print(t[:260])
