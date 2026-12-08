# El sistema energético español: hoy (2024) y 2050

**Fuente:** Balance Energético de España 2024 (MITECO) · Plan zonal distribuido f40_s15g0 (península) · Finanzas 2050 v2.

---

## Lo primero que hay que saber

**El plan NO se paga solo con lo que deja de salir en petróleo y gas.**

- Lo que España deja de pagar al exterior por petróleo y gas (balanza fósil neta 2024): **30,3 G€/año** (rango 30–47 según precio del gas).
- Lo que cuesta construir el sistema (CAPEX): **1.117,0 G€**.
- **Payback simple contra la fuga exterior: ≈ 37 años** (rango 24–37 según precio del fósil). Etiqueta: *payback simple solo contra fuga exterior neta, sin valor residual, sin reposiciones, sin OPEX*.

**Pero el plan se justifica por otras tres vías que el payback simple ignora:**

1. **Fiabilidad:** evita **138–280 G€/año** de energía no servida (EENS × VOLL 22.879 €/MWh, BOE-A-2025-14438) — el coste social de los apagones. No es caja, es valor reglamentario.
2. **Soberanía:** independencia de suministros exteriores volátiles (hoy el 67 % de la primaria es petróleo y gas importados).
3. **Valor residual:** en el año 37 el bombeo (vida 40–80 años) aún queda ~50 % de vida útil; eólica/FV (25–30 años) cerca de fin de vida. El sistema **sigue dando servicio después** del punto de equilibrio.

**Titular honesto:** el plan no es un negocio de payback comercial. Es una inversión en **fiabilidad, soberanía y activos de larga vida**. El ahorro por fuga exterior (30,3 G€/año) es real pero lento de recuperar (≈ 37 años); el beneficio completo —fiabilidad + soberanía + valor residual— es lo que justifica la inversión. **Ningún titular de ahorro se presenta sin el plazo al lado.**

---

## 1. El presente: dependencia del fósil importado

### 1.1 Balance energético 2024 (MITECO, ODS oficial)

- **Energía primaria:** 1.372,6 TWh
- **Consumo final:** 988,2 TWh
- **Pérdidas de transformación y autoconsumo:** 384,4 TWh

**Origen de la primaria:**

| Vector | TWh | % |
|--------|-----|---|
| Petróleo y derivados | 637,2 | 46,4 % |
| Gas natural | 279,9 | 20,4 % |
| Renovables | 261,5 | 19,1 % |
| Nuclear | 165,3 | 12,0 % |
| Carbón | 28,7 | 2,1 % |

**El 67 % de la energía primaria es petróleo y gas importados.**

### 1.2 Factura de importaciones fósiles (2024)

Fuente: Ministerio de Industria, Comercio y Empresa, *Informe Mensual de Comercio Exterior*, diciembre 2024 (aduanas).

| Concepto | Importe (G€) |
|----------|--------------|
| Petróleo importado | 46,3 |
| Gas natural importado | 9,8 |
| **BRUTO (importaciones)** | **56,0** |
| Petróleo exportado (derivados) | −24,5 |
| Gas exportado | −1,2 |
| **BALANCE FÓSIL NETO** | **30,3** |

**Déficit comercial energético total 2024:** 30,4 G€.

**Nota metodológica:** España exporta derivados petrolíferos y gas; lo que deja de salir cada año es la balanza **neta** (30,3 G€), no las importaciones brutas (56,0 G€). El ahorro se calcula sobre la balanza neta.

### 1.3 Demanda final por sector (2024)

| Sector | TWh |
|--------|-----|
| Transporte | 382,3 |
| Industria | 222,1 |
| Hogares | 161,6 |
| Servicios | 128,9 |
| Agro y pesca | 31,6 |
| No energético (desalación, H₂) | 61,7 |
| Pérdidas y autoconsumo | 384,4 |

---

## 2. El futuro: plan zonal 2050

### 2.1 Configuración del sistema (f40_s15g0, península)

**Demanda electricada 2050:** 480 TWh (electrificación de transporte, industria, calor residencial).

**Generación renovable 2050:**

| Tecnología | Capacidad | Generación (TWh) |
|------------|-----------|------------------|
| Eólica | 254,7 GW | 580,1 |
| Solar FV | 214,8 GW | 357,5 |
| Hidráulica neta | — | 85,4 |
| **Total** | — | **1.023,0** |

**Almacenamiento y flexibilidad:**

| Tecnología | Capacidad |
|------------|-----------|
| Bombeo marino | 87,5 GW / 1.313 GWh |
| Bombeo cerrado | 162,5 GW / 2.437 GWh |
| Baterías | 225 GW / 900 GWh |
| H₂ electrolizador | 40 GW |
| H₂ almacenamiento | 400 GWh |
| H₂ turbina | 40 GW |

### 2.2 Vertido (curtailment) 2050

**Generación total:** 1.023 TWh.
**Demanda electricada:** 480 TWh.
**Vertido (excedente no servido):** 502 TWh = **49,1 %** de la generación.

El vertido es inherente a un sistema 100 % renovable con alta penetración de eólica y solar: la generación supera la demanda y el almacenamiento en horas de máxima producción. El coste ya está en el CAPEX (sobredimensionado para cubrir la demanda en horas críticas); el vertido es energía que se pierde por diseño, no por fallo.

### 2.3 Demanda sectorial 2050

| Sector | TWh |
|--------|-----|
| Industria | 150,0 |
| Hogares | 100,0 |
| Transporte | 95,0 |
| Servicios | 70,0 |
| Agro y pesca | 30,0 |
| Desalación | 14,0 |
| Otros (H₂, etc.) | 21,0 |
| **Total** | **480,0** |

### 2.4 Coste del sistema (finanzas_2050.json)

**CAPEX (inversión única 2026–2050):** 1.117,0 G€

| Componente | G€ |
|------------|-----|
| Eólica nueva (254,7 GW) | 226,7 |
| FV nueva (214,8 GW) | 160,2 |
| Bombeo marino | 218,8 |
| Bombeo cerrado | 243,8 |
| Baterías (900 GWh) | 137,7 |
| H₂ electrolizador (40 GW) | 24,0 |
| H₂ almacenamiento (400 GWh) | 30,0 |
| H₂ turbina (40 GW) | 40,0 |
| Red base REE + refuerzo | 24,0 |
| Red aérea (2.000 km) | 1,1 |
| Red subterránea (800 km) | 1,4 |
| Subestaciones (20 pos. 400 kV) | 0,0 |
| Desalación (4,7 Mm³/día) | 9,3 |
| **Total** | **1.117,0** |

**OPEX anual (2050, en régimen):** 26,45 G€/año

| Componente | G€/año |
|------------|--------|
| Eólica O&M | 7,15 |
| FV O&M | 2,90 |
| Bombeo O&M | 11,25 |
| Baterías O&M | 2,75 |
| H₂ O&M (elec + turbina) | 1,00 |
| H₂ almacenamiento O&M | 0,40 |
| Red peajes | 0,40 |
| Desalación OPEX | 0,60 |
| **Total** | **26,45** |

**Reposiciones hasta 2050:** 299,4 G€ (baterías 2 lotes 2038/2050: 275,4 G€ + electrolizador 2050: 24,0 G€).

**LCOE:** 230 €/MWh (valor presente descontado al 6 %, 2026–2060, 480 TWh/año).

**LOLE (Loss of Load Expectation):** 0 h/año (fiabilidad plena, sin déficit de servicio).

---

## 3. Ahorro neto: flujo vs stock

### 3.1 Flujo: lo que deja de salir cada año

**Balanza fósil neta 2024:** 30,3 G€/año.

**Rango por volatilidad del precio del gas:**

- **2024 (precio bajo):** 30,3 G€/año.
- **2022 (crisis energética, gas ~26,2 G€ import):** ~46,7 G€/año.
- **Rango:** **30–47 G€/año** según precio del fósil.

### 3.2 Stock: lo que cuesta construirlo

**CAPEX:** 1.117,0 G€ (inversión única 2026–2050).
**OPEX:** 26,45 G€/año (coste doméstico de operación).
**Reposiciones:** 299,4 G€ hasta 2050 + baterías cada 12 años (coste doméstico a largo plazo).

### 3.3 La trampa del «neto»

Restar literalmente OPEX + reposiciones (domésticos, ~38,4 G€/año) al flujo exterior (30,3 G€/año) da **−8,1 G€/año** — negativo y engañoso, porque mezcla:

- **Dinero doméstico** (OPEX, reposiciones): recircula en la economía española.
- **Fuga exterior** (30,3 G€/año): sale del país.

**Son naturalezas distintas.** El beneficio exterior (+30,3 G€/año) se mantiene por sí solo; el coste doméstico (OPEX + reposiciones) es el precio de la soberanía energética, no una resta al beneficio exterior.

### 3.4 Payback: el caveat honesto

**Payback simple solo contra fuga exterior neta:**

- 1.117,0 G€ / 30,3 G€/año ≈ **37 años** (2024, precio bajo).
- 1.117,0 G€ / 46,7 G€/año ≈ **24 años** (crisis gas, precio alto).
- **Rango:** 24–37 años según precio del fósil.

**Etiqueta:** «payback simple solo contra fuga exterior neta, sin valor residual, sin reposiciones, sin OPEX».

**Los 3 matices que cambian la lectura:**

1. **El beneficio NO es solo la fuga exterior.** El plan evita además **138–280 G€/año de energía no servida** (EENS × VOLL 22.879 €/MWh, BOE-A-2025-14438) — valor reglamentario, no es caja, pero es el coste social de los apagones. Y da **soberanía energética** (independencia de suministros exteriores volátiles).

2. **Valor residual.** En el año 37, el bombeo (vida 40–80 años) aún queda ~50 % de vida útil; eólica/FV (25–30 años) están cerca de fin de vida. Un payback simple ignora que el sistema **sigue dando servicio después** del punto de equilibrio.

3. **Reposiciones.** El CAPEX inicial (1.117,0 G€) no es toda la inversión del ciclo de vida: hay que sumar reposiciones (299,4 G€ hasta 2050 + baterías cada 12 años). Un payback completo debería considerarlas.

**Titular honesto:**

> **El plan NO se paga solo con lo que deja de salir en petróleo y gas.** Payback simple contra fuga exterior ≈ 37 años (rango 24–37). Se justifica por **fiabilidad** (evita 138–280 G€/año de energía no servida), **soberanía** y **valor residual** — no como negocio de payback comercial.

---

## 4. Comparación con PNIEC 2023–2030

**PNIEC (Plan Nacional Integrado de Energía y Clima 2021–2030):**

- **CAPEX total:** 308,0 G€ (plan completo, todos los vectores, precios constantes 2014).
- **CAPEX adicional al tendencial:** 263,0 G€ (pp. 37–38, §4.3 pp. 476–477).
- **Desglose:** renovables c/H₂ 37 % · eficiencia 28 % · redes 17 % · electrificación 17 % · otras 1 %.
- **Financiación:** 82 % privado / 18 % público.
- **Parte eléctrica:** ~166,3 G€ (renovables 37 % + redes 17 %).

**Plan zonal 2050 (este documento):**

- **CAPEX:** 1.117,0 G€ (solo eléctrico, 2050, diseño zonal peninsular).
- **Ámbito:** península (Canarias y Baleares pendientes de redimensionar con ERA5 + demanda medida + H₂ local).
- **Horizonte:** 2050 (25 años, 2026–2050).
- **Precios:** actuales (2024), no constantes 2014.

**Diferencias de perímetro (no son comparables directamente):**

| Dimensión | PNIEC 2030 | Plan zonal 2050 |
|-----------|------------|-----------------|
| Vectores | Todos (electricidad, transporte, edificios, industria) | Solo eléctrico |
| Horizonte | 2030 | 2050 |
| Precios | Constantes 2014 | Actuales 2024 |
| Ámbito | Estado | Península |
| Diseño | Agregado nacional | Zonal distribuido (11 zonas) |

**Conclusión:** el PNIEC 2030 es un plan parcial (todos los vectores, 2030, precios 2014); el plan zonal 2050 es un plan completo del sistema eléctrico (solo eléctrico, 2050, precios actuales, diseño zonal). No se pueden sumar ni restar directamente.

---

## 5. Fuentes

1. **Balance Energético de España 1990–2024** — MITECO, ODS oficial (`balance_ods.ods`, hoja «2024»).
2. **Factura de importaciones fósiles** — Ministerio de Industria, Comercio y Empresa, *Informe Mensual de Comercio Exterior*, diciembre 2024 (aduanas). Petróleo: 46.251,6 M€ import, 24.489,3 M€ export. Gas: 9.770,2 M€ import, 1.241,6 M€ export.
3. **Mix de generación eléctrica REE 2024** — Red Eléctrica Española: nuclear 52,4 TWh · eólica 59,5 · solar FV 43,6 · ciclo combinado 29,1 · hidráulica 34,9.
4. **Plan zonal distribuido f40_s15g0** — `datos/cifras_canonicas.json` (v1.1), diseño zonal peninsular, CAPEX 1.117,0 G€.
5. **Finanzas 2050** — `datos/finanzas_2050.json`, motor `motores/finanzas_2050_v2.py`: CAPEX 1.117,0 G€, OPEX 26,45 G€/año, reposiciones 299,4 G€ hasta 2050, LCOE 230 €/MWh.
6. **Vertido 2050** — `docs/plan-alternativo-2050/plan-alternativo-2050.md`: 502 TWh vertidos / 1.023 TWh generados = 49,1 %.
7. **VOLL (Valor de la Energía No Servida)** — 22.879 €/MWh, BOE-A-2025-14438. EENS (Energy Not Supplied) del modelo `datos/reejecucion_completa_v3.json`.
8. **Conversión** — 1 ktep = 11,63 GWh (1 toe = 41,868 GJ).

---

## 6. Figuras

- **Sankey HOY (2024):** `figuras/sankey/sankey_hoy_2024.png` (4800×2700 px, 300 dpi).
- **Sankey 2050:** `figuras/sankey/sankey_2050.png` (4800×2700 px, 300 dpi).

Ambas figuras muestran el mismo perímetro (energía primaria → sectores + pérdidas) con la paleta Aurora v10.10.0 del repo. Las importaciones fósiles se destacan en rojo con su factura en G€; el vertido 2050 se destaca en ámbar con su porcentaje.

---

**Última actualización:** 8 de diciembre de 2026.