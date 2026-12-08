#!/usr/bin/env python3
"""Barrido v3: hidroexpansión + bombeo + renovables moderadas vs LOLE ≤ 1,5 h.

Topes reales verificados (no inventados):
- Hidro convencional: potencial remanente CEDEX/MITECO ~6.700 GWh/año (técnico).
  La mayor parte "muy difícil de aprovechar" por medioambientales/usos del agua
  → se prueba el tope +6.700 GWh (×1,2 de la aportación actual) como máximo físico.
- Bombeo: BORALMAC 11 proyectos ~50 GWh; JRC potencial técnico ~9.400 GWh
  (mejores sitios ya explotados). Se prueba 150 (plan), 200 (+BORALMAC),
  1.000 y 2.000 GWh (sensibilidad grande, con advertencia de potencia irreal).
- Renovables: sobrecapacidad ×1,0 / ×1,2 / ×1,5 / ×1,8 sobre 130 GW eólica + 110 GW FV.
Motor: sim_v3 (estacional + aportación variable por año). LOLE objetivo ≤ 1,5 h.
"""
import json
from sim_v3 import run_closed

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]
LOLE_TARGET = 1.5

BASE = dict(demand_gwh=430000, hydro_gw=16.8, hydro_energy_gwh=34000,
            csp_gw=5, csp_gwh=50, batt_gw=35, batt_gwh=180,
            import_gw=5, export_gw=4, dr_gw=6,
            h2_elec_gw=22, h2_gwh=2000, h2_turb_gw=40)

# GWh normales de hidro nueva → GW (CF flota actual ≈ 23,1 % → 2.024 GWh/GW/año)
def hnew_gw(gwh): return gwh / 2024.0
# Bombeo: GWh almacenamiento → GW (duración ~10 h)
PUMP = {150: 15, 200: 20, 1000: 100, 2000: 200}

results = {}
for nuclear in [7.1, 0.0]:
    tag = f"nuc{nuclear}".replace(".", "")
    results[tag] = {}
    for rf in [1.0, 1.2, 1.5, 1.8]:
        for hnew in [0, 6700]:
            for pgwh, pgw in PUMP.items():
                cfg = dict(BASE)
                cfg["nuclear_gw"] = nuclear
                cfg["wind_gw"] = 130 * rf
                cfg["solar_gw"] = 110 * rf
                cfg["hidro_nueva_gw"] = hnew_gw(hnew)
                cfg["hidro_nueva_gwh"] = float(hnew)
                cfg["pump_gw"] = pgw
                cfg["pump_gwh"] = float(pgwh)
                loles, eens = [], []
                for y in YEARS:
                    r = run_closed(year=y, estacional=True, aportacion_variable=True, **cfg)
                    loles.append(r["no_servida_horas"]); eens.append(r["no_servida_gwh"])
                key = f"rf{rf}_h{hnew}_p{pgwh}"
                results[tag][key] = {
                    "renewable_factor": rf, "hydro_new_gwh": hnew, "pump_gwh": pgwh,
                    "lole_por_anio": loles, "worst_lole": max(loles), "worst_eens": max(eens),
                    "cumple": max(loles) <= LOLE_TARGET}
                flag = "✓" if max(loles) <= LOLE_TARGET else " "
                print(f"{tag} | ×{rf} ren | +{hnew:>5}hidro | bombeo {pgwh:>5} | peor LOLE {max(loles):>7.1f} h {flag}")

print("\n" + "=" * 72)
print("¿ALGUNA COMBINACIÓN DA LOLE ≤ 1,5 h EN LOS 5 AÑOS?")
print("=" * 72)
for tag, configs in results.items():
    cumple = [(k, v) for k, v in configs.items() if v["cumple"]]
    print(f"\n{tag}: {len(cumple)}/{len(configs)} combinaciones cumplen LOLE ≤ 1,5 h")
    if cumple:
        for k, v in sorted(cumple, key=lambda x: x[1]["worst_lole"]):
            print(f"  ✓ {k}: peor LOLE {v['worst_lole']} h | ×{v['renewable_factor']} ren | +{v['hydro_new_gwh']} GWh hidro | bombeo {v['pump_gwh']} GWh")
    else:
        best = min(configs.values(), key=lambda v: v["worst_lole"])
        print(f"  ninguna. Mejor: {best['worst_lole']} h (×{best['renewable_factor']} ren, +{best['hydro_new_gwh']} GWh hidro, bombeo {best['pump_gwh']} GWh)")

json.dump(results, open(f"{OUT}/sweep_v3_resultado.json", "w"), indent=1)
print("\nGuardado sweep_v3_resultado.json")