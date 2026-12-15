#!/usr/bin/env python3
"""PDF 深色版（第二步）：插图处理。
原图不改色，保留原样，外面盖白底块；带 /SMask 的透明图先合成到白底。
用法: python3 pdf_dark_images.py in.pdf out.pdf
"""
import sys, re, io
import fitz
import numpy as np
from PIL import Image


def main(src, dst):
    d = fitz.open(src)
    for pno in range(d.page_count):
        pg = d[pno]
        imgs = pg.get_images(full=True)
        if not imgs:
            continue
        items = []
        for img in imgs:
            xref = img[0]
            xobj = d.xref_object(xref)
            base = fitz.Pixmap(d, xref)
            n = base.n
            arr = np.frombuffer(base.samples, dtype=np.uint8).reshape(base.height, base.width, n)
            if n == 1:
                rgb = np.repeat(arr, 3, axis=2)
            elif n == 3:
                rgb = arr
            else:
                rgb = arr[..., :3]
            # SMask 透明蒙版：不处理会把透明区变黑、黑字消失
            m = re.search(r"/SMask\s+(\d+)\s+0\s+R", xobj)
            if m:
                sm = fitz.Pixmap(d, int(m.group(1)))
                sarr = np.frombuffer(sm.samples, dtype=np.uint8).reshape(sm.height, sm.width)
                alpha = sarr.astype(np.float32) / 255.0
                white = np.full_like(rgb, 255, dtype=np.float32)
                rgb = (rgb.astype(np.float32) * alpha[..., None]
                       + white * (1 - alpha[..., None])).astype(np.uint8)
            im = Image.fromarray(np.ascontiguousarray(rgb)).convert("RGB")
            if max(im.size) > 1600:
                k = 1600 / max(im.size)
                im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
            b = io.BytesIO()
            im.save(b, "JPEG", quality=88, optimize=True)
            for r in pg.get_image_rects(xref):
                items.append((r, b.getvalue()))
        # 先删原图，再画白底块，再插新图（顺序不能反）
        for img in imgs:
            pg.delete_image(img[0])
        for r, jpg in items:
            # 上边只扩 2pt，避免盖住图题
            box = fitz.Rect(r.x0 - 6, r.y0 - 2, r.x1 + 6, r.y1 + 6)
            sh = pg.new_shape()
            sh.draw_rect(box)
            sh.finish(color=(1, 1, 1), fill=(1, 1, 1), width=0)
            sh.commit()
            pg.insert_image(r, stream=jpg)
    d.save(dst, garbage=4, deflate=True)
    print("step2 images ->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
