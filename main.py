#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

A pure-stdlib program that draws a single newspaper-style page (1024x1024)
summing up the world news of Sunday 6 December 2026, and writes it as a PNG
to /output/entry.png (or ./entry.png when /output does not exist).

Everything is drawn from scratch: own PNG encoder (zlib + struct), own
5x7 bitmap font rendered at integer scales, own vector illustration scenes.
No network, no randomness, no timestamps: running the program twice yields
byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # warm newsprint
PAPER2 = (255, 253, 246)  # lighter card paper
INK = (24, 24, 24)
GREY = (96, 92, 84)
RED = (163, 22, 33)
DARKRED = (120, 16, 24)
BLUE = (28, 62, 108)
TEAL = (14, 92, 88)
GOLD = (176, 128, 28)
SKY = (168, 205, 226)
SKY2 = (122, 170, 205)
SAND = (226, 205, 160)
GREEN = (46, 110, 58)
ORANGE = (214, 110, 24)
FLAME = (232, 84, 24)
SMOKE = (120, 118, 112)
RULE = (180, 172, 156)

# ------------------------------------------------------------- bitmap font
# 5x7 pixel font. Each glyph is 7 rows of 5 characters, '1' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    '\u00b0': ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}
# Fallbacks for typographic characters that may appear in copy.
FONT['\u2019'] = FONT["'"]
FONT['\u2018'] = FONT["'"]
FONT['\u201c'] = FONT['"']
FONT['\u201d'] = FONT['"']
FONT['\u2013'] = FONT['-']
FONT['\u2014'] = FONT['-']

GLYPH_W, GLYPH_H = 5, 7


# ------------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with small vector drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with square thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = t // 2
        while True:
            self.rect(x0 - half, y0 - half, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            span = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - span, yy, span * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for a in range(0, 360):
            import math
            rad = math.radians(a)
            self.rect(int(cx + r * math.cos(rad)) - t // 2,
                      int(cy + r * math.sin(rad)) - t // 2, t, t, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle via horizontal scanlines."""
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def edge_x(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa, xb = edge_x(y, (ax, ay), (bx, by)), edge_x(y, (ax, ay), (cx, cy))
            else:
                xa, xb = edge_x(y, (bx, by), (cx, cy)), edge_x(y, (ax, ay), (cx, cy))
            if xa > xb:
                xa, xb = xb, xa
            self.rect(int(xa), y, int(xb) - int(xa) + 1, 1, color)

    def poly(self, pts, color):
        """Filled convex polygon (fan from centroid)."""
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            self.triangle(int(cx), int(cy), a[0], a[1], b[0], b[1], color)


# --------------------------------------------------------------------- text
def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, scale, color, bold=False):
    """Draw text at integer scale; returns the x just past the last glyph."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT[' ']
        for row in range(GLYPH_H):
            bits = glyph[row]
            for col in range(GLYPH_W):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        cv.rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, text, scale, color, bold=False):
    x = cx - text_width(text, scale) // 2
    draw_text(cv, x, y, text, scale, color, bold)
    return x


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(cv, x, y, text, scale, color, max_width, line_gap=4):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    lines = wrap_text(text, scale, max_width)
    lh = 7 * scale + line_gap
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * lh, line, scale, color)
    return y + len(lines) * lh


# ------------------------------------------------------------ illustrations
# Every scene is drawn with the primitives above, inside its own box.
def ill_vote(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 26, y + 24, 16, (240, 200, 80))
    cv.rect(x, y + h - 26, w, 26, SAND)
    # Gambia flag on a pole
    cv.vline(x + 22, y + 14, h - 40, INK, 3)
    cv.rect(x + 25, y + 16, 46, 9, RED)
    cv.rect(x + 25, y + 25, 46, 9, BLUE)
    cv.rect(x + 25, y + 34, 46, 9, GREEN)
    # ballot box
    bx, by = x + w // 2 - 52, y + h - 96
    cv.rect(bx, by, 104, 70, BLUE)
    cv.rect(bx, by, 104, 10, (20, 44, 78))
    cv.rect(bx + 32, by + 2, 40, 6, INK)
    draw_text(cv, bx + 14, by + 26, "VOTE", 3, PAPER2, bold=True)
    # ballot paper sliding into the slot
    cv.rect(bx + 40, by - 26, 24, 30, PAPER2)
    cv.frame(bx + 40, by - 26, 24, 30, INK, 1)
    cv.line(bx + 46, by - 16, bx + 58, by - 16, RED, 2)
    # voter with a raised arm, queuing to vote
    vx = x + w - 84
    cv.circle(vx + 10, y + h - 96, 10, (232, 180, 140))
    cv.rect(vx, y + h - 84, 20, 58, GREEN)
    cv.rect(vx + 20, y + h - 108, 8, 34, (232, 180, 140))
    cv.circle(vx + 24, y + h - 110, 6, (232, 180, 140))


def ill_fire(cv, x, y, w, h):
    cv.rect(x, y, w, h, (44, 40, 36))
    # tunnel arch
    cv.rect(x + 6, y + 4, w - 12, h - 4, (84, 78, 70))
    cv.rect(x + 14, y + 10, w - 28, h - 10, (30, 28, 26))
    # road
    cv.rect(x + 14, y + h - 10, w - 28, 10, (58, 56, 52))
    cv.hline(x + 14, y + h - 5, w - 28, (220, 200, 90), 2)
    # truck silhouette
    tw = min(100, w // 3)
    th = 18
    tx, ty = x + w // 2 - tw // 2, y + h - 10 - th - 3
    cv.rect(tx, ty, tw, th, (150, 40, 30))
    cv.rect(tx + tw, ty + 6, 20, th - 6, (170, 60, 40))
    cv.circle(tx + 14, ty + th, 5, INK)
    cv.circle(tx + tw - 8, ty + th, 5, INK)
    cv.circle(tx + tw + 12, ty + th, 5, INK)
    # flames above the truck
    for k, fh in enumerate((16, 24, 19, 14)):
        fx = tx + 4 + k * (tw // 4)
        cv.triangle(fx, ty, fx + 7, ty - fh, fx + 14, ty, FLAME)
        cv.triangle(fx + 4, ty, fx + 7, ty - fh + 8, fx + 10, ty, (250, 190, 60))
    # smoke
    cv.circle(x + w // 2 - 26, y + 8, 7, SMOKE)
    cv.circle(x + w // 2 + 4, y + 5, 9, SMOKE)
    cv.circle(x + w // 2 + 30, y + 9, 6, SMOKE)


def ill_summit(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 224, 232))
    cv.rect(x, y + h - 12, w, 12, (120, 96, 70))
    # two flags
    cv.vline(x + 16, y + 6, h - 26, INK, 2)
    cv.vline(x + w - 18, y + 6, h - 26, INK, 2)
    cv.rect(x + 18, y + 8, 30, 16, (178, 34, 52))
    cv.rect(x + 18, y + 8, 30, 3, PAPER2)
    cv.rect(x + 18, y + 14, 30, 3, PAPER2)
    cv.rect(x + 18, y + 20, 30, 3, PAPER2)
    cv.rect(x + w - 48, y + 8, 30, 5, PAPER2)
    cv.rect(x + w - 48, y + 13, 30, 6, BLUE)
    cv.rect(x + w - 48, y + 19, 30, 5, RED)
    # podium
    pw, ph = 70, 26
    px, py = x + w // 2 - pw // 2, y + h - 12 - ph
    cv.rect(px, py, pw, ph, (90, 62, 44))
    cv.rect(px, py, pw, 5, (120, 88, 60))
    cv.line(px + 22, py, px + 14, py - 10, INK, 2)
    cv.line(px + 48, py, px + 56, py - 10, INK, 2)
    cv.circle(px + 14, py - 11, 3, INK)
    cv.circle(px + 56, py - 11, 3, INK)
    draw_text(cv, px + pw // 2 - 18, py + 9, "G20", 2, PAPER2, bold=True)


def ill_missile(cv, x, y, w, h):
    cv.rect(x, y, w, h, (18, 28, 52))
    # stars
    for sx, sy in ((10, 8), (44, 16), (86, 6), (130, 18), (170, 8), (210, 14)):
        cv.rect(x + sx, y + sy, 3, 3, PAPER2)
    # missile with flame trail
    mx, my = x + 26, y + h - 14
    cv.line(mx, my, mx + 96, my - 26, PAPER2, 3)
    cv.triangle(mx + 96, my - 26, mx + 110, my - 20, mx + 100, my - 12, PAPER2)
    cv.triangle(mx - 6, my + 4, mx - 18, my + 1, mx - 6, my - 6, ORANGE)
    cv.triangle(mx - 3, my + 2, mx - 12, my, mx - 3, my - 3, FLAME)
    # interceptor burst
    bx, by = x + w - 34, y + 18
    for dx, dy in ((0, -12), (9, -9), (12, 0), (9, 9), (0, 12),
                   (-9, 9), (-12, 0), (-9, -9)):
        cv.line(bx, by, bx + dx, by + dy, (250, 200, 80), 2)
    cv.circle(bx, by, 5, (250, 200, 80))
    # city skyline below
    for bx0, bh in ((0, 12), (30, 18), (64, 14), (100, 20), (138, 15), (176, 18)):
        cv.rect(x + bx0, y + h - bh, 26, bh, (40, 52, 80))


def ill_ai(cv, x, y, w, h):
    cv.rect(x, y, w, h, (228, 232, 238))
    # circuit traces
    cv.line(x + 6, y + 8, x + 44, y + 8, TEAL, 2)
    cv.line(x + 6, y + h - 8, x + 44, y + h - 8, TEAL, 2)
    cv.line(x + w - 6, y + 8, x + w - 44, y + 8, TEAL, 2)
    cv.line(x + w - 6, y + h - 8, x + w - 44, y + h - 8, TEAL, 2)
    for cx0, cy0 in ((x + 6, y + 8), (x + 6, y + h - 8),
                     (x + w - 6, y + 8), (x + w - 6, y + h - 8)):
        cv.circle(cx0, cy0, 4, TEAL)
    # robot head
    hw, hh = 62, 30
    hx, hy = x + w // 2 - hw // 2, y + 6
    cv.rect(hx, hy, hw, hh, (52, 78, 110))
    cv.frame(hx, hy, hw, hh, INK, 2)
    cv.rect(hx + 10, hy + 10, 12, 8, (140, 220, 200))
    cv.rect(hx + 40, hy + 10, 12, 8, (140, 220, 200))
    cv.rect(hx + 14, hy + 24, 34, 4, PAPER2)
    cv.vline(x + w // 2, hy - 5, 5, INK, 2)
    cv.circle(x + w // 2, hy - 7, 3, RED)
    # warning triangle
    tx, ty = x + w - 34, y + h - 24
    cv.triangle(tx, ty + 20, tx + 11, ty, tx + 22, ty + 20, GOLD)
    draw_text(cv, tx + 8, ty + 8, "!", 1, INK, bold=True)


def ill_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 24, y + 12, 10, (240, 200, 80))
    # mountains
    cv.triangle(x, y + h - 12, x + 60, y + 8, x + 130, y + h - 12, (150, 130, 100))
    cv.triangle(x + 96, y + h - 12, x + 168, y + 4, x + 244, y + h - 12, (120, 102, 78))
    cv.triangle(x + 158, y + 14, x + 168, y + 4, x + 178, y + 14, PAPER2)
    cv.rect(x, y + h - 12, w, 12, SAND)
    # mine entrance
    ew, eh = 62, 24
    mx, my = x + w // 2 - ew // 2, y + h - 12 - eh
    cv.rect(mx, my, ew, eh, (70, 56, 44))
    cv.rect(mx + 8, my + 8, ew - 16, eh - 8, (18, 16, 14))
    # fence
    for fx in range(x + 8, x + w - 8, 22):
        cv.vline(fx, y + h - 24, 14, INK, 2)
    cv.hline(x + 6, y + h - 22, w - 12, INK, 2)
    cv.hline(x + 6, y + h - 13, w - 12, INK, 2)
    # warning sign
    cv.rect(x + w - 34, y + 6, 26, 20, GOLD)
    cv.frame(x + w - 34, y + 6, 26, 20, INK, 1)
    draw_text(cv, x + w - 25, y + 11, "!", 1, INK, bold=True)


def ill_volcano(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 22, y + 12, 9, (240, 200, 80))
    # volcano cone
    cv.triangle(x + 6, y + h, x + w // 2, y + 4, x + w - 6, y + h,
                (110, 88, 70))
    cv.triangle(x + w // 2 - 10, y + 14, x + w // 2, y + 4,
                x + w // 2 + 10, y + 14, FLAME)
    # lava flow down the slope
    cv.line(x + w // 2, y + 12, x + w // 2 + 22, y + h - 2, FLAME, 4)
    cv.line(x + w // 2, y + 12, x + w // 2 - 14, y + h - 2, ORANGE, 3)
    # lava pool and a car being swallowed
    cv.rect(x + w - 76, y + h - 10, 70, 10, FLAME)
    cv.rect(x + w - 68, y + h - 20, 30, 10, (40, 44, 52))
    cv.rect(x + w - 62, y + h - 27, 16, 7, (70, 76, 90))
    cv.circle(x + w - 60, y + h - 10, 3, INK)
    cv.circle(x + w - 46, y + h - 10, 3, INK)
    # smoke
    cv.circle(x + w // 2 - 18, y + 6, 7, SMOKE)
    cv.circle(x + w // 2 + 8, y + 4, 8, SMOKE)


def ill_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (196, 206, 214))
    # tents
    for tx, tc in ((x + 12, (238, 232, 214)), (x + 96, (210, 200, 176)),
                   (x + 180, (238, 232, 214))):
        cv.triangle(tx, y + h - 34, tx + 34, y + h - 78, tx + 68, y + h - 34, tc)
        cv.rect(tx + 30, y + h - 46, 8, 12, INK)
    # rain
    for rx in range(x + 8, x + w - 4, 22):
        cv.line(rx, y + 10, rx - 6, y + 30, BLUE, 2)
        cv.line(rx + 4, y + 44, rx - 2, y + 64, BLUE, 2)
    # flood water
    cv.rect(x, y + h - 22, w, 22, (90, 130, 170))
    cv.hline(x + 12, y + h - 12, 60, PAPER2, 2)
    cv.hline(x + 120, y + h - 16, 80, PAPER2, 2)


def ill_nobel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 228, 204))
    # ribbon
    cv.rect(x + w // 2 - 26, y + 8, 20, 44, RED)
    cv.rect(x + w // 2 + 6, y + 8, 20, 44, BLUE)
    # medal
    cx, cy = x + w // 2, y + h // 2 + 12
    cv.circle(cx, cy, 34, GOLD)
    cv.ring(cx, cy, 34, (140, 100, 20), 3)
    cv.circle(cx, cy, 24, (216, 168, 60))
    draw_text(cv, cx - 9, cy - 12, "N", 4, (90, 60, 10), bold=True)
    # laurel sprigs
    for sgn in (-1, 1):
        for i in range(4):
            lx = cx + sgn * (44 + i * 2)
            ly = cy - 18 + i * 12
            cv.line(lx, ly, lx + sgn * 10, ly + 6, GREEN, 3)
    # dove
    cv.circle(x + 26, y + 22, 8, PAPER2)
    cv.triangle(x + 30, y + 20, x + 52, y + 12, x + 50, y + 26, PAPER2)
    cv.triangle(x + 20, y + 26, x + 34, y + 34, x + 14, y + 34, PAPER2)


def ill_chart(cv, x, y, w, h):
    """Buffett obituary: candlestick-style chart, calm and plain."""
    cv.rect(x, y, w, h, (232, 226, 210))
    cv.hline(x + 8, y + h - 14, w - 16, INK, 2)
    cv.vline(x + 8, y + 10, h - 24, INK, 2)
    bars = [(18, 26), (46, 40), (74, 34), (102, 52), (130, 46), (158, 60)]
    for bx, bh in bars:
        cv.rect(x + bx, y + h - 14 - bh, 18, bh, TEAL)
    cv.line(x + 14, y + h - 40, x + w - 16, y + h - 78, RED, 3)
    draw_text(cv, x + w - 66, y + 12, "$", 4, GOLD, bold=True)


def ill_camera(cv, x, y, w, h):
    """Caine obituary: a film camera on a tripod."""
    cv.rect(x, y, w, h, (226, 222, 212))
    cx, cy = x + w // 2, y + h // 2 - 6
    cv.rect(cx - 44, cy - 22, 88, 44, (52, 52, 56))
    cv.circle(cx + 26, cy, 16, INK)
    cv.circle(cx + 26, cy, 10, (90, 130, 170))
    cv.rect(cx - 58, cy - 8, 14, 16, (90, 90, 94))
    cv.rect(cx - 6, cy - 34, 30, 10, (70, 70, 74))
    cv.line(cx - 20, cy + 22, cx - 34, y + h - 8, INK, 3)
    cv.line(cx + 20, cy + 22, cx + 34, y + h - 8, INK, 3)
    cv.line(cx, cy + 22, cx, y + h - 8, INK, 3)
    cv.rect(x + 10, y + h - 30, 60, 20, PAPER2)
    cv.frame(x + 10, y + h - 30, 60, 20, INK, 1)
    draw_text(cv, x + 16, y + h - 24, "1933-2026", 1, INK)



# ------------------------------------------------------------------ layout
def source_line(cv, x, y, source, date="6 December 2026", scale=2):
    draw_text(cv, x, y, "Source: " + source, scale, GREY)
    w = text_width("Source: " + source, scale)
    draw_text(cv, x + w + 12, y, date, scale, RED, bold=True)


def card(cv, x, y, w, h, kicker, headline, body, source, accent, ill=None):
    cv.rect(x, y, w, h, PAPER2)
    cv.frame(x, y, w, h, RULE, 1)
    cv.rect(x, y, w, 4, accent)
    pad = 14
    cy = y + 14
    draw_text(cv, x + pad, cy, kicker, 2, accent, bold=True)
    cy += 7 * 2 + 4
    cy = draw_paragraph(cv, x + pad, cy, headline, 3, INK, w - 2 * pad, 4)
    cy += 4
    if ill is not None:
        ih = 44
        ill(cv, x + pad, cy, w - 2 * pad, ih)
        cv.frame(x + pad, cy, w - 2 * pad, ih, RULE, 1)
        cy += ih + 4
    # body, truncated to the lines that fit above the two-line credit
    avail = (y + h - 44) - cy
    max_lines = max(0, avail // 18)
    lines = wrap_text(body, 2, w - 2 * pad)
    shown = lines[:max_lines]
    if len(lines) > max_lines and shown:
        shown[-1] = shown[-1].rstrip() + " ..."
    for i, line in enumerate(shown):
        draw_text(cv, x + pad, cy + i * 18, line, 2, INK)
    draw_text(cv, x + pad, y + h - 40, source, 2, GREY)
    draw_text(cv, x + pad, y + h - 22, "6 December 2026", 2, RED, bold=True)


def mini_card(cv, x, y, w, h, kicker, headline, source, accent, date="6 December 2026"):
    """Compact strip card: kicker, headline and source line only."""
    cv.rect(x, y, w, h, PAPER2)
    cv.frame(x, y, w, h, RULE, 1)
    cv.rect(x, y, w, 4, accent)
    pad = 10
    cy = y + 10
    draw_text(cv, x + pad, cy, kicker, 2, accent, bold=True)
    cy += 7 * 2 + 4
    cy = draw_paragraph(cv, x + pad, cy, headline, 2, INK, w - 2 * pad, 3)
    credit = source + " - " + date.replace("December", "Dec")
    draw_text(cv, x + pad, y + h - 18, credit, 1, GREY, bold=True)


def build_page():
    cv = Canvas(W, H, PAPER)

    # ---------------------------------------------------------------- masthead
    cv.hline(24, 16, W - 48, INK, 3)
    draw_text_centered(cv, W // 2, 28, "THE SUNDAY GLOBE", 7, INK, bold=True)
    cv.hline(24, 84, W - 48, INK, 2)
    draw_text(cv, 28, 96, "SUNDAY, 6 DECEMBER 2026", 2, INK, bold=True)
    draw_text_centered(cv, W // 2, 96, "THE WORLD IN ONE PAGE", 2, RED, bold=True)
    draw_text(cv, W - 28 - text_width("No. 340", 2), 96, "No. 340", 2, INK)
    cv.hline(24, 118, W - 48, INK, 3)

    # ------------------------------------------------------------- lead story
    lx, ly, lw, lh = 28, 132, 968, 236
    cv.rect(lx, ly, lw, lh, PAPER2)
    cv.frame(lx, ly, lw, lh, RULE, 1)
    cv.rect(lx, ly, lw, 5, RED)
    cy = ly + 16
    draw_text(cv, lx + 16, cy, "THE GAMBIA DECIDES", 2, RED, bold=True)
    cy += 7 * 2 + 8
    cy = draw_paragraph(cv, lx + 16, cy, "GAMBIA VOTES AS BARROW SEEKS THIRD TERM",
                        4, INK, 560, 8)
    cy += 8
    cy = draw_paragraph(
        cv, lx + 16, cy,
        "Voters across The Gambia cast ballots on Saturday. President Adama "
        "Barrow seeks a third term against six challengers; 1.15 million "
        "were registered.",
        2, INK, 560, 4)
    # illustration, right of the lead text
    ix, iy, iw, ih = lx + 592, ly + 44, lw - 592 - 16, 172
    ill_vote(cv, ix, iy, iw, ih)
    cv.frame(ix, iy, iw, ih, RULE, 1)
    source_line(cv, lx + 16, ly + lh - 24, "Associated Press")

    # ------------------------------------------------------------- middle rows
    my, mh = 384, 244
    card(cv, 28, my, 304, mh, "CHINA",
         "TRUCK FIRE IN TUNNEL KILLS 26",
         "A lorry fire in a Fujian tunnel killed 26 people.",
         "CCTV", RED, ill_fire)
    card(cv, 348, my, 312, mh, "UNITED STATES",
         "TRUMP: PUTIN UNLIKELY AT G20",
         "Trump doubts Putin will attend the G20; Lavrov will lead Russia.",
         "Reuters", BLUE, ill_summit)
    card(cv, 676, my, 320, mh, "MIDDLE EAST",
         "SAUDI DESTROYS HOUTHI MISSILE",
         "Saudi Arabia destroyed a Houthi missile fired towards Riyadh.",
         "Reuters", TEAL, ill_missile)

    my2 = 644
    card(cv, 28, my2, 304, mh, "SECURITY",
         "MI6 CHIEF WARNS OF AI RISKS",
         "MI6 chief warns of AI risks; Russian war dead now top 600,000.",
         "BBC News", DARKRED, ill_ai)
    card(cv, 348, my2, 312, mh, "PAKISTAN",
         "HOSTAGES SEIZED AT REKO DIQ",
         "Hostages seized at Reko Diq mine, two of them Australian.",
         "Associated Press", GOLD, ill_mine)
    card(cv, 676, my2, 320, mh, "HAWAII",
         "LAVA SWALLOWS CAR IN HAWAII",
         "Lava kept spewing on Hawaii's Big Island after Kilauea erupted.",
         "ABC News", ORANGE, ill_volcano)

    # -------------------------------------------------------------- bottom row
    by, bh = 904, 104
    mini_card(cv, 28, by, 234, bh, "GAZA",
              "RAINS FLOOD TENT CAMPS IN GAZA",
              "BBC News", BLUE)
    mini_card(cv, 278, by, 234, bh, "NORWAY",
              "NOBEL PEACE PRIZE FOR PILLAY",
              "The Hindu", TEAL)
    mini_card(cv, 528, by, 234, bh, "OBITUARY",
              "WARREN BUFFETT DIES AT 96",
              "Berkshire Hathaway", GOLD, date="1 December 2026")
    mini_card(cv, 778, by, 218, bh, "OBITUARY",
              "SIR MICHAEL CAINE DIES AT 93",
              "Associated Press", DARKRED, date="1 December 2026")
    return cv

# ---------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_bytes = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * row_bytes
        raw += cv.px[start:start + row_bytes]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = build_page()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
