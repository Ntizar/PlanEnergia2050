# Comunidad de Madrid — Datos de partida + plan de KPIs

Informe para la reunión **Caminos Madrid · 9-dic-2026, 16:00 · Sala Sagasta** (Colegio de Ingenieros de Caminos, Canales y Puertos).

## Entregables de presentación
- **`presentacion_madrid.html`** — La presentación (una página, Aurora v10.10.0, oscura). Secciones: Resumen → Mapa → Plan → **El dinero** → Inversión → Beneficios → Datos.
- **`informe_final_madrid.pdf`** — Informe final: todos los datos (82 indicadores) + plan de KPIs compuestos. Para proyectar o dejar.
- **`nota_a4_kpis.md`** — Nota de una A4: qué mejorar y cómo se mide. Cada KPI = combinación de variables base (fórmula, línea base, objetivo, fuente).
- **`guion_sala_madrid.md`** — Guión original de la sala (apertura, 5 áreas, cierre, chuleta).
- **`guion_reunion_9dic.md`** — **Guión definitivo de 12 minutos** con el bloque del dinero, 10 preguntas probables con respuesta y checklist técnico.

## Presupuesto: cuánto se gasta y en qué
- **`presupuesto_caminos_2026.md`** — Nota de datos: 15 materias de Caminos con importe 2026 y 2025, desglose por partida, empresas públicas (Canal, Metro, Planifica) y las mayores inversiones. Con notas de método y fuentes.
- **`datos_presupuesto_2026.json`** — Los mismos datos en JSON, generados desde los XLSX oficiales.
- **`scripts/gen_seccion_presupuesto.py`** — Genera las secciones *Resumen* y *El dinero* del HTML desde el JSON. **Ninguna cifra se teclea en el HTML**: se regenera el HTML con `python3 scripts/gen_seccion_presupuesto.py`.

Cifras de cabecera: presupuesto 2026 **33.271,7 M€** (+5,3 % sobre 2025); **3.889,5 M€ (11,7 %)** en materias de Caminos; agua fuera del presupuesto, **1.343,8 M€** en el Canal de Isabel II; proyecto 2027 **32.911,5 M€** (+7,3 %).


## Datos detallados
- `datos_madrid.pdf` / `.md` / `.csv` — 82 indicadores por categoría (45 V + 11 A + 26 GAP = 56 datos reales).
- `plan_kpis_madrid.md` — Plan de KPIs por áreas (línea base → objetivo 2031 → palanca → fuente).
- `kpis_compuestos.json` — KPIs compuestos (16 combinaciones de variables base).

## Principio: KPIs compuestos
Cada indicador es una **combinación de 2+ variables base** (ratio, intensidad, por habitante, por €, evitado). Se mide rendimiento, no solo magnitud.
Ejemplos: CO₂ evitado = renovable × factor emisión · energía por € = demanda/PIB · productividad = PIB/ocupados · shift modal = viajeros público/total.

## Fiabilidad
- Cada cifra trazable a fuente primaria (Eurostat, INE, OpenInfraES, MITECO, REE), no noticias.
- Auditoría automática del CSV: CSV verificado, suma de sectores exacta.
- Huecos declarados con fuente exacta y vía de cierre (no se rellenan con estimaciones).

*Datos OpenInfraES · actualizado el 08-dic-2026.*