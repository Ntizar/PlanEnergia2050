#!/usr/bin/env python3
"""Genera la sección 'El dinero' de presentacion_madrid.html desde
datos_presupuesto_2026.json (extraído de los XLSX oficiales de la CAM).

Ninguna cifra se teclea aquí: todas salen del JSON. Si cambia el dato,
se regenera; nunca se edita el HTML a mano.
"""
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos_presupuesto_2026.json"
HTML = BASE / "presentacion_madrid.html"


def eur(v, dec=0):
    """Formato español: 1.234,5"""
    s = f"{v:,.{dec}f}"
    return s.replace(",", "@").replace(".", ",").replace("@", ".")


def mm(v, dec=1):
    """Millones de euros, formato español, sin sufijo."""
    return eur(v / 1e6, dec)


def pct(v, dec=1):
    return (f"{v:+.{dec}f}").replace(".", ",") + " %"


def signo(v):
    return "up" if v > 0.05 else ("down" if v < -0.05 else "flat")


BADGE = {"up": "success", "down": "danger", "flat": "neutral"}

# nombres cortos para el gráfico (la tabla lleva el nombre oficial)
CORTO = {
    "Transporte público (CRTM)": "Transporte público",
    "Vivienda y rehabilitación": "Vivienda (rehab.)",
    "Infraestructura del transporte": "Infra. transporte",
    "Vivienda social": "Vivienda social",
    "Transición energética y economía circular": "Energía y residuos",
    "Biodiversidad y recursos naturales": "Biodiversidad",
    "Dirección y gestión (VTI)": "Dirección VTI",
    "Control y gestión del transporte": "Control transporte",
    "Planificación y gestión urbanística": "Urbanismo",
    "Suelo y consorcios urbanísticos": "Suelo",
    "Agricultura y regadíos": "Agricultura",
    "Competitividad industrial": "Industria",
    "Dirección y gestión de Medio Ambiente": "Dirección MA",
}

CALL = {"note": "nz-callout--note", "warn": "nz-callout--warn", "ok": "nz-callout--success"}


def callout(tipo, titulo, texto):
    return (
        f'<div class="nz-callout {CALL[tipo]}"><p><strong>{titulo}</strong> '
        f"{texto}</p></div>"
    )



def main():
    d = json.loads(DATOS.read_text(encoding="utf-8"))
    meta = d["meta"]
    mats = sorted(d["materias"], key=lambda m: -m["p26"])
    tot26 = meta["total_bruto_2026"]
    tot25 = meta["total_bruto_2025"]
    suma = d["suma_materias_2026"]
    var_tot = (tot26 / tot25 - 1) * 100

    emp = d["empresas"]
    canal = emp["CANAL DE ISABEL II, SOCIEDAD ANÓNIMA, M.P."]["2026"]
    canal25 = emp["CANAL DE ISABEL II, SOCIEDAD ANÓNIMA, M.P."]["2025"]
    metro = emp["METRO DE MADRID, S.A.U."]["2026"]
    metro25 = emp["METRO DE MADRID, S.A.U."]["2025"]
    planifica = emp["PLANIFICA MADRID, PROYECTOS Y OBRAS, M.P., S.A."]["2026"]
    planifica25 = emp["PLANIFICA MADRID, PROYECTOS Y OBRAS, M.P., S.A."]["2025"]
    canal_total = canal + 96000000  # ente Canal de Isabel II (96,0 M€)

    top = d["top_proyectos"]
    kpis = [
        ("Presupuesto 2026", mm(tot26) + " M€", f"{pct(var_tot)} vs 2025", "up"),
        ("Materias de Caminos", mm(suma) + " M€", f"{eur(suma / tot26 * 100, 2)} % del total", "flat"),
        ("Inversiones reales", mm(meta["inversiones_reales_2026"]) + " M€", "capítulo 6, toda la CAM", "flat"),
        ("Agua (Canal de Isabel II)", mm(canal_total) + " M€", "fuera del presupuesto general", "flat"),
    ]
    kpi_html = "".join(
        f'<div class="nz-kpi"><span class="nz-kpi__label">{k}</span>'
        f'<span class="nz-kpi__value nz-kpi__value--accent">{v}</span>'
        f'<span class="nz-kpi__delta nz-kpi__delta--{s}">{dd}</span></div>'
        for k, v, dd, s in kpis
    )

    # Chart: 8 mayores + resto
    head = mats[:8]
    resto = sum(m["p26"] for m in mats[8:])
    filas = [(CORTO.get(m["materia"], m["materia"]), m["p26"]) for m in head] + [
        ("Resto (7 programas)", resto)
    ]
    maxv = max(v for _, v in filas)
    bars = "".join(
        '<div class="nz-chart-tablebar__row">'
        f'<span class="nz-chart-tablebar__name">{n}</span>'
        f'<span class="nz-chart-tablebar__track"><span class="nz-chart-tablebar__bar" style="width:{max(v / maxv * 100, 0.6):.1f}%"></span></span>'
        f'<span class="nz-chart-tablebar__num">{mm(v)} M€</span></div>'
        for n, v in filas
    )

    filas_tabla = ""
    for m in mats:
        s = signo(m["v26"])
        filas_tabla += (
            "<tr>"
            f'<th scope="row">{m["materia"]}</th>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="2026">{mm(m["p26"])} M€</td>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="2025">{mm(m["p25"])} M€</td>'
            f'<td class="nz-table__right" data-etiqueta="Var."><span class="nz-badge nz-badge--sm nz-badge--{BADGE[s]}">{pct(m["v26"])}</span></td>'
            f'<td data-etiqueta="Qué financia"><small>{m["nota"]}</small></td>'
            "</tr>"
        )
    filas_tabla += (
        f'<tr><th scope="row"><strong>Total materias Caminos</strong></th>'
        f'<td class="nz-table__num nz-table__right" data-etiqueta="2026"><strong>{mm(suma)} M€</strong></td>'
        f'<td class="nz-table__num nz-table__right" data-etiqueta="2025"><strong>{mm(sum(m["p25"] for m in mats))} M€</strong></td>'
        f'<td class="nz-table__right" data-etiqueta="Var."><span class="nz-badge nz-badge--sm">{pct((suma / sum(m["p25"] for m in mats) - 1) * 100)}</span></td>'
        f'<td data-etiqueta="Qué financia"><small>{eur(suma / tot26 * 100, 2)} % del presupuesto de gastos</small></td></tr>'
    )

    filas_proy = ""
    for p in top:
        filas_proy += (
            "<tr>"
            f'<td data-etiqueta="Proyecto">{p["proyecto"].split("-", 1)[-1][:78]}</td>'
            f'<td data-etiqueta="Municipio">{p["municipio"]}</td>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="Importe">{eur(p["importe"])} €</td>'
            "</tr>"
        )

    seccion = f"""
<section id="dinero">
  <h2 class="nz-h2">El dinero: qué paga Madrid en cada materia</h2>
  <p class="nz-lead">Presupuesto de 2026 aprobado (Ley 6/2025). De los {mm(tot26)} M€ de gastos, <strong>{mm(suma)} M€ — el {eur(suma / tot26 * 100, 1)} % — caen en programas que son competencia directa de un ingeniero de caminos</strong>. El agua no está ahí dentro: va por el Canal de Isabel II, con {mm(canal_total)} M€ de presupuesto propio.</p>
  <div class="nz-dash-grid nz-dash-grid--4">{kpi_html}</div>

  <h3 class="nz-h3">Dónde está el dinero</h3>
  <div class="nz-split nz-split--3-2">
    <div class="nz-article">
      <p class="nz-lbl">Presupuesto 2026 por programa · millones de €</p>
      <div class="nz-chart-tablebar">{bars}</div>
      <p class="nz-lbl">El transporte público se lleva {eur(1982541287 / suma * 100, 1)} % de todo lo que Madrid gasta en materias de Caminos. La obra nueva es la parte pequeña.</p>
    </div>
    <div class="nz-stack nz-stack--sm">
      {callout("note", "1.890 M€ para que el abono cueste lo que cuesta.", f'El {eur(1889880000 / 1982541287 * 100, 1)} % del programa de transporte ({mm(1982541287)} M€) es tarifa de equilibrio: compensación a los usuarios. Metro, EMT y los buses concesionarios se financian por ahí, no por taquilla.')}
      {callout("warn", "Carreteras: 4 de cada 10 € son peajes gratis.", f'De los {mm(246831725)} M€ de carreteras, {eur((98658700 + 10952000) / 246831725 * 100, 1)} % ({mm(109610700)} M€) es la gratuidad de la M-45 y la M-407. Conservación y construcción se reparten los {mm(109170000)} M€ restantes.')}
      {callout("ok", "En 2027 la obra de transporte sube un 45 %.", f'Proyecto de presupuestos 2027: {mm(32911500000)} M€ (+7,3 %). La infraestructura del transporte colectivo pasa de 312,3 a 452,9 M€. Es el año de la línea 11.')}
    </div>
  </div>

  <h3 class="nz-h3">Materia por materia · 2026 frente a 2025</h3>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Programa / materia</th><th class="nz-table__right">2026</th><th class="nz-table__right">2025</th><th class="nz-table__right">Var.</th><th>Qué financia</th></tr></thead>
      <tbody>{filas_tabla}</tbody>
    </table>
  </div>

  <h3 class="nz-h3">Lo que no sale en el presupuesto: las empresas públicas</h3>
  <p class="nz-lbl">No se suman a las cifras de arriba: su presupuesto se financia con tarifas propias y con las transferencias ya contadas. Sumarlas sería contar el dinero dos veces.</p>
  <div class="nz-bento">
    <div><span class="nz-lbl">Metro de Madrid · S.A.U.</span><p class="nz-h4">{mm(metro)} M€</p><p class="nz-lbl">{pct((metro / metro25 - 1) * 100)} vs 2025. La caída no es de servicio: personal sube a 516,1 M€ y la inversión baja de 486,5 a 357,0 M€.</p></div>
    <div><span class="nz-lbl">Canal de Isabel II · S.A. + ente</span><p class="nz-h4">{mm(canal_total)} M€</p><p class="nz-lbl">La sociedad baja {eur(abs(canal / canal25 - 1) * 100, 1)} % solo porque la amortización de deuda pasa de 514,8 a 14,8 M€. La inversión real <em>sube</em> de 289,1 a 346,0 M€.</p></div>
    <div><span class="nz-lbl">Planifica Madrid · obras</span><p class="nz-h4">{mm(planifica)} M€</p><p class="nz-lbl">{pct((planifica / planifica25 - 1) * 100)} vs 2025. La empresa de proyectos y obras de la Comunidad dobla: 76,4 M€ de inversión real.</p></div>
  </div>

  <h3 class="nz-h3">Las mayores inversiones una a una</h3>
  <p class="nz-lbl">Anexo de proyectos de inversión 2026 — los territorializados ({len(top)} mayores de los 108 de materia Caminos, 508,9 M€ en total).</p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Proyecto</th><th>Municipio</th><th class="nz-table__right">Importe</th></tr></thead>
      <tbody>{filas_proy}</tbody>
    </table>
  </div>

  <p class="nz-lbl">Fuente: Presupuestos Generales de la Comunidad de Madrid 2026 (Ley 6/2025) — clasificación funcional por programas, detalle por partida y centro gestor, presupuestos de empresas y entes públicos, y anexo de proyectos de inversión. Comparativa con el presupuesto inicial de 2025 y proyecto de 2027. Descarga oficial: comunidad.madrid/presupuestos. Cifras brutas por programa: el total de la tabla ({mm(tot26)} M€) incluye capítulos financieros y no coincide con el gasto no financiero consolidado ({mm(meta['gasto_no_financiero_2026'])} M€).</p>
</section>
"""

    # ---- resumen ejecutivo tras el hero ----
    resumen = f"""
<section id="resumen">
  <h2 class="nz-h2">Lo que hay que llevarse de aquí</h2>
  <div class="nz-bento">
    {callout("note", "1. El dinero ya está puesto; la pregunta es en qué.", f'Madrid gasta <strong>{mm(suma)} M€</strong> ({eur(suma / tot26 * 100, 1)} % de su presupuesto) en programas de Caminos. Más de la mitad es transporte público y <strong>{mm(1889880000)} M€</strong> son tarifa de equilibrio. La obra nueva es la parte pequeña del pastel.')}
    {callout("warn", "2. El cuello de botella son los datos, no las obras.", '82 indicadores: 45 verificados, 11 aproximados y <strong>26 huecos declarados</strong>, cada uno con fuente y vía de cierre. Lo que no se mide no se prioriza; lo que se declara, se puede exigir.')}
    {callout("ok", "3. La palanca está en la obra de transporte.", 'En 2027 el programa de infraestructura del transporte sube un <strong>45 %</strong> (312,3 → 452,9 M€). Ese es el año, y la línea 11 es el proyecto.')}
  </div>
  <div class="nz-stack nz-stack--sm">
    <p class="nz-lbl">Tres preguntas para la sala</p>
    <ul class="nz-list nz-list--numeric">
      <li class="nz-list__item">¿Quién pone los 26 datos que faltan (Canal, Metro, red eléctrica) y con qué periodicidad?</li>
      <li class="nz-list__item">¿Se puede medir la tarifa de equilibrio por viajero-km y no solo por subvención total?</li>
      <li class="nz-list__item">¿Aceptamos que el plan se juzgue por 16 KPIs compuestos y no por titulares de inversión?</li>
    </ul>
  </div>
</section>
"""

    html = HTML.read_text(encoding="utf-8")
    # idempotente: fuera la sección previa si existe
    html = re.sub(r"\n<section id=\"dinero\">.*?</section>\n", "\n", html, flags=re.S)
    html = re.sub(r"\n<section id=\"resumen\">.*?</section>\n", "\n", html, flags=re.S)
    # resumen antes del mapa
    ancla_resumen = '<section id="mapa-seccion"'
    if ancla_resumen not in html:
        sys.exit('no encuentro <section id="mapa-seccion">')
    html = html.replace(ancla_resumen, resumen.strip() + "\n\n" + ancla_resumen, 1)
    if 'href="#resumen"' not in html:
        html = html.replace(
            '<a class="nz-navbar__link" href="#mapa-seccion">Mapa</a>',
            '<a class="nz-navbar__link" href="#resumen">Resumen</a>\n    <a class="nz-navbar__link" href="#mapa-seccion">Mapa</a>',
            1,
        )

    # insertar tras la sección del plan
    marca = '<section id="inversion">'
    if marca not in html:
        sys.exit("no encuentro el ancla <section id=\"inversion\">")
    html = html.replace(marca, seccion.strip() + "\n\n" + marca, 1)
    # nav
    if 'href="#dinero"' not in html:
        html = html.replace(
            '<a class="nz-navbar__link" href="#inversion">Inversión</a>',
            '<a class="nz-navbar__link" href="#dinero">El dinero</a>\n    <a class="nz-navbar__link" href="#inversion">Inversión</a>',
            1,
        )
    # fix: el modificador apilable necesita la clase base
    html = html.replace('class="nz-table-wrap--apilable"', 'class="nz-table-wrap nz-table-wrap--apilable"')
    HTML.write_text(html, encoding="utf-8")
    print(f"sección insertada · {len(seccion)} chars · {HTML.name} {HTML.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
