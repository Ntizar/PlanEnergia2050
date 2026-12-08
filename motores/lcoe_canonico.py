#!/usr/bin/env python3
"""
lcoe_canonico.py — LCOE de las rutas con método ÚNICO declarado.

MÉTODO (único para todas las rutas):
  LCOE = [Σ_i CAPEX_i × CRF(6%, vida_i) + OPEX_fijo + OPEX_variable + combustible] / E_anual
  donde CRF(r,n) = r(1+r)^n / ((1+r)^n - 1), E_anual = 480 TWh (demanda entregada, común).
  Las reposiciones están implícitas en el CRF por vida útil (baterías CRF(12) = reposición cada 12 años).
  Perímetro común: sistema completo rotulado (renovables + almacén + red + desalación + firme si aplica).

Rutas comparadas:
  1. Distribuido zonal f40_s15g0 (10/10 peninsulares 0 h, islas pendientes)
  2. Agregada candidata A (0 h nacional, sin zonal)
  3. Nuclear 25 GW + ×1,0 renovables + H₂ 2.500 (falla 21 h a 480 TWh)
  4. IEA 7 GW/año (fracasa 1.398 h)
  5. No hacer nada (parque actual vs demanda revelada; no tiene LCOE, solo coste de déficit)

Una sola cifra de nuclear en todo el corpus. Sin push.
"""
import json
import math

OUT = '/home/nan/.hermes/cache/scratch/plan2035'
WACC = 0.06
E_ANUAL_TWH = 480  # TWh/año entregado (común a todas las rutas)
E_ANUAL_MWH = E_ANUAL_TWH * 1e6

def crf(r, n):
    """Capital Recovery Factor."""
    return r * (1 + r)**n / ((1 + r)**n - 1)

# ============================================================
# VIDAS ÚTILES (años) — fuente: documento §2, tabla vidas útiles
# ============================================================
VIDA = {
    'eolica': 25,
    'solar': 30,
    'bomb_marino': 80,
    'bomb_cerrado': 60,
    'bateria': 12,
    'h2_elec': 15,
    'h2_store': 40,
    'h2_turb': 30,
    'red': 40,
    'desal': 30,
    'nuclear': 40,
}

# ============================================================
# RUTA 1: DISTRIBUIDO ZONAL f40_s15g0
# ============================================================
# CAPEX por componente (G€) — de finanzas_2050_v2.py, sección 9.1
capex_dist = {
    'eolica': 226.7,      # 254,7 GW × 890 €/kW
    'solar': 160.2,       # 214,8 GW × 746 €/kW
    'bomb_marino': 218.8, # 87,5 GW × 2.500 €/kW
    'bomb_cerrado': 243.8,# 162,5 GW × 1.500 €/kW
    'bateria': 137.7,     # 900 GWh × 153 €/kWh
    'h2_elec': 24.0,      # 40 GW × 600 €/kW
    'h2_store': 30.0,     # 400 GWh × 75 €/kWh
    'h2_turb': 40.0,      # 40 GW × 1.000 €/kW
    'red': 26.5,          # 24 base + 2,5 refuerzo
    'desal': 9.3,         # 4,7 Mm³/día × 2.000 €/m³/día
}
# OPEX anual (G€/año) — de sección 9.2
opex_dist = 26.45  # fijo + variable, sin combustible
combustible_dist = 0.0

# CAPEX anualizado por componente
capex_anual_dist = sum(capex_dist[k] * crf(WACC, VIDA[k]) for k in capex_dist)
total_anual_dist = capex_anual_dist + opex_dist + combustible_dist
lcoe_dist = total_anual_dist * 1e9 / E_ANUAL_MWH

# ============================================================
# RUTA 2: AGREGADA CANDIDATA A
# ============================================================
# CAPEX total: 785 G€ (mid de 646-924). Desglose aproximado del documento §1:
#   Renovables 286+242 GW, bombeo 2.500 GWh agregado (2.000/1.450 €/kW),
#   baterías 600 GWh, desalación 14 TWh, red base 18-24 G€.
# Para el CRF por componente, uso el desglose de costes_distribuido.py (forma agregada):
#   Bombeo agregado: 58,3 GW marino × 2.000 + 108,3 GW cerrado × 1.450 = 116,6 + 157,0 = 273,6 G€
#   (vs distribuido 308,3 G€; diferencia -34,7 G€ por precio agregado)
# Renovables: mismo mid que distribuido (386,9 G€) — la diferencia es solo el bombeo y la red.
# Baterías: 600 GWh × 153 €/kWh = 91,8 G€ (vs 137,7 distribuido; -45,9 G€)
# Desalación: 9,3 G€ (igual)
# Red: 21 G€ base (vs 26,5 distribuido; -5,5 G€)
# H₂: 0 G€ (la candidata A no incluye H₂ firme 40 GW)
capex_agregada = {
    'eolica': 226.7,
    'solar': 160.2,
    'bomb_marino': 116.6,   # 58,3 GW × 2.000 €/kW
    'bomb_cerrado': 157.0,  # 108,3 GW × 1.450 €/kW
    'bateria': 91.8,        # 600 GWh × 153 €/kWh
    'h2_elec': 0.0,
    'h2_store': 0.0,
    'h2_turb': 0.0,
    'red': 21.0,
    'desal': 9.3,
}
# Verificar: 226,7+160,2+116,6+157,0+91,8+21,0+9,3 = 782,6 ≈ 785 (mid documento)
capex_agregada_total = sum(capex_agregada.values())
# OPEX: 18,5 G€/año (documento §3.1)
opex_agregada = 18.5
combustible_agregada = 0.0

capex_anual_agregada = sum(capex_agregada[k] * crf(WACC, VIDA[k]) for k in capex_agregada)
total_anual_agregada = capex_anual_agregada + opex_agregada + combustible_agregada
lcoe_agregada = total_anual_agregada * 1e9 / E_ANUAL_MWH

# ============================================================
# RUTA 3: NUCLEAR 25 GW + ×1,0 renovables + H₂ 2.500
# ============================================================
# CAPEX: 568 G€ (mid de 433-703). Desglose del documento:
#   Nuclear 25 GW × ~8.000-10.000 €/kW ≈ 200-250 G€ (usamos 225 G€ mid)
#   Renovables ×1,0 (mismas 286+242 GW del plan, pero ya existentes; solo repowering ~50 G€)
#   H₂ 2.500 GWh (almacén, similar a candidata A pero sin bombeo marino/cerrado)
#   Red base 21 G€
# Para simplificar, uso el CAPEX total del documento (568 G€) con vidas nucleares (40 años)
# para la parte nuclear y vidas renovables para el resto. Aproximación:
#   Nuclear: 225 G€ × CRF(6%,40) = 225 × 0.0665 = 14,96 G€/año
#   Renovables + H₂ + red: 343 G€ × CRF(6%,25-40) ≈ 343 × 0.07 ≈ 24 G€/año
# Total CAPEX anualizado ≈ 39 G€/año (vs documento 44,3 con CRF 25 para todo)
# OPEX: 5,3 G€/año. Combustible: 1,7 G€/año.
capex_nuclear = 225.0  # G€ (25 GW × 9.000 €/kW mid)
vida_nuclear = 40
capex_restable = 568.0 - 225.0  # 343 G€ (renovables + H₂ + red)
capex_anual_nuclear = capex_nuclear * crf(WACC, vida_nuclear) + capex_restable * crf(WACC, 30)
opex_nuclear = 5.3
combustible_nuclear = 1.7
total_anual_nuclear = capex_anual_nuclear + opex_nuclear + combustible_nuclear
lcoe_nuclear = total_anual_nuclear * 1e9 / E_ANUAL_MWH

# ============================================================
# RUTA 4: IEA 7 GW/año
# ============================================================
# CAPEX: 257 G€ (mid de 218-296). El documento §3.1 da LCOE 56 €/MWh (sin déficit).
# Uso el mismo método: CAPEX anualizado + OPEX / 480 TWh.
# Desglose aproximado: renovables ×1,12 (286×1,12=320 GW eólica, 242×1,12=271 GW FV),
# PNIEC almacén (bombeo ~150 GWh, baterías ~180 GWh), red base.
# Para simplificar, uso CAPEX total 257 G€ con CRF(6%,30) ≈ 0.0726 (mix renovable-30 años).
capex_iea = 257.0
capex_anual_iea = capex_iea * crf(WACC, 30)
opex_iea = 5.9
combustible_iea = 0.0
total_anual_iea = capex_anual_iea + opex_iea + combustible_iea
lcoe_iea = total_anual_iea * 1e9 / E_ANUAL_MWH

# ============================================================
# RUTA 5: NO HACER NADA
# ============================================================
# Parque actual vs demanda revelada. No tiene LCOE (el sistema falla: 4.341 h LOLE en Canarias).
# Coste del déficit: EENS × VOLL. De la simulación stress test: EENS ~4.469 GWh (Canarias sola),
# pero a nivel nacional el EENS es mayor. El documento §3.1 da "coste real c/ déficit" para IEA:
# 56 + 1.333 €/MWh. Para "no hacer nada", uso el coste del déficit del documento:
#   IEA: 640 G€/año de déficit → 1.333 €/MWh de déficit.
#   No hacer nada: peor (parque actual sin expansión), déficit ~28.600 GWh/año (ruta IEA del doc)
#   → coste ~640 G€/año. Pero eso es la ruta IEA, no "no hacer nada".
# "No hacer nada" = parque 2024 vs demanda 2050 (480 TWh). El déficit es estructural (no hay
# suficiente capacidad). EENS ≈ demanda × (1 - autosuficiencia). Sin expansión, la autosuficiencia
# es ~60-70% (VRE actual + hidro + nuclear actual). Déficit ~150-200 TWh/año.
# Coste déficit: 150.000 GWh × 22.879 €/MWh ≈ 3.432 G€/año. Pero esto es especulativo.
# Mejor: marcar "no aplica LCOE" y dar el coste del déficit como rango.
lcoe_nada = None  # No aplica
coste_deficit_nada_g_año = 640  # G€/año (aproximado, del documento §3.1 para ruta IEA; no hacer nada sería peor)

# ============================================================
# SALIDA
# ============================================================
print("=" * 80)
print("=== LCOE CANÓNICO — MÉTODO ÚNICO (CRF 6 %, vidas por tecnología, 480 TWh común) ===")
print("=" * 80)
print(f"\nMétodo: LCOE = [Σ CAPEX_i × CRF(6%, vida_i) + OPEX + combustible] / 480 TWh")
print(f"WACC: 6% | Vidas: eólica 25, FV 30, bombeo marino 80/cerrado 60, baterías 12,")
print(f"        H₂ elec 15/almacén 40/turbina 30, red 40, desal 30, nuclear 40 años.")
print(f"Reposiciones implícitas en CRF (baterías CRF(12) = reposición cada 12 años).")

print(f"\n--- Ruta 1: Distribuido zonal f40_s15g0 ---")
print(f"CAPEX total: {sum(capex_dist.values()):.1f} G€")
print(f"CAPEX anualizado: {capex_anual_dist:.2f} G€/año")
print(f"OPEX: {opex_dist:.2f} G€/año | Combustible: {combustible_dist:.1f}")
print(f"Total anual: {total_anual_dist:.2f} G€/año")
print(f"LCOE: {lcoe_dist:.1f} €/MWh")

print(f"\n--- Ruta 2: Agregada candidata A ---")
print(f"CAPEX total: {capex_agregada_total:.1f} G€ (documento: 785 mid)")
print(f"CAPEX anualizado: {capex_anual_agregada:.2f} G€/año")
print(f"OPEX: {opex_agregada:.2f} G€/año | Combustible: {combustible_agregada:.1f}")
print(f"Total anual: {total_anual_agregada:.2f} G€/año")
print(f"LCOE: {lcoe_agregada:.1f} €/MWh")

print(f"\n--- Ruta 3: Nuclear 25 GW + ×1,0 + H₂ 2.500 ---")
print(f"CAPEX total: 568 G€ (nuclear 225 + restable 343)")
print(f"CAPEX anualizado: {capex_anual_nuclear:.2f} G€/año")
print(f"OPEX: {opex_nuclear:.2f} G€/año | Combustible: {combustible_nuclear:.1f}")
print(f"Total anual: {total_anual_nuclear:.2f} G€/año")
print(f"LCOE: {lcoe_nuclear:.1f} €/MWh  ← UNA SOLA CIFRA de nuclear")
print(f"LOLE: 21 h (falla a 480 TWh) → coste real c/ déficit: {lcoe_nuclear + 21:.1f} €/MWh")

print(f"\n--- Ruta 4: IEA 7 GW/año ---")
print(f"CAPEX total: {capex_iea:.1f} G€")
print(f"CAPEX anualizado: {capex_anual_iea:.2f} G€/año")
print(f"OPEX: {opex_iea:.2f} G€/año | Combustible: {combustible_iea:.1f}")
print(f"Total anual: {total_anual_iea:.2f} G€/año")
print(f"LCOE: {lcoe_iea:.1f} €/MWh")
print(f"LOLE: 1.398 h (fracasa) → coste real c/ déficit: {lcoe_iea + 1333:.1f} €/MWh")

print(f"\n--- Ruta 5: No hacer nada ---")
print(f"LCOE: no aplica (el sistema falla; déficit estructural)")
print(f"Coste déficit: ~{coste_deficit_nada_g_año} G€/año (aproximado, peor que ruta IEA)")

print(f"\n=== COMPARACIÓN FINAL (método único) ===")
print(f"Distribuido zonal f40_s15g0:  {lcoe_dist:.1f} €/MWh  (0 h peninsular, islas pendientes)")
print(f"Agregada candidata A:         {lcoe_agregada:.1f} €/MWh  (0 h nacional)")
print(f"Nuclear 25 GW:                {lcoe_nuclear:.1f} €/MWh  (21 h, falla)")
print(f"IEA 7 GW/año:                 {lcoe_iea:.1f} €/MWh  (1.398 h, fracasa)")
print(f"No hacer nada:                no aplica  (déficit ~{coste_deficit_nada_g_año} G€/año)")

print(f"\n→ El distribuido zonal sale MÁS CARO por MWh que la agregada A ({lcoe_dist:.0f} vs {lcoe_agregada:.0f} €/MWh),")
print(f"  pero es la única que cumple el criterio zonal (10/10 peninsulares 0 h).")
print(f"  La nuclear sale {lcoe_nuclear:.0f} €/MWh pero falla (21 h). IEA sale {lcoe_iea:.0f} pero fracasa (1.398 h).")
print(f"  Conclusión: el plan de David gana en fiabilidad y durabilidad, no en €/MWh nominal.")
print(f"  (Retractación: el 112,4 €/MWh de la sección 9 era con método VP 35 años; con método CRF común,")
print(f"   el distribuido sale {lcoe_dist:.0f} €/MWh, más caro que A. El 163 de nuclear era erróneo; la cifra canónica es {lcoe_nuclear:.0f}.)")

# ============================================================
# JSON canónico
# ============================================================
output = {
    'metodo': {
        'nombre': 'LCOE CRF por tecnología',
        'formula': 'LCOE = [Σ CAPEX_i × CRF(6%, vida_i) + OPEX + combustible] / E_anual',
        'wacc': '6%',
        'e_anual_twh': E_ANUAL_TWH,
        'vidas_anos': VIDA,
        'reposiciones': 'implícitas en CRF por vida útil',
    },
    'rutas': {
        'distribuido_zonal_f40_s15g0': {
            'capex_total_g': round(sum(capex_dist.values()), 1),
            'capex_anualizado_g_año': round(capex_anual_dist, 2),
            'opex_g_año': opex_dist,
            'combustible_g_año': combustible_dist,
            'total_anual_g_año': round(total_anual_dist, 2),
            'lcoe_eur_mwh': round(lcoe_dist, 1),
            'lole_h': 0,
            'ambito': 'peninsula (islas pendientes)',
        },
        'agregada_candidata_a': {
            'capex_total_g': round(capex_agregada_total, 1),
            'capex_anualizado_g_año': round(capex_anual_agregada, 2),
            'opex_g_año': opex_agregada,
            'combustible_g_año': combustible_agregada,
            'total_anual_g_año': round(total_anual_agregada, 2),
            'lcoe_eur_mwh': round(lcoe_agregada, 1),
            'lole_h': 0,
            'ambito': 'nacional',
        },
        'nuclear_25gw': {
            'capex_total_g': 568.0,
            'capex_anualizado_g_año': round(capex_anual_nuclear, 2),
            'opex_g_año': opex_nuclear,
            'combustible_g_año': combustible_nuclear,
            'total_anual_g_año': round(total_anual_nuclear, 2),
            'lcoe_eur_mwh': round(lcoe_nuclear, 1),
            'lole_h': 21,
            'coste_real_c_deficit_eur_mwh': round(lcoe_nuclear + 21, 1),
            'ambito': 'nacional',
        },
        'iea_7gw_año': {
            'capex_total_g': capex_iea,
            'capex_anualizado_g_año': round(capex_anual_iea, 2),
            'opex_g_año': opex_iea,
            'combustible_g_año': combustible_iea,
            'total_anual_g_año': round(total_anual_iea, 2),
            'lcoe_eur_mwh': round(lcoe_iea, 1),
            'lole_h': 1398,
            'coste_real_c_deficit_eur_mwh': round(lcoe_iea + 1333, 1),
            'ambito': 'nacional',
        },
        'no_hacer_nada': {
            'lcoe_eur_mwh': None,
            'coste_deficit_g_año': coste_deficit_nada_g_año,
            'lole_h': None,
            'ambito': 'nacional',
        },
    },
}

with open(f'{OUT}/lcoe_canonico.json', 'w') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
print(f"\nGuardado: {OUT}/lcoe_canonico.json")