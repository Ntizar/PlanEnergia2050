# PNIEC 2030 frente al sistema modelado: comparativa de objetivos, fiabilidad y coste

**Ámbito:** España peninsular + insular · **Horizontes:** PNIEC 2030 · Plan modelado 2035/2050
**Muestra climática de simulación:** ERA5 2021-2025 (5 años) · **Listón de fiabilidad vigente:** LOLE ≤ 1,5 h/año (BOE-A-2025-14438, 7-jul-2025; VOLL 22.879 €/MWh)
**Fecha:** diciembre de 2026

---

## 0. Resumen ejecutivo (la tesis en cinco líneas)

1. **El PNIEC declara 0 h con su método y su muestra; con nuestro motor y ERA5 2021-2025 no se reproduce.** REE (Anexo D) declara LOLE 0 h y EENS 0 sobre 35 años climáticos 1982-2016 y 290-294 TWh. Reejecutado su mix con nuestro motor sobre ERA5 2021-2025 y 302 TWh (final 273.805 + pérdidas 28.069 GWh, tabla A.20 p.514), da **93-183 h**. Las causas verificadas están en la sección 2.
2. **El déficit es de firmeza del PNIEC, no un artefacto nuestro: es POTENCIA-limitado, no energía-limitado, y robusto a demanda, hidrología y almacén.** Falla con la propia demanda de REE (290-294 TWh → 132-149 h); darle su hidrología de tabla fija lo **empeora** (223 h); darle un almacén absurdo (1.600 GWh) apenas lo mejora (172 h); solo desaparece al **doblar la firmeza de gas** (53,2 GW → 0 h). Sus 26,6 GW de ciclo combinado + 3,2 GW nuclear no bastan para las calmanzas del clima 2021-2025.
3. **La diferencia no es «quién falla», es CON QUÉ se compra la firmeza.** El PNIEC la compra con gas (26,6 GW CICL, 27-36 TWh/año de térmica) y poco almacén. El sistema modelado la compra con sobrecapacidad renovable + almacenamiento masivo, pagando ~49 % de vertido — y alcanza **0 h con la misma muestra dura**, a 302 y a 480 TWh.
4. **El modelo no está amañado: reproduce el vertido que el propio PNIEC declara.** Vertido simulado 19-39 TWh/año (27,2 TWh en 2023) frente a los **21,7 TWh (7,3 %)** que declara REE (p.630). La diferencia es explicable (perímetro y muestra).
5. **El sistema modelado cuesta más, no menos, y sirve más demanda.** 1.117,0 G€ (sistema eléctrico, 2026-2050) frente a ~166,3 G€ de la parte eléctrica del PNIEC (2021-2030, precios 2014): **3,6× el plan entero**. Sirve un 34-59 % más de demanda sin gas ni nuclear en operación; el PNIEC colapsa a 480 TWh (2.260-2.627 h).

---

## 1. Objetivos del PNIEC 2030 (cifras con fuente y página)

Todas las cifras de esta sección son **del PNIEC** (PNIEC 2023-2030, RD 986/2024; MITECO 24-sep-2024, NIPO 665-20-021-X) y van etiquetadas con su tabla y página. No se mezclan con las del sistema modelado.

### 1.1 Potencia objetivo 2030 (Tabla 2.5, p.75)

| Tecnología | Potencia 2030 | Nota |
|---|---:|---|
| Fotovoltaica | 76.277 MW | |
| Eólica (terrestre y marina) | 62.054 MW | |
| Termosolar | 4.804 MW | |
| Nuclear | 3.181 MW | cese de 4 de 7 reactores antes de 2030 (p.76) |
| Hidráulica | 14.511 MW | |
| Ciclo combinado | 26.612 MW | |
| Cogeneración (gas y otros) | 13.475 MW (gas) | |
| Almacenamiento | 18.913 MW → 22,5 GW | 12,5 GW diarios/semanales + 10 GW estacionales (p.76); **composición y GWh no publicados** (p.79) |
| Electrolizadores | ~12.000 MW | p.24 |

### 1.2 Demanda 2030 (Tabla A.20, p.514)

| Concepto | GWh |
|---|---:|
| Demanda final | 273.805 |
| Pérdidas | 28.069 |
| **Final + pérdidas (perímetro de fiabilidad)** | **301.874** |
| Sector transformación / electrolisis | 55.823 |
| **Demanda en barras de central** | **357.697** |

> El perímetro de fiabilidad (LOLE) se evalúa sobre **301.874 GWh** (final + pérdidas), sin el sector de transformación. La cifra de 357.697 GWh (barras de central) incluye electrolizadores e hidrógeno y **no** es comparable con la demanda servida del sistema modelado.

### 1.3 Generación 2030 (Tabla A.19, p.513)

| Tecnología | Generación 2030 (TWh) |
|---|---:|
| Eólica | 130,1 |
| Fotovoltaica | 138,3 |
| Termosolar | 11,9 |
| Hidráulica | 28,8 |
| Ciclo combinado | 20,2 |
| Cogeneración gas | 13,5 |

### 1.4 Fiabilidad declarada (REE, Anexo D, pp.634-638)

- **LOLE 0 h, EENS 0** sobre **35 años climáticos (1982-2016)**, con listón de **0,94 h**.
- Demanda supuesta del análisis REE: **290-294 TWh** (Tabla D.8).
- Excedentes (vertido): **21,7 TWh = 7,3 %** de la renovable despachable (p.630).
- Interconexión España-Francia: **5 GW en 2030, 8 GW en 2035** (pp.60-61).

### 1.5 Inversión 2021-2030 (pp.37-38 y §4.3, pp.476-477)

- **Inversión total acumulada: 308.000 M€** (2021-2030), **precios constantes de 2014** (nota 9, p.478).
- **Solo 263.000 M€ son adicionales** respecto a un escenario tendencial (nota 6, p.476); el resto se habría hecho igual.
- Desglose por medida (Figura 4.2, p.477): renovables incl. hidrógeno **37 %** (113.960 M€) · ahorro y eficiencia **28 %** (86.240) · redes **17 %** (52.360) · electrificación **17 %** (52.360) · otras **1 %** (3.080).
- Origen: **82 % privado / 18 % público**; la inversión pública europea es el 13 % del total.
- Fuentes de estimación: IDAE (eficiencia), TIMES-Sinergia (renovables + electrificación), REE (redes), OECC (otras).

> **Los 308.000 M€ son el plan entero, todos los vectores** (eficiencia en edificios e industria, electrificación del transporte, redes de todos los vectores, renovables + hidrógeno). **No son solo sistema eléctrico** y no son comparables fila a fila con el CAPEX eléctrico del sistema modelado.

---

## 2. Fiabilidad: qué declara cada uno y qué pasa al recomprobarlo

### 2.1 Lo que declara el PNIEC

REE (Anexo D) certifica **LOLE 0 h y EENS 0** para el mix resultante del modelo TIMES-Sinergia, sobre **35 años climáticos 1982-2016** y una demanda de **290-294 TWh**, con listón de 0,94 h. Ese 0 h es real **bajo esas hipótesis** y no debe presentarse como un error.

### 2.2 La recomprobación con nuestra muestra y nuestra demanda

Se tomó el mix PNIEC (Tabla 2.5) y se simuló con el motor del sistema modelado sobre **ERA5 2021-2025** — la misma muestra de 5 años del plan publicado, que incluye la sequía de 2022 (hidrología 17.841 GWh, la más baja de la serie) y calmanzas extremas — con dos demandas y dos brackets de almacenamiento:

| Escenario | Demanda (TWh) | LOLE por año 2021-2025 (h) | Peor año | ¿Cumple 1,5 h? |
|---|---:|---|---:|:--:|
| PNIEC central (almacén 50+75 GWh) | 302 | 93 · 169 · 114 · 183 · 116 | **183 h** | **No** |
| PNIEC almacén bajo (25+40 GWh) | 302 | 97 · 171 · 117 · 185 · 121 | **185 h** | **No** |
| PNIEC central a demanda 2050 | 480 | 2.314 · 2.594 · 2.400 · 2.260 · 2.627 | **2.627 h** | **No** |
| Sistema modelado 2050 | 480 | 0 · 0 · 0 · 0 · 0 | **0 h** | **Sí** |
| Sistema modelado 2050 | 302 | 0 · 0 · 0 · 0 · 0 | **0 h** | **Sí** |

**Lectura honesta:** el mix PNIEC **no reproduce 0 h** con la muestra 2021-2025 y 302 TWh. La sensibilidad de la sección 2.4 identifica la causa: es de **firmeza**, robusta a las hipótesis de hidrología y almacén. Tres diferencias declaradas, por orden de peso:

1. **Firmeza (causa determinante):** los 26,6 GW de ciclo combinado + 3,2 GW nuclear no bastan para los picos en calma del clima 2021-2025. Doblada la firmeza de gas (53,2 GW) el LOLE cae a 0 h. Darle hidrología de tabla fija lo empeora (223 h) y un almacén generoso apenas lo mejora (172 h): es **potencia-limitado, no energía-limitado**.
2. **Muestra climática:** REE usa 1982-2016 (35 años, sin la sequía de 2022 ni las calmanzas de 2021/2025); nosotros 2021-2025 (los más adversos de la serie). REE alcanza 0 h con una muestra más benigna; bajo el clima reciente más duro, el margen de firmeza del PNIEC es más corto.
3. **Demanda:** REE supuso 290-294 TWh; nosotros 302 TWh (final + pérdidas, tabla A.20) — algo más alta, así que nuestra recomprobación es más exigente que la suya propia.

**Lo que sí coincide:** el vertido. La simulación PNIEC da 19-39 TWh/año de excedentes (2023: 27,2 TWh), del mismo orden que los **21,7 TWh (7,3 %)** que declara REE (p.630). En excedentes, PNIEC y recomprobación son coherentes.

### 2.3 El trade-off real (el centro del informe)

| | PNIEC 2030 | Sistema modelado 2050 |
|---|---|---|
| Firmeza la compra con… | **Gas** (26,6 GW CICL + 3,2 GW nuclear; 27-36 TWh/año térmica) | **Sobrecapacidad + almacén** (vertido ~49 %) |
| Nuclear en operación | 3,2 GW | 0 |
| Fósil en operación | 26,6 GW CICL + cogeneración | 0 |
| Almacén | 12,5 GW/50 GWh baterías + 7,4 GW/75 GWh bombeo + CSP (mapeo declarado) | 225 GW/900 GWh baterías + 250 GW/3.750 GWh bombeo + H2 40 GW/400 GWh/40 GW |
| Demanda servida | 302 TWh (2030) | 480 TWh (2050) |
| Vertido | 19-39 TWh/año (~7 %, coincide con REE) | 444-525 TWh/año (~49 %) |
| LOLE (nacional, 2021-2025) | 93-185 h | 0 h |

**Ninguno es gratis.** El PNIEC compra firmeza con gas: CAPEX bajo, pero combustible, emisiones y una fiabilidad que depende de que el gas esté disponible y que la muestra climática no traiga calmas peores que las de 1982-2016. El sistema modelado compra firmeza con sobrecapacidad y almacén: 0 h sin fósil, pero pagando un ~49 % de vertido y un CAPEX mucho mayor.

### 2.4 Sensibilidad: ¿el déficit es nuestro o suyo?

El déficit del PNIEC podría ser un artefacto de cómo hemos montado su sistema. Cuatro sensitivas lo descartan (mix PNIEC, ERA5 2021-2025):

| Corrida | LOLE peor año | ¿Cumple 1,5 h? |
|---|---:|:--:|
| **Demanda REE 290-294 TWh** (su hipótesis, tabla D.8) | **132-149 h** | No |
| Demanda A.20 302 TWh (referencia) | 183 h | No |
| Hidrología de tabla FIJA 28.764 GWh/año (tabla A.19) | 223 h | No |
| Almacén MUY generoso (1.600 GWh, con H2) | 172 h | No |
| Firmeza DOBLADA (53,2 GW gas) | 0 h | **Sí** |

- **Falla con su propia demanda** (290-294 TWh → 132-149 h): el déficit no lo causan los 302 TWh que usamos. Falla también con la hipótesis de REE.
- **Darle su hidrología de tabla lo empeora** (223 h): el déficit no lo causa la hidrología seca. En 2024 (hidrología sobre la media) el déficit es mayor — lo causan las calmanzas (dunkelness), no la sequía.
- **Un almacén absurdo apenas lo mejora** (172 h): el déficit no lo causa la falta de energía almacenada. Es **potencia-limitado, no energía-limitado**.
- **Solo desaparece doblando el gas** (53,2 GW → 0 h): la restricción es la firmeza. Los 26,6 GW CICL + 3,2 GW nuclear del PNIEC no bastan para los picos en calma del clima 2021-2025.

**Conclusión:** el déficit es propiedad del mix del PNIEC (firmeza), **robusto a la demanda (290-302 TWh), a la hidrología y al almacén**. No es un artefacto nuestro. REE alcanza 0 h con una muestra más benigna (1982-2016); con el clima reciente más duro, el margen de firmeza del PNIEC es más corto. Esta es la causa verificada que referencia la sección 0.

---

## 3. Desglose zonal (la aportación diferencial)

El PNIEC **no publica LOLE zonal** (REE, Anexo D, solo nacional). La aportación diferencial de este trabajo es el reparto en 11 zonas, que destapa dónde se concentran los déficits:

### 3.1 PNIEC mix a demanda 2030 (302 TWh), zonal

| Zona | LOLE peor año (h) | EENS peor año (GWh) |
|---|---:|---:|
| Madrid–Mancha | 67 | 39,7 |
| Cataluña | 67 | 32,9 |
| Levante–Balears | 67 | 35,6 |
| Sur (Atlántico) | 67 | 18,8 |
| Sureste (Med) | 67 | 18,0 |
| Nordeste atlántico | 66 | 13,5 |
| País Vasco–Navarra | 67 | 11,9 |
| Castilla y León | 67 | 6,1 |
| Aragón | 62 | 5,8 |
| Canarias | 60 | 3,5 |
| Extremadura | 67 | 2,2 |

- **Congestión:** 0 h en todas las zonas (los corredores de 16 GW son suficientes; el déficit es de firmeza, no de red).
- **Autonomía:** 1,3 h por zona (almacén PNIEC fino).
- El déficit se reparte de forma homogénea: no hay una zona única rota, sino **firmeza insuficiente en todo el sistema** durante calmanzas.

### 3.2 PNIEC mix a demanda 2050 (480 TWh), zonal

| Zona | LOLE peor año (h) | EENS peor año (GWh) |
|---|---:|---:|
| Sureste (Med) | 2.636 | 2.357 |
| Levante–Balears | 2.637 | 4.515 |
| Sur (Atlántico) | 2.613 | 2.312 |
| Madrid–Mancha | 2.605 | 4.380 |
| Cataluña | 2.624 | 4.123 |
| País Vasco–Navarra | 2.592 | 1.470 |
| Canarias | 2.570 | 792 |
| Extremadura | 2.378 | 357 |
| Castilla y León | 2.346 | 702 |
| Aragón | 2.334 | 645 |
| Nordeste atlántico | 2.434 | 1.620 |

A 480 TWh el mix PNIEC **colapsa en todas las zonas** (2.334-2.637 h, el 27-30 % del año). No hay zona que aguante: la electrificación total exige ~2,5× la firmeza que el PNIEC mantiene.

### 3.3 Islas

- **Canarias con mix PNIEC** (share poblacional, 10,2 TWh): 60 h de LOLE, EENS 3,5 GWh. El PNIEC no publica sizing insular ni térmica insular desglosada; la térmica insular (~1,8 GW TNP, Tabla 2.5) **no está representada** en el modelo zonal, por lo que las islas del PNIEC podrían quedar peor de lo simulado (declarado).
- **Canarias con el sistema modelado** (sizing por recurso, 16,9 TWh): 272 h. **Baleares:** 1.719 h. Distinta base de demanda (10,2 vs 16,9 TWh), no directamente comparables.

---

## 4. Coste: la tabla corregida (todo en G€, coma decimal española)

### 4.1 La respuesta a «¿cómo puede ser que yo invierta menos dinero que ellos?»

**No invierte menos: invierte más.** La tabla anterior mezclaba unidades (M€ y G€) y perímetros (todo el plan vs solo eléctrico) y era ilegible. En unidades homogéneas:

| Concepto | Perímetro | Horizonte | Precios | Importe |
|---|---|---|---|---:|
| PNIEC — inversión total | **Plan entero, todos los vectores** | 2021-2030 | constantes 2014 | **308,0 G€** |
| PNIEC — solo adicional vs tendencial | Plan entero | 2021-2030 | constantes 2014 | 263,0 G€ |
| PNIEC — **parte eléctrica** (renovables incl. H2 + redes) | Generación + almacén* + redes | 2021-2030 | constantes 2014 | **166,3 G€** |
| **Sistema modelado — CAPEX eléctrico** | Renovables + almacén + redes + desalación + H2 | 2026-2050 | actuales | **1.117,0 G€** |

\* El PNIEC no desglosa el almacén por separado; si está dentro de la categoría «renovables», queda incluido en los 113,96 G€; si no, la parte eléctrica está subestimada (declarado).

**1.117,0 G€ = 1.117.000 M€**, es decir **3,6 veces el plan entero del PNIEC** y **6,7 veces su parte eléctrica**. El sistema modelado **cuesta más, no menos.**

### 4.2 Por qué el CAPEX eléctrico del sistema modelado es mayor (sin buscar el ángulo bueno)

1. **Horizonte:** 25 años de despliegue (2026-2050) frente a 10 años (2021-2030). Más activos, más red, más almacén.
2. **Demanda:** sirve 480 TWh (2050) frente a 302 TWh (2030) → **+59 %** (o +34 % frente a las 357,7 TWh en barras de central, perímetro más generoso para el PNIEC).
3. **Cero fósil en operación:** la firmeza sale de sobrecapacidad + almacenamiento, y **el almacenamiento es el componente más caro** (bombeo marino 2.500 €/kW, baterías 153 €/kWh, H2). El PNIEC mantiene 26,6 GW de gas + 3,2 GW nuclear: CAPEX barato, pero combustible y emisiones.
4. **Base de precios:** el PNIEC está a **precios constantes de 2014** (nota 9, p.478); el sistema modelado a precios actuales. La diferencia nominal se amplía.
5. **Perímetro:** el sistema modelado incluye refuerzos de red (24 G€) y desalación (10 GW/14 TWh); la parte eléctrica del PNIEC cuenta lo que TIMES requiere.

### 4.3 Coste por unidad (declarado, no normalizable sin asteriscos)

- Parte eléctrica PNIEC: 166,3 G€ / 302 TWh = **0,55 G€ por TWh servido** (2030, precios 2014).
- Sistema modelado: 1.117,0 G€ / 480 TWh = **2,33 G€ por TWh servido** (2050, precios actuales).
- La relación (~4×) se explica por el almacenamiento intensivo y la base de precios; **no es una comparación de eficiencia**, sino de perímetro y horizonte distintos. Normalizar a un año común no es posible sin inventar precios y volúmenes: se declara y se deja.

---

## 5. Interconexión: la prioridad es Francia

El PNIEC ya prevé **5 GW de interconexión con Francia en 2030 y 8 GW en 2035** (pp.60-61). Es más que el Golfo de Bizkaia (2 GW, ~3.100 M€, puesta en servicio 2028, conectado al 70 % en octubre de 2026, que une España con Francia) y mucho más que las propuestas España–Italia aún no aprobadas (APOLLO-LINK 2 GW e IberiaLink 1,2 GW, ambas 2032). La simulación usa import 5 GW / export 4 GW (NTC Francia 5 GW, Anexo D p.630), mismo perímetro que la corrida canónica. **La prioridad de conexión es Francia, no Italia** — y el propio PNIEC prevé superarla holgadamente en 2030.

---

## 6. Almacenamiento: qué hay y qué pide el PNIEC

- **Real hoy (REE ISE 2024):** 3.356 MW de almacenamiento, de los cuales **3.331 MW son bombeo**. El almacenamiento eléctrico no bombeado es marginal.
- **PRTR BORALMAC:** 11 proyectos, 265 M€, ~50 GWh (bombeo nuevo).
- **PNIEC pide:** 22,5 GW (12,5 GW diarios/semanales + 10 GW estacionales), **sin composición ni GWh** (p.79). El mapeo usado (baterías 12,5 GW/50 GWh + bombeo 7,4 GW/75 GWh + CSP 4,8 GW/28,8 GWh) es un supuesto declarado; el bracket bajo (25+40 GWh) apenas cambia el LOLE (183 vs 185 h).

---

## 7. Cautelas de método (declaradas explícitamente)

1. **Muestras climáticas distintas:** REE 1982-2016 (35 años) vs sistema modelado 2021-2025 (5 años). No es lo mismo y explica parte de la diferencia de LOLE. El 0 h de REE **no se presenta como error**: bajo su muestra y su demanda es real; recomprobado con la muestra más adversa reciente, el mix PNIEC no llega a 0 h.
2. **El PNIEC no publica LOLE zonal:** la aportación diferencial de este trabajo es el reparto en 11 zonas (lo que destapó el problema insular).
3. **Perímetro de demanda:** 357,7 TWh (barras de central, incluye transformación/electrólisis) vs 480 TWh (sistema modelado) no son comparables sin declarar la diferencia de electrificación. El perímetro de fiabilidad se evalúa sobre 301.874 GWh (final + pérdidas).
4. **Almacén PNIEC no publicado:** composición y GWh son supuestos con bracket; el resultado es robusto ante el bracket (déficit potencia-limitado, no energía-limitado).
5. **Regresión del motor:** la réplica del motor reproduce exactamente los números publicados (A_sin_nuclear 430 TWh → LOLE [272, 464, 357, 568, 443] h). El método está verificado.

---

## 8. Conclusión

El PNIEC 2030 y el sistema modelado persiguen el mismo fin —fiabilidad— por caminos opuestos. El PNIEC lo logra (bajo sus hipótesis) **manteniendo gas y nuclear y comprando firmeza con combustible**; el sistema modelado lo logra **sin fósil, comprando firmeza con sobrecapacidad y almacén, y pagando vertido y CAPEX**.

Recomprobada la fiabilidad del PNIEC con la muestra climática más adversa reciente (2021-2025) y su propia demanda, **no alcanza 0 h** (93-183 h nacional; 60-67 h por zona). No es porque el plan sea inviable, sino por su margen de firmeza bajo el clima reciente más duro: la sensibilidad (sección 2.4) muestra que el déficit es **robusto a la hidrología y al almacén, y solo se resuelve doblando la firmeza de gas** — es potencia-limitado, no un artefacto de nuestra montaje. REE alcanza 0 h con una muestra más benigna (1982-2016). A demanda de electrificación total (480 TWh), el mix PNIEC colapsa y el sistema modelado aguanta.

El sistema modelado **cuesta más** (1.117,0 G€ frente a ~166,3 G€ de la parte eléctrica del PNIEC) y **sirve más demanda** (480 frente a 302 TWh). Esa es la comparación honesta: no «quién invierte menos», sino **qué se compra con ese dinero** — firmeza con gas y emisiones, o firmeza con renovables, almacén y vertido.

---

## Fuentes

- PNIEC 2023-2030 (RD 986/2024; MITECO 24-sep-2024, NIPO 665-20-021-X): Tabla 2.5 p.75 · Tabla A.19 p.513 · Tabla A.20 p.514 · pp.37-38 · §4.3 pp.476-477 · Anexo D pp.630-638 · pp.60-61 · p.24 · p.76 · p.79.
- BOE-A-2025-14438 (7-jul-2025): listón LOLE 1,5 h/año, VOLL 22.879 €/MWh.
- REE ISE 2024: almacenamiento instalado 3.356 MW (3.331 MW bombeo).
- PRTR BORALMAC: 11 proyectos, 265 M€, ~50 GWh.
- Motor de simulación: `motores/sim_pniec.py` (nacional) y `motores/sim_pniec_zonal.py` (zonal), réplica de `sim_v3`/`sim_v4`/`sim_param` con regresión verificada.
- Cifras canónicas: `datos/cifras_canonicas.json` (bloques `pniec_2030` y `pniec_sim_2026`, con `ambito` y fuente).