# Documentos

Documentos finales del plan en markdown (la fuente auditable, línea a línea) y los scripts que los compilan a PDF. Los PDFs compilados —la versión autoritativa de lectura— están en [`pdf/`](../pdf/).

| Fichero | Qué es |
|---|---|
| `plan-renovable-2035/informe-sencillo.md` | Informe para quien decide y no es del sector: el problema, las soluciones y lo que cuesta |
| `plan-renovable-2035/gantt-y-costes.md` | Plazos 2026–2040, factura doméstica y empresarial, coste de la energía no servida |
| `plan-renovable-2035/informe-final.md` | Informe maestro técnico: mix, almacenamiento, red, hidrógeno, sensibilidad, fuentes |
| `plan-renovable-2035/ruta-sin-nuclear.md` | Barrido completo de baterías, embalses y sobrecapacidad renovable sin nuclear nueva |
| `plan-renovable-2035/ruta-embalses.md` | ¿Puede una ruta de hidroexpansión sustituir a la nuclear nueva y cumplir LOLE ≤ 1,5 h? |
| `plan-alternativo-2050/plan-alternativo-2050.md` | Diseño zonal 2050: 10 zonas peninsulares, islas, emplazamiento por recurso vs demanda |
| `estudio-interconexion-italia.md` | Estudio de interconexión con la península italiana (Terna) |
| `comparativa-pniec.md` | PNIEC 2030 vs sistema modelado. El PNIEC declara 0 h (REE, muestra 1982-2016); con ERA5 2021-2025 **no se reproduce: 93-183 h nacional, 60-67 h la peor zona**, y **falla con su propia demanda REE (290-294 TWh → 132-149 h)**. Déficit de **firmeza**, robusto a hidrología y almacén (solo se resuelve doblando el gas a 53,2 GW). Coste sistema modelado **1.117,0 G€** vs **308,0 G€** del plan PNIEC (2021-2030, precios 2014). PDF desktop y móvil en `docs/` |

## Compilación a PDF

| Script | Compila | Dependencias |
|---|---|---|
| `plan-renovable-2035/build_sencillo.py` | `informe-sencillo.md` → PDF (paleta Aurora) | reportlab, pymupdf, Pillow |
| `plan-renovable-2035/build_gantt.py` | `gantt-y-costes.md` → PDF (importa `build_pdf.py` como capa compartida) | ídem |
| `plan-renovable-2035/build_pdf.py` | Informe completo → PDF. Sus fuentes de trabajo (pliegos internos del documento maestro) no se incluyen en este repositorio; el PDF compilado está en `pdf/plan-renovable-2035.pdf` | ídem |
| `plan-renovable-2035/aurora_pdf.py` | Capa Aurora para ReportLab (tipografía, color, tablas) | reportlab |
| `plan-alternativo-2050/build_pdf_2050.py` | `plan-alternativo-2050.md` → PDF | ídem |
| `plan-alternativo-2050/verificar_compilado.py` | Verifica un PDF compilado: cero cadenas de proceso y índice impreso == outline | pymupdf |
| `build_figuras_pniec.py` | `comparativa-pniec` → 4 figuras 300 dpi (paleta Aurora, coma decimal española) | matplotlib |
| `build_pdf_pniec.py` | `comparativa-pniec.md` → PDF Aurora con figuras (importa `md2pdf.py` del skill; figuras por ancla de sección) | reportlab, pymupdf, Pillow |
| `../auditoria/w23_auditoria_pniec.py` | Audita la comparativa contra `datos/cifras_canonicas.json`: COHERENTE, 31/31 | pymupdf |

```bash
# verificar un PDF compilado
python3 docs/plan-alternativo-2050/verificar_compilado.py pdf/plan-alternativo-2050.pdf
```

**Layout de compilación:** los scripts esperan las figuras en los directorios originales junto al markdown (`graficos/` y `figuras-gantt-costes/`). En este repositorio las figuras viven en [`figuras/`](../figuras/) y los markdown enlazan desde ahí (`../../figuras/…`), de modo que se renderizan bien en GitHub. Para recompilar un PDF, recrea esos directorios como copias de `figuras/2035` y `figuras/gantt` junto al markdown correspondiente.
