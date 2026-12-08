#!/usr/bin/env python3
"""Matriz COMPLETA publicada del informe, reejecutada con v2 y v3 lado a lado.
Reproduce EXACTAMENTE los configs de run_v2.py / sweep_f5.py / tabla §13.8.
Guarda reejecucion_completa_v3.json. No pisa resultados_v2.json.
"""
import json, os
from sim_v2 import run_closed as rc2
from sim_v3 import run_closed as rc3

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]
VOLL = 22879.0  # €/MWh

BASE = dict(hydro_gw=16.8, hydro_energy_gwh=34000, csp_gw=5, csp_gwh=50,
            batt_gw=35, batt_gwh=180, pump_gw=15, pump_gwh=150,
            import_gw=5, export_gw=4, dr_gw=6)
CONF = {
  "B_puente_nuclear": dict(demand_gwh=430000, wind_gw=130, solar_gw=110, nuclear_gw=7.1, h2_elec_gw=22, h2_gwh=2000, h2_turb_gw=40, **BASE),
  "B_plus_firmeza":   dict(demand_gwh=430000, wind_gw=130, solar_gw=110, nuclear_gw=7.1, h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45, **BASE),
  "A_sin_nuclear":    dict(demand_gwh=430000, wind_gw=160, solar_gw=140, nuclear_gw=0,   h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45, **BASE),
}
cfgA = dict(CONF["A_sin_nuclear"]); cfgA["dr_gw"] = 0; cfgA["import_gw"] = 0
CONF["A_sin_flexibilidad"] = cfgA

def runboth(cfg, years=YEARS):
    lole2, lole3, eens2, eens3 = [], [], [], []
    r3map = {}
    for y in years:
        r2 = rc2(year=y, **cfg); r3 = rc3(year=y, estacional=True, aportacion_variable=True, **cfg)
        lole2.append(r2["no_servida_horas"]); lole3.append(r3["no_servida_horas"])
        eens2.append(round(r2["no_servida_gwh"], 1)); eens3.append(round(r3["no_servida_gwh"], 1))
        r3map[y] = {"lole": r3["no_servida_horas"], "eens": round(r3["no_servida_gwh"], 1),
                    "ns_pct": round(r3["no_servida_gwh"] / r3["demanda_gwh"] * 100, 2),
                    "deficit_ger": round(r3["no_servida_gwh"] * 1000 * VOLL / 1e9, 0),
                    "vertido_twh": round(r3["vertido_gwh"] / 1000, 1),
                    "hidro_res_gwh": round(r3["hydro_res_gwh"], 1), "hidro_ros_gwh": round(r3["hydro_ros_gwh"], 1),
                    "wind_gwh": r3["wind_gwh"], "solar_gwh": r3["solar_gwh"], "nuclear_gwh": r3["nuclear_gwh"],
                    "presupuesto": r3["presupuesto_hidro_gwh"], "invierno_frac": r3["hidro_invierno_frac"]}
    return {"lole_v2": lole2, "lole_v3": lole3, "eens_v2": eens2, "eens_v3": eens3,
            "worst_v2": max(lole2), "worst_v3": max(lole3), "det_v3": r3map}

R = {}
print("=" * 100)
print("CONFIGS MULTI-AÑO (B / B+ / A / A-sin-flex)")
print("=" * 100)
for name, cfg in CONF.items():
    r = runboth(cfg); R[name] = r
    print(f"\n{name}:")
    print(f"  LOLE v2: {r['lole_v2']}  (peor {r['worst_v2']})")
    print(f"  LOLE v3: {r['lole_v3']}  (peor {r['worst_v3']})  Δ {r['worst_v3']-r['worst_v2']:+}")
    print(f"  EENS v3: {r['eens_v3']} GWh")
    print(f"  déficit v3 (G€/año): {[r['det_v3'][y]['deficit_ger'] for y in YEARS]}")
    print(f"  NS% v3: {[r['det_v3'][y]['ns_pct'] for y in YEARS]}")

print("\n" + "=" * 100); print("SENSIBILIDAD DR (2025)"); print("=" * 100)
R["sens_DR"] = {}
for cname in ["B_puente_nuclear", "A_sin_nuclear"]:
    R["sens_DR"][cname] = {}
    for dr in [0, 3, 6, 10, 20]:
        cfg = dict(CONF[cname]); cfg["dr_gw"] = dr
        r2 = rc2(year=2025, **cfg); r3 = rc3(year=2025, estacional=True, aportacion_variable=True, **cfg)
        R["sens_DR"][cname][str(dr)] = {"lole_v2": r2["no_servida_horas"], "lole_v3": r3["no_servida_horas"],
                                         "eens_v2": round(r2["no_servida_gwh"], 1), "eens_v3": round(r3["no_servida_gwh"], 1)}
        print(f"  {cname} DR={dr:2d}: v2 LOLE {r2['no_servida_horas']:4} h | v3 LOLE {r3['no_servida_horas']:4} h | v3 EENS {r3['no_servida_gwh']:7.0f}")

print("\n" + "=" * 100); print("SENSIBILIDAD DEMANDA (2025, B)"); print("=" * 100)
R["sens_demanda"] = {}
for dem in [400000, 430000, 480000]:
    cfg = dict(CONF["B_puente_nuclear"]); cfg["demand_gwh"] = dem
    r2 = rc2(year=2025, **cfg); r3 = rc3(year=2025, estacional=True, aportacion_variable=True, **cfg)
    R["sens_demanda"][str(dem)] = {"lole_v2": r2["no_servida_horas"], "lole_v3": r3["no_servida_horas"],
                                    "eens_v2": round(r2["no_servida_gwh"], 1), "eens_v3": round(r3["no_servida_gwh"], 1),
                                    "ns_pct_v3": round(r3["no_servida_gwh"] / dem * 100, 2),
                                    "vertido_v3_twh": round(r3["vertido_gwh"] / 1000, 1),
                                    "deficit_ger": round(r3["no_servida_gwh"] * 1000 * VOLL / 1e9, 0)}
    print(f"  {dem/1000:.0f} TWh: v2 LOLE {r2['no_servida_horas']} h | v3 LOLE {r3['no_servida_horas']} h | v3 EENS {r3['no_servida_gwh']:.0f} GWh ({r3['no_servida_gwh']/dem*100:.2f}%) | déficit {r3['no_servida_gwh']*1000*VOLL/1e9:.0f} G€")

print("\n" + "=" * 100); print("BARRIDO NUCLEAR (sweep_f5 config: H₂ 2500, almacén 2830 GWh)"); print("=" * 100)
NUC = dict(demand_gwh=430000, wind_gw=130, solar_gw=110, h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45,
           hydro_gw=16.8, hydro_energy_gwh=34000, csp_gw=5, csp_gwh=50,
           batt_gw=35, batt_gwh=180, pump_gw=15, pump_gwh=150, import_gw=5, export_gw=4, dr_gw=6)
R["nuclear"] = {}
for n in [15, 20, 25, 30, 40]:
    cfg = dict(NUC); cfg["nuclear_gw"] = n
    r = runboth(cfg); R["nuclear"][str(n)] = r
    print(f"  Nuclear {n:2d} GW: v2 peor {r['worst_v2']:5.1f} h {r['lole_v2']} | v3 peor {r['worst_v3']:5.1f} h {r['lole_v3']} | Δ {r['worst_v3']-r['worst_v2']:+.1f} | {'CUMPLE' if r['worst_v3']<=1.5 else 'no'}")

print("\n" + "=" * 100); print("TABLA RUTAS §13.8 (sin nuclear, almacén 2830 GWh)"); print("=" * 100)
RUTAS = dict(demand_gwh=430000, nuclear_gw=0, h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45,
             hydro_gw=16.8, hydro_energy_gwh=34000, csp_gw=5, csp_gwh=50,
             batt_gw=35, batt_gwh=180, pump_gw=15, pump_gwh=150, import_gw=5, export_gw=4, dr_gw=6)
R["rutas"] = {}
for f, (w, s) in {1.0: (130, 110), 1.5: (195, 165), 2.0: (260, 220), 2.2: (286, 242), 3.0: (390, 330)}.items():
    cfg = dict(RUTAS); cfg["wind_gw"] = w; cfg["solar_gw"] = s
    r = runboth(cfg); R["rutas"][str(f)] = r
    print(f"  ×{f} ({w}/{s} GW): v2 peor {r['worst_v2']:6.1f} h | v3 peor {r['worst_v3']:6.1f} h | Δ {r['worst_v3']-r['worst_v2']:+.1f} | {'CUMPLE' if r['worst_v3']<=1.5 else 'no'}")

print("\n" + "=" * 100); print("BALANCES v3 (2025) — verificación conservación"); print("=" * 100)
R["balances_v3"] = {}
for cname in ["B_puente_nuclear", "B_plus_firmeza", "A_sin_nuclear", "A_sin_flexibilidad"]:
    r3 = rc3(year=2025, estacional=True, aportacion_variable=True, **CONF[cname])
    gen = r3["wind_gwh"] + r3["solar_gwh"] + r3["nuclear_gwh"] + r3["hydro_ros_gwh"] + r3["hydro_res_gwh"]
    supply = gen + r3["importes_gwh"]
    served = r3["demanda_gwh"] - r3["dr_gwh"] - r3["no_servida_gwh"]
    use = served + r3["storage_loss_gwh"] + r3["exportes_gwh"] + r3["vertido_gwh"]
    resid = supply - use
    R["balances_v3"][cname] = {"gen_twh": round(gen/1000, 1), "supply_twh": round(supply/1000, 1),
                                "use_twh": round(use/1000, 1), "residuo_twh": round(resid/1000, 3),
                                "hidro_twh": round((r3["hydro_ros_gwh"]+r3["hydro_res_gwh"])/1000, 1),
                                "vertido_twh": round(r3["vertido_gwh"]/1000, 1)}
    print(f"  {cname}: oferta {supply/1000:.1f} TWh = uso {use/1000:.1f} TWh | residuo {resid/1000:+.3f} TWh | hidro {(r3['hydro_ros_gwh']+r3['hydro_res_gwh'])/1000:.1f} TWh | vertido {r3['vertido_gwh']/1000:.1f} TWh")

json.dump(R, open(f"{OUT}/reejecucion_completa_v3.json", "w"), indent=1)
print(f"\nGuardado reejecucion_completa_v3.json")