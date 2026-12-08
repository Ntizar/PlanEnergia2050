#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sensibilidad: ¿el déficit del PNIEC es potencia-limitado (firmeza) o energía-limitado
(hidrología/almacén)? Corre el mix PNIEC con hidrología de tabla fija (28.764 GWh/año,
Tabla A.19) en vez de la hidrología REE medida, y con el bracket de almacén generoso.
Si el LOLE sigue >> 1,5 h, el déficit es de FIRMEZA (no nuestro por hidrología ni almacén)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim_pniec import simulate, run_closed, PNIEC_CENTRAL, YEARS

def run(cfg, label):
    loler = []
    for y in YEARS:
        r = run_closed(demand_gwh=301874, year=y, **cfg)
        loler.append(r["no_servida_horas"])
    peor = max(loler)
    print(f"{label}: LOLE/año {loler} | peor {peor} h | {'CUMPLE' if peor<=1.5 else 'NO CUMPLE'} 1,5 h")
    return loler

# Base: PNIEC central con hidrología REE medida (aportacion_variable=True, hydro_energy=0)
run(dict(PNIEC_CENTRAL), "PNIEC central, hidrología REE medida (referencia)")

# Sensibilidad 1: hidrología de tabla fija 28.764 GWh/año (Tabla A.19 PNIEC)
cfg_fija = dict(PNIEC_CENTRAL); cfg_fija["aportacion_variable"] = False; cfg_fija["hydro_energy_gwh"] = 28764.0
run(cfg_fija, "PNIEC central, hidrología tabla FIJA 28.764 GWh/año")

# Sensibilidad 2: almacén muy generoso (baterías 200 GWh + bombeo 300 + H2 1000) — ¿algún almacén lo salva?
cfg_big = dict(PNIEC_CENTRAL); cfg_big["batt_gwh"] = 200.0; cfg_big["pump_gwh"] = 300.0
cfg_big["h2_gwh"] = 1000.0; cfg_big["h2_turb_gw"] = 30.0
run(cfg_big, "PNIEC central, almacén MUY generoso (600+1000 GWh)")

# Sensibilidad 3: firmeza doubled (53 GW gas) — ¿cuánta firmeza haría falta?
cfg_firm = dict(PNIEC_CENTRAL); cfg_firm["firm_gw"] = 53.224
run(cfg_firm, "PNIEC central, firmeza DOBLADA (53,2 GW gas)")