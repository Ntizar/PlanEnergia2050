#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W23 — Auditoría de coherencia de la comparativa PNIEC (adaptada de w20_reaudita.py).
Verifica que docs/comparativa-pniec.md y .pdf son coherentes con la fuente única
datos/cifras_canonicas.json (bloques pniec_2030 / pniec_sim_2026 / pniec_sensibilidad_2026)
y internamente coherentes. SOLO LEE. Esperado: COHERENTE, 0 fallos.
"""
import os, re, json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD   = ROOT / "docs" / "comparativa-pniec.md"
PDF  = ROOT / "docs" / "comparativa-pniec.pdf"
CANON= ROOT / "datos" / "cifras_canonicas.json"

checks = []
def add(check, ok, evidence, severity="alto"):
    checks.append({"check": check, "result": "OK" if ok else "FALLO",
                   "severity": severity, "evidence": evidence})

canon = json.load(open(CANON, encoding="utf-8"))
p26 = canon["pniec_2030"]; sim = canon["pniec_sim_2026"]; sens = canon["pniec_sensibilidad_2026"]
md = MD.read_text(encoding="utf-8", errors="replace") if MD.exists() else ""
md_norm = md.replace(".", "").replace(",", "")  # para números sin separador

# ── CHECK 1: aritmética de la demanda (302 TWh) ──────────────────────────────
dem = p26["demanda_gwh_2030"]
add("Aritmética demanda: final + pérdidas = final+pérdidas",
    dem["final"] + dem["perdidas"] == dem["final_mas_perdidas"],
    f"{dem['final']} + {dem['perdidas']} = {dem['final_mas_perdidas']}")
add("Aritmética demanda: (final+pérdidas) + transformación = barras",
    dem["final_mas_perdidas"] + dem["transformacion_electrolisis"] == dem["barras_de_central"],
    f"{dem['final_mas_perdidas']} + {dem['transformacion_electrolisis']} = {dem['barras_de_central']}")
add("Informe cita 302 TWh como final+pérdidas (no interpolación)",
    "273.805" in md and "28.069" in md and "301.874" in md,
    "273.805 + 28.069 = 301.874 presentes en el informe")

# ── CHECK 2: cifras del PNIEC (tabla 2.5) presentes en el informe ────────────
pot = p26["potencia_objetivos_2030_mw"]
for nom, clave in [("FV","fotovoltaica"),("eólica","eolica_terraza_marina"),("termosolar","termosolar"),
                   ("nuclear","nuclear"),("hidro","hidraulica"),("CICL","ciclo_combinado")]:
    v = pot[clave]
    fmt = f"{v:,}".replace(",", ".")  # 76.277
    add(f"Tabla 2.5 {nom} {fmt} en informe", fmt in md, f"valor {v} MW")

# ── CHECK 3: fiabilidad REE declarada + vertido + interconexión ──────────────
fr = p26["fiabilidad_ree_declarada"]; exc = p26["excedentes_declarados"]
add("REE declara 0 h / muestra 1982-2016", "0 h" in md and "1982-2016" in md, "fiabilidad REE")
add("Vertido REE 21,7 TWh (7,3 %) en informe", "21,7" in md and "7,3" in md, "excedentes p.630")
add("Interconexión Francia 5 GW en informe", "5 GW" in md, "NTC España-Francia")

# ── CHECK 4: LOLE simulado (informe) vs JSON ─────────────────────────────────
n1 = sim["nacional_lole_h_por_año"]["N1_pniec_central_302twh"]
add("LOLE PNIEC central 302 TWh [93..183] en informe",
    max(n1)==183 and min(n1)==93 and "183" in md and "93" in md,
    f"N1 = {n1}, peor {max(n1)} h")
n3 = sim["nacional_lole_h_por_año"]["N3_pniec_central_480twh"]
add("LOLE PNIEC 480 TWh colapso (2.260-2.627) en informe",
    "2.627" in md or "2627" in md_norm, f"N3 peor {max(n3)} h")
n4 = sim["nacional_lole_h_por_año"]["N4_nuestro2050_480twh"]
add("Plan modelado 0 h (N4/N5) en informe", max(n4)==0 and "0 h" in md, f"N4 = {n4}")

# ── CHECK 5: sensibilidad (la evidencia del déficit de firmeza) ───────────────
add("Sensibilidad: demanda REE 290-294 TWh falla (132-149 h)",
    sens["demanda_ree_290_294"]["peor_290_h"]==132 and sens["demanda_ree_290_294"]["peor_294_h"]==149
    and "132" in md and "149" in md, "falla con su propia demanda")
add("Sensibilidad: hidrología tabla fija EMPEORA (223 h)",
    sens["hidrologia_tabla_fija_28764"]["peor_h"]==223 and "223" in md, "no es hidrología")
add("Sensibilidad: almacén generoso apenas mejora (172 h)",
    sens["almacen_generoso_1600gwh"]["peor_h"]==172 and "172" in md, "potencia-limitado")
add("Sensibilidad: firmeza doblada 0 h (53,2 GW)",
    sens["firmeza_doblada_53gw"]["peor_h"]==0 and "53,2" in md, "solo se resuelve doblando gas")
add("Hallazgo clave 'potencia-limitado, no energía-limitado' en informe",
    "potencia-limitado" in md.lower() or "POTENCIA-limitado" in md, "tesis central")

# ── CHECK 6: coste en unidades homogéneas (G€, coma decimal) ─────────────────
add("Coste sistema modelado 1.117,0 G€ en informe", "1.117,0" in md, "CAPEX propio")
add("Coste parte eléctrica PNIEC 166,3 G€ en informe", "166,3" in md, "37%+17% de 308")
add("Coste plan entero PNIEC 308,0 G€ en informe", "308,0" in md or "308.000" in md, "pp.37-38")
add("Ratio 3,6× (1.117/308) en informe", "3,6" in md, f"{1117.0/308.0:.1f}×")
add("NO mezcla M€ y G€ sin declarar (308.000 M€ = 308,0 G€)",
    ("308.000" in md and "308,0" in md) or "308,0 G€" in md, "unidades declaradas")

# ── CHECK 7: coherencia interna (sin contradicción 'ambos alcanzan fiabilidad') ─
add("Sin contradicción 'ambos alcanzan fiabilidad'",
    "ambos alcanzan fiabilidad" not in md.lower() and "los dos planes alcanzan" not in md.lower(),
    "tesis corregida: PNIEC declara 0 h con su muestra; no se reproduce con ERA5 2021-2025")
add("Tesis correcta presente ('no se reproduce')", "no se reproduce" in md, "framing de Leo")

# ── CHECK 8: integridad del PDF ──────────────────────────────────────────────
if PDF.exists():
    import pymupdf
    d = pymupdf.open(str(PDF))
    npag = len(d); nimg = sum(len(p.get_images()) for p in d)
    txt = "\n".join(p.get_text() for p in d); d.close()
    add("PDF: 4 figuras incrustadas", nimg==4, f"{nimg} imágenes, {npag} páginas")
    add("PDF: sin glifos rotos ni figuras perdidas",
        "figura no encontrada" not in txt and "&amp;" not in txt and "\ufffd" not in txt and "@@IMG" not in txt,
        "texto limpio")
    add("PDF: contiene la tesis corregida", "no se reproduce" in txt, "coherente con el MD")
    add("PDF: sensible a la demanda REE (132/149 h)", "132" in txt and "149" in txt, "sensibilidad dentro")
else:
    add("PDF existe", False, "comparativa-pniec.pdf no encontrado")

# ── Veredicto ────────────────────────────────────────────────────────────────
fallos = [c for c in checks if c["result"]=="FALLO"]
ok = len(checks)-len(fallos)
print(f"{'='*60}\nAUDITORÍA W23 · comparativa PNIEC\n{'='*60}")
for c in checks:
    mark = "✓" if c["result"]=="OK" else "✗ FALLO"
    print(f"  [{mark}] {c['check']}  —  {c['evidence']}")
print(f"{'-'*60}\nVEREDICTO: {'COHERENTE' if not fallos else str(len(fallos))+' FALLO(S)'} · {ok} OK / {len(checks)} comprobaciones")

# Persistir salida
out = {"fecha": "2026-12-08", "veredicto": "COHERENTE" if not fallos else f"{len(fallos)} FALLOS",
       "comprobaciones": len(checks), "ok": ok, "fallos": len(fallos), "checks": checks}
json.dump(out, open(ROOT/"auditoria"/"auditoria-pniec.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\nSalida: auditoria/auditoria-pniec.json")