# PlanEnergia2050 — el sistema eléctrico español, 100 % renovable

![Mapa del sistema: bloques eólicos y solares nuevos, bombeo, hubs de hidrógeno y red](figuras/2035/fig18_mapa_sistema.png)

Plan de ingeniería para un **sistema eléctrico español 100 % renovable sin nuclear nueva** (la flota existente cierra su vida hacia 2032): mix renovable con almacenamiento estacional, electrificación de transporte, calor e industria, y **balance hora a hora sobre cinco años reales de clima (ERA5, 2021–2025)**. Incluye el plan 2035 y el diseño zonal 2050 (península en 10 zonas más islas), sus costes, sus plazos y la auditoría automática que verifica cada cifra.

## Cifras clave

| Cifra | Valor | Notas |
|---|---|---|
| **Demanda de diseño (2050)** | 480 TWh/año | Demanda modelada nacional (electrificación de transporte, calor e industria) |
| **CAPEX · diseño distribuido** | 1.117 G€ | Península · diseño zonal f40·s15·g0 |
| **CAPEX · candidata agregada A** | 783 G€ | Nacional · no zonal |
| **OPEX** | 26,45 G€/año | Península · O&M + variable |
| **Coste de propiedad 2026–2060** | 1.950,3 G€ | CAPEX 1.117 + reposiciones 245,3 + OPEX 588 (valor presente 6 %) |
| **LCOE · diseño distribuido** | 230 €/MWh | Península · CRF 6 % por tecnología |
| **LCOE · agregada A** | 162 €/MWh | Nacional · 0 h pero no zonal |
| **LCOE · nuclear 25 GW** | 98 €/MWh | LOLE 21 h a 480 TWh — no cumple el estándar de 1,5 h |
| **LOLE · península** | 0 h/año | 10/10 zonas peninsulares · ERA5 2021–2025 |
| **LOLE · nuclear 25 GW a 480 TWh** | 21 h/año | Falla el estándar (objetivo 1,5 h/año) |
| **LOLE · IEA 7 GW/año** | 1.398 h/año | Fracasa estrepitosamente |
| **Factura doméstica** | 16,05 c€/kWh · 48,2 €/mes | 3.600 kWh/año · energía 11,24 + red 2,02 + impuestos 2,79 |
| **Factura empresarial** | 8.025 €/año | 50 MWh/año · 668,8 €/mes |
| **Valor de la fiabilidad perdida (VOLL)** | 22.879 €/MWh | BOE-A-2025-14438 · [MEDIDO — norma] |
| **Factura 2035 · hoy → plan** | 25,09 → 16,41 c€/kWh | Reducción del 34,6 % |

Toda cifra de esta tabla sale de [`datos/cifras_canonicas.json`](datos/cifras_canonicas.json), la fuente única de números del proyecto; la tabla se regenera con [`motores/tabla_cifras_readme.py`](motores/tabla_cifras_readme.py). Ninguna cifra se teclea a mano.

## Lo que hace distinto este trabajo

1. **La hidro no es firme entre años.** Repartirla plana (lo que hace la mayoría de los estudios) subestima la firmeza invernal en torno a un 60 %: el invierno concentra entre el 35 y el 54 % de la generación hidráulica anual y la aportación varía según el año — sequía de 2022 (17,8 TWh) frente a año húmedo de 2024 (34,9 TWh). El motor de simulación usa hidro estacional medida por año (REE) más aportación variable, y un test de regresión demuestra que en modo plano reproduce exactamente la hidro plana.
2. **El déficit de las islas era de emplazamiento, no de recurso.** Canarias genera el 139 % de su demanda anual y vierte 5.864 GWh al año: el hueco no es de energía sino de *timing* (calmas de hasta 53 h). Por eso es cerrable con ~21 G€ de almacén adicional. Baleares, en cambio, tiene un problema de potencia (761 h limitadas por año).
3. **Con transmisión limitada, situar parques cerca de la demanda gana a situarlos en el mejor recurso.** El diseño zonal —almacén distribuido por zonas y corredores de 4 GW— es el único que lleva las 10 zonas peninsulares a 0 h; el diseño agregado en los mejores recursos, no. En las islas aisladas, sin corredor que evacue excedente, ocurre lo contrario y el posicionamiento por recurso es el correcto.
4. **El coste por MWh no gana a la nuclear — y se dice sin maquillar.** El LCOE del diseño distribuido (230 €/MWh) es más de doble que el de 25 GW de nuclear (98 €/MWh). El sistema renovable no gana en precio por MWh: gana en fiabilidad (0 h de LOLE frente a 21 h de la nuclear a 480 TWh) y en sostenibilidad. Y frente a la inacción, el coste anual de la energía no servida (EENS × VOLL) se sitúa entre 138 y 280 G€/año.

## Alcance y límites

> - **Península: 10/10 zonas a 0 h** de LOLE sobre los cinco años climáticos (2021–2025).
> - **Canarias: no llega al listón de 1,5 h.** Peor año (2024): 272 h. Cerrable con ~21 G€ de almacén adicional (250 GWh de H₂ + 2 GW de turbina): el excedente de energía existe; el hueco es de timing.
> - **Baleares: límite declarado.** Peor año (2023): 1.719 h. Es un problema de potencia (761 h limitadas): añadir ~2 GW de potencia de descarga (~3,2 G€) lo reduce parcialmente; el cierre pleno exigiría ~1.000 GWh de H₂ (~75 G€, desproporcionado para ese sistema) o cable submarino a la red peninsular.

## Cómo leerlo

| Documento | Para quién | Enlace |
|---|---|---|
| Informe sencillo (28 págs.) | Quien decide y no es del sector: el problema, las soluciones y lo que cuesta | [PDF](pdf/informe-sencillo.pdf) · [móvil](pdf/informe-sencillo-movil.pdf) |
| Informe técnico completo (59 págs.) | El plan de ingeniería verificado: mix, almacenamiento, red, hidrógeno, sensibilidad y fuentes | [PDF](pdf/plan-renovable-2035.pdf) · [móvil](pdf/plan-renovable-2035-movil.pdf) |
| Gantt y costes (13 págs.) | Plazos 2026–2040, factura de casas y empresas, y coste de no cerrar la fiabilidad | [PDF](pdf/gantt-y-costes.pdf) · [móvil](pdf/gantt-y-costes-movil.pdf) |
| Plan zonal 2050 (36 págs.) | Diseño zonal: 10 zonas peninsulares e islas, emplazamiento por recurso vs demanda, finanzas | [PDF](pdf/plan-alternativo-2050.pdf) · [móvil](pdf/plan-alternativo-2050-movil.pdf) |
| Sankey: el sistema hoy (2024) y 2050 (8 págs.) | Comparativa visual del balance energético y del plan zonal: factura fósil, ahorro neto y payback | [PDF](docs/sankey-energia-espana.pdf) · [móvil](docs/sankey-energia-espana-movil.pdf) · [MD](docs/sankey-energia-espana.md) |
| Fuentes markdown | Auditar cada cifra línea a línea | [`docs/`](docs/) |
| Estudio de interconexión con Italia | Interconexión con la península italiana | [MD](docs/estudio-interconexion-italia.md) |

## Estructura del repositorio

```
docs/        Documentos finales (markdown) y scripts de compilación a PDF
datos/       La fuente única de cifras y los datos de las simulaciones
motores/     Motores de simulación, barridos, finanzas y descarga de datos
figuras/     Todas las figuras (2035, gantt y costes, 2050 y sankey)
pdf/         Los ocho PDFs compilados (cuatro documentos + versión móvil)
auditoria/   Scripts e informes de la auditoría automática de coherencia
```

## Metodología y reproducibilidad

- **Balance hora a hora** con cierre de estado de carga (SOC) iterativo y balance ±0,001 TWh sobre cinco años climáticos reales (ERA5, 2021–2025): 22 localizaciones peninsulares y 11 nodos isleños (7 Canarias + 4 Baleares).
- **Datos:** perfiles de viento, radiación y temperatura de ERA5 vía Open-Meteo Archive (los ~52 MB de datos crudos no se incluyen; se descargan con [`motores/bajar_era5_multi.py`](motores/bajar_era5_multi.py) y [`motores/descargar_era5_islas.py`](motores/descargar_era5_islas.py), gratuitos y sin clave). Hidrología y demanda: REE (apidatos y estructura de generación). Precios y casación: OMIE. Costes de red: CNMC (Circular 7/2025). Bombeo y desalación: IDAE (BORALMAC). Costes tecnológicos: IRENA, BloombergNEF, JRC, IEA, Hydrogen Europe y Enagás. Interconexión con Italia: Terna. Estándar de fiabilidad y VOLL: BOE-A-2025-14438.
- **Motores:** Python 3 con librería estándar (sin dependencias para simular). [`motores/test_v3.py`](motores/test_v3.py) es el test de regresión: el motor v3 en modo plano reproduce exactamente el v2. Instrucciones completas en [`motores/README.md`](motores/README.md).
- **Trazabilidad:** cada cifra de los documentos va etiquetada **[MEDIDO]** (registro oficial con fuente primaria) o **[MODELO]** (simulación o construcción propia declarada). La fuente única de números es [`datos/cifras_canonicas.json`](datos/cifras_canonicas.json): si un número aparece en un documento, coincide con ese JSON.

## Auditoría

El corpus completo pasó una **auditoría automática de coherencia: 0 fallos, 47 comprobaciones, veredicto COHERENTE** ([`auditoria/auditoria-reauditoria.md`](auditoria/auditoria-reauditoria.md)). Es solo lectura y se reejecuta con:

```bash
python3 auditoria/w20_reaudita.py   # requiere pymupdf
```

La primera pasada ([`auditoria/w20_auditoria_v3.py`](auditoria/w20_auditoria_v3.py) → [`auditoria/auditoria-coherencia.md`](auditoria/auditoria-coherencia.md)) detectó 14 apariciones en 5 causas raíz; todas se corrigieron salvo tres etiquetas conocidas y documentadas en [`auditoria/README.md`](auditoria/README.md).

## Licencia

- **Código** (`motores/`, scripts de compilación y auditoría): [MIT](LICENSE).
- **Textos y datos** (documentos, JSON, figuras): [CC BY 4.0](LICENSE-DOCS).

Motivo: el código puede reutilizarse sin ataduras; los textos y los datos piden atribución, de modo que cualquier versión derivada conserve la procedencia de cada cifra.
