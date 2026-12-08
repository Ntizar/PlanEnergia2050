#!/usr/bin/env python3
"""Diagnóstico acotado de islas — ¿ALMACÉN o RECURSO? (2026-12-07, UNA pasada).

Balance anual por sistema: generación (viento/FV), demanda, servida, EENS, vertido,
energía cargada/descargada al almacén, horas con almacén VACÍO, horas LIMITADAS EN
POTENCIA, y eventos de calma más largos (energía y pico).

Dos posicionamientos fijos del parque (no barrido):
  - "demanda": parques repartidos según demanda (cota baja, el del run anterior)
  - "recurso": parques según recurso de cada isla (w_i ∝ CF medio i) — donde se
    construirían de verdad

Misma fórmula CF y mismo almacén (baterías + H₂ verde) que sim_islas_cierre.py.
"""
import json, os
import numpy as np

ERA5 = "/home/nan/.hermes/cache/scratch/plan2035/era5"

CANARIAS = ["tenerife","gran_canaria","lanzarote","fuerteventura","la_palma","el_hierro","la_gomera"]
BALEARES = ["mallorca","menorca","ibiza","formentera"]
CAN_SHARES = {"tenerife":0.401,"gran_canaria":0.376,"fuerteventura":0.090,
              "lanzarote":0.088,"la_palma":0.029,"la_gomera":0.008,"el_hierro":0.006}
BAL_SHARES = {"mallorca":0.750,"ibiza":0.159,"menorca":0.080,"formentera":0.011}

DEMAND = {"Canarias": 16871.0, "Baleares": 11837.0}  # GWh 2050
SIZING = {
    "Canarias": {"wind_gw": 12.0, "solar_gw": 3.0, "batt_gwh": 5.0,
                 "h2_gwh": 150.0, "h2_gw": 3.0},
    "Baleares": {"wind_gw": 6.0, "solar_gw": 2.0, "batt_gwh": 3.0,
                 "h2_gwh": 80.0, "h2_gw": 2.0},
}
ETA_ELEC, ETA_FUEL, BATT_RT, BATT_HOURS, SOC0 = 0.70, 0.60, 0.85, 5.0, 0.50
COST = {"wind": 0.890, "solar": 0.746, "batt": 0.153,
        "h2_elec": 0.600, "h2_store": 0.075, "h2_turb": 1.000}  # G€/GW, G€/GWh

def wind_cf_arr(v_ms):
    out = np.where(v_ms < 3, 0.05, 0.05 + 0.04*v_ms - 0.001*v_ms**2)
    return np.clip(out, 0.05, 0.45)

def solar_cf_arr(ghi, t):
    out = 0.210 * ghi / 1000 * (1 - 0.004 * (t - 25))
    return np.clip(out, 0.0, 0.25) * (ghi > 0)

def load_island(isla):
    ws, sw, tp, times = [], [], [], []
    for fp in [f"{ERA5}/{isla}_2021_2024.json", f"{ERA5}/{isla}.json"]:
        d = json.load(open(fp))
        ws += d['hourly']['wind_speed_100m']; sw += d['hourly']['shortwave_radiation']
        tp += d['hourly']['temperature_2m']; times += d['hourly']['time']
    return np.array(ws), np.array(sw), np.array(tp), times

def load_shape(n):
    base = np.zeros(24)
    for h in range(24):
        if h < 6: base[h] = 0.65
        elif h < 10: base[h] = 1.05
        elif h < 16: base[h] = 0.90
        elif h < 21: base[h] = 1.45
        else: base[h] = 0.95
    s = np.tile(base, n // 24 + 1)[:n]
    return s / s.mean()

def sim_year(demand_gwh, wcf, scf, sz, track=False):
    """Un año horario con balance completo. track=True → métricas de almacén."""
    n = len(wcf)
    shape = load_shape(n)
    dem = (demand_gwh * 1000 / n) * shape
    wg = sz["wind_gw"] * 1000 * wcf
    sg = sz["solar_gw"] * 1000 * scf

    batt_cap = sz["batt_gwh"] * 1000; soc_b = SOC0 * batt_cap
    batt_mw = sz["batt_gwh"] / BATT_HOURS * 1000
    h2_cap = sz["h2_gwh"] * 1000; soc_h = SOC0 * h2_cap
    h2_mw = sz["h2_gw"] * 1000

    lole = eens = curtail = chg = dis = 0.0
    gen_w = gen_s = gen_tot = dem_tot = 0.0
    h_empty = h_plim = 0
    plim_gap = 0.0
    run = 0; run_e = 0.0; longest_run = 0; longest_e = 0.0
    ev_peak = 0.0; ev_energy = 0.0   # evento de déficit más largo (potencia y energía)
    ev_peak_of_longest = 0.0; ev_energy_of_longest = 0.0

    net_arr = dem - wg - sg
    for h in range(n):
        net = net_arr[h]
        gen_w += wg[h]/1000; gen_s += sg[h]/1000; dem_tot += dem[h]/1000
        if net > 0 and track:
            avail = (batt_mw if soc_b > 0 else 0) + (h2_mw if soc_h > 0 else 0)
            if avail < net:
                h_plim += 1; plim_gap += (net - avail)/1000
            if soc_b <= 0 and soc_h <= 0:
                h_empty += 1
            dis_b = min(batt_mw, net, soc_b * BATT_RT); soc_b -= dis_b; dis += dis_b/1000; net -= dis_b
            dis_h = min(h2_mw, net, soc_h * ETA_FUEL); soc_h -= dis_h / ETA_FUEL; dis += dis_h/1000; net -= dis_h
        elif net < 0 and track:
            ch_b = min(batt_mw, -net, batt_cap - soc_b); soc_b += ch_b; chg += ch_b/1000; net += ch_b
            ch_h = min(h2_mw, -net, (h2_cap - soc_h) / ETA_ELEC); soc_h += ch_h * ETA_ELEC; chg += ch_h/1000; net += ch_h
        if net > 0:
            lole += 1; e = net/1000; eens += e
            if track:
                run += 1; run_e += e
                ev_peak = max(ev_peak, net)
                if run >= longest_run:
                    if run > longest_run:
                        longest_run = run; longest_e = run_e; ev_peak_of_longest = ev_peak
                    ev_peak = 0.0
        else:
            if track and run > 0:
                if run_e > ev_energy_of_longest:
                    ev_energy_of_longest = run_e; ev_energy = ev_energy_of_longest
                run = 0; run_e = 0.0; ev_peak = 0.0
            if net < 0:
                curtail += -net/1000
    served = dem_tot - eens
    return {
        "gen_wind_gwh": gen_w, "gen_solar_gwh": gen_s, "gen_total_gwh": gen_w+gen_s,
        "demanda_gwh": dem_tot, "servida_gwh": served,
        "lole_h": lole, "eens_gwh": eens, "curtail_gwh": curtail,
        "chg_gwh": chg, "dis_gwh": dis,
        "h_almacen_vacio": h_empty, "h_limitado_potencia": h_plim,
        "brecha_potencia_gwh": plim_gap,
        "calma_mas_larga_h": longest_run, "calma_mas_larga_gwh": longest_e,
        "pico_calma_larga_gw": ev_peak_of_longest/1000,
        "cf_viento_flota": float(np.mean(wcf)), "cf_fv_flota": float(np.mean(scf)),
    }

def run_system(system, islas, shares, placement, sz_override=None):
    data = {i: load_island(i) for i in islas}
    n = len(data[islas[0]][0])
    per_isla = {}
    for i in islas:
        ws, sw, tp, times = data[i]
        per_isla[i] = {"w": wind_cf_arr(ws/3.6), "s": solar_cf_arr(sw, tp)}
    if placement == "recurso":
        # parques donde hay recurso: pesos ∝ CF medio de cada isla
        mw = np.array([per_isla[i]["w"].mean() for i in islas]); mw = mw / mw.sum()
        ms = np.array([per_isla[i]["s"].mean() for i in islas]); ms = ms / ms.sum()
        ww = {i: float(mw[k]) for k, i in enumerate(islas)}
        ww_s = {i: float(ms[k]) for k, i in enumerate(islas)}
    else:
        # parques según demanda (cota baja)
        ww = {i: shares[i] for i in islas}
        ww_s = {i: shares[i] for i in islas}

    cw = np.zeros(n); cs = np.zeros(n)
    for i in islas:
        cw += ww[i] * per_isla[i]["w"]
        cs += ww_s[i] * per_isla[i]["s"]
    times = data[islas[0]][3]
    year_idx = {}
    for k, t in enumerate(times):
        year_idx.setdefault(int(t[:4]), []).append(k)

    sz = dict(SIZING[system]) if sz_override is None else dict(SIZING[system], **sz_override)
    years = {}
    for y in sorted(year_idx):
        idx = np.array(year_idx[y])
        years[y] = sim_year(DEMAND[system], cw[idx], cs[idx], sz, track=True)
    return years, sz, {"cw_mean": float(cw.mean()), "cs_mean": float(cs.mean()),
                       "ww": ww, "ww_s": ww_s}

# ================= MAIN =================
out = {}
for system, islas, shares in [("Canarias", CANARIAS, CAN_SHARES),
                              ("Baleares", BALEARES, BAL_SHARES)]:
    print(f"\n{'='*78}\n{system.upper()}\n{'='*78}")
    out[system] = {}
    for placement in ["demanda", "recurso"]:
        years, sz, meta = run_system(system, islas, shares, placement)
        # Agregado 5 años + peor año
        agg = {k: sum(yr[k] for yr in years.values()) for k in years[2021]
               if k not in ("cf_viento_flota", "cf_fv_flota")}
        worst = max(years, key=lambda y: years[y]["eens_gwh"])
        wy = years[worst]
        print(f"\n--- posicionamiento: {placement.upper()} "
              f"(CF flota viento={meta['cw_mean']:.4f}, FV={meta['cs_mean']:.4f}) ---")
        print(f"pesos viento: " + ", ".join(f"{k}={v:.3f}" for k, v in meta["ww"].items()))
        print(f"{'Año':>5} {'Gen(TWh)':>9} {'Dem(TWh)':>9} {'EENS(GWh)':>10} "
              f"{'LOLE(h)':>8} {'Vertido':>8} {'Carga':>7} {'Descarga':>8} "
              f"{'Vacío(h)':>8} {'Pot-lim(h)':>10}")
        for y in sorted(years):
            r = years[y]
            print(f"{y:>5} {r['gen_total_gwh']/1000:>9.1f} {r['demanda_gwh']/1000:>9.1f} "
                  f"{r['eens_gwh']:>10.0f} {r['lole_h']:>8.0f} {r['curtail_gwh']:>8.0f} "
                  f"{r['chg_gwh']:>7.0f} {r['dis_gwh']:>8.0f} "
                  f"{r['h_almacen_vacio']:>8} {r['h_limitado_potencia']:>10}")
        print(f"PEOR {worst}: EENS {wy['eens_gwh']:.0f} GWh ({wy['eens_gwh']/DEMAND[system]*100:.1f} % demanda), "
              f"LOLE {wy['lole_h']:.0f} h, vertido {wy['curtail_gwh']:.0f} GWh")
        print(f"  almacén: cargado {agg['chg_gwh']:.0f} GWh, descargado {agg['dis_gwh']:.0f} GWh (5 años)")
        print(f"  horas vacío: {agg['h_almacen_vacio']}, horas limitadas en potencia: {agg['h_limitado_potencia']} "
              f"(brecha potencia {agg['brecha_potencia_gwh']:.0f} GWh)")
        print(f"  calma más larga: {wy['calma_mas_larga_h']} h / {wy['calma_mas_larga_gwh']:.0f} GWh, "
              f"pico {wy['pico_calma_larga_gw']:.0f} GW")
        out[system][placement] = {"years": years, "agg5": agg, "worst": worst,
                                  "cf_wind": meta["cw_mean"], "cf_solar": meta["cs_mean"],
                                  "pesos_viento": meta["ww"]}

with open("/home/nan/.hermes/cache/scratch/plan2035/islas_diag_result.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False, default=float)
print("\n→ islas_diag_result.json guardado")