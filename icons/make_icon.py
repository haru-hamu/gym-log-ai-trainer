# ダンベル＋チェックのアイコンを描く。usage: python make_icon.py <出力フォルダ>
import sys
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]
S = 2048  # 4倍で描いて縮める

def grad(size):
    top, bot = (236, 128, 88), (200, 78, 44)
    g = Image.new('RGB', (1, size))
    for y in range(size):
        t = y / (size - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return g.resize((size, size))

def dumbbell(L):
    # 横向きのダンベルを透明の上に描く（長さL）
    w, h = int(L), int(L * 0.5)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = h / 2; white = (250, 246, 242, 255)
    bar_h = L * 0.105
    d.rounded_rectangle((L*0.2, c-bar_h/2, L*0.8, c+bar_h/2), radius=bar_h/2, fill=white)
    for side in (0, 1):
        def box(x0, x1, hh):
            if side: x0, x1 = L - x1, L - x0
            d.rounded_rectangle((x0, c-hh/2, x1, c+hh/2), radius=(x1-x0)*0.32, fill=white)
        box(L*0.17, L*0.32, L*0.46)   # 内側の大きい板
        box(L*0.03, L*0.155, L*0.32)   # 外側の小さい板
    return im

def icon(full_bleed, scale):
    base = grad(S).convert('RGBA')
    art = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    db = dumbbell(S * 0.56 * scale).rotate(35, expand=True, resample=Image.BICUBIC)
    cx, cy = S*0.5 - S*0.03*scale, S*0.5 - S*0.05*scale
    sh = Image.new('RGBA', db.size, (90, 30, 10, 0)); sh.putalpha(db.split()[-1].point(lambda a: a*0.35))
    sh = sh.filter(ImageFilter.GaussianBlur(S*0.012))
    art.alpha_composite(sh, (int(cx - db.width/2 + S*0.012), int(cy - db.height/2 + S*0.02)))
    art.alpha_composite(db, (int(cx - db.width/2), int(cy - db.height/2)))
    d = ImageDraw.Draw(art)
    r = S * 0.112 * scale; bx, by = S/2 + S*0.28*scale, S/2 + S*0.28*scale
    d.ellipse((bx-r, by-r, bx+r, by+r), fill=(30, 42, 40, 255))
    lw = int(r * 0.24)
    pts = [(bx - r*0.45, by + r*0.02), (bx - r*0.12, by + r*0.36), (bx + r*0.5, by - r*0.33)]
    d.line(pts, fill=(72, 196, 112, 255), width=lw, joint='curve')
    for p in (pts[0], pts[2]): d.ellipse((p[0]-lw/2, p[1]-lw/2, p[0]+lw/2, p[1]+lw/2), fill=(72, 196, 112, 255))
    base.alpha_composite(art)
    if not full_bleed:  # 角を丸めた形（外は透明）
        m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, S-1, S-1), radius=S*0.225, fill=255)
        base.putalpha(m)
    return base

rounded = icon(False, 1.0)
bleed = icon(True, 1.0)        # iPhone用：角はiPhoneが丸める
mask = icon(True, 0.78)        # Android用：丸く切られても欠けない
for name, im, sz in [('icon-192.png', rounded, 192), ('icon-512.png', rounded, 512),
                     ('icon-maskable-512.png', mask, 512), ('apple-touch-icon.png', bleed, 180),
                     ('favicon-32.png', rounded, 32)]:
    im.resize((sz, sz), Image.LANCZOS).save(f'{OUT}/{name}', optimize=True)
