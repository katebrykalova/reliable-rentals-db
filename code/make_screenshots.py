"""
Reliable Rentals - Part 3, Question 2
Make one terminal-style screenshot per table for the report.

Each image shows the real result of SELECT * FROM <table>, laid out like the
output of insert_data.py: column names, a dashed line, then the rows.

Run from the repo root, after the schema and insert scripts:
    python3 code/make_screenshots.py

Images are written to output/screenshots/<Table>.png. Needs Pillow.
"""

import os
import sqlite3
import sys

from PIL import Image, ImageDraw, ImageFont

DB_FILE = sys.argv[1] if len(sys.argv) > 1 else "reliable_rentals.db"
OUT_DIR = os.path.join("output", "screenshots")
TABLES = ["Outlet", "Staff", "Vehicle", "Client", "HireAgreement"]

# Same display rules as insert_data.py.
DISPLAY_FORMAT = {"salary": "{:.2f}", "dailyHireRate": "{:.2f}", "engineSize": "{:.1f}"}

# Look
FONT_SIZE = 30
PAD = 36                 # space around the text
TITLE_BAR = 64           # height of the window title bar
LINE_GAP = 12            # extra space between lines
BG = (30, 30, 30)
TITLE_BG = (56, 56, 58)
TEXT = (230, 230, 230)
HEADER = (120, 200, 255)
DASH = (140, 140, 140)
TITLE_TEXT = (200, 200, 200)
LIGHTS = [(255, 95, 86), (255, 189, 46), (39, 201, 63)]

MONO_FONTS = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFNSMono.ttf",
    "/Library/Fonts/Courier New.ttf",
    "C:/Windows/Fonts/consola.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


def load_font(size):
    for path in MONO_FONTS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def table_lines(conn, table):
    """Return (header, dashes, rows) as strings, formatted like insert_data.py."""
    cur = conn.execute(f"SELECT * FROM {table}")
    columns = [d[0] for d in cur.description]

    def fmt(col, v):
        if v is None:
            return "NULL"
        if col in DISPLAY_FORMAT:
            return DISPLAY_FORMAT[col].format(v)
        return str(v)

    cells = [[fmt(c, v) for c, v in zip(columns, row)] for row in cur.fetchall()]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]
    header = "  ".join(c.ljust(w) for c, w in zip(columns, widths))
    dashes = "  ".join("-" * w for w in widths)
    rows = ["  ".join(v.ljust(w) for v, w in zip(r, widths)).rstrip() for r in cells]
    return header.rstrip(), dashes, rows


def render(table, header, dashes, rows, path):
    font = load_font(FONT_SIZE)
    title_font = load_font(int(FONT_SIZE * 0.8))
    lines = [header, dashes] + rows

    char_w = font.getlength("M")
    line_h = font.getbbox("Mg")[3] + LINE_GAP
    width = int(max(len(l) for l in lines) * char_w + 2 * PAD)
    height = int(TITLE_BAR + PAD + len(lines) * line_h + PAD)

    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)

    # Title bar with window buttons and the table name.
    d.rectangle([0, 0, width, TITLE_BAR], fill=TITLE_BG)
    for i, color in enumerate(LIGHTS):
        cx, cy, r = 32 + i * 34, TITLE_BAR // 2, 10
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    title = f"{table}  -  SELECT * FROM {table}  ({len(rows)} rows)"
    tw = d.textlength(title, font=title_font)
    d.text(((width - tw) / 2, TITLE_BAR / 2), title, font=title_font, fill=TITLE_TEXT, anchor="lm")

    y = TITLE_BAR + PAD
    for i, line in enumerate(lines):
        color = HEADER if i == 0 else DASH if i == 1 else TEXT
        d.text((PAD, y), line, font=font, fill=color)
        y += line_h

    img.save(path)
    return img.size


if __name__ == "__main__":
    if not os.path.exists(DB_FILE):
        sys.exit(f"{DB_FILE} not found: run the schema and insert scripts first.")
    os.makedirs(OUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    for table in TABLES:
        header, dashes, rows = table_lines(conn, table)
        path = os.path.join(OUT_DIR, f"{table}.png")
        w, h = render(table, header, dashes, rows, path)
        print(f"{path}: {len(rows)} rows, {w}x{h}px")
    conn.close()
