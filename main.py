import os
import struct
import zlib

W = 1024
H = 1024

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000"] * 7,
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
}

BG = (16, 22, 38)
PANEL = (32, 44, 70)
WHITE = (245, 248, 255)
MUTED = (170, 185, 210)
ACCENTS = [
    (240, 120, 90),
    (250, 180, 80),
    (90, 190, 220),
    (250, 210, 90),
    (190, 140, 240),
    (120, 220, 160),
]

STORIES = [
    ("UKRAINE DAM HIT", "12 KILLED"),
    ("FUJIAN TUNNEL FIRE", "26 DEAD"),
    ("SOUTH CHINA SEA", "WATER CANNON"),
    ("BITCOIN -13.8%", "$41,399"),
    ("LEBANON PROTESTS", "HEZBOLLAH"),
    ("INDIA GREEN AMMONIA", "$1.8B PLAN"),
]

px = bytearray(W * H * 3)


def rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def disc(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        if 0 <= y < H:
            dx = int((r * r - (y - cy) ** 2) ** 0.5)
            rect(cx - dx, y, cx + dx + 1, y + 1, color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
        cx += 6 * scale
    return cx - scale


def draw_centered(y, s, scale, color):
    draw_text((W - text_width(s, scale)) // 2, y, s, scale, color)


def icon(kind, cx, cy, color):
    if kind == 0:  # dam: wall + water
        rect(cx - 55, cy - 35, cx + 55, cy + 5, color)
        rect(cx - 55, cy + 12, cx + 55, cy + 22, (90, 190, 220))
        rect(cx - 55, cy + 28, cx + 55, cy + 38, (90, 190, 220))
        rect(cx - 8, cy - 55, cx + 8, cy - 35, color)
    elif kind == 1:  # tunnel arch + flame
        rect(cx - 55, cy - 10, cx - 35, cy + 45, color)
        rect(cx + 35, cy - 10, cx + 55, cy + 45, color)
        rect(cx - 55, cy - 35, cx + 55, cy - 10, color)
        disc(cx, cy + 18, 16, (250, 120, 60))
        disc(cx, cy + 24, 9, (250, 210, 90))
    elif kind == 2:  # ship + spray
        rect(cx - 50, cy + 15, cx + 50, cy + 32, color)
        rect(cx - 10, cy - 20, cx + 25, cy + 15, color)
        rect(cx - 70, cy - 30, cx - 45, cy - 22, (200, 230, 250))
        rect(cx - 75, cy - 12, cx - 45, cy - 4, (200, 230, 250))
        rect(cx - 70, cy + 6, cx - 45, cy + 14, (200, 230, 250))
    elif kind == 3:  # coin with down arrow
        disc(cx, cy, 42, color)
        draw_text(cx - 14, cy - 21, "B", 6, BG)
        rect(cx + 38, cy + 28, cx + 48, cy + 55, (240, 100, 100))
        rect(cx + 30, cy + 45, cx + 56, cy + 55, (240, 100, 100))
    elif kind == 4:  # crowd dots + banner
        rect(cx - 55, cy - 40, cx + 55, cy - 22, color)
        for dx in (-40, -14, 14, 40):
            disc(cx + dx, cy + 5, 11, color)
            rect(cx + dx - 11, cy + 18, cx + dx + 11, cy + 42, color)
    else:  # leaf + flask
        disc(cx - 18, cy - 8, 26, color)
        rect(cx + 18, cy - 35, cx + 30, cy + 5, (200, 230, 250))
        rect(cx + 8, cy + 5, cx + 40, cy + 42, (200, 230, 250))
        rect(cx + 14, cy + 24, cx + 34, cy + 36, color)


def build():
    rect(0, 0, W, H, BG)
    rect(0, 0, W, 10, ACCENTS[2])
    rect(0, H - 10, W, H, ACCENTS[2])
    rect(0, 0, 10, H, ACCENTS[2])
    rect(W - 10, 0, W, H, ACCENTS[2])
    draw_centered(38, "WORLD NEWS", 7, MUTED)
    draw_centered(102, "5 DECEMBER 2026", 10, WHITE)
    rect(362, 188, 662, 196, ACCENTS[1])
    cols = 2
    rows = 3
    margin = 36
    gap = 20
    top = 222
    pw = (W - 2 * margin - gap) // cols
    ph = (H - top - margin - (rows - 1) * gap) // rows
    for i, (title, sub) in enumerate(STORIES):
        col = i % cols
        row = i // cols
        x = margin + col * (pw + gap)
        y = top + row * (ph + gap)
        rect(x, y, x + pw, y + ph, PANEL)
        rect(x, y, x + pw, y + 8, ACCENTS[i])
        icon(i, x + pw // 2, y + 78, ACCENTS[i])
        scale = 4
        while text_width(title, scale) > pw - 24 and scale > 2:
            scale -= 1
        draw_text(x + (pw - text_width(title, scale)) // 2, y + ph - 92,
                  title, scale, WHITE)
        draw_text(x + (pw - text_width(sub, 5)) // 2, y + ph - 57,
                  sub, 5, ACCENTS[i])


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(
        ">I", zlib.crc32(body) & 0xFFFFFFFF)


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    build()
    data = png_bytes()
    os.makedirs("/output", mode=0o755, exist_ok=True)
    os.chmod("/output", 0o755)
    fd = os.open("/output/entry.png", os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
                 0o644)
    try:
        os.fchmod(fd, 0o644)
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
