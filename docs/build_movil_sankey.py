#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenera la versión MÓVIL (ligera) de sankey-energia-espana DESDE el full vigente.
Receta del repo (build_movil_pniec.py) / skill pdf-optimizacion: pymupdf + Pillow,
resize a ~1200 px, JPEG q75, page.replace_image (NO update_stream -> cajas negras),
guardar garbage=4. El texto sigue vectorial; solo se recomprimen las imágenes embebidas.
Los Sankey llevan texto fino: si al verificar no se leen, subir TARGET_W/JPEG_Q."""
import io, os
import pymupdf
from PIL import Image

HERE = os.path.dirname(__file__)
SRC = os.path.join(HERE, "sankey-energia-espana.pdf")
DST = os.path.join(HERE, "sankey-energia-espana-movil.pdf")
TARGET_W = 1400   # px de ancho (Sankey tiene texto fino; un pelo más que el PNIEC)
JPEG_Q = 80

doc = pymupdf.open(SRC)
n_img = 0
for page in doc:
    for img in page.get_images(full=True):
        xref = img[0]
        pix = pymupdf.Pixmap(doc, xref)
        if pix.n - pix.alpha > 3:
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