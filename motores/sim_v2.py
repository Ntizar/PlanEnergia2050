#!/usr/bin/env python3
"""Simulación 2035 v2 — multi-año (ERA5 2021-2025), cierre de SOC iterativo,
sensitividades (DR, importaciones) y balance energético cerrado.

Cambios respecto a simulacion.py (v1):
- Perfiles de recurso por año climático (2021-2025), anclados al CF medido 2025.
- SOC inicial iterado hasta cierre (soc_fin == soc_init) para balance anual sostenible.
- Topes de exportación/importación realistas (capacidad de interconexión REE 2025).
- Balance por término con fuente, cerrado a cero.
- Sensibilidades: DR 0/3/6/10 GW, sin importaciones, export reducida.
"""
import json, os, math, datetime

OUT = "/home/nan/.hermes/cache/scratch/plan2035"
ERA5 = os.path.join(OUT, "era5")

# ---------------- perfiles multi-año ----------------
LOCS = ["acoruna","lugo","ourense","oviedo","santander","vitoria","pamplona","teruel",
        "burgos","salamanca","zamora","badajoz","merida","ciudad_real","albacete",
        "sevilla","jaen","almeria","murcia","zaragoza","madrid","barcelona"]
V_IN, V_RATED, V_OUT = 2.5, 10.0, 25.0
PR_BASE, TRACKER = 0.80, 1.15
CF_WIND_MED = 58598/32184/8.76   # 20,78 % MITECO 2025
CF_SOL_MED  = 60592/35823/8.76   # 19,31 % MITECO 2025

prov_tec = json.load(open(os.path.join(OUT, "plantas_por_provincia.json")))
PROV2LOC = {
 "A Coruña":"acoruna","Lugo":"lugo","Ourense":"ourense","Pontevedra":"ourense",
 "Asturias":"oviedo","Oviedo":"oviedo","Gijón":"oviedo","Santander":"santander","Cantabria":"santander",
 "Álava":"vitoria","Alava":"vitoria","Vizcaya":"vitoria","Bizkaia":"vitoria","Guipúzcoa":"vitoria","Gipuzkoa":"vitoria",
 "Navarra":"pamplona","Teruel":"teruel","Zaragoza":"zaragoza","Soria":"teruel","Segovia":"madrid",
 "Burgos":"burgos","Palencia":"burgos","Salamanca":"salamanca","Zamora":"zamora","León":"zamora","Valladolid":"zamora",
 "Ávila":"madrid","Avila":"madrid","Ciudad Real":"ciudad_real","Albacete":"albacete","Cuenca":"albacete",
 "Toledo":"madrid","Guadalajara":"madrid","Madrid":"madrid",
 "Badajoz":"badajoz","Cáceres":"merida","Caceres":"merida",
 "Sevilla":"sevilla","Jaén":"jaen","Jaen":"jaen","Córdoba":"jaen","Cordoba":"jaen","Huelva":"badajoz",
 "Cádiz":"sevilla","Cadiz":"sevilla","Granada":"almeria","Almería":"almeria","Almeria":"almeria",
 "Murcia":"murcia","Alicante":"murcia","Valencia":"murcia","Castellón":"teruel","Castellon":"teruel",
 "Barcelona":"barcelona","Girona":"barcelona","Lleida":"zaragoza","Tarragona":"barcelona",
 "Baleares":"murcia","Balears":"murcia",
}
wind_cap_prov = {p: v["wind"]["mw"] for p, v in prov_tec.items() if "wind" in v}
solar_cap_prov = {p: v["solar_pv"]["mw"] for p, v in prov_tec.items() if "solar_pv" in v}

def wind_cf(v):
    if v < V_IN or v >= V_OUT: return 0.0
    if v >= V_RATED: return 1.0
    return (v**3 - V_IN**3)/(V_RATED**3 - V_IN**3)

def solar_cf(g, t):
    tcell = t + 0.031*g
    ftemp = 1 - 0.004*(tcell - 25)
    return max(0.0, (g/1000.0)*PR_BASE*ftemp*TRACKER)

def national_profile(cap_by_prov, cf_by_loc, n):
    weights = {}
    for prov, tec in cap_by_prov.items():
        loc = PROV2LOC.get(prov)
        if loc: weights[loc] = weights.get(loc, 0) + tec
    tot = sum(weights.values())
    prof = [0.0]*n
    for loc, w in weights.items():
        for h in range(n): prof[h] += cf_by_loc[loc][h]*w
    return [x/tot for x in prof]

def load_year(year):
    """Devuelve wind_raw/solar_raw por punto para el año climático dado."""
    if year == 2025:
        src = {loc: json.load(open(os.path.join(ERA5, f"{loc}.json")))["hourly"] for loc in LOCS}
    else:
        full = {loc: json.load(open(os.path.join(ERA5, f"{loc}_2021_2024.json")))["hourly"] for loc in LOCS}
        # filtrar por año
        src = {}
        for loc in LOCS:
            times = full[loc]["time"]
            idx = [i for i, t in enumerate(times) if t.startswith(str(year))]
            src[loc] = {k: [full[loc][k][i] for i in idx] for k in full[loc]}
    n = len(src[LOCS[0]]["time"])
    wind_raw = {loc: [wind_cf(v/3.6) for v in src[loc]["wind_speed_100m"]] for loc in LOCS}
    solar_raw = {loc: [solar_cf(g, t) for g, t in zip(src[loc]["shortwave_radiation"], src[loc]["temperature_2m"])] for loc in LOCS}
    return wind_raw, solar_raw, n

# factor de calibración de sesgo de modelo (de 2025): k = CF_medido / CF_modelo_media_sitios
_w25, _s25, n25 = load_year(2025)
_w_ann = {loc: sum(_w25[loc])/n25 for loc in LOCS}
_s_ann = {loc: sum(_s25[loc])/n25 for loc in LOCS}
K_W = CF_WIND_MED/(sum(_w_ann.values())/len(LOCS))
K_S = CF_SOL_MED/(sum(_s_ann.values())/len(LOCS))

# CF crudo (ponderado por capacidad) por año, para el anclaje
_raw_cf = {}
for y in [2021,2022,2023,2024,2025]:
    wr, sr, n = load_year(y)
    wp = national_profile(wind_cap_prov, {l:[x*K_W for x in wr[l]] for l in LOCS}, n)
    sp = national_profile(solar_cap_prov, {l:[min(1.0,x*K_S) for x in sr[l]] for l in LOCS}, n)
    _raw_cf[y] = (sum(wp)/n, sum(sp)/n, n)
SC_W = CF_WIND_MED/_raw_cf[2025][0]
SC_S = CF_SOL_MED/_raw_cf[2025][1]

_profiles_cache = {}
def year_profiles(year):
    if year in _profiles_cache: return _profiles_cache[year]
    wr, sr, n = load_year(year)
    wp = national_profile(wind_cap_prov, {l:[x*K_W for x in wr[l]] for l in LOCS}, n)
    sp = national_profile(solar_cap_prov, {l:[min(1.0,x*K_S) for x in sr[l]] for l in LOCS}, n)
    wp = [min(1.0, x*SC_W) for x in wp]
    sp = [min(1.0, x*SC_S) for x in sp]
    _profiles_cache[year] = (wp, sp, n)
    return _profiles_cache[year]

# ---------------- demanda ----------------
HOUR_SHAPE = [0.80,0.77,0.75,0.74,0.75,0.78, 0.88,1.02,1.08,1.06,1.04,1.03,
              1.02,1.00,0.99,1.00,1.03,1.08, 1.14,1.22,1.26,1.20,1.02,0.90]
MONTH_SEASON = {1:1.09,2:1.04,3:1.00,4:0.97,5:0.95,6:0.98, 7:1.04,8:1.03,9:0.97,10:0.98,11:1.02,12:1.07}
def demand_profile(annual_gwh, year, n):
    days = (n + 23)//24
    d0 = datetime.date(year,1,1)
    raw = []
    for i in range(days):
        dt = d0 + datetime.timedelta(days=i)
        season = MONTH_SEASON[dt.month]; wknd = 0.92 if dt.weekday()>=5 else 1.0
        for h in range(24): raw.append(HOUR_SHAPE[h]*season*wknd)
    raw = raw[:n]
    mean_t = annual_gwh*1000/n
    scale = mean_t/(sum(raw)/n)
    p = [x*scale for x in raw]
    return p, max(p)

# ---------------- simulación ----------------
def simulate(demand_gwh, wind_gw, solar_gw, nuclear_gw, hydro_gw, hydro_energy_gwh,
             csp_gw, csp_gwh, batt_gw, batt_gwh, pump_gw, pump_gwh,
             h2_elec_gw, h2_gwh, h2_turb_gw, import_gw, export_gw, dr_gw=0,
             rt_batt=0.88, rt_pump=0.78, rt_csp=0.85, rt_h2=0.40,
             year=2025, soc0=(0.5,0.5,0.3,0.3)):
    WIND, SOLAR, n = year_profiles(year)
    dem, dem_peak = demand_profile(demand_gwh, year, n)
    wind_mw = [wind_gw*1000*c for c in WIND]
    solar_mw = [solar_gw*1000*c for c in SOLAR]
    nuclear_mw = nuclear_gw*1000*0.83
    ros_mw = min(hydro_gw*1000*0.15, hydro_energy_gwh*1000*0.15/n)
    soc_b = batt_gwh*1000*soc0[0]; soc_p = pump_gwh*1000*soc0[1]
    soc_c = csp_gwh*1000*soc0[2]; soc_h = h2_gwh*1000*soc0[3]
    soc_b_init,soc_p_init,soc_c_init,soc_h_init = soc_b,soc_p,soc_c,soc_h
    hydro_used=0.0; last_day=-1; hydro_day_used=0.0
    curtail=ns=ns_hours=exports=imports=0.0
    h2_made=h2_burned=batt_cyc=pump_cyc=csp_cyc=0.0
    batt_ch=pump_ch=csp_ch=h2_ch=0.0; dr_total=0.0
    renew_mwh=surplus_mwh=deficit_mwh=0.0; wind_mwh=solar_mwh=0.0
    stress_hours=0; stress_max=0.0
    calm_hours=0  # horas con eólica+FV < 20% demanda (calma)
    for h in range(n):
        d = dem[h]; base = nuclear_mw+ros_mw; var = wind_mw[h]+solar_mw[h]
        wind_mwh+=wind_mw[h]; solar_mwh+=solar_mw[h]; renew_mwh+=var
        if var < 0.20*d: calm_hours+=1
        net = d-base-var
        if net > 0:
            need=net; deficit_mwh+=net
            if need>5000: stress_hours+=1; stress_max=max(stress_max,need)
            day_idx=h//24
            if day_idx!=last_day: last_day=day_idx; hydro_day_used=0.0
            hydro_day_cap=hydro_energy_gwh*1000/365*2
            h_left_day=max(0.0,hydro_day_cap-hydro_day_used)
            h_left_year=max(0.0,hydro_energy_gwh*1000-hydro_used)
            hd=min(hydro_gw*1000,need,h_left_day,h_left_year)
            hydro_used+=hd; hydro_day_used+=hd; need-=hd
            cd=min(csp_gw*1000,need,soc_c*rt_csp); soc_c-=cd/rt_csp; csp_cyc+=cd; need-=cd
            bd=min(batt_gw*1000,need,soc_b*rt_batt); soc_b-=bd/rt_batt; batt_cyc+=bd; need-=bd
            pd=min(pump_gw*1000,need,soc_p*rt_pump); soc_p-=pd/rt_pump; pump_cyc+=pd; need-=pd
            htd=min(h2_turb_gw*1000,need,soc_h*rt_h2); soc_h-=htd/rt_h2; h2_burned+=htd; need-=htd
            imp=min(import_gw*1000,need); imports+=imp; need-=imp
            dr=min(dr_gw*1000,need); dr_total+=dr; need-=dr
            if need>0.5: ns+=need; ns_hours+=1
        else:
            surplus=-net; surplus_mwh+=surplus
            bc=min(batt_gw*1000,surplus,batt_gwh*1000-soc_b); soc_b+=bc; batt_ch+=bc; surplus-=bc
            pc=min(pump_gw*1000,surplus,pump_gwh*1000-soc_p); soc_p+=pc; pump_ch+=pc; surplus-=pc
            cc=min(csp_gw*1000,surplus*0.5,csp_gwh*1000-soc_c); soc_c+=cc; csp_ch+=cc; surplus-=cc
            hc=min(h2_elec_gw*1000,surplus,h2_gwh*1000-soc_h); soc_h+=hc; h2_made+=hc; h2_ch+=hc; surplus-=hc
            ex=min(export_gw*1000,surplus); exports+=ex; surplus-=ex
            curtail+=surplus
    dsoc = (soc_b_init-soc_b)+(soc_p_init-soc_p)+(soc_c_init-soc_c)+(soc_h_init-soc_h)
    storage_loss = (batt_ch+pump_ch+csp_ch+h2_ch)-(batt_cyc+pump_cyc+csp_cyc+h2_burned)
    gen_gwh = (renew_mwh + nuclear_mw*n + ros_mw*n + hydro_used)/1000
    return {
        "year": year, "n_hours": n, "demanda_gwh": demand_gwh, "pico_mw": round(dem_peak),
        "renovable_gwh": round(renew_mwh/1000), "wind_gwh": round(wind_mwh/1000), "solar_gwh": round(solar_mwh/1000),
        "nuclear_gwh": round(nuclear_mw*n/1000), "hydro_ros_gwh": round(ros_mw*n/1000,1), "hydro_res_gwh": round(hydro_used/1000,1),
        "generacion_total_gwh": round(gen_gwh),
        "excedente_gwh": round(surplus_mwh/1000), "vertido_gwh": round(curtail/1000),
        "no_servida_gwh": round(ns/1000,2), "no_servida_horas": ns_hours,
        "importes_gwh": round(imports/1000), "exportes_gwh": round(exports/1000),
        "dr_gwh": round(dr_total/1000),
        "h2_prod_gwh": round(h2_made/1000), "h2_cons_gwh": round(h2_burned/1000),
        "batt_ch_gwh": round(batt_ch/1000), "batt_del_gwh": round(batt_cyc/1000),
        "pump_ch_gwh": round(pump_ch/1000), "pump_del_gwh": round(pump_cyc/1000),
        "csp_ch_gwh": round(csp_ch/1000), "csp_del_gwh": round(csp_cyc/1000),
        "h2_ch_gwh": round(h2_ch/1000), "h2_del_gwh": round(h2_burned/1000),
        "storage_loss_gwh": round(storage_loss/1000,1), "dsoc_gwh": round(dsoc/1000,1),
        "soc_batt_fin": round(soc_b/1000,1), "soc_pump_fin": round(soc_p/1000,1),
        "soc_h2_fin": round(soc_h/1000,1), "soc_csp_fin": round(soc_c/1000,1),
        "stress_hours": stress_hours, "stress_max_mw": round(stress_max), "calma_hours": calm_hours,
        "cf_wind": round(sum(WIND)/n*100,2), "cf_solar": round(sum(SOLAR)/n*100,2),
    }

def run_closed(**kw):
    """Itera soc0 hasta cierre (soc_fin == soc_init)."""
    soc0 = (0.5,0.5,0.3,0.3)
    r = None
    for it in range(8):
        r = simulate(soc0=soc0, **kw)
        # objetivo: soc_fin fracción == soc0 fracción
        tgt = (kw["batt_gwh"]*1000*soc0[0], kw["pump_gwh"]*1000*soc0[1], kw["csp_gwh"]*1000*soc0[2], kw["h2_gwh"]*1000*soc0[3])
        fin = (r["soc_batt_fin"]*1000, r["soc_pump_fin"]*1000, r["soc_csp_fin"]*1000, r["soc_h2_fin"]*1000)
        diff = max(abs(f-t) for f,t in zip(fin,tgt))
        if diff < 500:  # < 0,5 GWh
            break
        # actualizar soc0 hacia soc_fin (amortiguado)
        soc0 = tuple(0.5*(s + f/cap/1000) for s,f,cap in zip(soc0, fin, [kw["batt_gwh"],kw["pump_gwh"],kw["csp_gwh"],kw["h2_gwh"]]))
    r["soc_cierre_iter"] = it+1
    return r

if __name__ == "__main__":
    print(f"K_W={K_W:.3f} K_S={K_S:.3f} SC_W={SC_W:.3f} SC_S={SC_S:.3f}")
    for y in [2021,2022,2023,2024,2025]:
        cf = _raw_cf[y]
        print(f"  {y}: CF eólica crudo {cf[0]*100:.2f}% -> anclado {cf[0]*SC_W*100:.2f}%, FV {cf[1]*SC_S*100:.2f}%, {cf[2]} h")
