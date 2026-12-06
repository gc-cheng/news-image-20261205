#!/usr/bin/env python3
"""Render the Saturday 5 December 2026 world-news broadsheet (1024x1024).

Every story was verified against a source dated 5 December 2026 (an event
that happened, or was first reported, on that day). Every scene is drawn
flat in code with Pillow; no photographs, no network at build time.
Deterministic: the same input always produces the same PNG bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (26, 26, 26)
INK_SOFT = (74, 74, 74)
RULE = (169, 155, 128)
RED = (168, 30, 30)
RED_DK = (122, 18, 18)
NAVY = (31, 58, 95)
NAVY_DK = (18, 36, 63)
GOLD = (196, 141, 16)
GREEN = (30, 125, 50)
AMBER = (176, 124, 8)
CARD_BG = (255, 252, 245)
CARD_LINE = (120, 110, 92)
CREAM_LINE = (210, 198, 170)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", 40)
SERIF = ImageFont.truetype(FD + "DejaVuSerif.ttf", 13)
SANS_B = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 13)
SANS = ImageFont.truetype(FD + "DejaVuSans.ttf", 11)
SANS_SM = ImageFont.truetype(FD + "DejaVuSans.ttf", 10)
SANS_XS = ImageFont.truetype(FD + "DejaVuSans.ttf", 9)
SANS_XXS = ImageFont.truetype(FD + "DejaVuSans.ttf", 8)
SANS_B_SM = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 10)
SANS_B_XS = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 9)
SANS_B_XXS = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 8)
SANS_B_LG = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 17)
SANS_B_MD = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 12)
STAT_N = ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 24)
STAT_L = ImageFont.truetype(FD + "DejaVuSans.ttf", 8)

# ---------------------------------------------------------------- data
# badge: CONFIRMED = official count or several outlets
#        OFFICIAL  = an authority's own word
#        REPORTED  = one outlet
#        CLAIM     = one side's word, unverified
BADGE_FILL = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "REPORTED": AMBER,
    "CLAIM": RED_DK,
}

FEATURES = [
    {
        "num": 1, "region": "N. AMERICA", "kicker": "FORT HOOD \u00b7 JUSTICE",
        "badge": "CONFIRMED",
        "headline": "Army executes Fort Hood gunman by firing squad",
        "body": ("Former Maj. Nidal Hasan was executed by firing squad at "
                 "Fort Hood, Texas, where he killed 13 people in 2009 "
                 "\u2014 the first US military execution in 65 years."),
        "why": ("The first military execution since 1961, and the first "
                "by firing squad since the Second World War."),
        "source": "AP", "tag": "1ST IN 65 YEARS",
    },
    {
        "num": 2, "region": "EUROPE", "kicker": "KYIV \u00b7 WAR",
        "badge": "CONFIRMED",
        "headline": "Russian missiles kill at least 12, hit Kyiv and a Dnipro dam",
        "body": ("Russian attacks killed at least 12 people across Ukraine "
                 "overnight and on Saturday, Ukrainian officials said, "
                 "after missiles targeted Kyiv and a dam across the "
                 "Dnipro."),
        "why": ("Strikes on the dam threaten power and water for millions "
                "as winter sets in."),
        "source": "AP", "tag": "12 DEAD \u00b7 KYIV + DNIPRO",
    },
    {
        "num": 3, "region": "SOUTH ASIA", "kicker": "REKO DIQ \u00b7 ATTACK",
        "badge": "CONFIRMED",
        "headline": "Gunmen kill eight, seize hostages at Reko Diq",
        "body": ("Militants stormed the Reko Diq mine in Balochistan, "
                 "killing eight and taking hostages including two "
                 "Australians; all the attackers were killed."),
        "why": ("Reko Diq is a huge undeveloped copper deposit; the attack "
                "hits a flagship foreign investment."),
        "source": "AP", "tag": "8 HOSTAGES DEAD",
    },
]

MEDIUM = [
    {
        "num": 4, "region": "EUROPE", "kicker": "DOHA \u00b7 INTELLIGENCE",
        "badge": "OFFICIAL",
        "headline": "MI6 chief: 600,000+ Russian troops killed in Ukraine",
        "body": ("Britain's spy chief: 600,000+ Russian troops killed "
                 "since 2022, total casualties past 1.6 million."),
        "source": "AP", "scene": "london",
    },
    {
        "num": 5, "region": "MIDDLE EAST", "kicker": "HORMUZ \u00b7 CLAIM",
        "badge": "CLAIM",
        "headline": "Iran: another US F-16 shot down the jet near Hormuz",
        "body": ("Iran's military said its air-defence data shows the "
                 "crashed F-16 was shot down by another US F-16."),
        "source": "IRAN", "scene": "jets",
    },
    {
        "num": 6, "region": "MIDDLE EAST", "kicker": "DOHA \u00b7 DIPLOMACY",
        "badge": "OFFICIAL",
        "headline": "Araghchi: Iran targets US bases; US met none of its goals",
        "body": ("Araghchi: Iran cannot strike US soil, so it hits US "
                 "bases; the US met none of its war aims."),
        "source": "AL JAZEERA", "scene": "doha",
    },
    {
        "num": 7, "region": "EAST ASIA", "kicker": "FUJIAN \u00b7 DISASTER",
        "badge": "CONFIRMED",
        "headline": "Truck fire in Fujian tunnel kills 26",
        "body": ("A lorry fire in a Fujian expressway tunnel spread to "
                 "other vehicles; 26 died, most from smoke."),
        "source": "XINHUA \u00b7 BBC", "scene": "tunnel",
    },
    {
        "num": 8, "region": "EAST ASIA", "kicker": "SPACE \u00b7 CHINA",
        "badge": "CONFIRMED",
        "headline": "Tianwen-2 samples asteroid Kamo'oalewa",
        "body": ("Tianwen-2 sampled asteroid 2016 HO3, the smallest body "
                 "ever sampled."),
        "source": "CNSA", "scene": "asteroid",
    },
    {
        "num": 9, "region": "N. AMERICA", "kicker": "WASHINGTON \u00b7 TECH",
        "badge": "CONFIRMED",
        "headline": "Nvidia misses SEC filing as Huang 'can't recall' 200 times",
        "body": ("Nvidia delayed its filing amid a probe of CEO Huang, who "
                 "\u201ccould not recall\u201d 200+ times."),
        "source": "AP", "scene": "chip",
    },
    {
        "num": 10, "region": "N. AMERICA", "kicker": "WASHINGTON \u00b7 POLITICS",
        "badge": "CONFIRMED",
        "headline": "Trump names UN envoy Mike Waltz press secretary",
        "body": ("Trump named UN envoy Mike Waltz press secretary from "
                 "1 January."),
        "source": "AP", "scene": "podium",
    },
    {
        "num": 11, "region": "AFRICA", "kicker": "BANJUL \u00b7 ELECTION",
        "badge": "CONFIRMED",
        "headline": "Gambians vote for president with marbles in drums",
        "body": ("Voters dropped marbles into drums to pick their next "
                 "president, the Gambia's way of voting."),
        "source": "AP", "scene": "marbles",
    },
    {
        "num": 12, "region": "AFRICA", "kicker": "CRICKET \u00b7 SOUTH AFRICA",
        "badge": "CONFIRMED",
        "headline": "Pretorius, 20, youngest to hit tons in all three formats",
        "body": ("Pretorius, 20, is the youngest ever with centuries in "
                 "Tests, ODIs and T20s \u2014 124 vs Bangladesh."),
        "source": "REUTERS", "scene": "cricket",
    },
    {
        "num": 13, "region": "MIDDLE EAST", "kicker": "DOHA \u00b7 DIPLOMACY",
        "badge": "CONFIRMED",
        "headline": "Doha Forum: no clear exit plan for the US\u2013Iran war",
        "body": ("Doha Forum leaders voiced concern: no clear exit strategy "
                 "for the US\u2013Iran war."),
        "source": "AP", "scene": "table",
    },
    {
        "num": 14, "region": "GLOBAL", "kicker": "ABU DHABI \u00b7 F1",
        "badge": "CONFIRMED",
        "headline": "Hadjar takes maiden F1 pole at season finale",
        "body": ("Hadjar took his first F1 pole at the Abu Dhabi GP, ahead "
                 "of Antonelli and Russell."),
        "source": "FIA", "scene": "f1",
    },
]

# 26 more dated stories: (city, headline, source)
LISTED = [
    ("WASHINGTON", "Trump pardons Billie Holiday, 67 years after her death", "AP"),
    ("NEW YORK", "Mangione: \u201cI\u2019m not a hero,\u201d apologises for CEO killing", "AP"),
    ("NEW YORK", "Chef dies after subway attack; boy, 12, among charged", "AP"),
    ("PRINCETON", "Chinese researcher freed from ICE detention", "SCMP"),
    ("WASHINGTON", "Judge lets Trump close Kennedy Center, not raze it", "AP"),
    ("CALIFORNIA", "Trump renames national forest for John Wayne", "AP"),
    ("WASHINGTON", "Senators see funding-deal path; Iran limits on table", "AP"),
    ("NEW YORK", "Markets slide: Dow ~50,761, S&P \u22121.5%, Nasdaq \u22122.4%", "CLOSE"),
    ("NEW YORK", "Nasdaq, NYSE to start near-round-the-clock trading Sunday", "NASDAQ"),
    ("HANGZHOU", "Alibaba releases Qwen4-35B-A3B, 1M-token context", "ALIBABA"),
    ("GLOBAL", "Anthropic, OpenAI speed AI safeguards vs crypto attacks", "ANTHROPIC"),
    ("BEIJING", "Pallister sweeps 400m, 800m, 1500m free at short-course worlds", "REUTERS"),
    ("DOHA", "MI6 chief warns of \u201cpotentially catastrophic\u201d AI risks", "DOHA FORUM"),
    ("MOSCOW", "Russia summons British, French envoys over fake transcript", "REUTERS"),
    ("BRUSSELS", "EU, NATO, Ukraine urge Russia to set a talks date", "REUTERS"),
    ("PARIS", "France to halve tourist visas for Russians", "BARROT"),
    ("PARIS", "France deports Swedish academic Andreas Malm", "VOCEMUNDI"),
    ("BEIRUT", "Hezbollah leader launches campaign; protests go on", "VOCEMUNDI"),
    ("RIYADH", "Saudi Arabia announces military response to Houthis", "OPEN CHRONICLE"),
    ("DOHA", "Qatar PM: US\u2013Iran mediation has hit deadlock", "DOHA FORUM"),
    ("LUSAKA", "Lenacapavir generic reaches Zambia at ~$40 a year", "GLOBAL FUND"),
    ("HOUSTON", "Astronaut Menon to run Memphis marathon on ISS treadmill", "AP"),
    ("MALANG", "Schoolgirl\u2019s death sparks unrest in Indonesia", "BBC"),
    ("MEXICO CITY", "Drone-bombing video shows new criminal warfare", "AP"),
    ("ARLINGTON", "Utah stuns Texas Tech 34\u201333 to win Big 12", "REUTERS"),
    ("BEIJING", "Marchand breaks 400m medley WR; Douglass lowers 50m free twice", "REUTERS"),
]

STATS = [
    ("65 YRS", "first US military execution in 65 years"),
    ("12", "killed in Russian strikes on Ukraine"),
    ("26", "killed in Fujian tunnel fire"),
    ("600K+", "Russian troops killed, MI6 says"),
    ("8", "hostages killed at Reko Diq mine"),
    ("13", "killed at Fort Hood in 2009"),
]

REGIONS = [
    ("N. AMERICA", 11), ("EUROPE", 7), ("MIDDLE EAST", 6), ("GLOBAL", 7),
    ("EAST ASIA", 3), ("AFRICA", 2), ("SOUTH ASIA", 1), ("SE ASIA", 1),
    ("LATIN AM.", 1), ("OCEANIA", 1),
]

TIMELINE = [
    ("00:31", "Huang: 200+ \u201ccan\u2019t recalls\u201d"),
    ("02:33", "Holiday pardoned"),
    ("03:05", "Court clears execution"),
    ("06:03", "Waltz named"),
    ("15:28", "MI6: 600k troops killed"),
    ("20:50", "Hasan executed"),
]

DATE_CHECK = (
    "Left out as other days\u2019 news: Sarov blast kills five \u2014 Fri 4 Dec \u00b7 "
    "Bolton sentenced to six months \u2014 Fri 4 Dec \u00b7 US sheds 6,000 jobs "
    "\u2014 Fri 4 Dec \u00b7 Tunisia boat sinks, 23 dead \u2014 Fri 4 Dec \u00b7 "
    "Cognition\u2019s $3B raise \u2014 announced Wed 3 Dec \u00b7 F-16 crash itself "
    "\u2014 Fri 4 Dec (Sat\u2019s news: Iran\u2019s claim) \u00b7 Gaza tent camps "
    "flood \u2014 Sun 6 Dec."
)

# map pins: (story no., lon, lat)
PINS = [
    (1, -97.7, 31.1), (2, 30.5, 50.4), (3, 62.5, 29.0), (4, -0.1, 51.5),
    (5, 56.5, 26.5), (6, 51.5, 25.3), (7, 118.0, 26.0), (9, -77.0, 38.9),
    (11, -16.6, 13.5),
]

# ---------------------------------------------------------------- helpers
def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def badge(d, x, y, text):
    """Draw a status badge; returns its width."""
    f = SANS_B_XXS
    w_ = int(f.getlength(text)) + 10
    h_ = 12
    d.rounded_rectangle([x, y, x + w_, y + h_], radius=3, fill=BADGE_FILL[text])
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w_


def num_disc(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    t = str(n)
    f = SANS_B
    d.text((cx - f.getlength(t) / 2, cy - 7), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- scenes
# Every scene is drawn flat in code. Each takes (d, x, y, w, h).

def scene_forthood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 48, 66))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(94, 88, 74))
    # prison wall with barred window
    d.rectangle([x + 14, y + 30, x + w - 14, y + h - 26], fill=(168, 158, 138))
    d.rectangle([x + w // 2 - 16, y + 42, x + w // 2 + 16, y + 66], fill=(38, 48, 66))
    for bx in (-10, -2, 6):
        d.rectangle([x + w // 2 + bx, y + 42, x + w // 2 + bx + 3, y + 66], fill=(120, 112, 94))
    # flag at half-mast
    px = x + w - 34
    d.rectangle([px, y + 12, px + 3, y + h - 26], fill=(60, 56, 48))
    d.rectangle([px + 3, y + 22, px + 33, y + 40], fill=(168, 30, 30))
    for sy in (22, 28, 34):
        d.rectangle([px + 3, y + sy, px + 33, y + sy + 2], fill=(247, 242, 231))
    d.rectangle([px + 3, y + 22, px + 14, y + 31], fill=(31, 58, 95))
    # three rifle silhouettes at rest
    for rx in (x + 26, x + 46, x + 66):
        d.rectangle([rx, y + h - 58, rx + 3, y + h - 26], fill=(26, 26, 26))
        d.polygon([(rx - 2, y + h - 58), (rx + 5, y + h - 58), (rx + 2, y + h - 66)],
                  fill=(26, 26, 26))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 44))
    # stars
    for sx, sy in ((30, 14), (90, 8), (150, 20), (210, 10), (260, 22), (300, 12), (60, 30), (180, 28)):
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(230, 225, 200))
    # explosion glow
    cx, cy = x + w // 2 + 40, y + 34
    for r, col in ((34, (214, 120, 20)), (24, (236, 164, 40)), (13, (250, 214, 110))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    # city skyline
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(8, 12, 24))
    for bx, bw, bh in ((0, 34, 22), (40, 26, 34), (72, 30, 18), (110, 22, 30),
                       (140, 36, 20), (182, 26, 38), (214, 30, 16), (250, 34, 26), (290, 24, 20)):
        d.rectangle([x + bx, y + h - 34 - bh, x + bx + bw, y + h - 34], fill=(30, 40, 60))
    # dam with water
    d.rectangle([x + 8, y + h - 52, x + 108, y + h - 34], fill=(90, 96, 104))
    for wx in range(12, 104, 12):
        d.rectangle([x + wx, y + h - 30, x + wx + 6, y + h - 27], fill=(120, 160, 200))
    d.rectangle([x + 8, y + h - 56, x + 108, y + h - 52], fill=(120, 128, 136))


def scene_rekodiq(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 170))
    d.ellipse([x + w - 52, y + 10, x + w - 16, y + 46], fill=(240, 200, 90))
    # mountains
    d.polygon([(x, y + h - 30), (x + 70, y + 26), (x + 140, y + h - 30)], fill=(176, 128, 84))
    d.polygon([(x + 110, y + h - 30), (x + 200, y + 18), (x + 290, y + h - 30)], fill=(150, 104, 66))
    d.polygon([(x + 60, y + 36), (x + 70, y + 26), (x + 80, y + 36)], fill=(247, 242, 231))
    # mine headframe
    hx = x + w // 2 - 8
    d.polygon([(hx, y + 34), (hx + 34, y + 34), (hx + 26, y + h - 30), (hx + 8, y + h - 30)],
              fill=(96, 84, 70))
    d.rectangle([hx + 10, y + 34, hx + 24, y + 48], fill=(60, 54, 46))
    d.line([hx + 17, y + 48, hx + 17, y + h - 30], fill=(60, 54, 46), width=2)
    # ground + warning triangle
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(120, 88, 52))
    tx, ty = x + w - 58, y + h - 62
    d.polygon([(tx, ty), (tx + 34, ty), (tx + 17, ty - 26)], fill=(214, 60, 30))
    d.text((tx + 14, ty - 18), "!", font=SANS_B, fill=(255, 255, 255))


def scene_london(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 68, 92))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 40, 56))
    # Big Ben-ish tower + skyline
    d.rectangle([x + 18, y + 8, x + 34, y + h - 12], fill=(24, 32, 48))
    d.polygon([(x + 16, y + 8), (x + 36, y + 8), (x + 26, y - 2)], fill=(24, 32, 48))
    d.ellipse([x + 21, y + 14, x + 31, y + 24], fill=(240, 214, 130))
    for bx, bw, bh in ((44, 30, 26), (80, 22, 34), (108, 34, 20), (148, 26, 30), (180, 30, 18), (214, 22, 26)):
        d.rectangle([x + bx, y + h - 12 - bh, x + bx + bw, y + h - 12], fill=(24, 32, 48))
    # red tally marks
    for i in range(5):
        d.line([x + 150 + i * 7, y + 12, x + 150 + i * 7, y + 30], fill=(226, 60, 44), width=3)
    d.line([x + 148, y + 30, x + 182, y + 12], fill=(226, 60, 44), width=3)


def scene_jets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 178, 214))
    d.ellipse([x + w - 46, y + 8, x + w - 14, y + 40], fill=(250, 220, 130))
    # sea
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(36, 84, 128))
    for wx in range(6, w, 26):
        d.rectangle([x + wx, y + h - 11, x + wx + 14, y + h - 8], fill=(120, 170, 210))
    # jet 1 (flying)
    jx, jy = x + 130, y + 16
    d.polygon([(jx, jy), (jx + 52, jy + 8), (jx, jy + 14)], fill=(70, 78, 88))
    d.polygon([(jx + 30, jy + 2), (jx + 44, jy - 6), (jx + 48, jy + 6)], fill=(70, 78, 88))
    # jet 2 (falling, smoke trail)
    fx, fy = x + 40, y + 34
    d.polygon([(fx, fy), (fx + 44, fy + 16), (fx + 6, fy + 20)], fill=(96, 104, 114))
    for i, (sx, sy, r) in enumerate(((fx - 6, fy + 8, 5), (fx - 18, fy + 2, 7), (fx - 32, fy - 4, 9))):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 118, 110))


def scene_doha(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 240))
    d.ellipse([x + 16, y + 8, x + 48, y + 40], fill=(250, 214, 120))
    # West Bay towers
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 140, 160))
    for bx, bw, bh in ((30, 26, 40), (62, 20, 44), (88, 30, 34), (124, 18, 40),
                       (148, 28, 30), (182, 22, 44), (210, 26, 36)):
        d.rectangle([x + bx, y + h - 12 - bh, x + bx + bw, y + h - 12], fill=(48, 74, 104))
        for wy in range(y + h - 8 - bh, y + h - 16, 8):
            d.rectangle([x + bx + 4, wy, x + bx + bw - 4, wy + 3], fill=(170, 200, 226))
    # podium + mic
    d.rectangle([x + w - 62, y + h - 34, x + w - 22, y + h - 12], fill=(122, 18, 18))
    d.line([x + w - 42, y + h - 52, x + w - 42, y + h - 34], fill=(26, 26, 26), width=3)
    d.ellipse([x + w - 48, y + h - 58, x + w - 36, y + h - 46], fill=(26, 26, 26))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 54, 48))
    # tunnel mouth
    d.pieslice([x + w // 2 - 62, y + 4, x + w // 2 + 62, y + h + 40], 180, 360, fill=(20, 18, 16))
    d.arc([x + w // 2 - 62, y + 4, x + w // 2 + 62, y + h + 40], 180, 360, fill=(120, 112, 96), width=4)
    # fire glow + truck
    cx = x + w // 2
    for r, col in ((22, (214, 110, 20)), (15, (240, 170, 50)), (8, (252, 220, 120))):
        d.ellipse([cx - r, y + h - 34 - r, cx + r, y + h - 34 + r], fill=col)
    d.rectangle([cx - 52, y + h - 40, cx - 8, y + h - 16], fill=(70, 74, 80))
    d.rectangle([cx - 52, y + h - 56, cx - 8, y + h - 40], fill=(96, 100, 106))
    d.ellipse([cx - 46, y + h - 18, cx - 34, y + h - 6], fill=(20, 20, 20))
    d.ellipse([cx - 20, y + h - 18, cx - 8, y + h - 6], fill=(20, 20, 20))
    # smoke
    for sx, sy, r in ((cx + 26, y + 16, 8), (cx + 44, y + 26, 10), (cx + 60, y + 12, 7)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 136, 128))


def scene_asteroid(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 12, 26))
    for sx, sy in ((20, 10), (60, 26), (120, 8), (180, 20), (220, 34), (90, 40), (200, 44), (150, 14)):
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(230, 230, 240))
    # asteroid
    cx, cy = x + 70, y + h // 2 + 4
    d.ellipse([cx - 42, cy - 26, cx + 42, cy + 26], fill=(150, 146, 138))
    for kx, ky, kr in ((-18, -8, 7), (8, 6, 9), (-2, -16, 5), (22, -10, 6)):
        d.ellipse([cx + kx - kr, cy + ky - kr, cx + kx + kr, cy + ky + kr], fill=(120, 116, 108))
    # probe with sampling arm
    px, py = x + w - 66, y + 12
    d.rectangle([px, py, px + 34, py + 22], fill=(200, 200, 204))
    d.rectangle([px - 14, py + 6, px, py + 16], fill=(31, 58, 95))
    d.rectangle([px + 34, py + 6, px + 48, py + 16], fill=(31, 58, 95))
    d.line([px + 17, py + 22, cx + 26, cy - 8], fill=(220, 220, 224), width=2)
    d.ellipse([cx + 20, cy - 14, cx + 32, cy - 2], fill=(240, 200, 90))


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 40))
    # chip
    cx, cy = x + 66, y + h // 2
    d.rectangle([cx - 34, cy - 22, cx + 34, cy + 22], fill=(44, 52, 70))
    d.rectangle([cx - 20, cy - 12, cx + 20, cy + 12], fill=(96, 130, 190))
    for px in range(cx - 28, cx + 30, 10):
        d.line([px, cy - 30, px, cy - 22], fill=(180, 180, 190), width=2)
        d.line([px, cy + 22, px, cy + 30], fill=(180, 180, 190), width=2)
    # falling chart line
    pts = [(x + 130, y + 10), (x + 160, y + 16), (x + 190, y + 12),
           (x + 214, y + 26), (x + 232, y + 40)]
    d.line(pts, fill=(226, 60, 44), width=3)
    d.polygon([(x + 226, y + 32), (x + 238, y + 34), (x + 232, y + 46)], fill=(226, 60, 44))
    d.text((x + 138, y + h - 16), "10-Q", font=SANS_B_XS, fill=(200, 200, 210))


def scene_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(31, 58, 95))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(18, 36, 63))
    # White House-ish block
    d.rectangle([x + 20, y + 16, x + 120, y + h - 14], fill=(232, 226, 212))
    d.polygon([(x + 14, y + 16), (x + 126, y + 16), (x + 70, y + 2)], fill=(200, 192, 172))
    for cx in range(30, 116, 16):
        d.rectangle([x + cx, y + 26, x + cx + 7, y + h - 14], fill=(200, 192, 172))
    # podium + seal
    d.rectangle([x + 168, y + 22, x + 214, y + h - 14], fill=(122, 18, 18))
    d.ellipse([x + 178, y + 30, x + 204, y + 56], fill=(240, 214, 130))
    d.text((x + 188, y + 38), "W", font=SANS_B, fill=(122, 18, 18))
    d.line([x + 191, y + 22, x + 191, y + 12], fill=(26, 26, 26), width=3)
    d.ellipse([x + 186, y + 6, x + 196, y + 16], fill=(26, 26, 26))


def scene_marbles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 224, 190))
    d.ellipse([x + w - 44, y + 8, x + w - 12, y + 40], fill=(240, 200, 90))
    # metal drum
    dx, dy = x + 70, y + 12
    d.rectangle([dx, dy, dx + 96, dy + 34], fill=(140, 144, 150))
    d.ellipse([dx, dy - 8, dx + 96, dy + 10], fill=(170, 174, 180))
    d.ellipse([dx + 8, dy - 6, dx + 88, dy + 8], fill=(90, 94, 100))
    for i in range(3):
        d.line([dx, dy + 10 + i * 9, dx + 96, dy + 10 + i * 9], fill=(110, 114, 120), width=2)
    # hand dropping a marble
    d.ellipse([dx + 40, dy - 16, dx + 56, dy - 2], fill=(226, 60, 44))
    d.ellipse([dx + 44, dy + 2, dx + 52, dy + 10], fill=(240, 214, 130))
    # scattered marbles
    for mx, my, col in ((30, 38, (30, 125, 50)), (200, 30, (31, 58, 95)), (216, 42, (168, 30, 30))):
        d.ellipse([x + mx, y + my, x + mx + 10, y + my + 10], fill=col)


def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(116, 168, 92))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(88, 132, 66))
    # pitch
    d.rectangle([x + w // 2 - 40, y + 6, x + w // 2 + 40, y + h - 10], fill=(214, 196, 150))
    # stumps
    for sx in (x + w // 2 - 12, x + w // 2 - 2, x + w // 2 + 8):
        d.rectangle([sx, y + 10, sx + 4, y + 26], fill=(240, 220, 140))
    d.rectangle([x + w // 2 - 12, y + 8, x + w // 2 + 12, y + 10], fill=(240, 220, 140))
    # bat + ball
    d.polygon([(x + 30, y + 12), (x + 44, y + 8), (x + 52, y + 34), (x + 38, y + 38)],
              fill=(190, 150, 90))
    d.rectangle([x + 40, y + 30, x + 46, y + 44], fill=(120, 84, 50))
    d.ellipse([x + w - 40, y + 12, x + w - 26, y + 26], fill=(168, 30, 30))
    d.text((x + 150, y + h - 16), "124", font=SANS_B, fill=(255, 255, 255))


def scene_table(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 206))
    # table with three flags
    d.rectangle([x + 20, y + 30, x + w - 20, y + 38], fill=(120, 84, 52))
    d.rectangle([x + 34, y + 38, x + 40, y + h - 2], fill=(96, 66, 40))
    d.rectangle([x + w - 40, y + 38, x + w - 34, y + h - 2], fill=(96, 66, 40))
    for fx, col in ((56, (168, 30, 30)), (116, (31, 58, 95)), (176, (30, 125, 50))):
        d.rectangle([x + fx, y + 10, x + fx + 2, y + 30], fill=(60, 56, 48))
        d.rectangle([x + fx + 2, y + 12, x + fx + 26, y + 24], fill=col)
    # big question mark
    d.text((x + w - 34, y + h - 26), "?", font=ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", 22),
           fill=(168, 30, 30))


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 34, 44))
    # checkered flag
    for r in range(3):
        for c in range(5):
            col = (247, 242, 231) if (r + c) % 2 == 0 else (20, 20, 20)
            d.rectangle([x + w - 62 + c * 8, y + 8 + r * 8, x + w - 54 + c * 8, y + 16 + r * 8], fill=col)
    d.line([x + w - 62, y + 8, x + w - 62, y + h - 8], fill=(180, 180, 190), width=2)
    # race car side profile
    cx, cy = x + 30, y + h - 26
    d.polygon([(cx, cy - 6), (cx + 30, cy - 12), (cx + 66, cy - 12), (cx + 96, cy - 4),
               (cx + 120, cy - 2), (cx + 130, cy - 6), (cx + 150, cy - 4), (cx + 150, cy),
               (cx, cy)], fill=(200, 40, 40))
    d.polygon([(cx + 52, cy - 22), (cx + 62, cy - 22), (cx + 78, cy - 12), (cx + 52, cy - 12)],
              fill=(30, 34, 44))
    for wx in (cx + 26, cx + 118):
        d.ellipse([wx - 11, cy - 11, wx + 11, cy + 11], fill=(16, 16, 16))
        d.ellipse([wx - 5, cy - 5, wx + 5, cy + 5], fill=(200, 200, 204))
    d.text((x + 12, y + 8), "1:23.956", font=SANS_B, fill=(250, 214, 120))


SCENES = {
    "london": scene_london, "jets": scene_jets, "doha": scene_doha,
    "tunnel": scene_tunnel, "asteroid": scene_asteroid, "chip": scene_chip,
    "podium": scene_podium, "marbles": scene_marbles, "cricket": scene_cricket,
    "table": scene_table, "f1": scene_f1,
}
FEATURE_SCENES = [scene_forthood, scene_kyiv, scene_rekodiq]

# ---------------------------------------------------------------- map
def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=NAVY_DK)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED", font=SANS_B_XS, fill=(250, 214, 120))
    mx, my, mw, mh = x + 6, y + 20, w - 12, h - 34
    # schematic continents (equirectangular-ish blobs)
    land = (150, 170, 196)
    # North America
    d.polygon([(mx + 8, my + 22), (mx + 30, my + 6), (mx + 62, my + 10),
               (mx + 66, my + 26), (mx + 44, my + 36), (mx + 20, my + 34)], fill=land)
    # South America
    d.polygon([(mx + 52, my + 44), (mx + 70, my + 42), (mx + 76, my + 60),
               (mx + 66, my + 76), (mx + 56, my + 62)], fill=land)
    # Europe
    d.polygon([(mx + 108, my + 8), (mx + 126, my + 4), (mx + 136, my + 14),
               (mx + 128, my + 24), (mx + 112, my + 20)], fill=land)
    # Africa
    d.polygon([(mx + 108, my + 30), (mx + 130, my + 28), (mx + 138, my + 44),
               (mx + 128, my + 64), (mx + 116, my + 52)], fill=land)
    # Asia
    d.polygon([(mx + 140, my + 6), (mx + 196, my + 4), (mx + 216, my + 16),
               (mx + 200, my + 30), (mx + 170, my + 34), (mx + 146, my + 26)], fill=land)
    # Australia
    d.polygon([(mx + 196, my + 62), (mx + 216, my + 60), (mx + 222, my + 70),
               (mx + 206, my + 76), (mx + 196, my + 70)], fill=land)
    # pins
    for n, lon, lat in PINS:
        px = mx + int((lon + 180.0) / 360.0 * mw)
        py = my + int((90.0 - lat) / 180.0 * mh)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=1)
        t = str(n)
        f = SANS_B_XXS
        d.text((px - f.getlength(t) / 2, py - 4), t, font=f, fill=(255, 255, 255))
    d.text((x + 8, y + h - 13), "SCHEMATIC MAP \u2014 PINS ARE THE LEAD STORIES",
           font=SANS_XXS, fill=(200, 210, 226))


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar
    d.text((12, 4), "SATURDAY 5 DECEMBER 2026", font=SANS_B_XS, fill=NAVY)
    right = "40 DATED STORIES \u00b7 10 REGIONS \u00b7 ALL FROM SATURDAY 5 DECEMBER 2026"
    d.text((W - 12 - SANS_B_XS.getlength(right), 4), right, font=SANS_B_XS, fill=INK_SOFT)
    d.line([12, 20, W - 12, 20], fill=RULE, width=1)

    # ---- masthead
    d.text((12, 24), "Saturday, 5 December 2026", font=SERIF_B, fill=INK)
    d.text((12, 68), "Hasan executed by firing squad \u00b7 Russia kills 12 in Ukraine \u00b7 "
                      "Gunmen storm Reko Diq mine",
           font=ImageFont.truetype(FD + "DejaVuSerif.ttf", 14), fill=RED)
    d.line([12, 86, W - 12, 86], fill=RULE, width=1)

    # ---- stat strip
    sx = 12
    sw = (W - 24) // 6
    for i, (num, lab) in enumerate(STATS):
        cx = sx + i * sw
        d.text((cx + (sw - STAT_N.getlength(num)) / 2, 90), num, font=STAT_N, fill=RED)
        for ln in wrap(lab, STAT_L, sw - 10):
            d.text((cx + (sw - STAT_L.getlength(ln)) / 2, 116), ln, font=STAT_L, fill=INK_SOFT)
        if i:
            d.line([cx, 92, cx, 126], fill=CREAM_LINE, width=1)
    d.line([12, 130, W - 12, 130], fill=RULE, width=1)

    # ---- region chips
    cx = 12
    cy = 136
    for name, count in REGIONS:
        label = f"{name} {count}"
        tw = SANS_B_XS.getlength(label)
        d.rounded_rectangle([cx, cy, cx + tw + 14, cy + 15], radius=7,
                            outline=CARD_LINE, fill=CARD_BG)
        d.ellipse([cx + 5, cy + 5, cx + 11, cy + 11], fill=NAVY)
        d.text((cx + 14, cy + 3), label, font=SANS_B_XS, fill=INK)
        cx += tw + 22
    d.line([12, 158, W - 12, 158], fill=RULE, width=1)

    # ---- timeline strip
    d.rectangle([12, 162, W - 12, 180], fill=NAVY_DK)
    d.text((20, 166), "SATURDAY IN UTC", font=SANS_B_XS, fill=(250, 214, 120))
    tx = 130
    for t, ev in TIMELINE:
        d.text((tx, 166), t, font=SANS_B_XS, fill=(250, 214, 120))
        tw = SANS_B_XS.getlength(t)
        d.text((tx + tw + 5, 166), ev, font=SANS_XS, fill=(255, 255, 255))
        tx += tw + 5 + SANS_XS.getlength(ev) + 18

    # ---- feature cards
    fy, fh = 182, 252
    fw, gap = 328, 8
    for i, st in enumerate(FEATURES):
        x = 12 + i * (fw + gap)
        d.rectangle([x, fy, x + fw, fy + fh], outline=CARD_LINE, fill=CARD_BG)
        # scene
        FEATURE_SCENES[i](d, x + 1, fy + 1, fw - 2, 96)
        d.rectangle([x + 1, fy + 97, x + fw - 1, fy + 109], fill=NAVY_DK)
        d.text((x + 8, fy + 100), st["tag"], font=SANS_B_XS, fill=(255, 255, 255))
        num_disc(d, x + fw - 18, fy + 18, st["num"], r=12)
        # kicker + badge
        ky = fy + 114
        d.text((x + 8, ky), st["kicker"], font=SANS_B_XS, fill=RED)
        badge(d, x + fw - 8 - (int(SANS_B_XXS.getlength(st["badge"])) + 10), ky, st["badge"])
        # headline
        hy = ky + 15
        hy = draw_lines(d, wrap(st["headline"], SANS_B_LG, fw - 16), x + 8, hy,
                        SANS_B_LG, INK, 20)
        # body
        by = hy + 3
        by = draw_lines(d, wrap(st["body"], SANS, fw - 16), x + 8, by, SANS, INK_SOFT, 13)
        # why it matters
        wy = by + 5
        d.line([x + 8, wy - 4, x + fw - 8, wy - 4], fill=CREAM_LINE, width=1)
        draw_lines(d, wrap("WHY IT MATTERS: " + st["why"], SANS_XS, fw - 16),
                   x + 8, wy, SANS_XS, INK, 11)
        d.text((x + 8, fy + fh - 12), st["source"], font=SANS_B_XXS, fill=INK_SOFT)

    # ---- medium cards
    def medium_card(st, x, y, w, h):
        d.rectangle([x, y, x + w, y + h], outline=CARD_LINE, fill=CARD_BG)
        # render the scene at a fixed reference height, then scale to fit
        tmp = Image.new("RGB", (w - 2, 60), PAPER)
        td = ImageDraw.Draw(tmp)
        SCENES[st["scene"]](td, 0, 0, w - 2, 60)
        img.paste(tmp.resize((w - 2, 38), Image.LANCZOS), (x + 1, y + 1))
        num_disc(d, x + w - 16, y + 13, st["num"], r=10)
        ky = y + 42
        d.text((x + 7, ky), st["kicker"], font=SANS_B_XXS, fill=RED)
        badge(d, x + w - 7 - (int(SANS_B_XXS.getlength(st["badge"])) + 10), ky, st["badge"])
        hy = ky + 13
        hy = draw_lines(d, wrap(st["headline"], SANS_B_MD, w - 14), x + 7, hy,
                        SANS_B_MD, INK, 14)
        by = hy + 2
        draw_lines(d, wrap(st["body"], SANS_XS, w - 14), x + 7, by, SANS_XS, INK_SOFT, 10)
        d.text((x + 7, y + h - 11), st["source"], font=SANS_B_XXS, fill=INK_SOFT)

    mw, mgap = 244, 8
    my1, mh = 440, 120
    for i in range(4):
        medium_card(MEDIUM[i], 12 + i * (mw + mgap), my1, mw, mh)
    my2 = my1 + mh + 5
    for i in range(4, 8):
        medium_card(MEDIUM[i], 12 + (i - 4) * (mw + mgap), my2, mw, mh)
    my3 = my2 + mh + 5
    for i in range(8, 11):
        medium_card(MEDIUM[i], 12 + (i - 8) * (mw + mgap), my3, mw, mh)
    draw_map(d, 12 + 3 * (mw + mgap), my3, mw, mh)

    # ---- numbered list
    ly = my3 + mh + 6
    d.text((12, ly), "ALSO ON SATURDAY 5 DECEMBER \u2014 26 MORE DATED STORIES",
           font=SANS_B, fill=INK)
    d.text((W - 12 - SANS_XS.getlength("numbers 15\u201340 \u00b7 every item names its source"),
            ly + 2),
           "numbers 15\u201340 \u00b7 every item names its source", font=SANS_XS, fill=INK_SOFT)
    ly += 17
    d.line([12, ly, W - 12, ly], fill=RULE, width=1)
    ly += 4
    col_w = (W - 24) // 2
    for idx, (city, head, src) in enumerate(LISTED):
        n = 15 + idx
        col = idx // 13
        row = idx % 13
        x = 12 + col * col_w
        y = ly + row * 10
        d.text((x, y), f"{n}", font=SANS_B_XS, fill=RED)
        d.text((x + 20, y), f"{city} \u2014 {head}", font=SANS_XS, fill=INK)
        d.text((x + col_w - 8 - SANS_XXS.getlength(src), y + 1), src,
               font=SANS_XXS, fill=INK_SOFT)

    # ---- date check footer
    fy2 = ly + 13 * 10 + 6
    d.rectangle([12, fy2, W - 12, fy2 + 46], outline=RED, fill=(252, 240, 236))
    d.text((20, fy2 + 6), "DATE\nCHECK", font=SANS_B, fill=RED)
    d.text((20, fy2 + 32), "HOW SURE?", font=SANS_B_XXS, fill=RED)
    lx = 96
    legend = ("HOW SURE: CONFIRMED \u2014 official count or several outlets \u00b7 "
              "OFFICIAL \u2014 an authority\u2019s own word \u00b7 REPORTED \u2014 one "
              "outlet \u00b7 CLAIM \u2014 one side\u2019s word, unverified. Scenes are "
              "drawings, not photographs. Every story happened or was first "
              "reported on Saturday 5 December 2026.")
    draw_lines(d, wrap(legend, SANS_XS, W - 12 - lx - 8), lx, fy2 + 5, SANS_XS, INK, 10)
    draw_lines(d, wrap(DATE_CHECK, SANS_XS, W - 12 - lx - 8), lx, fy2 + 26,
               SANS_XS, INK_SOFT, 10)

    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img = render()
    img.save(os.path.join(here, "entry.png"), format="PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
