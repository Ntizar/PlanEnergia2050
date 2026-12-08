#!/usr/bin/env python3
"""Generador PDF Fase B: informe completo (588 líneas) + gráficos + OMIE + anexos.
Objetivo: 50-80 páginas verificables. Fuente única: datos del repo OpenInfraES."""
import csv, json, os, re
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                PageBreak, Table, TableStyle, KeepTogether)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER

REPO = "/home/nan/Projects/OpenInfraES-trabajo/datos/energia"
GRAF = "/home/nan/.hermes/profiles/tauro/cache/scratch/graficos"
OUT = "/home/nan/.hermes/profiles/tauro/cache/scratch/PDF"
os.makedirs(OUT, exist_ok=True)

# ---------- Sanitización de caracteres (WinAnsi de ReportLab) ----------
SUBS = [
    ("⟨pendiente de dato⟩", "[pendiente de dato]"),
    ("⟨", "["), ("⟩", "]"),
    ("→", "->"), ("−", "-"), ("≈", "~"),
    ("├", "+"), ("└", "+"), ("─", "-"),
    ("⚠", "!"), ("✓", "OK"), ("×", "x"),
    ("₂", "2"), ("₃", "3"), ("²", "2"),
]
def clean(s):
    for a, b in SUBS:
        s = s.replace(a, b)
    # escape XML
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return s

def inline(s):
    """Convierte markdown inline a ReportLab: **bold**, *italic*, `code`."""
    s = clean(s)
    # protect bold/italic/code markers, then re-apply as tags
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', s)
    return s

# ---------- Estilos ----------
styles = getSampleStyleSheet()
TITLE   = ParagraphStyle('TITLE', parent=styles['Title'], fontSize=26, leading=30, spaceAfter=24)
CHAP    = ParagraphStyle('CHAP', parent=styles['Heading1'], fontSize=17, leading=21,
                         spaceBefore=18, spaceAfter=12, textColor=HexColor("#0d2b45"))
SEC     = ParagraphStyle('SEC', parent=styles['Heading2'], fontSize=13, leading=16,
                         spaceBefore=12, spaceAfter=8, textColor=HexColor("#c0392b"))
BODY    = ParagraphStyle('BODY', parent=styles['BodyText'], fontSize=9.5, leading=13,
                         alignment=TA_JUSTIFY, spaceAfter=6)
BULLET  = ParagraphStyle('BULLET', parent=BODY, leftIndent=14, bulletIndent=4, spaceAfter=3)
NUMB    = ParagraphStyle('NUMB', parent=BODY, leftIndent=14, bulletIndent=4, spaceAfter=3)
CAPT    = ParagraphStyle('CAPT', parent=styles['Italic'], fontSize=8, leading=10,
                         alignment=TA_CENTER, spaceAfter=10, textColor=HexColor("#555555"))
NOTE    = ParagraphStyle('NOTE', parent=BODY, fontSize=8.5, leading=11,
                         textColor=HexColor("#7f2d26"), leftIndent=8)

# ---------- Carga de datos ----------
def load_csv(name):
    return list(csv.DictReader(open(f"{REPO}/{name}")))

balance  = load_csv("balance_sectorial_tendencia_es.csv")
hogares  = load_csv("hogares_enduse_siec.csv")
intensidad = load_csv("intensidad_energetica_es.csv")
mix      = load_csv("mix_generacion_ideal.csv")
pvgis    = load_csv("pvgis_recurso_solar.csv")
irena    = load_csv("irena_costes_2024_2025.csv")
omie     = json.load(open(f"{REPO}/omie_es_noviembre_2026.json"))

# ---------- Estadísticas OMIE noviembre 2026 ----------
all_prices = [r["es"] for dk in sorted(omie["dias"]) for r in omie["dias"][dk]]
import statistics
n_q = len(all_prices)
om_mean = statistics.mean(all_prices)
om_med = statistics.median(all_prices)
om_std = statistics.stdev(all_prices)
om_min = min(all_prices); om_max = max(all_prices)
neg_q = sum(1 for p in all_prices if p < 0)
zero_q = sum(1 for p in all_prices if 0 <= p < 10)
low50_q = sum(1 for p in all_prices if p < 50)
low_days = [(dk, statistics.mean([r["es"] for r in omie["dias"][dk]]))
            for dk in sorted(omie["dias"]) if statistics.mean([r["es"] for r in omie["dias"][dk]]) < 100]

# ---------- Tabla helper ----------
def make_table(rows, widths=None, header_color="#0d2b45", font=7.5, repeat=1):
    """rows: list of lists (strings). First row = header."""
    ncols = max(len(r) for r in rows)
    # pad
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    data = [[Paragraph(inline(str(c)), ParagraphStyle('c', parent=BODY, fontSize=font, leading=font+2, spaceAfter=0))
             for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=repeat)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor(header_color)),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.4, HexColor("#bdc3c7")),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor("#eef2f6")]),
    ]))
    return t

def img(fname, w=15.5*cm, h=7.5*cm, caption=None):
    p = f"{GRAF}/{fname}"
    out = []
    if os.path.exists(p):
        out.append(Image(p, width=w, height=h))
        if caption:
            out.append(Paragraph(f"<i>{clean(caption)}</i>", CAPT))
    else:
        out.append(Paragraph(f"[gráfico no encontrado: {fname}]", NOTE))
    return out

# ---------- Parseo del markdown del informe ----------
report_lines = open(f"{REPO}/informe-futuro-espana-2026-2200.md").read().split("\n")

story = []

def flush_table(tbl_rows):
    if not tbl_rows:
        return
    # parse markdown table
    parsed = []
    for line in tbl_rows:
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        # skip separator rows (---)
        if all(re.match(r'^[-: ]+$', c) for c in cells if c):
            continue
        parsed.append(cells)
    if not parsed:
        return
    ncols = max(len(r) for r in parsed)
    total_w = 16.5 * cm
    # proportional widths: give more to first col
    w0 = total_w * 0.28
    wn = (total_w - w0) / (ncols - 1) if ncols > 1 else total_w
    widths = [w0] + [wn] * (ncols - 1)
    story.append(make_table(parsed, widths=widths, font=7))
    story.append(Spacer(1, 8))

# Graph insertion map: after which section heading to insert graphs
GRAPH_AFTER = {
    "1.3 Eficiencia": [("07_evolucion_consumo.png", "Figura: Evolución del consumo final por sector, 2010-2024 (Eurostat nrg_bal_c)")],
    "2.2 Mix de generación": [("08_mix_composicion.png", "Figura: Capacidad y generación proyectada por tecnología (Fase 1, 2026-2035)")],
    "2.3 Localizaciones": [("11_pvgis_recurso.png", "Figura: Recurso solar por zona (PVGIS, 5 zonas españolas)")],
    "3.2 Coste por tecnología": [("09_LCOE_irena.png", "Figura: LCOE global IRENA 2024-2025 por tecnología"),
                                  ("14_capex_compare.png", "Figura: CAPEX España vs promedio global IRENA")],
    "4.3 Plan de financiación": [("10_inversion_tech.png", "Figura: Inversión proyectada por tecnología (Fase 1)")],
    "5. Roadmap": [("06_investment.png", "Figura: Inversión por fase 2026-2200")],
    "8.4-bis Arbitraje": [("15_omie_nov2026_diario.png", "Figura: Precios OMIE diarios, noviembre 2026 (cuartos de hora)"),
                           ("16_omie_nov2026_hist.png", "Figura: Distribución de precios OMIE, noviembre 2026")],
}

# Insert the load-curve and balance figures near section 1
# (no PageBreak here: the índice already ends with one; the first '##' adds another)

in_table = False
table_buf = []
skip_front_matter = True

for i, line in enumerate(report_lines):
    raw = line.rstrip()
    stripped = raw.strip()

    # Skip the very first lines (title block handled separately)
    if skip_front_matter:
        if stripped.startswith("# Informe") or stripped.startswith("## Un sistema"):
            continue
        if stripped.startswith("**Fecha") or stripped.startswith("**Autores") or stripped.startswith("**Para"):
            continue
        if stripped == "---":
            continue
        if stripped.startswith("## Resumen Ejecutivo"):
            skip_front_matter = False
            # fall through to process it below
        else:
            continue

    # Table accumulation
    if stripped.startswith("|"):
        table_buf.append(stripped)
        in_table = True
        continue
    elif in_table:
        flush_table(table_buf)
        table_buf = []
        in_table = False
        # now process the current line normally

    if stripped == "---":
        continue
    if stripped == "":
        continue

    # Headings
    if stripped.startswith("## "):
        text = stripped[3:]
        story.append(PageBreak())
        story.append(Paragraph(inline(text), CHAP))
        # insert graphs after certain sections
        for key, graphs in GRAPH_AFTER.items():
            if key in text:
                for gfname, gcap in graphs:
                    story.extend(img(gfname, caption=gcap))
        continue
    if stripped.startswith("### "):
        text = stripped[4:]
        story.append(Paragraph(inline(text), SEC))
        for key, graphs in GRAPH_AFTER.items():
            if key in text:
                for gfname, gcap in graphs:
                    story.extend(img(gfname, caption=gcap))
        continue
    if stripped.startswith("# "):
        story.append(Paragraph(inline(stripped[2:]), CHAP))
        continue

    # Bullets
    if stripped.startswith("- ") or stripped.startswith("* "):
        text = stripped[2:]
        # handle nested (indented) bullets
        indent = len(raw) - len(raw.lstrip())
        story.append(Paragraph("• " + inline(text), BULLET))
        continue
    # Numbered list
    m = re.match(r'^(\d+)\.\s+(.*)', stripped)
    if m:
        story.append(Paragraph(f"{m.group(1)}. " + inline(m.group(2)), NUMB))
        continue

    # Warning/correction notes
    if stripped.startswith("**!"):
        story.append(Paragraph(inline(stripped), NOTE))
        continue

    # Regular paragraph
    story.append(Paragraph(inline(stripped), BODY))

# flush any trailing table
if table_buf:
    flush_table(table_buf)

# ---------- Insertar gráficos adicionales en secciones no cubiertas ----------
# 01 y 02 van justo después del Resumen Ejecutivo (ya procesado); los ponemos al inicio del cap 1
# Los insertamos aquí como bloque dedicado "Panorama de datos verificados"
story.append(PageBreak())
story.append(Paragraph("Panorama de Datos Verificados", CHAP))
story.append(Paragraph(inline("Balance sectorial, intensidad energética y end-use de hogares — los tres datasets Eurostat que anclan todo el informe."), BODY))
story.extend(img("01_balance_sectorial.png", caption="Figura P.1: Balance sectorial español 2010-2024 (Eurostat nrg_bal_c, TJ→GWh)"))
story.extend(img("02_intensidad_energetica.png", caption="Figura P.2: Intensidad energética del PIB, 1995-2024 (Eurostat nrg_ind_ei; -31,9% desde 1995)"))
story.extend(img("03_hogares_enduse.png", caption="Figura P.3: End-use de hogares por combustible, 2024 (Eurostat nrg_d_hhq; TJ÷3,6→GWh)"))
story.extend(img("04_curva_carga_invierno.png", caption="Figura P.4: Curva de carga del 15-ene-2025 (Energy-Charts; pico 39,9 GW vs REE 40,07 GW, -0,4%)"))
story.extend(img("05_mix_generacion.png", caption="Figura P.5: Mix de generación proyectado por tecnología"))

# ---------- Anexo de datos OMIE noviembre 2026 ----------
story.append(PageBreak())
story.append(Paragraph("Anexo de datos: OMIE noviembre 2026 (tablas y gráficos)", CHAP))
story.append(Paragraph(inline("Tablas y gráficos del dataset OMIE (MARGINALPDBC, cuartos de hora, €/MWh). "
    f"30 días × 96 cuartos = {n_q} observaciones. Fuente: omie_es_noviembre_2026.json. "
    "El análisis de estos datos está en la sección 8.4-ter; aquí quedan las tablas completas y los gráficos."), BODY))
story.append(Spacer(1, 6))

# Tabla de estadísticas mensuales
om_stats = [
    ["Métrica", "Valor"],
    ["Observaciones (cuartos)", f"{n_q}"],
    ["Precio medio", f"{om_mean:.1f} €/MWh"],
    ["Mediana", f"{om_med:.1f} €/MWh"],
    ["Desviación estándar", f"{om_std:.1f} €/MWh"],
    ["Mínimo", f"{om_min:.1f} €/MWh"],
    ["Máximo", f"{om_max:.1f} €/MWh"],
    ["Cuartos con precio negativo", f"{neg_q} ({neg_q/n_q*100:.1f}%)"],
    ["Cuartos entre 0 y 10 €/MWh", f"{zero_q} ({zero_q/n_q*100:.1f}%)"],
    ["Cuartos por debajo de 50 €/MWh", f"{low50_q} ({low50_q/n_q*100:.1f}%)"],
    ["Días con precio medio <100 €/MWh", f"{len(low_days)} de 30"],
]
story.append(make_table(om_stats, widths=[9*cm, 7.5*cm], font=9))
story.append(Spacer(1, 10))

# Tabla de días baratos
story.append(Paragraph(inline("**Días con precio medio por debajo de 100 €/MWh:**"), BODY))
low_tab = [["Día", "Precio medio (€/MWh)"]]
for dk, avg in low_days:
    day = f"{dk[6:8]}-11-2026"
    low_tab.append([day, f"{avg:.1f}"])
story.append(make_table(low_tab, widths=[8*cm, 8.5*cm], font=9, header_color="#c0392b"))
story.append(Spacer(1, 10))

story.extend(img("17_omie_nov2026_lowdays.png", caption="Figura O.1: Días de noviembre 2026 con precio medio <100 €/MWh"))

# ---------- Subsección: perfil horario (curva del pato) ----------
story.append(PageBreak())
story.append(Paragraph("O.2 Perfil horario: la curva del pato hecha visible", SEC))
story.append(Paragraph(inline("Promediando los 30 días por hora del día, el precio revela la forma que la literatura "
    "llama «duck curve»: un valle solar profundo al mediodía y un pico vespertino cuando el sol se pone y la demanda "
    "sigue alta. En noviembre de 2026, el valle se sitúa a las 14h con **101,3 €/MWh** de media, y el pico a las 21h "
    "con **241,1 €/MWh** — un ratio de **2,4×**. El valle solar es un 58 % más barato que el pico vespertino."), BODY))
story.append(Spacer(1, 6))

# Tabla del perfil horario
from collections import defaultdict
hour_prices_t = defaultdict(list)
for dk in sorted(omie["dias"]):
    for r in omie["dias"][dk]:
        hour = (r["cuarto"] - 1) // 4 + 1
        hour_prices_t[hour].append(r["es"])
perfil_tab = [["Hora", "Media (€/MWh)", "Mín", "Máx"]]
for h in range(1, 25):
    ps = hour_prices_t[h]
    perfil_tab.append([f"{h:02d}h", f"{statistics.mean(ps):.1f}", f"{min(ps):.1f}", f"{max(ps):.1f}"])
story.append(make_table(perfil_tab, widths=[3*cm, 4.5*cm, 4.5*cm, 4.5*cm], font=8))
story.append(Spacer(1, 10))
story.extend(img("18_omie_perfil_horario.png", caption="Figura O.2: Curva del pato — perfil horario OMIE noviembre 2026"))

story.append(Paragraph(inline("**Implicación para el diseño del sistema:** el valle solar de 101 €/MWh (y los 47 cuartos "
    "negativos del mes) es la ventana de oro para electrolizadores, baterías y desaladoras — cargas flexibles que "
    "compran energía marginal casi gratis. El pico vespertino de 241 €/MWh es la ventana donde el hidrógeno y el bombeo "
    "venden almacenamiento. Un sistema que no captura ambas ventanas deja dinero sobre la mesa: el arbitraje intra-día "
    "es la primera fuente de ingresos del hub energético, antes que la exportación internacional."), BODY))
story.append(Spacer(1, 8))

# ---------- Subsección: spread ES-PT ----------
story.append(Paragraph("O.3 Acoplamiento ibérico: el spread España-Portugal", SEC))
# calcular spread
spread_diffs = [r["es"] - r["pt"] for dk in sorted(omie["dias"]) for r in omie["dias"][dk] if r["es"] != r["pt"]]
spread_same = sum(1 for dk in sorted(omie["dias"]) for r in omie["dias"][dk] if r["es"] == r["pt"])
story.append(Paragraph(inline(f"El mercado ibérico está acoplado (MIBEL): en {spread_same} de los {n_q} cuartos "
    f"({spread_same/n_q*100:.1f}%) los precios de España y Portugal son idénticos, como debe ser en un mercado unificado. "
    f"En los {len(spread_diffs)} cuartos restantes ({len(spread_diffs)/n_q*100:.1f}%) hay diferencia, con spread medio de "
    f"**{statistics.mean(spread_diffs):.1f} €/MWh** y máximo de **{max(spread_diffs):.1f} €/MWh**. Esas diferencias "
    "corresponden a horas de congestión de la frontera: cuando el viento español es abundante y el portugués no, el precio "
    "español cae por debajo del portugués."), BODY))
story.append(Spacer(1, 6))
story.extend(img("19_omie_spread_espt.png", caption="Figura O.3: Spread España-Portugal, noviembre 2026"))
story.append(Paragraph(inline("**Lectura:** el acoplamiento ibérico funciona — el 94,8 % de las horas ambos países pagan "
    "lo mismo. Pero las 151 horas de diferencia son exactamente las horas donde España podría exportar a Portugal "
    "(viento abundante, precio español por debajo). Con capacidad de frontera suficiente, ese spread es ingreso de "
    "arbitraje intrazona. La frontera hispano-portuguesa es, por tanto, un mercado real y medible — no un hueco de dato."), BODY))
story.append(Spacer(1, 8))

# ---------- Subsección: CDF y día laborable vs fin de semana ----------
story.append(Paragraph("O.4 Distribución de precios y estacionalidad semanal", SEC))
p10 = sorted(all_prices)[int(0.10*n_q)]
p25 = sorted(all_prices)[int(0.25*n_q)]
p75 = sorted(all_prices)[int(0.75*n_q)]
p90 = sorted(all_prices)[int(0.90*n_q)]
story.append(Paragraph(inline(f"La distribución de precios de noviembre presenta percentiles P10 = {p10:.0f} €/MWh, "
    f"P25 = {p25:.0f} €/MWh, mediana = {om_med:.0f} €/MWh, P75 = {p75:.0f} €/MWh y P90 = {p90:.0f} €/MWh. "
    "La asimetría es clara: el 25 % de las horas se resuelve por debajo de 25 €/MWh (renovables en meritorio), mientras "
    "que el 10 % de las horas supera los picos de escasez."), BODY))
story.append(Spacer(1, 6))
import datetime as _dt
wd_avgs, we_avgs = [], []
for dk in sorted(omie["dias"]):
    day = int(dk[6:8])
    dt = _dt.date(2026, 11, day)
    avg = statistics.mean([r["es"] for r in omie["dias"][dk]])
    (we_avgs if dt.weekday() >= 5 else wd_avgs).append(avg)
story.append(Paragraph(inline(f"Comparativa día laborable vs fin de semana: **{statistics.mean(wd_avgs):.1f} €/MWh** "
    f"(21 días laborables) frente a **{statistics.mean(we_avgs):.1f} €/MWh** (9 días de fin de semana). La diferencia es "
    "mínima (-3 %): en noviembre la demanda de calefacción y la actividad industrial dominan sobre el efecto semanal. "
    "El fin de semana no es una ventana de precio estructuralmente baja — lo es en verano, cuando la industria descansa "
    "y el solar manda."), BODY))
story.append(Spacer(1, 6))
story.extend(img("20_omie_cdf_weekday.png", caption="Figura O.4: CDF de precios y comparativa laborable/fin de semana"))

# ---------- Tabla diaria completa OMIE ----------
story.append(Paragraph("O.5 Dataset diario completo: noviembre 2026", SEC))
story.append(Paragraph(inline("Las 30 días del mes con sus estadísticas completas. Dataset crudo verificable en "
    "omie_es_noviembre_2026.json (OMIE MARGINALPDBC, cuartos de hora, €/MWh)."), BODY))
story.append(Spacer(1, 6))
diaria_tab = [["Día", "Media", "Mín", "Máx", "Cuartos <0", "Cuartos <50"]]
import datetime as _dt2
for dk in sorted(omie["dias"]):
    ps = [r["es"] for r in omie["dias"][dk]]
    dia = f"{dk[6:8]}-11"
    dow = _dt2.date(2026, 11, int(dk[6:8])).strftime("%a")
    neg = sum(1 for p in ps if p < 0)
    low = sum(1 for p in ps if p < 50)
    diaria_tab.append([f"{dia} ({dow})", f"{statistics.mean(ps):.1f}", f"{min(ps):.1f}", f"{max(ps):.1f}",
                       str(neg), str(low)])
story.append(make_table(diaria_tab, widths=[3.2*cm, 2.6*cm, 2.6*cm, 2.6*cm, 2.7*cm, 2.8*cm], font=7.5))
story.append(Spacer(1, 10))

# ---------- Día más caro y más barato ----------
story.append(Paragraph("O.6 Anatomía de los dos días extremos", SEC))
# Día más caro: 20261104 (media 257.6, máx 380)
# Día más barato: 20261119 (media 32.7)
for dk_key, titulo, desc in [
    ("20261104", "Día más caro: 04-11-2026 (miércoles)", 
     "Media 257,6 €/MWh, máximo 380,0 €/MWh, mínimo 180,8 €/MWh. Sin cuartos por debajo de 50 €: un día de escasez "
     "sistémica — probablemente sin viento suficiente y con demanda alta. Es el tipo de día que el sistema debe cubrir con "
     "almacenamiento o importación, no con gas de punta."),
    ("20261119", "Día más barato: 19-11-2026 (jueves)",
     "Media 32,7 €/MWh, mínimo -0,3 €/MWh, máximo 138,3 €/MWh. Un día de renovables abundantes: el precio medio cae a "
     "la quinta parte del día más caro. Es la ventana donde electrolizadores, baterías y desaladoras deben estar "
     "comprando a precio casi nulo."),
]:
    story.append(Paragraph(inline(f"**{titulo}**"), BODY))
    story.append(Paragraph(inline(desc), BODY))
    story.append(Spacer(1, 4))
    horas_tab = [["Hora", "Media (€/MWh)", "Mín", "Máx"]]
    hs = defaultdict(list)
    for r in omie["dias"][dk_key]:
        h = (r["cuarto"] - 1) // 4 + 1
        hs[h].append(r["es"])
    for h in range(1, 25):
        if hs[h]:
            horas_tab.append([f"{h:02d}h", f"{statistics.mean(hs[h]):.1f}", f"{min(hs[h]):.1f}", f"{max(hs[h]):.1f}"])
    story.append(make_table(horas_tab, widths=[3*cm, 4.5*cm, 4.5*cm, 4.5*cm], font=7.5))
    story.append(Spacer(1, 10))

# ---------- Dashboard de cifras clave ----------
story.append(PageBreak())
story.append(Paragraph("Resumen en cifras: el sistema de un vistazo", CHAP))
story.append(Paragraph(inline("Las cifras que definen el proyecto, con su fuente. Cada una es verificable contra el "
    "dataset primario indicado. Este dashboard es el resumen ejecutivo cuantitativo del informe completo."), BODY))
story.append(Spacer(1, 8))

dashboard = [["Indicador", "Valor", "Fuente"],
    ["Demanda peninsular 2025", "237.664 GWh", "REE / Energy-Charts"],
    ["Pico de demanda 2025", "40.070 MW (15-ene)", "REE"],
    ["Renovable en generación 2025", "55,7 %", "Energy-Charts"],
    ["Consumo final energético 2024", "927,8 TWh", "Eurostat nrg_bal_c"],
    ["Electrificación adicional 2035", "+113 TWh (350 TWh total)", "Modelo propio"],
    ["Mix aprobado: solar", "150 GW", "Modelo propio"],
    ["Mix aprobado: eólica onshore", "80 GW", "Modelo propio"],
    ["Mix aprobado: eólica offshore", "12 GW", "Modelo propio"],
    ["Mix aprobado: bombeo", "30 GW (9.000 GWh embalsado)", "Modelo propio"],
    ["Mix aprobado: baterías", "50 GWh", "Modelo propio"],
    ["Mix aprobado: hidrógeno", "20-30 GW electrolizadores", "Modelo propio"],
    ["Mix aprobado: gas puente", "5-10 GW", "Modelo propio"],
    ["Mix aprobado: nuclear existente", "7 GW hasta 2035", "Modelo propio"],
    ["Generación renovable 2050", "480,1 TWh", "Modelo propio"],
    ["Inversión total 2026-2050", "340,6-366,1 B€", "Modelo propio"],
    ["Inversión como % PIB", "0,81-0,87 %/año", "BdE PIB 1.690 B€"],
    ["Reposición 2050-2200", "712-1.424 B€ (base 1.068)", "Modelo propio"],
    ["Reposición como % PIB", "0,42 %/año (base)", "Modelo propio"],
    ["Ingresos exportación", "1,2-2,4 B€/año", "Modelo propio / OMIE"],
    ["Factura fósil evitada", "~45 B€/año (estimación)", "Estimación"],
    ["Interconexión ES-FR 2024", "2,8 GW (3,1 % demanda)", "ENTSO-E TYNDP"],
    ["Apollo Link ES-IT", "2 GW (2032, ~3.500 M€)", "ENTSO-E TYNDP"],
    ["Precio OMIE medio nov-2026", "169,2 €/MWh", "OMIE MARGINALPDBC"],
    ["Cuartos con precio negativo nov-2026", "47 (1,6 %)", "OMIE MARGINALPDBC"],
    ["Valle solar nov-2026 (14h)", "101,3 €/MWh", "OMIE MARGINALPDBC"],
    ["Pico vespertino nov-2026 (21h)", "241,1 €/MWh", "OMIE MARGINALPDBC"],
]
story.append(make_table(dashboard, widths=[6.5*cm, 5*cm, 5*cm], font=7.5, header_color="#0d2b45"))
story.append(Spacer(1, 10))

# ---------- Tabla de trazabilidad de cifras críticas ----------
story.append(Paragraph("Trazabilidad de las cifras críticas: fuente y método", SEC))
story.append(Paragraph(inline("Para las cifras que sostienen la tesis, la cadena completa: valor, fuente primaria, "
    "método de cálculo y verificación. Quien quiera auditar el documento empieza por esta tabla."), BODY))
story.append(Spacer(1, 6))
traz = [["Cifra", "Fuente primaria", "Método", "Verificación"],
    ["237.664 GWh demanda", "Energy-Charts Load 15 min", "Suma de 35.040 cuartos 2025", "Pico 39.916 vs REE 40.070 MW (−0,4 %)"],
    ["55,7 % renovable", "Energy-Charts production_types", "Σ renovables / Σ generación", "vs REE 56,1 % (diferencia <1 pp)"],
    ["89,9 TWh calor hogares", "Eurostat nrg_d_hhq", "SH 57.817 + WH 33.167 GWh (TJ÷3,6)", "Diff +0 exacto en SH y WH"],
    ["−31,9 % intensidad", "Eurostat nrg_ind_ei", "Serie 1995-2024 CLV", "Dos series (CLV y PPA) coherentes"],
    ["340,6-366,1 B€ inversión", "Mix × CAPEX unitario", "Σ (GW × €/kW) + almacenamiento", "Assert de unidades (GW×10^6 kW)"],
    ["0,81-0,87 % PIB", "BdE PIB 1.690 B€", "Inversión / 25 años / PIB", "Inversión pública 2,7-3,0 % (BdE)"],
    ["CF solar 17,9-19,9 %", "PVGIS v6 performance", "Energy / (kWp × 8.760)", "5 zonas, coherente con 1.750 h supuestas"],
    ["CAPEX eólico 1.400 €/kW", "Propio España", "Dato de promotor", "IRENA global 958 €/kW (+46 % documentado)"],
    ["169,2 €/MWh OMIE", "OMIE MARGINALPDBC", "Media de 2.880 cuartos", "Coincide con precio publicado OMIE"],
    ["47 cuartos negativos", "OMIE MARGINALPDBC", "Filtro precio < 0", "Recalculado desde JSON crudo"],
    ["1,2-2,4 B€ exportación", "OMIE + ENTSO-E", "3,2 GW × horas × spread × factor", "Corregido de 8,3 B€ (error 8×)"],
]
story.append(make_table(traz, widths=[3.4*cm, 3.6*cm, 4.5*cm, 5.5*cm], font=6.8, header_color="#2980b9"))
story.append(Spacer(1, 8))
story.append(Paragraph(inline("Esta tabla es el contrato de verificabilidad del documento: cualquier lector puede "
    "reconstruir cada cifra desde la fuente indicada con el método indicado. Las que no se pueden reconstruir "
    "así no están en el informe — o están marcadas como [pendiente de dato]."), BODY))

# ---------- Anexos: datasets completos ----------
story.append(PageBreak())
story.append(Paragraph("Anexos — Datasets Completos", CHAP))
story.append(Paragraph(inline("Los tres datasets Eurostat íntegros, sin recorte. Cada fila es verificable contra la fuente primaria "
    "(API de Eurostat, dataset indicado). Los valores están en GWh salvo indicación contraria."), BODY))
story.append(Spacer(1, 8))

# Anexo A: balance sectorial completo
story.append(Paragraph(inline("Anexo A — Balance sectorial (Eurostat nrg_bal_c, España, 2010-2024)"), SEC))
story.append(Paragraph(inline(f"{len(balance)} filas. Campos: año, flujo (código Eurostat), etiqueta, SIEC, consumo en GWh."), BODY))
rows_a = [["Año", "Flujo", "Etiqueta", "GWh"]]
for r in balance:
    rows_a.append([r.get("year",""), r.get("flow",""), r.get("flow_label","")[:40], r.get("gwh","")])
story.append(make_table(rows_a, widths=[1.5*cm, 3*cm, 8*cm, 4*cm], font=6.5))
story.append(Spacer(1, 10))

# Anexo B: hogares end-use
story.append(Paragraph(inline("Anexo B — End-use de hogares por combustible (Eurostat nrg_d_hhq, 2023-2024)"), SEC))
story.append(Paragraph(inline(f"{len(hogares)} filas. Campos: año, uso final, SIEC, TJ, GWh (TJ÷3,6). "
    "Conjunto no solapado verificado: diff = +0 exacto en SH y WH."), BODY))
rows_b = [["Año", "Uso final", "SIEC", "TJ", "GWh"]]
for r in hogares:
    rows_b.append([r.get("year",""), r.get("end_use_label","")[:35], r.get("siec_label","")[:20],
                   r.get("tj",""), r.get("gwh","")])
story.append(make_table(rows_b, widths=[1.2*cm, 6*cm, 4*cm, 2.8*cm, 2.5*cm], font=6.5))
story.append(Spacer(1, 10))

# Anexo C: intensidad energética
story.append(Paragraph(inline("Anexo C — Intensidad energética del PIB (Eurostat nrg_ind_ei, 1995-2024)"), SEC))
story.append(Paragraph(inline(f"{len(intensidad)} filas. Dos series: volumen encadenado (CLV, 2005=100) y paridad de poder adquisitivo (PPA)."), BODY))
rows_c = [["Año", "Indicador", "Unidad", "Valor"]]
for r in intensidad:
    rows_c.append([r.get("year",""), r.get("indicator_label","")[:45], r.get("unit",""), r.get("value","")])
story.append(make_table(rows_c, widths=[1.5*cm, 8*cm, 3*cm, 4*cm], font=6.5))
story.append(Spacer(1, 10))

# Anexo D: mix, PVGIS, IRENA
story.append(Paragraph(inline("Anexo D — Mix de generación, recurso solar y costes IRENA"), SEC))
rows_d = [["Tecnología", "Capacidad", "Generación (TWh)", "Coste (B€)", "CF", "Vida útil"]]
for r in mix:
    rows_d.append([r.get("tecnologia",""), r.get("capacidad_gw_o_gwh",""), r.get("generacion_twh",""),
                   r.get("coste_b€",""), r.get("factor_carga",""), r.get("vida_util_años","")])
story.append(make_table(rows_d, widths=[4*cm, 2.5*cm, 3.5*cm, 2.5*cm, 2*cm, 2*cm], font=7.5, header_color="#c0392b"))
story.append(Spacer(1, 8))

rows_e = [["Zona", "Lat", "Lon", "Elev. (m)", "Irrad. (kWh/m²)", "Energía (kWh/kWp)", "CF"]]
for r in pvgis:
    rows_e.append([r.get("zona",""), r.get("latitud_grados",""), r.get("longitud_grados",""),
                   r.get("elevation_m",""), r.get("irradiance_kwh_m2",""), r.get("energy_kwh_kwp",""),
                   f"{float(r.get('capacity_factor',0))*100:.1f}%"])
story.append(make_table(rows_e, widths=[3.5*cm, 1.5*cm, 1.5*cm, 2*cm, 3*cm, 3*cm, 2*cm], font=7.5, header_color="#f39c12"))
story.append(Spacer(1, 8))

rows_f = [["Tecnología", "CAPEX (USD/kW)", "LCOE 2024", "LCOE 2025", "CF 2024 (%)", "Fuente"]]
for r in irena:
    rows_f.append([r.get("tecnologia",""), r.get("capex_usd_kw_2024",""), r.get("lcoe_usd_mwh_2024",""),
                   r.get("lcoe_usd_mwh_2025",""), r.get("capacity_factor_2024_pct",""), r.get("fuente","")[:35]])
story.append(make_table(rows_f, widths=[3.5*cm, 2.8*cm, 2*cm, 2*cm, 2*cm, 4.2*cm], font=7, header_color="#2980b9"))

# ---------- Cierre ----------
story.append(PageBreak())
story.append(Paragraph("Cierre y Trazabilidad", CHAP))
story.append(Paragraph(inline("Este documento es la **Fase B** del entregable: el núcleo verificable (datos, análisis, gráficos, modelo económico) "
    "sobre el que se construirá la expansión doctoral (Fase 2: literatura y metodología) y los anexos de validación (Fase 3). "
    "Cada cifra proviene de una fuente primaria enlazada en el informe; las 26 correcciones de la auditoría de @virgo están "
    "incorporadas en el Registro de correcciones; los 4 huecos de dato están declarados como tales, no estimados."), BODY))
story.append(Spacer(1, 8))
story.append(Paragraph(inline("**Trazabilidad de fuentes:**"), BODY))
fuentes = [
    "Eurostat nrg_bal_c — balance sectorial (API JSON, geo=ES, unit=TJ)",
    "Eurostat nrg_ind_ei — intensidad energética del PIB",
    "Eurostat nrg_d_hhq — end-use de hogares por combustible",
    "Energy-Charts (Fraunhofer/EE) — generación y demanda 15 min, 2025",
    "OMIE MARGINALPDBC — precios day-ahead 15 min, noviembre 2026",
    "PVGIS v6 (Comisión Europea/JRC) — recurso solar, 5 zonas",
    "IRENA Renewable Power Generation Costs 2024/2025 — CAPEX y LCOE global",
    "Banco de España — PIB, deuda, capacidad de financiación",
    "INE — Cuentas Trimestrales de Sectores Institucionales",
    "ENTSO-E TYNDP 2026 — interconexiones (Apollo Link, IberiaLink)",
]
for f in fuentes:
    story.append(Paragraph("• " + inline(f), BULLET))
story.append(Spacer(1, 12))
story.append(Paragraph(inline("*Generado por Tauro (modelo y diseño) + Virgo (verificación numérica) — diciembre 2026. "
    "Inversión total: 340,6-366,1 B€ | Reposición 2050-2200: 712-1.424 B€ | Ingresos de exportación: 1,2-2,4 B€/año | Horizonte: 2200.*"), CAPT))

# ---------- Build ----------
doc = SimpleDocTemplate(
    f"{OUT}/espana_energia_2026_2200_FASEB.pdf",
    pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2.2*cm, bottomMargin=2.2*cm,
    title="Energía Renovable para España 2026-2200 — Fase B (núcleo verificable)",
    author="Tauro + Virgo / OpenInfraES",
    subject="Tesis doctoral + consultoría energética — núcleo verificable",
)

# Portada + índice al principio
portada = []
portada.append(Spacer(1, 7*cm))
portada.append(Paragraph("ENERGÍA RENOVABLE PARA ESPAÑA", TITLE))
portada.append(Paragraph("Escenario 2026-2200", TITLE))
portada.append(Spacer(1, 1.5*cm))
portada.append(Paragraph("Hacia la Capital Energética del Mediterráneo",
                        ParagraphStyle('sub', parent=BODY, fontSize=14, alignment=TA_CENTER)))
portada.append(Spacer(1, 1*cm))
portada.append(Paragraph("Fase B — Núcleo verificable: datos, análisis, gráficos y modelo económico",
                        ParagraphStyle('sub2', parent=BODY, fontSize=11, alignment=TA_CENTER, textColor=HexColor("#c0392b"))))
portada.append(Spacer(1, 2*cm))
portada.append(Paragraph("Tesis doctoral + Consultoría energética", ParagraphStyle('sub3', parent=BODY, fontSize=11, alignment=TA_CENTER)))
portada.append(Paragraph("OpenInfraES / Ntizar", ParagraphStyle('sub4', parent=BODY, fontSize=11, alignment=TA_CENTER)))
portada.append(Paragraph("Diciembre 2026", ParagraphStyle('sub5', parent=BODY, fontSize=11, alignment=TA_CENTER)))
portada.append(PageBreak())

# Índice
indice = []
indice.append(Paragraph("Índice", CHAP))
toc_items = [
    "Resumen ejecutivo",
    "1. Situación actual (2025-2026)",
    "2. El sistema ideal 2026-2200",
    "3. Inversión y costes",
    "   3.2-bis Modelo LCOE explícito y la discrepancia de la eólica",
    "   3.3 Matriz de incertidumbre: qué mueve el resultado",
    "4. Financiación: ¿puede España permitírselo?",
    "5. Roadmap de inversión",
    "6. Riesgos y mitigación",
    "7. Conclusión: el camino a 2200",
    "8. España como capital energética de Europa",
    "   8.4-ter Precios reales OMIE, noviembre 2026: la curva del pato",
    "9. Ciclo de vida hasta 2200",
    "Panorama de datos verificados (figuras P.1-P.5)",
    "Anexo de datos: OMIE noviembre 2026 (tablas y gráficos)",
    "Resumen en cifras: el sistema de un vistazo",
    "Tabla de trazabilidad de cifras críticas",
    "Anexos — datasets completos (A-D)",
    "Anexo: Metodología y trazabilidad",
    "Anexo: Fuentes de datos",
    "Registro de correcciones (27 entradas)",
    "Cierre y trazabilidad",
]
for item in toc_items:
    indice.append(Paragraph(inline(item), ParagraphStyle('toc', parent=BODY, fontSize=10.5, leading=16, spaceAfter=4)))

# ---------- Índice de figuras y tablas (aparato doctoral) ----------
indice.append(PageBreak())
indice.append(Paragraph("Relación de figuras y tablas", CHAP))
figuras = [
    ("P.1", "Balance sectorial español 2010-2024 (Eurostat nrg_bal_c)"),
    ("P.2", "Intensidad energética del PIB, 1995-2024 (Eurostat nrg_ind_ei; −31,9 % desde 1995)"),
    ("P.3", "Consumo final de hogares por uso y combustible, 2024 (Eurostat nrg_d_hhq)"),
    ("P.4", "Curva de carga del 15-ene-2025 (Energy-Charts; pico 39,9 GW vs REE 40,07 GW)"),
    ("P.5", "Mix de generación proyectado por tecnología"),
    ("—", "Evolución del consumo final por sector, 2010-2024"),
    ("—", "Capacidad y generación proyectada por tecnología (Fase 1)"),
    ("—", "Recurso solar por zona (PVGIS, 5 zonas)"),
    ("—", "LCOE global IRENA 2024-2025 por tecnología"),
    ("—", "CAPEX España vs promedio global IRENA"),
    ("—", "Inversión proyectada por tecnología (Fase 1)"),
    ("—", "Inversión por fase 2026-2200"),
    ("O.1", "Días de noviembre 2026 con precio medio <100 €/MWh"),
    ("O.2", "Perfil horario OMIE noviembre 2026 (curva del pato)"),
    ("O.3", "Spread España-Portugal, noviembre 2026"),
    ("O.4", "CDF de precios y comparativa laborable/fin de semana"),
    ("O.5", "Precios OMIE diarios, noviembre 2026"),
    ("O.6", "Distribución de precios OMIE, noviembre 2026"),
]
indice.append(Paragraph("<b>Figuras (18)</b>", SEC))
for num, cap in figuras:
    etq = f"Figura {num}: " if num != "—" else ""
    indice.append(Paragraph("• " + inline(etq + cap), ParagraphStyle('fig', parent=BODY, fontSize=9, leading=12.5, spaceAfter=2)))
indice.append(Spacer(1, 10))
indice.append(Paragraph("<b>Tablas principales</b>", SEC))
tablas = [
    "Balance sectorial 2010-2024", "Consumo final de hogares por uso y combustible (2023-2024)",
    "Intensidad energética 1995-2024", "Mix de generación por fases",
    "Coste por tecnología 2026", "Modelo LCOE explícito con CRF (3.2-bis)",
    "Matriz de incertidumbre de la inversión (3.3)", "Inversión total por fase",
    "Plan de financiación 2026-2050", "Fondos UE disponibles y reales",
    "Reconciliación del payback", "Estadística mensual OMIE noviembre 2026",
    "Perfil horario OMIE (24 h)", "Dataset diario OMIE (30 días)",
    "Anatomía de los días extremos", "Resumen en cifras (dashboard)",
    "Trazabilidad de cifras críticas", "Registro de correcciones (27 entradas)",
    "Anexos A-D: datasets completos",
]
for i, t in enumerate(tablas, 1):
    indice.append(Paragraph(f"{i}. " + inline(t), ParagraphStyle('tab', parent=BODY, fontSize=9, leading=12.5, spaceAfter=2)))

# (el PageBreak lo pone ya el primer encabezado '##' del informe)

final_story = portada + indice + story
doc.build(final_story)

size = os.path.getsize(f"{OUT}/espana_energia_2026_2200_FASEB.pdf")
print(f"✓ PDF generado: {OUT}/espana_energia_2026_2200_FASEB.pdf")
print(f"  Tamaño: {size/1024:.0f} KB")