# -*- coding: utf-8 -*-
"""v20 魂环（常驻光环）资源生成器。

参考 B 站「斗罗大陆素材 3D季拿」魂环素材：
  - 扁平圆环：中空、环带内/外缘带锯齿状焰须、最外圈是成簇放射的细长光芒（日冕感）;
  - 颜色按年限：十年白 / 百年黄 / 千年紫 / 万年黑 / 十万年红。
产出：
  1) assets/douluo/textures/item/soulring_1..5.png（256x256 RGBA）
  2) assets/douluo/models/item/soulring_1..5.json（水平单片：from [0,7.9,0] to [16,8.1,16]）
  3) minecraft:item/amethyst_shard 的 CustomModelData 4801..4805 覆盖项（保持升序！）
  4) renders/soulring_preview.png 预览图（正视图 + 压低视角模拟游戏内效果）
"""
import json
import math
import os
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
RP = GAMEPLAY / "resourcepack" / "Douluo_Gameplay"
TEX_DIR = RP / "assets" / "douluo" / "textures" / "item"
MODEL_DIR = RP / "assets" / "douluo" / "models" / "item"
AMI = RP / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
ZIP_DIST = GAMEPLAY / "dist" / "Douluo_Gameplay.zip"
SYNC_DIRS = [
    Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\resourcepacks") / "Douluo_Gameplay.zip",
    ROOT / "渐渐的斗罗之旅1.10测试版" / "resourcepacks" / "Douluo_Gameplay.zip",
    GAMEPLAY / "server_test" / "Douluo_Gameplay.zip",
]
PREVIEW = GAMEPLAY / "renders" / "soulring_preview.png"

BASE_CMD = 4801  # 4801..4805 -> tier 1..5

# (glow 外晕色, main 主体色, core 高亮核心色)
PALETTES = {
    1: ((150, 185, 255), (222, 230, 255), (255, 255, 255)),   # 十年 白
    2: ((255, 150, 20), (255, 204, 58), (255, 250, 190)),      # 百年 黄
    3: ((126, 36, 232), (186, 86, 255), (245, 205, 255)),      # 千年 紫
    4: ((118, 86, 214), (16, 8, 26), (228, 220, 255)),         # 万年 黑（紫晕 + 黑体 + 银白高光边）
    5: ((255, 96, 20), (228, 28, 24), (255, 205, 110)),        # 十万年 红
}


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _gauss(x, mu, sig):
    return np.exp(-0.5 * ((x - mu) / sig) ** 2)


def make_ring(tier, n=256, seed=None):
    if seed is None:
        seed = 1000 + tier * 37
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    dx = (xx + 0.5) - n / 2.0
    dy = (yy + 0.5) - n / 2.0
    r = np.sqrt(dx * dx + dy * dy) / (n / 2.0)
    ang = np.arctan2(dy, dx)

    def wd(th):  # 角度环差 -pi..pi
        return (ang - th + math.pi) % (2.0 * math.pi) - math.pi

    E = np.zeros((n, n), dtype=np.float32)

    R_IN, R_MID, R_OUT = 0.556, 0.600, 0.646   # 环带内缘 / 中线 / 外缘（按半宽 = 1 归一）

    # ---------- 1) 环带底光 + 内外亮边（细环线）
    E += 0.42 * _gauss(r, R_MID, 0.020)
    E += 1.05 * _gauss(r, R_IN, 0.0048)
    E += 1.05 * _gauss(r, R_OUT, 0.0048)

    # ---------- 2) 环带上的断续符纹细线（两圈断弧，像古老魂纹，不机械）
    arc1 = (np.sin(ang * 23.0 + 0.7) > 0.15).astype(np.float32)
    arc2 = (np.sin(ang * 31.0 - 1.1) > 0.35).astype(np.float32)
    E += 0.55 * arc1 * _gauss(r, R_MID - 0.020, 0.0045)
    E += 0.50 * arc2 * _gauss(r, R_MID + 0.019, 0.0042)

    # ---------- 3) 环带上的小焰齿（内外两侧交替，长短随机，形成“燃烧的环带”）
    for i in range(72):
        th = (i + 0.5) / 72.0 * 2.0 * math.pi + rng.uniform(-0.035, 0.035)
        inward = (i % 2 == 0)
        w = rng.uniform(0.016, 0.040)
        L = rng.uniform(0.018, 0.060) * (1.4 if i % 9 == 0 else 1.0)
        d = np.abs(wd(th))
        tri = np.clip(1.0 - d / w, 0.0, 1.0) ** 1.25
        if inward:
            base, tip = R_IN, R_IN - L
        else:
            base, tip = R_OUT, R_OUT + L
        prog = np.clip((r - tip) / (base - tip), 0.0, 1.0) if base > tip else np.clip((tip - r) / (tip - base), 0.0, 1.0)
        lo, hi = min(base, tip), max(base, tip)
        E += 0.90 * tri * prog * (r >= lo - 0.003) * (r <= hi + 0.003) * rng.uniform(0.7, 1.0)

    # ---------- 4) 内缘锯齿焰须（指向圆心）
    k_in = 56
    for i in range(k_in):
        th = (i + 0.5) / k_in * 2.0 * math.pi + rng.uniform(-0.05, 0.05)
        w = rng.uniform(0.014, 0.042)
        L = rng.uniform(0.030, 0.100) * (1.45 if i % 8 == 0 else 1.0)
        tip = R_IN - L
        d = np.abs(wd(th))
        tri = np.clip(1.0 - d / w, 0.0, 1.0) ** 1.3
        radial = np.clip((r - tip) / max(R_IN - tip, 1e-4), 0.0, 1.0)
        radial = radial * (r <= R_IN + 0.004)
        E += 0.80 * tri * radial * rng.uniform(0.6, 1.0)

    # ---------- 5) 外缘锯齿焰须（向外窜的火舌）
    k_out = 60
    for i in range(k_out):
        th = (i + 0.5) / k_out * 2.0 * math.pi + rng.uniform(-0.05, 0.05)
        w = rng.uniform(0.015, 0.050)
        L = rng.uniform(0.045, 0.19) * (1.55 if i % 7 == 0 else 1.0)
        d = np.abs(wd(th))
        tri = np.clip(1.0 - d / w, 0.0, 1.0) ** 1.45
        prog = np.clip((r - R_OUT) / max(L, 1e-4), 0.0, 1.0)
        radial = (r >= R_OUT - 0.004) * np.clip(1.0 - prog, 0.0, 1.0)
        E += 1.05 * tri * radial * rng.uniform(0.7, 1.0)

    # ---------- 6) 放射长光芒（成簇 + 散点），从 R_OUT 射向画布边缘
    rays = []
    n_cluster = 9
    for c in range(n_cluster):
        base = c / n_cluster * 2.0 * math.pi + rng.uniform(-0.12, 0.12)
        for _ in range(10):
            rays.append((
                base + rng.normal(0.0, 0.075),
                1.06 if rng.random() < 0.42 else rng.uniform(0.78, 0.98),
                rng.uniform(0.011, 0.034),
                rng.uniform(0.40, 0.95) * (1.3 if rng.random() < 0.25 else 1.0),
            ))
    for _ in range(46):
        rays.append((
            rng.uniform(0, 2.0 * math.pi),
            rng.uniform(0.72, 0.96),
            rng.uniform(0.005, 0.018),
            rng.uniform(0.22, 0.55),
        ))
    E_rays = np.zeros((n, n), dtype=np.float32)
    for th, L, w, b in rays:
        d = wd(th)
        aa = np.exp(-(d / w) ** 2)
        prog = np.clip((r - R_OUT + 0.01) / max(L - R_OUT + 0.01, 1e-3), 0.0, 1.0)
        fade = (1.0 - prog) ** 1.55
        E_rays += b * aa * fade * (r >= R_OUT - 0.02)
    E += E_rays

    # ---------- 7) 环外柔光晕 + 整图泛光（bloom）
    E += 0.20 * _gauss(r, R_OUT + 0.03, 0.060)

    def _blur(arr, radius):
        pim = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "L")
        from PIL import ImageFilter
        pim = pim.filter(ImageFilter.GaussianBlur(radius))
        return np.asarray(pim, dtype=np.float32) / 255.0

    E += 0.55 * _blur(E_rays, 5.0) + 0.45 * _blur(E, 3.5)

    # ---------- 8) 中空：圆心留空
    E *= _ss(0.420, 0.505, r)

    # ---------- 9) 轻微错位高光，让纯旋转时能看出流光
    shimmer = 0.08 * (0.5 + 0.5 * np.sin(ang * 3.0 + r * 9.0)) * _gauss(r, R_MID, 0.024)
    E += shimmer

    # ---------- 颜色映射
    glow, main_c, core = PALETTES[tier]
    glow = np.array(glow, dtype=np.float32) / 255.0
    main_c = np.array(main_c, dtype=np.float32) / 255.0
    core = np.array(core, dtype=np.float32) / 255.0

    e = np.clip(E, 0.0, 1.8)
    t1 = _ss(0.08, 0.55, e)[..., None]
    t2 = _ss(0.70, 1.25, e)[..., None]
    col = glow * (1.0 - t1) + main_c * t1
    col = col * (1.0 - t2) + core * t2

    alpha = np.clip(E, 0.0, 1.0) ** 0.78
    rgba = np.zeros((n, n, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(col, 0.0, 1.0)
    rgba[..., 3] = np.clip(alpha, 0.0, 1.0)
    return Image.fromarray((rgba * 255.0 + 0.5).astype(np.uint8), "RGBA")


def plane_model_xz(tex_name):
    face_uv = [0, 0, 16, 16]
    el = {
        "from": [0, 7.9, 0], "to": [16, 8.1, 16],
        "faces": {
            "up": {"uv": face_uv, "texture": "#0"},
            "down": {"uv": face_uv, "texture": "#0"},
        },
    }
    return {
        "textures": {"0": "douluo:item/" + tex_name, "particle": "douluo:item/" + tex_name},
        "elements": [el],
    }


def build_preview(imgs):
    """正视图（黑底/浅灰底）+ 模拟游戏内 20° 俯视的压扁图。"""
    w, h = 256, 256
    pad = 8
    out = Image.new("RGBA", (w * 5 + pad * 6, (h * 2 + pad * 3) + h // 2 + pad), (0, 0, 0, 255))
    # 行 1：黑底正视图
    x = pad
    for i in range(1, 6):
        bg = Image.new("RGBA", (w, h), (10, 10, 14, 255))
        bg.alpha_composite(imgs[i])
        out.paste(bg, (x, pad))
        x += w + pad
    # 行 2：中灰地底 + 透视压扁（模拟站在平坦石头地面上的观感）
    x = pad
    y2 = pad * 2 + h
    for i in range(1, 6):
        bg = Image.new("RGBA", (w, h // 2), (120, 120, 118, 255))
        flat = imgs[i].resize((w, max(1, int(h * 0.36))), Image.LANCZOS)
        bg.alpha_composite(flat, (0, (h // 2 - flat.size[1]) // 2))
        out.paste(bg, (x, y2))
        x += w + pad
    return out


def register_overrides():
    data = json.loads(AMI.read_text(encoding="utf-8"))
    ovs = [o for o in data["overrides"] if o["predicate"].get("custom_model_data") not in
           {BASE_CMD + i for i in range(5)}]
    for i in range(5):
        ovs.append({"predicate": {"custom_model_data": BASE_CMD + i}, "model": f"douluo:item/soulring_{i + 1}"})
    ovs.sort(key=lambda o: o["predicate"]["custom_model_data"])  # 必须升序：阈值匹配 + 靠后者优先
    data["overrides"] = ovs
    AMI.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("amethyst_shard overrides:", len(ovs), "sorted:", [o["predicate"]["custom_model_data"] for o in ovs] == sorted(o["predicate"]["custom_model_data"] for o in ovs))


def rebuild_zip():
    tmp = ZIP_DIST.with_suffix(".zip.tmp")
    n = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(RP.iterdir()):
            if p.is_file() and p.name != "desktop.ini":
                z.write(p, p.name)
                n += 1
        base = RP / "assets"
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != "desktop.ini" and not p.name.startswith("."):
                z.write(p, "assets/" + p.relative_to(base).as_posix())
                n += 1
    tmp.replace(ZIP_DIST)
    print("zip rebuilt", ZIP_DIST.stat().st_size, n)
    for dst in SYNC_DIRS:
        shutil.copy2(ZIP_DIST, dst)
        print("synced", dst)


def main():
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    imgs = {}
    for tier in range(1, 6):
        im = make_ring(tier)
        im.save(TEX_DIR / f"soulring_{tier}.png")
        imgs[tier] = im
        model = plane_model_xz(f"soulring_{tier}")
        (MODEL_DIR / f"soulring_{tier}.json").write_text(
            json.dumps(model, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    build_preview(imgs).save(PREVIEW)
    print("textures/models written, preview:", PREVIEW)
    register_overrides()
    rebuild_zip()


if __name__ == "__main__":
    main()