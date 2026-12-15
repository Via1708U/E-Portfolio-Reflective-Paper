#!/usr/bin/env python3
"""Generate the diffuse pastel background and phone mockups for the deck."""
import os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SRC = "/Users/yuyangpeihua/Desktop/未命名文件夹"
OUT = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(OUT, exist_ok=True)

W, H = 2560, 1440


def radial(w, h, cx, cy, r, color, alpha):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx * w) / r) ** 2 + ((yy - cy * h) / r) ** 2)
    falloff = np.clip(1.0 - d, 0, 1) ** 2.2
    layer = np.zeros((h, w, 4), dtype=np.float32)
    layer[..., 0] = color[0]
    layer[..., 1] = color[1]
    layer[..., 2] = color[2]
    layer[..., 3] = falloff * alpha
    return layer


def over(base, layer):
    a = layer[..., 3:4]
    base[..., :3] = layer[..., :3] * a + base[..., :3] * (1 - a)
    return base


base = np.zeros((H, W, 4), dtype=np.float32)
base[..., 0], base[..., 1], base[..., 2] = 0xFF, 0xFA, 0xF6
base[..., 3] = 1.0

blobs = [
    (0.86, 0.08, 0.66, (242, 196, 211), 0.80),
    (0.08, 0.40, 0.58, (247, 219, 201), 0.72),
    (0.50, 1.06, 0.62, (236, 209, 224), 0.46),
    (1.04, 0.76, 0.54, (249, 226, 214), 0.60),
    (0.28, -0.12, 0.46, (255, 246, 236), 0.70),
    (0.94, 1.02, 0.34, (228, 196, 208), 0.35),
]
for cx, cy, r, col, a in blobs:
    over(base, radial(W, H, cx, cy, r * W, col, a))

# gentle vertical warmth
grad = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
base[..., :3] = base[..., :3] * (1 - grad * 0.02) + np.array([252, 243, 238]) * (grad * 0.02)

# fine grain
rng = np.random.default_rng(7)
noise = rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)
base[..., :3] = np.clip(base[..., :3] + noise, 0, 255)

bg = Image.fromarray(base[..., :3].astype(np.uint8), "RGB")
bg.save(os.path.join(OUT, "bg-cream_16x9.png"))

# subtle blurred accent disc to layer behind phones (transparent PNG)
disc = Image.new("RGBA", (1400, 1400), (0, 0, 0, 0))
d = ImageDraw.Draw(disc)
d.ellipse((0, 0, 1400, 1400), fill=(236, 196, 208, 90))
disc = disc.filter(ImageFilter.GaussianBlur(60))
disc.save(os.path.join(OUT, "disc-blush_1x1.png"))


def phone(src_name, out_name, pad=24, radius=58, shadow=True):
    im = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    sw, sh = im.size
    margin = 44 if shadow else 0
    cw, ch = sw + pad * 2 + margin * 2, sh + pad * 2 + margin * 2

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    frame = Image.new("RGBA", (sw + pad * 2, sh + pad * 2), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), radius=radius + pad,
                         fill=(255, 252, 249, 255), outline=(232, 208, 205, 255), width=3)

    # clip screen into rounded rect
    screen = im.convert("RGBA").resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=radius, fill=255)
    frame.paste(screen, (pad, pad), mask)

    if shadow:
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        sd.rounded_rectangle((margin, margin + 18, margin + frame.width, margin + frame.height + 18),
                             radius=radius + pad, fill=(100, 60, 70, 55))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(26))
        canvas = Image.alpha_composite(canvas, sh_layer)

    canvas.alpha_composite(frame, (margin, margin))
    canvas.save(os.path.join(OUT, out_name))
    print(out_name, canvas.size)


phone("宠物主页_副本.png", "phone-home_9x16.png")
phone("HRV情绪测量页_副本.png", "phone-hrv_9x16.png")
phone("迷宫图游戏页面UI设计 2026.7.9_副本.png", "phone-maze_9x16.png")
phone("worry toss游戏页面step 2_副本.png", "phone-worry_9x16.png")
phone("月度报告_副本.jpg", "phone-report_9x16.png")
