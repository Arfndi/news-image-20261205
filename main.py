#!/usr/bin/env python3
"""The World in One Day - Saturday 5 December 2026.

Deterministic stdlib-only program: draws one 1024x1024 PNG summing up
the world news of 5 December 2026 and writes it to /output/entry.png
(or $ENTRY_OUTPUT when set, for local verification runs).
"""
import os
import struct
import zlib

W = H = 1024

PAPER = (247, 243, 234)
CARD = (255, 253, 248)
INK = (20, 33, 61)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
AMBER = (233, 161, 59)
SLATE = (84, 96, 120)
WHITE = (255, 255, 255)

FONT = {
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': ('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
    'D': ('11100', '10010', '10001', '10001', '10001', '10010', '11100'),
    'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': ('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': ('01110', '10001', '10000', '10111', '10001', '10001', '01111'),
    'H': ('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': ('01110', '00100', '00100', '00100', '00100', '00100', '01110'),
    'J': ('00111', '00010', '00010', '00010', '00010', '10010', '01100'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': ('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': ('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': ('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': ('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': ('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': ('10001', '10001', '10001', '10101', '10101', '10101', '01010'),
    'X': ('10001', '01010', '00100', '00100', '00100', '01010', '10001'),
    'Y': ('10001', '01010', '00100', '00100', '00100', '00100', '00100'),
    'Z': ('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': ('11111', '00010', '00100', '00010', '00001', '10001', '01110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('00110', '01000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00010', '01100'),
    ' ': ('00000',) * 7,
    '.': ('00000', '00000', '00000', '00000', '00000', '01100', '01100'),
    ',': ('00000', '00000', '00000', '00000', '01100', '00100', '01000'),
    ':': ('00000', '01100', '01100', '00000', '01100', '01100', '00000'),
    ';': ('00000', '01100', '01100', '00000', '01100', '00100', '01000'),
    "'": ('00100', '00100', '01000', '00000', '00000', '00000', '00000'),
    '-': ('00000', '00000', '00000', '01110', '00000', '00000', '00000'),
    '/': ('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    '(': ('00010', '00100', '01000', '01000', '01000', '00100', '00010'),
    ')': ('01000', '00100', '00010', '00010', '00010', '00100', '01000'),
    '!': ('00100', '00100', '00100', '00100', '00100', '00000', '00100'),
    '?': ('01110', '10001', '00001', '00110', '00100', '00000', '00100'),
    '%': ('11001', '11010', '00010', '00100', '01000', '01011', '10011'),
    '+': ('00000', '00100', '00100', '01110', '00100', '00100', '00000'),
    '&': ('01100', '10010', '10100', '01000', '10101', '10010', '01101'),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            row = (y * self.w + max(0, x0)) * 3
            n = min(self.w, x1) - max(0, x0)
            if n > 0:
                self.px[row:row + n * 3] = bytes(color) * n

    def frame(self, x0, y0, x1, y1, color, t=3):
        self.rect(x0, y0, x1, y0 + t, color)
        self.rect(x0, y1 - t, x1, y1, color)
        self.rect(x0, y0, x0 + t, y1, color)
        self.rect(x1 - t, y0, x1, y1, color)

    def circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.put(x, y, color)

    def line(self, x0, y0, x1, y1, color, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, x - t // 2 + t, y - t // 2 + t, color)

    def tri(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for y in range(miny, maxy + 1):
            for x in range(minx, maxx + 1):
                a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
                b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.put(x, y, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + gx * scale + scale, y + gy * scale + scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def centered(self, cx, y, s, scale, color):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)

    def png(self):
        raw = b''.join(b'\x00' + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))

        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def panel(cv, x, y, w, h, accent):
    cv.rect(x, y, x + w, y + h, CARD)
    cv.frame(x, y, x + w, y + h, INK, 3)
    cv.rect(x, y, x + 10, y + h, accent)


def story(cv, x, y, kicker, accent, head_lines, body_lines):
    cv.text(x + 26, y + 14, kicker, 3, accent)
    hy = y + 44
    for ln in head_lines:
        cv.text(x + 26, hy, ln, 4, INK)
        hy += 36
    by = hy + 6
    for ln in body_lines:
        cv.text(x + 26, by, ln, 3, SLATE)
        by += 27


def draw():
    cv = Canvas(W, H, PAPER)
    # Masthead
    cv.rect(0, 0, W, 150, INK)
    cv.centered(W // 2, 26, 'SATURDAY 5 DECEMBER 2026', 6, WHITE)
    cv.centered(W // 2, 82, 'THE WORLD IN ONE DAY', 4, AMBER)
    cv.rect(0, 150, W, 158, RED)

    # Lead story: Hormuz / Gulf
    panel(cv, 24, 174, 976, 196, RED)
    cv.text(50, 188, 'HORMUZ / GULF', 3, RED)
    cv.text(50, 218, 'TANKERS HIT OFF UAE;', 5, INK)
    cv.text(50, 262, 'F-16 LOSS DISPUTED', 5, INK)
    cv.text(50, 312, 'INDIAN TANKER STRUCK AT FUJAIRAH,', 3, SLATE)
    cv.text(50, 339, '33 CREW SAFE. PILOT RESCUED.', 3, SLATE)
    # tanker pictogram
    cv.rect(790, 300, 960, 322, INK)
    cv.tri(790, 322, 960, 322, 930, 340, INK)
    cv.rect(820, 276, 850, 300, SLATE)
    cv.rect(880, 282, 930, 300, SLATE)
    cv.tri(895, 238, 872, 282, 918, 282, AMBER)
    cv.tri(895, 252, 884, 282, 906, 282, RED)
    cv.line(760, 352, 980, 352, TEAL, 4)
    cv.line(790, 366, 950, 366, TEAL, 3)
    # jet pictogram
    cv.tri(760, 210, 830, 236, 760, 262, SLATE)
    cv.tri(786, 228, 812, 236, 786, 244, RED)

    # Grid stories
    cols = [24, 524]
    rows = [386, 562, 738]
    pw, ph = 476, 164
    for x in cols:
        for y in rows:
            panel(cv, x, y, pw, ph, TEAL)

    story(cv, cols[0], rows[0], 'PAKISTAN', RED,
          ['MINE SIEGE: 5 DEAD'], ['REKO DIQ: ABOUT TWO', 'DOZEN HELD; 950+ SAFE'])
    cv.tri(448, 538, 472, 508, 496, 538, AMBER)
    cv.tri(466, 538, 484, 518, 502, 538, SLATE)

    story(cv, cols[1], rows[0], 'UKRAINE', RED,
          ['STRIKES KILL 4'], ['KYIV AND KANIV HIT', 'OVERNIGHT + SATURDAY'])
    cv.rect(940, 505, 956, 538, SLATE)
    cv.rect(962, 516, 978, 538, SLATE)
    cv.line(932, 492, 962, 522, RED, 4)
    cv.circle(965, 525, 7, AMBER)

    story(cv, cols[0], rows[1], 'CHINA', RED,
          ['TUNNEL FIRE: 26'], ['FUJIAN TRUCK BLAZE;', 'TOLL REPORTED SAT.'])
    cv.rect(452, 682, 498, 714, INK)
    cv.rect(462, 690, 488, 714, PAPER)
    cv.tri(475, 694, 466, 710, 484, 710, RED)

    story(cv, cols[1], rows[1], 'GAMBIA', TEAL,
          ['GAMBIA VOTES'], ['BARROW SEEKS 3RD TERM;', 'MARBLES CAST BY 1.1M'])
    cv.rect(945, 684, 985, 714, TEAL)
    cv.circle(965, 674, 7, AMBER)
    cv.rect(961, 679, 969, 685, INK)

    story(cv, cols[0], rows[2], 'GAZA', TEAL,
          ['FLOODS HIT CAMPS'], ['12 TENT CAMPS FLOODED', 'OVERNIGHT; ILLNESS UP'])
    cv.tri(452, 876, 475, 850, 498, 876, SLATE)
    cv.line(446, 884, 504, 884, TEAL, 3)

    story(cv, cols[1], rows[2], 'TUNISIA', RED,
          ['23 MIGRANTS DIE'], ['BOAT SINKS OFF COAST;', '4 CHILDREN; 15 SAVED'])
    cv.tri(940, 868, 990, 868, 980, 884, INK)
    cv.rect(962, 850, 970, 868, SLATE)
    cv.line(938, 892, 992, 892, TEAL, 3)

    # Ticker
    cv.rect(0, 918, W, 1024, INK)
    cv.centered(W // 2, 936, 'ALSO: LAGARDE TO LEAD WEF', 4, WHITE)
    cv.centered(W // 2, 976, 'INDIA RAISES RATES 50BP', 4, AMBER)
    return cv


def main():
    out = os.environ.get('ENTRY_OUTPUT', '/output/entry.png')
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    data = draw().png()
    with open(out, 'wb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
