from PIL import Image
p = r"C:\Users\32088\AppData\Local\Doubao\User Data\ClipboardTemp\69345fed-32ca-48a3-947a-31f97cd23ea0.png"
im = Image.open(p).convert("RGB")
print("orig size", im.size)
w,h = im.size
# crop center tower region
box = (int(w*0.25), int(h*0.08), int(w*0.68), int(h*0.66))
c = im.crop(box).resize((1400, int(1400*(box[3]-box[1])/(box[2]-box[0]))), Image.LANCZOS)
c.save(r"D:\Users\32088\桌面\mc\work_gameplay\ref\fb_v17_tower.png")
print("saved", c.size)
