#!/usr/bin/env python3
"""Costes y cronograma del Plan Alternativo 2050 (sin nuclear nueva).

Modelo de costes (§1 lcoe-cfd-firmeza.md):
  LCOE (€/MWh) = (CAPEX_eur/kW × CRF + OPEX_eur/kW·año) / (8760 × CF)
  CRF(w,n) = w·(1+w)^n / ((1+w)^n - 1),  w = WACC = 6%
  Reposición de baterías: CRF(12) anualiza el CAPEX con ciclo de reposición cada 12 años.
  Perímetro común: RENOVABLES + FIRMEZA + ALMACÉN + DESALACIÓN + RED (CAPEX sistema completo).
  Coste por MWh ENTREGADO: denominador = demanda servida (480 TWh), no generada.

Unidades: CAPEX [G€] = GW × (€/kW) / 1000  (1 GW × 1 €/kW = 1e6 € = 0.001 G€).
          CAPEX [G€] = GWh × (€/kWh) / 1000 (1 GWh × 1 €/kWh = 1e6 € = 0.001 G€).

Cronograma: fracción f del objetivo desplegada linealmente 2026-2050; se simula
el motor v4 con f×objetivo y se busca f* donde peor-LOLE ≤ 1,5 h → año de fiabilidad.
"""
import json
from sim_v4 import run_closed

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
WACC = 0.06
VOLL = 22879.0          # €/MWh (BOE-A-2025-14438)
DEMAND_GWH = 480000     # 480 TWh escenario electrificación
YEARS_SIM = [2021, 2022, 2023, 2024, 2025]
LOLE_TARGET = 1.5

# --- Capacidad HOY (registro RAIPEE/ELECTRA, OpenInfraES datos/plantas.geojson) ---
HOY = {"wind_gw": 31.3, "solar_gw": 27.2, "hydro_gw": 16.8, "nuclear_gw": 7.1,
       "pump_gw": 3.4, "ccgt_gw": 24.6}

# --- CAPEX/OPEX por tecnología (fuentes plan 2035 + IRENA/BNEF/IDAE/Enagás) ---
CAPEX = {  # €/kW o €/kWh
    "wind": (781, 1000), "solar": (642, 851), "batt": (128, 178),   # €/kWh
    "pump_marino": (1500, 2500), "pump_cerrado": (1100, 1800),       # €/kW
    "h2_elec": 1600, "h2_turb": (600, 1200), "h2_sto": (10, 50),    # €/kW, €/kWh
    "desal": (8, 15),      # G€ (doble capacidad española actual, bottom-up 1.200-1.800 €/(m³/d))
    "grid": (18, 24),      # G€ (REE 13,6 + refuerzo distribuido)
    "nuclear": (6000, 9000),  # €/kW nueva gran reactor (no SMR 18-31k)
}
OPEX = {  # €/kW-año (o % CAPEX/año)
    "wind": 25, "solar": 12, "batt_pct": 0.02, "pump": 45, "pump_marino_pct": 1.25,
    "h2_elec_pct": 0.035, "grid_pct": 0.015, "desal_pct": 0.03, "hydro": 15,
}
LIFE = {"wind": 25, "solar": 25, "batt": 12, "pump": 40, "h2": 20, "desal": 25,
        "grid": 40, "hydro": 50, "nuclear": 40}

def crf(w, n):
    return w * (1 + w)**n / ((1 + w)**n - 1)

def capex_gw(gw, eur_kw):
    return gw * eur_kw / 1000.0

def capex_gwh(gwh, eur_kwh):
    return gwh * eur_kwh / 1000.0

def ruta(nombre, desc, wind_total, solar_total, pump_gwh, batt_gwh, h2_gwh,
         nuclear_gw=0, desal_gwh_absorb=14000, pump_marino_frac=0.35):
    """CAPEX sistema completo (G€) + anualizado + OPEX + LCOE sistema."""
    w_new = max(0, wind_total - HOY["wind_gw"])
    s_new = max(0, solar_total - HOY["solar_gw"])
    # Renovables nuevas (rango medio)
    ren_lo = capex_gw(w_new, 781) + capex_gw(s_new, 642)
    ren_hi = capex_gw(w_new, 1000) + capex_gw(s_new, 851)
    ren_mid = (ren_lo + ren_hi) / 2
    # Bombeo (marino + cerrado)
    pw_gw = pump_gwh / 15.0
    pm_gw = pw_gw * pump_marino_frac; pc_gw = pw_gw * (1 - pump_marino_frac)
    pump_lo = capex_gw(pm_gw, 1500) + capex_gw(pc_gw, 1100)
    pump_hi = capex_gw(pm_gw, 2500) + capex_gw(pc_gw, 1800)
    pump_mid = (pump_lo + pump_hi) / 2
    # Baterías
    batt_lo = capex_gwh(batt_gwh, 128); batt_hi = capex_gwh(batt_gwh, 178)
    batt_mid = (batt_lo + batt_hi) / 2
    # H₂
    if h2_gwh > 0:
        elec_gw = max(10, h2_gwh / 100); turb_gw = h2_gwh / 100 * 1.75
        h2_lo = capex_gwh(h2_gwh, 10) + capex_gw(elec_gw, 1600) + capex_gw(turb_gw, 600)
        h2_hi = capex_gwh(h2_gwh, 50) + capex_gw(elec_gw, 1600) + capex_gw(turb_gw, 1200)
    else:
        elec_gw = turb_gw = 0; h2_lo = h2_hi = 0
    h2_mid = (h2_lo + h2_hi) / 2
    # Nuclear (solo ruta de comparación)
    nuc_lo = capex_gw(nuclear_gw, 6000) if nuclear_gw else 0
    nuc_hi = capex_gw(nuclear_gw, 9000) if nuclear_gw else 0
    nuc_mid = (nuc_lo + nuc_hi) / 2
    # Desalación + red
    desal_lo, desal_hi = CAPEX["desal"]; grid_lo, grid_hi = CAPEX["grid"]
    desal_mid = (desal_lo + desal_hi) / 2; grid_mid = (grid_lo + grid_hi) / 2

    tot_lo = ren_lo + pump_lo + batt_lo + h2_lo + nuc_lo + desal_lo + grid_lo
    tot_hi = ren_hi + pump_hi + batt_hi + h2_hi + nuc_hi + desal_hi + grid_hi
    tot_mid = (tot_lo + tot_hi) / 2

    # Anualizado CAPEX (CRF por vida útil)
    ann_capex = (capex_gw(w_new, (781+1000)/2) * crf(WACC, LIFE["wind"])
                 + capex_gw(s_new, (642+851)/2) * crf(WACC, LIFE["solar"])
                 + pump_mid * crf(WACC, LIFE["pump"])
                 + batt_mid * crf(WACC, LIFE["batt"])
                 + h2_mid * crf(WACC, LIFE["h2"])
                 + nuc_mid * crf(WACC, LIFE["nuclear"])
                 + desal_mid * crf(WACC, LIFE["desal"])
                 + grid_mid * crf(WACC, LIFE["grid"]))
    # OPEX anual (G€/año): €/kW-año × GW / 1000 = G€; baterías 2% del CAPEX; H₂ 3,5% del CAPEX elec
    opex = (w_new * OPEX["wind"] + s_new * OPEX["solar"]
            + HOY["wind_gw"] * OPEX["wind"] + HOY["solar_gw"] * OPEX["solar"]
            + pw_gw * OPEX["pump"] * (1 + (OPEX["pump_marino_pct"] - 1) * pump_marino_frac)
            + elec_gw * 1600 * OPEX["h2_elec_pct"] / 1000
            + grid_mid * OPEX["grid_pct"]
            + HOY["hydro_gw"] * OPEX["hydro"]
            + batt_mid * OPEX["batt_pct"]) / 1000.0
    # Combustible nuclear (si aplica): ~9 €/MWh × 85% CF × 8760 h × GW
    fuel = nuclear_gw * 0.85 * 8760 * 9 / 1e6 if nuclear_gw else 0  # G€/año

    total_anual = ann_capex + opex + fuel
    # LCOE sistema: coste anual total [G€]×1e9 [€] / demanda servida [GWh]×1000 [MWh] = €/MWh
    lcoe_sistema = total_anual * 1e9 / (DEMAND_GWH * 1000)

    return {
        "nombre": nombre, "desc": desc,
        "wind_total_gw": wind_total, "solar_total_gw": solar_total,
        "ren_nuevas_gw": round(w_new + s_new, 1),
        "pump_gwh": pump_gwh, "pump_potencia_gw": round(pw_gw, 1),
        "batt_gwh": batt_gwh, "h2_gwh": h2_gwh, "nuclear_gw": nuclear_gw,
        "capex_lo_g": round(tot_lo, 1), "capex_hi_g": round(tot_hi, 1), "capex_mid_g": round(tot_mid, 1),
        "capex_anual_g": round(ann_capex, 2), "opex_g": round(opex, 2),
        "combustible_g": round(fuel, 2), "total_anual_g": round(total_anual, 2),
        "lcoe_sistema_eur_mwh": round(lcoe_sistema, 1),
        "crf_batt_12a": round(crf(WACC, 12), 4), "crf_pump_40a": round(crf(WACC, 40), 4),
    }

# --- Candidatas (del barrido sweep_2050: todas cumplen LOLE ≤1,5 h en 5 años ERA5) ---
candidatas = [
    ruta("A · Mar y aldea (recomendada)",
         "×2,2 ren (286 eólica+242 FV) + bombeo 2.500 GWh (marino 35%+cerrado 65%) + baterías 600 GWh distribuidas + desalación 14 TWh. LOLE 0 h.",
         286, 242, 2500, 600, 0, pump_marino_frac=0.35),
    ruta("B · H₂ sin megaobra",
         "×2,2 ren + bombeo 1.000 GWh + baterías 400 GWh + H₂ 4.000 GWh (electrólisis 40 GW). LOLE 0 h. Menos obra civil, más riesgo tecnológico.",
         286, 242, 1000, 400, 4000, pump_marino_frac=0.5),
    ruta("C · ×2,5 mínimo almacén",
         "×2,5 ren (325+275 GW) + bombeo 2.000 GWh + baterías 400 GWh + desalación. LOLE 0 h. Más renovables, más vertido, más suelo.",
         325, 275, 2000, 400, 0, pump_marino_frac=0.35),
]
comparacion = [
    ruta("Ruta nuclear 25 GW (comparativa, David la excluye)",
         "25 GW nuclear nueva + ×1,0 ren + H₂ 2.500 GWh. LOLE 21 h en 480 TWh → NO cumple el estándar sin más nuclear.",
         130, 110, 150, 180, 2500, nuclear_gw=25, desal_gwh_absorb=0),
    ruta("Ruta ritmo IEA 7 GW/año (gobernamental)",
         "×1,12 ren (146+123 GW) + almacén PNIEC ampliado. LOLE 1.255 h → NO cumple. Coste déficit 644 G€/año.",
         146, 123, 150, 225, 0, desal_gwh_absorb=0),
]

print("=== COSTES PLAN ALTERNATIVO 2050 (perímetro: sistema completo) ===\n")
for r in candidatas + comparacion:
    print(f"{r['nombre']}")
    print(f"  CAPEX {r['capex_lo_g']}-{r['capex_hi_g']} G€ (mid {r['capex_mid_g']}) | anual {r['capex_anual_g']} G€/año + OPEX {r['opex_g']} + comb {r['combustible_g']}")
    print(f"  LCOE sistema {r['lcoe_sistema_eur_mwh']} €/MWh entregado (480 TWh) | CRF batt12 {r['crf_batt_12a']}, pump40 {r['crf_pump_40a']}\n")

# --- Cronograma: año de fiabilidad (fracción f del objetivo, despliegue lineal) ---
print("=== CRONOGRAMA: ¿cuándo se alcanza LOLE ≤1,5 h? ===")
objetivo = candidatas[0]  # candidata A
W_obj = objetivo["wind_total_gw"]; S_obj = objetivo["solar_total_gw"]
P_obj = objetivo["pump_gwh"]; B_obj = objetivo["batt_gwh"]
crono = []
for f in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
    cfg = dict(demand_gwh=DEMAND_GWH, nuclear_gw=0, hydro_gw=16.8, hydro_energy_gwh=34000,
               hidro_nueva_gw=3.3*f, hidro_nueva_gwh=6700*f, csp_gw=5, csp_gwh=50,
               import_gw=5, export_gw=4, dr_gw=6, desal_gw=10*f, desal_gwh=14000*f,
               wind_gw=HOY["wind_gw"] + (W_obj - HOY["wind_gw"]) * f,
               solar_gw=HOY["solar_gw"] + (S_obj - HOY["solar_gw"]) * f,
               pump_gw=P_obj / 15.0 * f, pump_gwh=P_obj * f,
               batt_gw=B_obj / 5.0 * f, batt_gwh=B_obj * f,
               h2_elec_gw=0, h2_gwh=0.5, h2_turb_gw=0)
    loles = []
    for y in YEARS_SIM:
        rr = run_closed(year=y, estacional=True, aportacion_variable=True, **cfg)
        loles.append(rr["no_servida_horas"])
    worst = max(loles)
    anio = 2026 + f * 24  # despliegue lineal 2026-2050
    crono.append({"f": f, "anio_aprox": round(anio, 1), "worst_lole": worst,
                  "cumple": worst <= LOLE_TARGET})
    marca = "✓" if worst <= LOLE_TARGET else "✗"
    print(f"  f={f:.0%} (~{anio:.0f}): peor LOLE {worst:7.1f} h {marca}")

with open(f"{OUT}/costes_2050.json", "w") as fp:
    json.dump({"candidatas": candidatas, "comparacion": comparacion,
               "cronograma": crono, "hoy_gw": HOY,
               "metodo": {"WACC": WACC, "VOLL": VOLL, "demand_twh": 480,
                          "perimetro": "sistema completo (ren+firmeza+almacén+desal+red)",
                          "reposicion_batt": "CRF(12 años)", "fuentes": "plan 2035 + IRENA/BNEF/IDAE/Enagás"}},
              fp, indent=2, ensure_ascii=False)
print("\nGuardado costes_2050.json")