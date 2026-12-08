# Auditoría de coherencia — Corpus Plan Renovable 2035 / Alternativo 2050

**Fecha:** 7 de diciembre de 2026 · **Fuente canónica:** cifras_canonicas.json v1.1 (2026-12-07)

## VEREDICTO: NO COHERENTE

| Resultado | Número |
|---|---|
| ❌ FALLAS (apariciones) | **3** |
| 🔴 Causas raíz | **3** |
| ⚠️ Advertencias | 0 |
| ℹ️ Informativos | 11 |
| ✅ Comprobaciones OK | 23 |

> Auditoría automática (script `w20_auditoria_v3.py`, reejecutable).
> No se modificó ningún documento fuente. Verifica sobre los PDF compilados y el markdown.

---

## Causas raíz (agrupadas)

### 1. [ALTO] Factura 'hoy/2026' con dos valores según documento
informe-final §9.9 da 16,95 c€/kWh, gantt y canónico dan 25,09 c€/kWh. Composición distinta (§9.9 energía 8,05 c€/kWh vs gantt 11,6). **Acción:** verificar si es el mismo concepto o ámbitos distintos. Si mismo concepto, fijar el canónico (retail completa: 25,09 → 16,41 → 16,05 c€/kWh).

### 2. [ALTO] Cadenas de proceso interno en PDFs
· 'pendiente de'×1 (ej: ['pendiente de'])

### 3. [MEDIO] LOLE máximo 2035: 693 vs 700 h
informe-sencillo usa 693 h ('entre 272 y 693 horas'), informe-final y JSON canónico usan 700. Sensibilidad §12.1: 693 h (B, DR 0). El 700 parece redondeo sin escenario. **Acción:** 272–693 h con etiqueta de escenario para cada LOLE (DR 0/6/20, peor año, 480 TWh).

---

## Hallazgos detallados (ordenados por gravedad)

### 1. ❌ [ALTO] Factura 2026 (ámbito)
- **Comprobación:** `factura_referencia_2026`
- **Evidencia:** informe-final §9.9 da 'Referencia 2026' doméstico = 16,95 c€/kWh (con impuestos), pero el gantt-y-costes y el JSON canónico dan la factura 'hoy' = 25,09 c€/kWh. Composición distinta: §9.9 energía 80,5 €/MWh (8,05 c€/kWh) vs gantt energía 11,6 c€/kWh. VERIFICAR si es el mismo concepto (factura doméstica actual) o ámbitos distintos (coste de sistema vs factura retail con todos los cargos). Si es el mismo concepto, incoherencia.

### 2. ❌ [ALTO] Cadenas prohibidas Informe técnico 2035
- **Comprobación:** `cadena_prohibida_pdf`
- **Evidencia:** 'pendiente de'×1 (ej: ['pendiente de'])
- **Ubicación:** informe-final

### 3. ❌ [MEDIO] LOLE máximo 2035
- **Comprobación:** `lole_max_693_vs_700`
- **Evidencia:** informe-sencillo usa 693 h como LOLE máximo ('entre 272 y 693 horas'), mientras el informe-final y el JSON canónico usan 700 h (envolvente 272-700). La sensibilidad §12.1 da 693 h (B, DR 0) como máximo puntual. El 700 parece redondeo sin escenario asociado. Reconciliar: o usar 693 en todas partes, o declarar 700 como envolvente redondeada.

---

## Comprobaciones OK (resumen)

- ✅ **Cadenas prohibidas Alternativo 2050**: Limpio
- ✅ **Cadenas prohibidas Gantt y costes**: Limpio
- ✅ **Cadenas prohibidas Informe sencillo**: Limpio
- ✅ **Coste propiedad 2050**: Coste propiedad 1950.3 G€ presente
- ✅ **Factura hoy 2035**: Informe técnico 2035: factura actual 25,09 c€/kWh presente (coincide con canónico)
- ✅ **Factura reducción %**: (25.09 - 16.41) / 25.09 = 34.6% (canónico dice 34.6%)
- ✅ **Forma Alternativo 2050**: 36 págs, 45 entradas outline, 6 imágenes en PDF, 1 figuras referenciadas en MD
- ✅ **Forma Gantt y costes**: 13 págs, 11 entradas outline, 10 imágenes en PDF, 10 figuras referenciadas en MD
- ✅ **Forma Informe sencillo**: 28 págs, 45 entradas outline, 15 imágenes en PDF, 15 figuras referenciadas en MD
- ✅ **Forma Informe técnico 2035**: 59 págs, 68 entradas outline, 21 imágenes en PDF, 0 figuras referenciadas en MD
- ✅ **LCOE 2050 canónicos**: LCOE distribuida 230 €/MWh presente: True; agregada 162 €/MWh presente: True
- ✅ **LCOE antiguo (método VP 35 años)**: Mención legítima (retractación) de '112,4 €/MWh' en plan-2050_md:699
- ✅ **LOLE 2035 envolvente**: Envolvente canónica 272-693 h. Valores por escenario: 633 h (v2 2025)=633h DENTRO; 346 h (DR)=346h DENTRO; 665 h (peor año v3)=665h DENTRO; 693 h (B DR0)=693h D
- ✅ **Mix 2035 (informe-final)**: Eólica 130 GW / FV 110 GW presentes en Informe técnico 2035 (línea ~29). Consistente con canónico v1.1.
- ✅ **PNIEC 2030**: PNIEC vigente (RD 986/2024: 76 GW FV, 62 GW eólica, horizonte 2030) citado correctamente y distinguido del mix 2035 (130 eólica / 110 FV). Sin mezcla de horizon
- ✅ **SHA256 gantt-y-costes.pdf**: Coincide: 8ff20393107130c7…
- ✅ **SHA256 informe-sencillo.pdf**: Coincide: 1c870e4c66bb5b0d…
- ✅ **SHA256 plan-alternativo-2050.pdf**: Coincide: f6e1ab6488645c78…
- ✅ **SHA256 plan-renovable-2035.pdf**: Coincide: 5325734fba994958…
- ✅ **Suma coste propiedad**: CAPEX 1117.0 + reposiciones 245.3 + OPEX 588.0 = 1950.3 G€ (canónico total 1950.3 G€) ✓

---

## Informativos (contexto)

- ℹ️ **LCOE 2050 rutas B/C**: Ruta B (H₂) = 172 €/MWh, ruta C = 161 €/MWh, nuclear-con-déficit = 119 €/MWh. No están en el JSON canónico (que solo fija distribuida 230, agregada A 162, nuclear 98, IEA 51) pero son comparaciones legítimas.
- ℹ️ **LOLE 700/693**: Informe técnico 2035: '700' aparece 6×, '693' aparece 23×
- ℹ️ **LOLE 700/693**: Informe sencillo: '700' aparece 1×, '693' aparece 2×
- ℹ️ **LOLE 700/693**: Gantt y costes: '700' aparece 1×, '693' aparece 0×
- ℹ️ **Mix 2035 (rutas)**: Sencillo y Gantt presentan capacidades por ruta (×2,2: 286/242 GW, ×3: ~5.800 GW), no el mix 2035 total. Estos son escenarios comparativos, no el plan 2035. Sin contradicción con el mix 130/110 GW del informe-final.
- ℹ️ **Mix 2035 nuclear**: Canónico nuclear 2035 = 7.1 GW (existente como puente hasta ~2032). Los 25-30 GW son obra nueva hipotética (escenarios de firmeza), no el mix 2035. Verificar que ningún documento presente 25-30 GW como el mix 2035 real.
- ℹ️ **Demanda 2035/2050**: Canónico: demanda central 2035 = 430.0 TWh (rango [377, 480]); demanda alto 2035 = 480.0 TWh; demanda diseño 2050 = 480.0 TWh. Son escenarios distintos declarados. Verificar que ningún documento mezcle 430 (central) con 
- ℹ️ **Demanda 430/480**: Informe técnico 2035: 430 TWh 10×, 480 TWh 15×
- ℹ️ **Demanda 430/480**: Informe sencillo: 430 TWh 1×, 480 TWh 3×
- ℹ️ **Demanda 430/480**: Gantt y costes: 430 TWh 0×, 480 TWh 2×
- ℹ️ **Demanda 430/480**: Alternativo 2050: 430 TWh 7×, 480 TWh 33×

---

## Documentos analizados

| Documento | Plan | MD líneas | PDF págs |
|---|---|---|---|
| Informe técnico 2035 | 2035 | 1094 | 59 |
| Informe sencillo | 2035 | 542 | 28 |
| Gantt y costes | 2035 | 221 | 13 |
| Alternativo 2050 | 2050 | 724 | 36 |

---

## Qué falta para que el JSON canónico cubra todo

El JSON v1.1 ya cubre `plan_2035` (demanda, presupuesto, mix, LOLE, VOLL, factura, coste déficit, plazos)
y el 2050 (LCOE, CAPEX, OPEX, propiedad, factura, LOLE zonal, capacidades, vidas).

**Huecos residuales detectados:**
- La factura 'hoy/2026' tiene dos valores según documento (25,09 en gantt/canónico vs 16,95 en informe-final §9.9). Falta fijar cuál es la factura doméstica actual canónica y su ámbito.
- El LOLE máximo 2035 aparece como 700 (canónico/final) y 693 (sencillo/§12.1). Fallo declarar la envolvente y su redondeo.
- Los valores de firmeza nuclear (25/30 GW obra nueva vs 7,1 GW puente) conviven; falta una etiqueta clara de escenario en cada mención.

---

*Reejecutable: `python3 auditoria/w20_auditoria_v3.py` desde la raíz del repositorio.*