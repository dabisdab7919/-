#!/usr/bin/env python3
"""PDF를 쪽마다 WebP 이미지로 바꿔 Research 페이지의 책 보기에 씁니다 (PyMuPDF 필요: pip install pymupdf).

    python3 tools/pdf_to_pages.py 입력.pdf docs/research/<폴더>/pages [가로픽셀=1100]
"""
import pathlib, sys
import pymupdf
from PIL import Image

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
width = int(sys.argv[3]) if len(sys.argv) > 3 else 1100
out.mkdir(parents=True, exist_ok=True)
doc = pymupdf.open(src)
total = 0
for i, page in enumerate(doc, 1):
    zoom = width / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    f = out / f'{i:03d}.webp'
    im.save(f, 'WEBP', quality=76, method=6)
    total += f.stat().st_size
print(f'{len(doc)}쪽, {total // 1024}KB ->', out)
