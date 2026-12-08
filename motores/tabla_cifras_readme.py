#!/usr/bin/env python3
"""Genera la tabla de cifras clave del README desde datos/cifras_canonicas.json.

El README no teclea cifras: esta tabla se regenera con
    python3 motores/tabla_cifras_readme.py
y su salida se pega en la sección «Cifras clave» del README.
"""
import json, os
from pathlib import Path

CANON = Path(__file__).resolve().parent.parent / "datos" / "cifras_canonicas.json"

def es(x, dec=0):
    """Formatea un número en estilo español: 1.117, 26,45."""
    if x is None:
        return "—"
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

c = json.loads(CANON.read_text(encoding="utf-8"))

dist = "distribuido_zonal_f40_s15g0"
rows = []
rows.append(("Demanda de diseño (2050)", f"{es(c['demanda']['espana_2050_twh'])} TWh/año",
             "Demanda modelada nacional (electrificación de transporte, calor e industria)"))
rows.append(("CAPEX · diseño distribuido", f"{es(c['capex'][dist]['total_g'])} G€",
             "Península · diseño zonal f40·s15·g0"))
rows.append(("CAPEX · candidata agregada A", f"{es(c['capex']['agregada_candidata_a']['total_g'])} G€",
             "Nacional · no zonal"))
rows.append(("OPEX", f"{es(c['opex'][dist]['total_g_año'], 2)} G€/año", "Península · O&M + variable"))
cp = c["coste_propiedad"][dist]
rows.append(("Coste de propiedad 2026–2060", f"{es(cp['total_2026_2060_g'], 1)} G€",
             f"CAPEX {es(cp['capex_instalacion_2026_2050_g'])} + reposiciones {es(cp['capex_reposiciones_2051_2060_g'], 1)} + OPEX {es(cp['opex_2026_2060_g'])} (valor presente 6 %)"))
rows.append(("LCOE · diseño distribuido", f"{es(c['lcoe'][dist]['valor'])} €/MWh", "Península · CRF 6 % por tecnología"))
rows.append(("LCOE · agregada A", f"{es(c['lcoe']['agregada_candidata_a']['valor'])} €/MWh", "Nacional · 0 h pero no zonal"))
rows.append(("LCOE · nuclear 25 GW", f"{es(c['lcoe']['nuclear_25gw']['valor'])} €/MWh",
             f"LOLE {es(c['lole']['nuclear_25gw_480twh']['h'])} h a 480 TWh — no cumple el estándar de 1,5 h"))
rows.append(("LOLE · península", f"{es(c['lole']['distribuido_zonal_f40_s15g0_peninsula']['h'])} h/año",
             "10/10 zonas peninsulares · ERA5 2021–2025"))
rows.append(("LOLE · nuclear 25 GW a 480 TWh", f"{es(c['lole']['nuclear_25gw_480twh']['h'])} h/año",
             "Falla el estándar (objetivo 1,5 h/año)"))
rows.append(("LOLE · IEA 7 GW/año", f"{es(c['lole']['iea_7gw_año']['h'])} h/año", "Fracasa estrepitosamente"))
f = c["factura"]["hogar"]
rows.append(("Factura doméstica", f"{es(f['c_kwh'], 2)} c€/kWh · {es(f['total_eur_mens'], 1)} €/mes",
             f"{es(f['consumo_kwh_año'])} kWh/año · energía {es(f['energia_c_kwh'], 2)} + red {es(f['red_c_kwh'], 2)} + impuestos {es(f['impuestos_c_kwh'], 2)}"))
e = c["factura"]["empresa"]
rows.append(("Factura empresarial", f"{es(e['total_eur_año'])} €/año",
             f"{es(e['consumo_mwh_año'])} MWh/año · {es(e['total_eur_mens'], 1)} €/mes"))
rows.append(("Valor de la fiabilidad perdida (VOLL)", f"{es(c['plan_2035']['voll']['valor'])} €/MWh",
             "BOE-A-2025-14438 · [MEDIDO — norma]"))
fb = c["plan_2035"]["factura_2035"]
rows.append(("Factura 2035 · hoy → plan", f"{es(fb['actual_c_kwh'], 2)} → {es(fb['plan_c_kwh'], 2)} c€/kWh",
             f"Reducción del {es(fb['reduccion_pct'], 1)} %"))

print("| Cifra | Valor | Notas |")
print("|---|---|---|")
for nombre, valor, nota in rows:
    print(f"| **{nombre}** | {valor} | {nota} |")
