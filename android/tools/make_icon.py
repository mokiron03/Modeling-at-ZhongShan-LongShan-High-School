#!/usr/bin/env python3
"""Draw the launcher icon from the project's campus aerial screenshot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[1]
screenshot = ROOT.parent / "views" / "sky.png"
res = ROOT / "app" / "src" / "main" / "res"

# Campus crop, square and centred on the buildings/sports field.
box = (275, 90, 825, 640)
photo = Image.open(screenshot).convert("RGB").crop(box)


def gradient(size, top, bottom):
    """Vertical gradient with a soft highlight, built small and upscaled."""
    w = h = 108
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        base = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(w):
            # gentle centre glow
            dx = (x - (w - 1) / 2) / (w / 2)
            dy = (y - (h - 1) * 0.42) / (h / 2)
            glow = max(0.0, 1.0 - (dx * dx + dy * dy)) ** 2 * 0.18
            px[x, y] = tuple(min(255, round(base[i] + (255 - base[i]) * glow)) for i in range(3))
    return img.resize(size, Image.LANCZOS)


def circle_mask(size, diameter, ss=4):
    """Anti-aliased circle mask at the final size."""
    m = Image.new("L", (size * ss, size * ss), 0)
    d = ImageDraw.Draw(m)
    c = size * ss / 2
    r = diameter * ss / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def add_badge(canvas, diameter, ring, shadow=True):
    size = canvas.size[0]
    cx = cy = size / 2
    outer_r = diameter / 2
    photo_d = diameter - ring * 2

    # soft drop shadow
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        off = max(1, round(size * 0.012))
        b = max(1, round(size * 0.018))
        sd.ellipse([cx - outer_r, cy - outer_r + off, cx + outer_r, cy + outer_r + off],
                   fill=(4, 30, 32, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(b))
        canvas.alpha_composite(sh)

    # warm white ring
    ring_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_layer)
    rd.ellipse([cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r],
               fill=(255, 249, 238, 255))
    # orange hairline just inside the ring
    hair = max(1, round(size * 0.009))
    rd.ellipse([cx - outer_r + hair, cy - outer_r + hair, cx + outer_r - hair, cy + outer_r - hair],
               fill=(236, 160, 84, 255))
    rd.ellipse([cx - photo_d / 2, cy - photo_d / 2, cx + photo_d / 2, cy + photo_d / 2],
               fill=(255, 249, 238, 255))
    canvas.alpha_composite(ring_layer)

    # circular campus photo
    ph = photo.resize((size, size), Image.LANCZOS)
    mask = circle_mask(size, photo_d)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer.paste(ph, (0, 0), mask)
    canvas.alpha_composite(layer)
    return canvas


def icon_master(size, adaptive=False):
    bg = gradient((size, size), (13, 56, 54), (28, 108, 100)).convert("RGBA")
    if not adaptive:
        mask = Image.new("L", (size * 4, size * 4), 0)
        d = ImageDraw.Draw(mask)
        r = round(size * 4 * 0.225)
        d.rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=r, fill=255)
        mask = mask.resize((size, size), Image.LANCZOS)
        bg.putalpha(mask)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        canvas.alpha_composite(bg)
        return add_badge(canvas, diameter=size * 0.70, ring=size * 0.015)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(bg)
    return add_badge(canvas, diameter=size * 0.6111, ring=size * 0.0155)


adaptive_bg = gradient((648, 648), (13, 56, 54), (28, 108, 100)).convert("RGBA")
adaptive_fg = icon_master(648, adaptive=True)
# Only the badge on the foreground layer.
# Rebuild foreground transparent with the badge only.
fg = Image.new("RGBA", (648, 648), (0, 0, 0, 0))
fg = add_badge(fg, diameter=648 * 0.6111, ring=648 * 0.0155)

res.joinpath("drawable-nodpi").mkdir(parents=True, exist_ok=True)
adaptive_bg.save(res / "drawable-nodpi" / "ic_launcher_bg.png")
fg.save(res / "drawable-nodpi" / "ic_launcher_fg.png")

legacy = icon_master(1024, adaptive=False)
for folder, px in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                   ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)]:
    target = res / folder / "ic_launcher.png"
    legacy.resize((px, px), Image.LANCZOS).save(target)

(res / "mipmap-anydpi-v26").mkdir(parents=True, exist_ok=True)
(res / "mipmap-anydpi-v26" / "ic_launcher.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@drawable/ic_launcher_bg"/>\n'
    '    <foreground android:drawable="@drawable/ic_launcher_fg"/>\n'
    '</adaptive-icon>\n', "utf-8")

# Previews for checking the mask silhouettes.
prev = Image.new("RGB", (1024, 512), (238, 242, 245))
def rounded(img, radius):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], radius=radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0)); out.paste(img, (0, 0), m); return out

full = Image.alpha_composite(adaptive_bg, fg)
# circle mask preview
cm = Image.new("L", (448 * 4, 448 * 4), 0); ImageDraw.Draw(cm).ellipse([0, 0, 448 * 4 - 1, 448 * 4 - 1], fill=255)
cm = cm.resize((448, 448), Image.LANCZOS)
circ = Image.new("RGBA", (448, 448), (0, 0, 0, 0))
circ.paste(full.resize((448, 448), Image.LANCZOS), (0, 0), cm)
prev.paste(circ, (30, 32), circ)
sq = rounded(full.resize((448, 448), Image.LANCZOS), 110)
prev.paste(sq, (500, 32), sq)
preview_dir = ROOT / "build"
preview_dir.mkdir(parents=True, exist_ok=True)
prev.save(preview_dir / "icon-preview.png")
print("icons written")
