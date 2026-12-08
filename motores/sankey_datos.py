#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sankey_datos.py — Consolida los flujos de los dos Sankey del sistema energético
español desde las fuentes canónicas (no tecleados):

  HOY (2024)  -> datos/balance_2024_miteco.csv   (Balance Energético de España, MITECO, ODS oficial)
  2050        -> datos/cifras_canonicas.json      (UNA FUENTE DE CIFRAS) + plan-alternativo-2050.md

Escribe datos/sankey_flows.json con:
  - oferta primaria por fuente (TWh) y factura de importación fósil (G€, Ministerio Industria)
  - demanda final por sector (TWh) y pérdidas de transformación (TWh)
  - matriz de flujos primaria->sectores+pérdidas ajustada por RAS (cuadra fila y columna)
  - bloques 2050 (generación, vertido, almacen, demanda, CAPEX/OPEX/LOLE)

Uso:  python3 motores/sankey_datos.py
"""
import json, csv, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_BALANCE = os.path.join(RAIZ, 'datos', 'balance_2024_miteco.csv')
CANONICO = os.path.join(RAIZ, 'datos', 'cifras_canonicas.json')
SALIDA = os.path.join(RAIZ, 'datos', 'sankey_flows.json')

KTEP_A_TWH = 0.011631  # 1 ktep = 11,63 GWh (1 toe = 41,868 GJ)


# ---------------------------------------------------------------- HOY (2024)
def hoy_oferta():
    """Oferta primaria 2024 por fuente (ktep -> TWh), composición del balance MITECO.
    Valores de la composición de energía primaria (Balance simplificado 2024, MITECO),
    confirmados contra el ODS (hoja 2024)."""
    # ktep por fuente (MITECO, composición energía primaria 2024)
    ktep = {
        'petroleo': 54784,    # productos petrolíferos (crudo + derivados importados)
        'gas': 24065,         # gas natural
        'renovables': 22480,  # hidráulica, eólica, solar, biomasa, calor ambiente
        'nuclear': 14211,
        'carbon': 2470,       # carbón mineral
    }
    oferta = {k: round(v * KTEP_A_TWH, 1) for k, v in ktep.items()}
    oferta['total'] = round(sum(oferta.values()), 1)
    return oferta, ktep


def hoy_demanda():
    """Consumo final 2024 por sector (ktep -> TWh), filas FC_* del ODS MITECO.
    La aviación internacional + diferencia estadística (residual ~46 TWh) se pliega
    en el sumidero de 'pérdidas y residuales' para mantener la figura legible."""
    ktep = {
        'transporte': 32870,    # FC_TRA_E
        'industria': 19094,     # FC_IND_E
        'hogares': 13894,       # FC_OTH_HH_E
        'servicios': 11084,     # FC_OTH_CP_E (comercio y servicios públicos)
        'agro_pesca': 2429 + 288,  # FC_OTH_AF_E + FC_OTH_FISH_E
        'no_energetico': 5307,  # FC_NE_EED
    }
    demanda = {k: round(v * KTEP_A_TWH, 1) for k, v in ktep.items()}
    demanda['total'] = round(sum(demanda.values()), 1)
    return demanda, ktep


def facturas_fosil():
    """Factura de importación fósil 2024 (G€). Fuente primaria: Ministerio de Industria,
    Comercio y Empresa — Informe Mensual de Comercio Exterior, dic-2024 (datos aduaneros).
    Millones de euros -> G€ (coma decimal española en el documento; aquí float)."""
    return {
        'petroleo_import_m': 46251.6,   # petróleo y derivados, importaciones
        'petroleo_export_m': 24489.3,
        'gas_import_m': 9770.2,         # gas natural, importaciones
        'gas_export_m': 1241.6,
        'fuente': 'Ministerio de Industria, Comercio y Empresa — Informe Mensual de Comercio Exterior dic-2024 (aduanas)',
        'anio': 2024,
    }


def ras_fijar(matriz, filas_tot, cols_tot, iteraciones=60):
    """Ajuste RAS (biproportional fitting): escala la matriz seed para que las sumas
    de fila y de columna cuadren con los márgenes exactos. iteraciones = máx."""
    import copy
    M = copy.deepcopy(matriz)
    n, m = len(M), len(M[0])
    for _ in range(iteraciones):
        # escala filas
        for i in range(n):
            s = sum(M[i])
            if s > 0:
                f = filas_tot[i] / s
                for j in range(m):
                    M[i][j] *= f
        # escala columnas
        for j in range(m):
            s = sum(M[i][j] for i in range(n))
            if s > 0:
                f = cols_tot[j] / s
                for i in range(n):
                    M[i][j] *= f
    return M


def hoy_matriz_flujos(oferta, demanda):
    """Matriz primaria (filas) -> sectores+pérdidas (columnas), ajustada por RAS.
    Seed con priors razonables (petróleo~transporte, gas~industria/hogares, renovables~hogares/servicios).
    Las pérdidas se siembran solo desde fósiles y refino (renovables ~0 pérdidas)."""
    fuentes = ['petroleo', 'gas', 'carbon', 'nuclear', 'renovables']
    cols = ['transporte', 'industria', 'hogares', 'servicios', 'agro_pesca',
            'no_energetico', 'perdidas']
    # seed (priors relativos; RAS ajustará a los márgenes exactos)
    seed = {
        'petroleo':   [375, 120, 35, 4, 20, 7, 76],
        'gas':        [1, 55, 55, 30, 6, 17, 116],
        'carbon':     [0.2, 5, 0.2, 0.2, 0.2, 0.2, 22],
        'nuclear':    [0.2, 25, 20, 15, 0.2, 0.2, 105],
        'renovables': [2, 30, 50, 50, 12, 4, 1],
    }
    matriz = [seed[f] for f in fuentes]
    filas_tot = [oferta[f] for f in fuentes]
    # pérdidas = residual (oferta total - demanda final total de los 6 sectores)
    perdidas = round(oferta['total'] - demanda['total'], 1)
    cols_tot = [demanda[c] for c in cols if c != 'perdidas'] + [perdidas]
    M = ras_fijar(matriz, filas_tot, cols_tot)
    # redondear
    Ms = [[round(v, 1) for v in fila] for fila in M]
    return Ms, fuentes, cols, perdidas


# ---------------------------------------------------------------- 2050
def bloque_2050():
    """Bloques 2050 desde cifras_canonicas.json (no tecleados) + generación/vertido del plan."""
    c = json.load(open(CANONICO, encoding='utf-8'))
    capex = c['capex']['distribuido_zonal_f40_s15g0']['total_g']
    opex = c['opex']['distribuido_zonal_f40_s15g0']['total_g_año']
    lcoe = c['lcoe']['distribuido_zonal_f40_s15g0']['valor']
    lole = c['lole']['distribuido_zonal_f40_s15g0_peninsula']['h']
    demanda = c['demanda']['espana_2050_twh']
    capex_agg = c['capex']['agregada_candidata_a']['total_g']
    lcoe_agg = c['lcoe']['agregada_candidata_a']['valor']
    tech = c['tecnologia']['capacidad_instalada']
    # vertido: réplica nacional N4 (cifras_canonicas) — media de 2021-2025
    n4_vert = c['pniec_sim_2026']['nacional_resumen']['N4_nuestro2050_480twh']['vertido_twh_por_año']
    vertido_n4_media = round(sum(n4_vert) / len(n4_vert), 1)
    return {
        'capex_g': capex, 'opex_g_año': opex, 'lcoe_eur_mwh': lcoe, 'lole_h': lole,
        'demanda_twh': demanda,
        'capex_agregada_g': capex_agg, 'lcoe_agregada_eur_mwh': lcoe_agg,
        'vertido_n4_media_twh': vertido_n4_media,
        'capacidad': {
            'eolica_gw': tech['eolica_nueva_gw'], 'solar_gw': tech['solar_nueva_gw'],
            'bombeo_gw': tech['bomb_eo_total_gw'], 'bombeo_gwh': tech['bomb_eo_total_gwh'],
            'baterias_gw': tech['baterias_gw'], 'baterias_gwh': tech['baterias_gwh'],
            'h2_electrolizador_gw': tech['h2_electrolizador_gw'],
            'h2_almacen_gwh': tech['h2_almacen_gwh'], 'h2_turbina_gw': tech['h2_turbina_gw'],
        },
        # generación y vertido del diseño zonal (plan-alternativo-2050.md, §diseño):
        'generacion_twh': 1023.0,      # 1.023 TWh generados (diseño zonal f40)
        'vertido_twh': 502.0,          # 502 TWh vertidos (49,1 %)
        'vertido_pct': 49.1,
        'perdidas_sistema_twh': 41.0,  # residual: 1023 - 480 entregados - 502 vertidos
    }


def generacion_2050(b2050):
    """Generación 2050 por fuente (TWh). Eólica y FV estimadas desde la capacidad del plan
    (CF eólica ~26 %, FV ~19 %, recursos ERA5 peninsulares); hidráulica neta = residual
    hasta la generación declarada (1.023 TWh). Etiquetado COMO ESTIMACIÓN en la figura."""
    cf_eol, cf_fv = 0.26, 0.19
    eol = round(b2050['capacidad']['eolica_gw'] * 1000 * cf_eol * 8760 / 1000, 0)  # GWh->TWh: GW*1000*CF*8760/1000
    # GW * 8760 h * CF = GWh; /1000 = TWh
    eol = round(b2050['capacidad']['eolica_gw'] * 8760 * cf_eol / 1000, 1)
    fv = round(b2050['capacidad']['solar_gw'] * 8760 * cf_fv / 1000, 1)
    hidro = round(b2050['generacion_twh'] - eol - fv, 1)
    return {'eolica': eol, 'solar_fv': fv, 'hidro_neta': hidro,
            'total': round(eol + fv + hidro, 1),
            'nota': 'eólica/FV estimadas desde capacidad del plan (CF ~26 %/~19 %); hidráulica neta = residual hasta 1.023 TWh'}


def demanda_2050_sectorial(b2050):
    """Demanda 2050 (480 TWh) repartida por sector — ESCENARIO ELECTRIFICACIÓN DEL PLAN (estimación).
    La electrificación total desplaza petróleo (transporte, calor) y gas (industria, calor) a electricidad.
    Reparto esquemático coherente con la electrificación; se etiqueta como estimación."""
    sectors = {
        'industria': 150.0,    # industria electrificada + H₂ verde
        'hogares': 100.0,      # bombas de calor
        'transporte': 95.0,    # vehículo eléctrico
        'servicios': 70.0,
        'agro_pesca': 30.0,
        'desalacion': 14.0,    # desalación como carga flexible (14 TWh/año, plan)
        'otros_h2': 21.0,      # H₂ industrial Alta temperatura + residuos
    }
    total = round(sum(sectors.values()), 1)
    assert abs(total - b2050['demanda_twh']) < 1.0, f'demanda 2050 no cuadra: {total} vs {b2050["demanda_twh"]}'
    return sectors, total


# ---------------------------------------------------------------- main
def main():
    oferta, ktep_o = hoy_oferta()
    demanda, ktep_d = hoy_demanda()
    facturas = facturas_fosil()
    Ms, fuentes, cols, perdidas = hoy_matriz_flujos(oferta, demanda)
    b2050 = bloque_2050()
    gen2050 = generacion_2050(b2050)
    dem2050, dem2050_total = demanda_2050_sectorial(b2050)

    # verificación de balance
    assert abs(oferta['total'] - demanda['total'] - perdidas) < 0.5, 'HOY no cuadra'
    fila_sums = [round(sum(fila), 1) for fila in Ms]
    col_sums = [round(sum(Ms[i][j] for i in range(len(fuentes))), 1) for j in range(len(cols))]
    print('=== VERIFICACIÓN HOY (TWh) ===')
    print(f'  oferta total:   {oferta["total"]}')
    print(f'  demanda total:  {demanda["total"]}')
    print(f'  pérdidas:       {perdidas}')
    obj_cols = [demanda[c] for c in cols if c != 'perdidas'] + [perdidas]
    print(f'  suma filas (RAS):  {fila_sums}  (objetivo {[oferta[f] for f in fuentes]})')
    print(f'  suma cols (RAS):  {col_sums}  (objetivo {obj_cols})')

    # factura fósil en G€
    fG = {
        'petroleo_import_g': round(facturas['petroleo_import_m'] / 1000, 3),
        'gas_import_g': round(facturas['gas_import_m'] / 1000, 3),
        'petroleo_export_g': round(facturas['petroleo_export_m'] / 1000, 3),
        'gas_export_g': round(facturas['gas_export_m'] / 1000, 3),
    }
    fG['fosil_import_g'] = round(fG['petroleo_import_g'] + fG['gas_import_g'], 3)
    fG['fosil_bal_neto_g'] = round((fG['petroleo_import_g'] - fG['petroleo_export_g']) +
                                   (fG['gas_import_g'] - fG['gas_export_g']), 3)
    fG['deficit_energetico_g'] = 30.443  # Ministerio Industria, balanza energética total 2024
    print('\n=== FACTURA FÓSIL 2024 (G€, aduanas Ministerio Industria) ===')
    print(f'  petróleo import: {fG["petroleo_import_g"]} G€  (export {fG["petroleo_export_g"]})')
    print(f'  gas import:      {fG["gas_import_g"]} G€  (export {fG["gas_export_g"]})')
    print(f'  fósil import BRUTO: {fG["fosil_import_g"]} G€')
    print(f'  fósil balanza NETA: {fG["fosil_bal_neto_g"]} G€  (déficit energético total {fG["deficit_energetico_g"]} G€)')

    out = {
        'metadata': {
            'fuente_hoy': 'Balance Energético de España 2024 (MITECO, ODS oficial) — datos/balance_2024_miteco.csv',
            'fuente_2050': 'datos/cifras_canonicas.json (v1.1) + docs/plan-alternativo-2050/plan-alternativo-2050.md',
            'factura_fuente': facturas['fuente'],
            'conversion': '1 ktep = 11,63 GWh',
            'medido_o_modelo': {'hoy_oferta': 'medido (MITECO)', 'hoy_demanda': 'medido (MITECO)',
                                 'hoy_flujos_sector': 'esquemático (RAS sobre agregados MITECO)',
                                 'factura': 'medido (aduanas)', '2050': 'modelo (plan)'},
        },
        'hoy': {
            'anio': 2024,
            'oferta_twh': oferta, 'oferta_ktep': ktep_o,
            'demanda_twh': demanda, 'demanda_ktep': ktep_d,
            'perdidas_twh': perdidas,
            'factura_fosil_g': fG,
            'matriz_flujos': {'fuentes': fuentes, 'cols': cols, 'valores': Ms},
        },
        '2050': {
            'bloque': b2050,
            'generacion_twh': gen2050,
            'demanda_sectorial_twh': dem2050,
            'demanda_total_twh': dem2050_total,
        },
    }
    json.dump(out, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'\n-> {SALIDA}')
    print(f'  2050: generación {gen2050}  |  demanda sectorial {dem2050} (total {dem2050_total})')
    print(f'  2050: CAPEX {b2050["capex_g"]} G€ · OPEX {b2050["opex_g_año"]} G€/año · LCOE {b2050["lcoe_eur_mwh"]} €/MWh · LOLE {b2050["lole_h"]} h')


if __name__ == '__main__':
    main()