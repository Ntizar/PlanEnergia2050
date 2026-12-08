#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprobación decisiva: ¿falla el PNIEC con SU PROPIA hipótesis de demanda de REE
(290-294 TWh, tabla D.8) o solo con los 302 TWh (final+pérdidas, tabla A.20)?
Si falla a 290-294 -> el hallazgo es blindado (firmeza). Si cumple -> la conclusión
cambia a 'no cumple la demanda que él mismo publica en A.20', un hallazgo sobre su
hipótesis de demanda, no sobre su firmeza."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim_pniec import run_closed, PNIEC_CENTRAL, YEARS

def run(dem, label):
    loler = []
    for y in YEARS:
        r = run_closed(demand_gwh=dem, year=y, **PNIEC_CENTRAL)
        loler.append(r["no_servida_horas"])
    peor = max(loler)
    verdict = "CUMPLE 1,5 h" if peor <= 1.5 else "NO CUMPLE"
    print(f"{label} ({dem:,} GWh): LOLE/año {loler} | peor {peor} h | {verdict}")
    return loler, peor

run(290000, "PNIEC central, demanda REE baja")
run(294000, "PNIEC central, demanda REE alta")
run(301874, "PNIEC central, demanda A.20 (final+pérdidas, referencia)")