#!/usr/bin/env python3
"""news-image-20261206 v1 -- "Ember Ledger".

Renders Sunday 6 December 2026 world news as a 1024x1024 front page,
pure Python stdlib. Everything is drawn by this program itself: a 5x7
bitmap font written for this entry, flat pictograms, a dusk panorama
across the top, and a hand-written PNG encoder. Deterministic: same
bytes on every run, no network, no timestamps, no randomness.
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024
SS = 2  # supersampling: draw at 2048x2048, downsample to 1024x1024

# ---------------------------------------------------------------- palette
PAPER = (248, 242, 228)
INK = (33, 29, 24)
TEAL = (14, 58, 58)
TEAL_D = (9, 40, 40)
TEAL_L = (22, 84, 84)
EMBER = (193, 78, 29)
EMBER_D = (150, 52, 18)
GOLD = (201, 155, 47)
GOLD_L = (232, 196, 110)
SLATE = (62, 90, 107)
CARD = (253, 250, 240)
SOFT = (96, 88, 76)
RULE = (33, 29, 24)
WHITE = (255, 255, 255)
CREAM = (248, 242, 228)
SKY_TOP = (24, 62, 74)
SKY_MID = (96, 96, 92)
SKY_LOW = (214, 122, 58)
SEA = (38, 84, 104)
SEA_D = (24, 58, 76)
MOUNT = (74, 62, 52)
SMOKE = (120, 116, 108)

# ------------------------------------------------------------------- font
# 5x7 bitmap glyphs written for this entry. '#' = set, '.' = empty.
_G = {}


def _g(ch, rows):
    _G[ch] = rows


_g('A', [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"])
_g('B', ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."])
_g('C', [".####", "#....", "#....", "#....", "#....", "#....", ".####"])
_g('D', ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."])
_g('E', ["#####", "#....", "#....", "####.", "#....", "#....", "#####"])
_g('F', ["#####", "#....", "#....", "####.", "#....", "#....", "#...."])
_g('G', [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."])
_g('H', ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"])
_g('I', [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('J', ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."])
_g('K', ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"])
_g('L', ["#....", "#....", "#....", "#....", "#....", "#....", "#####"])
_g('M', ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"])
_g('N', ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"])
_g('O', [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."])
_g('P', ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."])
_g('Q', [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"])
_g('R', ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"])
_g('S', [".####", "#....", "#....", ".###.", "....#", "....#", "####."])
_g('T', ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."])
_g('U', ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."])
_g('V', ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."])
_g('W', ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"])
_g('X', ["#...#", ".#.#.", "..#..", "..#..", ".#.#.", "#...#", "#...#"])
_g('Y', ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."])
_g('Z', ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"])
_g('a', [".....", ".....", ".####", "....#", ".####", "#...#", ".###."])
_g('b', ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."])
_g('c', [".....", ".....", ".####", "#....", "#....", "#....", ".####"])
_g('d', ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"])
_g('e', [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."])
_g('f', ["..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."])
_g('g', [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"])
_g('h', ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"])
_g('i', ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."])
_g('j', ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."])
_g('k', ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."])
_g('l', [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('m', [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"])
_g('n', [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"])
_g('o', [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."])
_g('p', [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."])
_g('q', [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"])
_g('r', [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."])
_g('s', [".....", ".....", ".####", "#....", ".###.", "....#", "####."])
_g('t', [".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."])
_g('u', [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"])
_g('v', [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."])
_g('w', [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."])
_g('x', [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"])
_g('y', [".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"])
_g('z', [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"])
_g('0', [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."])
_g('1', ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('2', [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"])
_g('3', ["####.", "....#", "....#", ".###.", "....#", "....#", "####."])
_g('4', ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."])
_g('5', ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."])
_g('6', [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."])
_g('7', ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."])
_g('8', [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."])
_g('9', [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."])
_g('.', [".....", ".....", ".....", ".....", ".....", ".....", ".##.."])
_g(',', [".....", ".....", ".....", ".....", ".....", ".##..", ".#..."])
_g(':', [".....", ".##..", ".....", ".....", ".....", ".##..", "....."])
_g(';', [".....", ".##..", ".....", ".....", ".....", ".##..", ".#..."])
_g("'", ["..#..", "..#..", ".....", ".....", ".....", ".....", "....."])
_g('"', [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."])
_g('!', [".#...", ".#...", ".#...", ".#...", ".#...", ".....", ".#..."])
_g('?', [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."])
_g('-', [".....", ".....", ".....", "#####", ".....", ".....", "....."])
_g('/', ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."])
_g('(', ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."])
_g(')', [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."])
_g('%', ["##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"])
_g('$', ["..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."])
_g('+', [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."])
_g('=', [".....", ".....", "#####", ".....", "#####", ".....", "....."])
_g('&', [".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"])
_g('*', [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."])
_g('#', [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."])
_g('@', [".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."])
_g('_', [".....", ".....", ".....", ".....", ".....", ".....", "#####"])
_g('·', [".....", ".....", ".....", ".##..", ".....", ".....", "....."])
_g(' ', [".....", ".....", ".....", ".....", ".....", ".....", "....."])


def glyph(ch):
    return _G.get(ch, _G['?'])


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, c)

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1):
                self.set(xx, y, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(x, y, c)
                elif abs(d2 - r * r) <= r * 2:
                    self.set(x, y, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c, spacing=1):
        cx = x
        for ch in s:
            g = glyph(ch)
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '#':
                        self.rect(cx + col * scale, y + r * scale,
                                  cx + (col + 1) * scale, y + (r + 1) * scale, c)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale


def wrap(text, scale, max_w, spacing=1):
    """Greedy word wrap; returns list of lines fitting max_w canvas px."""
    words = text.split(' ')
    lines, cur = [], ''
    cw = (5 + spacing) * scale
    for w in words:
        trial = (cur + ' ' + w) if cur else w
        if len(trial) * cw <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def encode_png(rgb, w, h):
    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
            chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
            chunk(b'IEND', b''))


def downsample(src, w, h):
    out = bytearray(w * h * 3)
    sw = w * SS
    for y in range(h):
        for x in range(w):
            r = g = b = 0
            for dy in range(SS):
                for dx in range(SS):
                    i = ((y * SS + dy) * sw + (x * SS + dx)) * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            o = (y * w + x) * 3
            n = SS * SS
            out[o] = r // n
            out[o + 1] = g // n
            out[o + 2] = b // n
    return bytes(out)


def S(v):
    return v * SS


# logical-coordinate helpers (canvas is SSx the logical page)
def R(cv, x0, y0, x1, y1, c):
    cv.rect(S(x0), S(y0), S(x1), S(y1), c)


def HL(cv, x0, x1, y, c, t=1):
    cv.hline(S(x0), S(x1), S(y), c, S(t))


def VL(cv, x, y0, y1, c, t=1):
    cv.vline(S(x), S(y0), S(y1), c, S(t))


def LN(cv, x0, y0, x1, y1, c, t=1):
    cv.line(S(x0), S(y0), S(x1), S(y1), c, S(t))


def CI(cv, cx, cy, r, c, fill=True):
    cv.circle(S(cx), S(cy), S(r), c, fill)


def PL(cv, pts, c):
    cv.poly([(S(x), S(y)) for x, y in pts], c)


def TX(cv, x, y, s, scale, c, spacing=1):
    return cv.text(S(x), S(y), s, S(scale), c, spacing)


def TW(s, scale, spacing=1):
    return cv_text_w(s, scale, spacing)


def cv_text_w(s, scale, spacing=1):
    return (len(s) * (5 + spacing) * scale - spacing * scale)


def WRAP(text, scale, max_w, spacing=1):
    return wrap(text, S(scale), S(max_w), spacing)

# ------------------------------------------------------------- pictograms
def pic_forthood(cv, x, y, w, h, fg, bg):
    """Courthouse, flag and a firing line of silhouettes."""
    R(cv, x, y, x + w, y + h, bg)
    # ground
    R(cv, x, y + h - 12, x + w, y + h, (96, 84, 66))
    # courthouse left
    bx, by, bw, bh = x + 14, y + 22, 92, h - 40
    R(cv, bx, by, bx + bw, by + bh, (232, 222, 198))
    PL(cv, [(bx - 6, by), (bx + bw // 2, by - 16), (bx + bw + 6, by)], (214, 92, 48))
    for i in range(4):
        cx = bx + 12 + i * 22
        R(cv, cx, by + 10, cx + 8, by + bh - 8, (120, 100, 76))
    R(cv, bx, by + bh - 8, bx + bw, by + bh, (120, 100, 76))
    # flag pole + flag
    fx = x + w - 96
    VL(cv, fx, y + 8, y + h - 12, INK, 3)
    R(cv, fx + 3, y + 8, fx + 52, y + 26, (178, 52, 40))
    R(cv, fx + 3, y + 8, fx + 52, y + 14, (232, 222, 198))
    R(cv, fx + 3, y + 20, fx + 52, y + 26, (232, 222, 198))
    R(cv, fx + 3, y + 8, fx + 18, y + 20, (52, 74, 120))
    # firing line: five figures, rifles level
    for i in range(5):
        px = x + w - 176 + i * 34
        py = y + h - 34
        CI(cv, px + 6, py - 6, 5, INK)
        R(cv, px, py, px + 12, py + 22, INK)
        LN(cv, px + 10, py + 6, px + 34, py + 2, INK, 3)


def pic_tunnel(cv, x, y, w, h, fg, bg):
    """Tunnel mouth, flames, road and a trapped bus."""
    R(cv, x, y, x + w, y + h, bg)
    # mountain shoulders
    PL(cv, [(x, y + h), (x + 60, y + 14), (x + 150, y + h)], (96, 88, 78))
    PL(cv, [(x + w, y + h), (x + w - 70, y + 20), (x + w - 170, y + h)], (96, 88, 78))
    # tunnel arch
    tx, tw = x + w // 2 - 78, 156
    R(cv, tx, y + 18, tx + tw, y + h, (40, 34, 30))
    PL(cv, [(tx, y + 18), (tx + tw // 2, y + 2), (tx + tw, y + 18)], (40, 34, 30))
    # flames inside the arch
    for (fx, fy, fs, fc) in [(tx + 52, y + 52, 26, GOLD), (tx + 78, y + 40, 34, EMBER),
                             (tx + 104, y + 54, 22, GOLD)]:
        PL(cv, [(fx - fs // 2, fy + fs), (fx, fy - fs), (fx + fs // 2, fy + fs)], fc)
    # smoke puffs
    for (sx, sy, sr) in [(tx + 40, y + 14, 10), (tx + 78, y + 4, 13), (tx + 116, y + 12, 9)]:
        CI(cv, sx, sy, sr, SMOKE)
    # road + bus
    R(cv, x, y + h - 16, x + w, y + h, (58, 54, 50))
    HL(cv, x + 12, x + w - 12, y + h - 8, GOLD, 3)
    bx = tx + tw + 18
    R(cv, bx, y + h - 46, bx + 96, y + h - 16, (232, 196, 110))
    R(cv, bx + 8, y + h - 42, bx + 88, y + h - 30, (52, 74, 120))
    CI(cv, bx + 20, y + h - 14, 7, INK)
    CI(cv, bx + 76, y + h - 14, 7, INK)


def pic_gulf(cv, x, y, w, h, fg, bg):
    """Sea, tanker, jet and a missile arc."""
    R(cv, x, y, x + w, y + h, bg)
    # sky band
    R(cv, x, y, x + w, y + 26, (232, 196, 110))
    CI(cv, x + w - 60, y + 30, 14, GOLD)
    # jet
    jx, jy = x + w // 2 + 60, y + 30
    PL(cv, [(jx, jy), (jx + 58, jy + 10), (jx, jy + 18)], (40, 44, 52))
    PL(cv, [(jx + 22, jy + 4), (jx + 34, jy - 12), (jx + 40, jy + 6)], (40, 44, 52))
    # missile arc + burst
    LN(cv, x + 40, y + h - 20, x + w // 2 - 30, y + 34, EMBER, 3)
    PL(cv, [(x + w // 2 - 46, y + 22), (x + w // 2 - 30, y + 34), (x + w // 2 - 14, y + 22)],
         GOLD)
    # sea
    R(cv, x, y + 52, x + w, y + h, SEA)
    for i in range(5):
        HL(cv, x + 16 + i * 34, x + 44 + i * 34, y + 62 + (i % 2) * 10, (150, 196, 214), 3)
    # tanker
    tx = x + 24
    R(cv, tx, y + h - 34, tx + 190, y + h - 12, (30, 30, 34))
    R(cv, tx + 20, y + h - 52, tx + 70, y + h - 34, EMBER)
    R(cv, tx + 80, y + h - 48, tx + 130, y + h - 34, GOLD)
    R(cv, tx + 140, y + h - 56, tx + 168, y + h - 34, (232, 222, 198))
    R(cv, tx + 150, y + h - 68, tx + 158, y + h - 56, (232, 222, 198))
    # small flame on the water
    PL(cv, [(tx + 210, y + h - 12), (tx + 222, y + h - 30), (tx + 234, y + h - 12)], EMBER)


def pic_mine(cv, x, y, w, h, fg, bg):
    """Desert mountains, mine headframe and a red hut."""
    R(cv, x, y, x + w, y + h, bg)
    PL(cv, [(x, y + h), (x + 70, y + 16), (x + 170, y + h)], (120, 96, 66))
    PL(cv, [(x + 110, y + h), (x + 210, y + 6), (x + w, y + h)], (96, 78, 54))
    # headframe
    hx = x + w - 92
    LN(cv, hx, y + h - 12, hx + 18, y + 12, INK, 4)
    LN(cv, hx + 36, y + h - 12, hx + 18, y + 12, INK, 4)
    LN(cv, hx + 2, y + h - 30, hx + 34, y + h - 30, INK, 3)
    LN(cv, hx + 6, y + h - 48, hx + 30, y + h - 48, INK, 3)
    R(cv, hx + 12, y + 12, hx + 24, y + 26, INK)
    # red hut
    R(cv, x + 26, y + h - 34, x + 66, y + h - 12, (166, 58, 34))
    PL(cv, [(x + 20, y + h - 34), (x + 46, y + h - 50), (x + 72, y + h - 34)], (120, 40, 24))


def pic_chart(cv, x, y, w, h, fg, bg):
    """Axes, rising casualty line and dots."""
    R(cv, x, y, x + w, y + h, bg)
    VL(cv, x + 18, y + 12, y + h - 18, INK, 3)
    HL(cv, x + 18, x + w - 12, y + h - 18, INK, 3)
    pts = [(x + 26, y + h - 34), (x + 66, y + h - 52), (x + 106, y + h - 46),
           (x + 146, y + h - 66), (x + 186, y + h - 84), (x + 226, y + h - 100)]
    for a, b in zip(pts, pts[1:]):
        LN(cv, a[0], a[1], b[0], b[1], EMBER, 4)
    for (px, py) in pts:
        CI(cv, px, py, 6, EMBER)
    TX(cv, x + w - 92, y + 10, "600k+", 2, EMBER)


def pic_chip(cv, x, y, w, h, fg, bg):
    """A chip with pins and a golden shovel."""
    R(cv, x, y, x + w, y + h, bg)
    cx, cy = x + 62, y + h // 2 + 4
    for i in range(5):
        HL(cv, cx - 26, cx - 14, cy - 24 + i * 12, GOLD, 3)
        HL(cv, cx + 40, cx + 52, cy - 24 + i * 12, GOLD, 3)
    R(cv, cx - 14, cy - 30, cx + 40, cy + 30, TEAL)
    R(cv, cx - 4, cy - 20, cx + 30, cy + 20, TEAL_L)
    TX(cv, cx - 2, cy - 8, "TSMC", 2, WHITE)
    # golden shovel
    sx = x + w - 66
    LN(cv, sx, y + h - 16, sx + 34, y + 22, GOLD, 5)
    PL(cv, [(sx + 30, y + 10), (sx + 52, y + 18), (sx + 40, y + 38), (sx + 26, y + 28)], GOLD)


def pic_virus(cv, x, y, w, h, fg, bg):
    """A virus orb with spikes."""
    R(cv, x, y, x + w, y + h, bg)
    cx, cy = x + w // 2, y + h // 2
    for k in range(10):
        import math
        a = k * 36.283
        x1 = cx + int(30 * math.cos(math.radians(a)))
        y1 = cy + int(30 * math.sin(math.radians(a)))
        x2 = cx + int(44 * math.cos(math.radians(a)))
        y2 = cy + int(44 * math.sin(math.radians(a)))
        LN(cv, x1, y1, x2, y2, EMBER, 4)
        CI(cv, x2, y2, 5, EMBER)
    CI(cv, cx, cy, 30, EMBER)
    CI(cv, cx - 10, cy - 8, 7, GOLD)
    CI(cv, cx + 12, cy + 6, 5, GOLD)


def draw_hero(cv, x, y, w, h):
    """Dusk panorama: tunnel smoke left, gulf sea centre, mine hills right."""
    # sky gradient in horizontal bands
    bands = [(SKY_TOP, 0.0), (SKY_MID, 0.45), (SKY_LOW, 0.8)]
    for yy in range(h):
        t = yy / max(1, h - 1)
        if t < 0.45:
            a, b, f = SKY_TOP, SKY_MID, t / 0.45
        else:
            a, b, f = SKY_MID, SKY_LOW, (t - 0.45) / 0.55
        c = tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))
        R(cv, x, y + yy, x + w, y + yy + 1, c)
    # sun, clear of the tanker
    CI(cv, x + w // 2 - 150, y + 44, 22, GOLD_L)
    CI(cv, x + w // 2 - 150, y + 44, 16, GOLD)
    # left: tunnel mouth + smoke
    tx = x + 30
    R(cv, tx, y + h - 34, tx + 120, y + h, (28, 24, 22))
    PL(cv, [(tx, y + h - 34), (tx + 60, y + h - 56), (tx + 120, y + h - 34)], (28, 24, 22))
    for (sx, sy, sr) in [(tx + 46, y + 38, 6), (tx + 62, y + 30, 8), (tx + 80, y + 38, 5)]:
        CI(cv, sx, sy, sr, SMOKE)
    # centre: sea + tanker
    R(cv, x + w // 2 - 170, y + h - 26, x + w // 2 + 170, y + h, SEA_D)
    HL(cv, x + w // 2 - 160, x + w // 2 + 160, y + h - 20, (150, 196, 214), 2)
    HL(cv, x + w // 2 - 140, x + w // 2 + 140, y + h - 10, (150, 196, 214), 2)
    R(cv, x + w // 2 - 110, y + h - 44, x + w // 2 + 40, y + h - 26, (52, 64, 76))
    R(cv, x + w // 2 - 80, y + h - 58, x + w // 2 - 40, y + h - 44, (200, 200, 190))
    R(cv, x + w // 2 + 50, y + h - 54, x + w // 2 + 90, y + h - 26, (52, 64, 76))
    # right: mine hills + headframe
    PL(cv, [(x + w - 210, y + h), (x + w - 120, y + h - 52), (x + w - 30, y + h)], MOUNT)
    PL(cv, [(x + w - 130, y + h), (x + w - 60, y + h - 34), (x + w, y + h)], (58, 48, 40))
    hx = x + w - 70
    LN(cv, hx, y + h, hx + 12, y + h - 44, INK, 3)
    LN(cv, hx + 24, y + h, hx + 12, y + h - 44, INK, 3)
    # scene labels, white on dark strip
    R(cv, x, y + h - 18, x + w, y + h, (0, 0, 0))
    TX(cv, x + 14, y + h - 15, "FUJIAN", 1, WHITE)
    TX(cv, x + w // 2 - 34, y + h - 15, "THE GULF", 1, WHITE)
    TX(cv, x + w - 96, y + h - 15, "REKO DIQ", 1, WHITE)

# ------------------------------------------------------------------ layout
M = 24
CW = W - 2 * M  # 976


def card(cv, x0, y0, x1, y1, art=None, art_h=0):
    R(cv, x0, y0, x1, y1, CARD)
    HL(cv, x0, x1, y0, INK, 2)
    HL(cv, x0, x1, y1 - 1, INK, 1)
    VL(cv, x0, y0, y1, INK, 1)
    VL(cv, x1 - 1, y0, y1, INK, 1)
    if art is not None:
        art(cv, x0 + 1, y0 + 1, x1 - x0 - 2, art_h, INK, (238, 230, 210))
        return y0 + art_h + 1
    return y0


def kicker_head_body(cv, x, y, w, kicker, head, body, src, head_scale=3, body_scale=2,
                     max_body=3):
    TX(cv, x, y, kicker, 2, EMBER)
    y += 20
    lines = WRAP(head, head_scale, w)
    for ln in lines:
        TX(cv, x, y, ln, head_scale, INK)
        y += 7 * head_scale + 3
    y += 2
    for ln in WRAP(body, body_scale, w)[:max_body]:
        TX(cv, x, y, ln, body_scale, SOFT)
        y += 7 * body_scale + 2
    y += 3
    TX(cv, x, y, src, 1, SLATE)
    return y


def render():
    cv = Canvas(W * SS, H * SS, PAPER)
    # ---------------------------------------------------------- masthead
    R(cv, 0, 0, W, 62, TEAL)
    R(cv, 0, 62, W, 66, GOLD)
    TX(cv, M, 12, "THE WORLD ON SUNDAY", 5, CREAM)
    date_txt = "SUNDAY 6 DECEMBER 2026"
    dw = TW(date_txt, 2) + 24
    R(cv, W - M - dw, 14, W - M, 48, EMBER)
    TX(cv, W - M - dw + 12, 22, date_txt, 2, WHITE)
    TX(cv, M, 50, "All the world's news on one page", 1, GOLD_L)
    # -------------------------------------------------------------- hero
    draw_hero(cv, M, 70, CW, 96)
    # ------------------------------------------------------ numbers strip
    ny = 172
    nums = [
        ("26", "dead in Fujian tunnel fire"),
        ("600,000+", "Russian troops killed, MI6"),
        ("8", "killed at the Reko Diq mine"),
        ("12,550", "Ebola cases in DR Congo"),
        ("$100bn", "more for US chips, TSMC says"),
    ]
    cell = CW // 5
    for i, (n, lab) in enumerate(nums):
        x0 = M + i * cell
        if i:
            VL(cv, x0, ny + 4, ny + 40, (200, 190, 170), 1)
        nw = TW(n, 4)
        TX(cv, x0 + (cell - nw) // 2, ny, n, 4, EMBER)
        for j, ln in enumerate(WRAP(lab, 1, cell - 16)):
            lw = TW(ln, 1)
            TX(cv, x0 + (cell - lw) // 2, ny + 30 + j * 9, ln, 1, SOFT)
    HL(cv, M, M + CW, ny + 44, INK, 2)
    # -------------------------------------------------------- lead row
    fy = 220
    fh = 186
    half = (CW - 8) // 2
    # feature 1: Fort Hood
    x0 = M
    ty = card(cv, x0, fy, x0 + half, fy + fh, pic_forthood, 52)
    kicker_head_body(cv, x0 + 12, ty + 6, half - 24,
                     "AMERICAS · TEXAS",
                     "Fort Hood gunman executed by firing squad",
                     "Hasan died Saturday 1:17 p.m. CT - the first US military execution in 65 years. He killed 13 there in 2009.",
                     "REUTERS · AP")
    # feature 2: Fujian tunnel
    x0 = M + half + 8
    ty = card(cv, x0, fy, x0 + half, fy + fh, pic_tunnel, 52)
    kicker_head_body(cv, x0 + 12, ty + 6, half - 24,
                     "ASIA · CHINA",
                     "Tunnel fire kills 26 in Fujian",
                     "A truck tyre fire trapped a bus in the Jikeng tunnel; 26 dead, 10 hurt, five detained.",
                     "XINHUA · CCTV")
    # ---------------------------------------------------------- gulf wide
    gy = 410
    gh = 124
    ty = card(cv, M, gy, M + CW, gy + gh)
    # art on the left, text on the right
    pic_gulf(cv, M + 1, gy + 1, 300, gh - 2, INK, (238, 230, 210))
    VL(cv, M + 301, gy + 8, gy + gh - 8, (200, 190, 170), 1)
    kicker_head_body(cv, M + 318, gy + 10, CW - 318 - 12,
                     "MIDDLE EAST · THE GULF",
                     "F-16 down, tanker hit, Riyadh hit",
                     "Pilot rescued off Oman; tanker struck off Fujairah; Saudi defences downed a Houthi missile and drone aimed at Riyadh, the third night of attacks.",
                     "CENTCOM · UKMTO · REUTERS")
    # ------------------------------------------------------------ 2x2 grid
    grid = [
        (pic_mine, "ASIA · PAKISTAN", "Mine attack kills 8, incl. Australian",
         "Baloch separatists stormed Barrick's Reko Diq camp; two South Africans also dead; all seven gunmen killed; operations suspended.",
         "REUTERS · AP"),
        (pic_chart, "EUROPE · UKRAINE", "MI6: 600,000 Russian troops killed",
         "Metreweli told the Doha Forum: 1.6m casualties, 50,000 a month; Russia took 0.3% of Ukraine this year.",
         "AP · CNN"),
        (pic_chip, "AMERICAS · ARIZONA", "Trump breaks ground on TSMC fab No. 5",
         "Phoenix ceremony: $100bn more for US chips; 40,000 construction jobs, 18,000 direct jobs.",
         "REUTERS · TSMC"),
        (pic_virus, "AFRICA · DR CONGO", "Ebola deaths pass 6,200",
         "WHO: 12,550 Bundibugyo cases, 6,209 deaths across eight provinces; no approved vaccine or treatment.",
         "WHO"),
    ]
    gy2 = 538
    gh2 = 128
    for i, (pic, kick, head, body, src) in enumerate(grid):
        gx = M + (i % 2) * (half + 8)
        gyy = gy2 + (i // 2) * (gh2 + 8)
        ty = card(cv, gx, gyy, gx + half, gyy + gh2, pic, 48)
        kicker_head_body(cv, gx + 12, ty + 5, half - 24, kick, head, body, src,
                         head_scale=2, body_scale=1, max_body=2)
    # ------------------------------------------------------ also on sunday
    ay = 806
    TX(cv, M, ay, "ALSO ON SUNDAY", 3, INK)
    HL(cv, M, M + CW, ay + 26, EMBER, 3)
    also = [
        ("WALTZ TO PODIUM", "Trump names Mike Waltz press secretary from 1 January"),
        ("BOLTON JAILED", "6 months + $2.25m fine over classified notes"),
        ("GAMBIA VOTES", "Barrow seeks a 3rd term; results due Sunday night"),
        ("HAVANA LEAFLETS", "Plane drops free-election leaflets over Cuba"),
        ("GREECE HACKED", "Tax portal offline after a cyberattack"),
        ("GAZA STORM", "Floods swamp 20,000+ tents"),
        ("SATELLITE SHOT", "China tried to hit a missile from orbit in October"),
        ("NVIDIA DELAYS 10-Q", "Discloses material weaknesses in controls"),
    ]
    col_w = (CW - 24) // 2
    for i, (t, d) in enumerate(also):
        cx = M + (i % 2) * (col_w + 24)
        cy = ay + 36 + (i // 2) * 30
        TX(cv, cx, cy, t, 2, EMBER)
        TX(cv, cx, cy + 15, d, 1, INK)
    # ------------------------------------------------------------- footer
    HL(cv, M, M + CW, 970, INK, 2)
    TX(cv, M, 980,
       "Sources: Reuters - AP - AFP - CNN - CCTV - WHO - CENTCOM - UKMTO - TSMC.",
       1, SOFT)
    TX(cv, M, 994,
       "Stories reported by Sunday morning, 6 December 2026. One day, one page.",
       1, SOFT)
    return downsample(cv.px, W, H)


def main():
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    data = encode_png(render(), W, H)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))


if __name__ == "__main__":
    sys.exit(main())
