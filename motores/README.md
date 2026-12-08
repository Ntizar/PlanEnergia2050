# Motores

Motores de simulación, barridos, finanzas y obtención de datos. Los motores de simulación usan solo la librería estándar de Python 3 (sin instalar nada); las figuras de 2050 necesitan numpy + matplotlib; la auditoría (fuera de este directorio) necesita pymupdf.

## Qué hace cada script

| Script | Rol |
|---|---|
| `sim_v2.py` | Motor base: balance hora a hora, cierre de SOC iterativo, balance ±0,001 TWh, hidro plana |
| `sim_v3.py` | **Motor de las cifras 2035 publicadas**: hidro estacional medida por año (REE) + aportación anual variable por año |
| `sim_v4.py` | Variante v4 (2050) sobre la misma base |
| `sim_zonal.py` | Modelo zonal: 10 zonas peninsulares + 11 nodos isleños, corredores de transmisión, almacén distribuido |
| `sim_param.py` | Motor parametrizable para barridos |
| `test_v3.py` | Test de regresión: v3 en modo plano reproduce exactamente v2 |
| `reejecutar_completo_v3.py` | Reejecuta la matriz publicada del informe con v2 y v3 lado a lado |
| `sweep_v3.py` | Barridos del motor v3 |
| `sweep_sin_nuclear.py` | Barrido sin nuclear nueva: baterías, embalses y sobrecapacidad renovable |
| `sweep_2050.py`, `sweep_2050_fino.py` | Barridos del diseño 2050 (grosero y fino) |
| `sweep_arreglo.py` | Barrido del arreglo de islas (potencia de descarga) |
| `finanzas_2050_v2.py` | CAPEX, OPEX, reposiciones y coste de propiedad → `datos/finanzas_2050.json` |
| `lcoe_canonico.py` | LCOE canónico (CRF 6 % por tecnología, reposiciones implícitas) → `datos/lcoe_canonico.json` |
| `costes_2050.py`, `costes_distribuido.py` | Desglose de costes por componente y por zona |
| `nodos_2050.py` | Nodos zonal: demanda y recursos por zona → `datos/nodos_2050.json` |
| `emplazamientos_2050.py` | Emplazamiento por recurso vs por demanda (el hallazgo del corredor) |
| `sim_islas_diag.py` | Diagnóstico islas: Canarias y Baleares, aisladas, ERA5 real → `datos/islas_diag_result.json` |
| `sim_islas_cierre.py` | Cierre de islas: almacén adicional y potencia de descarga |
| `bajar_era5_multi.py` | Descarga ERA5 peninsular (Open-Meteo Archive, gratuito, sin clave) |
| `descargar_era5_islas.py` | Descarga ERA5 de las 7 Canarias + 4 Baleares |
| `figuras_2050_dist.py` | Figuras del plan 2050 (numpy + matplotlib) |
| `tabla_cifras_readme.py` | Genera la tabla de cifras clave del README desde `datos/cifras_canonicas.json` |

## Cómo ejecutarlos

1. **Directorio de trabajo.** Cada motor lee y escribe en el directorio que define su constante `OUT` (en la cabecera del script; originalmente el directorio de trabajo donde se desarrollaron). Copia ahí el contenido de [`../datos/`](../datos/): al menos `hidro_estacional.json`, `hidro_mes_por_anio.json`, `nodos_2050.json` y `plantas_por_provincia.json`.
2. **ERA5.** Los perfiles crudos (~52 MB) no se incluyen en el repositorio. Descárgalos con `bajar_era5_multi.py` (22 localizaciones peninsulares) y `descargar_era5_islas.py` (11 nodos isleños) y colócalos en el directorio `era5/` que indica cada script. Fuente: Open-Meteo Archive (reanálisis ERA5 de Copernicus), gratuito y sin clave.
3. **Prueba de cordura.** `python3 test_v3.py` — test de regresión: el v3 en modo plano debe reproducir exactamente el v2.
4. **Cifras publicadas.** `reejecutar_completo_v3.py` (matriz del informe), `finanzas_2050_v2.py` (coste de propiedad) y `lcoe_canonico.py` (LCOE) reproducen `datos/cifras_canonicas.json` y `datos/finanzas_2050.json`.

**Nota:** los scripts se incluyen tal cual se entregaron, con las rutas absolutas del directorio de trabajo original. Para ejecutarlos en otra máquina, edita `OUT` (y `ERA5` donde aparezca) en la cabecera de cada script.
