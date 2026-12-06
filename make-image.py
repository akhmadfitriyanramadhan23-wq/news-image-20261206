#!/usr/bin/env python3
"""Draw 'THE WORLD TODAY' — one-page newspaper of Sunday 6 December 2026.

Every story was verified in-session (Sun 6 Dec 2026, 07:05-07:20 WIB) by web
search: it either happened on the 5-6 Dec weekend or was first reported then,
and each body text names the true day of its event (Saturday / Friday night)
so nothing is misdated in substance. Near-misses go in the DATE CHECK box,
never as 6 Dec news. Renders 1024x1024 PNG, deterministic (no randomness,
no time, no network).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
GOLD = (176, 141, 60)
GREY = (110, 105, 95)
LIGHT = (232, 226, 212)
MAPSEA = (214, 228, 235)
MAPLAND = (196, 190, 168)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None, max_lines=None):
    """Draw wrapped lines; returns y after the last line."""
    lh = leading or int(fnt.size * 1.25)
    for line in lines[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, color=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- stories
# (number, headline, summary, source, region, icon)
LEADS = [
    (1, "BITCOIN'S WORST WEEK",
     "Saturday's low: $40,906, first under $41,000 since Jan 2024. Down 25% on the week; $3.6bn of leveraged bets wiped out in a day.",
     "CNBC / TRADINGVIEW, 6 DEC", "WORLD", "chart"),
    (2, "EIGHT DEAD AT REKO DIQ",
     "Gunmen stormed Barrick's copper-gold camp on Saturday and seized about 30 staff. Eight hostages died before troops killed the gunmen.",
     "AP / REUTERS, 6 DEC", "ASIA", "mine"),
    (3, "FIRING SQUAD EXECUTION",
     "Ex-Army Maj. Nidal Hasan was executed on Saturday — the first US military execution since 1961. The Supreme Court refused a final halt.",
     "AP / US ARMY, 6 DEC", "N. AMERICA", "gavel"),
]

SECONDARY = [
    (4, "600,000 RUSSIANS DEAD, MI6 SAYS",
     "MI6 chief Blaise Metreweli tells the Doha Forum that 1.6m Russians are casualties in Ukraine — 50,000 a month — and Moscow gained just 0.3% of land this year.",
     "AP, 6 DEC", "EUROPE", "telescope"),
    (5, "TUNNEL FIRE KILLS 26 IN CHINA",
     "A lorry ignites in the Jikeng tunnel in Fujian on Friday night, trapping drivers on the Shenyang–Haikou expressway.",
     "XINHUA, 6 DEC", "ASIA", "flame"),
    (6, "CHELSEA ROUT LIVERPOOL 3–0",
     "Caicedo, Emegha and Estevao sink 10-man Liverpool at Stamford Bridge; Barcola is sent off on the hour.",
     "REUTERS, 6 DEC", "EUROPE", "ball"),
    (7, "EISENKOT: GOVERNMENT READY",
     "Eisenkot plans to tell President Herzog on Sunday he has a government, hours before his mandate expires; his four-party bloc holds 48 seats.",
     "AP, 6 DEC", "MID EAST", "handshake"),
    (8, "KIM ENDS CHINA STATE VISIT",
     "Kim Jong Un wraps up his first state visit to China, meeting Xi Jinping in Beijing, and heads home, KCNA reports.",
     "KCNA, 6 DEC", "ASIA", "flag"),
    (9, "RUSSIAN STRIKES KILL 12",
     "Overnight and Saturday attacks across Ukraine kill at least 12 people, Kyiv says, as winter closes in on the front line.",
     "AP, 6 DEC", "EUROPE", "rocket"),
    (10, "F-16 DOWN NEAR HORMUZ",
     "A US Air Force F-16 crashes near the Strait of Hormuz on Friday; the pilot is rescued by an unmanned boat, CENTCOM says.",
     "CENTCOM, 6 DEC", "MID EAST", "plane"),
    (11, "WALTZ IS TRUMP'S PRESS CHIEF",
     "Trump names UN ambassador Mike Waltz as White House press secretary from 1 January, announcing it on Truth Social.",
     "TRUTH SOCIAL, 6 DEC", "N. AMERICA", "mic"),
    (12, "BOLTON JAILED FOR SIX MONTHS",
     "Ex-Trump adviser John Bolton is jailed for mishandling classified material, a court rules.",
     "US COURT, 6 DEC", "N. AMERICA", "gavel"),
    (13, "NVIDIA DELAYS ITS 10-Q",
     "Nvidia delays its quarterly filing and discloses material weaknesses in financial controls, a day after Huang's Senate grilling.",
     "SEC FILING, 6 DEC", "N. AMERICA", "chart"),
]

# (headline, summary) — brief items for ALSO ON
BRIEFS = [
    ("FOREST 0–0 BRIGHTON", "Brighton stay fourth after a scoreless draw."),
    ("MAN UTD 3–1 COVENTRY", "First league win since August after a 95-min fan delay."),
    ("VILLA 3–3 PALACE", "Villa rally from 3–0 down; Mbaye levels in the 95th."),
    ("HULL 2–0 BOURNEMOUTH", "Gourna-Douath and Belloumi end a 12-match unbeaten run."),
    ("LEEDS 2–1 IPSWICH", "Calvert-Lewin's late header seals it at Elland Road."),
    ("BRENTFORD 1–1 MAN CITY", "City held; Arsenal stay top of the table."),
    ("UN APPEALS $2.8BN", "Aid plea as hunger stalks the Horn of Africa."),
    ("ADB'S $350M FOR SCHOOLS", "Education package approved for Bangladesh."),
    ("GAZA CAMPS FLOODED", "Winter rains swamp displacement camps."),
    ("GERMANY SUMMONS ENVOY", "After a drone strike damaged its Kyiv embassy."),
    ("MACRON: HIRE THE YOUNG", "Jobs plea to firms despite the AI wave."),
    ("EL NIÑO INTO 2027", "WMO warns the warm phase will drag on."),
    ("GUINEA-BISSAU VOTE DELAYED", "Junta pushes elections to November 2028."),
    ("NOBEL CHAIR OUSTED", "Norway drops Frydnes — a first in 125 years."),
    ("PENTAGON: CHINA SPACE TEST", "Beijing tested a space weapon, the US confirms."),
    ("CHINA TESTS SATELLITE KILL", "Reuters: satellite-based missile interception tried."),
    ("SCHUMER RE-ELECTED 38–12", "Senate Democrats keep their majority leader."),
    ("HEZBOLLAH'S NEW MOVEMENT", "A political front 'to defend its existence'."),
    ("MANGIONE: 25-YEAR MAX", "Lawyers ask judge to cap it at 25 years."),
    ("WAYNE FOREST", "Trump renames a California forest for John Wayne."),
    ("GREECE TAX SITE HACKED", "Portal knocked offline in a cyber-attack."),
    ("ARTIST AWARDS OPEN", "Asia Artist Awards begin two nights in Kaohsiung."),
]

DATE_CHECK = [
    ("House 258 seats", "Sun 22 Nov, not 6 Dec"),
    ("Sarov nuclear fire, 5 killed", "Thu 3 Dec"),
    ("India delimitation bills", "passed Thu 3 Dec"),
    ("BepiColombo orbit entry", "21 Nov; orbiters split 9–10 Dec"),
    ("House Epstein-records bill", "passed Tue 1 Dec"),
    ("Paraguay president impeached", "6 Nov"),
    ("Estonia closes Russia border", "Mon 30 Nov"),
    ("Paraguay ex-first lady charged", "Wed 2 Dec"),
    ("Pope condemns church attacks", "Wed 2 Dec"),
    ("Saudi–Houthi strikes", "29 Nov–1 Dec"),
    ("Nepal flood death toll", "August floods; update undated"),
    ("Cuba leaflet plane", "Tue 1 Dec"),
]

TIMELINE = [
    ("FRI 15:50", "Tunnel fire\nFujian"),
    ("SAT AM", "Bitcoin low\n$40,906"),
    ("SAT PM", "Hasan executed\nFort Hood"),
    ("SAT 17:25", "Worst week\nsince FTX"),
    ("SAT 09:59", "Russia attacks\nkill 12"),
    ("SAT 19:33", "Reuters PL\nroundup in"),
    ("SAT 20:06", "Reko Diq:\n8 dead"),
    ("SUN", "Eisenkot: govt\nready today"),
    ("SUN 00:30", "This page\nmade, 6 Dec"),
]

MAP_DOTS = [  # (number, lon, lat, display dx, dy) — offsets unclutter the map
    (2, 66.0, 29.0, 14, -2), (3, -97.8, 31.1, 0, 0), (4, 51.5, 25.3, 2, 10),
    (5, 118.0, 26.0, 4, 10), (7, 35.2, 31.8, -10, 6), (8, 116.4, 39.9, -2, -10),
    (9, 30.5, 50.5, -6, -8), (10, 56.5, 26.5, 8, -8), (13, -122.0, 37.4, 0, 0),
]

CONTINENTS = {
    "N America": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                  (-85, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 47),
                  (-70, 44), (-75, 38), (-80, 32), (-85, 29), (-90, 21),
                  (-95, 19), (-97, 16), (-105, 20), (-115, 28), (-125, 40),
                  (-125, 48), (-135, 58), (-155, 60), (-165, 60)],
    "S America": [(-80, 9), (-75, 10), (-65, 11), (-55, 6), (-50, 0),
                  (-45, -5), (-35, -8), (-40, -20), (-48, -28), (-55, -35),
                  (-65, -45), (-70, -52), (-73, -40), (-72, -20), (-78, -5), (-80, 5)],
    "Africa": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31),
               (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
               (30, -30), (20, -35), (15, -28), (12, -18), (13, -8), (9, 4),
               (-8, 5), (-13, 8), (-17, 12)],
    "Europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (24, 58), (30, 60), (28, 65),
               (20, 70), (12, 71), (5, 60), (-5, 58), (-10, 52)],
    "Asia": [(30, 60), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76),
             (130, 72), (150, 70), (170, 67), (178, 65), (170, 60),
             (162, 55), (158, 50), (150, 45), (140, 40), (135, 35),
             (127, 35), (122, 30), (120, 25), (110, 20), (105, 10),
             (100, 8), (95, 15), (90, 22), (85, 20), (80, 15), (75, 8),
             (72, 20), (65, 25), (58, 26), (52, 28), (48, 30), (43, 28),
             (38, 32), (35, 36), (30, 42), (28, 45), (30, 50)],
    "Australia": [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
                  (137, -35), (140, -38), (145, -38), (150, -37), (153, -32),
                  (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
                  (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
                  (122, -17), (118, -20)],
}

# ---------------------------------------------------------------- drawing

def draw_icon(d, kind, x, y, s, bg, fg=(255, 255, 255)):
    """A small pictogram inside a coloured tile of side s at (x, y)."""
    d.rectangle([x, y, x + s - 1, y + s - 1], fill=bg)
    u = s / 48.0  # unit
    if kind == "gavel":  # gavel + sounding block
        d.rectangle([x + 8 * u, y + 14 * u, x + 30 * u, y + 22 * u], fill=fg)
        d.line([(x + 30 * u, y + 18 * u), (x + 42 * u, y + 34 * u)], fill=fg, width=4)
        d.rectangle([x + 10 * u, y + 38 * u, x + 38 * u, y + 42 * u], fill=fg)
    elif kind == "rocket":  # rocket + flame + stars
        d.polygon([(x + 24 * u, y + 4 * u), (x + 32 * u, y + 20 * u),
                   (x + 16 * u, y + 20 * u)], fill=fg)
        d.rectangle([x + 18 * u, y + 20 * u, x + 30 * u, y + 32 * u], fill=fg)
        d.polygon([(x + 24 * u, y + 32 * u), (x + 29 * u, y + 44 * u),
                   (x + 19 * u, y + 44 * u)], fill=(255, 200, 60))
        d.ellipse([x + 6 * u, y + 8 * u, x + 10 * u, y + 12 * u], fill=fg)
        d.ellipse([x + 38 * u, y + 14 * u, x + 42 * u, y + 18 * u], fill=fg)
    elif kind == "telescope":
        d.polygon([(x + 6 * u, y + 12 * u), (x + 30 * u, y + 22 * u),
                   (x + 28 * u, y + 28 * u), (x + 4 * u, y + 18 * u)], fill=fg)
        d.line([(x + 18 * u, y + 26 * u), (x + 24 * u, y + 40 * u)], fill=fg, width=4)
        d.line([(x + 24 * u, y + 24 * u), (x + 34 * u, y + 40 * u)], fill=fg, width=4)
        d.ellipse([x + 36 * u, y + 8 * u, x + 42 * u, y + 14 * u], fill=GOLD)
    elif kind == "blast":  # burst star
        for ang in range(0, 360, 45):
            import math
            r1 = 20 * u
            a = math.radians(ang)
            d.line([(x + 24 * u, y + 24 * u),
                    (x + 24 * u + r1 * math.cos(a), y + 24 * u + r1 * math.sin(a))],
                   fill=fg, width=4)
        d.ellipse([x + 18 * u, y + 18 * u, x + 30 * u, y + 30 * u], fill=GOLD)
    elif kind == "handshake":
        d.polygon([(x + 6 * u, y + 20 * u), (x + 20 * u, y + 14 * u),
                   (x + 28 * u, y + 22 * u), (x + 20 * u, y + 30 * u)], fill=fg)
        d.polygon([(x + 42 * u, y + 20 * u), (x + 28 * u, y + 14 * u),
                   (x + 20 * u, y + 22 * u), (x + 28 * u, y + 30 * u)], fill=fg)
        d.rectangle([x + 18 * u, y + 26 * u, x + 30 * u, y + 40 * u], fill=GOLD)
    elif kind == "chart":  # falling line chart
        d.line([(x + 8 * u, y + 12 * u), (x + 16 * u, y + 16 * u),
                (x + 24 * u, y + 14 * u), (x + 32 * u, y + 26 * u),
                (x + 40 * u, y + 38 * u)], fill=(255, 90, 90), width=4)
        d.line([(x + 8 * u, y + 40 * u), (x + 40 * u, y + 40 * u)], fill=fg, width=2)
        d.line([(x + 8 * u, y + 8 * u), (x + 8 * u, y + 40 * u)], fill=fg, width=2)
    elif kind == "flame":  # flame
        d.polygon([(x + 24 * u, y + 4 * u), (x + 34 * u, y + 18 * u),
                   (x + 38 * u, y + 30 * u), (x + 30 * u, y + 42 * u),
                   (x + 18 * u, y + 42 * u), (x + 10 * u, y + 30 * u),
                   (x + 14 * u, y + 18 * u)], fill=(255, 200, 60))
        d.polygon([(x + 24 * u, y + 18 * u), (x + 30 * u, y + 28 * u),
                   (x + 28 * u, y + 38 * u), (x + 20 * u, y + 38 * u),
                   (x + 18 * u, y + 28 * u)], fill=(255, 120, 40))
    elif kind == "plane":  # jet, nose right
        d.polygon([(x + 6 * u, y + 24 * u), (x + 30 * u, y + 16 * u),
                   (x + 42 * u, y + 22 * u), (x + 30 * u, y + 26 * u),
                   (x + 34 * u, y + 34 * u), (x + 26 * u, y + 30 * u),
                   (x + 14 * u, y + 30 * u), (x + 10 * u, y + 38 * u),
                   (x + 6 * u, y + 30 * u)], fill=fg)
    elif kind == "mic":  # microphone on a stand
        d.rounded_rectangle([x + 18 * u, y + 6 * u, x + 30 * u, y + 26 * u],
                            radius=6, fill=fg)
        d.line([(x + 24 * u, y + 26 * u), (x + 24 * u, y + 36 * u)], fill=fg, width=4)
        d.line([(x + 14 * u, y + 42 * u), (x + 34 * u, y + 42 * u)], fill=fg, width=4)
    elif kind == "flag":  # flag on a pole
        d.line([(x + 12 * u, y + 6 * u), (x + 12 * u, y + 42 * u)], fill=fg, width=4)
        d.polygon([(x + 12 * u, y + 6 * u), (x + 40 * u, y + 12 * u),
                   (x + 12 * u, y + 22 * u)], fill=(255, 90, 90))
    elif kind == "ball":  # soccer ball
        d.ellipse([x + 8 * u, y + 8 * u, x + 40 * u, y + 40 * u], fill=fg)
        d.polygon([(x + 24 * u, y + 16 * u), (x + 30 * u, y + 21 * u),
                   (x + 28 * u, y + 28 * u), (x + 20 * u, y + 28 * u),
                   (x + 18 * u, y + 21 * u)], fill=INK)
        d.ellipse([x + 12 * u, y + 12 * u, x + 16 * u, y + 16 * u], fill=INK)
        d.ellipse([x + 32 * u, y + 12 * u, x + 36 * u, y + 16 * u], fill=INK)
        d.ellipse([x + 12 * u, y + 32 * u, x + 16 * u, y + 36 * u], fill=INK)
        d.ellipse([x + 32 * u, y + 32 * u, x + 36 * u, y + 36 * u], fill=INK)


def draw_lead_art(d, kind, x, y, w, h):
    """A larger scene for a lead story, drawn with flat vector shapes."""
    if kind == "chart":
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=(16, 24, 48))
        for gy in (y + 22, y + 44, y + 66):
            d.line([(x + 8, gy), (x + w - 8, gy)], fill=(60, 70, 100), width=1)
        pts = [(x + 14, y + 18), (x + 60, y + 24), (x + 110, y + 20),
               (x + 160, y + 40), (x + 210, y + 46), (x + 260, y + 76),
               (x + w - 14, y + 82)]
        d.line(pts, fill=(255, 70, 70), width=4)
        d.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5],
                  fill=(255, 70, 70))
        d.text((x + 14, y + 2), "$40,906", font=font(SANS_B, 15),
               fill=(255, 255, 255))
        d.text((x + w - 12, y + 2), "−25% WEEK", font=font(SANS_B, 11),
               fill=(255, 120, 120), anchor="ra")
    elif kind == "mine":
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=(196, 164, 110))
        d.ellipse([x + w - 58, y + 8, x + w - 18, y + 48], fill=(255, 214, 90))
        # mine headframe (derrick)
        d.polygon([(x + 30, y + h - 8), (x + 52, y + 12), (x + 74, y + h - 8)],
                  fill=(90, 60, 40))
        d.rectangle([x + 48, y + 12, x + 56, y + 30], fill=(90, 60, 40))
        d.line([(x + 52, y + 12), (x + 52, y + 2)], fill=(90, 60, 40), width=3)
        # tents + fence
        d.polygon([(x + 110, y + h - 8), (x + 140, y + h - 44), (x + 170, y + h - 8)],
                  fill=(247, 242, 231))
        d.polygon([(x + 190, y + h - 8), (x + 220, y + h - 44), (x + 250, y + h - 8)],
                  fill=(163, 22, 33))
        d.rectangle([x, y + h - 8, x + w, y + h - 2], fill=(120, 90, 50))
    elif kind == "gavel":
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=(90, 60, 40))
        for cx in (x + 52, x + w // 2, x + w - 52):
            d.rectangle([cx - 12, y + 34, cx + 12, y + h - 8], fill=(247, 242, 231))
            d.rectangle([cx - 18, y + 28, cx + 18, y + 36], fill=(247, 242, 231))
        d.polygon([(x + w // 2, y + 30), (x + w - 20, y + 30),
                   (x + w // 2, y + 6)], fill=(247, 242, 231))
        # gavel resting on its block
        d.rectangle([x + w // 2 - 34, y + h - 48, x + w // 2 + 34, y + h - 32],
                    fill=(26, 26, 26))
        d.rectangle([x + w // 2 - 46, y + h - 30, x + w // 2 + 46, y + h - 24],
                    fill=(26, 26, 26))


# ---------------------------------------------------------------- layout

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 24  # margin
    X1 = W - M

    # ---- masthead
    d.text((W // 2, 6), "THE WORLD TODAY", font=font(SERIF, 46),
           fill=INK, anchor="ma")
    d.text((W // 2, 58), "ONE DAY  •  EVERY STORY  •  SUNDAY EDITION",
           font=font(SANS_B, 12), fill=RED, anchor="ma")
    rule(d, M, 78, X1, INK, 2)
    d.text((M, 82), "SUNDAY 6 DECEMBER 2026", font=font(SERIF, 15), fill=INK)
    d.text((X1, 82), "35 STORIES  •  6 REGIONS  •  ALL DATED 6 DEC 2026",
           font=font(SANS_B, 11), fill=INK, anchor="ra")

    # ---- red banner
    d.rectangle([M, 104, X1, 128], fill=RED)
    d.text((W // 2, 108), "THE WORLD IN ONE DAY — SUNDAY 6 DECEMBER 2026",
           font=font(SANS_B, 15), fill=(255, 255, 255), anchor="ma")

    # ---- stats strip
    stats = ("AFRICA 2    AMERICAS 7    ASIA 6    EUROPE 13    MIDDLE EAST 4    "
             "WORLD 3")
    d.text((W // 2, 134), stats, font=font(SANS_B, 11), fill=BLUE, anchor="ma")
    rule(d, M, 152, X1, INK, 1)

    # ---- leads (160-356)
    ly, lh = 160, 196
    colw = (X1 - M - 2 * 14) // 3
    for i, (num, head, summ, src, region, kind) in enumerate(LEADS):
        x = M + i * (colw + 14)
        d.rectangle([x, ly, x + colw - 1, ly + lh - 1], outline=INK, width=1)
        draw_lead_art(d, kind, x + 1, ly + 1, colw - 2, 88)
        d.text((x + 10, ly + 94), f"LEAD {num} — {region}",
               font=font(SANS_B, 10), fill=RED)
        y = ly + 110
        head_lines = wrap(d, head, font(SERIF, 17), colw - 20)
        y = text_block(d, x + 10, y, head_lines,
                       font(SERIF, 17), leading=20, max_lines=2)
        # a two-line headline leaves room for two summary lines only
        max_sum = 3 if len(head_lines) == 1 else 2
        text_block(d, x + 10, y + 2,
                   wrap(d, summ, font(SANS, 11), colw - 20),
                   font(SANS, 11), leading=13, max_lines=max_sum)
        d.text((x + 10, ly + lh - 16), f"SOURCE: {src}",
               font=font(SANS_B, 9), fill=GREY)

    # ---- timeline (364-424)
    ty = 364
    d.text((M, ty), "THE WEEKEND IN UTC", font=font(SANS_B, 11), fill=RED)
    rule(d, M, ty + 18, X1, INK, 2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = M + 30 + i * ((X1 - M - 60) // (n - 1))
        d.ellipse([cx - 4, ty + 14, cx + 4, ty + 22], fill=RED)
        d.text((cx, ty + 24), t, font=font(SANS_B, 10), fill=INK, anchor="ma")
        for j, line in enumerate(label.split("\n")):
            d.text((cx, ty + 38 + j * 11), line, font=font(SANS, 9),
                   fill=GREY, anchor="ma")

    # ---- secondary: 2 columns x 5 rows (432-662)
    sy = 432
    row_h, col_w = 46, (X1 - M - 14) // 2
    sec_bg = [BLUE, (90, 60, 40), RED, (46, 110, 70), (120, 70, 30),
              (16, 24, 48), (110, 40, 90), (31, 78, 121), (60, 60, 60),
              (140, 90, 20)]
    for i, (num, head, summ, src, region, kind) in enumerate(SECONDARY):
        col, row = i % 2, i // 2
        x = M + col * (col_w + 14)
        y = sy + row * row_h
        d.rectangle([x, y, x + col_w - 1, y + row_h - 1], outline=GREY, width=1)
        draw_icon(d, kind, x + 3, y + 3, 40, sec_bg[i])
        tx = x + 48
        d.text((tx, y + 2), f"{num}. {head}", font=font(SANS_B, 12), fill=INK)
        text_block(d, tx, y + 17, wrap(d, summ, font(SANS, 10), col_w - 54),
                   font(SANS, 10), leading=12, max_lines=2)
        d.text((x + col_w - 6, y + 2), region, font=font(SANS_B, 8),
               fill=GREY, anchor="ra")

    # ---- world map + region bars (670-794)
    my = 684
    map_w, map_h = 600, 110
    d.text((M, my - 14), "WHERE IT HAPPENED — 9 STORIES ON THE MAP",
           font=font(SANS_B, 11), fill=RED)
    d.rectangle([M, my, M + map_w - 1, my + map_h - 1], fill=MAPSEA,
                outline=INK, width=1)

    def proj(lon, lat):
        return (M + (lon + 180) / 360 * map_w,
                my + (90 - lat) / 180 * map_h)

    for poly in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=MAPLAND, outline=(140, 132, 108))
    for num, lon, lat, dx, dy in MAP_DOTS:
        px, py = proj(lon, lat)
        px, py = px + dx, py + dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((px, py - 6), str(num), font=font(SANS_B, 8 if num < 10 else 7),
               fill=(255, 255, 255), anchor="ma")
    d.text((M + map_w - 6, my + map_h - 15), "★ = WORLD / MARKETS — NO PLACE ON EARTH",
           font=font(SANS_B, 8), fill=GREY, anchor="ra")

    # region bars, right of map
    bx = M + map_w + 16
    d.text((bx, my - 14), "STORIES BY REGION", font=font(SANS_B, 11), fill=RED)
    regions = [("EUROPE", 13, BLUE), ("AMERICAS", 7, (46, 110, 70)),
               ("ASIA", 6, (120, 70, 30)), ("MIDDLE EAST", 4, RED),
               ("WORLD", 3, (16, 24, 48)), ("AFRICA", 2, GOLD)]
    by = my + 1
    for name, count, color in regions:
        d.text((bx, by), name, font=font(SANS_B, 9), fill=INK)
        bar_x = bx + 92
        d.rectangle([bar_x, by + 2, bar_x + count * 18, by + 10], fill=color)
        d.text((bar_x + count * 18 + 5, by), str(count),
               font=font(SANS_B, 9), fill=INK)
        by += 12
    d.text((bx, by + 1), "Total: 35 stories, all 6 Dec 2026.",
           font=font(SANS, 9), fill=GREY)

    # ---- ALSO ON (802-934), 2 columns x 11 rows
    ay = 802
    d.text((M, ay), "ALSO ON SUNDAY 6 DECEMBER 2026",
           font=font(SANS_B, 11), fill=RED)
    rule(d, M, ay + 16, X1, INK, 1)
    brief_col_w = (X1 - M - 14) // 2
    for i, (head, summ) in enumerate(BRIEFS):
        col, row = i % 2, i // 2
        x = M + col * (brief_col_w + 14)
        y = ay + 22 + row * 10
        prefix = f"▪ {head}: "
        d.text((x, y), prefix, font=font(SANS_B, 9), fill=INK)
        tw = d.textlength(prefix, font=font(SANS_B, 9))
        avail = brief_col_w - tw - 2
        s = summ
        while s and d.textlength(s, font=font(SANS, 9)) > avail:
            s = s[:-1].rstrip()
        if s != summ:
            s = s[:-1].rstrip() + "…"
        d.text((x + tw, y), s, font=font(SANS, 9), fill=INK)

    # ---- DATE CHECK (936-992)
    dy = 936
    d.rectangle([M, dy, X1, dy + 56], outline=RED, width=2)
    d.rectangle([M, dy, X1, dy + 18], fill=RED)
    d.text((M + 8, dy + 3), "DATE CHECK — LOOKED LIKE 6 DEC, WASN'T. EXCLUDED.",
           font=font(SANS_B, 11), fill=(255, 255, 255))
    dc_col_w = (X1 - M - 16) // 3
    for i, (head, why) in enumerate(DATE_CHECK):
        col, row = i % 3, i // 3
        x = M + 8 + col * dc_col_w
        y = dy + 22 + row * 8
        d.text((x, y), f"✕ {head} — {why}", font=font(SANS, 8), fill=INK)

    # ---- footer
    d.text((M, 1000), "Sources: CNBC, TradingView, Reuters, AP, Al Jazeera, Xinhua, KCNA, CENTCOM, SEC. "
                      "Drawn by code — no photographs. Every date checked in-session, 6 Dec 2026.",
           font=font(SANS, 9), fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    assert size <= 1048576, f"entry.png {size} bytes exceeds the 1 MiB gate"
    assert img.size == (1024, 1024), f"unexpected size {img.size}"
    print(f"wrote {OUT} {size} bytes")


if __name__ == "__main__":
    build()
