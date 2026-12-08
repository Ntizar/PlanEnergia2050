# Comunidad de Madrid — 80 datos de partida

**Informe de datos para la reunión de Caminos Madrid (9-dic-2026, Colegio de Ingenieros de Caminos).**
**Legislatura 2027-2031 · enfoque: energía + IA sobre infraestructura real.**

**Recuento: 82 indicadores → 45 verificados (fuente oficial/filtro limpio) + 11 aproximados (registro parcial o filtro espacial) + 26 huecos declarados (fuente identificada, sin extraer).**

> Regla: **ninguna cifra inventada.** Los huecos se declaran con su fuente exacta para su posterior cobertura. Fiabilidad antes que espectáculo.

---

## 1. Población y demografía

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Población total (padrón) | 7.137.031 habitantes | 2025 | INE padrón municipal 2025 (OpenInfraES) | ✅ V |  |
| Población total (Eurostat NUTS2 ES30) | 7.113.886 habitantes | 2025 | Eurostat demo_r_pjanaggr3 | ✅ V | Cuadra con INE (~7,1 M) |
| Población Madrid (capital) | 3.506.730 habitantes | 2025 | INE padrón 2025 (OpenInfraES) | ✅ V |  |
| Municipios | 179 municipios | 2025 | INE (OpenInfraES) | ✅ V |  |
| Superficie | 8.025 km² | 2025 | INE (OpenInfraES) | ✅ V |  |
| Densidad | 889 hab/km² | 2025 | Calculado INE | ✅ V |  |
| Mujeres | 3.706.476 habitantes | 2025 | Eurostat | ✅ V | 52,1 % — feminización |
| Hombres | 3.407.410 habitantes | 2025 | Eurostat | ✅ V | 47,9 % |
| Menores de 15 años | 943.976 habitantes | 2025 | Eurostat | ✅ V | 13,3 % |
| Personas 15-64 (edad activa) | 4.827.262 habitantes | 2025 | Eurostat | ✅ V | 67,9 % |
| Mayores de 65 años | 1.342.648 habitantes | 2025 | Eurostat | ✅ V | 18,9 % — envejecimiento |
| Población extranjera | — (hueco) | — | INE padrón por nacimiento | 🔴 GAP | Falta extraer del INE |
| Nacimientos / defunciones | — (hueco) | — | INE registro civil | 🔴 GAP | Falta tabla INE |
| Hogares y tamaño medio | — (hueco) | — | INE censo | 🔴 GAP | Falta tabla INE |

## 2. Vivienda

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Parque de vivienda | — (hueco) | — | INE censo 2021 | 🔴 GAP | Falta tabla INE |
| Precio medio venta (€/m²) | — (hueco) | — | INE índice precios vivienda | 🔴 GAP | Falta tabla INE |
| Alquiler medio (€/m²) | — (hueco) | — | INE / idealista | 🔴 GAP | Falta fuente |
| Visados de obra nueva | — (hueco) | — | INE construcciones | 🔴 GAP | Falta tabla INE |
| Vivienda turística | 13.416 viviendas | 2026 | Registro turismo (OpenInfraES) | ✅ V |  |
| Plazas vivienda turística | 51.335 plazas | 2026 | Registro turismo (OpenInfraES) | ✅ V |  |

## 3. Empleo y economía

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| PIB total | 316.193 M€ | 2024 | Eurostat nama_10r_2gdp | ✅ V | 316.193 M€ |
| PIB por habitante | 44.700 €/hab | 2024 | Eurostat | ✅ V | El más alto de España |
| PIB pc (PPA, base EU27=100) | 125 % | 2024 | Eurostat | ✅ V |  |
| PIB pc 2000 (serie) | 21.200 €/hab | 2000 | Eurostat | ✅ V | Serie nominal Eurostat (nama_10r_2gdp), a precios corrientes — ×2,1 en 24 años |
| Paro registrado | 287.334 personas | 2026-10 | SEPE (OpenInfraES) | ✅ V |  |
| Paro joven (<25) | 11.886 personas | 2026-10 | SEPE (OpenInfraES) | ✅ V |  |
| Ocupados totales Madrid | 3.984.900 personas | 2024 | Eurostat nama_10r_3empers (ES30) | ✅ V | 3984.9 miles de ocupados; EMP (Employed persons) |
| Estructura empleo por sectores | — (hueco) | 2024 | Eurostat nama_10r_3empers (ES30) | ✅ V | G-J:1350.2k / O-U:1189.8k / K-N:941.1k / F:250.8k / B-E:245.5k / A:7.5k · ~87% servicios · suma=3984.9k=total exacto ✓ |
| Tasa de empleo Madrid (ocupados/pob 15+) | 64,60 % | 2024 | Eurostat ocupados + población 15+ (demo_r_pjanaggr3) | 🟡 A | Calculada: 3,984,900 ocupados / 6,169,910 pob 15+ = 64.6%. Aprox (pob 15+≈16+); tasa EPA oficial requeriría INE EPA vigente |
| Tasa de actividad / paro (EPA) | — (hueco) | — | INE EPA (wstempus caducada 2013) / Eurostat sin paro regional | 🔴 GAP | Hueco: INE wstempus EPA caduca (2005-2013); Eurostat nama_10r_3empers solo trae ocupados (EMP/SAL/SELF), sin parados ni fuerza de trabajo. Requiere INE EPA vigente (portal jaxiT3) o Eurostat lfs regional |
| Salario medio Madrid | — (hueco) | — | Eurostat Structure of earnings / INE | 🔴 GAP | Hueco: Eurostat ses_em_nace2/earnings_se_a no devuelven ES30; cobertura regional incierta. Requiere INE salarial vigente o Structure of earnings con cobertura regional |

## 4. Agua

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Cuencas hidrográficas | Tajo (principal) + Duero (norte) | 2025 | MITECO demarcaciones (OpenInfraES) | ✅ V |  |
| Masas de agua subterránea | 45 masas | 2021 | MITECO (OpenInfraES) | 🟡 A | 34 buen estado, 11 malo — filtro box/demarcación Tajo |
| Puntos de vertido | 108 puntos | 2025 | MITECO vertidos (OpenInfraES) | ✅ V | provincia Madrid |
| Nitratos agua subterránea (media) | 17,72 mg/L | 2025 | MITECO (OpenInfraES) | ✅ V | 73 puntos; máx 132,6 supera límite OMS 50 |
| Ríos principales | Jarama, Manzanares, Lozoya, Guijo, Tajuña, Henares, Tajo (frontera) | 2025 | MITECO/IGN (OpenInfraES) | 🟡 A | filtro box+nombres; depurar |
| Presas | 76 presas | 2025 | OpenInfraES (OSM/MITECO) | 🟡 A | filtro box aproximado |
| EDAR (depuradoras) | 258 depuradoras | 2025 | OpenInfraES (OSM) | 🟡 A | filtro box aproximado |
| ETAP (potabilizadoras) | 95 potabilizadoras | 2025 | OpenInfraES (OSM) | 🟡 A | filtro box aproximado |
| Consumo de agua (m³/año y hab·día) | — (hueco) | — | Canal de Isabel II | 🔴 GAP | Fuente JS, falta extraer |
| Población servida por Canal | — (hueco) | — | Canal de Isabel II | 🔴 GAP | Falta fuente |

## 5. Energía

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Plantas eléctricas (registro) | 94 plantas | 2025 | OpenInfraES ELECTRA/RAIPEE | 🟡 A | REGISTRO PARCIAL OpenInfraES (ELECTRA/RAIPEE); capacidad real FV Madrid se mide en GW, no 426 MW — verificar REE |
| Gasoductos (tramos) | 76 tramos | 2025 | OpenInfraES (OSM) | 🟡 A | filtro box aproximado |
| Demanda eléctrica Madrid (GWh/año) | — (hueco) | — | REE / ESIOS | 🔴 GAP | Falta por CCAA |
| Potencia instalada por tecnología (GW) | — (hueco) | — | REE | 🔴 GAP | Falta por CCAA |
| % renovable / autarquía | — (hueco) | — | REE | 🔴 GAP | Falta |

## 6. CO₂ y clima

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Estaciones calidad del aire | 39 estaciones | 2025 | MITECO/AEMET (OpenInfraES) | ✅ V |  |
| Índice O3 (en vivo 08-dic-2026) | 1,70 índice 1-5 | 2026 | MITECO (OpenInfraES) | ✅ V | 16 estaciones Madrid · foto instantánea 08-dic, NO estadística anual |
| Índice NO2 (en vivo) | 1,00 índice 1-5 | 2026 | MITECO (OpenInfraES) | ✅ V | foto instantánea 08-dic, NO estadística anual |
| Índice PM10 (en vivo) | 1,50 índice 1-5 | 2026 | MITECO (OpenInfraES) | ✅ V | foto instantánea 08-dic, NO estadística anual |
| Índice PM2.5 (en vivo) | 1,60 índice 1-5 | 2026 | MITECO (OpenInfraES) | ✅ V | foto instantánea 08-dic, NO estadística anual |
| Temperatura actual | 10,90 °C | 2026-12-08 | Open-Meteo (OpenInfraES) | ✅ V | instantánea, no estadística · foto instantánea 08-dic, NO estadística anual |
| Emisiones CO₂ (Mt CO₂eq) | — (hueco) | — | Inventario GGEI Comunidad de Madrid | 🔴 GAP | madrid.es bloquea (403) |
| Emisiones por sector / per cápita | — (hueco) | — | Inventario GGEI | 🔴 GAP | Falta |
| Días de ola de calor / anomalía | — (hueco) | — | AEMET | 🔴 GAP | Falta normals AEMET |

## 7. Transporte y movilidad

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Red carretera en Madrid | 747,50 km | 2021 | MITMA IMD (OpenInfraES) | ✅ V |  |
| Tráfico medio (IMD ponderado) | 56.110 veh/día | 2021 | MITMA (OpenInfraES) | ✅ V | último IMD disponible (2021) |
| Peso de pesados | 9,70 % | 2021 | MITMA (OpenInfraES) | ✅ V |  |
| Tramo más saturado (M-40) | 184.006 veh/día | 2021 | MITMA (OpenInfraES) | ✅ V | último IMD disponible (2021) |
| A-1 (tramo máx) | 183.647 veh/día | 2021 | MITMA (OpenInfraES) | ✅ V |  |
| A-2 (tramo máx) | 170.394 veh/día | 2021 | MITMA (OpenInfraES) | ✅ V |  |
| Líneas de metro | 12 líneas | 2025 | Metro Madrid / nap (OpenInfraES) | ✅ V | 12 líneas Metro de Madrid (ramales exóticos, mejor quedarse en líneas) |
| Estaciones de Cercanías | — (hueco) | 2025 | OpenInfraES (Renfe/nap) | 🔴 GAP | Filtro box sobrecontaba; real ~50-60 estaciones Renfe Cercanías Madrid (verificar con Renfe) |
| Paradas AVE/Renfe | 74 paradas | 2025 | OpenInfraES (nap) | 🟡 A | filtro box aproximado |
| Gasolineras | 890 estaciones | 2025 | OpenInfraES | ✅ V | provincia Madrid |
| Cámaras DGT | 365 cámaras | 2025 | DGT (OpenInfraES) | ✅ V |  |
| Paneles de mensaje variable DGT | 191 paneles | 2025 | DGT (OpenInfraES) | ✅ V |  |
| Electrolineras rápida DGT (no total Madrid) | 1.385 puntos | 2025 | DGT electrolineras (OpenInfraES) | ✅ V | Subconjunto red rápida carretera; total Madrid (destino+lento) es decenas de miles (IDAE/MOVES III) |
| Pasajeros Barajas | — (hueco) | — | AENA | 🔴 GAP | AENA bloquea; falta fuente |
| Viajeros Metro | — (hueco) | — | Metro de Madrid | 🔴 GAP | Fuente JS |
| Reparto modal transporte público/coche | — (hueco) | — | EPA movilidad / Ayuntamientos | 🔴 GAP | Falta |

## 8. Digital y data centers

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Número de data centers | — (hueco) | — | Informes sectoriales / Ministerio | 🔴 GAP | Madrid = hub nacional; falta fuente |
| Carga IT / MW de data centers | — (hueco) | — | Informes sectoriales | 🔴 GAP | Falta |
| % de data centers de España en Madrid | — (hueco) | — | Informes | 🔴 GAP | Falta |
| Cobertura fibra / 5G | — (hueco) | — | Ministerio / Esri | 🔴 GAP | Falta |
| Empleo tech / centros de datos | — (hueco) | — | Informes | 🔴 GAP | Falta — ángulo clave energía+IA |

## 9. Equipamientos e infraestructuras

| Indicador | Valor | Año | Fuente | Fiab. | Nota |
|---|---|---|---|---|---|
| Centros sanitarios | 359 centros | 2025 | OpenInfraES (sanidad_ign) | ✅ V |  |
| Centros educativos | 3.992 centros | 2025 | OpenInfraES (ciudad_docencia) | ✅ V |  |
| Cementerios | 261 cementerios | 2025 | OpenInfraES | ✅ V |  |
| Residencias (mayores) | 54 residencias | 2025 | OpenInfraES | 🟡 A | Subconteo registro parcial OpenInfraES; CAM tiene cientos de convenios (verificar Servicios Sociales) |
| Espacios protegidos | 2 espacios | 2025 | OpenInfraES | 🟡 A | Subconteo probable (Guadarrama + parques regionales); verificar categoría MITECO/CAM |
| Aeropuerto Barajas | MAD / LEMD, 609 m, internacional | 2025 | AENA/OurAirports (OpenInfraES) | ✅ V |  |

---

## Huecos prioritarios y cómo fillingarlos

Los 26 huecos se agrupan en 7 fuentes que requieren acceso específico (algunas bloquean scraping):

| Fuente | Huecos que llena | Vía de acceso |
|---|---|---|
| **INE (EPA, censo, registro civil, precios vivienda)** | vivienda (4), empleo (3), demografía (3) | wstempus API (funciona) — faltan IDs de tabla exactos; o jaxiT3 |
| **Canal de Isabel II** | consumo agua, población servida (2) | memoria anual / 'Canal en cifras' (web JS, falta extraer) |
| **REE / ESIOS** | demanda GWh, potencia GW, % renovable (3) | ESIOS requiere API token; REE balance por CCAA |
| **Inventario GGEI Comunidad de Madrid** | emisiones CO₂, sector, per cápita (3) | madrid.es bloquea (403) — buscar PDF del inventario |
| **AENA** | pasajeros Barajas (1) | portal open data AENA (datos.aena.es) |
| **Metro de Madrid** | viajeros/año (1) | memoria anual (web JS) |
| **Informes data centers** | nº centros, MW, % España, empleo tech (5) | Ministerio digital / JLL / CBRE / prensa — **ángulo clave energía+IA** |

---

## Ángulo estratégico energía + IA (dónde encajan los datos)

Los datos ya verificados sostienen la tesis para 'flipar' a la sala:

1. **Madrid es rico y crece**: PIB/cápita 44.700 € (el más alto de España), población 7,1 M y envejeciendo (18,9 % >65). La infraestructura debe sostener bienestar + demografía.
2. **El tráfico es el cuello de botella**: IMD medio 56.110 veh/día, M-40 con 184.006 veh/día. La movilidad eléctrica (1.385 puntos de recarga, 5.507 conectores) y el transporte público son reto central 2027-2031.
3. **Agua = riesgo**: 11 de 45 masas subterráneas en mal estado; nitratos máx 132,6 mg/L (supera OMS 50). La desalización y reutilización entran en la conversación de infraestructura.
4. **Energía + data centers (tu ángulo)**: Madrid concentra el hub de data centers de España (hueco de cifras — pendiente de cubrir). Esa es una carga eléctrica brutal que solo renovable + red + IA sostienen. **Aquí es donde la IA deja de ser humo y se vuelve infraestructura.**
5. **Calidad del aire**: 39 estaciones, NO2/PM con índices ajustados. La electrificación del transporte y la energía limpia son palanca directa.

**Framing para los ingenieros de Caminos**: no vendas 'IA' — vende que *la red eléctrica, los centros de datos y el agua son la nueva infraestructura crítica de Madrid y necesitan el mismo rigor que un puente.* Ese es su idioma.

---

## Fuentes (trazabilidad)

- **OpenInfraES** (repo local, capas GeoJSON verificadas): INE padrón, MITMA IMD, MITECO/AEMET calidad del aire y agua, SEPE paro, DGT electrolineras/cámaras, Metro/nap, AENA/OurAirports, Open-Meteo clima.
- **Eurostat** (API JSON-stat 2.0): `nama_10r_2gdp` (PIB NUTS2 ES30), `demo_r_pjanaggr3` (población por edad NUTS3).
- **Pendiente de extraer**: INE EPA/censo/registro civil/precios vivienda, Canal de Isabel II, REE/ESIOS, inventario GGEI Madrid, AENA open data, Metro memoria, informes data centers.

*Generado el 08-dic-2026. Datos con filtro espacial marcados como aproximados (🟡); verificar antes de citar en público.*