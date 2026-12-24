from PIL import Image
import os
tex = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\douluo\textures\item"
names = ["fx_armor_2","fx_armor_3","fx_armor_4","fx_armor_6","fx_armor_8","fx_armor_9","fx_armor_11","fx_armor_12","fx_armor_16","wuhun_11","npc_bi_dong","wuhun_6"]
W = 180
sheet = Image.new("RGB", (W*6, W*2+40), (20,20,20))
from PIL import ImageDraw
dr = ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    im = Image.open(os.path.join(tex, n+".png")).convert("RGBA")
    im.thumbnail((W-10, W-10))
    bg = Image.new("RGBA", im.size, (30,30,30,255))
    bg.alpha_composite(im)
    x = (i%6)*W; y=(i//6)*(W+20)
    sheet.paste(bg.convert("RGB"), (x+5, y+5))
    dr.text((x+5, y+W+2), n, fill=(255,255,255))
sheet.save(r"D:\Users\32088\桌面\mc\work_gameplay\ref\armor_tex_sheet.png")
print("saved")
