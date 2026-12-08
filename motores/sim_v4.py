#!/usr/bin/env python3
"""Simulación v4 = v3 + DESALACIÓN como carga flexible (sumidero de excedente).

Cambio único respecto a v3: parámetros desal_gw (potencia de desalación flexible) y
 desal_gwh (techo anual de energía absorbida, GWh). La desalación absorbe excedente
entre H₂ y exportes: reduce vertido, NO devuelve energía en calmas (puerta 4 de la
auditoría: carga flexible ≠ almacenamiento) → LOLE idéntico a v3 con desal=0.
Regresión: desal_gw=0 reproduce v3 exacto (test_regresion_v4.py).
Fuente coste agua: 3,6 kWh/m³ OSRO moderna (0,33-0,40 €/m³ con FV, plan 2035 §).

Base v3: hidro estacional por año + aportación variable + expansión.

Cambios respecto a v2 (sim_v2.py); TODO LO DEMÁS ES IDÉNTICO (perfiles ERA5
anclados, demanda, cierre de SOC iterativo, baterías, bombeo, CSP, H2, DR):

1. Perfil estacional REAL POR AÑO (REE apidatos, estructura-generacion,
   time_trunc=month, 2021-2025). El invierno (nov-feb) concentra 34,8-53,9 %
   de la generación hidráulica anual y el verano (jun-sep) ~23 %. v2 repartía
   la energía plana (E/365 por día) y subestimaba la firmeza invernal ~60 %.
2. Aportación anual VARIABLE por año: usa la generación hidráulica medida de
   cada año (2022 sequía 17.841 GWh vs 2024 húmedo 34.865 GWh), no 34.000 fijos.
3. Expansión de hidro convencional (hidro_nueva_gw / hidro_nueva_gwh): los
   embalses nuevos siguen la misma hidrológica interanual que la flota
   (factor = medido_año / media_5_años).
4. Despacho: el tope diario (2x la media del mes) y el perfil mensual permiten
   mover la energía dentro del día y entre meses; la hidro se despacha en las
   horas de déficit (como en v2), no es un perfil rígido.

MODO REGRESIÓN (estacional=False, aportacion_variable=False, hidro_nueva_*=0):
reproduce EXACTAMENTE v2. Ver test_regresion.py.

Fuentes: REE apidatos (público, sin clave). Datos guardados en
hidro_estacional.json (medias) e hidro_mes_por_anio.json (mensual por año).
"""
import json, os, datetime
from sim_v2 import OUT, year_profiles, demand_profile

# ---------------- Hidro: datos REE 2021-2025 ----------------
_hidro = json.load(open(os.path.join(OUT, "hidro_estacional.json")))
ANUAL_REE = {int(k): float(v) for k, v in _hidro["anual_gwh"].items()}   # GWh medidos por año
MEDIA5 = sum(ANUAL_REE[y] for y in range(2021, 2026)) / 5.0              # media 5 años (GWh)
_mes_por_anio = json.load(open(os.path.join(OUT, "hidro_mes_por_anio.json")))  # MWh por mes y año
PERFIL_ANIO = {}
for _ys, _meses in _mes_por_anio.items():
    _y = int(_ys)
    _anual = sum(_meses.values())
    PERFIL_ANIO[_y] = {m: _meses[str(m)] / _anual for m in range(1, 13)}  # fracción por mes


def hydro_budget(year, energy_param, aportacion_variable, hidro_nueva_gwh):
    """Presupuesto anual de hidro (GWh) para el año dado."""
    if not aportacion_variable:
        return energy_param + hidro_nueva_gwh
    medido = ANUAL_REE.get(year, 34000.0)
    if hidro_nueva_gwh <= 0:
        return medido
    # Los embalses nuevos siguen la hidrológica del año (medido / media5)
    return medido + hidro_nueva_gwh * medido / MEDIA5


# ---------------- Simulación ----------------
def simulate(demand_gwh, wind_gw, solar_gw, nuclear_gw, hydro_gw, hydro_energy_gwh,
             csp_gw, csp_gwh, batt_gw, batt_gwh, pump_gw, pump_gwh,
             h2_elec_gw, h2_gwh, h2_turb_gw, import_gw, export_gw, dr_gw=0,
             desal_gw=0.0, desal_gwh=0.0,
             rt_batt=0.88, rt_pump=0.78, rt_csp=0.85, rt_h2=0.40,
             year=2025, soc0=(0.5, 0.5, 0.3, 0.3),
             estacional=False, aportacion_variable=False,
             hidro_nueva_gw=0.0, hidro_nueva_gwh=0.0):
    WIND, SOLAR, n = year_profiles(year)
    dem, dem_peak = demand_profile(demand_gwh, year, n)
    wind_mw = [wind_gw * 1000 * c for c in WIND]
    solar_mw = [solar_gw * 1000 * c for c in SOLAR]
    nuclear_mw = nuclear_gw * 1000 * 0.83

    # ---- Hidro (v3) ----
    hidro_gw_total = hydro_gw + hidro_nueva_gw
    presupuesto = hydro_budget(year, hydro_energy_gwh, aportacion_variable, hidro_nueva_gwh)

    # Mapa hora -> mes (calendario real del año; 2024 es bisiesto)
    d0 = datetime.date(year, 1, 1)
    mes_hora = [(d0 + datetime.timedelta(days=h // 24)).month for h in range(n)]
    horas_mes = {m: 0 for m in range(1, 13)}
    for m in mes_hora:
        horas_mes[m] += 1

    if estacional:
        perfil = PERFIL_ANIO.get(year, {m: 1.0 / 12 for m in range(1, 13)})
        ros_mes = {}
        for m in range(1, 13):
            r_elec = 0.15 * presupuesto * 1000 * perfil[m] / horas_mes[m]
            ros_mes[m] = min(r_elec, hidro_gw_total * 1000 * 0.15)  # tope capacidad (como v2)
        ros_per_hour = [ros_mes[mes_hora[h]] for h in range(n)]
        # tope diario estacional: 2x la media diaria de la energía del mes
        cap_dia_mes = {m: 2 * presupuesto * 1000 * perfil[m] / (horas_mes[m] / 24)
                       for m in range(1, 13)}
        ros_total_mwh = sum(ros_per_hour)
    else:
        # IDÉNTICO a v2 (modo regresión)
        ros_const = min(hidro_gw_total * 1000 * 0.15, presupuesto * 1000 * 0.15 / n)
        ros_per_hour = [ros_const] * n
        cap_dia = presupuesto * 1000 / 365 * 2
        ros_total_mwh = ros_const * n

    soc_b = batt_gwh * 1000 * soc0[0]; soc_p = pump_gwh * 1000 * soc0[1]
    soc_c = csp_gwh * 1000 * soc0[2]; soc_h = h2_gwh * 1000 * soc0[3]
    soc_b_init, soc_p_init, soc_c_init, soc_h_init = soc_b, soc_p, soc_c, soc_h
    hydro_used = 0.0; last_day = -1; hydro_day_used = 0.0
    curtail = ns = ns_hours = exports = imports = 0.0
    desal_used = 0.0
    h2_made = h2_burned = batt_cyc = pump_cyc = csp_cyc = 0.0
    batt_ch = pump_ch = csp_ch = h2_ch = 0.0; dr_total = 0.0
    renew_mwh = surplus_mwh = deficit_mwh = 0.0; wind_mwh = solar_mwh = 0.0
    stress_hours = 0; stress_max = 0.0
    calm_hours = 0  # horas con eólica+FV < 20 % demanda (calma)
    for h in range(n):
        d = dem[h]; base = nuclear_mw + ros_per_hour[h]; var = wind_mw[h] + solar_mw[h]
        wind_mwh += wind_mw[h]; solar_mwh += solar_mw[h]; renew_mwh += var
        if var < 0.20 * d: calm_hours += 1
        net = d - base - var
        if net > 0:
            need = net; deficit_mwh += net
            if need > 5000: stress_hours += 1; stress_max = max(stress_max, need)
            day_idx = h // 24
            if day_idx != last_day: last_day = day_idx; hydro_day_used = 0.0
            hydro_day_cap = cap_dia_mes[mes_hora[h]] if estacional else cap_dia
            h_left_day = max(0.0, hydro_day_cap - hydro_day_used)
            h_left_year = max(0.0, presupuesto * 1000 - hydro_used)
            hd = min(hidro_gw_total * 1000, need, h_left_day, h_left_year)
            hydro_used += hd; hydro_day_used += hd; need -= hd
            cd = min(csp_gw * 1000, need, soc_c * rt_csp); soc_c -= cd / rt_csp; csp_cyc += cd; need -= cd
            bd = min(batt_gw * 1000, need, soc_b * rt_batt); soc_b -= bd / rt_batt; batt_cyc += bd; need -= bd
            pd = min(pump_gw * 1000, need, soc_p * rt_pump); soc_p -= pd / rt_pump; pump_cyc += pd; need -= pd
            htd = min(h2_turb_gw * 1000, need, soc_h * rt_h2); soc_h -= htd / rt_h2; h2_burned += htd; need -= htd
            imp = min(import_gw * 1000, need); imports += imp; need -= imp
            dr = min(dr_gw * 1000, need); dr_total += dr; need -= dr
            if need > 0.5: ns += need; ns_hours += 1
        else:
            surplus = -net; surplus_mwh += surplus
            bc = min(batt_gw * 1000, surplus, batt_gwh * 1000 - soc_b); soc_b += bc; batt_ch += bc; surplus -= bc
            pc = min(pump_gw * 1000, surplus, pump_gwh * 1000 - soc_p); soc_p += pc; pump_ch += pc; surplus -= pc
            cc = min(csp_gw * 1000, surplus * 0.5, csp_gwh * 1000 - soc_c); soc_c += cc; csp_ch += cc; surplus -= cc
            hc = min(h2_elec_gw * 1000, surplus, h2_gwh * 1000 - soc_h); soc_h += hc; h2_made += hc; h2_ch += hc; surplus -= hc
            dsc = min(desal_gw * 1000, surplus, desal_gwh * 1000 - desal_used); desal_used += dsc; surplus -= dsc
            ex = min(export_gw * 1000, surplus); exports += ex; surplus -= ex
            curtail += surplus
    dsoc = (soc_b_init - soc_b) + (soc_p_init - soc_p) + (soc_c_init - soc_c) + (soc_h_init - soc_h)
    storage_loss = (batt_ch + pump_ch + csp_ch + h2_ch) - (batt_cyc + pump_cyc + csp_cyc + h2_burned)
    gen_gwh = (renew_mwh + nuclear_mw * n + ros_total_mwh + hydro_used) / 1000
    inv_frac = round(sum(PERFIL_ANIO.get(year, {}).get(m, 0) for m in (11, 12, 1, 2)), 4) if estacional else None
    return {
        "year": year, "n_hours": n, "demanda_gwh": demand_gwh, "pico_mw": round(dem_peak),
        "renovable_gwh": round(renew_mwh / 1000), "wind_gwh": round(wind_mwh / 1000), "solar_gwh": round(solar_mwh / 1000),
        "nuclear_gwh": round(nuclear_mw * n / 1000), "hydro_ros_gwh": round(ros_total_mwh / 1000, 1), "hydro_res_gwh": round(hydro_used / 1000, 1),
        "generacion_total_gwh": round(gen_gwh),
        "excedente_gwh": round(surplus_mwh / 1000), "vertido_gwh": round(curtail / 1000), "desal_absorb_gwh": round(desal_used / 1000),
        "no_servida_gwh": round(ns / 1000, 2), "no_servida_horas": ns_hours,
        "importes_gwh": round(imports / 1000), "exportes_gwh": round(exports / 1000),
        "dr_gwh": round(dr_total / 1000),
        "h2_prod_gwh": round(h2_made / 1000), "h2_cons_gwh": round(h2_burned / 1000),
        "batt_ch_gwh": round(batt_ch / 1000), "batt_del_gwh": round(batt_cyc / 1000),
        "pump_ch_gwh": round(pump_ch / 1000), "pump_del_gwh": round(pump_cyc / 1000),
        "csp_ch_gwh": round(csp_ch / 1000), "csp_del_gwh": round(csp_cyc / 1000),
        "h2_ch_gwh": round(h2_ch / 1000), "h2_del_gwh": round(h2_burned / 1000),
        "storage_loss_gwh": round(storage_loss / 1000, 1), "dsoc_gwh": round(dsoc / 1000, 1),
        "soc_batt_fin": round(soc_b / 1000, 1), "soc_pump_fin": round(soc_p / 1000, 1),
        "soc_h2_fin": round(soc_h / 1000, 1), "soc_csp_fin": round(soc_c / 1000, 1),
        "stress_hours": stress_hours, "stress_max_mw": round(stress_max), "calma_hours": calm_hours,
        "cf_wind": round(sum(WIND) / n * 100, 2), "cf_solar": round(sum(SOLAR) / n * 100, 2),
        # v3 extras (documentación; no afectan a la regresión)
        "presupuesto_hidro_gwh": round(presupuesto),
        "hidro_gw_total": round(hidro_gw_total, 2),
        "hidro_invierno_frac": inv_frac,
    }


def run_closed(**kw):
    """Itera soc0 hasta cierre (soc_fin == soc_init). IDÉNTICO a v2."""
    soc0 = (0.5, 0.5, 0.3, 0.3)
    r = None
    for it in range(8):
        r = simulate(soc0=soc0, **kw)
        tgt = (kw["batt_gwh"] * 1000 * soc0[0], kw["pump_gwh"] * 1000 * soc0[1],
               kw["csp_gwh"] * 1000 * soc0[2], kw["h2_gwh"] * 1000 * soc0[3])
        fin = (r["soc_batt_fin"] * 1000, r["soc_pump_fin"] * 1000,
               r["soc_csp_fin"] * 1000, r["soc_h2_fin"] * 1000)
        diff = max(abs(f - t) for f, t in zip(fin, tgt))
        if diff < 500:  # < 0,5 GWh
            break
        soc0 = tuple(0.5 * (s + f / cap / 1000) for s, f, cap in
                     zip(soc0, fin, [kw["batt_gwh"], kw["pump_gwh"], kw["csp_gwh"], kw["h2_gwh"]]))
    r["soc_cierre_iter"] = it + 1
    return r


if __name__ == "__main__":
    print(f"sim_v3 — MEDIA5 hidro = {MEDIA5:.1f} GWh (REE 2021-2025)")
    for y in range(2021, 2026):
        p = PERFIL_ANIO[y]
        inv = sum(p[m] for m in (11, 12, 1, 2))
        ver = sum(p[m] for m in (6, 7, 8, 9))
        print(f"  {y}: anual {ANUAL_REE[y]:8.1f} GWh | invierno {inv*100:5.1f} % | verano {ver*100:5.1f} %")