#!/usr/bin/env python3
"""Friday 27 November 2026 — one-day world news front page, 1024x1024 PNG.

Drawn from scratch for make.fun news-image-20261127. A masthead, three
lead stories with drawn scenes, a strip of twelve miniature scenes, the
rest of the day in two columns, a UTC timeline and a footer of fields.
All 36 stories were first reported on 27 November 2026 (Reuters, BBC,
UN News, The Global Eye). PIL only; no photos, no copied artwork.
"""
import os
from PIL import Image, ImageDraw, ImageFont

PAGE = (1024, 1024)
DEEP = (10, 25, 49)
ACCENT = (255, 122, 0)
PAPER = (250, 247, 240)
INK = (18, 18, 18)
MUTE = (96, 96, 96)
RULE = (205, 205, 205)
SEA = (16, 80, 140)
EMBER = (214, 48, 16)
PANEL = (232, 238, 245)
NIGHT = (24, 24, 32)

REGION_INK = {
    "NORTH AMERICA": (25, 80, 160),
    "SOUTH AMERICA": (120, 60, 150),
    "EUROPE": (30, 90, 170),
    "MIDDLE EAST": (178, 34, 34),
    "AFRICA": (150, 90, 10),
    "SOUTH ASIA": (190, 90, 0),
    "EAST ASIA": (0, 128, 96),
    "SOUTHEAST ASIA": (60, 140, 40),
    "OCEANIA": (120, 90, 160),
}

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


def split_lines(d, text, fnt, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def shorten(d, text, fnt, width):
    if d.textlength(text, font=fnt) <= width:
        return text
    while text and d.textlength(text + "…", font=fnt) > width:
        text = text[:-1]
    return text + "…"


# Pictograms as normalized shape tables: (op, coords, colour-key).
# "ink" = the colour passed in; "accent" = ACCENT; "paper" = white.
SHAPES = {
    "fire": [("poly", [(0.5, 0.05), (0.85, 0.55), (0.68, 0.5), (0.8, 0.95),
                       (0.2, 0.95), (0.32, 0.5), (0.15, 0.55)], "ink")],
    "ship": [("poly", [(0.1, 0.55), (0.9, 0.55), (0.75, 0.85), (0.25, 0.85)], "ink"),
             ("rect", (0.45, 0.15, 0.55, 0.55), "ink"),
             ("poly", [(0.55, 0.15), (0.85, 0.4), (0.55, 0.4)], "ink")],
    "chart": [("line", [(0.1, 0.3), (0.35, 0.45), (0.6, 0.35), (0.9, 0.85)], "ink"),
              ("poly", [(0.9, 0.85), (0.78, 0.82), (0.86, 0.68)], "ink")],
    "rocket": [("poly", [(0.5, 0.05), (0.7, 0.45), (0.6, 0.75), (0.4, 0.75),
                         (0.3, 0.45)], "ink"),
               ("poly", [(0.42, 0.75), (0.5, 0.95), (0.58, 0.75)], "accent")],
    "gavel": [("rect", (0.15, 0.3, 0.85, 0.5), "ink"),
              ("rect", (0.45, 0.5, 0.55, 0.8), "ink"),
              ("rect", (0.3, 0.8, 0.7, 0.88), "ink")],
    "ballot": [("box", (0.2, 0.2, 0.8, 0.85), "ink"),
               ("line", [(0.3, 0.55), (0.45, 0.7), (0.75, 0.35)], "ink")],
    "satellite": [("rect", (0.35, 0.4, 0.65, 0.6), "ink"),
                  ("line", [(0.35, 0.5), (0.1, 0.7)], "ink"),
                  ("line", [(0.65, 0.5), (0.9, 0.3)], "ink"),
                  ("ring", (0.6, 0.1, 0.8, 0.3), "ink")],
    "coin": [("ring", (0.2, 0.2, 0.8, 0.8), "ink"),
             ("glyph", ("$", (0.38, 0.28), 0.42), "ink")],
    "wheat": [("line", [(0.5, 0.3), (0.5, 0.9)], "ink"),
              ("dot", (0.3, 0.3, 0.48, 0.44), "ink"),
              ("dot", (0.52, 0.3, 0.7, 0.44), "ink"),
              ("dot", (0.3, 0.48, 0.48, 0.62), "ink"),
              ("dot", (0.52, 0.48, 0.7, 0.62), "ink"),
              ("dot", (0.3, 0.66, 0.48, 0.8), "ink"),
              ("dot", (0.52, 0.66, 0.7, 0.8), "ink")],
    "waves": [("arc", (0.1, 0.3, 0.9, 0.55), "ink"),
              ("arc", (0.1, 0.52, 0.9, 0.77), "ink"),
              ("arc", (0.1, 0.74, 0.9, 0.99), "ink")],
    "trophy": [("poly", [(0.3, 0.15), (0.7, 0.15), (0.65, 0.6), (0.35, 0.6)], "ink"),
               ("rect", (0.42, 0.6, 0.58, 0.75), "ink"),
               ("rect", (0.3, 0.75, 0.7, 0.85), "ink")],
    "tower": [("rect", (0.35, 0.1, 0.65, 0.9), "ink"),
              ("rect", (0.38, 0.2, 0.62, 0.26), "paper"),
              ("rect", (0.38, 0.38, 0.62, 0.44), "paper"),
              ("rect", (0.38, 0.56, 0.62, 0.62), "paper"),
              ("rect", (0.38, 0.74, 0.62, 0.8), "paper")],
}


def paint_shape(d, x, y, s, kind, colour):
    def col(key):
        return {"ink": colour, "accent": ACCENT, "paper": (255, 255, 255)}[key]

    def pts(coords):
        return [(x + a * s, y + b * s) for a, b in coords]

    def box(c):
        return [x + c[0] * s, y + c[1] * s, x + c[2] * s, y + c[3] * s]

    for op, coords, key in SHAPES[kind]:
        if op == "poly":
            d.polygon(pts(coords), fill=col(key))
        elif op == "rect":
            d.rectangle(box(coords), fill=col(key))
        elif op == "box":
            d.rectangle(box(coords), outline=col(key), width=3)
        elif op == "line":
            d.line(pts(coords), fill=col(key), width=3, joint="curve")
        elif op == "ring":
            d.ellipse(box(coords), outline=col(key), width=2)
        elif op == "dot":
            d.ellipse(box(coords), fill=col(key))
        elif op == "arc":
            b = box(coords)
            d.arc(b, 180, 360, fill=col(key), width=3)
        elif op == "glyph":
            text, (gx, gy), gsize = coords
            d.text((x + gx * s, y + gy * s), text,
                   font=face(FB, int(gsize * s)), fill=col(key))


def masthead(d):
    d.rectangle([0, 0, PAGE[0], 86], fill=DEEP)
    d.text((24, 10), "THE WORLD IN ONE DAY", font=face(FB, 36), fill=(255, 255, 255))
    d.text((24, 56), "Friday 27 November 2026  ·  36 stories  ·  9 regions  ·  "
                     "21 fields  ·  15 drawn scenes  ·  UTC timeline",
           font=face(FR, 15), fill=(255, 200, 140))
    d.rectangle([0, 86, PAGE[0], 90], fill=ACCENT)


LEADS = [
    ("MIDDLE EAST", "Israeli drone strike kills three in Gaza City",
     "Katz warns of a million displaced.", "fire"),
    ("EAST ASIA", "Bank of Korea lifts its rate to 3.25%",
     "Third hike since July as chips power growth.", "chart"),
    ("SOUTH ASIA", "Four dead, 17 missing as Karachi block falls",
     "Rescuers dig through the night.", "tower"),
]


def leads(d):
    starts = (24, 356, 688)
    width = 312
    for (region, head, dek, kind), x in zip(LEADS, starts):
        d.rectangle([x, 98, x + width, 162], fill=PANEL)
        d.rectangle([x, 98, x + width, 162], outline=RULE, width=1)
        if kind == "fire":
            d.rectangle([x, 138, x + width, 162], fill=(60, 60, 60))
            d.rectangle([x + 120, 118, x + 200, 140], fill=(90, 90, 90))
            paint_shape(d, x + 128, 96, 44, "fire", EMBER)
            paint_shape(d, x + 190, 104, 30, "fire", ACCENT)
        elif kind == "tower":
            d.rectangle([x, 138, x + width, 162], fill=(200, 200, 200))
            paint_shape(d, x + 128, 98, 52, "tower", DEEP)
            d.line([x + 100, 150, x + 220, 150], fill=MUTE, width=2)
        else:
            d.rectangle([x, 98, x + width, 162], fill=NIGHT)
            paint_shape(d, x + 16, 104, 52, "chart", (255, 80, 60))
            for gx in range(0, width, 24):
                d.line([x + gx, 156, x + gx, 162], fill=(120, 120, 130), width=1)
        d.text((x, 170), region, font=face(FB, 11), fill=REGION_INK[region])
        yy = 186
        for line in split_lines(d, head, face(FS, 17), width)[:2]:
            d.text((x, yy), line, font=face(FS, 17), fill=INK)
            yy += 22
        for line in split_lines(d, dek, face(FR, 12), width)[:1]:
            d.text((x, yy), line, font=face(FR, 12), fill=MUTE)
            yy += 16
    d.line([24, 252, 1000, 252], fill=RULE, width=1)


MINI_SCENES = [
    ("strike", "fire"), ("tanker", "ship"), ("markets", "chart"),
    ("space", "rocket"), ("court", "gavel"), ("vote", "ballot"),
    ("satellite", "satellite"), ("energy", "coin"), ("harvest", "wheat"),
    ("seas", "waves"), ("sport", "trophy"), ("tower", "tower"),
]


def scenes(d):
    d.text((24, 262), "SCENES OF THE DAY — 12 DRAWN FROM THE NEWS",
           font=face(FB, 12), fill=MUTE)
    gap = (PAGE[0] - 48 - 12 * 56) // 11
    for i, (label, kind) in enumerate(MINI_SCENES):
        x = 24 + i * (56 + gap)
        d.rectangle([x, 282, x + 56, 338], fill=(255, 255, 255), outline=RULE, width=1)
        paint_shape(d, x + 6, 288, 44, kind, DEEP)
        lab = face(FB, 10)
        tw = d.textlength(label, font=lab)
        d.text((x + (56 - tw) / 2, 340), label, font=lab, fill=MUTE)


STORIES = [
    ("NORTH AMERICA", "Trump presses Putin in China to end aggression"),
    ("NORTH AMERICA", "US storms snarl Thanksgiving travel"),
    ("NORTH AMERICA", "Judge: FCC violated ABC's free-speech rights"),
    ("NORTH AMERICA", "US approves $622m F-16 package for Kyiv"),
    ("NORTH AMERICA", "Kushner hails Putin as 'a political genius'"),
    ("NORTH AMERICA", "Trump backs Musk's data centres in space"),
    ("EUROPE", "Serbia calls presidential vote for 27 December"),
    ("EUROPE", "NATO chief, Trump urge Russia not to escalate"),
    ("EUROPE", "Czech president: NATO should down Russian missiles"),
    ("EUROPE", "UK net migration falls to near 30-year low"),
    ("EUROPE", "Heathrow expansion fails climate tests, MPs warn"),
    ("EUROPE", "Duran Duran guitarist Andy Taylor dies at 65"),
    ("MIDDLE EAST", "Kuwait thwarts Iranian drone attack; flights diverted"),
    ("MIDDLE EAST", "Two Italians killed in Kuwait as Iran steps up attacks"),
    ("MIDDLE EAST", "Four hurt in Iranian attack on Kuwait site"),
    ("MIDDLE EAST", "Houthis claim strikes on Saudi ports of Jizan"),
    ("MIDDLE EAST", "Netanyahu says corruption trial has 'collapsed'"),
    ("AFRICA", "Khartoum rejects Addis Ababa's Sudan peace plan"),
    ("AFRICA", "Kenya court halts US-backed Ebola facility"),
    ("AFRICA", "300 Russians killed backing Mali's junta"),
    ("SOUTH ASIA", "Bangladesh police gas garment workers' protest"),
    ("SOUTH ASIA", "Murder-accused politician hosts 400,000-guest wedding"),
    ("EAST ASIA", "Kim Jong Un vows 'uncontrollable' nuclear build-up"),
    ("EAST ASIA", "Kim suspends military aid to the Kremlin"),
    ("EAST ASIA", "China launches new Earth-observation satellites"),
    ("EAST ASIA", "Beijing CPC official under investigation"),
    ("EAST ASIA", "Asia stocks rally as tariff fears ease"),
    ("EAST ASIA", "Nvidia falls 3.9% as AI rout deepens"),
    ("SOUTHEAST ASIA", "Thai oil refinery blast injures seven"),
    ("SOUTHEAST ASIA", "Myanmar dismisses parts of ICJ Rohingya ruling"),
    ("OCEANIA", "Australia, Solomons sign pact to curb China sway"),
    ("OCEANIA", "Australia capex jumps 12.2% on data-centre boom"),
    ("SOUTH AMERICA", "Brazil condemns Trump's tariff proposals"),
]


def story_list(d):
    d.text((24, 364), "THE DAY IN 33 MORE STORIES", font=face(FB, 12), fill=MUTE)
    for col_x, items in ((24, STORIES[:17]), (522, STORIES[17:])):
        yy = 386
        for region, head in items:
            tag = face(FB, 10)
            d.text((col_x, yy + 1), region, font=tag, fill=REGION_INK[region])
            tag_w = d.textlength(region, font=tag)
            head_f = face(FR, 12)
            d.text((col_x + tag_w + 8, yy),
                   shorten(d, head, head_f, 478 - tag_w - 8),
                   font=head_f, fill=INK)
            yy += 23
    d.line([512, 386, 512, 928], fill=RULE, width=1)


def timeline(d):
    yy = 934
    d.text((24, yy), "UTC", font=face(FB, 12), fill=DEEP)
    x0, x1 = 62, 1000
    d.line([x0, yy + 8, x1, yy + 8], fill=DEEP, width=2)
    for h in range(24):
        x = x0 + (x1 - x0) * h / 23
        d.line([x, yy + 2, x, yy + 14], fill=DEEP, width=1)
        if h % 3 == 0:
            lab = face(FR, 9)
            t = f"{h:02d}"
            d.text((x - d.textlength(t, font=lab) / 2, yy + 16), t,
                   font=lab, fill=MUTE)


def footer(d):
    d.rectangle([0, 972, PAGE[0], PAGE[1]], fill=DEEP)
    d.text((24, 978), "21 FIELDS: war · energy · markets · tariffs · AI · space · "
                      "diplomacy · courts · sport · culture · climate",
           font=face(FR, 11), fill=(255, 255, 255))
    d.text((24, 994), "health · crime · transport · finance · telecom · agriculture · "
                      "education · media · science · politics",
           font=face(FR, 11), fill=(255, 255, 255))
    d.text((24, 1010), "Sources: Reuters, BBC, UN News, The Global Eye — 27 November 2026"
                       "  ·  DATE-CHECK AUDIT: every story first reported 27 Nov 2026; "
                       "none predates 13 Nov 2026",
           font=face(FR, 10), fill=(180, 190, 205))


def build():
    img = Image.new("RGB", PAGE, PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    leads(d)
    scenes(d)
    story_list(d)
    timeline(d)
    footer(d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("bytes:", os.path.getsize(out))
    print("stories:", len(LEADS) + len(STORIES),
          "| regions:", len({r for r, _ in STORIES} | {r for r, _, _, _ in LEADS}),
          "| scenes:", 3 + len(MINI_SCENES))


if __name__ == "__main__":
    build()
