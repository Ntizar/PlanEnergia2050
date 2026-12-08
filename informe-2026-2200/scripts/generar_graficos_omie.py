#!/usr/bin/env python3
"""Gráficos OMIE noviembre 2026 para el PDF."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import statistics

GRAF = "/home/nan/.hermes/profiles/tauro/cache/scratch/graficos"
d = json.load(open("/home/nan/Projects/OpenInfraES-trabajo/datos/energia/omie_es_noviembre_2026.json"))

C_P = '#0d2b45'; C_A = '#c0392b'; C_S = '#f39c12'; C_W = '#2980b9'

# 15. Precio medio diario noviembre 2026
days = sorted(d["dias"].keys())
day_avgs = []
day_mins = []
day_maxs = []
for dk in days:
    prices = [r["es"] for r in d["dias"][dk]]
    day_avgs.append(statistics.mean(prices))
    day_mins.append(min(prices))
    day_maxs.append(max(prices))

fig, ax = plt.subplots(figsize=(14, 6))
x = range(len(days))
ax.bar(x, day_avgs, color=C_W, alpha=0.8, label='Media diaria')
ax.plot(x, day_maxs, 'r--', linewidth=1, label='Máximo diario', alpha=0.7)
ax.plot(x, day_mins, 'g--', linewidth=1, label='Mínimo diario', alpha=0.7)
ax.axhline(statistics.mean([p for dk in days for p in [r["es"] for r in d["dias"][dk]]]), 
           color=C_A, linestyle='-', linewidth=1.5, label='Media mensual (169,2 €)')
ax.set_xticks(x)
ax.set_xticklabels([dk[6:8] for dk in days])
ax.set_xlabel('Día de noviembre 2026', fontsize=11)
ax.set_ylabel('Precio (€/MWh)', fontsize=11)
ax.set_title('Precios OMIE diarios — noviembre 2026 (cuartos de hora)', fontsize=13, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(f"{GRAF}/15_omie_nov2026_diario.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 15_omie_nov2026_diario.png")

# 16. Histograma de distribución de precios
all_prices = [r["es"] for dk in days for r in d["dias"][dk]]
fig, ax = plt.subplots(figsize=(12, 6))
ax.hist(all_prices, bins=40, color=C_W, alpha=0.8, edgecolor='white')
ax.axvline(statistics.mean(all_prices), color=C_A, linestyle='--', linewidth=2, 
           label=f'Media: {statistics.mean(all_prices):.1f} €')
ax.axvline(statistics.median(all_prices), color=C_S, linestyle='--', linewidth=2,
           label=f'Mediana: {statistics.median(all_prices):.1f} €')
ax.set_xlabel('Precio (€/MWh)', fontsize=11)
ax.set_ylabel('Frecuencia (cuartos)', fontsize=11)
ax.set_title('Distribución de precios OMIE — noviembre 2026 (2.880 cuartos)', fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(f"{GRAF}/16_omie_nov2026_hist.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 16_omie_nov2026_hist.png")

# 17. Días con precios negativos o muy bajos (<50 €)
low_days = [(dk, statistics.mean([r["es"] for r in d["dias"][dk]])) for dk in days 
            if statistics.mean([r["es"] for r in d["dias"][dk]]) < 100]
neg_quarters = sum(1 for p in all_prices if p < 0)
zero_quarters = sum(1 for p in all_prices if 0 <= p < 10)

fig, ax = plt.subplots(figsize=(12, 5))
day_nums = [int(dk[6:8]) for dk in days]
colors_bar = [C_A if avg < 50 else (C_S if avg < 100 else C_W) for _, avg in low_days]
if low_days:
    ax.bar([int(dk[6:8]) for dk, _ in low_days], [avg for _, avg in low_days], 
           color=colors_bar, alpha=0.9)
ax.axhline(50, color=C_A, linestyle=':', linewidth=1, label='Umbral 50 € (renovables marginales)')
ax.axhline(statistics.mean(all_prices), color=C_P, linestyle='--', linewidth=1.5, 
           label='Media mensual 169,2 €')
ax.set_xlabel('Día de noviembre 2026', fontsize=11)
ax.set_ylabel('Precio medio diario (€/MWh)', fontsize=11)
ax.set_title(f'Días con precio medio <100 €/MWh: {len(low_days)} de 30 | Cuartos con precio negativo: {neg_quarters}', 
             fontsize=12, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig(f"{GRAF}/17_omie_nov2026_lowdays.png", dpi=150, bbox_inches='tight')
plt.close()
print("✓ 17_omie_nov2026_lowdays.png")

print(f"\nDías <100 €: {len(low_days)}")
for dk, avg in low_days:
    print(f"  {dk}: {avg:.1f} €")
print(f"Cuartos negativos: {neg_quarters}")
print(f"Cuartos 0-10 €: {zero_quarters}")
print(f"Cuartos <50 €: {sum(1 for p in all_prices if p < 50)} ({sum(1 for p in all_prices if p < 50)/len(all_prices)*100:.1f}%)")
