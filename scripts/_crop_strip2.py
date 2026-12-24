from PIL import Image
p = r"C:\Users\32088\AppData\Local\Doubao\User Data\ClipboardTemp\69345fed-32ca-48a3-947a-31f97cd23ea0.png"
im = Image.open(p).convert("RGB")
box = (120, 45, 300, 140)
c = im.crop(box).resize((1440, 760), Image.NEAREST)
c.save(r"D:\Users\32088\桌面\mc\work_gameplay\ref\fb_v17_strip2.png")
print(c.size)
