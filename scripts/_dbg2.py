import sys, json, math
sys.path.insert(0, r"D:\Users\32088\桌面\mc\work_gameplay\scripts")
import numpy as np
from PIL import Image
import _zbuf_preview as Z
RP = Z.RP
m = json.loads((RP / "assets/douluo/models/item/boss_bi_dong.json").read_text(encoding="utf-8"))
for i, e in enumerate(m["elements"]):
    print(i, e["from"], e["to"], e["faces"]["south"]["uv"])
