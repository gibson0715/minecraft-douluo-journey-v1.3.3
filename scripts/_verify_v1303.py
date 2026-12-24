import zipfile, hashlib, io
from pathlib import Path
root=Path(r"D:\Users\32088\桌面\mc")
mp=root/"渐渐的斗罗之旅V1.3.0测试版.mrpack"
jar=root/"work_uimod/build/libs/douluo-ui-1.17.0.jar"
rp=root/"work_gameplay/dist/Douluo_Gameplay.zip"
def sha(b): return hashlib.sha256(b).hexdigest()[:16]
with zipfile.ZipFile(mp) as z:
    jb=z.read("overrides/mods/douluo-ui-1.17.0.jar")
    rb=z.read("overrides/resourcepacks/Douluo_Gameplay.zip")
    print("jar match:", sha(jb)==sha(jar.read_bytes()), sha(jb), len(jb))
    print("rp match:", sha(rb)==sha(rp.read_bytes()), sha(rb), len(rb))
    with zipfile.ZipFile(io.BytesIO(rb)) as rz:
        names=rz.namelist()
        print("ogg in rp:", "assets/douluo/sounds/boss_bgm.ogg" in names, rz.getinfo("assets/douluo/sounds/boss_bgm.ogg").file_size)
        s=rz.read("assets/douluo/sounds.json").decode("utf-8")
        print("boss_bgm in sounds.json:", "boss_bgm" in s)
        lang=rz.read("assets/douluo/lang/zh_cn.json").decode("utf-8")
        print("bgm subtitle in lang:", "subtitles.douluo.boss_bgm" in lang)
    scan=z.read("overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/story/scan.mcfunction").decode("utf-8").splitlines()
    i144=next(i for i,l in enumerate(scan) if "dl_story_mat_merchant" in l)
    ip=next(i for i,l in enumerate(scan) if "prompt_show" in l)
    print("scan lines:", len(scan), "merchant before prompt:", i144<ip, i144+1, ip+1)
    print("last line:", scan[-1])
