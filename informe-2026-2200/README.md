# Informe Fase B — España 2026-2200 (Tauro)

Informe estratégico aparte del plan de ingeniería de `PlanEnergia2050`. Es la **Fase B
(núcleo verificable)** del diseño del sistema energético ideal de España: 100 % renovable
en 2200, gas como puente, nuclear existente solo hasta 2035, exportación de electricidad e
hidrógeno, España como capital energética del Mediterráneo.

**Entregable:** `espana_energia_2026_2200_FASEB.pdf` — 51 páginas, 18 figuras, 27 correcciones documentadas.

Fuente de verdad: `informe-futuro-espana-2026-2200.md` (el PDF se genera parseándolo; ningún
análisis existe solo en el PDF).

## ⚠️ Relación con las cifras canónicas del repo

Este informe **no alimenta** `datos/cifras_canonicas.json` ni la auditoría de coherencia de
`PlanEnergia2050`. Es un documento estratégico independiente con su propio pipeline de datos.

Ojo con no mezclar dos conceptos de LCOE que **miden cosas distintas**:

| | Aquí (Fase B) | PlanEnergia2050 (canónico) |
|---|---|---|
| **Qué mide** | LCOE de **generación** por tecnología | **Coste de propiedad del sistema** completo |
| **Solar** | 27 €/MWh | — |
| **Eólica onshore** | 58 €/MWh | — |
| **Offshore** | 82 €/MWh | — |
| **Sistema 100 % renovable** | — | 230 €/MWh (distribuido) · 162 (agregada A) |

El LCOE de generación (aquí) no incluye almacenamiento estacional, red, fiabilidad ni
reposiciones; el de Leo sí. No son contradictorios: son recuentos distintos.

## Estructura

| Ruta | Contenido |
|---|---|
| `espana_energia_2026_2200_FASEB.pdf` | Entregable (51 p) |
| `informe-futuro-espana-2026-2200.md` | Fuente de verdad (markdown) |
| `graficos/` | 18 figuras PNG generadas por script |
| `datos/` | Datasets verificados: Eurostat, OMIE, PVGIS, IRENA, localizaciones |
| `scripts/` | Generadores del PDF y las figuras |

## Cifras clave de este informe

- Demanda 2025: 237.664 GWh · renovable 55,7 %
- Mix 2200: 150 GW solar + 80 GW eólica + 12 GW offshore + 30 GW bombeo + 50 GWh baterías + H2
- Inversión: 340,6-366,1 B€ (0,81-0,87 % del PIB en fase)
- Payback del plan: ~8-15 años (factura fósil evitada ~45 B€/año); la exportación sola no
  justifica la inversión (147-294 años)

## Reproducibilidad

```bash
python3 scripts/generar_graficos.py        # 18 figuras desde datos/
python3 scripts/generar_pdf_faseb.py       # PDF desde el informe markdown
```

Fuentes: Eurostat, Energy-Charts, OMIE, REE, PVGIS, IRENA, Banco de España, INE,
Comisión Europea, ENTSO-E.
