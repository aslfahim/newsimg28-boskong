#!/usr/bin/env python3
"""Render 'The Saturday Broadsheet' — 40 world-news stories from
Saturday 28 November 2026 on one dense 1024x1024 newspaper front page.

Deterministic: fixed fonts, fixed layout, no randomness, no network.
Run twice and the PNG bytes are identical.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)      # newsprint cream
INK = (18, 18, 18)           # near-black ink
RULE = (90, 84, 72)          # grey rule lines
ACCENT = (140, 20, 20)       # deep newspaper red
MUTED = (96, 90, 80)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured with the real font; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, text, fnt, width):
    """Truncate one line with an ellipsis so it fits width."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    ell = "..."
    while text and draw.textlength(text + ell, font=fnt) > width:
        text = text[:-1]
    return text + ell


# (number, region, headline, one-line summary)
COL1 = [
    ("ASIA", [
        (6, "Taiwan", "Taiwan votes in local polls and nuclear referendum",
         "KMT holds Taipei; 33 warplanes sent."),
        (11, "Myanmar", "Myanmar airstrike on village school kills at least 30",
         "School, monastery hit in ceremony."),
        (29, "Cyber", "North Korean hackers launder $6.3bn crypto haul",
         "Funds moved via obscure services."),
    ]),
    ("MIDDLE EAST", [
        (3, "Saudi Arabia", "Houthi cruise missile aimed at Riyadh intercepted",
         "Third weapon type in 72 hours."),
        (4, "Gaza", "Israeli strike kills two MSF staff outside Gaza clinic",
         "MSF Gaza staff death toll reaches 17."),
        (12, "Gulf of Oman", "US disables ship that tried to breach Iran blockade",
         "Second tanker hit in blockade."),
        (31, "Kuwait", "Italy: Iranian-made drone killed two Italians in Kuwait",
         "Iran denies blame for drone deaths."),
        (32, "Yemen", "Saudi-led strikes hit Sanaa; 11 killed in Taiz",
         "Houthis report civilian deaths."),
    ]),
    ("EUROPE", [
        (2, "Ukraine", "Russia claims record 1,246 Ukrainian drones downed",
         "Kyiv offers Black Sea ceasefire."),
        (7, "Spain", "Spain votes Sunday in snap election; right ahead",
         "PP and Vox on course for majority."),
        (8, "Germany", "Germany passes record \u20ac556bn budget for 2027",
         "€210bn borrowing for defence."),
        (13, "EU", "EU budget talks collapse; \u20ac45bn Ukraine loan hangs",
         "Deadlocked after 12 hours; retry Dec."),
        (40, "Davis Cup", "Italy reach fourth straight Davis Cup final",
         "Musetti stars in 2–1 win."),
    ]),
]

COL2 = [
    ("AFRICA", [
        (9, "Kenya", "Kenyan cult leader convicted over 123 more deaths",
         "Guilty of manslaughter in Shakahola."),
        (14, "Senegal", "Senegal reclaims AFCON title as CAS overturns ruling",
         "1–0 final win over Morocco restored."),
        (15, "DR Congo", "DR Congo Ebola outbreak passes 12,000 cases",
         "5,904 dead; Ituri fighting disrupts."),
        (33, "South Sudan", "South Sudan voter registration closes for first vote",
         "First vote since independence."),
        (34, "Zambia", "First generic HIV prevention jabs reach Zambia",
         "Twice-yearly jabs land; Uganda next."),
        (35, "Guinea-Bissau", "Guinea-Bissau junta postpones elections to 2028",
         "Transition extended; crisis deepens."),
        (36, "Niger", "Islamic State attack kills at least 13 guards in Niger",
         "Ambush at Sanam; toll may reach 32."),
        (37, "Egypt", "Cairo ring-road tanker fire kills 31",
         "Tanker overturns and ignites."),
    ]),
    ("NORTH AMERICA", [
        (20, "Canada", "Canada's top court upholds Quebec symbols ban",
         "6–1 ruling backs Bill 21."),
        (21, "USA", "Trump calls pre-election GDP figures \u2018fake\u2019",
         "Probe demanded; growth revised to 4.3%."),
        (22, "USA", "Black Friday online sales to top $13bn in the US",
         "$9.7bn by 6:30pm ET, up 12.8%."),
        (23, "USA", "US trade deficit widens as AI buildout lifts imports",
         "Imports hit record high despite tariffs."),
        (24, "USA", "Macy's 100th parade marches \u2014 a day late",
         "Storm-postponed parade fills Manhattan."),
    ]),
]

COL3 = [
    ("NORTH AMERICA", [
        (30, "USA", "Hackers breached US Air Force Cloud One platform",
         "Pentagon denies attack on flagship cloud."),
    ]),
    ("SOUTH AMERICA", [
        (10, "Peru", "Peruvian Air Force helicopter crash kills eight",
         "Pilot sole survivor in VRAEM valley."),
        (16, "Argentina", "Argentina bans central bank printing money for state",
         "Milei pillar enshrined by Congress."),
        (17, "Falklands", "Tribunal rejects Argentina bid to halt Falklands oil",
         "ITLOS votes 18–3; UK vindicated."),
        (18, "Brazil", "Lula picks banker Trabuco as finance minister",
         "Real falls 1.65% on the news."),
        (19, "Peru / Ecuador", "El Ni\u00f1o rains flood cities in Peru and Ecuador",
         "Rivers overflow in El Niño rains."),
    ]),
    ("OCEANIA", [
        (5, "Australia", "Labor loses Victoria after 12 years in landslide",
         "Wilson first elected female premier."),
        (38, "New Zealand", "NZ final count leaves coalition one seat short",
         "Parliament hung; centre holds sway."),
        (39, "Cricket", "Australia drops Lyon; NZ name pace-heavy squads",
         "Veteran spinner, 39, left out."),
    ]),
    ("GLOBAL", [
        (25, "Markets", "Stocks post best week in over a year",
         "S&P +5.6% as Huang returns to Nvidia."),
        (26, "Space", "BepiColombo reaches Mercury orbit despite glitch",
         "€2bn probe on track for science in 2027."),
        (27, "Health", "WHO: measles deaths at historic low \u2014 but returning",
         "59 countries had large outbreaks."),
        (28, "Hunger", "UN warns hunger will deepen in 16 countries",
         "War, fuel costs, aid cuts collide."),
    ]),
]

COLUMNS = [COL1, COL2, COL3]
LEAD_NUM = 1
LEAD_HEAD = "Blast beside Afghan school kills seven pupils"
LEAD_DECK = ("Explosion at a mining depot in Kunar injures up to 110 \u2014 "
             "the day's deadliest incident \u00b7 28 November 2026")


def column_height(draw, sections, col_w, hf, bf, gap, hgap):
    """Measure one column's total height at the given font sizes."""
    f_head = font(SERIF_B, hf)
    f_body = font(SANS, bf)
    f_sec = font(SANS_B, 11)
    total = 0
    for sec_name, stories in sections:
        total += 15 + 4  # section header + space
        for num, region, head, summ in stories:
            lines = wrap(draw, f"{num}. {head}", f_head, col_w)
            total += len(lines) * int(hf * 1.22) + int(bf * 1.3) + gap
    return total


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- outer double frame ---
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=RULE, width=1)

    x0, x1 = 30, W - 30
    y = 28

    # --- masthead ---
    f_name = font(SERIF_B, 56)
    name = "THE SATURDAY BROADSHEET"
    nw = d.textlength(name, font=f_name)
    d.text(((W - nw) / 2, y), name, font=f_name, fill=INK)
    y += 66
    d.line([(x0, y), (x1, y)], fill=INK, width=2)
    y += 5
    d.line([(x0, y), (x1, y)], fill=INK, width=1)
    y += 7
    f_folio = font(SANS_B, 12)
    folio = "SATURDAY, 28 NOVEMBER 2026  \u00b7  40 STORIES  \u00b7  8 REGIONS  \u00b7  THE WORLD IN ONE PAGE"
    fw = d.textlength(folio, font=f_folio)
    d.text(((W - fw) / 2, y), folio, font=f_folio, fill=ACCENT)
    y += 20
    d.line([(x0, y), (x1, y)], fill=INK, width=1)
    y += 8

    # --- lead story ---
    f_kick = font(SANS_B, 11)
    kick = "THE DAY'S LEAD  \u2014  KUNAR, AFGHANISTAN  \u00b7  STORY 1 OF 40"
    d.text((x0, y), kick, font=f_kick, fill=ACCENT)
    y += 16
    f_lead = font(SERIF_B, 34)
    lw = d.textlength(LEAD_HEAD, font=f_lead)
    d.text(((W - lw) / 2, y), LEAD_HEAD, font=f_lead, fill=INK)
    y += 42
    f_deck = font(SERIF, 15)
    dw = d.textlength(LEAD_DECK, font=f_deck)
    d.text(((W - dw) / 2, y), LEAD_DECK, font=f_deck, fill=MUTED)
    y += 24
    d.line([(x0, y), (x1, y)], fill=INK, width=2)
    y += 5
    d.line([(x0, y), (x1, y)], fill=INK, width=1)
    y += 10

    # --- three columns ---
    col_top = y
    col_bottom = H - 58
    avail = col_bottom - col_top
    gutter = 14
    col_w = (x1 - x0 - 2 * gutter) // 3
    col_x = [x0, x0 + col_w + gutter, x0 + 2 * (col_w + gutter)]

    # auto-fit: shrink headline/body fonts until every column fits
    hf, bf, gap = 14.0, 11.0, 7
    for _ in range(12):
        heights = [column_height(d, s, col_w, hf, bf, gap, 4) for s in COLUMNS]
        if max(heights) <= avail:
            break
        hf -= 0.5
        bf -= 0.5
        gap = max(4, gap - 1)

    f_head = font(SERIF_B, hf)
    f_body = font(SANS, bf)
    f_sec = font(SANS_B, 11)
    lh_head = int(hf * 1.22)
    lh_body = int(bf * 1.3)

    for ci, sections in enumerate(COLUMNS):
        cx = col_x[ci]
        cy = col_top
        # vertical rule between columns
        if ci > 0:
            d.line([(cx - gutter // 2 - 1, col_top), (cx - gutter // 2 - 1, col_bottom)],
                   fill=RULE, width=1)
        for sec_name, stories in sections:
            d.text((cx, cy), sec_name, font=f_sec, fill=ACCENT)
            sw = d.textlength(sec_name, font=f_sec)
            d.line([(cx + sw + 6, cy + 6), (cx + col_w, cy + 6)], fill=RULE, width=1)
            cy += 15 + 4
            for num, region, head, summ in stories:
                lines = wrap(d, f"{num}. {head}", f_head, col_w)[:2]
                for ln in lines:
                    d.text((cx, cy), ln, font=f_head, fill=INK)
                    cy += lh_head
                body = fit_line(d, f"{region.upper()} \u2014 {summ}", f_body, col_w)
                d.text((cx, cy), body, font=f_body, fill=MUTED)
                cy += lh_body + gap

    # --- footer ---
    fy = H - 52
    d.line([(x0, fy), (x1, fy)], fill=INK, width=1)
    fy += 6
    f_foot = font(SANS, 10.5)
    foot1 = ("ASIA 8  \u00b7  MIDDLE EAST 7  \u00b7  EUROPE 7  \u00b7  AFRICA 7  \u00b7  "
             "N. AMERICA 5  \u00b7  S. AMERICA 4  \u00b7  OCEANIA 3  \u00b7  GLOBAL 3")
    fw1 = d.textlength(foot1, font=f_foot)
    d.text(((W - fw1) / 2, fy), foot1, font=f_foot, fill=INK)
    fy += 14
    foot2 = "Sources: AP \u00b7 Reuters \u00b7 AFP \u00b7 WHO \u00b7 UN \u00b7 ESA \u00b7 national wires \u2014 every story dated Saturday 28 November 2026"
    fw2 = d.textlength(foot2, font=f_foot)
    d.text(((W - fw2) / 2, fy), foot2, font=f_foot, fill=MUTED)

    return img


if __name__ == "__main__":
    render().save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")
