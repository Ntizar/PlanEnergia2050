#!/usr/bin/env python3
"""Barrido fino 2050 (frontera bombeo↔H₂↔baterías en ×2,0 y ×2,2) + rutas de comparación.

1) Frontera fina: ×2,0/×2,2 con bombeo 1000-2500, baterías 400-800, H₂ 0-4000 GWh.
2) Ruta nuclear (comparativa): 25 GW nuclear + ×1,0 renovables + almacén del plan 2035.
3) Ruta ritmo IEA (gobernamental): ×1,12 (7 GW/año 2026-2031) + almacén PNIEC ampliado.
4) Capacidad hoy por tecnología desde el registro de plantas (RAIPEE/ELECTRA).
"""
import json
from sim_v4 import run_closed

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]
LOLE_TARGET = 1.5

BASE = dict(demand_gwh=480000, nuclear_gw=0.0, hydro_gw=16.8, hydro_energy_gwh=34000,
            hidro_nueva_gw=3.3, hidro_nueva_gwh=6700, csp_gw=5, csp_gwh=50,
            import_gw=5, export_gw=4, dr_gw=6, desal_gw=10, desal_gwh=14000)

def h2_block(gwh):
    if gwh == 0:
        return dict(h2_elec_gw=0, h2_gwh=0.5, h2_turb_gw=0)
    return dict(h2_elec_gw=max(10, gwh/100), h2_gwh=float(gwh), h2_turb_gw=gwh/100*1.75)

def sim(cfg):
    loles, eens, verts = [], [], []
    for y in YEARS:
        r = run_closed(year=y, estacional=True, aportacion_variable=True, **cfg)
        loles.append(r["no_servida_horas"]); eens.append(r["no_servida_gwh"]); verts.append(r["vertido_gwh"])
    return loles, eens, verts

res = {}
# --- 1) Frontera fina ---
for rf in [2.0, 2.2]:
    for pump in [1000, 1500, 2000, 2500]:
        for batt in [400, 600, 800]:
            for h2 in [0, 2000, 3000, 4000]:
                cfg = dict(BASE)
                cfg.update(wind_gw=130*rf, solar_gw=110*rf,
                           pump_gw=pump/15.0, pump_gwh=float(pump),
                           batt_gw=batt/5.0, batt_gwh=float(batt), **h2_block(h2))
                loles, eens, verts = sim(cfg)
                k = f"rf{rf}_p{pump}_b{batt}_h{h2}"
                res[k] = {"rf": rf, "pump": pump, "batt": batt, "h2": h2,
                          "worst_lole": max(loles), "lole": loles,
                          "eens_peor": max(eens), "vertido_med": round(sum(verts)/5),
                          "cumple": max(loles) <= LOLE_TARGET}

cumple = {k: v for k, v in res.items() if v["cumple"]}
print(f"Frontera fina: {len(res)} configs, {len(cumple)} cumplen")
# coste aproximado de almacén (G€): bombeo marino 2000 €/kW + cerrado 1450 €/kW (mix), batt 153 €/kWh, H₂ 3680 €/kWh-elec... usar rangos del plan 2035
def capex_almacen(pump, batt, h2):
    # bombeo mixto marino/cerrado: 1100-2500 €/kW sobre potencia (pump GWh /15 h = GW; 1 GW×1600 €/kW = 1,6 G€)
    pw_gw = pump/15.0
    pump_lo, pump_hi = pw_gw*1.1, pw_gw*2.5  # G€
    batt_lo, batt_hi = batt*0.128, batt*0.178  # G€ (128-178 €/kWh)
    elec_gw = max(10, h2/100) if h2 else 0
    turb_gw = (h2/100*1.75) if h2 else 0
    h2_lo = h2*0.010 + elec_gw*1.6 + turb_gw*0.6   # almacén 10 €/kWh + elec 1600 €/kW + turbina 600 €/kW
    h2_hi = h2*0.050 + elec_gw*1.6 + turb_gw*1.2   # almacén 50 €/kWh + turbina 1200 €/kW
    return pump_lo+pump_hi, batt_lo+batt_hi, h2_lo, h2_hi

print("\nConfiguraciones que cumplen, ordenadas por CAPEX de almacén (mid):")
rows = []
for k, v in cumple.items():
    pmid, bmid, hlo, hhi = capex_almacen(v["pump"], v["batt"], v["h2"])
    plo, phi = v["pump"]/15.0*1.1, v["pump"]/15.0*2.5
    blo, bhi = v["batt"]*0.128, v["batt"]*0.178
    mid = pmid + bmid + (hlo+hhi)/2
    rows.append((mid, k, v, (plo, phi), (blo, bhi), (hlo, hhi)))
rows.sort()
for mid, k, v, pr, br, hr in rows[:25]:
    print(f"  {k:24s} LOLE {v['worst_lole']:5.1f} h | vertido {v['vertido_med']/1000:4.0f} TWh | almacén {mid:5.0f} G€ (bombeo {pr[0]:.0f}-{pr[1]:.0f}, batt {br[0]:.0f}-{br[1]:.0f}, H₂ {hr[0]:.0f}-{hr[1]:.0f})")

# --- 2) Ruta nuclear (perímetro 2035: 25 GW nuclear + ×1,0 + almacén moderado) ---
cfg_nuc = dict(BASE)
cfg_nuc.update(wind_gw=130, solar_gw=110, nuclear_gw=25,
               pump_gw=15.0, pump_gwh=150, batt_gw=35.0, batt_gwh=180,
               h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45, desal_gw=0, desal_gwh=0)
loles, eens, verts = sim(cfg_nuc)
res["RUTA_NUCLEAR_25GW"] = {"worst_lole": max(loles), "lole": loles, "eens_peor": max(eens),
                            "vertido_med": round(sum(verts)/5), "cumple": max(loles) <= LOLE_TARGET}
print(f"\nRuta nuclear 25 GW (×1,0 ren + H₂ 25/2500/45): peor LOLE {max(loles):.1f} h | vertido {sum(verts)/5/1000:.0f} TWh")

# --- 3) Ruta ritmo IEA (gobernamental): 7 GW/año → ×1,12 en 2050 ---
cfg_iea = dict(BASE)
cfg_iea.update(wind_gw=146, solar_gw=123,  # 130×1.12, 110×1.12
               pump_gw=15.0, pump_gwh=150, batt_gw=45.0, batt_gwh=225,  # PNIEC 22,5 GWh ×10
               h2_elec_gw=12, h2_gwh=1200, h2_turb_gw=20, desal_gw=0, desal_gwh=0)
loles, eens, verts = sim(cfg_iea)
res["RUTA_IEA_7GW_AÑO"] = {"worst_lole": max(loles), "lole": loles, "eens_peor": max(eens),
                           "vertido_med": round(sum(verts)/5), "cumple": max(loles) <= LOLE_TARGET}
print(f"Ruta ritmo IEA 7 GW/año (×1,12 + PNIEC almacén): peor LOLE {max(loles):.1f} h | EENS {max(eens):.0f} GWh | vertido {sum(verts)/5/1000:.0f} TWh")

# --- 4) Capacidad hoy por tecnología (registro de plantas) ---
plantas = json.load(open('/home/nan/Projects/OpenInfraES/datos/plantas.geojson'))
from collections import defaultdict
cap = defaultdict(float); cnt = defaultdict(int)
for f in plantas['features']:
    p = f['properties']
    tech = (p.get('technology_normalized') or p.get('category') or '?').lower()
    mw = p.get('installed_capacity_mw') or p.get('installed_capacity_mw_electra') or 0
    cap[tech] += mw; cnt[tech] += 1
print("\nCapacidad instalada por tecnología (registro RAIPEE/ELECTRA, 5.797 plantas):")
for t in sorted(cap, key=cap.get, reverse=True):
    print(f"  {t:22s} {cap[t]/1000:8.1f} GW ({cnt[t]} plantas)")

with open(f"{OUT}/sweep_2050_fino.json", "w") as fp:
    json.dump(res, fp, indent=2, ensure_ascii=False)
print("\nGuardado sweep_2050_fino.json")