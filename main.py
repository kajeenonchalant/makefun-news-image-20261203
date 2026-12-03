#!/usr/bin/env python3
"""Sum up Thursday 3 December 2026's world news in one image.

Draws a one-page newspaper infographic of the day's biggest stories and
writes it as a PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
Pure Python 3 standard library, no network, fully deterministic: the same
bytes come out of every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 30, 58)
NAVY = (13, 27, 56)
CREAM = (250, 246, 236)
GOLD = (232, 163, 61)
RED = (176, 30, 44)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)
GREY = (96, 104, 118)
ORANGE = (214, 110, 30)
TEAL = (16, 110, 110)
GREEN = (30, 120, 70)
SKY = (24, 42, 84)
FIRE = (240, 140, 40)
YELLOW = (250, 205, 60)

# ---------------------------------------------------------------- 5x7 font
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#.##."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "*": (".....", "#.#.#", ".###.", "#.#.#", ".....", ".....", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}

# ---------------------------------------------------------------- canvas
PX = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i] = color[0]
        PX[i + 1] = color[1]
        PX[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        if 0 <= yy < H:
            base = yy * W * 3
            for xx in range(max(x, 0), min(x + w, W)):
                i = base + xx * 3
                PX[i] = color[0]
                PX[i + 1] = color[1]
                PX[i + 2] = color[2]


def frame_rect(x, y, w, h, color, t=3):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, color)


def line(x0, y0, x1, y1, color, t=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        fill_rect(x - t // 2, y - t // 2, t, t, color)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, color, bold=False):
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    fill_rect(x + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        fill_rect(x + col * scale + max(1, scale // 3), y + row * scale,
                                  scale, scale, color)
        x += 6 * scale
    return x


def draw_text_centered(cx, y, s, scale, color, bold=False):
    return draw_text(cx - text_width(s, scale) // 2, y, s, scale, color, bold)


def wrap(s, scale, max_width):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, color, max_width, line_gap=2, bold=False):
    for ln in wrap(s, scale, max_width):
        draw_text(x, y, ln, scale, color, bold)
        y += (7 + line_gap) * scale
    return y


# ---------------------------------------------------------------- icons
def burst(cx, cy, r, color):
    fill_circle(cx, cy, r // 3, color)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        line(cx, cy, cx + dx * r, cy + dy * r, color, 3)


def drone(x, y, color):
    fill_rect(x - 10, y - 3, 20, 6, color)
    for dx, dy in ((-14, -8), (14, -8), (-14, 8), (14, 8)):
        line(x, y, x + dx, y + dy, color, 2)
        fill_rect(x + dx - 3, y + dy - 3, 6, 6, color)


def lead_scene(x, y, w, h):
    """Night skyline under attack, drawn inside the lead panel."""
    fill_rect(x, y, w, h, SKY)
    # skyline silhouettes
    base = y + h
    for bx, bw, bh in ((0, 34, 70), (38, 26, 105), (68, 40, 58), (112, 30, 88),
                       (146, 44, 66), (194, 28, 96)):
        fill_rect(x + bx, base - bh, bw, bh, (8, 14, 30))
        for wy in range(base - bh + 8, base - 10, 14):
            for wx in range(x + bx + 5, x + bx + bw - 6, 11):
                if (wx * 7 + wy * 13) % 5 < 2:
                    fill_rect(wx, wy, 4, 5, YELLOW)
    burst(x + 70, y + 42, 26, FIRE)
    burst(x + 168, y + 66, 20, YELLOW)
    burst(x + 120, y + 26, 14, FIRE)
    drone(x + 52, y + 96, (200, 210, 225))
    drone(x + 196, y + 30, (200, 210, 225))


def boat_icon(x, y, color, wave):
    # hull
    for i in range(9):
        fill_rect(x + i * 2, y + 22 + i, 76 - i * 4, 3, color)
    fill_rect(x + 8, y + 18, 64, 5, color)
    fill_rect(x + 36, y + 2, 4, 18, color)          # mast
    for px in range(14, 66, 9):                      # passengers
        fill_circle(x + px, y + 13, 3, color)
    for i in range(5):                               # waves
        fill_rect(x + i * 18, y + 38 + (4 if i % 2 else 0), 12, 3, wave)


def flags_icon(x, y):
    fill_rect(x, y, 3, 46, INK)
    fill_rect(x + 44, y, 3, 46, INK)
    fill_rect(x + 3, y, 34, 22, RED)                 # China: red flag
    for dx, dy in ((6, 4), (14, 2), (16, 7), (16, 12), (13, 16)):
        fill_rect(x + 3 + dx, y + dy, 3, 3, YELLOW)
    fill_rect(x + 47, y, 34, 22, WHITE)              # Korea: striped flag
    fill_rect(x + 47, y + 3, 34, 5, RED)
    fill_rect(x + 47, y + 14, 34, 5, (40, 80, 180))
    fill_circle(x + 64, y + 11, 4, RED)


def tanker_icon(x, y, hull, flame):
    fill_rect(x + 2, y + 26, 84, 10, hull)
    fill_rect(x + 2, y + 36, 76, 4, hull)
    fill_rect(x + 62, y + 14, 14, 12, hull)          # superstructure
    for i in range(3):                               # deck tanks
        fill_rect(x + 8 + i * 17, y + 19, 13, 7, hull)
    fill_circle(x + 30, y + 8, 7, flame)             # flame drop
    fill_rect(x + 28, y + 10, 4, 8, flame)


def chip_icon(x, y, color):
    fill_rect(x + 14, y + 14, 44, 44, color)
    fill_rect(x + 26, y + 26, 20, 20, PAPER)
    for i in range(4):
        fill_rect(x + 4, y + 18 + i * 11, 10, 4, color)
        fill_rect(x + 58, y + 18 + i * 11, 10, 4, color)
        fill_rect(x + 18 + i * 11, y + 4, 4, 10, color)
        fill_rect(x + 18 + i * 11, y + 58, 4, 10, color)


def ballot_icon(x, y, color):
    fill_rect(x + 6, y + 26, 60, 34, color)
    fill_rect(x + 6, y + 26, 60, 7, INK)
    fill_rect(x + 24, y + 4, 24, 26, WHITE)
    frame_rect(x + 24, y + 4, 24, 26, color, 2)
    fill_rect(x + 29, y + 11, 14, 3, color)
    fill_rect(x + 29, y + 18, 14, 3, color)


# ---------------------------------------------------------------- layout
def panel(x, y, w, h, band_color, kicker):
    fill_rect(x, y, w, h, WHITE)
    frame_rect(x, y, w, h, INK, 3)
    fill_rect(x, y, w, 36, band_color)
    draw_text(x + 14, y + 8, kicker, 3, CREAM, bold=True)


def small_panel(x, y, w, band_color, kicker, headline, body, icon=None):
    panel(x, y, w, 196, band_color, kicker)
    tx = x + 16
    tw = w - 32
    if icon:
        icon(x + w - 92, y + 44)
        tw = w - 124
    yy = draw_wrapped(tx, y + 46, headline, 3, INK, tw, line_gap=1, bold=True)
    draw_wrapped(tx, yy + 4, body, 2, (40, 46, 60), w - 32, line_gap=1)


def main():
    fill_rect(0, 0, W, H, PAPER)

    # ---- masthead
    fill_rect(0, 0, W, 148, NAVY)
    draw_text_centered(W // 2, 14, "THE WORLD IN ONE DAY", 3, GOLD, bold=True)
    draw_text_centered(W // 2, 48, "THURSDAY, 3 DECEMBER 2026", 5, CREAM, bold=True)
    fill_rect(312, 106, 400, 3, GOLD)
    draw_text_centered(W // 2, 118, "THE DAY'S BIGGEST STORIES, ON ONE PAGE", 2, (190, 198, 220))
    fill_rect(0, 148, W, 8, RED)

    # ---- lead story: Ukraine
    panel(24, 172, 976, 280, RED, "EUROPE - WAR IN UKRAINE")
    lead_scene(40, 224, 224, 212)
    draw_wrapped(288, 224,
                 "RUSSIA'S HEAVIEST STRIKES IN WEEKS KILL AT LEAST 24 ACROSS UKRAINE",
                 4, INK, 688, bold=True)
    draw_wrapped(288, 348,
                 "MISSILES AND DRONES HIT KYIV AND KHARKIV OVERNIGHT; THE GERMAN "
                 "EMBASSY WAS DAMAGED. NATO FOREIGN MINISTERS MEET IN BRUSSELS AS "
                 "RUBIO WARNS THE WAR COULD SPILL BEYOND UKRAINE.",
                 2, (40, 46, 60), 688)

    # ---- row 2
    small_panel(24, 468, 478, ORANGE, "AFRICA - ATLANTIC DISASTER",
                "BOAT DEATH TOLL PASSES 220 OFF MAURITANIA",
                "224 OF 395 PEOPLE ABOARD A SENEGAL MIGRANT BOAT BOUND FOR SPAIN "
                "DIED WHEN IT CAPSIZED NEAR NOUADHIBOU; 171 SURVIVED.",
                icon=lambda ix, iy: boat_icon(ix, iy, INK, TEAL))
    small_panel(522, 468, 478, TEAL, "ASIA - BEIJING SUMMIT",
                "KIM JONG UN MAKES FIRST STATE VISIT TO CHINA",
                "KIM TELLS XI THAT CLOSER TIES ARE NORTH KOREA'S 'FIRST STRATEGIC "
                "TASK' AS THE TWO LEADERS PLEDGE A UNITED FRONT.",
                icon=lambda ix, iy: flags_icon(ix, iy))

    # ---- row 3
    small_panel(24, 680, 478, (150, 96, 20), "ENERGY - STRAIT OF HORMUZ",
                "TANKER HIT IN HORMUZ; OIL TOPS $95",
                "AN LNG CARRIER WAS STRUCK BY A PROJECTILE AND TRUMP SAYS THE US "
                "NO LONGER SEEKS A DEAL WITH IRAN. BRENT CRUDE SETTLED AT $95.43.",
                icon=lambda ix, iy: tanker_icon(ix, iy, INK, FIRE))
    small_panel(522, 680, 478, GREEN, "TECH - WASHINGTON",
                "NVIDIA TESTIMONY CLASH OVER CHINA CHIPS",
                "LAWMAKERS SAY NVIDIA'S TOP LAWYER CONTRADICTED CEO JENSEN HUANG "
                "ON CHIP EXPORTS TO CHINA; HUANG NOW FACES THE SENATE.",
                icon=lambda ix, iy: chip_icon(ix, iy, INK))

    # ---- Spain strip
    fill_rect(24, 892, 976, 64, WHITE)
    frame_rect(24, 892, 976, 64, INK, 3)
    fill_rect(24, 892, 10, 64, RED)
    draw_text(52, 902, "SPAIN VOTES - FEIJOO WINS THE ELECTION", 3, INK, bold=True)
    draw_text(52, 936,
              "ALBERTO NUNEZ FEIJOO IS SET TO BECOME PM; FIRST CALL GOES TO ZELENSKYY.",
              2, (40, 46, 60))

    # ---- ticker
    fill_rect(0, 972, W, 52, BLACK)
    draw_text_centered(W // 2, 980,
                       "ALSO TODAY - ESTONIA SHUTS ALL ROAD CROSSINGS WITH RUSSIA FOR 6 MONTHS",
                       2, (230, 230, 230))
    draw_text_centered(W // 2, 1000,
                       "ISRAEL TEARS DOWN SIX SETTLER OUTPOSTS - HOUTHI DEBRIS INJURES 4 IN RIYADH",
                       2, (230, 230, 230))

    # ---- write PNG
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += PX[yy * W * 3:(yy + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
