#!/usr/bin/env python3
"""Gráficos OMIE adicionales: perfil horario, spread ES-PT,cdf."""
import json, os, statistics
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

GRAF = "/home/nan/.hermes/profiles/tauro/cache/scratch/graficos"
d = json.load(open("/home/nan/Projects/OpenInfraES-trabajo/datos/energia/omie_es_noviembre_2026.json"))
C_P='#0d2b45'; C_A='#c0392b'; C_S='#f39c12'; C_W='#2980b9'; C_G='#27ae60'

# 18. Perfil horario (curva del pato)
hour_prices = defaultdict(list)
for dk in sorted(d["dias"]):
    for r in d["dias"][dk]:
        hour = (r["cuarto"] - 1) // 4 + 1
        hour_prices[hour].append(r["es"])

hours = list(range(1, 25))
avgs = [statistics.mean(hour_prices[h]) for h in hours]
mins = [min(hour_prices[h]) for h in hours]
maxs = [max(hour_prices[h]) for h in hours]

fig, ax = plt.subplots(figsize=(13, 6))
ax.fill_between(hours, mins, maxs, alpha=0.15, color=C_W, label='Rango mín-máx')
ax.plot(hours, avgs, color=C_A, linewidth=2.5, marker='o', markersize=5, label='Media horaria')
ax.axhline(statistics.mean([p for h in hours for p in hour_prices[h]]), color=C_P, 
           linestyle='--', linewidth=1.5, label='Media mensual 169,2 €')
# Anotar valle solar y pico vespertino
valle_h = min(hours, key=lambda h: statistics.mean(hour_prices[h]))
pico_h = max(hours, key=lambda h: statistics.mean(hour_prices[h]))
valle_v = statistics.mean(hour_prices[valle_h])
pico_v = statistics.mean(hour_prices[pico_h])
ax.annotate(f'Valle solar {valle_h:02d}h: {valle_v:.0f} €', xy=(valle_h, valle_v),
            xytext=(valle_h+2, valle_v+30), fontsize=10, color=C_G, fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=C_G))
ax.annotate(f'Pico vespertino {pico_h:02d}h: {pico_v:.0f} €', xy=(pico_h, pico_v),
            xytext=(pico_h-5, pico_v+15), fontsize=10, color=C_A, fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=C_A))
ax.set_xticks(hours)
ax.set_xlabel('Hora del día', fontsize=11)
ax.set_ylabel('Precio (€/MWh)', fontsize=11)
ax.set_title('Curva del pato: perfil horario OMIE noviembre 2026 (media de 30 días)', fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(f"{GRAF}/18_omie_perfil_horario.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 18_omie_perfil_horario.png")
print(f"  Valle: {valle_h:02d}h = {valle_v:.1f} € | Pico: {pico_h:02d}h = {pico_v:.1f} € | Ratio: {pico_v/valle_v:.1f}x")

# 19. Spread ES-PT
spread_data = []
for dk in sorted(d["dias"]):
    for r in d["dias"][dk]:
        spread_data.append((dk, r["cuarto"], r["es"], r["pt"], r["es"] - r["pt"]))

diffs = [s[4] for s in spread_data if s[4] != 0]
same = sum(1 for s in spread_data if s[4] == 0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
# Histograma del spread
ax1.hist(diffs, bins=30, color=C_W, alpha=0.8, edgecolor='white')
ax1.axvline(statistics.mean(diffs), color=C_A, linestyle='--', linewidth=2,
            label=f'Media: {statistics.mean(diffs):.1f} €')
ax1.set_xlabel('Spread ES-PT (€/MWh)', fontsize=11)
ax1.set_ylabel('Cuartos', fontsize=11)
ax1.set_title(f'Spread España-Portugal: {len(diffs)} cuartos con diferencia\n({same} cuartos idénticos, mercado acoplado)', 
              fontsize=11, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)

# Spread por día
day_spreads = defaultdict(list)
for dk, cu, es, pt, sp in spread_data:
    if sp != 0:
        day_spreads[dk].append(sp)
days_sorted = sorted(day_spreads.keys())
day_avg_spread = [statistics.mean(day_spreads[dk]) for dk in days_sorted]
day_labels = [dk[6:8] for dk in days_sorted]
ax2.bar(day_labels, day_avg_spread, color=C_G, alpha=0.8)
ax2.set_xlabel('Día de noviembre 2026', fontsize=11)
ax2.set_ylabel('Spread medio ES-PT (€/MWh)', fontsize=11)
ax2.set_title('Spread ES-PT medio por día (solo días con diferencia)', fontsize=11, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig(f"{GRAF}/19_omie_spread_espt.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 19_omie_spread_espt.png")

# 20. CDF de precios + weekday/weekend
all_prices = [r["es"] for dk in sorted(d["dias"]) for r in d["dias"][dk]]
sorted_prices = sorted(all_prices)
cdf_y = [i/len(sorted_prices)*100 for i in range(1, len(sorted_prices)+1)]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
ax1.plot(sorted_prices, cdf_y, color=C_W, linewidth=2)
ax1.axhline(50, color=C_P, linestyle=':', linewidth=1)
ax1.axvline(statistics.median(all_prices), color=C_P, linestyle=':', linewidth=1)
ax1.set_xlabel('Precio (€/MWh)', fontsize=11)
ax1.set_ylabel('Percentil (%)', fontsize=11)
ax1.set_title(f'CDF de precios OMIE nov-2026 (mediana {statistics.median(all_prices):.0f} €)', 
              fontsize=11, fontweight='bold')
ax1.grid(True, alpha=0.3)
# Anotar percentiles
for pct, label in [(10, 'P10'), (25, 'P25'), (75, 'P75'), (90, 'P90')]:
    val = sorted_prices[int(pct/100 * len(sorted_prices))]
    ax1.annotate(f'{label}: {val:.0f} €', xy=(val, pct), xytext=(val+15, pct-8), fontsize=9)

import datetime
wd, we = [], []
for dk in sorted(d["dias"]):
    day = int(dk[6:8])
    dt = datetime.date(2026, 11, day)
    prices = [r["es"] for r in d["dias"][dk]]
    (we if dt.weekday() >= 5 else wd).append(statistics.mean(prices))

ax2.box([wd, we], labels=['Laborables\n(21 días)', 'Fin de semana\n(9 días)'], 
       patch_artist=True, boxprops=dict(facecolor=C_W, alpha=0.5))
ax2.set_ylabel('Precio medio diario (€/MWh)', fontsize=11)
ax2.set_title(f'Laborables {statistics.mean(wd):.1f} € vs fin de semana {statistics.mean(we):.1f} €', 
              fontsize=11, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig(f"{GRAF}/20_omie_cdf_weekday.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 20_omie_cdf_weekday.png")

total = len([f for f in os.listdir(GRAF) if f.endswith('.png')])
print(f"\n✓ Total gráficos: {total}")
