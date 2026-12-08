#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenera la versión MÓVIL (ligera) de comparativa-pniec DESDE el full vigente.
Receta del skill pdf-optimizacion: pymupdf + Pillow, resize a ~1200 px, JPEG q75,
page.replace_image (NO update_stream -> cajas negras), guardar garbage=4.
El texto sigue vectorial; solo se recomprimen las imágenes embebidas."""
import io, os, sys
import pymupdf
from PIL import Image

SRC = os.path.join(os.path.dirname(__file__), "comparativa-pniec.pdf")
DST = os.path.join(os.path.dirname(__file__), "comparativa-pniec-movil.pdf")
TARGET_W = 1200   # px de ancho, suficiente para móvil (skill)
JPEG_Q = 75

doc = pymupdf.open(SRC)
n_img = 0
for page in doc:
    for img in page.get_images(full=True):
        xref = img[0]
        pix = pymupdf.Pixmap(doc, xref)
        if pix.n - pix.alpha > 3:          # CMYK u otro -> RGB
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if im.width > TARGET_W:
            h = max(1, int(im.height * TARGET_W / im.width))
            im = im.resize((TARGET_W, h), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=JPEG_Q)
        page.replace_image(xref, stream=buf.getvalue())
        n_img += 1

doc.save(DST, garbage=4, deflate=True, clean=True)
npag = doc.page_count; doc.close()
sz = os.path.getsize(DST)
print(f"móvil: {n_img} figuras recomprimidas | {npag} páginas | {sz/1024:.0f} KB -> {os.path.basename(DST)}")