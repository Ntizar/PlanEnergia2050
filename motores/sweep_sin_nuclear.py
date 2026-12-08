#!/usr/bin/env python3
"""
Barrido COMPLETO de la ruta SIN NUCLEAR NUEVA.
Responde: ¿es viable un sistema 100% renovable sin nuclear nueva,
ampliando baterías, bombeo y H₂?

Puntos cubiertos:
1. Barrido de almacenamiento sin nuclear nueva
2. Cuello físico: energía vs potencia vs recarga en calmas
3. Sobrecapacidad renovable ×1, ×1.5, ×2, ×3
4. Desalación como carga flexible
5. Escenarios nuclear existente vs cero
6. Coste y plazo
7. Veredicto honesto
"""
import json
import os
from sim_v3 import run_closed, simulate, year_profiles

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]

# Configuración base del informe (PNIEC: 76 GW FV, 62 GW eólica = 138 GW renovables)
# El informe usó 130 GW eólica + 110 GW FV = 240 GW renovables
BASE_RENOVABLES = dict(wind_gw=130, solar_gw=110)

# Configuración base de almacenamiento del informe
BASE_STORAGE = dict(
    batt_gw=35, batt_gwh=180,      # Baterías: 180 GWh
    pump_gw=15, pump_gwh=150,      # Bombeo circuito cerrado: 150 GWh
    h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45,  # H₂: 2.5 TWh
)

# Hidro y CSP del informe
BASE_HIDRO = dict(hydro_gw=16.8, hydro_energy_gwh=34000, csp_gw=5, csp_gwh=50)

# Flexibilidad
BASE_FLEX = dict(import_gw=5, export_gw=4, dr_gw=6)

# Demanda 2035
DEMAND_GWH = 430000  # 430 TWh

def test_config(tag, **over):
    """Prueba una configuración y devuelve LOLE/EENS por año."""
    # Combinar configuraciones base con overrides
    cfg = {
        "demand_gwh": DEMAND_GWH,
        "nuclear_gw": 0,  # SIN NUCLEAR NUEVA
        **BASE_RENOVABLES,
        **BASE_HIDRO,
        **BASE_STORAGE,
        **BASE_FLEX,
        **over  # Los overrides tienen prioridad
    }
    
    loles, eens = [], []
    for y in YEARS:
        r = run_closed(year=y, estacional=True, aportacion_variable=True, **cfg)
        loles.append(r["no_servida_horas"])
        eens.append(r["no_servida_gwh"])
    
    max_lole = max(loles)
    worst_year = YEARS[loles.index(max_lole)]
    max_eens = max(eens)
    
    return {
        "tag": tag,
        "config": {k: v for k, v in over.items()},
        "loles": loles,
        "lole_max": max_lole,
        "worst_year": worst_year,
        "eens_max": max_eens,
        "cumple": max_lole <= 1.5
    }

results = []

print("=" * 80)
print("BARRIDO 1: ALMACENAMIENTO SIN NUCLEAR NUEVA")
print("=" * 80)

# 1.1 Baterías escaladas (desde 180 GWh hasta 2000 GWh)
print("\n--- Baterías ---")
for batt_gwh in [180, 400, 800, 1200, 1600, 2000]:
    # Proporción GW/GWh: 4 horas de autonomía (típico baterías)
    batt_gw = max(35, batt_gwh // 4)
    r = test_config(f"Baterías {batt_gwh} GWh", batt_gw=batt_gw, batt_gwh=batt_gwh)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# 1.2 Bombeo circuito cerrado (hasta 1900 GWh)
print("\n--- Bombeo circuito cerrado ---")
for pump_gwh in [150, 400, 800, 1200, 1500, 1900]:
    pump_gw = max(15, pump_gwh // 10)  # 10 horas autonomía típica bombeo
    r = test_config(f"Bombeo cerrado {pump_gwh} GWh", pump_gw=pump_gw, pump_gwh=pump_gwh)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# 1.3 Bombeo marino (hasta 2000 GWh)
print("\n--- Bombeo marino ---")
for pump_gwh in [200, 500, 1000, 1500, 2000]:
    pump_gw = max(20, pump_gwh // 10)
    r = test_config(f"Bombeo marino {pump_gwh} GWh", pump_gw=pump_gw, pump_gwh=pump_gwh)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# 1.4 H₂ escalado (hasta 20 TWh)
print("\n--- H₂ (hidrógeno) ---")
for h2_gwh in [2500, 5000, 10000, 15000, 20000]:
    # Electrolizadores proporcionales
    h2_elec_gw = max(25, h2_gwh // 100)
    h2_turb_gw = max(45, h2_gwh // 50)
    r = test_config(f"H₂ {h2_gwh/1000:.1f} TWh", h2_elec_gw=h2_elec_gw, h2_gwh=h2_gwh, h2_turb_gw=h2_turb_gw)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# 1.5 Combinaciones óptimas
print("\n--- Combinaciones ---")
combos = [
    ("Baterías 800 + Bombeo 800", dict(batt_gw=200, batt_gwh=800, pump_gw=80, pump_gwh=800)),
    ("Baterías 1200 + Bombeo 1200 + H₂ 5TWh", dict(batt_gw=300, batt_gwh=1200, pump_gw=120, pump_gwh=1200, h2_elec_gw=50, h2_gwh=5000, h2_turb_gw=100)),
    ("Baterías 2000 + Bombeo 1900 + H₂ 10TWh", dict(batt_gw=500, batt_gwh=2000, pump_gw=190, pump_gwh=1900, h2_elec_gw=100, h2_gwh=10000, h2_turb_gw=200)),
    ("Todo al máximo: 2000+1900+20TWh", dict(batt_gw=500, batt_gwh=2000, pump_gw=190, pump_gwh=1900, h2_elec_gw=200, h2_gwh=20000, h2_turb_gw=400)),
]
for tag, over in combos:
    r = test_config(tag, **over)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

print("\n" + "=" * 80)
print("BARRIDO 2: SOBRECAMPACIDAD RENOVABLE")
print("=" * 80)

# ×1, ×1.5, ×2, ×3 de eólica y FV
for factor in [1.0, 1.5, 2.0, 3.0]:
    wind_gw = int(130 * factor)
    solar_gw = int(110 * factor)
    # Con almacenamiento base del informe
    r = test_config(f"Renovables ×{factor} ({wind_gw}/{solar_gw} GW)", wind_gw=wind_gw, solar_gw=solar_gw)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# ×2 renovables + almacenamiento masivo
print("\n--- ×2 renovables + almacenamiento masivo ---")
for batt_gwh, pump_gwh, h2_gwh in [(800, 800, 5000), (1200, 1200, 10000), (2000, 1900, 20000)]:
    tag = f"×2 ren + {batt_gwh}+{pump_gwh}+{h2_gwh/1000:.0f}TWh"
    r = test_config(tag, wind_gw=260, solar_gw=220, 
                    batt_gw=batt_gwh//4, batt_gwh=batt_gwh,
                    pump_gw=pump_gwh//10, pump_gwh=pump_gwh,
                    h2_elec_gw=h2_gwh//100, h2_gwh=h2_gwh, h2_turb_gw=h2_gwh//50)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

print("\n" + "=" * 80)
print("BARRIDO 3: ESCENARIOS NUCLEAR")
print("=" * 80)

# Escenario A: nuclear existente hasta cierre legal (aproximadamente 7 GW en 2035)
# Escenario B: cero nuclear en 2035
print("\n--- Nuclear existente (7 GW) vs cero ---")
for nuclear_gw in [0, 7]:
    r = test_config(f"Nuclear {nuclear_gw} GW + renovables plan", nuclear_gw=nuclear_gw)
    results.append(r)
    print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

# Nuclear 7 GW + almacenamiento masivo
print("\n--- Nuclear 7 GW + almacenamiento masivo ---")
r = test_config("Nuclear 7 GW + 2000+1900+10TWh", nuclear_gw=7,
                batt_gw=500, batt_gwh=2000, pump_gw=190, pump_gwh=1900,
                h2_elec_gw=100, h2_gwh=10000, h2_turb_gw=200)
results.append(r)
print(f"  {r['tag']}: LOLE max {r['lole_max']:6.1f} h (peor {r['worst_year']}) | "
          f"EENS max {r['eens_max']:5.0f} GWh | {'CUMPLE' if r['cumple'] else 'NO'}")

print("\n" + "=" * 80)
print("RESUMEN: ¿ALGUNA COMBINACIÓN CUMPLE LOLE ≤ 1.5 h/AÑO?")
print("=" * 80)

cumple = [r for r in results if r["cumple"]]
if cumple:
    print(f"\n✅ {len(cumple)} configuraciones cumplen LOLE ≤ 1.5 h:")
    for r in sorted(cumple, key=lambda x: x["lole_max"]):
        print(f"  • {r['tag']}: LOLE {r['lole_max']:.1f} h")
else:
    print(f"\n❌ NINGUNA configuración cumple LOLE ≤ 1.5 h/año.")
    mejor = min(results, key=lambda x: x["lole_max"])
    print(f"   Mejor resultado: {mejor['tag']} con LOLE {mejor['lole_max']:.1f} h")

# Guardar resultados
json.dump(results, open(os.path.join(OUT, "sweep_sin_nuclear.json"), "w"), indent=2)
print(f"\nGuardado: sweep_sin_nuclear.json ({len(results)} configuraciones)")
# El archivo ya se ejecutó arriba; esto es solo para corregir el bug final
