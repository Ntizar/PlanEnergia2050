# Comunidad de Madrid — Datos de partida (Caminos Madrid 2027-2031)

Informe de datos para la reunión del **9-dic-2026** (Colegio de Ingenieros de Caminos, Sala Sagasta) sobre el informe *"Caminos Madrid para la legislatura 2027-2031"*. Enfoque: **energía + IA sobre infraestructura real**.

> **Subcarpeta aislada.** No alimenta `datos/cifras_canonicas.json` ni la auditoría de coherencia del repo (eso es de otro trabajo). Esto es un entregable independiente para una reunión concreta.

## Contenido
- `datos_madrid.pdf` — informe para la reunión (80 indicadores por categorías).
- `datos_madrid.md` — versión markdown editable.
- `datos_madrid.csv` — CSV plano filtrable (categoría, indicador, valor, año, fuente, fiabilidad).

## Recuento
- **80 indicadores**: 45 verificados (fuente oficial / filtro limpio) + 9 aproximados (registro parcial o filtro espacial) + 26 huecos declarados (fuente identificada, sin extraer).
- **Regla: ninguna cifra inventada.** Los huecos se declaran con su fuente exacta.

## Categorías
1. Población y demografía · 2. Vivienda · 3. Empleo y economía · 4. Agua · 5. Energía · 6. CO₂ y clima · 7. Transporte y movilidad · 8. Digital y data centers · 9. Equipamientos e infraestructuras.

## Fuentes
- **OpenInfraES** (capas GeoJSON verificadas): INE padrón, MITMA IMD, MITECO/AEMET, SEPE, DGT, Metro/nap, AENA, Open-Meteo.
- **Eurostat** (API JSON-stat 2.0): `nama_10r_2gdp` (PIB NUTS2 ES30), `demo_r_pjanaggr3` (población por edad).
- **Pendiente de extraer** (huecos): INE EPA/censo/vivienda, Canal de Isabel II, REE/ESIOS, inventario GGEI Madrid, AENA open data, informes data centers.

*Generado el 08-dic-2026 por Tauro (agente de David).*
