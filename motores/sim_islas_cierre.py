#!/usr/bin/env python3
"""Dimensionado insular — PASADA ÚNICA (2026-12-07).

Canarias (7 islas) y Baleares (4 islas) como sistemas AISLADOS:
  - ERA5 reales 2021-2025 (Open-Meteo, wind_speed_100m + GHI + T)
  - Demanda medida REE 2025 × 1,875 → 2050 (Canarias 16.871 GWh, Baleares 11.837 GWh)
  - Viento + FV + baterías + H₂ verde local (electrolizador desde excedente renovable)
  - SIN bombeo (las islas no tienen base hidro; el bombeo 370 GWh era fantasma)
  - SIN pool nacional (equivalente a ISLAND_NO_POOL=1: cada sistema cierra solo)

Método CF idéntico a sim_param.py / calc_islas_cf.py:
  viento: 0,05 + 0,04·v − 0,001·v²  (v en m/s), máx 0,45
  FV:     0,210·GHI/1000·(1 − 0,004·(T−25)), máx 0,25

Reporta LOLE (h) y EENS (GWh) por sistema y año, peor año. Si no llega a ≤1,5 h:
brecha en GW/GWh y su coste. UNA PASADA — no se itera hasta que "dé bonito".
"""
import json, os, numpy as np

ERA5 = "/home/nan/.hermes/cache/scratch/plan2035/era5"

# --- Fórmulas CF (idénticas a sim_param.py) ---
def wind_cf(v_ms):
    if v_ms < 3: return 0.05
    return min(0.45, max(0.05, 0.05 + 0.04 * v_ms - 0.001 * v_ms**2))

def solar_cf(ghi, t):
    if ghi <= 0: return 0.0
    return min(0.25, max(0.0, 0.210 * ghi / 1000 * (1 - 0.004 * (t - 25))))

CANARIAS = ["tenerife","gran_canaria","lanzarote","fuerteventura","la_palma","el_hierro","la_gomera"]
BALEARES = ["mallorca","menorca","ibiza","formentera"]
# Shares de demanda (población/actividad) por isla — de sim_islas.py
CAN_SHARES = {"tenerife":0.401,"gran_canaria":0.376,"fuerteventura":0.090,
              "lanzarote":0.088,"la_palma":0.029,"la_gomera":0.008,"el_hierro":0.006}
BAL_SHARES = {"mallorca":0.750,"ibiza":0.159,"menorca":0.080,"formentera":0.011}

# Demanda 2050 (medida REE 2025 × factor crecimiento nacional 480/256 = 1,875)
DEMAND = {"Canarias": 16871.0, "Baleares": 11837.0}  # GWh/año

# Dimensionado razonable (UNA pasada, no optimizado al detalle)
SIZING = {
    "Canarias": {"wind_gw": 12.0, "solar_gw": 3.0, "batt_gwh": 5.0,
                 "h2_gwh": 150.0, "h2_gw": 3.0},
    "Baleares": {"wind_gw": 6.0, "solar_gw": 2.0, "batt_gwh": 3.0,
                 "h2_gwh": 80.0, "h2_gw": 2.0},
}

# Eficiencias y parámetros
ETA_ELEC = 0.70   # electrólisis (electricidad → H₂)
ETA_FUEL = 0.60   # pila/turbina (H₂ → electricidad); RT H₂ ≈ 42 %
BATT_RT  = 0.85   # bateria round-trip
BATT_HOURS = 5.0  # autonomía bateria (h)
SOC0 = 0.50       # SOC inicial baterías/H₂ por año (cada año es un test independiente)

# Costes (perímetro común, del plan 2050)
COST = {"wind": 0.890, "solar": 0.746, "batt": 0.153,   # G€/GW, G€/GW, G€/GWh
        "h2_elec": 0.600, "h2_store": 0.075, "h2_turb": 1.000}  # G€/GW, G€/GWh, G€/GW

def load_island(isla):
    """ERA5 2021-2025 de una isla: concatena _2021_2024.json + .json (2025)."""
    files = [f"{ERA5}/{isla}_2021_2024.json", f"{ERA5}/{isla}.json"]
    ws, sw, tp, times = [], [], [], []
    for fp in files:
        if not os.path.exists(fp):
            print(f"  AVISO: falta {fp}")
            continue
        d = json.load(open(fp))
        ws   += d['hourly']['wind_speed_100m']
        sw   += d['hourly']['shortwave_radiation']
        tp   += d['hourly']['temperature_2m']
        times += d['hourly']['time']
    return np.array(ws), np.array(sw), np.array(tp), times

def build_composite(islas, shares):
    """Perfil horario compuesto ponderado por demanda de las islas del sistema."""
    data = {isla: load_island(isla) for isla in islas}
    n = len(data[islas[0]][0])
    comp_w = np.zeros(n); comp_s = np.zeros(n)
    for isla in islas:
        ws, sw, tp, times = data[isla]
        assert len(ws) == n, f"{isla}: largo {len(ws)} != {n}"
        wcf = np.array([wind_cf(v/3.6) for v in ws])
        scf = np.array([solar_cf(g, t) for g, t in zip(sw, tp)])
        comp_w += shares[isla] * wcf
        comp_s += shares[isla] * scf
    return comp_w, comp_s, times

def load_shape(n):
    """Forma de carga horaria genérica (PAR ≈ 1,5), normalizada a media 1."""
    base = np.zeros(24)
    for h in range(24):
        if h < 6:    base[h] = 0.65   # noche
        elif h < 10: base[h] = 1.05   # mañana
        elif h < 16: base[h] = 0.90   # mediodía (la FV ayuda)
        elif h < 21: base[h] = 1.45   # pico tarde
        else:        base[h] = 0.95   # noche
    shape = np.tile(base, n // 24 + 1)[:n]
    return shape / shape.mean()

def simulate_year(demand_gwh, wcf, scf, sz):
    """Un año horario. Devuelve LOLE (h), EENS (GWh), peor déficit (MW), SOC finales."""
    n = len(wcf)
    shape = load_shape(n)
    demand_mw = (demand_gwh * 1000 / n) * shape
    wind_gen = sz["wind_gw"] * 1000 * wcf[:n]
    solar_gen = sz["solar_gw"] * 1000 * scf[:n]

    batt_cap = sz["batt_gwh"] * 1000          # MWh
    soc_batt = SOC0 * batt_cap
    batt_mw = sz["batt_gwh"] / BATT_HOURS * 1000
    h2_cap = sz["h2_gwh"] * 1000              # MWh de H₂
    soc_h2 = SOC0 * h2_cap
    h2_mw = sz["h2_gw"] * 1000

    lole = 0.0; eens = 0.0; worst = 0.0
    for h in range(n):
        net = demand_mw[h] - wind_gen[h] - solar_gen[h]
        # Batería descarga (déficit)
        if net > 0 and soc_batt > 0:
            dis = min(batt_mw, net, soc_batt * BATT_RT)
            soc_batt -= dis; net -= dis
        # H₂ descarga (déficit tras batería — calmas prolongadas)
        if net > 0 and soc_h2 > 0:
            dis = min(h2_mw, net, soc_h2 * ETA_FUEL)
            soc_h2 -= dis / ETA_FUEL; net -= dis
        # Batería carga (superávit)
        if net < 0 and soc_batt < batt_cap:
            ch = min(batt_mw, -net, batt_cap - soc_batt)
            soc_batt += ch; net += ch
        # H₂ carga (superávit tras batería — electrolisis)
        if net < 0 and soc_h2 < h2_cap:
            ch = min(h2_mw, -net, (h2_cap - soc_h2) / ETA_ELEC)
            soc_h2 += ch * ETA_ELEC; net += ch
        if net > 0:
            lole += 1; eens += net / 1000; worst = max(worst, net)
    return lole, eens, worst, soc_batt, soc_h2

def gap_cost(demand_gwh, gen_gwh, lole_h, een_gwh, sz):
    """Brecha GW/GWh y coste si no cumple ≤1,5 h."""
    out = {}
    # Brecha estructural anual (energía)
    e_gap = max(0.0, demand_gwh - gen_gwh)
    # GW adicionales para cubrir el déficit energético (con CF media del sistema)
    out["energy_gap_gwh"] = e_gap
    # Brecha de armazenamento ≈ EENS (energía no servida)
    out["storage_gap_gwh"] = een_gwh
    return out

# ================= MAIN =================
results = {}
for system, islas, shares in [("Canarias", CANARIAS, CAN_SHARES),
                              ("Baleares", BALEARES, BAL_SHARES)]:
    comp_w, comp_s, times = build_composite(islas, shares)
    sz = SIZING[system]
    demand = DEMAND[system]

    # Energía anual generada (media)
    gen_wind = sz["wind_gw"] * 1000 * comp_w.mean() * len(comp_w) / 1000  # GWh
    gen_solar = sz["solar_gw"] * 1000 * comp_s.mean() * len(comp_s) / 1000
    gen_total = gen_wind + gen_solar

    # Partir por año
    year_idx = {}
    for i, t in enumerate(times):
        y = int(t[:4]); year_idx.setdefault(y, []).append(i)

    print(f"\n{'='*64}")
    print(f"{system.upper()} — dimensionado aislado (una pasada)")
    print(f"{'='*64}")
    print(f"Demanda 2050: {demand:,.0f} GWh/año (REE 2025 × 1,875)")
    print(f"Generación: viento {sz['wind_gw']} GW (CF {comp_w.mean():.4f}) = {gen_wind:,.0f} GWh")
    print(f"            FV {sz['solar_gw']} GW (CF {comp_s.mean():.4f}) = {gen_solar:,.0f} GWh")
    print(f"            TOTAL {gen_total:,.0f} GWh/año  (cobertura {gen_total/demand*100:.1f} %)")
    print(f"Almacén: baterías {sz['batt_gwh']} GWh + H₂ {sz['h2_gwh']} GWh ({sz['h2_gw']} GW)")
    print(f"{'-'*64}")
    print(f"{'Año':>6} {'LOLE(h)':>9} {'EENS(GWh)':>11} {'Peor(MW)':>9} {'¿≤1,5h?':>8}")
    yearly = {}
    for y in sorted(year_idx):
        idx = year_idx[y]
        lole, eens, worst, sb, sh = simulate_year(
            demand, comp_w[idx], comp_s[idx], sz)
        yearly[y] = {"lole": lole, "eens": eens, "worst": worst}
        ok = "SÍ" if lole <= 1.5 else "NO"
        print(f"{y:>6} {lole:>9.1f} {eens:>11.1f} {worst:>9.0f} {ok:>8}")
    worst_year = max(yearly, key=lambda y: yearly[y]["lole"])
    print(f"{'-'*64}")
    print(f"Peor año: {worst_year} → LOLE {yearly[worst_year]['lole']:.1f} h, "
          f"EENS {yearly[worst_year]['eens']:.1f} GWh")
    results[system] = {"yearly": yearly, "worst_year": worst_year,
                       "gen_total": gen_total, "demand": demand, "sizing": sz,
                       "cf_wind": float(comp_w.mean()), "cf_solar": float(comp_s.mean())}

# Guardar resultados
with open("/home/nan/.hermes/cache/scratch/plan2035/islas_cierre_result.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("\n→ Guardado en islas_cierre_result.json")