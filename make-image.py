#!/usr/bin/env python3
"""THE WORLD TODAY — news-image-20261206 entry image generator.

Fresh build for the make.fun bounty "Sum up 6 December's world news in one
image" (news-image-20261206). Draws a 1024x1024 one-page newspaper with PIL:
masthead, numbers strip, 3 illustrated lead stories, 9 illustrated secondary
stories, 19 briefs, a numbered world map, a UTC timeline, and a DATE CHECK
box listing near-miss stories that were excluded because they happened or
were first reported before 6 December 2026.

Every story in the news sections happened or was first reported on Sunday
6 December 2026 (any time zone). Fixtures and deadlines later in the day
are framed as TODAY, never as results. Deterministic: no randomness, no
clock, no network. Running this script twice produces byte-identical PNGs.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 42, 32)
BLUE = (31, 58, 110)
GRAY = (90, 86, 78)
LIGHT = (232, 226, 212)
MAP_FILL = (196, 205, 190)
MAP_LINE = (70, 80, 70)
GOLD = (198, 138, 24)
SAFFRON = (214, 116, 28)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def serif_b(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"), size)


def serif(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSerif.ttf"), size)


def sans_b(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), size)


def sans(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), size)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, lines, font, fill=INK, leading=None):
    if leading is None:
        leading = font.size + 3
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- continents
# Rough equirectangular continent outlines (lon, lat). Simplified on purpose;
# a stylised newspaper map, not a survey chart.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-110, 28), (-120, 35),
     (-125, 42), (-130, 55), (-150, 60), (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 65), (-30, 70), (-22, 76), (-35, 80),
     (-55, 76), (-60, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -20), (-40, -30), (-50, -35), (-60, -40), (-70, -50),
     (-75, -55), (-75, -40), (-70, -20), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (10, -15), (12, -5), (8, 5), (0, 5), (-8, 5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 70), (40, 68), (45, 60),
     (40, 55), (35, 50), (30, 46), (28, 44), (23, 40), (20, 40), (15, 44),
     (12, 44), (8, 44), (3, 42), (0, 40), (-2, 37), (-6, 36)],
    # Asia
    [(30, 70), (40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 67), (178, 65), (170, 60), (162, 58), (158, 52),
     (150, 60), (142, 55), (140, 45), (135, 43), (130, 38), (127, 35),
     (122, 38), (120, 32), (115, 25), (110, 20), (108, 12), (105, 8),
     (100, 8), (98, 12), (95, 16), (92, 20), (90, 22), (88, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (70, 23), (66, 25), (62, 25),
     (58, 26), (55, 26), (52, 28), (50, 29), (48, 30), (44, 29), (40, 28),
     (38, 25), (35, 28), (34, 31), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -11), (137, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
]

# (number, label, lon, lat, dx, dy) — dx/dy nudge the drawn pin so close
# neighbours (Doha/Abu Dhabi) do not collide; a leader line points to the
# true spot.
PINS = [
    (1, "Jerusalem", 35.2, 31.8, 0, 0),
    (2, "Madurai", 78.1, 9.9, 0, 0),
    (3, "Doha", 51.5, 25.3, 0, 0),
    (4, "Abu Dhabi", 54.4, 24.5, 10, 8),
    (5, "Vandenberg", -120.6, 34.6, 0, 0),
    (6, "Brisbane", 153.0, -27.5, 0, 0),
    (7, "London", -0.1, 51.5, 0, 0),
    (8, "Helsinki", 24.9, 60.2, 0, 0),
    (9, "Kyiv", 30.5, 50.5, 0, 0),
    (10, "Madrid", -3.7, 40.4, 0, 0),
    (11, "Jeju", 126.5, 33.5, 0, 0),
    (12, "Kamchatka", 158.0, 53.0, 0, 0),
]


def project(lon, lat, mx, my, mw, mh):
    """Equirectangular: lon -180..180, lat 80..-60."""
    x = mx + (lon + 180.0) / 360.0 * mw
    y = my + (80.0 - lat) / 140.0 * mh
    return x, y


# ------------------------------------------------------------------ art
def lead_art_eisenkot(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=BLUE)
    # night sky stars
    for sx, sy in [(18, 14), (52, 26), (96, 10), (150, 20), (210, 12),
                   (260, 28), (300, 16), (120, 34), (180, 8)]:
        draw.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                     fill=(255, 255, 255))
    # Knesset: plinth, columns, dome
    bx, by = x + 30, y + h - 52
    draw.rectangle([bx, by, bx + 150, by + 52], fill=(240, 238, 228))
    draw.rectangle([bx - 8, by - 6, bx + 158, by], fill=(240, 238, 228))
    for i in range(5):
        cx = bx + 14 + i * 28
        draw.rectangle([cx, by - 26, cx + 10, by - 6], fill=(240, 238, 228))
    draw.pieslice([bx + 45, by - 52, bx + 105, by - 22], 180, 360,
                  fill=(240, 238, 228))
    draw.rectangle([bx + 72, by - 58, bx + 78, by - 52], fill=(240, 238, 228))
    # clock showing midnight
    cx, cy, r = x + w - 52, y + 46, 30
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
                 outline=RED, width=3)
    draw.line([cx, cy, cx, cy - r + 7], fill=INK, width=3)
    draw.line([cx, cy, cx, cy - r + 7], fill=INK, width=3)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    draw.text((cx - 22, cy + r + 4), "MIDNIGHT", font=sans_b(11),
              fill=(255, 255, 255))
    # seats bar
    bx2, by2 = x + 14, y + h - 22
    draw.rectangle([bx2, by2, bx2 + 180, by2 + 12], fill=(255, 255, 255),
                   outline=(255, 255, 255))
    draw.rectangle([bx2, by2, bx2 + 180 * 48 // 61, by2 + 12], fill=RED)
    draw.text((bx2 + 188, by2 - 1), "48 / 61", font=sans_b(11),
              fill=(255, 255, 255))


def lead_art_modi(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(250, 226, 180))
    # sun
    sx, sy = x + w - 48, y + 30
    draw.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], fill=GOLD)
    # temple gopuram: tiered tower
    tx = x + 36
    base_y = y + h - 14
    tiers = [(140, 15), (112, 14), (88, 14), (64, 14), (40, 13)]
    cy = base_y
    for tw, th in tiers:
        draw.rectangle([tx + (140 - tw) // 2, cy - th, tx + (140 + tw) // 2,
                        cy], fill=(150, 60, 30))
        cy -= th
    draw.pieslice([tx + 52, cy - 20, tx + 88, cy], 180, 360,
                  fill=(150, 60, 30))
    # small shrine at left
    draw.rectangle([tx - 28, base_y - 24, tx + 4, base_y],
                   fill=(150, 60, 30))
    draw.pieslice([tx - 26, base_y - 40, tx + 2, base_y - 24], 180, 360,
                  fill=(150, 60, 30))
    # diya lamp with flame, foreground right
    lx, ly = x + w - 62, y + h - 26
    draw.ellipse([lx - 16, ly - 4, lx + 16, ly + 10], fill=(120, 50, 20))
    draw.polygon([(lx, ly - 26), (lx - 7, ly - 8), (lx + 7, ly - 8)],
                 fill=(255, 140, 0))
    draw.polygon([(lx, ly - 18), (lx - 4, ly - 6), (lx + 4, ly - 6)],
                 fill=(255, 220, 80))


def lead_art_bitcoin(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(24, 24, 30))
    # falling chart
    pts = [(x + 16, y + 26), (x + 60, y + 34), (x + 104, y + 30),
           (x + 148, y + 52), (x + 192, y + 48), (x + 236, y + 78),
           (x + 280, y + 96)]
    draw.line(pts, fill=RED, width=4)
    draw.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 14, pts[-1][1] - 2),
                  (pts[-1][0] - 2, pts[-1][1] + 12)], fill=RED)
    # big coin
    cx, cy, r = x + 84, y + h - 46, 34
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                 outline=(255, 220, 120), width=3)
    draw.text((cx - 9, cy - 24), "B", font=sans_b(44), fill=(24, 24, 30))
    draw.text((cx + r + 12, cy - 12), "$43,195", font=sans_b(22),
              fill=(255, 255, 255))
    draw.text((cx + r + 12, cy + 14), "−3.6% TODAY", font=sans_b(12),
              fill=(255, 120, 100))


def icon_f1(draw, x, y, s):
    # checkered flag + car
    for r in range(2):
        for c in range(4):
            if (r + c) % 2 == 0:
                draw.rectangle([x + 4 + c * 7, y + 4 + r * 7,
                                x + 11 + c * 7, y + 11 + r * 7], fill=INK)
    draw.line([x + 4, y + 4, x + 4, y + 44], fill=INK, width=2)
    draw.polygon([(x + 14, y + 40), (x + 30, y + 32), (x + 52, y + 32),
                  (x + 58, y + 40)], fill=RED)
    draw.rectangle([x + 12, y + 40, x + 58, y + 46], fill=RED)
    for wx in (22, 48):
        draw.ellipse([x + wx, y + 44, x + wx + 10, y + 54], fill=INK)


def icon_forum(draw, x, y, s):
    draw.rectangle([x + 10, y + 30, x + 54, y + 52], fill=BLUE)
    draw.polygon([(x + 10, y + 30), (x + 32, y + 14), (x + 54, y + 30)],
                 fill=BLUE)
    draw.rectangle([x + 30, y + 6, x + 34, y + 16], fill=BLUE)
    for fx, fc in [(16, RED), (48, GOLD)]:
        draw.line([x + fx, y + 20, x + fx, y + 34], fill=INK, width=2)
        draw.polygon([(x + fx, y + 20), (x + fx + 10, y + 23),
                      (x + fx, y + 26)], fill=fc)


def icon_rocket(draw, x, y, s):
    draw.polygon([(x + 32, y + 4), (x + 42, y + 26), (x + 38, y + 40),
                  (x + 26, y + 40), (x + 22, y + 26)], fill=INK)
    draw.ellipse([x + 28, y + 24, x + 36, y + 32], fill=PAPER)
    draw.polygon([(x + 22, y + 36), (x + 16, y + 48), (x + 26, y + 42)],
                 fill=RED)
    draw.polygon([(x + 42, y + 36), (x + 48, y + 48), (x + 38, y + 42)],
                 fill=RED)
    draw.polygon([(x + 32, y + 40), (x + 26, y + 54), (x + 38, y + 54)],
                 fill=(255, 140, 0))
    for sx, sy in [(10, 10), (54, 12), (56, 44), (8, 46)]:
        draw.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                     fill=GOLD)


def icon_cricket(draw, x, y, s):
    # stumps + bat + ball
    for sx in (14, 20, 26):
        draw.line([x + sx, y + 30, x + sx, y + 52], fill=GOLD, width=3)
    draw.line([x + 12, y + 28, x + 30, y + 28], fill=GOLD, width=3)
    draw.polygon([(x + 40, y + 10), (x + 46, y + 12), (x + 40, y + 44),
                  (x + 34, y + 42)], fill=(180, 140, 90))
    draw.line([x + 43, y + 10, x + 48, y + 4], fill=(180, 140, 90), width=3)
    draw.ellipse([x + 48, y + 44, x + 58, y + 54], fill=RED)


def icon_football(draw, x, y, s):
    cx, cy, r = x + 32, y + 30, 22
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
                 outline=INK, width=2)
    draw.polygon([(cx - 6, cy - 8), (cx + 6, cy - 8), (cx + 9, cy + 2),
                  (cx, cy + 9), (cx - 9, cy + 2)], fill=INK)
    for ang in (90, 210, 330):
        import math
        ex = cx + int(20 * math.cos(math.radians(ang)))
        ey = cy + int(20 * math.sin(math.radians(ang)))
        draw.line([cx, cy, ex, ey], fill=INK, width=1)


def icon_exam(draw, x, y, s):
    draw.rectangle([x + 14, y + 6, x + 50, y + 54], fill=(255, 255, 255),
                   outline=INK, width=2)
    for i, ly in enumerate((16, 24, 32, 40)):
        draw.line([x + 20, y + ly, x + 44, y + ly], fill=GRAY, width=2)
    draw.line([x + 46, y + 40, x + 56, y + 52], fill=GOLD, width=4)
    draw.polygon([(x + 54, y + 50), (x + 58, y + 56), (x + 52, y + 56)],
                 fill=INK)


def icon_rescue(draw, x, y, s):
    draw.polygon([(x + 8, y + 30), (x + 32, y + 12), (x + 56, y + 30),
                  (x + 52, y + 30), (x + 52, y + 52), (x + 12, y + 52),
                  (x + 12, y + 30)], fill=BLUE)
    draw.rectangle([x + 26, y + 38, x + 38, y + 52], fill=PAPER)
    draw.ellipse([x + 24, y + 20, x + 40, y + 36], fill=RED)


def icon_quake(draw, x, y, s):
    pts = [(x + 4, y + 32), (x + 12, y + 32), (x + 16, y + 20),
           (x + 20, y + 44), (x + 24, y + 28), (x + 28, y + 36),
           (x + 32, y + 12), (x + 36, y + 50), (x + 40, y + 30),
           (x + 44, y + 36), (x + 48, y + 32), (x + 60, y + 32)]
    draw.line(pts, fill=RED, width=3)
    draw.line([x + 4, y + 54, x + 60, y + 54], fill=INK, width=2)


def icon_heat(draw, x, y, s):
    cx, cy = x + 32, y + 26
    draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(255, 140, 0))
    for i in range(8):
        import math
        a = math.radians(i * 45)
        x1 = cx + int(18 * math.cos(a))
        y1 = cy + int(18 * math.sin(a))
        x2 = cx + int(24 * math.cos(a))
        y2 = cy + int(24 * math.sin(a))
        draw.line([x1, y1, x2, y2], fill=(255, 140, 0), width=3)
    draw.rectangle([x + 44, y + 34, x + 52, y + 54], fill=(255, 255, 255),
                   outline=INK, width=2)
    draw.ellipse([x + 42, y + 50, x + 54, y + 58], fill=RED)


ICONS = [icon_f1, icon_forum, icon_rocket, icon_cricket, icon_football,
         icon_exam, icon_rescue, icon_quake, icon_heat]


# ------------------------------------------------------------------ content
LEADS = [
    {
        "art": lead_art_eisenkot,
        "kicker": "ISRAEL · GOVERNMENT",
        "headline": "EISENKOT'S MIDNIGHT DEADLINE",
        "summary": "PM-designate must tell President Herzog by midnight "
                   "tonight whether he has a government. His bloc holds "
                   "48 seats — 13 short of the 61 needed; Netanyahu's "
                   "bloc has 53.",
        "source": "AL JAZEERA",
    },
    {
        "art": lead_art_modi,
        "kicker": "INDIA · BABRI ANNIVERSARY",
        "headline": "MODI IN MADURAI ON BABRI ANNIVERSARY",
        "summary": "PM prays at Thirupparankundram temple on the 34th "
                   "anniversary of the Babri Masjid demolition; the DGP "
                   "conference ends in Tirupati.",
        "source": "THE WIRE / PMO",
    },
    {
        "art": lead_art_bitcoin,
        "kicker": "MARKETS · CRYPTO",
        "headline": "BITCOIN AT $43,195 AND FALLING",
        "summary": "Down 3.6% today, −49.3% in 2026 and −41% from its "
                   "~$87,500 September peak; below $50,000 since 4 Dec.",
        "source": "FINNHUB, 6 DEC 00:07 UTC",
    },
]

SECONDARY = [
    ("F1 FINALE TODAY IN ABU DHABI",
     "Hadjar on maiden pole, Antonelli on the front row; lights out 13:00 UTC.",
     "RACE 23 OF 23"),
    ("DOHA FORUM, DAY 2",
     "6,750 delegates from 126 countries gather in Doha.",
     "DOHA FORUM"),
    ("ONEWEB LAUNCH: 32 SATELLITES TODAY",
     "Falcon 9 lifts off from Vandenberg at 15:54 UTC today.",
     "EUTELSAT"),
    ("ASHES DAY 4 AT THE GABBA",
     "England resume 134-6, trailing Australia by 43.",
     "BBC"),
    ("TWO DERBIES ON PL SUNDAY",
     "Newcastle–Sunderland and Tottenham–Arsenal today.",
     "FIXTURES"),
    ("879,000 SIT INDIA'S UPPCS EXAM",
     "Prelims run today at 1,978 centres across Uttar Pradesh.",
     "INDIA TV"),
    ("64 RESCUED FROM BONDED LABOUR",
     "West Bengal rescues reported today by The Hindu.",
     "THE HINDU"),
    ("M4.9 QUAKE OFF KAMCHATKA",
     "Largest tremor of the day so far; no damage reported.",
     "QUAKE FEED"),
    ("AUSTRALIA'S HEATWAVE ROLLS ON",
     "Mildura forecast 40°C today as the heat persists.",
     "BOM / REUTERS"),
]

BRIEFS = [
    "DMK MLA arrested over alleged threat to a woman official. (The Hindu)",
    "Two IAS officers move Madras HC over ₹98.25-crore tender case.",
    "Tamil Nadu may get 70 SC + 4 ST seats on delimitation. (The Hindu)",
    "Finland marks 109 years of independence; ~1,700 guests at palace.",
    "Ukraine Armed Forces Day — 35 years since the 1991 law.",
    "Spain Constitution Day — 48th anniversary of 1978 referendum.",
    "F2 feature race at Yas Marina today, ahead of the Grand Prix.",
    "Doha Forum energy session opened by Malaysia's DPM.",
    "Doha Forum trust panel held today. (QNA)",
    "Korea court strikes down 49-year ban on foreign residents' politics.",
    "Jeju record 120mm downpour; 48 flights grounded.",
    "11st breach exposes 7,485 users.",
    "Korea exam-cheating probe: micro-camera AI setup.",
    "M2.5 tremor near Kilju, North Korea.",
    "Hanwha 335-billion-won SAR satellite deal.",
    "BTC 98.6% chance to end 6 Dec under $52,000. (Polymarket)",
    "Czech PM Babis begins Vietnam visit today.",
    "Northern Cyprus elects its Assembly today.",
    "RJD to expel 3 MPs who backed delimitation bills. (The Hindu)",
]

DATE_CHECK = [
    ("Hormuz tankers ablaze", "5 Dec"),
    ("Hasan executed, Fort Hood", "5 Dec"),
    ("Reko Diq attack, 8 hostages killed", "5 Dec"),
    ("Waltz named press secretary", "4 Dec"),
    ("Schumer re-elected 38–12", "1 Dec"),
    ("Nobel chair ousted", "3 Dec"),
    ("Guinea-Bissau vote postponed to Nov 2028", "was due 6 Dec"),
    ("China tunnel fire, 26 dead", "5 Dec"),
    ("Bolton sentenced", "5 Dec"),
    ("MI6: 600,000 Russian troops killed", "5 Dec"),
    ("OpenAI/Anthropic crypto statement", "5 Dec"),
    ("Greece tax portal down", "5 Dec"),
    ("Buffett dies, 96", "4 Dec"),
]

TIMELINE = [
    ("00:07 UTC", "BTC $43,195"),
    ("04:00 UTC", "Ashes Day 4"),
    ("13:00 UTC", "F1 lights out"),
    ("15:54 UTC", "OneWeb launch"),
    ("22:00 UTC", "Eisenkot deadline"),
]

NUMBERS = ("$43,195 BTC", "879,000 exam candidates",
           "32 OneWeb satellites", "6,750 Doha delegates",
           "48/61 Eisenkot seats", "120mm Jeju rain")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------------- masthead
    title = "THE WORLD TODAY"
    tf = serif_b(48)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 4), title, font=tf, fill=INK)
    d.line([12, 62, W - 12, 62], fill=INK, width=2)
    date_line = "SUNDAY 6 DECEMBER 2026"
    df = sans_b(17)
    dw = d.textlength(date_line, font=df)
    d.text(((W - dw) / 2, 68), date_line, font=df, fill=RED)
    tag = "31 STORIES FROM THE DAY  ·  VERIFIED 6 DEC 2026"
    tg = sans(11)
    d.text(((W - d.textlength(tag, font=tg)) / 2, 90), tag, font=tg,
           fill=GRAY)
    d.line([12, 106, W - 12, 106], fill=INK, width=3)
    d.line([12, 110, W - 12, 110], fill=INK, width=1)

    # ------------------------------------------------------------ numbers strip
    nf = sans_b(12)
    strip = "  ·  ".join(NUMBERS)
    d.text(((W - d.textlength(strip, font=nf)) / 2, 118), strip, font=nf,
           fill=BLUE)
    d.line([12, 140, W - 12, 140], fill=INK, width=1)

    # ------------------------------------------------------------------- leads
    col_w = 326
    xs = [12, 12 + col_w + 9, 12 + 2 * (col_w + 9)]
    y0 = 148
    art_h = 104
    d.text((12, y0), "TOP STORIES", font=sans_b(12), fill=RED)
    d.line([110, y0 + 8, W - 12, y0 + 8], fill=RED, width=1)
    y0 += 20
    for i, lead in enumerate(LEADS):
        x = xs[i]
        lead["art"](d, x, y0, col_w, art_h)
        yy = y0 + art_h + 8
        d.text((x, yy), lead["kicker"], font=sans_b(9), fill=RED)
        yy += 13
        hl = wrap(d, lead["headline"], sans_b(15), col_w)
        yy = draw_text_block(d, x, yy, hl, sans_b(15), leading=18)
        yy += 3
        sm = wrap(d, lead["summary"], sans(11), col_w)
        yy = draw_text_block(d, x, yy, sm, sans(11), leading=14)
        yy += 3
        d.text((x, yy), "— " + lead["source"], font=sans_b(9), fill=GRAY)
        if i < 2:
            d.line([x + col_w + 4, y0, x + col_w + 4, y0 + 236], fill=LIGHT,
                   width=1)
    leads_bottom = y0 + 236

    # --------------------------------------------------------------- secondary
    y0 = leads_bottom + 8
    d.line([12, y0, W - 12, y0], fill=INK, width=2)
    y0 += 8
    d.text((12, y0), "MORE FROM TODAY", font=sans_b(12), fill=RED)
    d.line([150, y0 + 8, W - 12, y0 + 8], fill=RED, width=1)
    y0 += 20
    cell_h = 68
    for r in range(3):
        for c in range(3):
            idx = r * 3 + c
            x = xs[c]
            y = y0 + r * cell_h
            head, summ, tag = SECONDARY[idx]
            # icon box
            d.rectangle([x, y, x + 62, y + 62], fill=LIGHT,
                        outline=GRAY, width=1)
            ICONS[idx](d, x, y, 62)
            tx = x + 70
            twd = col_w - 70
            hl = wrap(d, head, sans_b(11), twd)[:2]
            yy = draw_text_block(d, tx, y + 1, hl, sans_b(11), leading=13)
            # one summary line if the headline took two, else two lines
            sm = wrap(d, summ, sans(10), twd)[:2 if len(hl) == 1 else 1]
            draw_text_block(d, tx, yy + 1, sm, sans(10), leading=12)
            d.text((tx, y + cell_h - 14), tag, font=sans_b(8), fill=GRAY)
        if r < 2:
            d.line([12, y0 + (r + 1) * cell_h - 6,
                    W - 12, y0 + (r + 1) * cell_h - 6], fill=LIGHT, width=1)
    sec_bottom = y0 + 3 * cell_h

    # ------------------------------------------------------- briefs + map row
    y0 = sec_bottom + 8
    d.line([12, y0, W - 12, y0], fill=INK, width=2)
    y0 += 8
    mid = 508
    # briefs (left)
    d.text((12, y0), "ALSO ON 6 DECEMBER", font=sans_b(12), fill=RED)
    d.line([180, y0 + 8, mid - 8, y0 + 8], fill=RED, width=1)
    bf = sans(10)
    yy = y0 + 20
    for b in BRIEFS:
        d.text((12, yy), "•  " + b, font=bf, fill=INK)
        yy += 11
    briefs_end = yy
    # map (right)
    mx, my = mid + 8, y0
    mw, mh = W - 12 - mx, 164
    d.text((mx, y0), "WHERE THE NEWS HAPPENED", font=sans_b(12), fill=RED)
    d.line([mx + 218, y0 + 8, W - 12, y0 + 8], fill=RED, width=1)
    map_y = y0 + 20
    d.rectangle([mx, map_y, mx + mw, map_y + mh], fill=(238, 236, 224),
                outline=GRAY, width=1)
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 80, mx, map_y, mw, mh)
        d.line([gx, map_y, gx, map_y + mh], fill=(220, 218, 205), width=1)
    for lat in (60, 30, 0, -30):
        _, gy = project(0, lat, mx, map_y, mw, mh)
        d.line([mx, gy, mx + mw, gy], fill=(220, 218, 205), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, map_y, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=MAP_FILL, outline=MAP_LINE)
    pin_font = sans_b(9)
    for num, label, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat, mx, map_y, mw, mh)
        qx, qy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, qx, qy], fill=RED, width=1)
        d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        tw = d.textlength(t, font=pin_font)
        d.text((qx - tw / 2, qy - 6), t, font=pin_font,
               fill=(255, 255, 255))
    # map legend
    leg = ("1 Jerusalem · 2 Madurai · 3 Doha · 4 Abu Dhabi · 5 Vandenberg · "
           "6 Brisbane · 7 London · 8 Helsinki · 9 Kyiv · 10 Madrid · "
           "11 Jeju · 12 Kamchatka")
    lf = sans(9)
    leg_lines = wrap(d, leg, lf, mw)
    yy = map_y + mh + 4
    yy = draw_text_block(d, mx, yy, leg_lines, lf, leading=11)
    briefs_map_bottom = max(briefs_end, yy)

    # ------------------------------------------------------------ UTC timeline
    y0 = briefs_map_bottom + 6
    d.line([12, y0, W - 12, y0], fill=INK, width=1)
    y0 += 6
    d.text((12, y0), "THE DAY IN UTC", font=sans_b(11), fill=RED)
    tl = "   ·   ".join("%s  %s" % t for t in TIMELINE)
    tf2 = sans(10)
    d.text((150, y0 + 1), tl, font=tf2, fill=INK)
    y0 += 19

    # --------------------------------------------------------------- date check
    d.line([12, y0, W - 12, y0], fill=INK, width=1)
    y0 += 6
    d.text((12, y0), "DATE CHECK — NOT 6 DECEMBER NEWS (EXCLUDED)",
           font=sans_b(11), fill=RED)
    y0 += 16
    dc = sans(9)
    dc_cols = [12, 352, 692]
    for i, (item, when) in enumerate(DATE_CHECK):
        cx = dc_cols[i // 5]
        cy = y0 + (i % 5) * 11
        d.text((cx, cy), "✕  %s — %s" % (item, when), font=dc, fill=GRAY)
    y0 += 5 * 11 + 4

    # ------------------------------------------------------------------ footer
    d.line([12, y0, W - 12, y0], fill=INK, width=2)
    y0 += 5
    foot = ("Sources: Al Jazeera · The Wire · Finnhub · The Hindu · Reuters "
            "diary · Doha Forum · Eutelsat · BBC. Every story happened or "
            "was first reported on 6 Dec 2026; near-misses are in DATE CHECK.")
    ff = serif(9)
    d.text((12, y0), foot, font=ff, fill=GRAY)

    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("saved", OUT, len(data), "bytes",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
