#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PDF Aurora del documento «El sistema energético español: hoy y 2050».
Reutiliza el motor md2pdf.py (fuentes DejaVu, estilos, tablas) del skill informes-md-a-pdf.
Los dos Sankey (16:9) se insertan en PÁGINAS APAISADAS dedicadas (BaseDocTemplate con
plantilla portrait + landscape) para que las etiquetas queden legibles (~8 pt), no
encogidas a ~5 pt como ocurriría insertándolas a lo ancho en vertical.
Convención del repo (informes-md-a-pdf): build en carpeta hermana, motor vía sys.path."""
import os, re, sys

SKILL = "/home/nan/.hermes/skills/mastermind/informes-md-a-pdf/scripts"
sys.path.insert(0, SKILL)
import md2pdf as M  # register_fonts, styles, parse_table_block, esc, inline

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, NextPageTemplate,
                                PageBreak, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, Image, KeepTogether)
from PIL import Image as PILImage

REPO = "/home/nan/Projects/PlanEnergia2050"
MD = f"{REPO}/docs/sankey-energia-espana.md"
OUT = f"{REPO}/docs/sankey-energia-espana.pdf"
FIGDIR = REPO

AZUL = colors.HexColor("#2563eb")
AZUL_OS = colors.HexColor("#1350d7")
NEGRO = colors.HexColor("#111827")
GRIS = colors.HexColor("#6b7280")

PW, PH = A4                      # portrait 595 x 842 pt
LPW, LPH = landscape(A4)         # landscape 842 x 595 pt
MARG = 1.6 * cm

# figura por ancla de sección (prefijo COMPLETO del encabezado). Se insertan en
# página apaisada dedicada justo antes del encabezado que coincide.
FIGURAS = {
    "### 1.1 Balance energético 2024": [
        ("figuras/sankey/sankey_hoy_2024.png",
         "Figura 1. Sankey del sistema energético español 2024 (MITECO). Energía primaria 1.372,6 TWh "
         "→ sectores + pérdidas. Las importaciones fósiles se destacan en rojo: petróleo 46,3 G€ + gas 9,8 G€ "
         "= 56,0 G€ brutos; lo que deja de salir (balanza neta) es 30,3 G€."),
    ],
    "### 2.1 Configuración del sistema": [
        ("figuras/sankey/sankey_2050.png",
         "Figura 2. Sankey del sistema 2050 (plan zonal f40_s15g0, península). Generación renovable "
         "1.023 TWh → demanda 480 TWh + vertido 502 TWh (49,1 %, en ámbar) + pérdidas. Sin importaciones "
         "fósiles (0 G€). CAPEX 1.117,0 G€ · OPEX 26,45 G€/año · LCOE 230 €/MWh."),
    ],
}

def fig_landscape(relpath, caption):
    """Figura 16:9 a lo ancho del área apaisada (~26,4 cm) → etiquetas ~8 pt legibles."""
    path = os.path.join(FIGDIR, relpath)
    if not os.path.exists(path):
        return [Paragraph(f"[figura no encontrada: {relpath}]", M.BODY)]
    iw, ih = PILImage.open(path).size
    max_w = LPW - 2 * MARG            # ancho útil apaisado
    max_h = (LPH - 2 * MARG) * 0.86   # fracción del área útil (deja sitio al pie)
    w = max_w
    h = w * ih / iw
    if h > max_h:
        h = max_h; w = h * iw / ih
    img = Image(path, width=w, height=h)
    cap = Paragraph(caption, ParagraphStyle("cap", parent=M.BODY, fontSize=8.5,
                      textColor=GRIS, alignment=TA_CENTER, spaceBefore=4))
    t = Table([[img]], colWidths=[max_w])
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    # página apaisada dedicada: cambia plantilla, salto, figura, vuelve a vertical
    return [NextPageTemplate("landscape"), PageBreak(),
            KeepTogether([t, cap]),
            NextPageTemplate("portrait"), PageBreak()]

def build_story(text):
    story = []
    lines = text.split("\n")
    i = 0
    in_code = False; code_buf = []; table_buf = []
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        # figuras por ancla (página apaisada dedicada antes del encabezado)
        for anchor, figs in FIGURAS.items():
            if s.startswith(anchor):
                for relpath, cap in figs:
                    story.extend(fig_landscape(relpath, cap))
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
                          ParagraphStyle("q", parent=M.BODY, leftIndent=12, textColor=GRIS))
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

def footer(text):
    def _f(canvas, doc):
        canvas.saveState()
        canvas.setFont("DejaVu", 7); canvas.setFillColor(GRIS)
        canvas.drawCentredString(doc.pagesize[0] / 2, 1 * cm, f"{text} · pág. {doc.page}")
        canvas.restoreState()
    return _f

def portada(story, titulo, subtitulo):
    story.append(Spacer(1, 4.0 * cm))
    story.append(Paragraph(M.esc(titulo), ParagraphStyle("T", parent=M.TITLE, textColor=AZUL_OS, fontSize=23)))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph(M.esc(subtitulo), M.SUBTITLE))
    story.append(Spacer(1, 1.0 * cm))
    story.append(HRFlowable(width="55%", thickness=1.4, color=AZUL))
    story.append(Spacer(1, 1.0 * cm))

def main():
    M.register_fonts()
    titulo = "El sistema energético español: hoy (2024) y 2050"
    subtitulo = "Sankey del balance 2024 y del plan zonal 2050 · ahorro neto y payback · diciembre de 2026"
    txt = open(MD, encoding="utf-8").read()
    story = []
    portada(story, titulo, subtitulo)
    story.extend(build_story(txt))

    frame_p = Frame(MARG, MARG, PW - 2 * MARG, PH - 2 * MARG, id="p",
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frame_l = Frame(MARG, MARG, LPW - 2 * MARG, LPH - 2 * MARG, id="l",
                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    pie = footer("El sistema energético español · hoy y 2050")
    doc = BaseDocTemplate(OUT, pagesize=A4, title=titulo, author="")
    doc.addPageTemplates([
        PageTemplate(id="portrait", frames=[frame_p], onPage=pie, pagesize=A4),
        PageTemplate(id="landscape", frames=[frame_l], onPage=pie, pagesize=landscape(A4)),
    ])
    doc.build(story)
    print(f"PDF: {OUT} ({os.path.getsize(OUT)//1024} KB)")

if __name__ == "__main__":
    main()