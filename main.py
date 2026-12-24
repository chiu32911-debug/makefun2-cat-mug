"""Draw a 1024x1024 PNG: an innocent cat beside a knocked-over mug (NOT ME), halo and all.

Pure standard library. Writes /output/entry.png and prints the caption.
"""

import math
import struct
import zlib
from pathlib import Path

W = H = 1024
# Caption printed alongside the image entry for the judge.
CAPTION = "The cat was asleep three rooms away; gravity, however, has no alibi."
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)


def ellipse_ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1 - thick / min(rx, ry) <= d <= 1 + thick / min(rx, ry):
                set_px(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def triangle(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / d
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, c)


def polygon(points, c):
    minx = int(min(p[0] for p in points)); maxx = int(max(p[0] for p in points))
    miny = int(min(p[1] for p in points)); maxy = int(max(p[1] for p in points))
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]; xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                set_px(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        circle(int(x0 + (x1 - x0) * s / steps), int(y0 + (y1 - y0) * s / steps), thick, c)


FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def draw():
    wall = (247, 234, 217); floor = (217, 180, 140); dark = (70, 50, 35)
    orange = (232, 160, 76); cream = (255, 243, 224); teal = (46, 111, 142)
    coffee = (107, 66, 38); red = (184, 84, 80); gold = (240, 190, 60)
    rect(0, 0, W, 760, wall)
    rect(0, 760, W, H, floor)
    for x in range(0, W, 170):
        line(x, 760, x - 90, H, 3, (195, 155, 112))
    # window
    rect(90, 90, 400, 420, (190, 220, 235))
    rect(90, 90, 400, 108, dark); rect(90, 402, 400, 420, dark)
    rect(90, 90, 108, 420, dark); rect(382, 90, 400, 420, dark)
    rect(236, 90, 254, 420, dark); rect(90, 246, 400, 264, dark)
    circle(320, 170, 42, gold)
    # rug
    ellipse(560, 905, 450, 88, red)
    ellipse(560, 905, 380, 64, (205, 120, 110))
    # coffee spill + tipped mug (left)
    ellipse(300, 880, 215, 46, coffee)
    ellipse(455, 905, 90, 24, coffee)
    circle(540, 880, 16, coffee); circle(585, 905, 11, coffee)
    polygon([(150, 790), (330, 745), (385, 855), (205, 900)], teal)
    ellipse(360, 800, 42, 62, (35, 85, 110))
    ellipse(360, 800, 30, 48, coffee)
    ellipse_ring(215, 745, 62, 34, 13, teal)
    text(205, 812, "T", 7, cream)
    # motion lines by the mug
    line(120, 700, 185, 735, 6, dark); line(105, 760, 175, 775, 6, dark)
    # cat sitting calmly (right)
    line(845, 880, 950, 830, 30, orange)          # tail
    line(950, 830, 955, 740, 26, orange)
    ellipse(720, 760, 165, 175, orange)            # body
    ellipse(720, 800, 95, 125, cream)              # chest
    ellipse(625, 925, 78, 34, orange)              # feet
    ellipse(815, 925, 78, 34, orange)
    line(660, 830, 655, 920, 26, orange)           # front legs
    line(785, 830, 790, 920, 26, orange)
    circle(720, 500, 138, orange)                  # head
    triangle((612, 430), (585, 300), (690, 385), orange)   # ears
    triangle((828, 430), (855, 300), (750, 385), orange)
    triangle((620, 405), (608, 335), (668, 380), (244, 170, 170))
    triangle((820, 405), (832, 335), (772, 380), (244, 170, 170))
    # stripes
    for dx in (-45, 0, 45):
        line(720 + dx, 382, 720 + dx, 425, 8, (200, 120, 50))
    # calm closed eyes, nose, mouth, whiskers
    line(635, 505, 680, 518, 7, dark); line(680, 518, 705, 505, 7, dark)
    line(735, 505, 760, 518, 7, dark); line(760, 518, 805, 505, 7, dark)
    triangle((705, 545), (735, 545), (720, 562), (220, 110, 120))
    line(720, 562, 720, 578, 5, dark)
    line(720, 578, 695, 592, 5, dark); line(720, 578, 745, 592, 5, dark)
    for dy in (-18, 0, 18):
        line(640, 550 + dy, 545, 535 + dy * 2, 4, dark)
        line(800, 550 + dy, 895, 535 + dy * 2, 4, dark)
    # halo of innocence
    ellipse_ring(720, 295, 105, 30, 12, gold)
    # raised paw: "not me"
    line(845, 720, 925, 610, 30, orange)
    circle(932, 598, 42, orange)
    circle(932, 598, 24, cream)
    # speech bubble
    ellipse(745, 150, 235, 88, (255, 255, 255))
    triangle((760, 225), (820, 225), (790, 300), (255, 255, 255))
    text(600, 112, "NOT ME", 11, dark)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main() -> None:
    draw()
    data = png_bytes()
    try:
        out = Path("/output/entry.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    except OSError:
        out = Path("output/entry.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    print(CAPTION)


if __name__ == "__main__":
    main()
