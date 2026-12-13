#!/usr/bin/env python3
"""Generate Predictions shop artwork: 122 standalone 480x480 SVG files.

Unified style: dark navy (#101827) base, blue/gold glows, one unique
theme and palette per item, no text and no emoji glyphs.
Outputs images/shop/<code>.svg plus the shop-art.js manifest.
Deterministic: re-running produces byte-identical files.
"""
import hashlib
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "images", "shop")
MANIFEST = os.path.join(ROOT, "shop-art.js")


def rng(code):
    return random.Random(int(hashlib.sha256(code.encode()).hexdigest()[:12], 16))


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def pts(points):
    return " ".join(f"{n(x)},{n(y)}" for x, y in points)


def star(cx, cy, r, fill, opacity=1, rot=-90):
    p = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = math.radians(rot + i * 36)
        p.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return f'<polygon points="{pts(p)}" fill="{fill}" opacity="{opacity}"/>'


def sparkle(cx, cy, r, fill, opacity=0.9):
    d = (f"M{n(cx)} {n(cy-r)} Q{n(cx+r*0.16)} {n(cy-r*0.16)} {n(cx+r)} {n(cy)} "
         f"Q{n(cx+r*0.16)} {n(cy+r*0.16)} {n(cx)} {n(cy+r)} "
         f"Q{n(cx-r*0.16)} {n(cy+r*0.16)} {n(cx-r)} {n(cy)} "
         f"Q{n(cx-r*0.16)} {n(cy-r*0.16)} {n(cx)} {n(cy-r)}Z")
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>'


def heart(cx, cy, s, fill, opacity=1):
    d = (f"M{n(cx)} {n(cy+s*0.85)} C{n(cx-s*1.25)} {n(cy+s*0.05)} {n(cx-s*0.95)} {n(cy-s*0.95)} "
         f"{n(cx-s*0.38)} {n(cy-s*0.95)} C{n(cx-s*0.12)} {n(cy-s*0.95)} {n(cx)} {n(cy-s*0.72)} {n(cx)} {n(cy-s*0.5)} "
         f"C{n(cx)} {n(cy-s*0.72)} {n(cx+s*0.12)} {n(cy-s*0.95)} {n(cx+s*0.38)} {n(cy-s*0.95)} "
         f"C{n(cx+s*0.95)} {n(cy-s*0.95)} {n(cx+s*1.25)} {n(cy+s*0.05)} {n(cx)} {n(cy+s*0.85)}Z")
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>'


def leaf(cx, cy, s, fill, rot=0, opacity=0.95):
    return (f'<path d="M0 {n(-s)} Q{n(s*0.75)} {n(-s*0.25)} 0 {n(s)} Q{n(-s*0.75)} {n(-s*0.25)} 0 {n(-s)}Z" '
            f'fill="{fill}" opacity="{opacity}" transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>'
            f'<path d="M0 {n(-s*0.8)} L0 {n(s*0.85)}" stroke="#101827" stroke-width="1.6" opacity="0.35" '
            f'transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>')


def drop(cx, cy, s, fill, opacity=0.95):
    d = (f"M{n(cx)} {n(cy-s)} C{n(cx+s*0.62)} {n(cy-s*0.1)} {n(cx+s*0.72)} {n(cy+s*0.35)} {n(cx+s*0.55)} {n(cy+s*0.68)} "
         f"C{n(cx+s*0.3)} {n(cy+s*1.02)} {n(cx-s*0.3)} {n(cy+s*1.02)} {n(cx-s*0.55)} {n(cy+s*0.68)} "
         f"C{n(cx-s*0.72)} {n(cy+s*0.35)} {n(cx-s*0.62)} {n(cy-s*0.1)} {n(cx)} {n(cy-s)}Z")
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>'


def flame(cx, cy, s, fill, opacity=0.95):
    d = (f"M{n(cx)} {n(cy-s)} C{n(cx+s*0.18)} {n(cy-s*0.45)} {n(cx+s*0.72)} {n(cy-s*0.18)} {n(cx+s*0.66)} {n(cy+s*0.42)} "
         f"C{n(cx+s*0.6)} {n(cy+s*0.92)} {n(cx+s*0.28)} {n(cy+s*1.08)} {n(cx)} {n(cy+s*1.08)} "
         f"C{n(cx-s*0.28)} {n(cy+s*1.08)} {n(cx-s*0.6)} {n(cy+s*0.92)} {n(cx-s*0.66)} {n(cy+s*0.42)} "
         f"C{n(cx-s*0.72)} {n(cy-s*0.12)} {n(cx-s*0.3)} {n(cy-s*0.34)} {n(cx-s*0.22)} {n(cy-s*0.62)} "
         f"C{n(cx-s*0.08)} {n(cy-s*0.42)} {n(cx+s*0.02)} {n(cy-s*0.36)} {n(cx+s*0.1)} {n(cy-s*0.5)} "
         f"C{n(cx+s*0.05)} {n(cy-s*0.72)} {n(cx-s*0.02)} {n(cy-s*0.88)} {n(cx)} {n(cy-s)}Z")
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>'


def bolt(cx, cy, s, fill, opacity=1):
    p = [(cx + s*0.28, cy - s), (cx - s*0.55, cy + s*0.18), (cx - s*0.02, cy + s*0.18),
         (cx - s*0.3, cy + s), (cx + s*0.58, cy - s*0.22), (cx + s*0.04, cy - s*0.22)]
    return f'<polygon points="{pts(p)}" fill="{fill}" opacity="{opacity}"/>'


def pine(x, y, s, fill):
    return (f'<path d="M{n(x)} {n(y-s)} L{n(x+s*0.34)} {n(y-s*0.42)} L{n(x+s*0.18)} {n(y-s*0.42)} '
            f'L{n(x+s*0.46)} {n(y+s*0.05)} L{n(x+s*0.1)} {n(y+s*0.05)} L{n(x+s*0.1)} {n(y+s*0.28)} '
            f'L{n(x-s*0.1)} {n(y+s*0.28)} L{n(x-s*0.1)} {n(y+s*0.05)} L{n(x-s*0.46)} {n(y+s*0.05)} '
            f'L{n(x-s*0.18)} {n(y-s*0.42)} L{n(x-s*0.34)} {n(y-s*0.42)}Z" fill="{fill}"/>')


def round_tree(x, y, s, trunk, canopy):
    return (f'<rect x="{n(x-s*0.07)}" y="{n(y-s*0.35)}" width="{n(s*0.14)}" height="{n(s*0.55)}" rx="{n(s*0.06)}" fill="{trunk}"/>'
            f'<circle cx="{n(x)}" cy="{n(y-s*0.62)}" r="{n(s*0.42)}" fill="{canopy}"/>'
            f'<circle cx="{n(x-s*0.34)}" cy="{n(y-s*0.4)}" r="{n(s*0.3)}" fill="{canopy}"/>'
            f'<circle cx="{n(x+s*0.34)}" cy="{n(y-s*0.4)}" r="{n(s*0.3)}" fill="{canopy}"/>')


def wave_path(y, amp, wl, phase=0):
    d = f"M-10 {n(y)}"
    x = -10
    while x < 490:
        d += f" Q{n(x+wl/4)} {n(y-amp)} {n(x+wl/2)} {n(y)} T{n(x+wl)} {n(y)}"
        x += wl
    return d + " L490 490 L-10 490Z"


def base_defs(sky, accent, extra=""):
    return (
        '<defs>'
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{sky[0]}"/><stop offset="0.55" stop-color="{sky[1]}"/>'
        f'<stop offset="1" stop-color="{sky[2]}"/></linearGradient>'
        f'<radialGradient id="glow" cx="0.5" cy="0.42" r="0.62">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity="0.5"/>'
        f'<stop offset="0.55" stop-color="{accent}" stop-opacity="0.14"/>'
        '<stop offset="1" stop-color="#101827" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="vin" cx="0.5" cy="0.46" r="0.78">'
        '<stop offset="0.62" stop-color="#050a14" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#050a14" stop-opacity="0.55"/></radialGradient>'
        '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffe9a8"/><stop offset="0.45" stop-color="#f5c451"/>'
        '<stop offset="1" stop-color="#b97e1e"/></linearGradient>'
        f'{extra}</defs>'
    )


def svg_wrap(code, defs, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">'
        f'{defs}<rect width="480" height="480" fill="url(#sky)"/>'
        '<rect width="480" height="480" fill="#101827" opacity="0.18"/>'
        f'{body}'
        '<rect width="480" height="480" fill="url(#vin)"/>'
        '<rect x="7" y="7" width="466" height="466" rx="26" fill="none" '
        'stroke="#f5c451" stroke-opacity="0.28" stroke-width="2"/>'
        '<rect x="12" y="12" width="456" height="456" rx="22" fill="none" '
        'stroke="#69b7ff" stroke-opacity="0.16" stroke-width="1.5"/>'
        '</svg>\n'
    )


def starfield(r, count=42, ymax=400, colors=("#ffffff", "#bfe0ff", "#ffe9a8")):
    out = []
    for _ in range(count):
        x, y = r.uniform(18, 462), r.uniform(16, ymax)
        rad = r.uniform(0.9, 2.6)
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rad)}" fill="{r.choice(colors)}" opacity="{n(r.uniform(0.35,0.95))}"/>')
    for _ in range(5):
        out.append(sparkle(r.uniform(40, 440), r.uniform(30, ymax * 0.7), r.uniform(6, 12), "#ffe9a8", 0.75))
    return "".join(out)


def mountains(r, base_y, height, fill, opacity=1, snow=None):
    peaks = []
    x = -20
    peaks.append((x, base_y))
    while x < 500:
        x += r.uniform(55, 105)
        peaks.append((x, base_y - r.uniform(height * 0.45, height)))
        x += r.uniform(45, 85)
        peaks.append((min(x, 500), base_y - r.uniform(4, height * 0.22)))
    d = "M" + " L".join(f"{n(a)} {n(b)}" for a, b in peaks) + " L500 490 L-20 490Z"
    out = f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>'
    if snow:
        for (x, y) in peaks[1:-1:2]:
            out += (f'<path d="M{n(x-17)} {n(y+24)} L{n(x)} {n(y)} L{n(x+17)} {n(y+24)} '
                    f'L{n(x+7)} {n(y+17)} L{n(x)} {n(y+25)} L{n(x-8)} {n(y+16)}Z" fill="{snow}" opacity="0.92"/>')
    return out


def hills(y, fill, amp=34, opacity=1):
    return (f'<path d="M-10 {n(y+amp)} Q110 {n(y-amp)} 240 {n(y+8)} T490 {n(y-amp*0.4)} '
            f'L490 490 L-10 490Z" fill="{fill}" opacity="{opacity}"/>')


def sun_disc(cx, cy, rad, c1, c2, rays=0, ray_color=None):
    out = f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(rad*1.9)}" fill="{c2}" opacity="0.22"/>'
    out += f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(rad*1.35)}" fill="{c2}" opacity="0.3"/>'
    if rays:
        for i in range(rays):
            a = math.radians(i * 360 / rays)
            x1, y1 = cx + rad*1.22*math.cos(a), cy + rad*1.22*math.sin(a)
            x2, y2 = cx + rad*1.62*math.cos(a), cy + rad*1.62*math.sin(a)
            out += (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" '
                    f'stroke="{ray_color or c2}" stroke-width="{n(rad*0.16)}" stroke-linecap="round" opacity="0.85"/>')
    out += (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(rad)}" fill="{c1}"/>'
            f'<circle cx="{n(cx-rad*0.3)}" cy="{n(cy-rad*0.32)}" r="{n(rad*0.34)}" fill="#ffffff" opacity="0.55"/>')
    return out


def moon_disc(cx, cy, rad, fill="#f4ecd2", shadow="#101827"):
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(rad*1.8)}" fill="{fill}" opacity="0.16"/>'
            f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(rad)}" fill="{fill}"/>'
            f'<circle cx="{n(cx+rad*0.42)}" cy="{n(cy-rad*0.24)}" r="{n(rad*0.86)}" fill="{shadow}" opacity="0.92"/>')


# ---------------------------------------------------------------- backgrounds
# name: (sky top/mid/bottom, accent, far layer, near layer, motif)
BACKGROUNDS = {
    "aurora":    (("#06182e", "#0a2e4a", "#101827"), "#5ff2c0", "#173a52", "#0c2233", "aurora"),
    "autumn":    (("#1c2140", "#5c2a3c", "#8a4a2b"), "#ffb35c", "#4a2c33", "#2c1c22", "autumn"),
    "canyon":    (("#241a3d", "#7a3b47", "#c96f3f"), "#ffb35c", "#8a4a3a", "#5c2e28", "canyon"),
    "cherry":    (("#1d2447", "#4a3566", "#7a4a72"), "#ffb7d5", "#3d2c52", "#241c38", "cherry"),
    "desert":    (("#1a1f45", "#6b3a5e", "#d98a4a"), "#ffd28a", "#a86a3f", "#7a4a2e", "desert"),
    "eclipse":   (("#050a1c", "#101a38", "#1c2447"), "#f5c451", "#1a2440", "#0d1526", "eclipse"),
    "forest":    (("#081c2c", "#0f3a3a", "#14503c"), "#7ce8b0", "#123c33", "#0a2822", "forest"),
    "lagoon":    (("#0a2a4a", "#14607a", "#1a9a8a"), "#8ef1ff", "#155e6e", "#0d3f4d", "lagoon"),
    "legend":    (("#141038", "#33256e", "#6b4a9a"), "#ffda77", "#2c2154", "#1a1438", "legend"),
    "meadow":    (("#16305c", "#2e6b8a", "#7ab86b"), "#ffe9a8", "#2e6b52", "#1c4a38", "meadow"),
    "moon":      (("#050d24", "#10224a", "#1e3560"), "#c2d8ff", "#1c2f52", "#101e38", "moon"),
    "mosaic":    (("#141038", "#2c2a6e", "#14506e"), "#69b7ff", "#241f52", "#171238", "mosaic"),
    "mountain":  (("#0d1e3d", "#2c4a7a", "#7a9ac4"), "#c2f4ff", "#33507a", "#1c3352", "mountain"),
    "nebula":    (("#0d0824", "#2c1452", "#521e6e"), "#d0a6ff", "#241040", "#160a2e", "nebula"),
    "neoncity":  (("#070d24", "#141c47", "#2c1e5e"), "#ff679e", "#1a2152", "#0d1233", "neoncity"),
    "night":     (("#04091c", "#0a1838", "#14264d"), "#91cfff", "#14264d", "#0a1830", "night"),
    "oceanfloor":(("#04182e", "#073a5c", "#0a5e7a"), "#45d1c5", "#0a4460", "#062c42", "oceanfloor"),
    "rain":      (("#101c33", "#243a57", "#3a5a7a"), "#91cfff", "#243a57", "#16263c", "rain"),
    "royal":     (("#1c1038", "#3d1e5e", "#6e2a52"), "#ffda77", "#332052", "#201438", "royal"),
    "sea":       (("#0a2452", "#14609a", "#1a9ac4"), "#8ef1ff", "#14607a", "#0d4460", "sea"),
    "space":     (("#03061a", "#0a1030", "#1a1e4d"), "#82a4ff", "#141c42", "#0a1030", "space"),
    "sunset":    (("#241448", "#7a2e5e", "#e07840"), "#ffc35c", "#4a2c52", "#2c1c38", "sunset"),
    "temple":    (("#101c3d", "#2c3a6e", "#7a5a7a"), "#ffda77", "#2c2c52", "#1a1c38", "temple"),
    "volcano":   (("#160d24", "#3d1c33", "#7a2e2e"), "#ff8a5c", "#3d2438", "#241420", "volcano"),
    "winter":    (("#10264d", "#2c5282", "#8ab8d8"), "#c2f4ff", "#3a648f", "#24456b", "winter"),
}


def aurora_ribbons(r, colors):
    out = ""
    for i, c in enumerate(colors):
        y = 66 + i * 42
        d = (f"M-20 {n(y+58)} C110 {n(y-38)} 210 {n(y+86)} 330 {n(y+6)} "
             f"C410 {n(y-44)} 460 {n(y+10)} 500 {n(y-22)} L500 {n(y+34)} "
             f"C420 {n(y+72)} 350 {n(y+58)} 260 {n(y+104)} C160 {n(y+150)} 60 {n(y+112)} -20 {n(y+128)}Z")
        out += f'<path d="{d}" fill="{c}" opacity="{n(0.34 - i*0.07)}"/>'
    return out


def city(r, base_y, fill, win_colors, neon=False, step=26):
    out, x = "", -6
    while x < 486:
        w = r.uniform(34, 62)
        h = r.uniform(90, 230)
        out += f'<rect x="{n(x)}" y="{n(base_y-h)}" width="{n(w)}" height="{n(h)}" fill="{fill}"/>'
        if neon:
            out += (f'<rect x="{n(x)}" y="{n(base_y-h)}" width="{n(w)}" height="4" '
                    f'fill="{r.choice(win_colors)}" opacity="0.95"/>')
        wins = {}
        for wy in range(int(base_y - h + 14), int(base_y - 12), step):
            for wx in range(int(x + 7), int(x + w - 8), 19):
                if r.random() < 0.55:
                    wins.setdefault(r.choice(win_colors), []).append(f"M{wx} {wy}h7v10h-7Z")
        for c, ds in wins.items():
            out += f'<path d="{" ".join(ds)}" fill="{c}" opacity="0.9"/>'
        x += w + r.uniform(3, 10)
    return out


def palm(x, y, s, fill):
    out = f'<path d="M{n(x)} {n(y)} Q{n(x+s*0.16)} {n(y-s*0.62)} {n(x+s*0.42)} {n(y-s*0.98)}" stroke="{fill}" stroke-width="{n(s*0.11)}" fill="none" stroke-linecap="round"/>'
    tx, ty = x + s*0.42, y - s*0.98
    for ang in (-168, -128, -88, -48, -12):
        a = math.radians(ang)
        ex, ey = tx + s*0.72*math.cos(a), ty + s*0.5*math.sin(a) + s*0.22
        mx, my = tx + s*0.42*math.cos(a), ty + s*0.42*math.sin(a) - s*0.14
        out += (f'<path d="M{n(tx)} {n(ty)} Q{n(mx)} {n(my)} {n(ex)} {n(ey)}" stroke="{fill}" '
                f'stroke-width="{n(s*0.075)}" fill="none" stroke-linecap="round"/>')
    return out


def pagoda(cx, base_y, s, fill, accent):
    out = ""
    tiers = [(1.0, 0.0), (0.78, 0.52), (0.56, 1.0)]
    for w, lift in tiers:
        y = base_y - s * lift
        out += f'<rect x="{n(cx-s*w*0.34)}" y="{n(y-s*0.42)}" width="{n(s*w*0.68)}" height="{n(s*0.44)}" fill="{fill}"/>'
        out += (f'<path d="M{n(cx-s*w*0.62)} {n(y-s*0.4)} Q{n(cx)} {n(y-s*0.78)} {n(cx+s*w*0.62)} {n(y-s*0.4)} '
                f'L{n(cx+s*w*0.44)} {n(y-s*0.34)} L{n(cx-s*w*0.44)} {n(y-s*0.34)}Z" fill="{accent}"/>')
        out += f'<rect x="{n(cx-7)}" y="{n(y-s*0.32)}" width="14" height="{n(s*0.26)}" rx="6" fill="#ffd28a"/>'
    out += f'<line x1="{n(cx)}" y1="{n(base_y-s*1.72)}" x2="{n(cx)}" y2="{n(base_y-s*2.02)}" stroke="{accent}" stroke-width="5" stroke-linecap="round"/>'
    out += f'<circle cx="{n(cx)}" cy="{n(base_y-s*2.08)}" r="7" fill="{accent}"/>'
    return out


def castle(cx, base_y, s, fill, accent):
    out = f'<rect x="{n(cx-s*0.62)}" y="{n(base_y-s*0.72)}" width="{n(s*1.24)}" height="{n(s*0.72)}" fill="{fill}"/>'
    for dx, h in ((-0.62, 1.15), (0.38, 1.15), (-0.14, 1.5)):
        out += f'<rect x="{n(cx+s*dx)}" y="{n(base_y-s*h)}" width="{n(s*0.26)}" height="{n(s*h)}" fill="{fill}"/>'
        out += (f'<polygon points="{pts([(cx+s*dx-s*0.05, base_y-s*h),(cx+s*dx+s*0.13, base_y-s*(h+0.42)),(cx+s*dx+s*0.31, base_y-s*h)])}" fill="{accent}"/>')
    out += f'<path d="M{n(cx-16)} {n(base_y)} L{n(cx-16)} {n(base_y-44)} Q{n(cx)} {n(base_y-62)} {n(cx+16)} {n(base_y-44)} L{n(cx+16)} {n(base_y)}Z" fill="#ffd28a"/>'
    for dx in (-0.5, 0.5, 0.0):
        out += f'<rect x="{n(cx+s*dx-6)}" y="{n(base_y-s*0.62)}" width="12" height="20" rx="6" fill="#ffd28a"/>'
    return out


def crown_shape(cx, cy, s, fill):
    p = [(cx-s, cy+s*0.62), (cx-s*0.92, cy-s*0.5), (cx-s*0.42, cy+s*0.05),
         (cx, cy-s*0.85), (cx+s*0.42, cy+s*0.05), (cx+s*0.92, cy-s*0.5), (cx+s, cy+s*0.62)]
    out = f'<polygon points="{pts(p)}" fill="{fill}"/>'
    out += f'<rect x="{n(cx-s)}" y="{n(cy+s*0.62)}" width="{n(2*s)}" height="{n(s*0.3)}" rx="{n(s*0.12)}" fill="{fill}"/>'
    for dx, dy in ((-0.92, -0.62), (0, -0.98), (0.92, -0.62)):
        out += f'<circle cx="{n(cx+s*dx)}" cy="{n(cy+s*dy)}" r="{n(s*0.15)}" fill="{fill}"/>'
    return out


def make_background(name):
    code = f"background_{name}"
    sky, accent, far, near, motif = BACKGROUNDS[name]
    r = rng(code)
    body = f'<rect width="480" height="480" fill="url(#glow)"/>'
    dark_sky = motif in ("aurora", "eclipse", "moon", "nebula", "night", "space", "neoncity", "legend", "royal", "temple", "volcano", "winter", "forest", "cherry", "mosaic")
    if dark_sky:
        body += starfield(r, 46, 360)
    # celestial body / sky motif
    if motif == "aurora":
        body += aurora_ribbons(r, ["#5ff2c0", "#45d1c5", "#82a4ff", "#d0a6ff"])
        body += moon_disc(392, 86, 30, "#eef6ff", "#0a2e4a")
    elif motif == "eclipse":
        body += sun_disc(240, 178, 74, "#101827", "#f5c451")
        body += f'<circle cx="240" cy="178" r="76" fill="#0a1020"/>'
        body += f'<circle cx="240" cy="178" r="76" fill="none" stroke="#ffe9a8" stroke-width="5"/>'
        for i in range(12):
            a = math.radians(i * 30 + 8)
            body += (f'<line x1="{n(240+86*math.cos(a))}" y1="{n(178+86*math.sin(a))}" '
                     f'x2="{n(240+r.uniform(118,150)*math.cos(a))}" y2="{n(178+r.uniform(118,150)*math.sin(a))}" '
                     'stroke="#f5c451" stroke-width="4" stroke-linecap="round" opacity="0.75"/>')
    elif motif in ("moon", "night"):
        body += moon_disc(330 if motif == "moon" else 356, 118, 58 if motif == "moon" else 44, "#f7efD2".lower(), sky[1])
        body += sparkle(120, 96, 15, "#ffe9a8")
    elif motif == "nebula":
        for (x, y, rad, c) in [(150, 150, 130, "#bd8bff"), (330, 120, 110, "#ff679e"),
                               (250, 250, 150, "#45d1c5"), (380, 300, 90, "#82a4ff"), (110, 320, 85, "#d0a6ff")]:
            body += f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}" opacity="0.13"/>'
        body += starfield(r, 70, 460)
    elif motif == "space":
        body += f'<circle cx="348" cy="150" r="66" fill="#3a5ac4"/>'
        body += f'<path d="M286 128 Q340 96 402 132 Q356 158 300 152Z" fill="#69b7ff" opacity="0.8"/>'
        body += f'<path d="M292 186 Q348 158 404 184 Q352 214 306 204Z" fill="#7ce8b0" opacity="0.65"/>'
        body += f'<ellipse cx="348" cy="168" rx="118" ry="26" fill="none" stroke="#ffda77" stroke-width="9" opacity="0.85" transform="rotate(-14 348 168)"/>'
        body += f'<circle cx="112" cy="330" r="30" fill="#8a5ac4"/><circle cx="102" cy="320" r="9" fill="#d0a6ff" opacity="0.8"/>'
        body += starfield(r, 60, 460)
    elif motif == "mosaic":
        palette = ["#69b7ff", "#45d1c5", "#f5c451", "#ff679e", "#bd8bff", "#7ce8b0", "#91cfff"]
        for row in range(9):
            for col in range(9):
                x, y = 26 + col * 49, 24 + row * 49
                if r.random() < 0.7:
                    body += (f'<rect x="{x}" y="{y}" width="42" height="42" rx="{r.choice([4,10,21])}" '
                             f'fill="{r.choice(palette)}" opacity="{n(r.uniform(0.14,0.5))}" '
                             f'transform="rotate({r.choice([0,0,45])} {x+21} {y+21})"/>')
        body += sun_disc(240, 210, 62, "#ffe9a8", "#f5c451", rays=12)
    elif motif in ("sunset", "desert", "canyon", "autumn", "meadow", "sea", "lagoon", "mountain", "winter", "rain", "cherry", "forest"):
        sun_y = {"sunset": 268, "desert": 150, "canyon": 128, "autumn": 140, "meadow": 112,
                 "sea": 118, "lagoon": 104, "mountain": 104, "winter": 96, "rain": 0,
                 "cherry": 110, "forest": 0}[motif]
        if sun_y:
            body += sun_disc(240 if motif in ("sunset",) else 356, sun_y,
                             66 if motif == "sunset" else 42,
                             "#ffd28a" if motif != "winter" else "#eaf7ff", accent)
    # mid / ground layers per motif
    if motif == "neoncity":
        body += moon_disc(396, 82, 30, "#ffe3f2", sky[1])
        body += city(r, 452, "#141c47", ["#ff679e", "#45d1c5", "#ffe9a8", "#69b7ff"], neon=True, step=34)
        body += city(r, 480, "#070d24", ["#ff679e", "#8ef1ff", "#ffda77"], neon=True, step=30)
    elif motif == "oceanfloor":
        for i in range(5):
            body += f'<path d="{wave_path(46+i*34, 10, 150, i)}" fill="#8ef1ff" opacity="{n(0.1-i*0.014)}"/>'
        for i in range(6):
            x = 70 + i * 66
            body += (f'<polygon points="{pts([(x,0),(x+34,0),(x+86,330),(x+18,330)])}" fill="#c2f4ff" opacity="0.07"/>')
        body += hills(392, "#0a4460", 26)
        body += hills(430, "#062c42", 22)
        for x, c in [(70, "#ff8a7a"), (118, "#ff679e"), (372, "#ff9c8b"), (420, "#f5c451")]:
            for dx, h in ((-16, 52), (0, 78), (16, 58)):
                body += (f'<path d="M{n(x+dx)} 452 Q{n(x+dx-8)} {n(452-h*0.6)} {n(x+dx+4)} {n(452-h)}" '
                         f'stroke="{c}" stroke-width="11" fill="none" stroke-linecap="round"/>')
                body += f'<circle cx="{n(x+dx+4)}" cy="{n(452-h)}" r="9" fill="{c}"/>'
        for _ in range(26):
            body += (f'<circle cx="{n(r.uniform(30,450))}" cy="{n(r.uniform(60,420))}" r="{n(r.uniform(3,10))}" '
                     'fill="none" stroke="#c2f4ff" stroke-width="2" opacity="0.65"/>')
        body += ('<path d="M168 272 Q222 226 300 262 Q332 278 300 296 Q222 330 168 272Z" fill="#45d1c5"/>'
                 '<polygon points="296,262 348,228 340,278 348,326 296,296" fill="#2eb8a8"/>'
                 '<path d="M226 248 Q244 224 270 236 Q250 254 226 248Z" fill="#8ef1ff"/>'
                 '<circle cx="204" cy="268" r="6" fill="#062c42"/>'
                 '<path d="M232 252 Q220 278 232 304" fill="none" stroke="#0d6e66" stroke-width="5"/>')
    elif motif in ("sea", "lagoon"):
        body += mountains(r, 330, 74, far, 0.85)
        for i, (y, c, op) in enumerate([(318, "#1a9ac4", 0.95), (362, "#14609a", 0.96), (408, "#0d4460", 1)]):
            if motif == "lagoon":
                c = ["#1ac4b0", "#149a8a", "#0d6e66"][i]
            body += f'<path d="{wave_path(y, 15, 128)}" fill="{c}" opacity="{op}"/>'
            for _ in range(7):
                x = r.uniform(24, 440)
                body += (f'<path d="M{n(x)} {n(y+22+r.uniform(0,18))} q16 -9 32 0" stroke="#eaf7ff" '
                         'stroke-width="3.5" fill="none" stroke-linecap="round" opacity="0.75"/>')
        if motif == "lagoon":
            body += f'<ellipse cx="104" cy="442" rx="128" ry="34" fill="#e8cf9a"/>'
            body += palm(66, 448, 150, "#0d3f33")
            body += palm(140, 456, 112, "#14503c")
        else:
            body += ('<path d="M196 356 L284 356 L262 392 L218 392Z" fill="#5c3a28"/>'
                     '<line x1="240" y1="356" x2="240" y2="262" stroke="#3a2618" stroke-width="7" stroke-linecap="round"/>'
                     '<path d="M248 268 L248 348 L306 348Z" fill="#fff4dc"/>'
                     '<path d="M232 282 L232 348 L186 348Z" fill="#ffd28a"/>'
                     '<polygon points="240,262 240,240 268,251" fill="#ff679e"/>')
    elif motif == "desert":
        body += hills(320, "#c98a4f", 44)
        body += hills(386, "#a86a3f", 38)
        body += hills(440, "#7a4a2e", 26)
        for x, s in [(84, 96), (398, 78)]:
            body += (f'<path d="M{n(x)} 452 L{n(x)} {n(452-s)}" stroke="#1e6b4a" stroke-width="20" stroke-linecap="round"/>'
                     f'<path d="M{n(x)} {n(452-s*0.62)} L{n(x-30)} {n(452-s*0.62)} L{n(x-30)} {n(452-s*0.88)}" stroke="#1e6b4a" stroke-width="15" fill="none" stroke-linecap="round"/>'
                     f'<path d="M{n(x)} {n(452-s*0.45)} L{n(x+30)} {n(452-s*0.45)} L{n(x+30)} {n(452-s*0.74)}" stroke="#1e6b4a" stroke-width="15" fill="none" stroke-linecap="round"/>')
        body += ('<polygon points="168,404 240,300 312,404" fill="#8a5a33"/>'
                 '<polygon points="240,300 312,404 240,404" fill="#6e4526"/>'
                 '<polygon points="316,404 366,338 416,404" fill="#7a4e2c"/>')
    elif motif == "canyon":
        for i, (y, c) in enumerate([(252, "#a85a44"), (302, "#8a4a3a"), (352, "#6e382e"), (404, "#52281f")]):
            body += (f'<path d="M-10 {y} L120 {y-26-i*4} L210 {y+18} L330 {y-30} L490 {y-8} L490 490 L-10 490Z" fill="{c}"/>')
            body += f'<path d="M-10 {y+16} L490 {y-2}" stroke="#e8a06b" stroke-width="4" opacity="0.5"/>'
        body += f'<path d="M222 490 Q238 436 234 398 Q250 436 260 490Z" fill="#45b8d1" opacity="0.85"/>'
        body += ('<path d="M96 150 q16 -14 32 0 M132 132 q13 -11 26 0" stroke="#2c1c22" '
                 'stroke-width="4" fill="none" stroke-linecap="round"/>')
    elif motif == "volcano":
        body += mountains(r, 408, 92, "#2c1c33")
        body += ('<path d="M92 452 L196 196 Q240 176 284 196 L388 452Z" fill="#3d2438"/>'
                 '<path d="M196 196 Q240 176 284 196 L268 226 Q240 240 212 226Z" fill="#ff7a3c"/>'
                 '<path d="M228 222 Q222 300 238 368 Q246 300 254 224 Q240 236 228 222Z" fill="#ff9c3c"/>'
                 '<path d="M196 210 Q176 286 188 356 Q202 290 212 224Z" fill="#e85c2e" opacity="0.9"/>'
                 '<path d="M284 210 Q304 286 292 356 Q278 290 268 224Z" fill="#e85c2e" opacity="0.9"/>')
        for _ in range(30):
            body += f'<circle cx="{n(r.uniform(150,330))}" cy="{n(r.uniform(70,220))}" r="{n(r.uniform(2,6))}" fill="#ffb35c" opacity="{n(r.uniform(0.5,1))}"/>'
        body += hills(440, "#241420", 24)
    elif motif == "temple":
        body += mountains(r, 392, 130, far, 0.9)
        body += hills(420, near, 30)
        body += pagoda(240, 448, 150, "#241c3d", "#c94a5e")
        for x in (66, 414):
            body += round_tree(x, 452, 104, "#1a1430", "#e88ab0")
        for _ in range(18):
            body += f'<circle cx="{n(r.uniform(24,456))}" cy="{n(r.uniform(120,420))}" r="{n(r.uniform(3,6))}" fill="#ffb7d5" opacity="0.8"/>'
    elif motif == "legend":
        for i in range(12):
            a = math.radians(i * 30)
            body += (f'<polygon points="{pts([(240,240),(240+330*math.cos(a-0.07),240+330*math.sin(a-0.07)),(240+330*math.cos(a+0.07),240+330*math.sin(a+0.07))])}" fill="#ffda77" opacity="0.1"/>')
        body += sun_disc(240, 168, 46, "#ffe9a8", "#f5c451", rays=8)
        body += mountains(r, 420, 110, far)
        body += hills(438, near, 26)
        body += castle(240, 452, 150, "#241a4d", "#7a4a9a")
        body += star(240, 96, 20, "#ffda77")
    elif motif == "royal":
        for x in (58, 422):
            body += f'<rect x="{x-24}" y="70" width="48" height="330" rx="10" fill="#3d245e"/>'
            body += f'<rect x="{x-32}" y="52" width="64" height="26" rx="8" fill="url(#gold)"/>'
            body += f'<rect x="{x-32}" y="396" width="64" height="26" rx="8" fill="url(#gold)"/>'
        body += '<path d="M58 70 Q240 150 422 70 L422 30 L58 30Z" fill="#5e1e42"/>'
        body += '<path d="M58 400 L422 400 L462 480 L18 480Z" fill="#7a2347"/>'
        body += '<path d="M150 400 L330 400 L372 480 L108 480Z" fill="#a12c55"/>'
        body += crown_shape(240, 232, 104, "url(#gold)")
        for dx, c in ((-52, "#ff5874"), (0, "#45d1c5"), (52, "#bd8bff")):
            body += f'<circle cx="{240+dx}" cy="268" r="13" fill="{c}"/>'
        body += sparkle(128, 180, 16, "#ffe9a8") + sparkle(356, 160, 13, "#ffe9a8")
    elif motif == "mosaic":
        body += hills(428, near, 24, 0.92)
    elif motif in ("nebula", "space", "eclipse"):
        body += mountains(r, 452, 86, near)
        body += hills(452, "#0a1024", 20)
    else:
        snow = "#eaf7ff" if motif in ("mountain", "winter") else None
        body += mountains(r, 398, 150 if motif in ("mountain", "winter") else 104, far, 0.95, snow=snow)
        body += hills(424, near, 34)
        if motif == "forest":
            for x, s in [(46, 150), (104, 112), (376, 126), (434, 164), (160, 84), (322, 88)]:
                body += pine(x, 458, s, "#07231c")
            body += moon_disc(102, 92, 34, "#eef6ff", sky[1])
            for _ in range(22):
                body += f'<circle cx="{n(r.uniform(30,450))}" cy="{n(r.uniform(280,440))}" r="{n(r.uniform(2,4.5))}" fill="#ffe98a" opacity="{n(r.uniform(0.5,1))}"/>'
        elif motif == "autumn":
            for x, s, c in [(76, 132, "#c95c2e"), (150, 96, "#e08a3c"), (336, 104, "#b84a3a"), (412, 140, "#d97a35")]:
                body += round_tree(x, 456, s, "#2c1a14", c)
            for _ in range(30):
                body += leaf(r.uniform(24, 456), r.uniform(90, 440), r.uniform(7, 13),
                             r.choice(["#ffb35c", "#e07840", "#c94a3a", "#f5c451"]), r.uniform(0, 360), 0.9)
        elif motif == "cherry":
            body += ('<path d="M-10 66 Q150 30 300 84 Q400 118 490 84" stroke="#241430" stroke-width="17" fill="none" stroke-linecap="round"/>'
                     '<path d="M120 52 Q190 110 250 122" stroke="#241430" stroke-width="11" fill="none" stroke-linecap="round"/>')
            for _ in range(46):
                x = r.uniform(6, 474)
                y = 52 + 44 * math.sin(x / 150) + r.uniform(-26, 40)
                body += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r.uniform(10,24))}" fill="{r.choice(["#ffb7d5","#ff9cc4","#ffd3e6"])}" opacity="{n(r.uniform(0.65,0.95))}"/>'
            for _ in range(30):
                body += f'<ellipse cx="{n(r.uniform(20,460))}" cy="{n(r.uniform(150,450))}" rx="{n(r.uniform(5,9))}" ry="{n(r.uniform(3,5))}" fill="#ffb7d5" opacity="0.85" transform="rotate({n(r.uniform(0,180))} 240 300)"/>'
            body += round_tree(240, 458, 120, "#1c1226", "#e88ab0")
        elif motif == "meadow":
            for _ in range(34):
                x, y = r.uniform(18, 462), r.uniform(392, 468)
                c = r.choice(["#ff9cc4", "#ffe98a", "#ffffff", "#bd8bff", "#ff9c8b"])
                for k in range(5):
                    a = math.radians(k * 72)
                    body += f'<circle cx="{n(x+6*math.cos(a))}" cy="{n(y+6*math.sin(a))}" r="5" fill="{c}"/>'
                body += f'<circle cx="{n(x)}" cy="{n(y)}" r="3.6" fill="#f5c451"/>'
            body += round_tree(72, 448, 116, "#17351f", "#2e8a52")
            body += ('<path d="M120 132 q14 -12 28 0 M162 112 q11 -10 22 0" stroke="#16305c" stroke-width="4" fill="none" stroke-linecap="round"/>')
        elif motif == "rain":
            for (x, y, s) in [(120, 104, 62), (252, 82, 76), (382, 108, 58)]:
                body += (f'<ellipse cx="{x}" cy="{y}" rx="{s}" ry="{n(s*0.42)}" fill="#2c4460"/>'
                         f'<ellipse cx="{x-24}" cy="{y+12}" rx="{n(s*0.62)}" ry="{n(s*0.36)}" fill="#243a57"/>'
                         f'<ellipse cx="{x+28}" cy="{y+12}" rx="{n(s*0.58)}" ry="{n(s*0.34)}" fill="#334e6e"/>')
            for _ in range(64):
                x, y = r.uniform(14, 466), r.uniform(140, 440)
                body += (f'<line x1="{n(x)}" y1="{n(y)}" x2="{n(x-9)}" y2="{n(y+30)}" stroke="#bfe0ff" '
                         f'stroke-width="3" stroke-linecap="round" opacity="{n(r.uniform(0.4,0.9))}"/>')
            for _ in range(10):
                x, y = r.uniform(40, 440), r.uniform(428, 466)
                body += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r.uniform(16,34))}" ry="5" fill="none" stroke="#91cfff" stroke-width="2.5" opacity="0.7"/>'
        elif motif == "winter":
            for x, s in [(58, 128), (420, 142), (128, 88), (356, 92)]:
                body += pine(x, 460, s, "#173a52")
                body += pine(x, 460 - s * 0.52, s * 0.52, "#eaf7ff")
            body += hills(448, "#dceefb", 20)
            for _ in range(70):
                body += f'<circle cx="{n(r.uniform(14,466))}" cy="{n(r.uniform(16,452))}" r="{n(r.uniform(1.8,4.6))}" fill="#ffffff" opacity="{n(r.uniform(0.5,1))}"/>'
        elif motif == "mountain":
            body += ('<path d="M226 452 Q236 404 240 368 Q246 404 256 452Z" fill="#7ab8d8" opacity="0.8"/>')
            for x, s in [(52, 104), (428, 116)]:
                body += pine(x, 458, s, "#12283f")
        elif motif in ("moon", "night", "aurora"):
            for x, s in [(52, 118), (116, 84), (372, 92), (432, 130)]:
                body += pine(x, 460, s, "#081426")
            if motif == "moon":
                body += f'<ellipse cx="240" cy="448" rx="150" ry="20" fill="#c2d8ff" opacity="0.22"/>'
        elif motif == "sunset":
            for x, s in [(56, 112), (424, 122)]:
                body += pine(x, 458, s, "#1c1226")
            body += ('<path d="M96 168 q15 -13 30 0 M140 146 q12 -10 24 0 M330 150 q13 -11 26 0" '
                     'stroke="#241448" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    return svg_wrap(code, base_defs(sky, accent), body)


# ---------------------------------------------------------------- effects
EFFECTS = {
    "aurora":    (["#5ff2c0", "#45d1c5", "#82a4ff", "#d0a6ff"], "aurora"),
    "bubbles":   (["#8ef1ff", "#c2f4ff", "#69b7ff", "#ffffff"], "bubbles"),
    "comets":    (["#ffe9a8", "#8ef1ff", "#ffffff", "#91cfff"], "comets"),
    "confetti":  (["#ff679e", "#f5c451", "#45d1c5", "#bd8bff", "#7ce8b0"], "confetti"),
    "cosmic":    (["#bd8bff", "#ff679e", "#69b7ff", "#ffe9a8"], "cosmic"),
    "crystal":   (["#8ef1ff", "#bd8bff", "#c2f4ff", "#82a4ff"], "crystal"),
    "electric":  (["#8ef1ff", "#69b7ff", "#ffffff", "#c2f4ff"], "electric"),
    "embers":    (["#ffb35c", "#ff7a3c", "#ffe98a", "#e85c2e"], "embers"),
    "fire":      (["#ff7a3c", "#ffb35c", "#ffe98a", "#e84a2e"], "fire"),
    "galaxy":    (["#bd8bff", "#69b7ff", "#ff9cc4", "#ffffff"], "galaxy"),
    "glitter":   (["#ffe9a8", "#f5c451", "#ffffff", "#ffb7d5"], "glitter"),
    "hearts":    (["#ff679e", "#ff5874", "#ffb7d5", "#ff9cc4"], "hearts"),
    "leaves":    (["#7ce8b0", "#ffb35c", "#e07840", "#a8f4cf"], "leaves"),
    "lightning_gold": (["#ffe9a8", "#f5c451", "#ffffff", "#ffb35c"], "lightning"),
    "matrix":    (["#4ade80", "#22c55e", "#a8f4cf", "#16a34a"], "matrix"),
    "mist":      (["#c2d8ff", "#e6f0ff", "#91cfff", "#ffffff"], "mist"),
    "petals":    (["#ffb7d5", "#ff9cc4", "#ffd3e6", "#ffffff"], "petals"),
    "phoenix":   (["#ff7a3c", "#f5c451", "#ff5874", "#ffe98a"], "phoenix"),
    "prism":     (["#ff5874", "#ffb35c", "#ffe98a", "#7ce8b0", "#69b7ff", "#bd8bff"], "prism"),
    "rain":      (["#91cfff", "#bfe0ff", "#69b7ff", "#ffffff"], "rain"),
    "rays":      (["#ffe9a8", "#f5c451", "#fff4dc", "#ffb35c"], "rays"),
    "snow":      (["#ffffff", "#c2f4ff", "#eaf7ff", "#91cfff"], "snow"),
    "stars":     (["#ffe9a8", "#ffffff", "#91cfff", "#ffb7d5"], "stars"),
    "vortex":    (["#45d1c5", "#69b7ff", "#bd8bff", "#8ef1ff"], "vortex"),
    "waves":     (["#45d1c5", "#1a9ac4", "#8ef1ff", "#14609a"], "waves"),
}


def snowflake(cx, cy, s, fill, opacity=0.95):
    d = ""
    for k in range(6):
        a = math.radians(k * 60)
        d += f"M{n(cx)} {n(cy)} L{n(cx+s*math.cos(a))} {n(cy+s*math.sin(a))} "
        for t in (0.55, 0.8):
            bx, by = cx + s*t*math.cos(a), cy + s*t*math.sin(a)
            for da in (-38, 38):
                aa = a + math.radians(da)
                d += f"M{n(bx)} {n(by)} L{n(bx+s*0.3*math.cos(aa))} {n(by+s*0.3*math.sin(aa))} "
    return (f'<path d="{d}" stroke="{fill}" stroke-width="{n(max(2, s*0.13))}" '
            f'stroke-linecap="round" fill="none" opacity="{opacity}"/>')


def shard(cx, cy, s, fill, rot=0, opacity=0.92):
    p = [(0, -s), (s*0.42, -s*0.18), (s*0.3, s*0.85), (0, s), (-s*0.3, s*0.85), (-s*0.42, -s*0.18)]
    return (f'<polygon points="{pts(p)}" fill="{fill}" opacity="{opacity}" '
            f'transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>'
            f'<polygon points="{pts([(0,-s),(s*0.42,-s*0.18),(0,s*0.2)])}" fill="#ffffff" opacity="0.4" '
            f'transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>')


def make_effect(name):
    code = f"effect_{name}"
    palette, kind = EFFECTS[name]
    r = rng(code)
    sky = ("#0a1226", "#101827", "#16233d")
    body = f'<rect width="480" height="480" fill="url(#glow)"/>'
    body += f'<circle cx="240" cy="240" r="168" fill="{palette[0]}" opacity="0.07"/>'
    body += f'<circle cx="240" cy="240" r="168" fill="none" stroke="{palette[0]}" stroke-opacity="0.22" stroke-width="2" stroke-dasharray="3 9"/>'
    if kind == "aurora":
        body += aurora_ribbons(r, palette)
        body += starfield(r, 40, 460)
        body += hills(438, "#0a1a2c", 26)
        for x, s in [(58, 104), (422, 116)]:
            body += pine(x, 458, s, "#061222")
    elif kind == "bubbles":
        for _ in range(42):
            x, y, rad = r.uniform(30, 450), r.uniform(30, 450), r.uniform(7, 42)
            c = r.choice(palette)
            body += (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rad)}" fill="{c}" opacity="0.13"/>'
                     f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rad)}" fill="none" stroke="{c}" stroke-width="2.5" opacity="0.75"/>'
                     f'<circle cx="{n(x-rad*0.34)}" cy="{n(y-rad*0.38)}" r="{n(rad*0.2)}" fill="#ffffff" opacity="0.9"/>')
    elif kind == "comets":
        body += starfield(r, 56, 460)
        for (x, y, s, c) in [(330, 130, 30, "#ffe9a8"), (150, 250, 22, "#8ef1ff"), (370, 340, 18, "#ffffff"), (110, 96, 14, "#91cfff")]:
            for i in range(6):
                body += (f'<line x1="{n(x-i*7)}" y1="{n(y-i*5)}" x2="{n(x-118+i*13)}" y2="{n(y-84+i*10)}" '
                         f'stroke="{c}" stroke-width="{n(7-i)}" stroke-linecap="round" opacity="{n(0.75-i*0.1)}"/>')
            body += f'<circle cx="{x}" cy="{y}" r="{s*0.62}" fill="{c}" opacity="0.35"/>'
            body += f'<circle cx="{x}" cy="{y}" r="{s*0.36}" fill="#ffffff"/>'
            body += sparkle(x, y, s, c, 0.95)
    elif kind == "confetti":
        for _ in range(96):
            x, y, c = r.uniform(20, 460), r.uniform(20, 460), r.choice(palette)
            shape = r.random()
            if shape < 0.45:
                body += (f'<rect x="{n(x)}" y="{n(y)}" width="{n(r.uniform(9,20))}" height="{n(r.uniform(4,8))}" rx="2" '
                         f'fill="{c}" opacity="{n(r.uniform(0.7,1))}" transform="rotate({n(r.uniform(0,360))} {n(x)} {n(y)})"/>')
            elif shape < 0.75:
                body += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r.uniform(3.5,7))}" fill="{c}"/>'
            else:
                body += (f'<path d="M{n(x)} {n(y)} q12 -14 24 0 q-12 12 -24 0" fill="none" stroke="{c}" '
                         f'stroke-width="4" stroke-linecap="round" transform="rotate({n(r.uniform(0,360))} {n(x)} {n(y)})"/>')
        body += star(240, 240, 54, "#f5c451")
        body += star(240, 240, 34, "#ffe9a8")
    elif kind == "cosmic":
        for (x, y, rad, c) in [(150, 150, 120, "#bd8bff"), (340, 300, 130, "#ff679e"), (330, 120, 84, "#69b7ff")]:
            body += f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}" opacity="0.18"/>'
        body += starfield(r, 64, 460)
        body += f'<circle cx="240" cy="240" r="62" fill="#6e4ac4"/>'
        body += f'<path d="M182 220 Q240 188 298 224 Q244 252 192 242Z" fill="#bd8bff" opacity="0.9"/>'
        body += f'<path d="M190 268 Q240 244 292 266 Q242 292 200 284Z" fill="#45d1c5" opacity="0.75"/>'
        body += f'<ellipse cx="240" cy="256" rx="118" ry="27" fill="none" stroke="#ffda77" stroke-width="9" opacity="0.9" transform="rotate(-13 240 256)"/>'
        body += f'<circle cx="220" cy="218" r="15" fill="#ffffff" opacity="0.55"/>'
    elif kind == "crystal":
        body += starfield(r, 26, 400)
        for (x, y, s, rot, c) in [(240, 252, 128, 0, "#8ef1ff"), (152, 320, 84, -24, "#bd8bff"),
                                  (332, 322, 90, 22, "#82a4ff"), (196, 356, 58, -10, "#c2f4ff"),
                                  (292, 362, 62, 12, "#d0a6ff")]:
            body += shard(x, y, s, c, rot, 0.88)
        body += f'<ellipse cx="240" cy="428" rx="150" ry="22" fill="#8ef1ff" opacity="0.2"/>'
        for _ in range(16):
            body += sparkle(r.uniform(40, 440), r.uniform(40, 400), r.uniform(6, 13), "#ffffff", 0.85)
    elif kind in ("electric", "lightning"):
        body += starfield(r, 24, 420)
        main = "#8ef1ff" if kind == "electric" else "#f5c451"
        body += bolt(240, 240, 168, main, 0.28)
        body += bolt(240, 240, 142, main)
        body += bolt(240, 240, 104, "#ffffff", 0.92)
        for (x, y, s) in [(104, 130, 52), (382, 116, 44), (96, 356, 40), (390, 362, 56)]:
            body += bolt(x, y, s, r.choice(palette), 0.9)
        for _ in range(18):
            x, y = r.uniform(30, 450), r.uniform(30, 450)
            body += (f'<polyline points="{n(x)},{n(y)} {n(x+r.uniform(-26,26))},{n(y+r.uniform(16,34))} '
                     f'{n(x+r.uniform(-40,40))},{n(y+r.uniform(40,64))}" fill="none" stroke="{r.choice(palette)}" '
                     'stroke-width="2.5" opacity="0.65"/>')
    elif kind in ("embers", "fire"):
        if kind == "fire":
            body += flame(240, 262, 150, "#e84a2e", 0.92)
            body += flame(240, 282, 112, "#ff7a3c", 0.95)
            body += flame(240, 306, 72, "#ffb35c")
            body += flame(240, 330, 40, "#ffe98a")
            body += f'<ellipse cx="240" cy="424" rx="138" ry="24" fill="#ff7a3c" opacity="0.28"/>'
        else:
            body += flame(240, 330, 82, "#e85c2e", 0.55)
            body += flame(240, 348, 54, "#ffb35c", 0.7)
        for _ in range(64 if kind == "embers" else 40):
            x = 240 + r.gauss(0, 104)
            y = r.uniform(36, 446)
            body += (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r.uniform(2,7))}" fill="{r.choice(palette)}" '
                     f'opacity="{n(r.uniform(0.45,1))}"/>')
    elif kind == "galaxy":
        for arm in range(3):
            for i in range(38):
                t = i / 38
                a = arm * 2.09 + t * 4.4
                rad = 14 + t * 196
                x, y = 240 + rad * math.cos(a), 240 + rad * 0.72 * math.sin(a)
                body += (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(1.6+4.6*(1-t)+r.uniform(0,2))}" '
                         f'fill="{r.choice(palette)}" opacity="{n(r.uniform(0.5,1))}"/>')
        body += f'<circle cx="240" cy="240" r="52" fill="#ffe9a8" opacity="0.32"/>'
        body += f'<circle cx="240" cy="240" r="27" fill="#fff4dc"/>'
        body += starfield(r, 36, 460)
    elif kind == "glitter":
        for _ in range(90):
            x, y = r.uniform(22, 458), r.uniform(22, 458)
            if r.random() < 0.55:
                body += sparkle(x, y, r.uniform(6, 20), r.choice(palette), r.uniform(0.6, 1))
            else:
                body += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r.uniform(1.8,4.4))}" fill="{r.choice(palette)}"/>'
        body += sparkle(240, 240, 66, "#ffe9a8")
        body += sparkle(240, 240, 34, "#ffffff")
    elif kind == "hearts":
        for _ in range(34):
            body += heart(r.uniform(36, 444), r.uniform(36, 444), r.uniform(11, 30),
                          r.choice(palette), r.uniform(0.55, 0.95))
        body += heart(240, 246, 92, "#ff5874")
        body += heart(240, 240, 70, "#ff679e")
        body += f'<ellipse cx="202" cy="196" rx="26" ry="15" fill="#ffffff" opacity="0.55" transform="rotate(-28 202 196)"/>'
    elif kind == "leaves":
        for _ in range(34):
            body += leaf(r.uniform(26, 454), r.uniform(26, 454), r.uniform(13, 30),
                         r.choice(palette), r.uniform(0, 360), r.uniform(0.65, 1))
        body += ('<path d="M96 404 Q210 300 250 190 Q286 96 384 72" stroke="#7ce8b0" stroke-width="5" '
                 'fill="none" stroke-linecap="round" opacity="0.75" stroke-dasharray="2 12"/>')
    elif kind == "matrix":
        for col in range(13):
            x = 40 + col * 34
            length = r.randint(5, 11)
            top = r.uniform(-30, 190)
            for i in range(length):
                y = top + i * 32
                if 18 < y < 468:
                    c = "#d9ffe6" if i == length - 1 else r.choice(palette)
                    if r.random() < 0.5:
                        body += f'<rect x="{n(x-7)}" y="{n(y-9)}" width="14" height="18" rx="3" fill="none" stroke="{c}" stroke-width="2.4" opacity="{n(0.28+0.72*i/length)}"/>'
                    else:
                        body += (f'<path d="M{n(x-7)} {n(y)} h14 M{n(x)} {n(y-9)} v18 M{n(x-6)} {n(y+7)} l12 -14" '
                                 f'stroke="{c}" stroke-width="2.4" opacity="{n(0.28+0.72*i/length)}"/>')
    elif kind == "mist":
        body += moon_disc(356, 104, 40, "#eef6ff", sky[1])
        body += mountains(r, 420, 120, "#16263c")
        for i in range(9):
            y = 150 + i * 36
            for _ in range(4):
                x = r.uniform(20, 460)
                body += (f'<ellipse cx="{n(x)}" cy="{n(y+r.uniform(-10,10))}" rx="{n(r.uniform(78,150))}" '
                         f'ry="{n(r.uniform(17,30))}" fill="{r.choice(palette)}" opacity="{n(r.uniform(0.06,0.18))}"/>')
    elif kind == "petals":
        for _ in range(58):
            x, y, s = r.uniform(26, 454), r.uniform(26, 454), r.uniform(10, 24)
            body += (f'<path d="M0 {n(-s)} Q{n(s*0.85)} {n(-s*0.3)} {n(s*0.35)} {n(s*0.7)} Q0 {n(s)} {n(-s*0.35)} {n(s*0.7)} '
                     f'Q{n(-s*0.85)} {n(-s*0.3)} 0 {n(-s)}Z" fill="{r.choice(palette)}" opacity="{n(r.uniform(0.6,0.98))}" '
                     f'transform="translate({n(x)} {n(y)}) rotate({n(r.uniform(0,360))})"/>')
        for (x, y) in [(150, 170), (330, 300)]:
            for k in range(5):
                a = math.radians(k * 72 - 90)
                body += f'<circle cx="{n(x+30*math.cos(a))}" cy="{n(y+30*math.sin(a))}" r="27" fill="#ffb7d5" opacity="0.95"/>'
            body += f'<circle cx="{x}" cy="{y}" r="16" fill="#ffe98a"/>'
    elif kind == "phoenix":
        body += phoenix_shape(240, 238, 1.0)
        for _ in range(36):
            body += f'<circle cx="{n(240+r.gauss(0,120))}" cy="{n(r.uniform(60,440))}" r="{n(r.uniform(2,6))}" fill="{r.choice(palette)}" opacity="{n(r.uniform(0.5,1))}"/>'
    elif kind == "prism":
        body += shard(240, 238, 118, "#c2f4ff", 0, 0.5)
        body += ('<polygon points="240,120 342,330 138,330" fill="#eaf7ff" opacity="0.34"/>'
                 '<polygon points="240,120 342,330 240,330" fill="#ffffff" opacity="0.3"/>'
                 '<line x1="26" y1="196" x2="196" y2="232" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>')
        for i, c in enumerate(palette):
            body += (f'<polygon points="286,{238+i*15} 462,{196+i*34} 462,{226+i*34} 286,{252+i*15}" '
                     f'fill="{c}" opacity="0.82"/>')
        body += starfield(r, 22, 420)
    elif kind == "rain":
        for (x, y, s) in [(132, 96, 66), (310, 78, 80), (420, 112, 52)]:
            body += (f'<ellipse cx="{x}" cy="{y}" rx="{s}" ry="{n(s*0.42)}" fill="#243a57"/>'
                     f'<ellipse cx="{x-26}" cy="{y+13}" rx="{n(s*0.6)}" ry="{n(s*0.34)}" fill="#1c2f47"/>')
        for _ in range(84):
            x, y = r.uniform(14, 466), r.uniform(130, 446)
            body += (f'<line x1="{n(x)}" y1="{n(y)}" x2="{n(x-10)}" y2="{n(y+36)}" stroke="{r.choice(palette)}" '
                     f'stroke-width="3.4" stroke-linecap="round" opacity="{n(r.uniform(0.45,0.95))}"/>')
        for _ in range(8):
            x, y = r.uniform(56, 424), r.uniform(414, 448)
            body += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r.uniform(16,36))}" ry="5.5" fill="none" stroke="#91cfff" stroke-width="2.5" opacity="0.75"/>'
    elif kind == "rays":
        for i in range(16):
            a = math.radians(i * 22.5)
            body += (f'<polygon points="{pts([(240,240),(240+340*math.cos(a-0.055),240+340*math.sin(a-0.055)),(240+340*math.cos(a+0.055),240+340*math.sin(a+0.055))])}" '
                     f'fill="{palette[i % len(palette)]}" opacity="{n(0.16 if i % 2 else 0.3)}"/>')
        body += sun_disc(240, 240, 74, "#ffe9a8", "#f5c451", rays=12)
    elif kind == "snow":
        for _ in range(64):
            body += f'<circle cx="{n(r.uniform(16,464))}" cy="{n(r.uniform(16,464))}" r="{n(r.uniform(1.8,4.8))}" fill="#ffffff" opacity="{n(r.uniform(0.45,1))}"/>'
        for (x, y, s) in [(130, 140, 46), (348, 118, 36), (240, 262, 62), (118, 368, 34), (366, 356, 48), (240, 96, 26)]:
            body += snowflake(x, y, s, r.choice(palette))
        body += hills(452, "#dceefb", 18)
    elif kind == "stars":
        body += starfield(r, 54, 460)
        for _ in range(30):
            body += star(r.uniform(30, 450), r.uniform(30, 450), r.uniform(8, 22),
                         r.choice(palette), r.uniform(0.6, 1), r.uniform(0, 72))
        body += star(240, 240, 72, "#f5c451")
        body += star(240, 240, 50, "#ffe9a8")
        body += moon_disc(388, 92, 32, "#f7efd2", sky[1])
    elif kind == "vortex":
        for arm in range(4):
            d = ""
            for i in range(41):
                t = i / 40
                a = arm * math.pi / 2 + t * 5.2
                rad = 16 + t * 202
                x, y = 240 + rad * math.cos(a), 240 + rad * math.sin(a)
                d += ("M" if i == 0 else " L") + f"{n(x)} {n(y)}"
            body += (f'<path d="{d}" fill="none" stroke="{palette[arm % len(palette)]}" '
                     f'stroke-width="{n(13-arm*1.6)}" stroke-linecap="round" opacity="0.8"/>')
        body += f'<circle cx="240" cy="240" r="34" fill="#0a1226"/>'
        body += f'<circle cx="240" cy="240" r="34" fill="none" stroke="#8ef1ff" stroke-width="4"/>'
        body += sparkle(240, 240, 20, "#ffffff")
    elif kind == "waves":
        for i, (y, c) in enumerate([(128, "#14609a"), (196, "#1a9ac4"), (264, "#45d1c5"), (332, "#149a8a"), (400, "#0d5e7a")]):
            body += f'<path d="{wave_path(y, 20, 150)}" fill="{c}" opacity="{n(0.55+i*0.11)}"/>'
            for _ in range(6):
                x = r.uniform(24, 420)
                body += (f'<path d="M{n(x)} {n(y+16)} q17 -10 34 0" stroke="#eaf7ff" stroke-width="4" '
                         'fill="none" stroke-linecap="round" opacity="0.8"/>')
        body += sun_disc(376, 92, 36, "#ffe9a8", "#f5c451")
    return svg_wrap(code, base_defs(sky, palette[0]), body)


def phoenix_shape(cx, cy, scale):
    s = scale
    def T(x, y):
        return f"{n(cx+x*s)} {n(cy+y*s)}"
    out = ""
    for side in (-1, 1):
        for i, (dx, dy, c) in enumerate([(150, -108, "#e84a2e"), (132, -52, "#ff7a3c"), (104, 2, "#ffb35c")]):
            out += (f'<path d="M{T(side*18, 6)} Q{T(side*dx*0.55, dy-44)} {T(side*dx, dy)} '
                    f'Q{T(side*dx*0.62, dy+40)} {T(side*30, 44)}Z" fill="{c}" opacity="{n(0.92-i*0.08)}"/>')
    for dx, c in ((-42, "#ff5874"), (-14, "#ff7a3c"), (14, "#ffb35c"), (42, "#f5c451")):
        out += (f'<path d="M{T(dx*0.4, 66)} Q{T(dx, 128)} {T(dx*1.5, 168)} Q{T(dx*0.5, 150)} {T(dx*0.15, 92)}Z" fill="{c}"/>')
    out += f'<path d="M{T(0,-84)} Q{T(34,-30)} {T(26,34)} Q{T(18,82)} {T(0,96)} Q{T(-18,82)} {T(-26,34)} Q{T(-34,-30)} {T(0,-84)}Z" fill="#ffb35c"/>'
    out += f'<circle cx="{n(cx)}" cy="{n(cy-96*s)}" r="{n(27*s)}" fill="#f5c451"/>'
    out += f'<polygon points="{pts([(cx+20*s, cy-100*s),(cx+52*s, cy-88*s),(cx+20*s, cy-78*s)])}" fill="#ff7a3c"/>'
    for dx in (-14, 0, 14):
        out += flame(cx + dx*s, cy - 132*s, 24*s, "#ff7a3c", 0.95)
    out += f'<circle cx="{n(cx+8*s)}" cy="{n(cy-100*s)}" r="{n(4.5*s)}" fill="#3d1408"/>'
    return out


# ---------------------------------------------------------------- frames
# name: (dark, main, light, decoration)
FRAMES = {
    "amethyst": ("#4a2a7a", "#8a5ac4", "#d0a6ff", "gems"),
    "blue":     ("#144a8a", "#2e7ad1", "#91cfff", "dots"),
    "bronze":   ("#5e3a1e", "#a8703a", "#e0aa6b", "rivets"),
    "copper":   ("#6e3320", "#c46a42", "#ffb08a", "rivets"),
    "diamond":  ("#7ab8d8", "#c2f4ff", "#ffffff", "facets"),
    "eclipse":  ("#1a1e33", "#3d4466", "#f5c451", "eclipse"),
    "electric": ("#144a7a", "#2eb8d1", "#8ef1ff", "bolts"),
    "emerald":  ("#0d5e42", "#1ea87a", "#7ce8b0", "gems"),
    "fire":     ("#7a2412", "#e85c2e", "#ffb35c", "flames"),
    "frost":    ("#2c5a82", "#7ab8d8", "#eaf7ff", "snow"),
    "galaxy":   ("#241448", "#5e3aa8", "#d0a6ff", "stars"),
    "glow":     ("#8a6a1e", "#f5c451", "#fff0b8", "glow"),
    "gold":     ("#8a5e14", "#d9a832", "#ffe9a8", "gems"),
    "jade":     ("#0d5240", "#2e9a7a", "#a8f4cf", "leaves"),
    "legend":   ("#5e4410", "#c49a2e", "#ffda77", "crown"),
    "mint":     ("#2e8a6b", "#6ee7b8", "#d9fff0", "leaves"),
    "obsidian": ("#0a0d18", "#232838", "#5a6480", "facets"),
    "ocean":    ("#0d4460", "#1a8ab8", "#8ef1ff", "waves"),
    "pearl":    ("#9aa4b8", "#e6ecf5", "#ffffff", "pearls"),
    "prism":    ("#5e3aa8", "#bd8bff", "#8ef1ff", "prism"),
    "rose":     ("#8a2e52", "#e86a9a", "#ffb7d5", "petals"),
    "ruby":     ("#7a1226", "#d12e4a", "#ff9cb0", "gems"),
    "sapphire": ("#122a7a", "#2e52c4", "#82a4ff", "gems"),
    "silver":   ("#6e7a8f", "#b8c4d8", "#f2f6fc", "rivets"),
    "sun":      ("#9a5e10", "#f0a832", "#ffe98a", "rays"),
}


def gem(cx, cy, s, fill, rot=0):
    p = [(0, -s), (s*0.72, -s*0.2), (0, s), (-s*0.72, -s*0.2)]
    return (f'<polygon points="{pts(p)}" fill="{fill}" transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>'
            f'<polygon points="{pts([(0,-s),(s*0.72,-s*0.2),(0,-s*0.2)])}" fill="#ffffff" opacity="0.55" '
            f'transform="translate({n(cx)} {n(cy)}) rotate({n(rot)})"/>')


def make_frame(name):
    code = f"frame_{name}"
    dark, main, light, deco = FRAMES[name]
    r = rng(code)
    extra = (
        f'<linearGradient id="mat" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{light}"/><stop offset="0.38" stop-color="{main}"/>'
        f'<stop offset="0.72" stop-color="{dark}"/><stop offset="1" stop-color="{main}"/></linearGradient>'
        '<radialGradient id="inner" cx="0.5" cy="0.38" r="0.75">'
        '<stop offset="0" stop-color="#22345c"/><stop offset="0.6" stop-color="#14223f"/>'
        '<stop offset="1" stop-color="#0a1426"/></radialGradient>'
    )
    sky = ("#0a1226", "#101827", "#16233d")
    body = f'<rect width="480" height="480" fill="url(#glow)"/>'
    body += starfield(r, 30, 460)
    cx = cy = 240
    if deco == "rays":
        for i in range(20):
            a = math.radians(i * 18)
            long = 208 if i % 2 == 0 else 186
            body += (f'<polygon points="{pts([(cx+158*math.cos(a-0.07),cy+158*math.sin(a-0.07)),(cx+long*math.cos(a),cy+long*math.sin(a)),(cx+158*math.cos(a+0.07),cy+158*math.sin(a+0.07))])}" fill="url(#mat)"/>')
    if deco == "flames":
        for i in range(18):
            a = math.radians(i * 20)
            x, y = cx + 172 * math.cos(a), cy + 172 * math.sin(a)
            body += (f'<g transform="translate({n(x)} {n(y)}) rotate({n(math.degrees(a)+90)})">'
                     + flame(0, 0, 30, r.choice(["#e85c2e", "#ff7a3c", "#ffb35c"])) + "</g>")
    if deco == "glow":
        for rad, op in ((206, 0.14), (190, 0.2), (176, 0.28)):
            body += f'<circle cx="240" cy="240" r="{rad}" fill="none" stroke="{light}" stroke-width="14" opacity="{op}"/>'
    # main ring
    body += f'<circle cx="240" cy="240" r="172" fill="url(#mat)"/>'
    body += f'<circle cx="240" cy="240" r="172" fill="none" stroke="{light}" stroke-width="3" opacity="0.8"/>'
    body += f'<circle cx="240" cy="240" r="140" fill="url(#inner)"/>'
    body += f'<circle cx="240" cy="240" r="140" fill="none" stroke="{dark}" stroke-width="4"/>'
    body += f'<circle cx="240" cy="240" r="133" fill="none" stroke="{light}" stroke-width="2" opacity="0.65"/>'
    # avatar silhouette inside the frame
    body += f'<circle cx="240" cy="240" r="124" fill="{main}" opacity="0.1"/>'
    body += f'<circle cx="240" cy="206" r="47" fill="{main}" opacity="0.5"/>'
    body += f'<path d="M148 356 Q160 282 240 276 Q320 282 332 356 Q240 384 148 356Z" fill="{main}" opacity="0.5"/>'
    body += f'<circle cx="240" cy="206" r="47" fill="none" stroke="{light}" stroke-width="2.5" opacity="0.55"/>'
    # ring decoration
    count = 16
    for i in range(count):
        a = math.radians(i * 360 / count - 90)
        x, y = cx + 156 * math.cos(a), cy + 156 * math.sin(a)
        rot = math.degrees(a) + 90
        if deco == "gems":
            body += gem(x, y, 15 if i % 4 == 0 else 10, light if i % 2 else "#ffffff", rot)
        elif deco in ("dots", "pearls"):
            rad = 11 if deco == "pearls" else 8
            body += (f'<circle cx="{n(x)}" cy="{n(y)}" r="{rad}" fill="{light}"/>'
                     f'<circle cx="{n(x-rad*0.34)}" cy="{n(y-rad*0.38)}" r="{n(rad*0.34)}" fill="#ffffff"/>')
        elif deco == "rivets":
            body += (f'<circle cx="{n(x)}" cy="{n(y)}" r="8.5" fill="{dark}"/>'
                     f'<circle cx="{n(x-2.6)}" cy="{n(y-3)}" r="3.2" fill="{light}"/>')
        elif deco == "facets":
            body += shard(x, y, 16, light, rot, 0.95)
        elif deco == "bolts":
            body += bolt(x, y, 17, light if i % 2 else "#ffffff")
        elif deco == "snow":
            body += (f'<path d="M{n(x-13)} {n(y)} H{n(x+13)} M{n(x-6.5)} {n(y-11)} L{n(x+6.5)} {n(y+11)} '
                     f'M{n(x+6.5)} {n(y-11)} L{n(x-6.5)} {n(y+11)}" stroke="#ffffff" stroke-width="3.4" '
                     'stroke-linecap="round"/>')
        elif deco == "stars":
            body += star(x, y, 13 if i % 2 else 9, light if i % 2 else "#ffffff", 0.95, rot - 90)
        elif deco == "leaves":
            body += leaf(x, y, 15, light, rot + 32)
        elif deco == "petals":
            body += heart(x, y, 11, light, 0.95)
        elif deco == "waves":
            body += (f'<path d="M{n(x-13)} {n(y)} q6.5 -9 13 0 q6.5 9 13 0" fill="none" stroke="{light}" '
                     f'stroke-width="4.5" stroke-linecap="round" transform="rotate({n(rot)} {n(x)} {n(y)})"/>')
        elif deco == "prism":
            prism_colors = ["#ff5874", "#ffb35c", "#ffe98a", "#7ce8b0", "#69b7ff", "#bd8bff"]
            body += gem(x, y, 14, prism_colors[i % 6], rot)
        elif deco in ("eclipse", "crown", "rays", "flames", "glow"):
            body += f'<circle cx="{n(x)}" cy="{n(y)}" r="5.5" fill="{light}"/>'
    if deco == "eclipse":
        body += f'<circle cx="240" cy="66" r="34" fill="#0a0e1e"/>'
        body += f'<circle cx="240" cy="66" r="34" fill="none" stroke="#ffe9a8" stroke-width="4.5"/>'
        body += sparkle(240, 66, 15, "#ffe9a8")
    if deco == "crown":
        body += crown_shape(240, 58, 52, "url(#gold)")
        for dx, c in ((-26, "#ff5874"), (0, "#45d1c5"), (26, "#bd8bff")):
            body += f'<circle cx="{240+dx}" cy="76" r="7" fill="{c}"/>'
    if deco in ("gems", "facets", "prism"):
        body += gem(240, 66, 26, light)
        body += gem(240, 414, 20, light)
    body += sparkle(112, 108, 13, "#ffffff", 0.85) + sparkle(372, 372, 11, light, 0.85)
    return svg_wrap(code, base_defs(sky, main, extra), body)


# ---------------------------------------------------------------- colors
COLORS = {
    "mint": "#a8f4cf", "coral": "#ff9c8b", "lavender": "#c8b7fa", "lime": "#c4f16e",
    "peach": "#ffc5a0", "teal": "#45d1c5", "sky": "#91cfff", "rose": "#ff679e",
    "amber": "#ffc35c", "ice": "#c2f4ff", "ivory": "#fff0d3", "ruby": "#ff5874",
    "emerald": "#36e4a0", "sapphire": "#82a4ff", "amethyst": "#bd8bff", "blue": "#69b7ff",
    "green": "#6ee7a0", "purple": "#d0a6ff", "red": "#ff8888", "pink": "#ffa8dc",
    "orange": "#ffbf78", "cyan": "#8ef1ff", "silver": "#dce5f0", "gold": "#ffda77",
    "rainbow": None,
}


def shade(hex_color, factor):
    h = hex_color.lstrip("#")
    vals = [max(0, min(255, int(int(h[i:i+2], 16) * factor))) for i in (0, 2, 4)]
    return "#" + "".join(f"{v:02x}" for v in vals)


def make_color(name):
    code = f"color_{name}"
    r = rng(code)
    sky = ("#0a1226", "#101827", "#16233d")
    if name == "rainbow":
        rainbow = ["#ff5874", "#ffb35c", "#ffe98a", "#7ce8b0", "#69b7ff", "#bd8bff"]
        stops = "".join(f'<stop offset="{n(i/(len(rainbow)-1))}" stop-color="{c}"/>' for i, c in enumerate(rainbow))
        extra = (f'<linearGradient id="orb" x1="0" y1="0" x2="1" y2="1">{stops}</linearGradient>'
                 '<radialGradient id="sheen" cx="0.34" cy="0.28" r="0.85">'
                 '<stop offset="0" stop-color="#ffffff" stop-opacity="0.85"/>'
                 '<stop offset="0.35" stop-color="#ffffff" stop-opacity="0.12"/>'
                 '<stop offset="0.78" stop-color="#101827" stop-opacity="0.08"/>'
                 '<stop offset="1" stop-color="#101827" stop-opacity="0.42"/></radialGradient>')
        accent = "#bd8bff"
        drops = rainbow
    else:
        c = COLORS[name]
        extra = (f'<radialGradient id="orb" cx="0.36" cy="0.3" r="0.92">'
                 f'<stop offset="0" stop-color="#ffffff"/>'
                 f'<stop offset="0.28" stop-color="{shade(c, 1.12)}"/>'
                 f'<stop offset="0.68" stop-color="{c}"/>'
                 f'<stop offset="1" stop-color="{shade(c, 0.52)}"/></radialGradient>')
        accent = c
        drops = [c, shade(c, 1.15), shade(c, 0.8)]
    body = f'<rect width="480" height="480" fill="url(#glow)"/>'
    body += starfield(r, 24, 460)
    body += f'<ellipse cx="240" cy="404" rx="142" ry="26" fill="{accent}" opacity="0.28"/>'
    body += f'<ellipse cx="240" cy="398" rx="104" ry="17" fill="#050a14" opacity="0.5"/>'
    # paint splashes / droplets around the orb
    for _ in range(20):
        a = r.uniform(0, math.tau)
        rad = r.uniform(138, 196)
        x, y = 240 + rad * math.cos(a), 238 + rad * 0.92 * math.sin(a)
        if y < 158 and abs(x - 240) < 96:
            continue
        body += drop(x, y, r.uniform(9, 20), r.choice(drops), r.uniform(0.65, 1))
    body += f'<circle cx="240" cy="238" r="126" fill="url(#orb)"/>'
    if name == "rainbow":
        body += f'<circle cx="240" cy="238" r="126" fill="url(#sheen)"/>'
        for i, c in enumerate(rainbow):
            body += (f'<path d="M{128+i*3} {330-i*3} Q240 {372-i*8} {352-i*3} {330-i*3}" fill="none" '
                     f'stroke="{c}" stroke-width="6" opacity="0.5"/>')
    body += f'<ellipse cx="192" cy="170" rx="46" ry="27" fill="#ffffff" opacity="0.8" transform="rotate(-32 192 170)"/>'
    body += f'<circle cx="168" cy="148" r="11" fill="#ffffff" opacity="0.95"/>'
    body += f'<path d="M150 322 Q240 378 330 322 Q240 352 150 322Z" fill="#ffffff" opacity="0.32"/>'
    body += drop(330, 128, 26, drops[0])
    body += drop(138, 330, 19, drops[-1])
    body += sparkle(356, 330, 15, "#ffffff", 0.9) + sparkle(118, 128, 12, accent, 0.9)
    return svg_wrap(code, base_defs(sky, accent, extra), body)


# ---------------------------------------------------------------- trophies
TROPHIES = ["comet", "compass", "crown", "crystal", "cup_copper", "dragon", "eagle",
            "flame", "infinity", "laurel", "moon", "phoenix", "ribbon", "shield",
            "star", "sun", "sword"]


def laurel_wreath(cx, cy, rad, fill):
    out = ""
    for side in (-1, 1):
        for i in range(9):
            a = math.radians(90 + side * (18 + i * 17))
            x, y = cx + rad * math.cos(a), cy + rad * math.sin(a)
            out += leaf(x, y, 21 - i * 0.7, fill, math.degrees(a) + (52 if side < 0 else -52))
    return out


def trophy_icon(name):
    g = "url(#gold)"
    if name == "comet":
        out = ""
        for i, (tx, ty, w, c) in enumerate([(96, 92, 13, "#f5c451"), (112, 150, 10, "#ffb35c"),
                                            (150, 84, 9, "#8ef1ff"), (96, 208, 7, "#ffe9a8"),
                                            (178, 66, 6, "#ffffff")]):
            out += (f'<line x1="272" y1="252" x2="{tx}" y2="{ty}" stroke="{c}" '
                    f'stroke-width="{w}" stroke-linecap="round" opacity="{n(0.85-i*0.1)}"/>')
        out += f'<circle cx="282" cy="262" r="78" fill="#f5c451" opacity="0.3"/>'
        out += star(282, 262, 76, g)
        out += star(282, 262, 48, "#ffe9a8")
        return out
    if name == "compass":
        out = f'<circle cx="240" cy="222" r="112" fill="#16233d" stroke="{g}" stroke-width="13"/>'
        out += f'<circle cx="240" cy="222" r="88" fill="none" stroke="#69b7ff" stroke-width="2.5" opacity="0.7"/>'
        for i in range(12):
            a = math.radians(i * 30)
            out += (f'<line x1="{n(240+76*math.cos(a))}" y1="{n(222+76*math.sin(a))}" '
                    f'x2="{n(240+88*math.cos(a))}" y2="{n(222+88*math.sin(a))}" stroke="#ffe9a8" stroke-width="4" stroke-linecap="round"/>')
        out += f'<polygon points="{pts([(240,138),(262,222),(240,244),(218,222)])}" fill="#ff5874"/>'
        out += f'<polygon points="{pts([(240,306),(262,222),(240,200),(218,222)])}" fill="#69b7ff"/>'
        out += f'<polygon points="{pts([(156,222),(240,200),(262,222),(240,244)])}" fill="#dce5f0"/>'
        out += f'<polygon points="{pts([(324,222),(240,244),(218,222),(240,200)])}" fill="#91cfff"/>'
        out += f'<circle cx="240" cy="222" r="17" fill="{g}"/><circle cx="240" cy="222" r="7" fill="#7a5410"/>'
        return out
    if name == "crown":
        out = crown_shape(240, 216, 118, g)
        for dx, c in ((-60, "#ff5874"), (0, "#45d1c5"), (60, "#bd8bff")):
            out += gem(240 + dx, 258, 20, c)
        out += f'<rect x="122" y="288" width="236" height="16" rx="8" fill="#b97e1e"/>'
        return out
    if name == "crystal":
        out = shard(240, 218, 118, "#8ef1ff", 0, 0.94)
        out += shard(164, 282, 72, "#bd8bff", -20, 0.92)
        out += shard(320, 284, 76, "#82a4ff", 20, 0.92)
        out += sparkle(240, 150, 20, "#ffffff")
        return out
    if name == "cup_copper":
        copper = "#c46a42"
        out = (f'<path d="M158 128 L322 128 L310 238 Q304 292 240 292 Q176 292 170 238Z" fill="{copper}"/>'
               f'<path d="M158 128 L322 128 L318 176 L162 176Z" fill="#e08a5c"/>'
               f'<path d="M158 150 Q96 156 104 208 Q110 254 176 256" fill="none" stroke="{copper}" stroke-width="17"/>'
               f'<path d="M322 150 Q384 156 376 208 Q370 254 304 256" fill="none" stroke="{copper}" stroke-width="17"/>'
               f'<rect x="226" y="292" width="28" height="44" fill="#a85434"/>'
               f'<rect x="182" y="336" width="116" height="20" rx="9" fill="#8a4226"/>'
               f'<rect x="166" y="356" width="148" height="16" rx="8" fill="#6e3320"/>')
        out += star(240, 222, 40, "#ffe9a8")
        out += f'<ellipse cx="198" cy="196" rx="17" ry="52" fill="#ffffff" opacity="0.3"/>'
        return out
    if name == "dragon":
        out = (f'<path d="M240 322 Q150 300 138 210 Q132 148 196 118 Q160 176 196 214 Q150 196 128 140 '
               f'Q190 128 226 176 Q214 104 286 76 Q262 140 300 178 Q340 128 386 138 Q348 196 300 216 '
               f'Q344 244 330 300 Q306 348 240 322Z" fill="#2e9a6b"/>'
               f'<path d="M196 118 Q150 70 96 66 Q140 116 138 168 Q168 128 196 118Z" fill="#1e7a52"/>'
               f'<path d="M300 104 Q348 58 402 62 Q356 108 356 162 Q330 124 300 104Z" fill="#1e7a52"/>'
               f'<path d="M214 300 Q240 316 266 300 L258 262 Q240 274 222 262Z" fill="#ffe9a8"/>')
        out += f'<circle cx="252" cy="150" r="34" fill="#36b57e"/>'
        out += f'<polygon points="{pts([(278,138),(326,156),(276,170)])}" fill="#2e9a6b"/>'
        out += f'<polygon points="{pts([(232,122),(214,82),(252,108)])}" fill="#ffe9a8"/>'
        out += f'<polygon points="{pts([(262,118),(268,76),(288,110)])}" fill="#ffe9a8"/>'
        out += f'<circle cx="262" cy="146" r="6" fill="#0d2c1e"/>'
        out += flame(348, 176, 30, "#ff7a3c") + flame(348, 182, 17, "#ffe98a")
        return out
    if name == "eagle":
        out = ""
        for side in (-1, 1):
            for i, (dx, dy, c) in enumerate([(158, -86, "#8a5a33"), (146, -28, "#a8703a"), (118, 30, "#c98a4f")]):
                out += (f'<path d="M{240+side*16} 238 Q{240+side*dx*0.55} {238+dy-40} {240+side*dx} {238+dy} '
                        f'Q{240+side*dx*0.6} {238+dy+44} {240+side*28} 282Z" fill="{c}"/>')
        out += f'<path d="M240 168 Q276 220 268 292 Q260 340 240 356 Q220 340 212 292 Q204 220 240 168Z" fill="#7a4a2c"/>'
        out += f'<path d="M240 206 Q262 252 254 306 Q248 336 240 346 Q232 336 226 306 Q218 252 240 206Z" fill="#a8703a"/>'
        out += f'<circle cx="240" cy="158" r="42" fill="#f2e6d2"/>'
        out += f'<path d="M268 140 Q318 148 322 176 Q306 172 296 188 Q288 206 272 198 Q262 168 268 140Z" fill="#f5c451"/>'
        out += f'<circle cx="252" cy="150" r="6.5" fill="#16233d"/>'
        for dx in (-30, -10, 10, 30):
            out += f'<path d="M{240+dx} 330 L{240+dx*1.35} 382 L{240+dx*0.55} 372Z" fill="#8a5a33"/>'
        return out
    if name == "flame":
        out = flame(240, 240, 132, "#e84a2e")
        out += flame(240, 264, 96, "#ff7a3c")
        out += flame(240, 292, 58, "#ffb35c")
        out += flame(240, 316, 30, "#ffe98a")
        return out
    if name == "infinity":
        out = ('<path d="M240 240 C240 176 164 138 122 176 C82 212 104 292 156 302 C202 310 240 272 240 240 '
               'C240 208 278 170 324 178 C376 188 398 268 358 304 C316 342 240 304 240 240Z" '
               'fill="none" stroke="url(#gold)" stroke-width="34" stroke-linecap="round"/>'
               '<path d="M240 240 C240 176 164 138 122 176 C82 212 104 292 156 302 C202 310 240 272 240 240 '
               'C240 208 278 170 324 178 C376 188 398 268 358 304 C316 342 240 304 240 240Z" '
               'fill="none" stroke="#ffe9a8" stroke-width="9" stroke-linecap="round" opacity="0.75" stroke-dasharray="60 540"/>')
        out += gem(240, 240, 24, "#45d1c5")
        return out
    if name == "laurel":
        out = laurel_wreath(240, 232, 128, "#d9a832")
        out += star(240, 222, 84, g)
        out += star(240, 222, 54, "#ffe9a8")
        out += f'<circle cx="240" cy="368" r="13" fill="{g}"/>'
        return out
    if name == "moon":
        out = ('<path d="M306 128 A112 112 0 1 0 306 328 A88 88 0 1 1 306 128Z" fill="#f7efd2"/>'
               '<circle cx="196" cy="196" r="13" fill="#e3d5ae"/>'
               '<circle cx="176" cy="262" r="9" fill="#e3d5ae"/>')
        out += star(322, 148, 30, g)
        out += sparkle(150, 320, 18, "#ffe9a8")
        out += sparkle(352, 306, 14, "#ffffff")
        return out
    if name == "phoenix":
        return phoenix_shape(240, 244, 1.02)
    if name == "ribbon":
        out = (f'<polygon points="{pts([(196,238),(152,392),(208,356),(240,404),(240,238)])}" fill="#d12e4a"/>'
               f'<polygon points="{pts([(284,238),(328,392),(272,356),(240,404),(240,238)])}" fill="#a81e3a"/>'
               f'<circle cx="240" cy="206" r="98" fill="{g}"/>'
               f'<circle cx="240" cy="206" r="78" fill="#b97e1e"/>'
               f'<circle cx="240" cy="206" r="68" fill="#f5c451"/>')
        out += star(240, 206, 46, "#fff4dc")
        return out
    if name == "shield":
        out = (f'<path d="M240 96 L348 134 L348 238 Q348 330 240 386 Q132 330 132 238 L132 134Z" fill="#2e52c4"/>'
               f'<path d="M240 96 L348 134 L348 238 Q348 330 240 386Z" fill="#1e3a8a"/>'
               f'<path d="M240 96 L348 134 L348 238 Q348 330 240 386 Q132 330 132 238 L132 134Z" fill="none" stroke="{g}" stroke-width="13"/>'
               f'<path d="M158 176 L240 140 L322 176" fill="none" stroke="#ffe9a8" stroke-width="9" opacity="0.7"/>')
        out += star(240, 238, 52, g)
        out += star(240, 238, 33, "#ffe9a8")
        return out
    if name == "star":
        out = star(240, 232, 128, "#b97e1e")
        out += star(240, 222, 122, g)
        out += star(240, 222, 76, "#ffe9a8")
        out += f'<circle cx="240" cy="222" r="22" fill="#fff4dc"/>'
        return out
    if name == "sun":
        out = ""
        for i in range(12):
            a = math.radians(i * 30)
            out += (f'<line x1="{n(240+100*math.cos(a))}" y1="{n(232+100*math.sin(a))}" '
                    f'x2="{n(240+134*math.cos(a))}" y2="{n(232+134*math.sin(a))}" stroke="#f5c451" '
                    'stroke-width="13" stroke-linecap="round"/>')
        out += f'<circle cx="240" cy="232" r="112" fill="#f5c451" opacity="0.25"/>'
        out += f'<circle cx="240" cy="232" r="82" fill="#ffe9a8"/>'
        out += f'<circle cx="212" cy="220" r="8" fill="#b97e1e"/><circle cx="268" cy="220" r="8" fill="#b97e1e"/>'
        out += f'<path d="M206 252 Q240 282 274 252" fill="none" stroke="#b97e1e" stroke-width="8" stroke-linecap="round"/>'
        return out
    if name == "sword":
        out = (f'<polygon points="{pts([(240,66),(266,118),(258,292),(222,292),(214,118)])}" fill="#dce5f0"/>'
               f'<polygon points="{pts([(240,66),(266,118),(258,292),(240,292)])}" fill="#aebdd2"/>'
               f'<line x1="240" y1="104" x2="240" y2="284" stroke="#7a8aa5" stroke-width="5"/>'
               f'<rect x="156" y="292" width="168" height="24" rx="12" fill="{g}"/>'
               f'<rect x="226" y="316" width="28" height="62" rx="10" fill="#5e3a1e"/>'
               f'<path d="M226 330 L254 344 M226 350 L254 364" stroke="#c98a4f" stroke-width="6"/>'
               f'<circle cx="240" cy="396" r="19" fill="{g}"/>')
        out += gem(240, 304, 15, "#ff5874")
        out += sparkle(316, 140, 17, "#ffffff")
        return out
    raise ValueError(name)


def make_trophy(name):
    code = f"trophy_{name}"
    r = rng(code)
    sky = ("#0d1530", "#101827", "#1c2a4d")
    body = '<rect width="480" height="480" fill="url(#glow)"/>'
    body += starfield(r, 34, 440)
    body += '<circle cx="240" cy="238" r="176" fill="#f5c451" opacity="0.08"/>'
    body += '<circle cx="240" cy="238" r="176" fill="none" stroke="#f5c451" stroke-opacity="0.3" stroke-width="2.5" stroke-dasharray="3 10"/>'
    body += '<circle cx="240" cy="238" r="158" fill="none" stroke="#69b7ff" stroke-opacity="0.2" stroke-width="1.5"/>'
    if name != "laurel":
        body += laurel_wreath(240, 246, 168, "#8a6a2e")
    body += trophy_icon(name)
    body += f'<ellipse cx="240" cy="428" rx="112" ry="16" fill="#f5c451" opacity="0.2"/>'
    body += sparkle(104, 104, 13, "#ffe9a8", 0.9) + sparkle(380, 120, 11, "#ffffff", 0.85)
    return svg_wrap(code, base_defs(sky, "#f5c451"), body)


# ---------------------------------------------------------------- extra
def make_extra(code):
    r = rng(code)
    sky = ("#0d1530", "#101827", "#1c2a4d")
    body = '<rect width="480" height="480" fill="url(#glow)"/>'
    body += starfield(r, 30, 440)
    if code == "seasonal_halloween":
        body += moon_disc(378, 96, 42, "#f7efd2", sky[1])
        body += hills(438, "#160f24", 24)
        for x, s in [(54, 120), (428, 132)]:
            body += pine(x, 458, s, "#0d0a1c")
        body += ('<ellipse cx="240" cy="282" rx="142" ry="118" fill="#e07828"/>'
                 '<ellipse cx="240" cy="282" rx="96" ry="118" fill="#f08c34"/>'
                 '<ellipse cx="240" cy="282" rx="48" ry="118" fill="#f79c44"/>'
                 '<path d="M240 168 Q236 128 268 108 Q292 126 272 152 Q262 168 252 176Z" fill="#2e7a42"/>'
                 '<polygon points="176,248 216,232 210,278" fill="#2c1608"/>'
                 '<polygon points="304,248 264,232 270,278" fill="#2c1608"/>'
                 '<path d="M160 316 Q196 352 222 322 Q240 354 260 322 Q288 352 322 314 Q306 378 240 380 Q176 378 160 316Z" fill="#2c1608"/>'
                 '<path d="M160 316 Q196 352 222 322 Q240 354 260 322 Q288 352 322 314 Q306 378 240 380 Q176 378 160 316Z" fill="#ffb35c" opacity="0.28"/>')
    elif code == "donation_legend":
        body += heart(240, 208, 104, "#ff5874")
        body += heart(240, 200, 82, "#ff679e")
        body += f'<ellipse cx="196" cy="146" rx="30" ry="17" fill="#ffffff" opacity="0.55" transform="rotate(-28 196 146)"/>'
        body += ('<path d="M52 348 L148 330 L156 424 L52 436Z" fill="#2e52c4"/>'
                 '<rect x="138" y="328" width="26" height="98" rx="9" fill="#f5c451" transform="rotate(4 151 377)"/>'
                 '<path d="M160 344 Q246 314 336 330 Q404 342 414 364 Q404 388 336 392 L238 398 '
                 'Q196 400 176 420 Q160 432 146 420 Q136 408 150 392 Q128 378 138 360 Q146 348 160 344Z" fill="#e8b08a"/>'
                 '<path d="M196 362 Q268 344 352 356 M210 386 Q282 374 360 378" fill="none" '
                 'stroke="#c98a64" stroke-width="5.5" stroke-linecap="round"/>'
                 '<path d="M172 398 Q214 378 252 386" fill="none" stroke="#c98a64" stroke-width="5.5" stroke-linecap="round"/>')
        for (x, y, s) in [(118, 150, 16), (362, 140, 19), (330, 268, 13), (140, 272, 12)]:
            body += heart(x, y, s, "#ffb7d5", 0.9)
        body += sparkle(240, 84, 16, "#ffe9a8")
    elif code == "title_custom":
        body += ('<path d="M322 84 Q366 190 306 300 Q258 388 150 420 Q196 398 226 356 Q150 372 104 348 '
                 'Q196 330 252 252 Q306 176 322 84Z" fill="#eef3fb"/>'
                 '<path d="M322 84 Q366 190 306 300 Q258 388 150 420 Q236 330 282 220 Q308 150 322 84Z" fill="#c9d6ec"/>'
                 '<path d="M322 84 Q268 240 150 420" fill="none" stroke="#8aa2c4" stroke-width="7" stroke-linecap="round"/>')
        for i in range(6):
            t = i / 5
            x, y = 308 - t * 118, 128 + t * 212
            body += f'<path d="M{n(x)} {n(y)} Q{n(x-58)} {n(y+16)} {n(x-96)} {n(y+52)}" fill="none" stroke="#aebdd2" stroke-width="5" stroke-linecap="round"/>'
        body += f'<circle cx="150" cy="360" r="58" fill="url(#gold)"/>'
        body += f'<circle cx="150" cy="360" r="44" fill="#b97e1e"/>'
        body += star(150, 360, 32, "#ffe9a8")
        body += ('<polygon points="118,404 96,462 132,438 152,466 158,408" fill="#d12e4a"/>'
                 '<polygon points="182,404 204,462 168,438 148,466 142,408" fill="#a81e3a"/>')
        body += sparkle(378, 330, 16, "#ffe9a8") + sparkle(104, 130, 13, "#ffffff", 0.85)
    elif code == "gift_general_coffee":
        body += f'<ellipse cx="240" cy="402" rx="150" ry="30" fill="#22345c"/>'
        body += f'<ellipse cx="240" cy="394" rx="150" ry="30" fill="#31497a"/>'
        body += f'<ellipse cx="240" cy="392" rx="104" ry="20" fill="#22345c"/>'
        body += ('<path d="M322 228 Q398 232 392 292 Q386 350 314 352" fill="none" stroke="#eef3fb" stroke-width="26"/>'
                 '<path d="M140 196 L340 196 L326 356 Q322 392 282 392 L198 392 Q158 392 154 356Z" fill="#eef3fb"/>'
                 '<path d="M140 196 L340 196 L336 248 L144 248Z" fill="#d12e4a"/>'
                 '<ellipse cx="240" cy="196" rx="100" ry="24" fill="#5e3a22"/>'
                 '<ellipse cx="240" cy="194" rx="84" ry="18" fill="#7a4a2c"/>'
                 '<path d="M196 194 Q220 178 244 194 Q268 210 292 194" fill="none" stroke="#e8cf9a" stroke-width="7" stroke-linecap="round"/>')
        body += heart(240, 308, 34, "#d12e4a")
        for x in (196, 240, 284):
            body += (f'<path d="M{x} 158 Q{x-18} 128 {x} 104 Q{x+18} 80 {x} 52" fill="none" '
                     'stroke="#c2d8ff" stroke-width="8" stroke-linecap="round" opacity="0.8"/>')
        for (x, y) in [(120, 420), (362, 424), (396, 396)]:
            body += (f'<ellipse cx="{x}" cy="{y}" rx="17" ry="12" fill="#5e3a22" transform="rotate(-24 {x} {y})"/>'
                     f'<path d="M{x-12} {y+6} Q{x} {y-4} {x+12} {y-7}" fill="none" stroke="#2c1a0e" stroke-width="3.5"/>')
    elif code == "gift_general_chocolate":
        body += ('<g transform="rotate(-9 240 240)">'
                 '<rect x="138" y="104" width="204" height="300" rx="18" fill="#5e3420"/>')
        for row in range(4):
            for col in range(2):
                x, y = 156 + col * 92, 122 + row * 68
                body += (f'<rect x="{x}" y="{y}" width="80" height="56" rx="12" fill="#7a4a2c"/>'
                         f'<rect x="{x+7}" y="{y+7}" width="66" height="42" rx="9" fill="#8a5a36"/>'
                         f'<ellipse cx="{x+24}" cy="{y+18}" rx="15" ry="7" fill="#ffffff" opacity="0.22"/>')
        body += ('<path d="M138 356 L342 356 L342 404 Q240 428 138 404Z" fill="#d12e4a"/>'
                 '<rect x="138" y="356" width="204" height="14" fill="#f5c451"/></g>')
        body += heart(240, 392, 26, "#ffe9a8")
        for (x, y, s) in [(104, 150, 20), (382, 180, 16), (356, 360, 22)]:
            body += (f'<rect x="{x-s}" y="{y-s*0.72}" width="{2*s}" height="{n(s*1.44)}" rx="8" fill="#7a4a2c" '
                     f'transform="rotate({n(r.uniform(-28,28))} {x} {y})"/>')
        body += sparkle(112, 330, 14, "#ffe9a8") + sparkle(386, 104, 12, "#ffffff", 0.85)
    else:
        raise ValueError(code)
    return svg_wrap(code, base_defs(sky, "#f5c451"), body)


EXTRA = ["seasonal_halloween", "donation_legend", "title_custom",
         "gift_general_coffee", "gift_general_chocolate"]


def all_art():
    art = {}
    for name in BACKGROUNDS:
        art[f"background_{name}"] = make_background(name)
    for name in EFFECTS:
        art[f"effect_{name}"] = make_effect(name)
    for name in FRAMES:
        art[f"frame_{name}"] = make_frame(name)
    for name in COLORS:
        art[f"color_{name}"] = make_color(name)
    for name in TROPHIES:
        art[f"trophy_{name}"] = make_trophy(name)
    for code in EXTRA:
        art[code] = make_extra(code)
    return art


def main():
    art = all_art()
    os.makedirs(OUT_DIR, exist_ok=True)
    for code, svg in art.items():
        with open(os.path.join(OUT_DIR, f"{code}.svg"), "w", encoding="utf-8") as fh:
            fh.write(svg)
    lines = ['"use strict";', "const SHOP_ART={"]
    lines += [f'  {code}:"./images/shop/{code}.svg",' for code in art]
    lines.append("};")
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    sizes = [len(s.encode()) for s in art.values()]
    print(f"generated {len(art)} SVGs, total {sum(sizes)} bytes, "
          f"max {max(sizes)} bytes, min {min(sizes)} bytes")


if __name__ == "__main__":
    main()
