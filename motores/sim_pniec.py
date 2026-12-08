#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sim_pniec.py — Simulación NACIONAL del mix PNIEC 2030 y del plan 2050 distribuido
sobre ERA5 2021-2025 (mismos 5 años climáticos que el plan publicado).

Método: réplica exacta de sim_v4 (v3 + desalación) con UNA adición declarada:
`firm_gw` — pool térmico despachable (ciclo combinado PNIEC 26,612 GW, tabla 2.5
p.75) como capacidad FIRME con energía ilimitada (gas disponible), despachada
tras hidro/CSP/baterías/bombeo/H2 y antes de importaciones (lo interno ante lo
externo, como en sim_param). Con firm_gw=0 reproduce sim_v4 EXACTO
(regresión R1 abajo contra los números publicados: A_sin_nuclear 430 TWh ->
LOLE [272, 464, 357, 568, 443], reejecucion_completa_v3.json).

Fuentes del mix PNIEC (PNIEC 2023-2030, MITECO 24-sep-2024, NIPO 665-20-021-X):
- Tabla 2.5 (p.75): FV 76,277 GW · eólica 62,054 · termosolar 4,804 · nuclear
  3,181 · hidráulica 14,511 · CICL 26,612 · almacenamiento 18,913 (-> 22,5 GW).
- Tabla A.20 (p.514): demanda 2030 en barras de central 357,697 GWh; demanda
  final 273,805 + pérdidas 28,069 = 301,874 GWh sin transformación (55,823 GWh
  de electrolizadores/hidrógeno, excluidos del perímetro de fiabilidad).
- p.24: electrolizadores ~12 GW. p.76: cese de 4 de 7 reactores nucleares antes
  de 2030. Anexo D (REE, p.630): NTC España-Francia 5 GW; excedentes 21,7 TWh
  (7,3 % de la renovable despachable).
- Listón de fiabilidad vigente: LOLE <= 1,5 h/año (BOE-A-2025-14438, 7-jul-2025).

ALMACENAMIENTO (declarado): el PNIEC publica 22,5 GW (12,5 GW diarios/semanales
+ 10 GW estacionales) pero NO la composición ni los GWh (p.79: "se desarrollará
en función de la evolución tecnológica"). Mapeo declarado con bracket:
- CENTRAL: baterías 12,5 GW / 50 GWh (4 h) · bombeo 7,4 GW / 75 GWh (3,33 GW
  existentes REE ISE 2024 + ~4 GW/50 GWh del PRTR BORALMAC) · termosolar
  4,804 GW / 28,8 GWh (6 h) · H2: electrolizador 12 GW + almacén 500 GWh +
  turbina 20 GW (supuesto, no publicado).
- BAJO: baterías 25 GWh (2 h) · bombeo 40 GWh · termosolar 24 GWh · H2 sin
  almacén ni turbina (electrolizador solo como absorbedor de excedentes).

Plan 2050 distribuido (f40_s15g0, finanzas_2050_v2.py): eólica 286 GW · FV
242 GW · nuclear 0 · baterías 225 GW/900 GWh · bombeo 250 GW/3.750 GWh ·
H2 40 GW/400 GWh/40 GW · desalación 10 GW/14 TWh · DR 6 GW · hidro actual
16,6 GW con hidrolología REE medida · import 5 / export 4 GW.

Hidrología: misma que el plan publicado (REE 2021-2025 medida, aportación
variable, estacionalidad mensual real). Cierre de SOC iterativo idéntico a v3/v4.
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
             desal_gw=0.0, desal_gwh=0.0, firm_gw=0.0,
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
    desal_used = 0.0; firm_used = 0.0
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
            fd = min(firm_gw * 1000, need); firm_used += fd; need -= fd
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
        "excedente_gwh": round(surplus_mwh / 1000), "vertido_gwh": round(curtail / 1000), "desal_absorb_gwh": round(desal_used / 1000), "firm_gwh": round(firm_used / 1000),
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
        soc0 = tuple((0.5 * (s + f / cap / 1000)) if cap > 0 else s for s, f, cap in
                     zip(soc0, fin, [kw["batt_gwh"], kw["pump_gwh"], kw["csp_gwh"], kw["h2_gwh"]]))
    r["soc_cierre_iter"] = it + 1
    return r



# ============================================================
# CONFIGURACIONES (todas las cifras con fuente en el docstring)
# ============================================================
YEARS = [2021, 2022, 2023, 2024, 2025]

PNIEC_BASE = dict(
    wind_gw=62.054, solar_gw=76.277, csp_gw=4.804, hydro_gw=14.511,
    nuclear_gw=3.181, firm_gw=26.612, h2_elec_gw=12.0,
    import_gw=5.0, export_gw=4.0, dr_gw=0.0, desal_gw=0.0, desal_gwh=0.0,
    estacional=True, aportacion_variable=True, hidro_nueva_gwh=0.0,
    hydro_energy_gwh=0.0)
# PNIEC sin cogen/TNP/bio/waste (~7,8 GW): CHP y estacionales, no firmeza fiable.
PNIEC_CENTRAL = dict(PNIEC_BASE, batt_gw=12.5, batt_gwh=50.0, pump_gw=7.4, pump_gwh=75.0,
                     csp_gwh=28.8, h2_gwh=500.0, h2_turb_gw=20.0)
PNIEC_BAJO = dict(PNIEC_BASE, batt_gw=12.5, batt_gwh=25.0, pump_gw=7.4, pump_gwh=40.0,
                  csp_gwh=24.0, h2_gwh=0.0, h2_turb_gw=0.0)

NUESTRO_2050 = dict(
    wind_gw=286.0, solar_gw=242.0, nuclear_gw=0.0, csp_gw=0.0, csp_gwh=0.0,
    hydro_gw=16.6, hydro_energy_gwh=0.0, hidro_nueva_gwh=0.0,
    batt_gw=225.0, batt_gwh=900.0, pump_gw=250.0, pump_gwh=3750.0,
    h2_elec_gw=40.0, h2_gwh=400.0, h2_turb_gw=40.0,
    desal_gw=10.0, desal_gwh=14000.0, dr_gw=6.0, import_gw=5.0, export_gw=4.0,
    firm_gw=0.0, estacional=True, aportacion_variable=True)

CONFIGS = {
    # R1: regresión contra números publicados (A_sin_nuclear, reejecutar_completo_v3)
    "R1_regresion_A_sin_nuclear_430": dict(
        demand_gwh=430000, wind_gw=160, solar_gw=140, nuclear_gw=0,
        h2_elec_gw=25, h2_gwh=2500, h2_turb_gw=45, hydro_gw=16.8, hydro_energy_gwh=34000,
        csp_gw=5, csp_gwh=50, batt_gw=35, batt_gwh=180, pump_gw=15, pump_gwh=150,
        import_gw=5, export_gw=4, dr_gw=6, firm_gw=0, desal_gw=0, desal_gwh=0,
        estacional=True, aportacion_variable=True),
    "N1_pniec_central_302twh":  dict(PNIEC_CENTRAL, demand_gwh=301874),
    "N2_pniec_bajo_302twh":     dict(PNIEC_BAJO,    demand_gwh=301874),
    "N3_pniec_central_480twh":  dict(PNIEC_CENTRAL, demand_gwh=480000),
    "N4_nuestro2050_480twh":    dict(NUESTRO_2050,  demand_gwh=480000),
    "N5_nuestro2050_302twh":    dict(NUESTRO_2050,  demand_gwh=301874),
}

if __name__ == "__main__":
    import json, time
    VOLL = 22879.0  # €/MWh (BOE-A-2025-14438)
    out = {"metadata": {
        "fuente_metodo": "réplica sim_v4 + firm_gw (CCGT); cierre SOC iterativo; hidrología REE 2021-2025 medida",
        "años": YEARS, "voll_eur_mwh": VOLL,
        "listón": "LOLE <= 1,5 h/año (BOE-A-2025-14438, 7-jul-2025)",
        "pniec_fuente": "PNIEC 2023-2030 MITECO 24-sep-2024: tabla 2.5 p.75, tabla A.20 p.514, anexo D p.630-638",
        "pniec_demanda_gwh": 301874,
        "pniec_demanda_nota": "final 273.805 + pérdidas 28.069 (tabla A.20 p.514); sector transformación 55.823 GWh excluido",
        "almacenamiento": "composición y GWh NO publicados por el PNIEC (p.79); bracket CENTRAL/BAJO declarado",
    }}
    t0 = time.time()
    for name, cfg in CONFIGS.items():
        lole, eens, vert, firm_gwh_l, ns_pct = [], [], [], [], []
        det = {}
        for y in YEARS:
            r = run_closed(year=y, **cfg)
            lole.append(r["no_servida_horas"])
            eens.append(round(r["no_servida_gwh"], 1))
            vert.append(round(r["vertido_gwh"] / 1000, 1))
            firm_gwh_l.append(r.get("firm_gwh", 0))
            ns_pct.append(round(r["no_servida_gwh"] / cfg["demand_gwh"] * 100, 2))
            det[str(y)] = {"lole_h": r["no_servida_horas"], "eens_gwh": round(r["no_servida_gwh"], 1),
                           "vertido_twh": round(r["vertido_gwh"] / 1000, 1),
                           "firm_gwh": r.get("firm_gwh", 0), "importes_twh": round(r["importes_gwh"]/1000, 1),
                           "exportes_twh": round(r["exportes_gwh"]/1000, 1),
                           "dr_gwh": r.get("dr_gwh", 0), "desal_gwh": r.get("desal_absorb_gwh", 0),
                           "calma_h": r.get("calma_hours", 0), "pico_mw": r["pico_mw"],
                           "wind_gwh": r["wind_gwh"], "solar_gwh": r["solar_gwh"],
                           "nuclear_gwh": r["nuclear_gwh"], "hydro_gwh": round(r["hydro_ros_gwh"]+r["hydro_res_gwh"],1),
                           "deficit_ger_g": round(r["no_servida_gwh"] * 1000 * VOLL / 1e9, 1)}
        worst = max(lole)
        cumple = worst <= 1.5
        out[name] = {"config": {k: v for k, v in cfg.items() if k in
                     ("demand_gwh","wind_gw","solar_gw","nuclear_gw","firm_gw","batt_gw","batt_gwh",
                      "pump_gw","pump_gwh","csp_gw","csp_gwh","h2_elec_gw","h2_gwh","h2_turb_gw",
                      "dr_gw","desal_gw","desal_gwh","hydro_gw","import_gw","export_gw")},
                     "lole_h_por_año": lole, "eens_gwh_por_año": eens, "vertido_twh_por_año": vert,
                     "firm_gwh_por_año": firm_gwh_l, "ns_pct_por_año": ns_pct,
                     "peor_lole_h": worst, "cumple_1_5h": cumple, "detalle": det}
        print(f"{name}: LOLE {lole} | peor {worst} h | {'CUMPLE' if cumple else 'NO CUMPLE'} | "
              f"vertido {vert} TWh | firme {firm_gwh_l} GWh/año | {time.time()-t0:.0f}s")

    # Comprobación de regresión R1 contra publicados
    r1 = out["R1_regresion_A_sin_nuclear_430"]["lole_h_por_año"]
    esperado = [272.0, 464.0, 357.0, 568.0, 443.0]
    out["R1_regresion"] = {"obtenido": r1, "publicado": esperado, "ok": r1 == esperado}
    print(f"REGRESIÓN R1: obtenido {r1} vs publicado {esperado} -> {'OK' if r1==esperado else 'FALLA'}")

    with open("/home/nan/Projects/PlanEnergia2050/datos/pniec_sim_nacional.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Guardado: datos/pniec_sim_nacional.json")
