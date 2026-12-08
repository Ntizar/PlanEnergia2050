#!/usr/bin/env python3
"""Barrido 2050 — plan ALTERNATIVO de David (sin nuclear nueva, 100 % sostenible).

Motor: sim_v4 (v3 + desalación como carga flexible). Demanda 480 TWh (escenario
electrificación ya simulado en el plan 2035). 5 años ERA5 2021-2025, hidro
estacional real REE + aportación variable por año. Objetivo: LOLE ≤ 1,5 h
(BOE-A-2025-14438) en TODOS los años.

Rejilla (barrido simétrico de las dos palancas — sobrecapacidad renovable y
almacén — más puntos intermedios, lección del plan 2035):
- rf (sobrecapacidad sobre 130 GW eólica + 110 GW FV): 1,8 / 2,0 / 2,2 / 2,5
- bombeo (marino + circuito cerrado, duración 15 h): 1500 / 2000 / 2500 / 3000 GWh
- baterías (duración 5 h): 400 / 600 GWh
- H₂ estacional: 0 / 2000 GWh (electrólisis 20 GW, turbina 35 GW)
- desalación flexible: 10 GW / 14 TWh-año (doble capacidad española actual,
  3,6 kWh/m³ OSRO moderna) — no altera LOLE, reduce vertido.

Salida: sweep_2050.json con LOLE/EENS/vertido por año y configuración.
"""
import json
from sim_v4 import run_closed

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]
LOLE_TARGET = 1.5

BASE = dict(demand_gwh=480000, nuclear_gw=0.0, hydro_gw=16.8, hydro_energy_gwh=34000,
            hidro_nueva_gw=3.3, hidro_nueva_gwh=6700,   # potencial CEDEX/MITECO
            csp_gw=5, csp_gwh=50, import_gw=5, export_gw=4, dr_gw=6,
            desal_gw=10, desal_gwh=14000)

def h2_block(gwh):
    if gwh == 0:
        return dict(h2_elec_gw=0, h2_gwh=0.5, h2_turb_gw=0)  # 0,5 GWh ~ cero; evita div/0
    return dict(h2_elec_gw=20, h2_gwh=float(gwh), h2_turb_gw=35)

results = {}
for rf in [1.8, 2.0, 2.2, 2.5]:
    for pump_gwh in [1500, 2000, 2500, 3000]:
        for batt_gwh in [400, 600]:
            for h2_gwh in [0, 2000]:
                cfg = dict(BASE)
                cfg.update(wind_gw=130 * rf, solar_gw=110 * rf,
                           pump_gw=pump_gwh / 15.0, pump_gwh=float(pump_gwh),
                           batt_gw=batt_gwh / 5.0, batt_gwh=float(batt_gwh),
                           **h2_block(h2_gwh))
                loles, eens, verts, desals = [], [], [], []
                for y in YEARS:
                    r = run_closed(year=y, estacional=True, aportacion_variable=True, **cfg)
                    loles.append(r["no_servida_horas"]); eens.append(r["no_servida_gwh"])
                    verts.append(r["vertido_gwh"]); desals.append(r["desal_absorb_gwh"])
                key = f"rf{rf}_pump{pump_gwh}_batt{batt_gwh}_h2_{h2_gwh}"
                results[key] = {
                    "rf": rf, "pump_gwh": pump_gwh, "batt_gwh": batt_gwh, "h2_gwh": h2_gwh,
                    "wind_gw": 130 * rf, "solar_gw": 110 * rf,
                    "lole_por_anio": loles, "worst_lole": max(loles),
                    "eens_peor": max(eens), "vertido_medio_gwh": round(sum(verts) / 5),
                    "desal_media_gwh": round(sum(desals) / 5),
                    "cumple": max(loles) <= LOLE_TARGET,
                }

cumplen = [k for k, v in results.items() if v["cumple"]]
print(f"Configuraciones: {len(results)} | cumplen LOLE≤1,5 h en los 5 años: {len(cumplen)}")
for k in sorted(cumplen):
    v = results[k]
    print(f"  ✓ {k}: peor LOLE {v['worst_lole']:.1f} h | vertido med {v['vertido_medio_gwh']/1000:.0f} TWh")
# Mejores por rf (más barato = menos sobrecapacidad + menos almacén)
print("\nMejor configuración por rf (cumple, mínimo GWh de almacén):")
for rf in [1.8, 2.0, 2.2, 2.5]:
    ok = [(v["pump_gwh"] + v["batt_gwh"] + v["h2_gwh"], k) for k, v in results.items()
          if v["cumple"] and v["rf"] == rf]
    if ok:
        ok.sort()
        tot, k = ok[0]
        v = results[k]
        print(f"  ×{rf}: {k} | almacén total {tot} GWh | peor LOLE {v['worst_lole']:.1f} h | vertido {v['vertido_medio_gwh']/1000:.0f} TWh")
    else:
        print(f"  ×{rf}: NINGUNA cumple")

with open(f"{OUT}/sweep_2050.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("\nGuardado sweep_2050.json")