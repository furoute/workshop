#!/usr/bin/env python3
"""PDF 深色版（两步）：文字层改色。
用法: python3 pdf_dark_text.py in.pdf out.pdf
"""
import sys, re
import fitz

DARK_BG = "0.04 0.04 0.04"
TEXT = 1.0  # 纯白


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def map_color(c, stroke=False):
    L = lum(c)
    mx, mn = max(c), min(c)
    sat = 0 if mx == 0 else (mx - mn) / mx
    if sat < 0.10:
        if L < 0.12:
            v = 0.90 if stroke else TEXT
        elif L > 0.75:
            v = 0.45 if stroke else 0.20
        elif L > 0.45:
            v = 0.45 - (L - 0.45) / 0.30 * 0.20
        else:
            v = 0.55 + (L - 0.12) / 0.33 * 0.25
        return (v, v, v)
    m = sum(c) / 3 or 1
    fr, fg, fb = c[0] / m, c[1] / m, c[2] / m
    if L < 0.12:
        v = 0.90 if stroke else TEXT
    elif L > 0.75:
        v = 0.50 if stroke else 0.22
    elif L > 0.45:
        v = 0.45 - (L - 0.45) / 0.30 * 0.20
    else:
        v = 0.55 + (L - 0.12) / 0.33 * 0.25
    return (min(1, max(0, v * fr)), min(1, max(0, v * fg)), min(1, max(0, v * fb)))


def fmt(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return s or "0"


num = re.compile(rb'([\d.]+) ([\d.]+) ([\d.]+) (rg|RG)')


def repl(m):
    op = m.group(4).decode()
    c = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
    nc = map_color(c, stroke=(op == "RG"))
    return f"{fmt(nc[0])} {fmt(nc[1])} {fmt(nc[2])} {op}".encode()


gnum = re.compile(rb'(?<![\d.])(\d*\.?\d+) (g|G)(?![A-Za-z])')


def grepl(m):
    v_ = float(m.group(1))
    op = m.group(2).decode()
    nc = map_color((v_, v_, v_), stroke=(op == "G"))
    return f"{fmt(nc[0])} {op}".encode()


def main(src, dst):
    d = fitz.open(src)
    for pno in range(d.page_count):
        pg = d[pno]
        for xref in pg.get_contents():
            raw = d.xref_stream(xref)
            new = num.sub(repl, raw)
            new = gnum.sub(grepl, new)
            bg = f"q {DARK_BG} rg 0 0 {pg.rect.width:.2f} {pg.rect.height:.2f} re f Q\n".encode()
            # compress=True 必须；否则保存被旧数据覆盖
            d.update_stream(xref, bg + new, compress=True)
    d.save(dst, garbage=4, deflate=True)
    print("step1 text ->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
