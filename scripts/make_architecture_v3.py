from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets"
W, H = 1600, 1000
NAVY = (27, 49, 57)       # Databricks navy
TEAL = (0, 131, 143)
RED = (255, 54, 33)       # Databricks red, used sparingly
INK = (38, 50, 56)
MUTED = (102, 116, 123)
BORDER = (216, 224, 227)
BG = (247, 249, 250)
CARD = (255, 255, 255)
PANEL_HEAD = (238, 244, 246)
F = "/usr/share/fonts/truetype/noto/NotoSans-{}.ttf"

def font(weight, size):
    return ImageFont.truetype(F.format(weight), size)

def card(d, box, fill=CARD, radius=14, outline=BORDER):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0+3, y0+5, x1+3, y1+5], radius, fill=(225, 232, 234))
    d.rounded_rectangle(box, radius, fill=fill, outline=outline, width=1)

def text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def icon_search(d, cx, cy):
    d.ellipse([cx-17, cy-17, cx+13, cy+13], outline=TEAL, width=4)
    d.line([cx+10, cy+10, cx+24, cy+24], fill=TEAL, width=5)

def icon_shield(d, cx, cy):
    pts = [(cx, cy-24), (cx+20, cy-15), (cx+20, cy+4), (cx, cy+25), (cx-20, cy+4), (cx-20, cy-15)]
    d.line(pts + [pts[0]], fill=TEAL, width=4, joint="curve")
    d.line([cx-9, cy, cx-2, cy+8, cx+11, cy-8], fill=TEAL, width=4, joint="curve")

def icon_lineage(d, cx, cy):
    nodes = [(cx-20, cy+14), (cx, cy-16), (cx+21, cy+10)]
    d.line([nodes[0], nodes[1], nodes[2]], fill=TEAL, width=3)
    for x, y in nodes:
        d.ellipse([x-7, y-7, x+7, y+7], fill=CARD, outline=TEAL, width=4)

def icon_doc(d, cx, cy):
    d.rounded_rectangle([cx-16, cy-23, cx+16, cy+23], 4, outline=TEAL, width=4)
    for i, y in enumerate([cy-11, cy-1, cy+9]):
        d.line([cx-8, y, cx+8 - i*3, y], fill=TEAL, width=3)

def panel(d, box, title):
    card(d, box)
    x0, y0, x1, _ = box
    d.rounded_rectangle([x0+1, y0+1, x1-1, y0+52], 13, fill=PANEL_HEAD)
    d.rectangle([x0+1, y0+34, x1-1, y0+52], fill=PANEL_HEAD)
    text(d, (x0+26, y0+26), title.upper(), font("SemiBold", 19), NAVY, "lm")

def build():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    M = 64
    # Header
    d.rectangle([M, 56, M+54, 62], fill=RED)
    text(d, (M, 82), "Unity Catalog Governance Architecture", font("SemiBold", 42), NAVY)
    text(d, (M, 140), "Identity-aware row filters, column masks, tags, secure views, measured in Databricks",
         font("Regular", 23), MUTED)

    # Top capability cards
    caps = [
        (icon_search, "Data Discovery", "Catalog and schema search"),
        (icon_shield, "Access Management", "Grants and secure views"),
        (icon_lineage, "Data Lineage", "Table relationships"),
        (icon_doc, "Governance", "Tags and audit checks"),
    ]
    y0, ch, gap = 188, 122, 24
    cw = (W - 2*M - 3*gap) / 4
    for i, (icon, title, sub) in enumerate(caps):
        x = M + i*(cw+gap)
        card(d, [x, y0, x+cw, y0+ch])
        icon(d, x+48, y0+61)
        text(d, (x+88, y0+42), title, font("SemiBold", 22), NAVY)
        text(d, (x+88, y0+76), sub, font("Regular", 17), MUTED)

    # Center Unity Catalog bar
    y0 = 338
    card(d, [M, y0, W-M, y0+78], fill=NAVY, outline=NAVY)
    # stacked layers mark
    cx, cy = M+52, y0+39
    for k, col in enumerate([(0,131,143), (90,180,190), (200,230,233)]):
        yy = cy - 14 + k*13
        d.polygon([(cx, yy-9), (cx+26, yy+3), (cx, yy+15), (cx-26, yy+3)], fill=col)
    text(d, (M+98, y0+39), "Unity Catalog", font("SemiBold", 30), (255,255,255), "lm")
    text(d, (W-M-28, y0+39), "nikhil_lab.governance", font("Regular", 21), (190, 214, 219), "rm")

    # Middle panels
    y0, ph = 444, 252
    left_w = 470
    panel(d, [M, y0, M+left_w, y0+ph], "Metastore")
    rows = [("Catalog", "nikhil_lab"), ("Schema", "governance"),
            ("Tables", "customers, orders"), ("Views", "analyst, region revenue"),
            ("Functions", "row filter, masks")]
    for i, (k, v) in enumerate(rows):
        yy = y0 + 84 + i*34
        text(d, (M+26, yy), k, font("SemiBold", 19), MUTED, "lm")
        text(d, (M+150, yy), v, font("Regular", 19), INK, "lm")

    rx = M + left_w + 24
    panel(d, [rx, y0, W-M, y0+ph], "Governance and Security Layer")
    kpis = [("630 of 1,000", "customers visible", "non-admin, East/South standard"),
            ("630 of 630", "rows masked", "email and phone"),
            ("0", "restricted visible", "hidden from non-admins")]
    kw = (W - M - rx - 52 - 2*24) / 3
    for i, (big, label, sub) in enumerate(kpis):
        x = rx + 26 + i*(kw+24)
        if i:
            d.line([x-12, y0+82, x-12, y0+168], fill=BORDER, width=1)
        text(d, (x, y0+88), big, font("SemiBold", 33), NAVY)
        text(d, (x, y0+134), label, font("SemiBold", 18), INK)
        text(d, (x, y0+160), sub, font("Regular", 16), MUTED)
    chips = ["PII tags", "Secure views", "Audit checks"]
    x = rx + 26
    for chip in chips:
        wch = d.textlength(chip, font=font("SemiBold", 17)) + 36
        d.rounded_rectangle([x, y0+196, x+wch, y0+232], 18, fill=PANEL_HEAD, outline=BORDER)
        text(d, (x+wch/2, y0+214), chip, font("SemiBold", 17), TEAL, "mm")
        x += wch + 14

    # Bottom panels
    y0, bh = 724, 186
    bottom = [("Data Sources", [("Synthetic customers", "1,000 rows"),
                                 ("Synthetic orders", "5,000 rows")]),
              ("Compute", [("Serverless SQL", "access checks"),
                           ("Spark SQL", "policy functions")]),
              ("Applications", [("Analyst view", "630 rows"),
                                ("Region revenue view", "East, South only")])]
    bw = (W - 2*M - 2*gap) / 3
    for i, (title, items) in enumerate(bottom):
        x = M + i*(bw+gap)
        panel(d, [x, y0, x+bw, y0+bh], title)
        for j, (k, v) in enumerate(items):
            yy = y0 + 92 + j*48
            d.ellipse([x+26, yy-4, x+34, yy+4], fill=TEAL)
            text(d, (x+48, yy), k, font("SemiBold", 20), INK, "lm")
            text(d, (x+bw-26, yy), v, font("Regular", 18), MUTED, "rm")

    text(d, (M, 952), "Databricks Free Edition  ·  Synthetic data only  ·  Verified Dec 21, 2026",
         font("Regular", 17), MUTED)
    return img

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    img = build()
    img.save(OUT / "architecture-v3.png")
    # Staged reveal: header, capabilities, catalog bar, middle, bottom, hold
    cuts = [180, 330, 436, 716, 1000]
    frames = []
    for cut in cuts:
        f = Image.new("RGB", (W, H), BG)
        f.paste(img.crop((0, 0, W, cut)), (0, 0))
        frames.append(f)
    frames.append(img)
    frames[0].save(OUT / "architecture-v3.gif", save_all=True, append_images=frames[1:],
                   duration=[500, 500, 500, 600, 700, 2600], loop=0)
    print("wrote architecture-v3.png/.gif")
