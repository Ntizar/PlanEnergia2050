# Plan de KPIs compuestos — Comunidad de Madrid 2027-2031
**Qué queremos mejorar y cómo se mide · Cada KPI = combinación de varias variables**

*No son datos sueltos: son indicadores derivados (ratios, intensidades, por habitante, por €) que combinan 2+ variables base con fuente conocida. Así se mide rendimiento, no solo magnitud.*

## A. Economía y empleo
| KPI | Fórmula (combinación) | Línea base | Objetivo | Fuente |
|---|---|---|---|---|
| Productividad del trabajo | PIB (M€) / Ocupados | **79.348 €/ocupado** | > 85.000 €/ocupado | Eurostat PIB + nama_10r_3empers |
| Densidad económica | PIB (M€) / Superficie (km²) | **39.4 M€/km²** | Mantener liderazgo | Eurostat PIB + INE superficie |
| Tasa de empleo | Ocupados / Población 15+ | **64.6 %** | > 66 % | Eurostat ocupados + población (oficial EPA: hueco) |

## B. Energía y digital
| KPI | Fórmula (combinación) | Línea base | Objetivo | Fuente |
|---|---|---|---|---|
| Intensidad energética | Demanda eléctrica (GWh) / PIB (M€) | [fórmula lista] [hueco GWh] / 316.193 | Reducir por € de PIB | REE/ESIOS (demanda) + Eurostat (PIB) |
| CO₂ evitado por renovable | Renovable Madrid (GWh) × ~250 tCO₂/GWh (= 0,25 kgCO₂/kWh) | [fórmula lista] [hueco GWh] × ~250 | Maximizar | REE/ESIOS (renovable) + factor oficial MITECO/REE |
| Densidad de carga IA | Data centers Madrid (MW) / Población | [fórmula lista] [hueco MW] / 7,14 M | Corredor renovable soportable | JLL/CBRE (DC) + INE (pob) |
| Energía de DC por € invertido | Carga DC (GW) × 8.760 h × util. / Inversión (M€) | [fórmula lista] [hueco] | Eficiencia energética por € | JLL/Ministerio (DC + inversión) |

## C. Agua
| KPI | Fórmula (combinación) | Línea base | Objetivo | Fuente |
|---|---|---|---|---|
| Productividad del agua | PIB (€) / Consumo agua (m³) | [fórmula lista] 316.193 M€ / [hueco m³] | Maximizar €/m³ | Eurostat PIB + Canal de Isabel II (consumo) |
| Agua por habitante | Consumo (m³/año) / Población / 365 | [fórmula lista] [hueco] / 7,14 M | Reducir | Canal de Isabel II + INE |
| Cumplimiento nitratos | % masas subterráneas < 50 mg/L | [fórmula lista] media 17,7 OK · máx 132,6 >50 | 100 % masas < 50 mg/L | OpenInfraES/MITECO (45 masas) |

## D. Movilidad y aire
| KPI | Fórmula (combinación) | Línea base | Objetivo | Fuente |
|---|---|---|---|---|
| Shift modal | Viajeros transporte público / Total viajeros | [fórmula lista] [hueco] | > 30 % | MITMA + Metro/Cercanías (viajeros) |
| CO₂ evitado por VE | Km VE × (gCO₂ gasolina − gCO₂ VE) / 1000 | [fórmula lista] [hueco km] × ~70 g/km | Maximizar | IDAE (km VE) + MITECO (factores gCO₂/km) |
| Densidad de recarga VE | Puntos recarga rápida / Población × 100k | **19.4 pts/100k hab** | Ampliar red destino+lento | DGT (recarga) + INE (pob) |
| Cobertura de control aire | Estaciones calidad aire / Superficie | **4.86 est/1.000 km²** | Mejorar cobertura | AEMET/MITECO (39 est) + INE (sup) |

## E. Infraestructuras
| KPI | Fórmula (combinación) | Línea base | Objetivo | Fuente |
|---|---|---|---|---|
| Centros educativos / mil hab | Centros educativos / Población × 1000 | **0.56 centros/mil hab** | Mantener | INE/OpenInfraES (3.992) + INE (pob) |
| Gasolineras / 10k hab (transición) | Gasolineras / Población × 10k | **1.25 est/10k hab** | Transición a recarga VE | OpenInfraES (890) + INE (pob) |

## Los ejemplos que pediste, como combinaciones
- **CO₂ evitado** = Renovable Madrid (GWh) × ~250 tCO₂/GWh (= 0,25 kgCO₂/kWh; factor oficial MITECO/REE)  ·  y  Km VE × ~70 gCO₂/km (diferencia gasolina−VE)
- **Km recorridos** = Tráfico (veh/día) × distancia media (km)  ·  y  Shift modal = viajeros público / total viajeros
- **Energía por €** = Demanda (GWh) / PIB (M€)  ·  y  Energía DC (GW×8.760×util.) / Inversión (M€)

## Cómo cerrar los 8 huecos (fórmula lista, falta la fuente)
| KPI | Variable que falta | Dónde se consigue |
|---|---|---|
| Intensidad energética | Demanda eléctrica Madrid (GWh) | REE/ESIOS (API token) |
| CO₂ evitado por renovable | Renovable Madrid (GWh) | REE/ESIOS + factor MITECO |
| Densidad de carga IA | Data centers Madrid (MW) | JLL/CBRE/Ministerio |
| Energía de DC por € invertido | Carga DC + inversión (M€) | JLL/Ministerio |
| Productividad del agua | Consumo agua Madrid (m³) | Canal de Isabel II |
| Agua por habitante | Consumo agua (m³/año) | Canal de Isabel II |
| Shift modal | Viajeros público/total | MITMA + Metro/Cercanías |
| CO₂ evitado por VE | Km VE Madrid | IDAE + empadronamiento VE |

**Recuento:** 16 KPIs compuestos = 6 con línea base calculada + 2 aproximados + 8 con fórmula lista (falta fuente). Todos combinan 2+ variables.

*Nota A4 generada el 08-dic-2026 actualizado el 08-dic-2026. Cada KPI es una combinación de variables base con fuente trazable. Los 8 huecos tienen fórmula y vía de cierre exacta.*