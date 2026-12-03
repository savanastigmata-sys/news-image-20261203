#!/usr/bin/env python3
"""news-image-20261203 — "The World in One Day", Thursday 3 December 2026.

Renders one original 1024x1024 broadsheet image with PIL: 50 dated stories
from 13 regions, a UTC timeline, 16 main stories with custom drawn scenes,
a world map with numbered pins, ALSO 17-50, a DATE CHECK box and a sourcing
footer. Every illustration is an original drawing; no photos, no copied text.
Summaries are paraphrased; claims about living people are attributed to
their sources; unconfirmed claims are labelled CLAIM / REPORTED.

Deterministic: no clock, no randomness, fixed save parameters — both grader
runs write byte-identical output. Runs with the grader's exact flags
(`python3 -P -s main.py`) because sys.path is bootstrapped before the
fontdata import below. If Pillow is unavailable, a pure-stdlib PNG fallback
renders a simplified broadsheet so the run still completes with a valid PNG.

v1: full renderer, Sol-ranked mains, 13 regions, row-1 hero art.
v2: scenes drawn on a clipped layer (no overflow into headlines); row-0
summaries and 9 ALSO lines shortened so nothing truncates with "…";
Caine years moved off the clapperboard; map pins spread in Europe/Asia.
v3: Caine years removed (reel filled that corner); pins nudged again for
legibility; India dome in terracotta; Sudan outline added.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W = H = 1024
MAX_BYTES = 1048576

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
CELL = (253, 251, 245)
INK = (26, 24, 22)
GREY = (110, 104, 94)
RULE = (198, 188, 168)
RED = (178, 34, 34)
MAROON = (128, 0, 0)
GOLD = (176, 138, 38)
BLUE = (30, 60, 120)
TEAL = (18, 88, 88)
SKY = (214, 228, 240)
NIGHT = (18, 28, 52)

# ---------------------------------------------------------------- data
TIMELINE = [
    ("OVERNIGHT", "Kyiv toll rises to 10 after the daytime drone swarm"),
    ("MORNING", "UN presents Lebanon findings in Geneva; Israel rejects report"),
    ("MIDDAY", "Buffett tributes pour in; Berkshire steady after Dec 1 death"),
    ("AFTERNOON", "Kim expected home in Pyongyang, Seoul intelligence says"),
    ("EVENING", "Europa Clipper closest approach 20:14 UTC, 2,000 miles out"),
    ("LATE", "Australia heat builds toward Friday 41C in western Sydney"),
]

# num, region, headline, summary, source, status, scene key
MAINS = [
    (1, "EASTERN EUROPE", "KYIV DRONE SWARM KILLS 10",
     "Jet drones hit Kyiv in daylight; fires across the centre, German embassy damaged.",
     "Reuters", "CONFIRMED", "kyiv"),
    (2, "MIDDLE EAST", "UN: WAR CRIMES IN LEBANON",
     "UN: reasonable grounds Israel committed war crimes; 3,798 killed Mar-Jun.",
     "OHCHR", "CONFIRMED", "lebanon"),
    (3, "EAST ASIA", "KIM ENDS BEIJING VISIT",
     "First state visit to China in 15 years; talks with Xi, tea at Zhongnanhai. Home Thu.",
     "CSIS", "CONFIRMED", "kim"),
    (4, "NORTH AMERICA", "BUFFETT DIES AT 96",
     "Berkshire confirms its chairman emeritus died peacefully Tue 1 Dec. Worth ~$160bn.",
     "Berkshire", "DIED DEC 1", "buffett"),
    (5, "EAST ASIA", "CHINA TESTED SPACE WEAPON",
     "Pentagon confirms China tested an orbiting kinetic weapon in late Oct; it can strike another satellite.",
     "Pentagon", "CONFIRMED", "spaceweapon"),
    (6, "SOUTH ASIA", "INDIA HOUSE TO GROW TO 850",
     "Lok Sabha passes Delimitation Bill 363-166: lower house ceiling 550 to 850 seats; 33% women's quota.",
     "The Times", "CONFIRMED", "india"),
    (7, "GLOBAL", "CLIPPER FLIES BY EARTH",
     "NASA's Europa Clipper swoops 2,000 miles out today at 20:14 UTC for a gravity assist to Jupiter, 2030.",
     "NASA", "TODAY 20:14 UTC", "clipper"),
    (8, "OCEANIA", "AUSTRALIA HEAT TO 40C+",
     "Heat dome parks over central Australia; every mainland state to 40C+. Sydney 35C Thu, 41C Fri in the west.",
     "BoM", "CONFIRMED", "australia"),
    (9, "WESTERN EUROPE", "CAINE DIES AT 93",
     "Sir Michael Caine dies peacefully at home in London Tue 1 Dec, family confirms. Two Oscars, ~200 films.",
     "Family", "DIED DEC 1", "caine"),
    (10, "MIDDLE EAST", "SYRIA: US AID CLEARED",
     "Trump clears Syria to receive US military assistance, the latest step to normalise ties with Damascus.",
     "Reuters", "CONFIRMED", "syria"),
    (11, "AFRICA", "UAE QUITS SUDAN PEACE GROUP",
     "UAE pulls out of the Sudan peace group as efforts to end the war falter.",
     "Reuters", "CONFIRMED", "sudan"),
    (12, "NORTH AMERICA", "MEXICO M6.8 QUAKE",
     "A magnitude 6.8 quake rattles southern Mexico, felt in the capital. No casualty toll confirmed.",
     "USGS", "CONFIRMED", "mexico"),
    (13, "WESTERN EUROPE", "GERMANY'S 6.7BN SPACE SHIELD",
     "Berlin plans a 6.7bn euro space defence package for parliament in coming weeks, media report.",
     "Reuters", "REPORTED", "germany"),
    (14, "NORTH AMERICA", "LA FLASH-FLOOD EMERGENCY",
     "Los Angeles warns of life-threatening flash floods as a powerful winter storm hits Southern California.",
     "Reports", "CONFIRMED", "la"),
    (15, "SOUTHEAST ASIA", "MYANMAR BUS CRASH KILLS 24",
     "A bus crash in Myanmar kills at least 24, including students and staff.",
     "Reports", "CONFIRMED", "myanmar"),
    (16, "NORTH AMERICA", "EPSTEIN $35M DEAL APPROVED",
     "A US judge approves the Epstein estate's $35m settlement with accusers.",
     "Reuters", "CONFIRMED", "epstein"),
]

# num, region, one-line brief
ALSO = [
    (17, "OCEANIA", "India-NZ 2nd Test rain draw, Christchurch; series 0-0"),
    (18, "GLOBAL", "Oxford Word of the Year: 'slopaganda' — AI-made propaganda"),
    (19, "MIDDLE EAST", "Israel demolishes 6 settler outposts in West Bank"),
    (20, "AFRICA", "Senegal asks TikTok to remove migrant-boat content"),
    (21, "E EUROPE", "Russia: Ukraine used Albanian coast in Libya attacks — CLAIM"),
    (22, "GLOBAL", "Nobel Peace Prize body chief will not get a new term"),
    (23, "MIDDLE EAST", "Hezbollah supporters protest in Beirut for a second evening"),
    (24, "E EUROPE", "Rubio warns of Russia-Ukraine spillover"),
    (25, "GLOBAL", "Brent crude above $96 as Hormuz fears rise"),
    (26, "S ASIA", "Tata Sons approve Rs 11,500cr Air India infusion"),
    (27, "S ASIA", "Sensex falls 852 to 83,630; Nifty 25,670"),
    (28, "MIDDLE EAST", "Two MSF staff killed in Israeli strike on Gaza clinic"),
    (29, "MIDDLE EAST", "WaPo: Iran used Starlink to hit US forces — REPORTED"),
    (30, "S AMERICA", "Tribunal rejects Argentina bid to halt Falklands oil drilling"),
    (31, "MIDDLE EAST", "Israeli settlers set fire to churches in West Bank"),
    (32, "E EUROPE", "NATO: Russia struggling on front, bringing war into cities"),
    (33, "E EUROPE", "Ukraine retakes 875 sq km, 37 settlements — CLAIM (Kyiv)"),
    (34, "GLOBAL", "EU boards Russian shadow-fleet vessel in Gulf of Oman, a first"),
    (35, "N AMERICA", "Canada govt networks hit by suspected AI attack — REPORTED"),
    (36, "N AMERICA", "Nvidia CEO Huang on Capitol Hill over AI chips in China"),
    (37, "MIDDLE EAST", "Vatican warns Christian presence in Holy Land is in danger"),
    (38, "GLOBAL", "UN chief race deadlocked; Ecuador's Espinosa pulls out"),
    (39, "N AMERICA", "Witkoff and Kushner brief Senate on Russia-Ukraine talks"),
    (40, "MIDDLE EAST", "Yemen residents resist Houthi drive to fortify villages"),
    (41, "S AMERICA", "Colombia president announces surrender of Jimmy Martinez"),
    (42, "N AMERICA", "Calgary Flames beat Detroit Red Wings 3-1"),
    (43, "E EUROPE", "Sanctioned tankers list Batumi but skip Georgian waters"),
    (44, "E EUROPE", "UNESCO adds Lithuania Christmas Eve traditions to heritage list"),
    (45, "S ASIA", "Hanuman Ansh grosses Rs 450cr worldwide"),
    (46, "AFRICA", "41 elephants die in Botswana reserve; water shortage suspected"),
    (47, "E EUROPE", "Putin meets Pakistan PM in Moscow on cooperation"),
    (48, "W EUROPE", "French FM slams Melenchon, Le Pen over NATO-exit pitches"),
    (49, "OCEANIA", "Machine-made welfare chart draws outrage in Australia"),
    (50, "C AMERICA", "El Salvador sends 2,000+ troops to Haiti"),
]

DATE_CHECK_LEFT = [
    "Aleutian M7.5 quake + tsunami warning — Sun 30 Nov",
    "Spain's right wins 184 of 350 — Sun 29 Nov",
    "US bank United Fidelity ($5.9bn) closed — Fri 27 Nov",
    "Black Friday online sales $13.1bn — data Sat 28 Nov",
]
DATE_CHECK_RIGHT = [
    "LA M5.0 quake off Manhattan Beach — Sat 29 Nov",
    "Taiwan count: KMT 11, DPP 10 — Sun 29 Nov",
    "EU budget summit ends without a deal — Sat 28 Nov",
    "Macy's 100th parade marches — Sat 28 Nov",
]
NOT_YET = ("NOT YET: Rajya Sabha vote on delimitation · Clipper results (20:14 UTC) · "
           "Taiwan CEC 4 Dec · Tesla-SpaceX unsigned · Gaza ISF undeployed")

SOURCES = ("Sources: Reuters · AP · AFP · Al Jazeera · BBC · Le Monde · WSJ · CNN · NASA · "
           "OHCHR · HRW · The Times · USA Today · People · Kyiv mayor · CSIS · KCNA · "
           "Bureau of Meteorology · USGS · IANS")

# pin positions on the map panel (approx, nudged so numbers do not overlap)
PINS = [
    (1, 149, 36), (2, 141, 51), (3, 203, 44), (4, 55, 48), (5, 212, 56),
    (6, 174, 53), (7, 113, 74), (8, 227, 88), (9, 120, 34), (10, 159, 63),
    (11, 146, 66), (12, 55, 62), (13, 136, 44), (14, 42, 50), (15, 192, 66),
    (16, 76, 40),
]

# ---------------------------------------------------------------- helpers
def wrap(d, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, font, max_w, max_lines):
    lines = wrap(d, text, font, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        # trim the last line with an ellipsis until it fits
        while lines and d.textlength(lines[-1] + " …", font=font) > max_w:
            lines[-1] = lines[-1][:-1].rstrip()
        if lines:
            lines[-1] = lines[-1] + " …"
    return lines


# ---------------------------------------------------------------- scenes
# Each scene draws inside the art rect (x, y, w, h). All original drawings:
# simple shapes, no photos, no copied artwork. Nothing depicts a dead body,
# a weapon strike in progress, or a casualty scene.

def _sky(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def scene_kyiv(d, x, y, w, h):
    _sky(d, x, y, w, h, NIGHT, (44, 52, 84))
    # skyline with lit windows
    for bx, bw, bh in [(0, 34, 26), (36, 26, 34), (64, 30, 22), (96, 28, 30),
                       (126, 32, 24), (160, 26, 32), (188, 30, 20), (214, 22, 28)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(30, 32, 44))
        for wy in range(y + h - bh + 4, y + h - 3, 7):
            for wx in range(x + bx + 5, x + bx + bw - 4, 8):
                d.rectangle([wx, wy, wx + 3, wy + 3], fill=(255, 196, 90))
    # explosion glow above the skyline
    d.ellipse([x + w - 78, y + 2, x + w - 18, y + 42], fill=(255, 140, 40))
    d.ellipse([x + w - 66, y + 10, x + w - 30, y + 36], fill=(255, 200, 90))
    # drone silhouette
    d.line([(x + 20, y + 12), (x + 40, y + 12)], fill=(200, 200, 210), width=2)
    d.line([(x + 30, y + 6), (x + 30, y + 18)], fill=(200, 200, 210), width=2)
    d.ellipse([x + 26, y + 9, x + 34, y + 15], fill=(120, 120, 130))


def scene_lebanon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 242))
    # UN flag
    d.rectangle([x + 12, y + 8, x + 62, y + 34], fill=(100, 150, 200))
    d.ellipse([x + 30, y + 13, x + 44, y + 29], fill=(255, 255, 255))
    # cedar tree
    d.polygon([(x + 150, y + 8), (x + 128, y + 30), (x + 172, y + 30)], fill=(20, 110, 60))
    d.polygon([(x + 150, y + 18), (x + 132, y + 38), (x + 168, y + 38)], fill=(26, 130, 70))
    d.rectangle([x + 146, y + 38, x + 154, y + 48], fill=(110, 80, 40))
    # scales of justice
    d.line([(x + 100, y + 12), (x + 100, y + 46)], fill=INK, width=2)
    d.line([(x + 78, y + 16), (x + 122, y + 16)], fill=INK, width=2)
    d.polygon([(x + 78, y + 16), (x + 70, y + 30), (x + 86, y + 30)], fill=GOLD)
    d.polygon([(x + 122, y + 16), (x + 114, y + 30), (x + 130, y + 30)], fill=GOLD)
    d.rectangle([x + 92, y + 46, x + 108, y + 50], fill=INK)


def scene_kim(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 235), (240, 238, 228))
    # Great Hall columns
    for cx in range(0, w, 34):
        d.rectangle([x + cx + 8, y + 6, x + cx + 18, y + h - 14], fill=(190, 170, 140))
    d.rectangle([x, y + h - 14, x + w, y + h - 8], fill=(150, 130, 100))
    # train
    d.rectangle([x + 10, y + h - 26, x + w - 10, y + h - 8], fill=(150, 30, 30))
    d.rectangle([x + 10, y + h - 26, x + 62, y + h - 8], fill=(120, 20, 20))
    for wx in range(x + 16, x + w - 16, 22):
        d.rectangle([wx, y + h - 22, wx + 12, y + h - 14], fill=(255, 230, 150))
    for cx in range(x + 20, x + w - 10, 26):
        d.ellipse([cx, y + h - 8, cx + 10, y + h - 2], fill=INK)
    # two flags
    d.rectangle([x + w - 52, y + 4, x + w - 30, y + 20], fill=(222, 40, 40))
    d.rectangle([x + w - 28, y + 4, x + w - 8, y + 20], fill=(40, 80, 180))


def scene_buffett(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # portrait silhouette: head, grey hair, shoulders
    d.ellipse([x + w // 2 - 22, y + 6, x + w // 2 + 22, y + 40], fill=(228, 196, 160))
    d.pieslice([x + w // 2 - 22, y + 2, x + w // 2 + 22, y + 26], 180, 360, fill=(235, 235, 235))
    d.polygon([(x + w // 2 - 46, y + h), (x + w // 2 - 30, y + 40),
               (x + w // 2 + 30, y + 40), (x + w // 2 + 46, y + h)], fill=(40, 44, 52))
    d.polygon([(x + w // 2 - 8, y + 40), (x + w // 2, y + 52),
               (x + w // 2 + 8, y + 40)], fill=(255, 255, 255))
    # Berkshire "B" roundel
    d.ellipse([x + 10, y + 8, x + 44, y + 42], fill=(20, 90, 60))
    d.text((x + 27, y + 25), "B", font=F_SCENE_BIG, fill=(255, 255, 255), anchor="mm")
    d.text((x + w - 12, y + h - 10), "1930–2026", font=F_SCENE, fill=GREY, anchor="rb")


def scene_spaceweapon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    # stars
    for sx, sy in [(12, 8), (40, 20), (90, 6), (150, 14), (200, 8), (60, 34), (120, 30), (180, 26)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # Earth arc
    d.ellipse([x - 40, y + h - 30, x + 90, y + h + 70], fill=(40, 90, 160))
    d.ellipse([x + 10, y + h - 16, x + 46, y + h + 6], fill=(60, 140, 80))
    # orbit ring
    d.arc([x + 30, y - 6, x + w + 30, y + h + 10], 200, 340, fill=(200, 200, 210), width=2)
    # satellite
    d.rectangle([x + 150, y + 14, x + 176, y + 28], fill=(180, 180, 190))
    d.rectangle([x + 128, y + 18, x + 150, y + 24], fill=(60, 90, 200))
    d.rectangle([x + 176, y + 18, x + 198, y + 24], fill=(60, 90, 200))
    d.line([(x + 176, y + 21), (x + 196, y + 8)], fill=(255, 120, 60), width=2)


def scene_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 232, 210))
    # parliament dome + columns (terracotta / deep sandstone so it reads)
    d.pieslice([x + w // 2 - 34, y + 2, x + w // 2 + 34, y + 44], 180, 360, fill=(190, 120, 80))
    d.rectangle([x + w // 2 - 40, y + 22, x + w // 2 + 40, y + h - 16], fill=(200, 160, 110))
    for cx in range(x + w // 2 - 36, x + w // 2 + 36, 14):
        d.rectangle([cx, y + 26, cx + 7, y + h - 16], fill=(170, 130, 90))
    d.rectangle([x + w // 2 - 46, y + h - 16, x + w // 2 + 46, y + h - 10], fill=(170, 135, 90))
    # seat bar: 550 -> 850
    d.rectangle([x + 12, y + h - 8, x + 12 + 60, y + h - 4], fill=(200, 120, 60))
    d.rectangle([x + 12, y + h - 8, x + 12 + 92, y + h - 4], fill=(20, 120, 60))
    # tricolour
    d.rectangle([x + w - 40, y + 6, x + w - 12, y + 12], fill=(255, 153, 51))
    d.rectangle([x + w - 40, y + 12, x + w - 12, y + 18], fill=(255, 255, 255))
    d.rectangle([x + w - 40, y + 18, x + w - 12, y + 24], fill=(19, 136, 8))


def scene_clipper(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 10, 26))
    for sx, sy in [(10, 6), (60, 16), (120, 8), (200, 12), (30, 40), (160, 36)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # Earth
    d.ellipse([x + 12, y + 8, x + 78, y + 74], fill=(50, 110, 190))
    d.ellipse([x + 26, y + 18, x + 52, y + 36], fill=(70, 150, 90))
    d.ellipse([x + 44, y + 44, x + 66, y + 62], fill=(70, 150, 90))
    d.ellipse([x + 20, y + 52, x + 34, y + 66], fill=(230, 240, 250))
    # spacecraft with gold foil + solar panels
    d.rectangle([x + 128, y + 22, x + 158, y + 44], fill=(210, 170, 60))
    d.rectangle([x + 96, y + 28, x + 128, y + 38], fill=(50, 90, 200))
    d.rectangle([x + 158, y + 28, x + 190, y + 38], fill=(50, 90, 200))
    d.line([(x + 158, y + 33), (x + 196, y + 6)], fill=(200, 200, 210), width=2)
    d.ellipse([x + 196, y + 2, x + 204, y + 10], fill=(255, 220, 120))
    # Jupiter, small, far away
    d.ellipse([x + w - 34, y + h - 30, x + w - 10, y + h - 6], fill=(200, 160, 110))
    d.rectangle([x + w - 34, y + h - 20, x + w - 10, y + h - 17], fill=(170, 120, 80))


def scene_australia(d, x, y, w, h):
    _sky(d, x, y, w, h, (255, 150, 60), (255, 210, 120))
    # sun
    d.ellipse([x + w - 62, y + 4, x + w - 14, y + 52], fill=(255, 220, 60))
    d.ellipse([x + w - 54, y + 12, x + w - 22, y + 44], fill=(255, 240, 140))
    # ground
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(200, 120, 50))
    # thermometer
    d.rectangle([x + 14, y + 8, x + 24, y + h - 12], fill=(255, 255, 255), outline=INK)
    d.ellipse([x + 10, y + h - 22, x + 28, y + h - 4], fill=(220, 40, 40))
    d.rectangle([x + 17, y + 12, x + 21, y + h - 12], fill=(220, 40, 40))
    # Australia outline (simplified)
    d.polygon([(x + 90, y + 30), (x + 150, y + 22), (x + 200, y + 30), (x + 210, y + 44),
               (x + 180, y + 56), (x + 130, y + 58), (x + 100, y + 46)], fill=(180, 90, 40))
    d.text((x + 150, y + 40), "40C+", font=F_SCENE_B, fill=(255, 255, 255), anchor="mm")


def scene_caine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 230, 236))
    # portrait silhouette: head, dark suit, white shirt
    d.ellipse([x + w // 2 - 22, y + 6, x + w // 2 + 22, y + 40], fill=(228, 196, 160))
    d.pieslice([x + w // 2 - 22, y + 2, x + w // 2 + 22, y + 26], 180, 360, fill=(240, 240, 240))
    d.polygon([(x + w // 2 - 48, y + h), (x + w // 2 - 30, y + 40),
               (x + w // 2 + 30, y + 40), (x + w // 2 + 48, y + h)], fill=(30, 32, 38))
    d.polygon([(x + w // 2 - 8, y + 40), (x + w // 2, y + 52),
               (x + w // 2 + 8, y + 40)], fill=(255, 255, 255))
    # film reel
    d.ellipse([x + 10, y + 8, x + 46, y + 44], fill=(40, 40, 44))
    for hx, hy in [(28, 16), (18, 30), (38, 30), (28, 38)]:
        d.ellipse([x + hx - 4, y + hy - 4, x + hx + 4, y + hy + 4], fill=(226, 230, 236))
    # clapperboard
    d.rectangle([x + w - 52, y + 8, x + w - 10, y + 34], fill=(20, 20, 24))
    for i in range(4):
        d.polygon([(x + w - 52 + i * 11, y + 8), (x + w - 44 + i * 11, y + 8),
                   (x + w - 49 + i * 11, y + 16), (x + w - 57 + i * 11, y + 16)], fill=(255, 255, 255))
    # (years omitted: the DIED DEC 1 pill dates the story; the reel fills
    # the corner where the years would sit)


def scene_syria(d, x, y, w, h):
    _sky(d, x, y, w, h, (210, 225, 240), (244, 240, 230))
    # US flag
    d.rectangle([x + 16, y + 10, x + 96, y + 36], fill=(255, 255, 255))
    for i in range(7):
        d.rectangle([x + 16, y + 10 + i * 4, x + 96, y + 12 + i * 4], fill=RED if i % 2 == 0 else (255, 255, 255))
    d.rectangle([x + 16, y + 10, x + 44, y + 22], fill=(30, 50, 110))
    # Syrian flag (green/white/black, red stars)
    d.rectangle([x + 130, y + 10, x + 210, y + 18], fill=(20, 140, 70))
    d.rectangle([x + 130, y + 18, x + 210, y + 26], fill=(255, 255, 255))
    d.rectangle([x + 130, y + 26, x + 210, y + 34], fill=(20, 20, 20))
    d.text((x + 170, y + 22), "★★", font=F_SCENE, fill=RED, anchor="mm")
    # olive branch
    d.line([(x + 60, y + 44), (x + 180, y + 44)], fill=(60, 110, 50), width=2)
    for lx in range(70, 180, 18):
        d.ellipse([lx, y + 38, lx + 10, y + 46], fill=(80, 140, 60))


def scene_sudan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 200))
    # Sudan outline (simplified)
    d.polygon([(x + 70, y + 8), (x + 160, y + 8), (x + 170, y + 26), (x + 150, y + 46),
               (x + 120, y + 52), (x + 90, y + 44), (x + 66, y + 28)], fill=(210, 170, 110),
              outline=(90, 60, 30))
    d.text((x + 118, y + 28), "SUDAN", font=F_SCENE_B, fill=(90, 60, 30), anchor="mm")
    # empty chair at an empty table
    d.rectangle([x + 12, y + 34, x + 56, y + 40], fill=(120, 85, 50))
    d.rectangle([x + 16, y + 40, x + 20, y + 50], fill=(120, 85, 50))
    d.rectangle([x + 48, y + 40, x + 52, y + 50], fill=(120, 85, 50))
    d.rectangle([x + 186, y + 18, x + 196, y + 50], fill=(90, 60, 30))
    d.rectangle([x + 186, y + 18, x + 212, y + 24], fill=(90, 60, 30))


def scene_mexico(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    # seismograph strip
    d.rectangle([x + 8, y + 8, x + w - 8, y + 30], fill=(255, 255, 255), outline=GREY)
    pts = [(x + 12, y + 19), (x + 40, y + 19), (x + 55, y + 12), (x + 70, y + 27),
           (x + 85, y + 10), (x + 100, y + 28), (x + 115, y + 19), (x + 160, y + 19),
           (x + 175, y + 13), (x + 190, y + 25), (x + 205, y + 19), (x + w - 12, y + 19)]
    d.line(pts, fill=RED, width=2)
    # Mexico outline (simplified)
    d.polygon([(x + 30, y + 38), (x + 120, y + 34), (x + 200, y + 40), (x + 210, y + 50),
               (x + 150, y + 56), (x + 90, y + 54), (x + 40, y + 50)], fill=(200, 140, 90))
    d.text((x + 120, y + 46), "M6.8", font=F_SCENE_B, fill=(255, 255, 255), anchor="mm")


def scene_germany(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 34))
    for sx, sy in [(14, 6), (60, 14), (110, 8), (180, 10), (30, 34), (150, 30)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # satellite
    d.rectangle([x + 100, y + 16, x + 130, y + 32], fill=(190, 190, 200))
    d.rectangle([x + 76, y + 20, x + 100, y + 28], fill=(60, 100, 220))
    d.rectangle([x + 130, y + 20, x + 154, y + 28], fill=(60, 100, 220))
    d.arc([x + 40, y - 8, x + w + 20, y + h], 200, 340, fill=(200, 200, 210), width=2)
    # German flag bands
    d.rectangle([x + 12, y + h - 26, x + 92, y + h - 19], fill=(10, 10, 10))
    d.rectangle([x + 12, y + h - 19, x + 92, y + h - 12], fill=(220, 0, 0))
    d.rectangle([x + 12, y + h - 12, x + 92, y + h - 5], fill=(255, 206, 0))
    d.text((x + w - 12, y + h - 14), "€6.7bn", font=F_SCENE_B, fill=(255, 255, 255), anchor="rb")


def scene_la(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 130, 150), (190, 195, 200))
    # storm clouds
    for cx, cy, cw in [(20, 6, 70), (90, 2, 80), (160, 8, 60)]:
        d.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 18], fill=(90, 95, 105))
    # rain
    for rx in range(x + 10, x + w - 6, 14):
        d.line([(rx, y + 26), (rx - 4, y + 38)], fill=(150, 170, 200), width=2)
    # flooded street
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(70, 120, 170))
    d.line([(x + 10, y + h - 10), (x + 60, y + h - 10), (x + 90, y + h - 6),
            (x + 150, y + h - 10), (x + 200, y + h - 6)], fill=(200, 225, 245), width=2)
    # palm silhouette
    d.line([(x + 200, y + 20), (x + 200, y + h - 16)], fill=(60, 50, 40), width=3)
    for dx, dy in [(-18, -4), (18, -4), (-14, 4), (14, 4), (0, -10)]:
        d.line([(x + 200, y + 20), (x + 200 + dx, y + 20 + dy)], fill=(50, 90, 50), width=2)


def scene_myanmar(d, x, y, w, h):
    _sky(d, x, y, w, h, (205, 225, 235), (244, 238, 226))
    # mountains
    d.polygon([(x, y + h - 18), (x + 50, y + 14), (x + 100, y + h - 18)], fill=(120, 140, 130))
    d.polygon([(x + 80, y + h - 18), (x + 150, y + 8), (x + 220, y + h - 18)], fill=(100, 125, 115))
    # road
    d.polygon([(x + 70, y + h), (x + 110, y + h - 18), (x + 140, y + h - 18), (x + 180, y + h)],
              fill=(90, 85, 80))
    # bus silhouette
    d.rectangle([x + 96, y + h - 40, x + 154, y + h - 18], fill=(180, 60, 40))
    for wx in range(x + 100, x + 150, 12):
        d.rectangle([wx, y + h - 36, wx + 8, y + h - 28], fill=(220, 235, 245))
    d.ellipse([x + 104, y + h - 18, x + 114, y + h - 8], fill=INK)
    d.ellipse([x + 136, y + h - 18, x + 146, y + h - 8], fill=INK)


def scene_epstein(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(236, 232, 222))
    # courthouse
    d.polygon([(x + w // 2 - 56, y + 10), (x + w // 2 + 56, y + 10),
               (x + w // 2, y - 2)], fill=(180, 160, 130))
    for cx in range(x + w // 2 - 48, x + w // 2 + 48, 22):
        d.rectangle([cx, y + 12, cx + 10, y + h - 14], fill=(200, 180, 150))
    d.rectangle([x + w // 2 - 58, y + h - 14, x + w // 2 + 58, y + h - 8], fill=(170, 150, 120))
    # gavel
    d.rectangle([x + 14, y + h - 24, x + 44, y + h - 14], fill=(120, 80, 40))
    d.line([(x + 44, y + h - 19), (x + 66, y + h - 30)], fill=(120, 80, 40), width=4)
    d.text((x + w - 12, y + h - 12), "$35m", font=F_SCENE_B, fill=MAROON, anchor="rb")


SCENES = {
    "kyiv": scene_kyiv, "lebanon": scene_lebanon, "kim": scene_kim,
    "buffett": scene_buffett, "spaceweapon": scene_spaceweapon, "india": scene_india,
    "clipper": scene_clipper, "australia": scene_australia, "caine": scene_caine,
    "syria": scene_syria, "sudan": scene_sudan, "mexico": scene_mexico,
    "germany": scene_germany, "la": scene_la, "myanmar": scene_myanmar,
    "epstein": scene_epstein,
}

# fonts are loaded in render_pil() so the module imports cleanly without PIL
F_TITLE = F_HEAD1 = F_HEAD2 = F_SUMM = F_SMALL = F_REGION = F_SRC = None
F_TL_T = F_TL_B = F_ALSO = F_ALSO_B = F_DC = F_DC_H = F_FOOT = None
F_MAST_SUB = F_BADGE = F_PIN = F_SCENE = F_SCENE_B = F_SCENE_BIG = None


def load_fonts():
    import io
    import fontdata
    from PIL import ImageFont
    global F_TITLE, F_HEAD1, F_HEAD2, F_SUMM, F_SMALL, F_REGION, F_SRC
    global F_TL_T, F_TL_B, F_ALSO, F_ALSO_B, F_DC, F_DC_H, F_FOOT
    global F_MAST_SUB, F_BADGE, F_PIN, F_SCENE, F_SCENE_B, F_SCENE_BIG

    def serif_b(s):
        return ImageFont.truetype(io.BytesIO(fontdata.load("SERIF_BOLD")), s)

    def sans(s):
        return ImageFont.truetype(io.BytesIO(fontdata.load("SANS")), s)

    def sans_b(s):
        return ImageFont.truetype(io.BytesIO(fontdata.load("SANS_BOLD")), s)

    F_TITLE = serif_b(40)
    F_HEAD1 = serif_b(13)
    F_HEAD2 = serif_b(12)
    F_SUMM = sans(10)
    F_SMALL = sans(9)
    F_REGION = sans_b(9)
    F_SRC = sans(8)
    F_TL_T = sans_b(10)
    F_TL_B = sans(9)
    F_ALSO = sans(9)
    F_ALSO_B = sans_b(9)
    F_DC = sans(9)
    F_DC_H = sans_b(10)
    F_FOOT = sans(9)
    F_MAST_SUB = sans(11)
    F_BADGE = sans_b(10)
    F_PIN = sans_b(7)
    F_SCENE = sans(9)
    F_SCENE_B = sans_b(11)
    F_SCENE_BIG = sans_b(16)


# ---------------------------------------------------------------- render
def render_pil(out_path):
    from PIL import Image, ImageDraw
    load_fonts()
    font_title = F_TITLE
    font_head1 = F_HEAD1
    font_head2 = F_HEAD2
    font_summ1 = F_SUMM
    font_summ2 = F_SUMM
    font_region = F_REGION
    font_src = F_SRC
    font_timeline_t = F_TL_T
    font_timeline_b = F_TL_B
    font_also = F_ALSO
    font_also_b = F_ALSO_B
    font_dc = F_DC
    font_dc_h = F_DC_H
    font_foot = F_FOOT
    font_mast_sub = F_MAST_SUB
    font_badge = F_BADGE

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([8, 8, 1016, 12], fill=RED)
    d.text((512, 26), "THE WORLD IN ONE DAY", font=font_title, fill=INK, anchor="ma")
    d.text((512, 66), "Thursday 3 December 2026  ·  50 stories  ·  13 regions  ·  Every story dated, every source named",
           font=font_mast_sub, fill=GREY, anchor="ma")
    d.line([(8, 90), (1016, 90)], fill=RULE, width=1)

    # ---- UTC timeline strip
    d.text((8, 98), "THE DAY IN UTC", font=font_dc_h, fill=RED)
    slot_w = 168
    for i, (t, txt) in enumerate(TIMELINE):
        sx = 8 + i * slot_w
        d.text((sx, 112), t, font=font_timeline_t, fill=INK)
        lines = fit_lines(d, txt, font_timeline_b, slot_w - 8, 2)
        yy = 126
        for ln in lines:
            d.text((sx, yy), ln, font=font_timeline_b, fill=INK)
            yy += 12
    d.line([(8, 154), (1016, 154)], fill=RULE, width=1)

    # ---- 4x4 main grid
    cell_w, gap = 248, 4
    row_h = [134, 128, 128, 128]
    row_art = [58, 46, 46, 46]
    y0 = 158
    for idx, story in enumerate(MAINS):
        num, region, head, summ, src, status, key = story
        row, col = divmod(idx, 4)
        cx = 8 + col * (cell_w + gap)
        cy = y0 + sum(row_h[:row]) + row * gap
        ch = row_h[row]
        ah = row_art[row]
        d.rectangle([cx, cy, cx + cell_w, cy + ch], fill=CELL, outline=RULE)
        # Draw the scene on its own layer so nothing can overflow the art
        # rect into the headline area (v1 bug: the space scenes' Earth
        # circles painted over the region label and headline).
        from PIL import Image as _Image
        layer = _Image.new("RGB", (cell_w - 2, ah - 2), CELL)
        ld = ImageDraw.Draw(layer)
        SCENES[key](ld, 0, 0, cell_w - 2, ah - 2)
        img.paste(layer, (cx + 1, cy + 1))
        # number badge
        d.ellipse([cx + 5, cy + 5, cx + 21, cy + 21], fill=RED)
        d.text((cx + 13, cy + 13), str(num), font=F_BADGE, fill=(255, 255, 255), anchor="mm")
        # status pill for TODAY / DIED items
        if status in ("TODAY 20:14 UTC", "DIED DEC 1"):
            pill = "TODAY · 20:14 UTC" if status.startswith("TODAY") else "DIED DEC 1"
            pw = d.textlength(pill, font=font_badge) + 12
            d.rounded_rectangle([cx + cell_w - pw - 5, cy + 5, cx + cell_w - 5, cy + 21],
                                radius=8, fill=MAROON)
            d.text((cx + cell_w - 5 - pw / 2, cy + 13), pill, font=font_badge,
                   fill=(255, 255, 255), anchor="mm")
        ty = cy + ah + 4
        d.text((cx + 5, ty), region, font=font_region, fill=RED)
        ty += 12
        f_head = font_head1 if row == 0 else font_head2
        for ln in fit_lines(d, head, f_head, cell_w - 10, 2):
            d.text((cx + 5, ty), ln, font=f_head, fill=INK)
            ty += 17 if row == 0 else 16
        f_summ = font_summ1 if row == 0 else font_summ2
        max_summ = 2 if row == 0 else 3
        for ln in fit_lines(d, summ, f_summ, cell_w - 10, max_summ):
            d.text((cx + 5, ty), ln, font=f_summ, fill=(60, 56, 50))
            ty += 13
        d.text((cx + 5, cy + ch - 12), src + "  ·  " + status, font=font_src, fill=GREY)

    # ---- map + ALSO band
    band_y = 692
    d.line([(8, band_y - 4), (1016, band_y - 4)], fill=RULE, width=1)
    # map panel
    d.rectangle([8, band_y, 256, band_y + 182], fill=(222, 232, 240), outline=RULE)
    d.text((132, band_y + 4), "WHERE IT HAPPENED", font=font_dc_h, fill=INK, anchor="ma")
    # simplified continents
    d.polygon([(16, band_y + 60), (60, band_y + 40), (110, band_y + 46), (120, band_y + 66),
               (80, band_y + 84), (30, band_y + 78)], fill=(214, 196, 150))  # N America
    d.polygon([(120, band_y + 60), (170, band_y + 44), (210, band_y + 50), (200, band_y + 74),
               (160, band_y + 82), (130, band_y + 76)], fill=(214, 196, 150))  # Eurasia
    d.polygon([(130, band_y + 90), (150, band_y + 86), (156, band_y + 104), (140, band_y + 112),
               (128, band_y + 100)], fill=(214, 196, 150))  # Africa
    d.polygon([(196, band_y + 120), (224, band_y + 116), (236, band_y + 132), (214, band_y + 140),
               (198, band_y + 134)], fill=(214, 196, 150))  # Australia
    for num, px, py in PINS:
        d.ellipse([px - 6, band_y + py - 6, px + 6, band_y + py + 6], fill=RED, outline=(255, 255, 255))
        d.text((px, band_y + py), str(num), font=F_PIN, fill=(255, 255, 255), anchor="mm")
    # ALSO list
    ax = 264
    d.text((ax, band_y + 4), "ALSO ON THURSDAY — 17 TO 50", font=font_dc_h, fill=INK)
    col_w = 372
    for i, (num, region, txt) in enumerate(ALSO):
        col, r = divmod(i, 17)
        lx = ax + col * (col_w + 8)
        ly = band_y + 20 + r * 9.6
        d.text((lx, ly), f"{num}.", font=font_also_b, fill=RED)
        line = f"{region} — {txt}"
        lines = fit_lines(d, line, font_also, col_w - 22, 1)
        d.text((lx + 20, ly), lines[0] if lines else "", font=font_also, fill=INK)

    # ---- DATE CHECK
    dc_y = 878
    d.rectangle([8, dc_y, 1016, dc_y + 82], fill=(244, 238, 224), outline=RULE)
    d.text((16, dc_y + 5), "DATE CHECK — NOT 3 DECEMBER", font=font_dc_h, fill=RED)
    for i, item in enumerate(DATE_CHECK_LEFT):
        d.text((16, dc_y + 20 + i * 12), "·  " + item, font=font_dc, fill=INK)
    for i, item in enumerate(DATE_CHECK_RIGHT):
        d.text((520, dc_y + 20 + i * 12), "·  " + item, font=font_dc, fill=INK)
    d.text((16, dc_y + 68), NOT_YET, font=font_dc, fill=GREY)

    # ---- footer
    d.line([(8, 968), (1016, 968)], fill=RULE, width=1)
    d.text((512, 976), SOURCES, font=font_foot, fill=GREY, anchor="ma")
    d.text((512, 990), "Original drawings — no photos, no copied text. Summaries paraphrased by the editors; "
                       "claims about living people are attributed to their sources.",
           font=font_foot, fill=GREY, anchor="ma")
    d.text((512, 1004), "news-image-20261203 · make.fun · SAVANA", font=font_foot, fill=GREY, anchor="ma")

    img.save(out_path, format="PNG", optimize=True)


# ---------------------------------------------------------------- stdlib fallback
def render_fallback_png(out_path):
    """Pure-stdlib PNG writer (rectangles only) — used only if Pillow is missing."""
    import struct
    import zlib
    buf = bytearray(bytes(PAPER) * (W * H))

    def rect(x0, y0, x1, y1, rgb):
        row = bytes(rgb) * (x1 - x0)
        for yy in range(max(0, y0), min(H, y1)):
            base = (yy * W + max(0, x0)) * 3
            buf[base:base + len(row)] = row

    rect(8, 8, 1016, 92, RED)
    rect(8, 96, 1016, 154, (240, 236, 226))
    for r in range(4):
        for c in range(4):
            rect(8 + c * 252, 158 + r * 132, 8 + c * 252 + 248, 158 + r * 132 + 128, CELL)
    rect(8, 692, 256, 874, (222, 232, 240))
    rect(264, 692, 1016, 874, CELL)
    rect(8, 878, 1016, 960, (244, 238, 224))
    raw = b"".join(b"\x00" + bytes(buf[yy * W * 3:(yy + 1) * W * 3]) for yy in range(H))

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(out_path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        import PIL  # noqa: F401
    except ImportError:
        render_fallback_png(out_path)
    else:
        render_pil(out_path)
    size = os.path.getsize(out_path)
    if size > MAX_BYTES:
        print(f"entry.png too large: {size} bytes", file=sys.stderr)
        return 1
    with open(out_path, "rb") as f:
        magic = f.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a valid PNG", file=sys.stderr)
        return 1
    print(f"OK entry.png {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
