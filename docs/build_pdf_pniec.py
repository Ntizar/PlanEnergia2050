#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PDF Aurora de la comparativa PNIEC: reutiliza el motor md2pdf.py (fuentes DejaVu,
estilos, tablas) y añade figuras 300 dpi insertadas por ancla de sección + portada + pie.
Convención del repo (informes-md-a-pdf): build en carpeta hermana, motor importado vía sys.path."""
import os, re, sys

SKILL = "/home/nan/.hermes/skills/mastermind/informes-md-a-pdf/scripts"
sys.path.insert(0, SKILL)
import md2pdf as M  # register_fonts, styles, parse_table_block, esc, inline

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, PageBreak, Image, KeepTogether)
from PIL import Image as PILImage

REPO = "/home/nan/Projects/PlanEnergia2050"
MD = f"{REPO}/docs/comparativa-pniec.md"
OUT = f"{REPO}/docs/comparativa-pniec.pdf"
FIGDIR = REPO  # rutas de figura relativas al repo

AZUL = colors.HexColor("#2563eb")
AZUL_OS = colors.HexColor("#1350d7")
NEGRO = colors.HexColor("#111827")
GRIS = colors.HexColor("#6b7280")

# figura por ancla: se insertan ANTES del encabezado que coincide
FIGURAS = {
    "### 2.3 El trade-off real": [
        ("figuras/pniec/fig1_lole_peor.png",
         "Figura 1. LOLE peor año por escenario (escala log). El PNIEC no reproduce 0 h con la muestra 2021-2025; el listón vigente es 1,5 h/año."),
        ("figuras/pniec/fig2_lole_anios.png",
         "Figura 2. LOLE año a año. A 302 TWh el PNIEC rota 93-183 h y el plan modelado 0 h; a 480 TWh el PNIEC colapsa (2.260-2.627 h)."),
    ],
    "### 3.2 PNIEC mix a demanda 2050": [
        ("figuras/pniec/fig4_zonal.png",
         "Figura 3. LOLE zonal del PNIEC a 302 TWh (11 zonas). Déficit homogéneo 60-67 h: firmeza insuficiente en todo el sistema, no una zona rota."),
    ],
    "### 4.2 Por qué el CAPEX": [
        ("figuras/pniec/fig3_coste.png",
         "Figura 4. CAPEX en G€ (unidades homogéneas). El sistema modelado (1.117,0 G€) cuesta 3,6× el plan entero del PNIEC y 6,7× su parte eléctrica."),
    ],
}

def register_aurora():
    M.register_fonts()

def fig_flowable(relpath, caption, max_w=16.0*cm):
    path = os.path.join(FIGDIR, relpath)
    if not os.path.exists(path):
        return [Paragraph(f"[figura no encontrada: {relpath}]", M.BODY)]
    iw, ih = PILImage.open(path).size
    w = max_w
    h = w * ih / iw
    max_h = 19.0*cm
    if h > max_h:
        h = max_h; w = h * iw / ih
    img = Image(path, width=w, height=h)
    cap = Paragraph(caption, ParagraphStyle("cap", parent=M.BODY, fontSize=8,
                      textColor=GRIS, alignment=TA_CENTER, spaceBefore=3))
    t = Table([[img]], colWidths=[max_w])
    t.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"),
                           ("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0)]))
    return [KeepTogether([Spacer(1,4), t, cap, Spacer(1,6)])]

def build_story(text):
    story = []
    lines = text.split("\n")
    i = 0
    in_code = False; code_buf = []; table_buf = []
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        # figuras por ancla (antes del encabezado); coincidencia por PREFIJO
        for anchor, figs in FIGURAS.items():
            if s.startswith(anchor):
                for relpath, cap in figs:
                    story.extend(fig_flowable(relpath, cap))
        if s.startswith("```"):
            if in_code:
                story.append(Paragraph("<br/>".join(M.esc(c) for c in code_buf) or " ", M.CODE))
                code_buf = []; in_code = False
            else: in_code = True
            i += 1; continue
        if in_code:
            code_buf.append(ln); i += 1; continue
        if s.startswith("|"):
            table_buf.append(ln); i += 1
            if i >= len(lines) or not lines[i].strip().startswith("|"):
                t = M.parse_table_block(table_buf)
                if t: story.append(t); story.append(Spacer(1, 4))
                table_buf = []
            continue
        if not s:
            i += 1; continue
        if s in ("---", "***", "___"):
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#e5e7eb")))
            story.append(Spacer(1, 4))
        elif s.startswith("######") or s.startswith("#####"):
            story.append(Paragraph(M.inline(M.esc(s.lstrip("#").strip())), M.H4))
        elif s.startswith("####") or s.startswith("###"):
            story.append(Paragraph(M.inline(M.esc(s.lstrip("#").strip())), M.H3))
        elif s.startswith("##"):
            story.append(Paragraph(M.inline(M.esc(s.lstrip("#").strip())), M.H2))
        elif s.startswith("#"):
            story.append(Paragraph(M.inline(M.esc(s.lstrip("#").strip())), M.H1))
        elif re.match(r"^>\s?", s):
            q = Paragraph(M.inline(M.esc(re.sub(r"^>\s?", "", s))),
                          ParagraphStyle("q", parent=M.BODY, leftIndent=12, textColor=GRIS,
                                         borderPadding=0))
            story.append(q)
        elif re.match(r"^[-*]\s+", s):
            story.append(Paragraph(M.inline(M.esc(re.sub(r"^[-*]\s+", "", s))), M.BULLET, bulletText="\u2022"))
        elif re.match(r"^\d+\.\s+", s):
            n = re.match(r"^(\d+)\.", s).group(1)
            story.append(Paragraph(M.inline(M.esc(re.sub(r"^\d+\.\s+", "", s))), M.NUMB, bulletText=f"{n}."))
        else:
            story.append(Paragraph(M.inline(M.esc(s)), M.BODY))
        i += 1
    return story

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 7); canvas.setFillColor(GRIS)
    canvas.drawCentredString(A4[0]/2, 1*cm, f"PNIEC 2030 vs sistema modelado · pág. {doc.page}")
    canvas.restoreState()

def portada(story, titulo, subtitulo):
    story.append(Spacer(1, 4.0*cm))
    story.append(Paragraph(M.esc(titulo), ParagraphStyle("T", parent=M.TITLE, textColor=AZUL_OS, fontSize=24)))
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph(M.esc(subtitulo), M.SUBTITLE))
    story.append(Spacer(1, 1.0*cm))
    story.append(HRFlowable(width="55%", thickness=1.4, color=AZUL))
    story.append(Spacer(1, 1.0*cm))

def main():
    register_aurora()
    titulo = "PNIEC 2030 frente al sistema modelado"
    subtitulo = "Comparativa de objetivos, fiabilidad y coste · diciembre de 2026"
    txt = open(MD, encoding="utf-8").read()
    story = []
    portada(story, titulo, subtitulo)
    story.extend(build_story(txt))
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.6*cm, rightMargin=1.6*cm,
                            topMargin=1.6*cm, bottomMargin=1.6*cm, title=titulo, author="")
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF: {OUT} ({os.path.getsize(OUT)//1024} KB)")

if __name__ == "__main__":
    main()