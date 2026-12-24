# -*- coding: utf-8 -*-
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _zbuf_preview import render_zbuf

a = render_zbuf("boss_bi_dong", size=360, yaw=20, pitch=12)
b = render_zbuf("npc_bi_dong", size=360, yaw=20, pitch=12)
out = Image.new("RGB", (760, 380), (40, 40, 48))
out.paste(a, (10, 10))
out.paste(b, (390, 10))
p = Path(__file__).resolve().parent.parent / "renders" / "_cmp_two_bidong.png"
out.save(p)
print("saved", p)