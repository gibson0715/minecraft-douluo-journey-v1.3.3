from PIL import Image
p = r"C:\Users\32088\AppData\Local\Doubao\User Data\ClipboardTemp\69345fed-32ca-48a3-947a-31f97cd23ea0.png"
im = Image.open(p).convert("RGB")
box = (30, 40, 330, 190)
c = im.crop(box).resize((1200, 600), Image.NEAREST)
c.save(r"D:\Users\32088\桌面\mc\work_gameplay\ref\fb_v17_strip.png")
box2 = (240, 60, 420, 360)
c2 = im.crop(box2).resize((900, 1500), Image.NEAREST)
c2.save(r"D:\Users\32088\桌面\mc\work_gameplay\ref\fb_v17_giant.png")
print("ok")
