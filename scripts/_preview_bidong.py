import sys
sys.path.insert(0, r"D:\Users\32088\桌面\mc\work_gameplay\scripts")
from rp_preview import render_model, contact_sheet
p = contact_sheet(["boss_bi_dong", "npc_bi_dong", "wuhun_6"], "v18_boss_bidong_preview.png", cols=3, size=360)
print(p)
