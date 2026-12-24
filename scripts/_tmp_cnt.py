import re
from pathlib import Path
CH = Path(r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters")
for n in ["douluo_main.snbt","douluo_story_ye.snbt","douluo_shalu.snbt","douluo_seagod.snbt"]:
    t=(CH/n).read_text(encoding="utf-8")
    a=len(re.findall(r'\n\t\t\tid: "\d+"', t))
    b=len(re.findall(r'\n\t\t\tid: "[0-9A-F]{16}",\n\t\t\t(?:title|icon)', t))
    c=t.count("\n\t\t\tid: ")
    print(n, a, b, c, repr(t[t.index("quests: [")+9:t.index("quests: [")+60]))
