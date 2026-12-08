#!/usr/bin/env python3
"""finanzas_2050.py — Desglose CAPEX, OPEX, reposiciones y perfil de caja 2026-2060.

Configuración de diseño peninsular f40_s15g0 (10/10 peninsulares a 0 h en 5 años):
  - Corredores 16 GW (+12 GW vs baseline 4 GW) -> refuerzo red
  - Almacén x1,5 (3.750 GWh bombeo + 900 GWh baterías)
  - Firme 40 GW H2 verde (electrolizador + almacen + turbina)
  - Renovables: 286 GW eólica + 242 GW FV (254,7+214,8 GW nuevas)

Perímetro común: renovables 286+242 GW, baterías 900 GWh, bombeo 3.750 GWh,
desal 14 TWh, red base 13,6 G€ + refuerzo.
"""
import json

OUT = '/home/nan/.hermes/cache/scratch/plan2035'

# ============================================================
# COSTES UNITARIOS (fuentes con año)
# ============================================================
C = {
    'eolica':   {'capex': 890, 'opex_kw': 25, 'vida': 25, 'fuente': 'IRENA 2023 (mid 781-1000 EUR/kW)'},
    'solar':    {'capex': 746, 'opex_kw': 12, 'vida': 30, 'fuente': 'IRENA 2023 (mid 642-851 EUR/kW)'},
    'bomb_mar': {'capex': 2500, 'opex_kw': 45, 'vida': 80, 'fuente': 'JRC 2024 (marino 1500-2500 EUR/kW)'},
    'bomb_cer': {'capex': 1500, 'opex_kw': 45, 'vida': 60, 'fuente': 'IDAE 2024 (cerrado 800-1500 EUR/kW)'},
    'bateria':  {'capex': 153, 'opex_pct': 0.02, 'vida': 12, 'fuente': 'BloombergNEF 2024 (128-178 EUR/kWh, mid 153)'},
    'h2_elec':  {'capex': 600, 'opex_kw': 10, 'vida': 15, 'fuente': 'IEA 2024 / Hydrogen Europe 2023'},
    'h2_store': {'capex': 75,  'opex_kwh': 1, 'vida': 40, 'fuente': 'IEA 2024 (salinas/tanques 50-100 EUR/kWh)'},
    'h2_turb':  {'capex': 1000, 'opex_kw': 15, 'vida': 30, 'fuente': 'IEA 2024 (turbina H2 800-1200 EUR/kW)'},
    'red_aerea': {'capex_km': 574744, 'opex_pct': 0.015, 'vida': 40, 'fuente': 'CNMC Circ. 7/2025 TI-002P'},
    'red_sub':   {'capex_km': 1802928, 'opex_pct': 0.015, 'vida': 40, 'fuente': 'CNMC Circ. 7/2025 TI-012P'},
    'red_subest': {'capex_pos': 1075226, 'opex_pos': 15000, 'vida': 40, 'fuente': 'CNMC Circ. 7/2025 TI-090P'},
    'desal':    {'capex_m3d': 2000, 'opex_m3': 0.35, 'vida': 30, 'fuente': 'IDAE 2024 / REE'},
}

# ============================================================
# CAPACIDADES NUEVAS (2026-2050), configuración f40_s15g0
# ============================================================
WIND_GW   = 254.7
SOLAR_GW  = 214.8
BOMB_GWH  = 3750    # bombeo TOTAL (diseño ×1,5 sobre base 2500 GWh)
BOMB_GW   = BOMB_GWH / 15          # 250 GW (15 h)
BOMB_MAR_GW = BOMB_GW * 0.35       # 87,5 GW marino
BOMB_CER_GW = BOMB_GW * 0.65       # 162,5 GW cerrado
BATT_GWH  = 900     # baterías TOTAL (diseño ×1,5 sobre base 600 GWh)
BATT_GW   = BATT_GWH / 4           # 225 GW (4 h)
H2_ELEC_GW   = 40
H2_STORE_GWH = 400
H2_TURB_GW   = 40
RED_KM_AEREO = 2000
RED_KM_SUB   = 800
RED_SUBEST   = 20
RED_BASE_G   = 24    # red base (REE 13,6 + refuerzo distribuido, del plan)
DESAL_M3D    = 4_666_000

# ============================================================
# FACTORES DE CONVERSIÓN (a G€)
# ============================================================
def cap_gw(gw, eur_kw):      return gw * eur_kw * 1e6 / 1e9   # GW x EUR/kW -> G€
def cap_gwh(gwh, eur_kwh):   return gwh * eur_kwh * 1e6 / 1e9  # GWh x EUR/kWh -> G€
def cap_km(km, eur_km):      return km * eur_km / 1e9          # km x EUR/km -> G€
def cap_pos(pos, eur_pos):   return pos * eur_pos / 1e9        # pos x EUR/pos -> G€
def cap_m3d(m3d, eur_m3d):   return m3d * eur_m3d / 1e9        # m3/día x EUR/m3/día -> G€

# ============================================================
# 1. CAPEX TOTAL POR COMPONENTE
# ============================================================
capex_items = [
    ('Eólica nueva (254,7 GW)',        cap_gw(WIND_GW, C['eolica']['capex']),   f"{C['eolica']['capex']} EUR/kW",      C['eolica']['fuente']),
    ('FV nueva (214,8 GW)',            cap_gw(SOLAR_GW, C['solar']['capex']),   f"{C['solar']['capex']} EUR/kW",       C['solar']['fuente']),
    ('Bombeo marino (87,5 GW/1.313 GWh)',cap_gw(BOMB_MAR_GW, C['bomb_mar']['capex']), f"{C['bomb_mar']['capex']} EUR/kW", C['bomb_mar']['fuente']),
    ('Bombeo cerrado (162,5 GW/2.437 GWh)',cap_gw(BOMB_CER_GW, C['bomb_cer']['capex']), f"{C['bomb_cer']['capex']} EUR/kW", C['bomb_cer']['fuente']),
    ('Baterías (900 GWh/225 GW)',      cap_gwh(BATT_GWH, C['bateria']['capex']), f"{C['bateria']['capex']} EUR/kWh",    C['bateria']['fuente']),
    ('H2 electrolizador (40 GW)',      cap_gw(H2_ELEC_GW, C['h2_elec']['capex']), f"{C['h2_elec']['capex']} EUR/kW",    C['h2_elec']['fuente']),
    ('H2 almacen (400 GWh)',           cap_gwh(H2_STORE_GWH, C['h2_store']['capex']), f"{C['h2_store']['capex']} EUR/kWh", C['h2_store']['fuente']),
    ('H2 turbina (40 GW)',             cap_gw(H2_TURB_GW, C['h2_turb']['capex']), f"{C['h2_turb']['capex']} EUR/kW",    C['h2_turb']['fuente']),
    ('Red base REE + refuerzo dist.',  RED_BASE_G,                              '24 G€ (plan)',                          'costes_distribuido.py'),
    ('Red aérea refuerzo (2.000 km)',  cap_km(RED_KM_AEREO, C['red_aerea']['capex_km']), f"{C['red_aerea']['capex_km']:,} EUR/km", C['red_aerea']['fuente']),
    ('Red subterránea (800 km)',       cap_km(RED_KM_SUB, C['red_sub']['capex_km']), f"{C['red_sub']['capex_km']:,} EUR/km", C['red_sub']['fuente']),
    ('Subestaciones (20 pos. 400 kV)', cap_pos(RED_SUBEST, C['red_subest']['capex_pos']), f"{C['red_subest']['capex_pos']:,} EUR/pos", C['red_subest']['fuente']),
    ('Desalación (4,7 Mm3/día)',       cap_m3d(DESAL_M3D, C['desal']['capex_m3d']), f"{C['desal']['capex_m3d']} EUR/m3/día", C['desal']['fuente']),
]
total_capex = sum(v for _, v, _, _ in capex_items)

print("=" * 96)
print("=== 1. CAPEX POR COMPONENTE (configuración f40_s15g0, peninsular) ===")
print("=" * 96)
print(f"{'Componente':<36}{'G€':>9}{'EUR/unidad':>16}  {'Fuente':<38}")
print("-" * 96)
for nombre, val, unidad, fuente in capex_items:
    print(f"{nombre:<36}{val:>9.1f}{unidad:>16}  {fuente:<38}")
print("-" * 96)
print(f"{'TOTAL CAPEX':<36}{total_capex:>9.1f}")
print(f"\n-> Una sola cifra: {total_capex:.1f} G€ de inversión 2026-2050")

# ============================================================
# 2. OPEX ANUAL POR COMPONENTE (fijo + variable)
# ============================================================
print("\n" + "=" * 96)
print("=== 2. OPEX ANUAL POR COMPONENTE (año 2050, en régimen) ===")
print("=" * 96)
opex_items = [
    ('Eólica O&M',          286 * C['eolica']['opex_kw'] / 1000, 'Fijo',     f"{C['eolica']['opex_kw']} EUR/kW·año", 'IRENA 2023'),
    ('FV O&M',              242 * C['solar']['opex_kw'] / 1000,  'Fijo',     f"{C['solar']['opex_kw']} EUR/kW·año", 'IRENA 2023'),
    ('Bombeo O&M (250 GW)',     BOMB_GW * C['bomb_mar']['opex_kw'] / 1000, 'Fijo', f"{C['bomb_mar']['opex_kw']} EUR/kW·año", 'JRC 2024'),
    ('Baterías O&M (900 GWh)',  cap_gwh(900, C['bateria']['capex']) * C['bateria']['opex_pct'], 'Variable', f"{C['bateria']['opex_pct']*100:.0f}% CAPEX/año", 'BloombergNEF 2024'),
    ('H2 O&M (elec+turb)',  (H2_ELEC_GW * C['h2_elec']['opex_kw'] + H2_TURB_GW * C['h2_turb']['opex_kw']) / 1000, 'Fijo', '10+15 EUR/kW·año', 'IEA 2024'),
    ('H2 almacen O&M',      H2_STORE_GWH * C['h2_store']['opex_kwh'] * 1e6 / 1e9, 'Fijo', '1 EUR/kWh·año', 'IEA 2024'),
    ('Red peajes (base+refuerzo)', (RED_BASE_G + cap_km(RED_KM_AEREO, C['red_aerea']['capex_km']) + cap_km(RED_KM_SUB, C['red_sub']['capex_km']) + cap_pos(RED_SUBEST, C['red_subest']['capex_pos'])) * 0.015, 'Variable', '1,5% CAPEX/año', 'CNMC Circ. 7/2025'),
    ('Desalación OPEX',     DESAL_M3D * 365 * C['desal']['opex_m3'] / 1e9, 'Variable', '0,35 EUR/m3', 'IDAE 2024 / REE'),
]
total_opex = sum(v for _, v, _, _, _ in opex_items)
print(f"{'Componente':<26}{'G€/año':>9}{'Tipo':>10}  {'Criterio':<22}{'Fuente':<20}")
print("-" * 96)
for nombre, val, tipo, crit, fuente in opex_items:
    print(f"{nombre:<26}{val:>9.2f}{tipo:>10}  {crit:<22}{fuente:<20}")
print("-" * 96)
print(f"{'TOTAL OPEX 2050':<26}{total_opex:>9.2f}")
print(f"\n-> OPEX anual en régimen: {total_opex:.2f} G€/año = {total_opex/480*1000:.1f} EUR/MWh solo OPEX")

# ============================================================
# 3. VIDAS ÚTILES Y REPOSICIONES
# ============================================================
print("\n" + "=" * 96)
print("=== 3. VIDAS ÚTILES Y REPOSICIONES (el coste escondido) ===")
print("=" * 96)
print(f"{'Componente':<24}{'Vida (años)':>12}{'1ª reposición':>16}{'Hasta 2050':>16}{'Hasta 2060':>16}")
print("-" * 96)
repos_info = [
    ('Baterías',          '12',    '2038', '2 lotes', '2 lotes'),
    ('H2 electrolizador', '15',    '2050', '1 lote',  '1 lote'),
    ('H2 turbina',        '30',    '2065', '0',       '0'),
    ('Eólica',            '25',    '2051', '0',       '1 parcial'),
    ('FV',                '30',    '2056', '0',       '0'),
    ('Bombeo',            '60-80', '2086+', '0',      '0'),
    ('Red',               '40',    '2066+', '0',      '0'),
    ('Desalación',        '30',    '2056', '0',       '0'),
]
for fila in repos_info:
    print(f"{fila[0]:<24}{fila[1]:>12}{fila[2]:>16}{fila[3]:>16}{fila[4]:>16}")

batt_repl = 2 * cap_gwh(BATT_GWH, C['bateria']['capex'])   # lotes 2038, 2050
h2e_repl  = 1 * cap_gw(H2_ELEC_GW, C['h2_elec']['capex'])   # lote 2050
total_repos_2050 = batt_repl + h2e_repl
print(f"\nReposiciones hasta 2050: baterías {batt_repl:.1f} G€ + electrolizador {h2e_repl:.1f} G€ = {total_repos_2050:.1f} G€")
print(f"-> El OPEX es bajo, pero baterías cada 12 años son el coste escondido: {batt_repl:.0f} G€ hasta 2050")

# ============================================================
# 4. PERFIL ANUAL DE CAJA 2026-2060
# ============================================================
print("\n" + "=" * 96)
print("=== 4. PERFIL ANUAL DE CAJA 2026-2060 (despliegue ~20 GW/año renovable) ===")
print("=" * 96)

AÑOS = list(range(2026, 2061))

def ramp(total, anio0, anio1):
    anios = list(range(anio0, anio1 + 1))
    n = len(anios)
    avg = total / n
    return anios, [avg * (0.6 + 0.8 * i / (n - 1)) for i in range(n)]

a_ren,  ren_gw  = ramp(WIND_GW + SOLAR_GW, 2026, 2050)
a_bomb, bomb_gw = ramp(BOMB_GW, 2026, 2045)
a_batt, batt_gwh= ramp(BATT_GWH, 2026, 2040)
a_h2,   h2_gw   = ramp(H2_ELEC_GW + H2_TURB_GW, 2035, 2050)
a_h2s,  h2s_gwh = ramp(H2_STORE_GWH, 2035, 2050)
a_red,  red_km  = ramp(RED_KM_AEREO + RED_KM_SUB, 2026, 2045)
a_desal, desal  = ramp(DESAL_M3D, 2026, 2030)

FRAC_E = H2_ELEC_GW / (H2_ELEC_GW + H2_TURB_GW)
FRAC_T = H2_TURB_GW / (H2_ELEC_GW + H2_TURB_GW)
FRAC_A = RED_KM_AEREO / (RED_KM_AEREO + RED_KM_SUB)
FRAC_S = RED_KM_SUB / (RED_KM_AEREO + RED_KM_SUB)

capex_anual = {a: 0.0 for a in AÑOS}
for a, v in zip(a_ren, ren_gw):
    capex_anual[a] += v * (0.60 * C['eolica']['capex'] + 0.40 * C['solar']['capex']) * 1e6 / 1e9
for a, v in zip(a_bomb, bomb_gw):
    capex_anual[a] += v * (0.35 * C['bomb_mar']['capex'] + 0.65 * C['bomb_cer']['capex']) * 1e6 / 1e9
for a, v in zip(a_batt, batt_gwh):
    capex_anual[a] += v * C['bateria']['capex'] * 1e6 / 1e9
for a, v in zip(a_h2, h2_gw):
    capex_anual[a] += v * (FRAC_E * C['h2_elec']['capex'] + FRAC_T * C['h2_turb']['capex']) * 1e6 / 1e9
for a, v in zip(a_h2s, h2s_gwh):
    capex_anual[a] += v * C['h2_store']['capex'] * 1e6 / 1e9
for a, v in zip(a_red, red_km):
    capex_anual[a] += v * (FRAC_A * C['red_aerea']['capex_km'] + FRAC_S * C['red_sub']['capex_km']) / 1e9
for a in a_red:
    capex_anual[a] += (RED_SUBEST / len(a_red)) * C['red_subest']['capex_pos'] / 1e9
for a, v in zip(a_desal, desal):
    capex_anual[a] += v * C['desal']['capex_m3d'] / 1e9

# Reposiciones
for a, v in zip(a_batt, batt_gwh):
    r = a + 12
    while r <= 2060:
        capex_anual[r] += v * C['bateria']['capex'] * 1e6 / 1e9
        r += 12
for a, v in zip(a_h2, h2_gw):
    r = a + 15
    while r <= 2060:
        capex_anual[r] += v * FRAC_E * C['h2_elec']['capex'] * 1e6 / 1e9
        r += 15

# OPEX anual (capacidad instalada acumulada hasta cada año)
def cap_at(anios, valores, anio):
    """Capacidad instalada (suma de despliegues) hasta `anio`."""
    return sum(v for a, v in zip(anios, valores) if a <= anio)

def opex_en(anio):
    w  = cap_at(a_ren, [v * 0.60 for v in ren_gw], anio) * 1e6 * C['eolica']['opex_kw'] / 1e9
    s  = cap_at(a_ren, [v * 0.40 for v in ren_gw], anio) * 1e6 * C['solar']['opex_kw'] / 1e9
    bm = cap_at(a_bomb, [v * 0.35 for v in bomb_gw], anio) * 1e6 * C['bomb_mar']['opex_kw'] / 1e9
    bc = cap_at(a_bomb, [v * 0.65 for v in bomb_gw], anio) * 1e6 * C['bomb_cer']['opex_kw'] / 1e9
    bt = cap_at(a_batt, batt_gwh, anio) * C['bateria']['capex'] * 1e6 / 1e9 * C['bateria']['opex_pct']
    h2e = cap_at(a_h2, [v * FRAC_E for v in h2_gw], anio) * 1e6 * C['h2_elec']['opex_kw'] / 1e9
    h2t = cap_at(a_h2, [v * FRAC_T for v in h2_gw], anio) * 1e6 * C['h2_turb']['opex_kw'] / 1e9
    h2s = cap_at(a_h2s, h2s_gwh, anio) * C['h2_store']['opex_kwh'] * 1e6 / 1e9
    rd_km = cap_at(a_red, red_km, anio)
    rd = rd_km * (FRAC_A * C['red_aerea']['capex_km'] + FRAC_S * C['red_sub']['capex_km']) / 1e9 * 0.015
    ds = cap_at(a_desal, desal, anio) * 365 * C['desal']['opex_m3'] / 1e9
    return w + s + bm + bc + bt + h2e + h2t + h2s + rd + ds

opex_anual = {a: opex_en(a) for a in AÑOS}

capex_acum = {}
ac = 0
for a in AÑOS:
    ac += capex_anual[a]
    capex_acum[a] = ac

print(f"{'Año':<6}{'CAPEX (G€)':>12}{'OPEX (G€)':>12}{'Acum. CAPEX (G€)':>18}")
print("-" * 96)
for a in AÑOS:
    if a in (2026, 2028, 2030, 2032, 2035, 2038, 2040, 2042, 2045, 2048, 2050, 2053, 2056, 2060):
        print(f"{a:<6}{capex_anual[a]:>12.1f}{opex_anual[a]:>12.2f}{capex_acum[a]:>18.1f}")

# ============================================================
# 5. COSTE TOTAL DE PROPIEDAD Y LCOE
# ============================================================
print("\n" + "=" * 96)
print("=== 5. COSTE TOTAL DE PROPIEDAD Y LCOE ===")
print("=" * 96)
capex_inst  = sum(capex_anual[a] for a in range(2026, 2051))
capex_repos = sum(capex_anual[a] for a in range(2051, 2061))
opex_35     = sum(opex_anual[a] for a in AÑOS)

print(f"CAPEX instalación 2026-2050:  {capex_inst:.1f} G€")
print(f"CAPEX reposiciones 2051-2060: {capex_repos:.1f} G€")
print(f"OPEX acumulado 2026-2060:     {opex_35:.1f} G€")
print(f"TOTAL propiedad 2026-2060:    {capex_inst + capex_repos + opex_35:.1f} G€")

def crf(w, n): return w * (1 + w)**n / ((1 + w)**n - 1)
WACC = 0.06
# LCOE: valor presente descontado de (CAPEX + OPEX) / valor presente descontado de la energía
# Cada año se descuenta a (1+WACC)^(año-2026)
pv_cost = sum((capex_anual[a] + opex_anual[a]) / (1 + WACC) ** (a - 2026) for a in AÑOS)
pv_energy = sum(480e6 / (1 + WACC) ** (a - 2026) for a in AÑOS)  # 480 TWh/año en MWh
lcoe = pv_cost * 1e9 / pv_energy

print(f"\nLCOE (valor presente descontado al 6%): {lcoe:.1f} EUR/MWh")
print(f"  VP costes (CAPEX+OPEX 2026-2060): {pv_cost:.1f} G€")
print(f"  VP energía (480 TWh/año x 35 años): {pv_energy/1e6:.0f} TWh")
print(f"  CAPEX total: {capex_inst + capex_repos:.1f} G€ | OPEX total: {opex_35:.1f} G€")

print(f"\n=== COMPARACIÓN (mismo método EUR/MWh) ===")
print(f"Plan distribuido (este):     {lcoe:.1f} EUR/MWh")
print(f"Candidata A agregada:        167 EUR/MWh (referencia)")
print(f"Ruta nuclear:                163 EUR/MWh (referencia)")

# ============================================================
# 6. TRADUCCIÓN A FACTURA
# ============================================================
print("\n" + "=" * 96)
print("=== 6. TRADUCCIÓN A FACTURA (cEUR/kWh) ===")
print("=" * 96)
lcoe_c   = lcoe / 10
red_c    = lcoe_c * 0.18
imp_c    = (lcoe_c + red_c) * 0.21
total_c  = lcoe_c + red_c + imp_c

print(f"\nHOGAR (3,5 kWh/día = 1.277 kWh/año):")
print(f"  Energía (LCOE):        {lcoe_c:.2f} cEUR/kWh")
print(f"  Red (peajes+cargos):   {red_c:.2f} cEUR/kWh")
print(f"  Impuestos (IVA+otros): {imp_c:.2f} cEUR/kWh")
print(f"  TOTAL:                 {total_c:.2f} cEUR/kWh  ->  {total_c * 1277 / 100:.0f} EUR/año")
print(f"\nEMPRESA (50 MWh/año):")
print(f"  TOTAL:                 {total_c:.2f} cEUR/kWh  ->  {total_c * 50000 / 100:.0f} EUR/año")

# ============================================================
# 7. JSON
# ============================================================
output = {
    'metadata': {
        'configuracion': 'f40_s15g0 (peninsular, 10/10 a 0 h en 5 años)',
        'wacc': '6%',
        'islas': 'PENDIENTE — Canarias y Baleares se redimensionarán con ERA5 real + demanda medida + H2 local',
    },
    'capex_componente': {k: round(v, 1) for k, v, _, _ in capex_items},
    'total_capex_g': sum(round(v, 1) for _, v, _, _ in capex_items),  # suma de componentes REDONDEADOS (canónico: 1117.0)
    'nota_redondeo': 'El total se calcula desde los mismos componentes redondeados que se muestran (regla del motor: nunca un total que no cuadra con su propia tabla). La suma sin redondear daría 1117.1; el canónico es 1117.0.',
    'opex_anual': {k: round(v, 2) for k, v, _, _, _ in opex_items},
    'total_opex_g_año': round(total_opex, 2),
    'reposiciones': {'hasta_2050_g': round(total_repos_2050, 1)},
    'perfil_caja': {str(a): {'capex': round(capex_anual[a], 1), 'opex': round(opex_anual[a], 2), 'acum': round(capex_acum[a], 1)} for a in AÑOS},
    'coste_propiedad': {
        'capex_instalacion': round(capex_inst, 1),
        'capex_reposiciones': round(capex_repos, 1),
        'opex_2026_2060': round(opex_35, 1),
        'total': round(capex_inst + capex_repos + opex_35, 1),
    },
    'lcoe_eur_mwh': round(lcoe, 1),
    'factura': {'total_c_kwh': round(total_c, 2), 'energia': round(lcoe_c, 2), 'red': round(red_c, 2), 'impuestos': round(imp_c, 2)},
}
with open(f'{OUT}/finanzas_2050.json', 'w') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
print(f"\nGuardado: {OUT}/finanzas_2050.json")