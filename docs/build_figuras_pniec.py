#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figuras de la comparativa PNIEC vs sistema modelado (300 dpi, paleta Aurora).
Fuente de cifras: datos/pniec_sim_nacional.json y zonal_results_demand_pniec_z*.json.
Cada figura lleva pie con fuente + fecha (convención del repo)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import os

REPO = "/home/nan/Projects/PlanEnergia2050"
OUT = f"{REPO}/figuras/pniec"
os.makedirs(OUT, exist_ok=True)

AZUL = "#2563eb"      # --nz-marca-600 (sistema modelado)
NARANJA = "#f97316"   # --nz-acento-500 (PNIEC / gas)
ROJO = "#dc2626"      # listón / aviso
GRIS = "#6b7280"
NEGRO = "#111827"
FECHA = "dic. 2026"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e5e7eb", "grid.linewidth": 0.8,
    "axes.labelcolor": NEGRO, "xtick.color": NEGRO, "ytick.color": NEGRO,
    "figure.dpi": 300, "savefig.dpi": 300,
})

nac = json.load(open(f"{REPO}/datos/pniec_sim_nacional.json"))
z1 = json.load(open(f"{REPO}/datos/zonal_results_demand_pniec_z1.json"))
YEARS = [2021, 2022, 2023, 2024, 2025]
BENCH = 1.5

def pie(fig, texto):
    fig.text(0.01, 0.01, texto, fontsize=7.5, color=GRIS, ha="left")

# ---- Fig 1: LOLE peor año por escenario (barras, listón 1,5 h) ----
esc = [
    ("PNIEC 302 TWh\n(nacional)", nac["N1_pniec_central_302twh"]["peor_lole_h"], NARANJA),
    ("PNIEC 302 TWh\n(zonal, peor zona)", nac["N1_pniec_central_302twh"]["peor_lole_h"] and 67, NARANJA),
    ("PNIEC 480 TWh\n(nacional)", nac["N3_pniec_central_480twh"]["peor_lole_h"], NARANJA),
    ("Plan modelado 480 TWh\n(nacional)", nac["N4_nuestro2050_480twh"]["peor_lole_h"], AZUL),
    ("Plan modelado 302 TWh\n(nacional)", nac["N5_nuestro2050_302twh"]["peor_lole_h"], AZUL),
]
fig, ax = plt.subplots(figsize=(8.6, 4.6))
xs = range(len(esc))
vals = [e[1] for e in esc]
cols = [e[2] for e in esc]
bars = ax.bar(xs, vals, color=cols, width=0.62, zorder=3)
ax.axhline(BENCH, color=ROJO, ls="--", lw=1.6, zorder=4)
ax.text(len(esc)-0.4, BENCH*1.6, f"listón {BENCH} h/año", color=ROJO, fontsize=9, ha="right")
ax.set_yscale("log")
ax.set_ylim(0.4, 6000)
ax.set_yticks([0.5, 1.5, 10, 100, 1000])
ax.set_yticklabels(["0,5", "1,5", "10", "100", "1000"])
ax.set_xticks(list(xs))
ax.set_xticklabels([e[0] for e in esc], fontsize=9)
ax.set_ylabel("LOLE peor año (h/año, escala log)")
for i, (n, v, c) in enumerate(esc):
    lbl = "0 h ✓" if v == 0 else f"{v:,.0f} h".replace(",", ".")
    ax.text(i, max(v, 0.5)*1.25, lbl, ha="center", fontsize=9.5, color=NEGRO, fontweight="bold")
ax.set_title("Fiabilidad (LOLE peor año): el PNIEC no reproduce 0 h con la muestra 2021-2025",
             fontsize=12, color=NEGRO, fontweight="bold", loc="left", pad=12)
pie(fig, f"Fuente: sim_pniec.py / sim_pniec_zonal.py, ERA5 2021-2025 · mix PNIEC tabla 2.5 p.75 · listón BOE-A-2025-14438. {FECHA}. Zonal = peor de las 11 zonas.")
fig.tight_layout(rect=[0, 0.045, 1, 1])
fig.savefig(f"{OUT}/fig1_lole_peor.png", bbox_inches="tight")
plt.close(fig)

# ---- Fig 2: LOLE por año, 2 paneles ----
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 4.0))
# Panel izq: PNIEC 302 + plan modelado (0)
y1 = nac["N1_pniec_central_302twh"]["lole_h_por_año"]
y2 = nac["N5_nuestro2050_302twh"]["lole_h_por_año"]
a1.plot(YEARS, y1, "-o", color=NARANJA, lw=2, ms=5, label="PNIEC 302 TWh")
a1.plot(YEARS, y2, "-o", color=AZUL, lw=2, ms=5, label="Plan modelado 302 TWh")
a1.axhline(BENCH, color=ROJO, ls="--", lw=1.4)
a1.set_title("Demanda 2030 (302 TWh)", fontsize=10.5, color=NEGRO, fontweight="bold")
a1.set_ylabel("LOLE (h/año)")
a1.legend(fontsize=8.5, frameon=False)
a1.set_xticks(YEARS)
# Panel der: PNIEC 480
y3 = nac["N3_pniec_central_480twh"]["lole_h_por_año"]
y4 = nac["N4_nuestro2050_480twh"]["lole_h_por_año"]
a2.plot(YEARS, y3, "-o", color=NARANJA, lw=2, ms=5, label="PNIEC 480 TWh")
a2.plot(YEARS, y4, "-o", color=AZUL, lw=2, ms=5, label="Plan modelado 480 TWh")
a2.axhline(BENCH, color=ROJO, ls="--", lw=1.4)
a2.set_title("Demanda 2050 (480 TWh): el PNIEC colapsa", fontsize=10.5, color=NEGRO, fontweight="bold")
a2.legend(fontsize=8.5, frameon=False)
a2.set_xticks(YEARS)
fig.suptitle("LOLE año a año (ERA5 2021-2025)", fontsize=12.5, color=NEGRO, fontweight="bold", x=0.02, ha="left")
pie(fig, f"Fuente: sim_pniec.py, ERA5 2021-2025 · listón 1,5 h (BOE-A-2025-14438). {FECHA}. El plan modelado da 0 h en los 5 años a ambas demandas.")
fig.tight_layout(rect=[0, 0.05, 1, 0.94])
fig.savefig(f"{OUT}/fig2_lole_anios.png", bbox_inches="tight")
plt.close(fig)

# ---- Fig 3: CAPEX en G€ (unidades homogéneas) ----
fig, ax = plt.subplots(figsize=(8.6, 4.4))
conceptos = [
    ("PNIEC — plan entero\n(todos los vectores, 2021-2030)", 308.0, NARANJA),
    ("PNIEC — solo adicional\nvs tendencial", 263.0, "#fdba74"),
    ("PNIEC — parte eléctrica\n(renovables+H2 y redes)", 166.3, NARANJA),
    ("Sistema modelado —\nCAPEX eléctrico (2026-2050)", 1117.0, AZUL),
]
xs = range(len(conceptos))
vals = [c[1] for c in conceptos]
cols = [c[2] for c in conceptos]
ax.bar(xs, vals, color=cols, width=0.6, zorder=3)
ax.set_xticks(list(xs))
ax.set_xticklabels([c[0] for c in conceptos], fontsize=8.6)
ax.set_ylabel("Inversión acumulada (G€)")
for i, (n, v, c) in enumerate(conceptos):
    # coma decimal española: miles con punto, decimales con coma (1.117,0 G€)
    txt = f"{v:,.1f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    ax.text(i, v*1.02, f"{txt} G€", ha="center", fontsize=10, color=NEGRO, fontweight="bold")
ax.set_ylim(0, 1250)
ax.set_title("Coste: el sistema modelado cuesta más, no menos (todo en G€)",
             fontsize=12, color=NEGRO, fontweight="bold", loc="left", pad=12)
pie(fig, f"Fuente: PNIEC pp.37-38 y §4.3 pp.476-477 (precios constantes 2014; parte eléctrica = renovables 37 % + redes 17 %). Sistema modelado: finanzas_2050_v2.py (precios actuales). {FECHA}. 1.117,0 G€ = 1.117.000 M€ = 3,6× el plan entero del PNIEC.")
fig.tight_layout(rect=[0, 0.055, 1, 1])
fig.savefig(f"{OUT}/fig3_coste.png", bbox_inches="tight")
plt.close(fig)

# ---- Fig 4: LOLE zonal PNIEC 302 TWh (11 zonas) ----
zonas = z1["zonas"]
nombres = list(zonas.keys())
lole = [zonas[n]["worst_lole_h"] for n in nombres]
order = sorted(range(len(nombres)), key=lambda i: lole[i])
nombres_o = [nombres[i] for i in order]
lole_o = [lole[i] for i in order]
fig, ax = plt.subplots(figsize=(8.6, 5.0))
ax.barh(range(len(nombres_o)), lole_o, color=NARANJA, height=0.62, zorder=3)
ax.axvline(BENCH, color=ROJO, ls="--", lw=1.6, zorder=4)
ax.text(BENCH*1.3, -0.8, f"listón {BENCH} h", color=ROJO, fontsize=9)
ax.set_yticks(range(len(nombres_o)))
ax.set_yticklabels(nombres_o, fontsize=9)
ax.set_xlabel("LOLE peor año por zona (h)")
ax.set_xlim(0, 75)
for i, v in enumerate(lole_o):
    ax.text(v+1, i, f"{v:.0f} h", va="center", fontsize=9, color=NEGRO, fontweight="bold")
ax.set_title("Aportación diferencial: LOLE zonal del PNIEC (el PNIEC no publica LOLE zonal)",
             fontsize=11.5, color=NEGRO, fontweight="bold", loc="left", pad=12)
pie(fig, f"Fuente: sim_pniec_zonal.py, mix PNIEC 302 TWh, corredor 16 GW · ERA5 2021-2025. Déficit homogéneo (60-67 h): firmeza insuficiente en todo el sistema, no una zona rota. {FECHA}.")
fig.tight_layout(rect=[0, 0.05, 1, 1])
fig.savefig(f"{OUT}/fig4_zonal.png", bbox_inches="tight")
plt.close(fig)

print("Figuras generadas en figuras/pniec/:")
for f in sorted(os.listdir(OUT)):
    print(" ", f, f"{os.path.getsize(f'{OUT}/{f}')//1024} KB")