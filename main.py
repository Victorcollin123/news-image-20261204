#!/usr/bin/env python3
"""THE WORLD - Friday 4 December 2026, in one image.

A one-page newspaper front page drawn entirely in code: a hand-rolled
5x7 bitmap font, a zlib PNG encoder, and a small canvas of rectangles,
lines and circles. Pure Python 3.13 standard library, no network, no
clock, no randomness: two runs write the same bytes.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5 wide x 7 tall bitmap glyphs, written for this page. '#' is ink.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#.#", ".#...", ".####", "#...#", ".###."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "\\": ("#....", "#....", ".#...", "..#..", "...#.", "....#", "....#"),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "{": ("...##", "..#..", "..#..", ".##..", "..#..", "..#..", "...##"),
    "}": ("##...", "..#..", "..#..", "..##.", "..#..", "..#..", "##..."),
}
BLANK = (".....",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines that fit max_w pixels."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- PNG
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(rgb, w, h):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- canvas
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (24, 48, 96)
GREY = (110, 108, 100)
LIGHT = (232, 227, 214)
SKY = (176, 205, 226)
SEA = (46, 92, 138)
SAND = (214, 196, 150)
GOLD = (196, 148, 44)


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def box(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r * 2:
                    self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, True)

    def ring(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, False)

    def tri(self, x1, y1, x2, y2, x3, y3, c):
        # filled triangle via scanline
        ys = sorted([(x1, y1), (x2, y2), (x3, y3)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / max(1, by - ay)
                xa = ax + (bx - ax) * t1
                t2 = (y - ay) / max(1, cy - ay)
                xb = ax + (cx - ax) * t2
            else:
                t1 = (y - by) / max(1, cy - by)
                xa = bx + (cx - bx) * t1
                t2 = (y - ay) / max(1, cy - ay)
                xb = ax + (cx - ax) * t2
            lo, hi = sorted((int(xa), int(xb)))
            for x in range(lo, hi + 1):
                self.set(x, y, c)

    def glyph(self, x, y, ch, scale, c):
        g = FONT.get(ch.upper() if ch.isalpha() else ch, BLANK)
        for row in range(7):
            for col in range(5):
                if g[row][col] == "#":
                    self.rect(x + col * scale, y + row * scale, scale, scale, c)

    def text(self, x, y, s, scale, c=INK):
        cx = x
        for ch in s:
            if ch == " ":
                cx += 6 * scale
                continue
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, c=INK):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, max_w, c=INK, leading=None):
        lh = leading if leading is not None else 9 * scale
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, c)
            y += lh
        return y

    def png(self):
        return encode_png(bytes(self.px), W, H)


# ---------------------------------------------------------------- layout
M = 28            # page margin
CW = W - 2 * M    # content width = 968


def draw_globe(p, cx, cy, r):
    """Small wireframe globe for the masthead."""
    p.disc(cx, cy, r, SKY)
    p.ring(cx, cy, r, NAVY)
    p.ring(cx, cy, r - 5, NAVY)
    for k in range(-2, 3):
        off = k * r // 3
        p.vline(cx + off, cy - r + 4, 2 * r - 8, NAVY)
    p.hline(cx - r + 3, cy, 2 * r - 6, NAVY)
    p.hline(cx - r + 8, cy - r // 2, 2 * r - 16, NAVY)
    p.hline(cx - r + 8, cy + r // 2, 2 * r - 16, NAVY)
    p.disc(cx - r // 3, cy - r // 4, 4, (58, 122, 74))
    p.disc(cx + r // 3, cy + r // 3, 5, (58, 122, 74))


def draw_lead_scene(p, x, y, w, h):
    """Naval base at night: sea, a warship, a missile blast, smoke."""
    p.rect(x, y, w, h, (16, 24, 44))                 # night sky
    for sx, sy in [(x + 20, y + 14), (x + 90, y + 30), (x + 200, y + 10),
                   (x + 280, y + 26), (x + 330, y + 12), (x + 150, y + 40)]:
        p.disc(sx, sy, 2, (240, 240, 220))
    p.rect(x, y + h - 58, w, 58, SEA)                # sea
    for wy in (y + h - 44, y + h - 26, y + h - 12):
        for wx in range(x + 8, x + w - 8, 26):
            p.hline(wx, wy, 14, (120, 170, 205))
    # pier and base buildings, left
    p.rect(x + 10, y + h - 92, 120, 34, (60, 60, 66))
    p.rect(x + 22, y + h - 116, 26, 24, (60, 60, 66))
    p.rect(x + 60, y + h - 108, 34, 16, (60, 60, 66))
    for wx in range(x + 18, x + 122, 16):
        p.rect(wx, y + h - 84, 6, 6, (240, 200, 90))
    # warship, centre
    hx, hy = x + 150, y + h - 58
    p.rect(hx, hy - 22, 150, 20, (52, 58, 64))      # hull
    p.tri(hx + 150, hy - 22, hx + 176, hy - 2, hx + 150, hy - 2, (52, 58, 64))
    p.rect(hx + 30, hy - 42, 60, 20, (70, 76, 82))  # superstructure
    p.rect(hx + 52, hy - 56, 8, 14, (70, 76, 82))   # mast
    p.rect(hx + 100, hy - 34, 26, 12, (70, 76, 82))
    for wx in range(hx + 10, hx + 140, 18):
        p.rect(wx, hy - 16, 6, 6, (240, 200, 90))
    # missile streak + blast, right
    bx, by = x + w - 78, y + 52
    p.hline(bx - 120, by + 28, 90, (255, 190, 80), 3)
    p.hline(bx - 120, by + 32, 90, (255, 120, 40), 2)
    for (dx, dy, r, c) in [(0, 0, 26, (255, 220, 90)), (0, 0, 18, (255, 150, 50)),
                           (0, 0, 10, (255, 240, 200)), (-16, 10, 12, (255, 170, 60)),
                           (14, 12, 10, (255, 170, 60)), (4, -16, 9, (255, 200, 100))]:
        p.disc(bx + dx, by + dy, r, c)
    for (sx, sy, r) in [(bx - 34, by - 22, 12), (bx + 22, by - 26, 10),
                        (bx + 34, by + 6, 11), (bx - 8, by - 34, 9)]:
        p.disc(sx, sy, r, (120, 120, 128))
    cap = "A HOUTHI MISSILE HITS A SAUDI NAVAL BASE"
    p.rect(x + 4, y + h - 21, text_width(cap, 1) + 8, 13, (16, 24, 44))
    p.text(x + 8, y + h - 18, cap, 1, (240, 240, 220))


def section_head(p, y, title, x=M, w=CW):
    p.rect(x, y, w, 26, NAVY)
    p.text(x + 8, y + 6, title, 2, (255, 255, 255))
    return y + 30


def card(p, x, y, w, h, kicker, head, body):
    p.box(x, y, w, h, INK)
    p.rect(x, y, w, 20, LIGHT)
    p.text(x + 6, y + 5, kicker, 1, RED)
    yy = p.para(x + 6, y + 26, head, 1, w - 12, INK, 11)
    p.para(x + 6, yy + 2, body, 1, w - 12, (60, 60, 60), 10)
    return y + h


def build():
    p = Page()
    # ---- masthead
    p.hline(M, 12, CW, INK, 3)
    p.text(M, 22, "THE WORLD", 5, INK)
    draw_globe(p, W - M - 42, 52, 34)
    p.text(W - M - 200, 30, "ONE DAY", 2, RED)
    p.text(W - M - 200, 52, "ONE PAGE", 2, RED)
    p.hline(M, 86, CW, INK, 2)
    p.rect(M, 92, CW, 30, RED)
    p.text_centred(W // 2, 99, "FRIDAY 4 DECEMBER 2026", 2, (255, 255, 255))
    p.hline(M, 126, CW, INK, 2)
    p.text(M, 134, "THE DAY THE WORLD TURNED: A MISSILE IN THE GULF, A FAKE CALL IN MOSCOW, MARKETS IN RETREAT",
           1, GREY)

    # ---- lead story
    y = 150
    p.text(M, y, "LEAD", 1, RED)
    p.text(M + 40, y, "HOUTHI STRIKE KILLS SYRIA'S NAVY CHIEF", 2, INK)
    y += 24
    p.text(M, y, "Four Syrian officers dead as a missile hits a Saudi naval base", 1, GREY)
    y += 16
    draw_lead_scene(p, M, y, 380, 114)
    tx = M + 396
    p.para(tx, y, "Yemen's Iran-aligned Houthis struck a naval base in Saudi Arabia on "
           "Thursday, killing Syria's navy commander, Maj Gen Mohammed al-Saud, and "
           "three other senior Syrian officers. Seven more were hurt.", 1, 968 - 396, INK, 11)
    p.para(tx, y + 46, "The attack, confirmed by officials to AP, lands as the Gulf war "
           "widens: Iran's Revolutionary Guard said on Friday that three tankers have "
           "now been hit by mines in the Strait of Hormuz, with two more fleeing the "
           "area after explosions and fires.", 1, 968 - 396, INK, 11)
    p.para(tx, y + 92, "Washington's Treasury chief called the US pressure campaign on "
           "Iran the 'greatest campaign in the history of the world'.", 1, 968 - 396, INK, 11)
    y += 122

    # ---- second row: three stories
    y = section_head(p, y, "THE WAR IN UKRAINE - AND THE TALK OF PEACE")
    colw = (CW - 24) // 3
    stories = [
        ("WASHINGTON", "WITKOFF AND KUSHNER MEET EUROPE'S ENVOYS",
         "Trump's envoys held 'productive' talks in Washington with Britain, France "
         "and Germany on guarantees for Ukraine. They meet Rubio on Friday."),
        ("BRUSSELS", "RUBIO: RUSSIA 'NOT SERIOUS' ABOUT PEACE",
         "Rubio told NATO diplomats that Moscow is not serious about ending the war, "
         "contradicting Trump's claim that Putin wants a deal."),
        ("MOSCOW", "KREMLIN READS OUT A BOGUS TRANSCRIPT",
         "Moscow read out a fake transcript of a supposed Burnham-Macron call. Paris "
         "and London denounced it; France's envoy was summoned."),
    ]
    for i, (kick, head, body) in enumerate(stories):
        x = M + i * (colw + 12)
        p.text(x, y + 2, kick, 1, RED)
        p.para(x, y + 18, head, 1, colw, INK, 11)
        p.para(x, y + 44, body, 1, colw, (60, 60, 60), 10)
        if i < 2:
            p.vline(x + colw + 6, y, 84, GREY)
    y += 92

    # ---- around the world: 12 cards
    y = section_head(p, y, "AROUND THE WORLD")
    cards = [
        ("RUSSIA", "FIRE AT SAROV NUCLEAR CENTRE KILLS FIVE",
         "Five staff died in a fire at the centre. Radiation levels are normal."),
        ("INDONESIA", "PAPUA RIOTS KILL 64, THOUSANDS FLEE",
         "Riots linked to Papua independence killed 64 and displaced thousands."),
        ("INDIA", "RESERVE BANK HIKES RATE TO 6 PERCENT",
         "The RBI raised its repo rate by 50 basis points to 6.00%."),
        ("INDIA", "LOK SABHA TO GROW FROM 550 TO 850 SEATS",
         "The upper house passed the expansion bill. It now goes to the states."),
        ("EUROPE", "DENMARK JOINS FRANCE'S NUCLEAR SHIELD",
         "Copenhagen signed up to France's nuclear deterrence force."),
        ("CLIMATE", "STRONGEST EL NINO SINCE 1950 TO LAST INTO 2027",
         "The WMO says the record El Nino is near-certain to last to March 2027."),
        ("SUDAN", "UAE QUITS THE QUAD ON SUDAN",
         "Abu Dhabi withdrew at once, seeking an immediate ceasefire."),
        ("VENEZUELA", "GONZALEZ TO RETURN FROM EXILE IN SPAIN",
         "Opposition leader Edmundo Gonzalez announced his return to Venezuela."),
        ("ETHIOPIA", "PARLIAMENT VOTES TO BECOME PRESIDENTIAL",
         "Lawmakers approved the shift to a presidential system."),
        ("AUSTRIA", "ARMY SERVICE EXTENDED TO NINE MONTHS",
         "Service for men rises to nine months from January 2027, citing Russia."),
        ("KOREA", "EX-FIRST LADY'S FIVE-YEAR TERM UPHELD",
         "South Korea's top court upheld Kim Keon Hee's five-year bribery term."),
        ("MEXICO", "FOUR MAYORS ARRESTED IN GRAFT SWEEP",
         "Municipal presidents were held in a nationwide corruption crackdown."),
    ]
    cw = (CW - 36) // 4
    ch = 72
    for i, (kick, head, body) in enumerate(cards):
        x = M + (i % 4) * (cw + 12)
        yy = y + (i // 4) * (ch + 6)
        card(p, x, yy, cw, ch, kick, head, body)
    y += 3 * (ch + 6) - 6

    # ---- by the numbers
    y = section_head(p, y + 8, "BY THE NUMBERS")
    nums = [("4", "SYRIAN OFFICERS KILLED IN THE HOUTHI STRIKE"),
            ("3", "TANKERS HIT BY MINES IN THE STRAIT OF HORMUZ"),
            ("64", "KILLED IN INDONESIA'S PAPUA RIOTS"),
            ("91", "UN NATIONS BACK RETURN OF DEPORTED CHILDREN"),
            ("260", "DEMOCRAT SEATS IN THE US HOUSE AFTER MINNESOTA"),
            ("50,700", "BITCOIN IN DOLLARS, DOWN 6.5% ON THE DAY")]
    nw = (CW - 50) // 6
    for i, (n, label) in enumerate(nums):
        x = M + i * (nw + 10)
        p.text_centred(x + nw // 2, y + 2, n, 3, RED)
        p.para(x, y + 30, label, 1, nw, INK, 9)
    y += 58

    # ---- the day in brief
    y = section_head(p, y, "THE DAY IN BRIEF")
    briefs = [
        "UN: 91 nations back return of deported Ukrainian children; Russia says no.",
        "EU proposes 90 billion euros for Ukraine from frozen Russian assets.",
        "Germany is the first European nation to deploy the Arrow missile shield.",
        "Ukraine approves its 2026 budget, with nearly a third of GDP for defence.",
        "Russia claims Chervone village; Kyiv says it hit two Russian oil depots.",
        "Three Britons charged over the Sheffield Forgemasters steel plant break-in.",
        "A second US judge blocks Trump's proposed Memorial Arch in Washington.",
        "Trump says he does not think Putin will attend G20 talks in Florida.",
        "Trump backs Nvidia chief Jensen Huang over classified nuclear information.",
        "Netanyahu offers unity-government compromises to Eisenkot, his rival.",
        "Lahore's air quality index hits 520, the world's most polluted major city.",
        "TikTok removes migration posts after Senegal flagged deadly boat crossings.",
        "Shiveluch volcano erupts in Kamchatka, throwing ash 10 km into the sky.",
        "Serbia arrests two Russians accused of running a crypto laundering ring.",
    ]
    bw = (CW - 20) // 2
    for i, b in enumerate(briefs):
        x = M + (i % 2) * (bw + 20)
        yy = y + (i // 2) * 12
        p.text(x, yy, "-", 1, RED)
        p.para(x + 10, yy, b, 1, bw - 10, INK, 10)
    y += 7 * 12 + 4

    # ---- sport and markets
    y = section_head(p, y, "SPORT  -  AND THE MARKETS")
    sport = [
        "SPURS 1-1 FULHAM: Bergvall's first goal of the season cancels out Muniz's opener.",
        "YAMAL OUT UNTIL NEW YEAR: hamstring injury rules the 19-year-old out of Man City.",
        "DORTMUND 5-2 FRANKFURT and LEIPZIG 5-4 LEVERKUSEN in a wild German Cup night.",
        "CELTA LOSE TO AROSA: fourth-division Arosa knock Celta out of the Copa del Rey.",
        "JUVENTUS 2-1 SASSUOLO in the Coppa Italia last 16; AL HILAL 3-0 AL DIRIYAH.",
    ]
    for i, s in enumerate(sport):
        p.text(M, y + i * 12, "-", 1, RED)
        p.para(M + 10, y + i * 12, s, 1, 640, INK, 10)
    mx = M + 668
    p.box(mx, y - 4, CW - 668, 62, INK)
    p.text(mx + 8, y + 2, "MARKETS, 4 DEC", 1, RED)
    p.para(mx + 8, y + 16, "Nasdaq 100 -2.7%, S&P 500 -1.4% on weak US payrolls and AI jitters. "
           "Bitcoin -4.7%, its lowest since 2024. Brent below $91. Gold $3,721.", 1,
           CW - 668 - 16, INK, 10)
    y += 64

    # ---- footer
    p.hline(M, y, CW, INK, 2)
    p.text(M, y + 8, "SOURCES: REUTERS, AP, BLOOMBERG, BBC, JUST SECURITY, THE HINDU, WION - 4 DEC 2026 - DRAWN IN CODE, NO PHOTOS",
           1, GREY)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build().png()
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote", len(data), "bytes")


if __name__ == "__main__":
    main()
