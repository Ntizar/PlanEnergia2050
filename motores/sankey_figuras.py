#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sankey_figuras.py — Dibuja los dos Sankey del sistema energético español
(HOY 2024 y 2050 zonal) desde datos/sankey_flows.json.

Sankey dibujado a mano con matplotlib (bandas Bézier + rectángulos de nodo),
paleta Aurora (v10.10.0, resuelta del CDN, ver docs/plan-renovable-2035/aurora_pdf.py),
apaisado 300 dpi. Las importaciones fósiles van resaltadas con su factura (G€, aduanas).

Uso:  python3 motores/sankey_figuras.py
"""
import json, os, textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, PathPatch
from matplotlib.path import Path

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, 'datos', 'sankey_flows.json')
FIGDIR = os.path.join(RAIZ, 'figuras', 'sankey')
os.makedirs(FIGDIR, exist_ok=True)

# ---- Paleta Aurora v10.10.0 (docs/plan-renovable-2035/aurora_pdf.py) ----
AZUL_600 = '#2563eb'; AZUL_700 = '#1350d7'; AZUL_500 = '#417eff'; AZUL_100 = '#dfeaff'
NARANJA_500 = '#f97316'; NARANJA_600 = '#cb5a00'; NARANJA_700 = '#a84900'
NEGRO = '#111827'; GRIS_800 = '#1f2937'; GRIS_700 = '#374151'; GRIS_600 = '#4b5563'
GRIS_500 = '#6b7280'; GRIS_400 = '#9ca3af'; GRIS_200 = '#e5e7eb'; GRIS_100 = '#f3f4f6'; GRIS_50 = '#f9fafb'
ROJO = '#dc2626'; VERDE = '#16a34a'
AMBAR_600 = '#d97706'; AMBAR_700 = '#b45309'; TEAL = '#0d9488'

COLOR_HOY = {
    'petroleo': ROJO, 'gas': NARANJA_600, 'carbon': AMBAR_600,
    'nuclear': AZUL_600, 'renovables': VERDE,
    'transporte': GRIS_500, 'industria': GRIS_500, 'hogares': GRIS_500,
    'servicios': GRIS_500, 'agro_pesca': GRIS_500, 'no_energetico': GRIS_500,
    'perdidas': GRIS_400,
}
LABEL_HOY = {
    'petroleo': 'Petróleo y derivados', 'gas': 'Gas natural', 'carbon': 'Carbón',
    'nuclear': 'Nuclear', 'renovables': 'Renovables',
    'transporte': 'Transporte', 'industria': 'Industria', 'hogares': 'Hogares',
    'servicios': 'Servicios', 'agro_pesca': 'Agro y pesca', 'no_energetico': 'No energético',
    'perdidas': 'Pérdidas de transformación\ny autoconsumo',
}
LABEL_2050 = {
    'generacion': 'Generación renovable\n(eólica · solar · hidro)',
    'industria': 'Industria', 'hogares': 'Hogares', 'transporte': 'Transporte',
    'servicios': 'Servicios', 'agro_pesca': 'Agro y pesca', 'no_energetico': 'No energético',
    'vertido': 'Vertido (curtailment)', 'perdidas': 'Pérdidas y\nalmacenamiento',
}
COLOR_2050 = {
    'generacion': VERDE, 'industria': GRIS_500, 'hogares': GRIS_500, 'transporte': GRIS_500,
    'servicios': GRIS_500, 'agro_pesca': GRIS_500, 'no_energetico': GRIS_500,
    'vertido': AMBAR_600, 'perdidas': GRIS_400,
}


def fmt_es(v, dec=1):
    """Número en formato español: coma decimal, punto para miles.
    ej. 1372.6 -> '1.372,6';  46.3 -> '46,3';  1023 -> '1.023' (dec=0)."""
    s = f'{v:,.{dec}f}'                      # estilo US: 1,372.6
    return s.replace(',', '\x00').replace('.', ',').replace('\x00', '.')


# ---------------------------------------------------------------- geometría Sankey
def _banda(xs, ys0, ys1, xt, yt0, yt1, color, alpha=0.55):
    """Banda Bézier de un flujo: del borde derecho del origen (ys0..ys1) al
    izquierdo del destino (yt0..yt1). ys0/yt0 = arriba, ys1/yt1 = abajo."""
    mx = (xs + xt) / 2.0
    verts = [
        (xs, ys0), (mx, ys0), (mx, yt0), (xt, yt0),   # borde superior
        (xt, yt1), (mx, yt1), (mx, ys1), (xs, ys1),   # borde inferior (vuelta)
        (xs, ys0),
    ]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
             Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    return PathPatch(Path(verts, codes), facecolor=color,
                     edgecolor='none', alpha=alpha, zorder=2)


def dibujar_sankey(nodos, flujos, titulo, subtitulo, archivo, fuente_nota,
                   ancho=16.0, alto=9.0, col_x=(0.24, 0.76), nw=0.020,
                   callouts=None, dpi=300):
    """nodos: {id: {'col':0/1, 'label':str, 'color':hex, 'valor':float}}
    flujos: [{'src':id, 'tgt':id, 'v':float, 'color':hex}]
    callouts: [(x, y, texto, color)] etiquetas destacadas (factura €, etc.)"""
    fig, ax = plt.subplots(figsize=(ancho, alto), dpi=dpi)
    fig.patch.set_facecolor(GRIS_50)
    ax.set_facecolor(GRIS_50)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')

    # --- throughput por nodo ---
    thr = {}
    for nid in nodos:
        inn = sum(f['v'] for f in flujos if f['tgt'] == nid)
        out = sum(f['v'] for f in flujos if f['src'] == nid)
        thr[nid] = max(inn, out, 1e-9)

    # --- agrupar por columna y escalar ---
    cols = {}
    for nid, n in nodos.items():
        cols.setdefault(n['col'], []).append(nid)
    padding = 0.040
    alto_disp = 0.78
    escala = float('inf')
    for c, ids in cols.items():
        total = sum(thr[i] for i in ids)
        disp = alto_disp - padding * (len(ids) - 1)
        escala = min(escala, disp / total)

    # --- posicionar nodos (cent each column vertically) ---
    pos = {}
    for c, ids in cols.items():
        total_h = sum(thr[i] * escala for i in ids) + padding * (len(ids) - 1)
        y = 0.5 + total_h / 2.0   # top
        for nid in ids:
            h = thr[nid] * escala
            pos[nid] = {'x': col_x[c], 'ytop': y, 'ybot': y - h, 'h': h}
            y -= h + padding

    # --- asignar slots de flujo en los bordes ---
    for nid in nodos:
        outs = sorted([f for f in flujos if f['src'] == nid],
                      key=lambda f: -((pos[f['tgt']]['ytop'] + pos[f['tgt']]['ybot']) / 2))
        y = pos[nid]['ytop']
        for f in outs:
            seg = f['v'] * escala
            f['sy0'], f['sy1'] = y, y - seg
            y -= seg
    for nid in nodos:
        ins = sorted([f for f in flujos if f['tgt'] == nid],
                     key=lambda f: -((pos[f['src']]['ytop'] + pos[f['src']]['ybot']) / 2))
        y = pos[nid]['ytop']
        for f in ins:
            seg = f['v'] * escala
            f['ty0'], f['ty1'] = y, y - seg
            y -= seg

    # --- dibujar bandas ---
    xs_src = col_x[0] + nw / 2
    xt_tgt = col_x[1] - nw / 2
    for f in flujos:
        if f['v'] <= 0:
            continue
        ax.add_patch(_banda(xs_src, f['sy0'], f['sy1'], xt_tgt, f['ty0'], f['ty1'],
                            f['color'], alpha=f.get('alpha', 0.55)))

    # --- dibujar nodos + etiquetas ---
    for nid, n in nodos.items():
        p = pos[nid]
        x0 = p['x'] - nw / 2
        ax.add_patch(Rectangle((x0, p['ybot']), nw, p['h'], facecolor=n['color'],
                               edgecolor=NEGRO, linewidth=0.6, zorder=3))
        cy = (p['ytop'] + p['ybot']) / 2
        if n['col'] == 0:
            ax.text(p['x'] - nw / 2 - 0.012, cy, n['label'], ha='right', va='center',
                    fontsize=12.5, color=NEGRO, fontweight='bold', zorder=4, linespacing=1.3)
            ax.text(p['x'] - nw / 2 - 0.012, cy - 0.030, fmt_es(n['valor']) + ' TWh',
                    ha='right', va='center', fontsize=10.5, color=GRIS_600, zorder=4)
        else:
            ax.text(p['x'] + nw / 2 + 0.012, cy, n['label'], ha='left', va='center',
                    fontsize=12.5, color=NEGRO, fontweight='bold', zorder=4, linespacing=1.3)
            ax.text(p['x'] + nw / 2 + 0.012, cy - 0.030, fmt_es(n['valor']) + ' TWh',
                    ha='left', va='center', fontsize=10.5, color=GRIS_600, zorder=4)

    # --- callouts (factura, etc.) ---
    if callouts:
        for (cx, cyy, txt, col, fs) in callouts:
            ax.text(cx, cyy, txt, ha='left', va='center', fontsize=fs, color=col,
                    fontweight='bold', zorder=5, linespacing=1.35,
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                              edgecolor=col, linewidth=1.4, alpha=0.95))

    # --- título, subtítulo, fuente ---
    ax.text(0.5, 0.985, titulo, ha='center', va='top', fontsize=19, color=NEGRO,
            fontweight='bold')
    ax.text(0.5, 0.945, subtitulo, ha='center', va='top', fontsize=11.5, color=GRIS_600,
            linespacing=1.4)
    fuente_wrap = textwrap.fill(fuente_nota, width=200)
    ax.text(0.02, 0.085, fuente_wrap, ha='left', va='top', fontsize=7.8, color=GRIS_500,
            linespacing=1.35)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    fig.savefig(archivo, dpi=dpi, facecolor=GRIS_50)
    plt.close(fig)
    print(f'  -> {archivo}')


# ---------------------------------------------------------------- HOY (2024)
def fig_hoy(d):
    hoy = d['hoy']
    oferta = hoy['oferta_twh']
    demanda = hoy['demanda_twh']
    perdidas = hoy['perdidas_twh']
    fact = hoy['factura_fosil_g']
    mat = hoy['matriz_flujos']

    nodos = {}
    for f in mat['fuentes']:
        nodos[f] = {'col': 0, 'label': LABEL_HOY[f], 'color': COLOR_HOY[f], 'valor': oferta[f]}
    for c in mat['cols']:
        if c == 'perdidas':
            nodos[c] = {'col': 1, 'label': LABEL_HOY[c], 'color': COLOR_HOY[c], 'valor': perdidas}
        else:
            nodos[c] = {'col': 1, 'label': LABEL_HOY[c], 'color': COLOR_HOY[c], 'valor': demanda[c]}

    flujos = []
    nf = mat['fuentes']; nc = mat['cols']
    for i, f in enumerate(nf):
        for j, c in enumerate(nc):
            v = mat['valores'][i][j]
            if v > 0.05:
                flujos.append({'src': f, 'tgt': c, 'v': v, 'color': COLOR_HOY[f]})

    # callouts: factura fósil junto a petróleo y gas
    callouts = [
        (0.30, 0.80, f"Importaciones fósiles 2024\nPetróleo: {fmt_es(fact['petroleo_import_g'])} G€\nGas: {fmt_es(fact['gas_import_g'])} G€\n→ BRUTO {fmt_es(fact['fosil_import_g'])} G€\n→ Balanza NETA {fmt_es(fact['fosil_bal_neto_g'])} G€",
         ROJO, 11.5),
    ]

    titulo = 'El sistema energético español — HOY (2024)'
    subtitulo = (f'Energía primaria {fmt_es(oferta["total"])} TWh (MITECO) · Consumo final {fmt_es(demanda["total"])} TWh · '
                 f'Pérdidas {fmt_es(perdidas)} TWh\n'
                 f'El {100*(oferta["petroleo"]+oferta["gas"])/oferta["total"]:.0f} % de la primaria es petróleo y gas importados')
    fuente = ('Fuentes: Balance Energético de España 2024 (MITECO, ODS oficial) · Factura fósil: Ministerio de Industria, '
              'Comercio y Empresa, Informe Mensual de Comercio Exterior dic-2024 (aduanas) · 1 ktep = 11,63 GWh · '
              'Asignación sectorial esquemática (RAS) sobre agregados MITECO exactos · Petróleo y gas: importaciones brutas; '
              'la balanza neta descuenta las exportaciones de derivados y gas.')
    dibujar_sankey(nodos, flujos, titulo, subtitulo,
                   os.path.join(FIGDIR, 'sankey_hoy_2024.png'), fuente,
                   callouts=callouts)


# ---------------------------------------------------------------- 2050
def fig_2050(d):
    b = d['2050']['bloque']
    gen = d['2050']['generacion_twh']
    dem = d['2050']['demanda_sectorial_twh']
    capex = b['capex_g']; opex = b['opex_g_año']; lcoe = b['lcoe_eur_mwh']; lole = b['lole_h']
    vert = b['vertido_twh']; gen_tot = b['generacion_twh']; perd = b['perdidas_sistema_twh']

    # nodo de generación agregado (con desglose en la etiqueta)
    nodos = {
        'generacion': {'col': 0, 'color': VERDE, 'valor': gen_tot,
                       'label': f'Generación renovable\nEólica {fmt_es(gen["eolica"],0)} · Solar {fmt_es(gen["solar_fv"],0)} · Hidro {fmt_es(gen["hidro_neta"],0)} TWh'},
    }
    # demanda sectorial (mapea a las mismas 6 columns que HOY + vertido + pérdidas)
    mapa = {'industria': 'industria', 'hogares': 'hogares', 'transporte': 'transporte',
            'servicios': 'servicios', 'agro_pesca': 'agro_pesca',
            'desalacion': 'no_energetico', 'otros_h2': 'no_energetico'}
    dem_col = {}
    for k, v in dem.items():
        col = mapa[k]
        dem_col[col] = dem_col.get(col, 0) + v
    for col, v in dem_col.items():
        nodos[col] = {'col': 1, 'label': LABEL_2050[col], 'color': COLOR_2050[col], 'valor': round(v, 1)}
    nodos['vertido'] = {'col': 1, 'label': LABEL_2050['vertido'], 'color': COLOR_2050['vertido'], 'valor': vert}
    nodos['perdidas'] = {'col': 1, 'label': LABEL_2050['perdidas'], 'color': COLOR_2050['perdidas'], 'valor': perd}

    # flujos: generación -> cada sector (proporcional) + vertido + pérdidas
    flujos = []
    total_dem = sum(dem_col.values())
    for col, v in dem_col.items():
        flujos.append({'src': 'generacion', 'tgt': col, 'v': round(v, 1), 'color': VERDE})
    # vertido y pérdidas salen de la generación (proporcional al residuo)
    flujos.append({'src': 'generacion', 'tgt': 'vertido', 'v': vert, 'color': AMBAR_600, 'alpha': 0.7})
    flujos.append({'src': 'generacion', 'tgt': 'perdidas', 'v': perd, 'color': GRIS_400})

    callouts = [
        (0.30, 0.80, f"Vertido 2050: {fmt_es(vert,0)} TWh ({fmt_es(b['vertido_pct'])} % de lo generado)\n"
                     f"Importaciones fósiles: 0 G€\n(hoy {fmt_es(d['hoy']['factura_fosil_g']['fosil_import_g'])} G€ brutos)",
         AMBAR_700, 11.5),
    ]

    titulo = 'El sistema energético español — 2050 (plan zonal)'
    subtitulo = (f'Generación {fmt_es(gen_tot,0)} TWh · Demanda electricada {fmt_es(total_dem,0)} TWh · '
                 f'Vertido {fmt_es(vert,0)} TWh ({fmt_es(b["vertido_pct"])} %) · Sin fósil: 0 importaciones\n'
                 f'CAPEX {fmt_es(capex,0)} G€ · OPEX {fmt_es(opex,2)} G€/año · LCOE {fmt_es(lcoe,0)} €/MWh · '
                 f'LOLE {fmt_es(lole,0)} h (fiabilidad plena) · diseño zonal f40_s15g0 (península)')
    fuente = ('Fuentes: datos/cifras_canonicas.json (v1.1) — diseño zonal distribuido f40_s15g0 (península) · '
              'Generación/vertido: docs/plan-alternativo-2050/plan-alternativo-2050.md · Eólica/FV estimadas desde '
              'capacidad del plan (CF ~26 %/~19 %); hidráulica neta = residual · Reparto sectorial de la demanda 480 TWh: '
              'escenario de electrificación del plan (estimación) · CAPEX 1.117,0 G€ = diseño zonal (la candidata agregada '
              'sería 783 G€ pero no cumple las 11 zonas).')
    dibujar_sankey(nodos, flujos, titulo, subtitulo,
                   os.path.join(FIGDIR, 'sankey_2050.png'), fuente,
                   callouts=callouts)


def main():
    d = json.load(open(DATOS, encoding='utf-8'))
    print('Dibujando Sankey…')
    fig_hoy(d)
    fig_2050(d)
    print('Listo.')


if __name__ == '__main__':
    main()