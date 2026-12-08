# Auditoría de coherencia del corpus

Dos pasadas de auditoría automática sobre el corpus (markdown y PDFs compilados), contra la fuente única de cifras `datos/cifras_canonicas.json`.

## Veredicto final: COHERENTE — 0 fallos, 47 comprobaciones OK

`w20_reaudita.py` es la auditoría **autoritativa**: verifica los ocho PDFs compilados del repositorio (SHA256, cifras canónicas presentes y retiradas, factura, envolvente de LOLE, cadenas de proceso, forma del PDF, corredores zonal, islas). Reejecutable, solo lectura:

```bash
python3 auditoria/w20_reaudita.py   # requiere pymupdf; espera: COHERENTE, 0 fallos, 47 OK
```

Su salida de esta pasada: [`auditoria-reauditoria.md`](auditoria-reauditoria.md) y [`auditoria-reauditoria.json`](auditoria-reauditoria.json).

## Primera pasada: `w20_auditoria_v3.py`

Cruza el markdown y los PDFs contra el JSON canónico, caza valores retirados y reconcilia LOLE por escenario. Fue la pasada que abrió la corrección del corpus (14 apariciones en 5 causas raíz, todas corregidas y recompiladas). Reejecuta y regenera [`auditoria-coherencia.md`](auditoria-coherencia.md) y [`auditoria-comprobaciones.json`](auditoria-comprobaciones.json):

```bash
python3 auditoria/w20_auditoria_v3.py
```

En el corpus corregido, esta pasada deja tres avisos que **no son fallos de coherencia** sino etiquetas conocidas:

1. **16,95 c€/kWh** (informe técnico §9.9) es el *coste de sistema modelado*, correctamente etiquetado como distinto de la factura retail completa (25,09 → 16,41 → 16,05 c€/kWh). La nota del documento explica la composición de ambos conceptos.
2. **«pendiente de» × 1**: falso positivo de búsqueda de substring — la cadena aparece dentro de «independiente del clima». La verificación con límites de palabra sobre los PDFs (comprobación 5 de la reauditoría) da cero cadenas internas.
3. **LOLE 693 vs 700 h**: la envolvente canónica es 272–693 h (etiquetada por escenario); el caso-stress «345–700 h» (sin demanda reactiva ni importaciones) es un escenario adicional etiquetado, no la envolvente. Queda como decisión editorial si ampliarse a 272–700; no es fallo.

## Ficheros

| Fichero | Qué es |
|---|---|
| `w20_reaudita.py` | Auditoría final sobre los PDFs compilados (autoritativa) |
| `auditoria-reauditoria.md` / `.json` | Salida de la reauditoría: COHERENTE, 0 fallos, 47 OK |
| `w20_auditoria_v3.py` | Auditoría de coherencia precisa (primera pasada) |
| `auditoria-coherencia.md` / `auditoria-comprobaciones.json` | Salida de la pasada v3 sobre el corpus corregido |

Los scripts resuelven las rutas desde la raíz del repositorio (`docs/`, `datos/`, `pdf/`), por lo que se ejecutan tal cual desde aquí.
