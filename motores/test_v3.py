#!/usr/bin/env python3
"""Test de regresión v3-vs-v2 + descomposición estacional/aportación + delta caso base.

1. REGRESIÓN: v3 en modo plano (estacional=False, aportacion_variable=False,
   hidro_nueva=0) debe reproducir EXACTAMENTE v2 en los 5 años y todos los campos.
2. DESCOMPOSICIÓN: aislar el efecto de (a) perfil estacional y (b) aportación
   variable por año, sobre el LOLE/EENS del caso base.
3. DELTA CASO BASE: v3 (estacional + aportación variable) vs v2, por año.
"""
import json
from sim_v2 import run_closed as run_v2
from sim_v3 import run_closed as run_v3

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
YEARS = [2021, 2022, 2023, 2024, 2025]

# Caso base del plan (run_v2.py, config B_puente_nuclear)
BASE = dict(hydro_gw=16.8, hydro_energy_gwh=34000, csp_gw=5, csp_gwh=50,
            batt_gw=35, batt_gwh=180, pump_gw=15, pump_gwh=150,
            import_gw=5, export_gw=4, dr_gw=6)
CFG = dict(demand_gwh=430000, wind_gw=130, solar_gw=110, nuclear_gw=7.1,
           h2_elec_gw=22, h2_gwh=2000, h2_turb_gw=40, **BASE)

# ---- 1. REGRESIÓN ----
print("=" * 70)
print("1. TEST DE REGRESIÓN — v3 (plano) vs v2, todos los campos compartidos")
print("=" * 70)
reg_ok = True
reg_detail = {}
for y in YEARS:
    r2 = run_v2(year=y, **CFG)
    r3 = run_v3(year=y, **CFG)  # modo plano por defecto
    shared = sorted(set(r2) & set(r3))
    diffs = [(c, r2[c], r3[c]) for c in shared if r2[c] != r3[c]]
    reg_detail[y] = {"campos_compartidos": len(shared), "diferencias": len(diffs),
                     "lole_v2": r2["no_servida_horas"], "lole_v3": r3["no_servida_horas"]}
    if diffs:
        reg_ok = False
        print(f"  {y}: DIFIERE en {len(diffs)} campos:")
        for c, a, b in diffs[:10]:
            print(f"      {c}: v2={a}  v3={b}")
    else:
        print(f"  {y}: OK — {len(shared)} campos idénticos | LOLE v2=v3={r2['no_servida_horas']} h | EENS={r2['no_servida_gwh']} GWh")
print(f"\n  REGRESIÓN: {'PASS ✓ — v3 plano reproduce v2 exactamente' if reg_ok else 'FAIL ✗'}")

# ---- 2+3. DESCOMPOSICIÓN Y DELTA ----
print("\n" + "=" * 70)
print("2/3. CASO BASE — v2 vs v3 (estacional+variable) y descomposición")
print("=" * 70)
variantes = {
    "v2_plano_34TWh":      dict(),  # referencia v2
    "v3_solo_estacional":  dict(estacional=True, aportacion_variable=False),
    "v3_solo_aportacion":  dict(estacional=False, aportacion_variable=True),
    "v3_estacional+variable": dict(estacional=True, aportacion_variable=True),
}
res = {name: {} for name in variantes}
for name, extra in variantes.items():
    runner = run_v2 if name == "v2_plano_34TWh" else run_v3
    for y in YEARS:
        res[name][y] = runner(year=y, **CFG, **extra)

print(f"\n{'Año':>5} | {'v2 LOLE':>8} {'v3 LOLE':>8} {'Δ':>6} | {'v2 EENS':>8} {'v3 EENS':>8} {'Δ':>7} | {'hidro v3':>9} {'inv%':>5}")
print("-" * 88)
delta_lole = delta_eens = 0.0
for y in YEARS:
    a = res["v2_plano_34TWh"][y]; b = res["v3_estacional+variable"][y]
    dl = b["no_servida_horas"] - a["no_servida_horas"]
    de = b["no_servida_gwh"] - a["no_servida_gwh"]
    delta_lole += dl; delta_eens += de
    print(f"{y:>5} | {a['no_servida_horas']:>8} {b['no_servida_horas']:>8} {dl:>+6} | {a['no_servida_gwh']:>8} {b['no_servida_gwh']:>8} {de:>+7.1f} | {b['presupuesto_hidro_gwh']:>9} {b['hidro_invierno_frac']*100:>5.1f}")
print("-" * 88)
worst_v2 = max(res["v2_plano_34TWh"][y]["no_servida_horas"] for y in YEARS)
worst_v3 = max(res["v3_estacional+variable"][y]["no_servida_horas"] for y in YEARS)
print(f"PEOR AÑO: v2 = {worst_v2} h  →  v3 = {worst_v3} h  (Δ {worst_v3-worst_v2:+} h)")
print(f"Σ LOLE 5 años: Δ {delta_lole:+} h | Σ EENS: Δ {delta_eens:+.1f} GWh")

# Descomposición: contribución de cada corrección al peor año
print("\nDescomposición (LOLE peor año):")
for name in variantes:
    w = max(res[name][y]["no_servida_horas"] for y in YEARS)
    print(f"  {name:>24}: {w} h")

# Guardar
json.dump({"regresion_pass": reg_ok, "reg_detail": reg_detail,
           "variantes": {n: {str(y): {"lole": res[n][y]["no_servida_horas"],
                                       "eens": res[n][y]["no_servida_gwh"],
                                       "presupuesto_hidro_gwh": res[n][y].get("presupuesto_hidro_gwh")}
                              for y in YEARS} for n in variantes},
           "peor_anio_v2": worst_v2, "peor_anio_v3": worst_v3},
          open(f"{OUT}/test_v3_resultado.json", "w"), indent=1)
print(f"\nGuardado test_v3_resultado.json")