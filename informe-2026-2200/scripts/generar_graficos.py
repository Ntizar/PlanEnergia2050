#!/usr/bin/env python3
"""Gráficos del informe España 2026-2200 — generados por script desde datasets verificados.
Fuente única de verdad: OpenInfraES-trabajo/datos/energia/ + Energy-Charts 2025."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

REPO = "/home/nan/Projects/OpenInfraES-trabajo/datos/energia"
SCRATCH = "/home/nan/.hermes/profiles/tauro/cache/scratch"
# Salida: junto al script (repo), no scratch
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "datos", "energia", "graficos")
OUT = _os.path.normpath(OUT)
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
                     "figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False})

# ============ 01. Balance sectorial 2010-2024 ============
rows = list(csv.DictReader(open(f"{REPO}/balance_sectorial_tendencia_es.csv")))
years = sorted({int(r["year"]) for r in rows})
flows = {}
for r in rows:
    flows.setdefault(r["flow"], {})[int(r["year"])] = float(r["gwh"])
labels = {"FC_E": "Consumo final energético", "FC_IND_E": "Industria", "FC_TRA_E": "Transporte",
          "FC_OTH_E": "Otros sectores", "FC_OTH_HH_E": "Hogares", "FC_OTH_CP_E": "Comercio y servicios",
          "FC_OTH_AF_E": "Agropecuario"}
colors = {"FC_E": "#2c3e50", "FC_IND_E": "#e74c3c", "FC_TRA_E": "#3498db",
          "FC_OTH_HH_E": "#f39c12", "FC_OTH_CP_E": "#9b59b6"}
fig, ax = plt.subplots(figsize=(11, 6))
for fl in ["FC_E", "FC_IND_E", "FC_TRA_E", "FC_OTH_HH_E", "FC_OTH_CP_E"]:
    if fl in flows:
        ax.plot(years, [flows[fl].get(y, 0) / 1000 for y in years],
                label=labels.get(fl, fl), color=colors.get(fl, "#7f8c8d"),
                lw=2.4 if fl == "FC_E" else 1.6)
ax.set_title("Consumo final de energía por sector, España 2010-2024 (TWh)\n"
             "Fuente: Eurostat nrg_bal_c — dataset verificado (sumas sectoriales exactas)", fontsize=12)
ax.set_ylabel("TWh"); ax.legend(loc="upper right", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/01_balance_sectorial.png"); plt.close(fig)
print("✓ 01_balance_sectorial.png")

# ============ 02. Intensidad energética 1995-2024 ============
rows = list(csv.DictReader(open(f"{REPO}/intensidad_energetica_es.csv")))
ind = {}
for r in rows:
    ind.setdefault(r["indicator"], {})[int(r["year"])] = float(r["value"])
fig, ax = plt.subplots(figsize=(11, 6))
for k, lbl, c in [("EI_GDP_CLV15", "Volumen encadenado (2005=100)", "#2c3e50"),
                  ("EI_GDP_PPS", "PPA (paridad poder adquisitivo)", "#e67e22")]:
    if k in ind:
        ys = sorted(ind[k]); ax.plot(ys, [ind[k][y] for y in ys], label=lbl, color=c, lw=2)
ax.set_title("Intensidad energética de España: kgöe por miles de EUR de PIB\n"
             "Fuente: Eurostat nrg_ind_ei — −31,9 % desde 1995, −22,2 % desde 2010", fontsize=12)
ax.set_ylabel("kgöe / miles EUR"); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/02_intensidad_energetica.png"); plt.close(fig)
print("✓ 02_intensidad_energetica.png")

# ============ 03. End-use hogares por combustible 2023 ============
rows = list(csv.DictReader(open(f"{REPO}/hogares_enduse_siec.csv")))
hh = {}
for r in rows:
    if r["year"] == "2023" and r["siec"] != "TOTAL":
        key = (r["end_use"], r["siec_label"])
        hh[key] = hh.get(key, 0) + float(r["gwh"]) / 1000  # GWh → TWh
# Agrupar por end-use
ends = {}
for (eu, sl), v in hh.items():
    ends.setdefault(eu, {})[sl] = v
labels_eu = {"FC_OTH_HH_E_SH": "Calefacción", "FC_OTH_HH_E_WH": "ACS",
             "FC_OTH_HH_E_CK": "Cocina", "FC_OTH_HH_E_LE": "Ilum.+electrodom.",
             "FC_OTH_HH_E_SC": "Refrigeración"}
fig, ax = plt.subplots(figsize=(11, 6))
bottom = [0] * len(ends)
order = list(ends.keys())
for sl in sorted({sl for d in ends.values() for sl in d}):
    vals = [ends[eu].get(sl, 0) for eu in order]
    if sum(vals) < 500: continue
    ax.bar([labels_eu.get(e, e) for e in order], vals, bottom=bottom, label=sl, alpha=0.85)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_title("Consumo final de energía de hogares por uso y combustible, 2023 (TWh)\n"
             "Fuente: Eurostat nrg_d_hhq — conjunto siec no solapado (diff = +0 exacto)", fontsize=12)
ax.set_ylabel("TWh"); ax.legend(fontsize=8, loc="upper right", bbox_to_anchor=(1, 1))
fig.tight_layout(); fig.savefig(f"{OUT}/03_hogares_enduse.png"); plt.close(fig)
print("✓ 03_hogares_enduse.png")

# ============ 04. Curva de carga Energy-Charts 2025 (un día representativo) ============
ec = json.load(open(f"{SCRATCH}/ec_es_2025.json"))
ts = ec["unix_seconds"]
# production_types is a list of {name, data}
by_name = {p["name"]: p["data"] for p in ec["production_types"]}
load = by_name["Load"]
# Elegir el día 15 de enero (pico de invierno)
dia = [i for i, t in enumerate(ts) if datetime.utcfromtimestamp(t).month == 1 and datetime.utcfromtimestamp(t).day == 15]
if dia:
    fig, ax = plt.subplots(figsize=(11, 5))
    horas = [datetime.utcfromtimestamp(ts[i]).hour + datetime.utcfromtimestamp(ts[i]).minute / 60 for i in dia]
    vals = [load[i] / 1000 for i in dia]
    ax.plot(horas, vals, color="#e74c3c", lw=2)
    ax.fill_between(horas, vals, alpha=0.2, color="#e74c3c")
    ax.set_title("Demanda eléctrica peninsular, 15 de enero de 2025 (GW)\n"
                 "Fuente: Energy-Charts — pico 39,9 GW verificado vs REE 40,07 GW (−0,4 %)", fontsize=12)
    ax.set_xlabel("Hora (UTC)"); ax.set_ylabel("GW"); ax.set_xticks(range(0, 24, 2))
    fig.tight_layout(); fig.savefig(f"{OUT}/04_curva_carga_invierno.png"); plt.close(fig)
    print("✓ 04_curva_carga_invierno.png")

# ============ 05. Mix de generación corregido 2026-2035 ============
mix = list(csv.DictReader(open(f"{REPO}/mix_generacion_ideal.csv")))
techs = [m["tecnologia"] for m in mix if m["generacion_twh"] and m["generacion_twh"] != "None"]
gens = [float(m["generacion_twh"]) for m in mix if m["generacion_twh"] and m["generacion_twh"] != "None"]
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(techs, gens, color=["#f1c40f", "#3498db", "#1abc9c", "#9b59b6", "#e74c3c"][:len(techs)])
for b, g in zip(bars, gens):
    ax.text(g + 3, b.get_y() + b.get_height() / 2, f"{g:.0f} TWh", va="center", fontsize=9)
ax.set_title("Generación del sistema diseñado, 2026-2035 (TWh/año)\n"
             "CF medidos en España: solar 1.750 h, eólica onshore 2.300 h, nuclear 7.800 h", fontsize=12)
ax.set_xlabel("TWh/año")
fig.tight_layout(); fig.savefig(f"{OUT}/05_mix_generacion.png"); plt.close(fig)
print("✓ 05_mix_generacion.png")

# ============ 06. Inversión por fase ============
fases = ["Fase 1\n2026-2035", "Fase 2\n2035-2050", "Fase 3\n2050-2200\n(reposición)"]
lo = [328.6, 8.0, 712]; hi = [336.1, 20.0, 1424]
fig, ax = plt.subplots(figsize=(10, 6))
x = range(len(fases))
ax.bar(x, hi, color="#3498db", alpha=0.4, label="Techo (CAPEX alto)")
ax.bar(x, lo, color="#2c3e50", label="Suelo (CAPEX bajo)")
for i, (l, h) in enumerate(zip(lo, hi)):
    ax.text(i, h + 20, f"{l:.0f}-{h:.0f}", ha="center", fontsize=10, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(fases)
ax.set_title("Inversión del sistema, 2026-2200 (miles de millones de euros)\n"
             "Fase 1+2 = construcción; Fase 3 = reposición hasta 2200", fontsize=12)
ax.set_ylabel("B€"); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/06_investment.png"); plt.close(fig)
print("✓ 06_investment.png")

print(f"\n=== 6 gráficos generados en {OUT} ===")
for f in sorted(os.listdir(OUT)):
    print(f"  {os.path.getsize(os.path.join(OUT, f)) // 1024:>4} KB  {f}")