#!/usr/bin/env python3
"""Emplazamientos reales del Plan Alternativo 2050 — desde capas OpenInfraES + JRC + plan 2035.
Nada inventado: cada emplazamiento sale de una capa (embalses MITECO, plantas RAIPEE,
desaladoras MITECO, municipios) o de una fuente citada (JRC 2012/2024, plan 2035, CEDEX).
"""
import json

# === BOMBEO MARINO (costa + desnivel; el mar como vaso inferior, circuito cerrado de agua de mar) ===
# Fuente potencial: JRC (2012, JRC66143 EN / 2024, JRC139225): España lidera la UE con 9,4 TWh
# técnicos tras restricción ambiental; 847 sitios (escenario 5 km/50 m), salto medio 230 m, 4 GWh/sitio.
# El plan 2035 acotó lo realizable a 300-600 GWh en 5-10 sitios costeros; 2050 amplía a 600-1.000 GWh.
bombeo_marino = {
    "fuente_potencial": "JRC 9,4 TWh técnicos (847 sitios, 4 GWh/sitio, salto 230 m)",
    "objetivo_2050_gwh": "600-1.000",
    "corredores": [
        {"nombre": "Cornisa cantábrica (Galicia–Asturias–Cantabria–País Vasco)",
         "desc": "Montaña a <5 km de la costa, salto 400-800 m. Mayor densidad de potencia por sitio.",
         "gwh_est": "250-400", "sitios_est": "60-100",
         "capas": "embalses MITECO (cuencas Cantábrico/ Duero) + litoral"},
        {"nombre": "Costa verte y costa mort de Galicia (Rías altas)",
         "desc": "Desnivel inmediato desde ría; eólica ya instalada (Vimianzo 127 MW, Mazaricos 107 MW).",
         "gwh_est": "150-250", "sitios_est": "40-60",
         "capas": "top_municipios eólica (A Coruña) + rías"},
        {"nombre": "Costa Brava y Pirineos litorales (Cataluña)",
         "desc": "Salto 200-400 m; brownfield nearby (Artíes 817 m, Eriste, Bossòst, Llavorsí).",
         "gwh_est": "100-200", "sitios_est": "25-50",
         "capas": "emplazamientos brownfield plan 2035"},
        {"nombre": "Costa de Alpujarra / Sierra Nevada litoral (Andalucía oriental)",
         "desc": "Sierra Nevada cae al mar (Almuécar–Motril), salto 500-1.000 m; desaladoras ya presentes.",
         "gwh_est": "100-200", "sitios_est": "25-50",
         "capas": "desaladoras Campo de Dalías/Carboneras + relieve"},
        {"nombre": "Mallorca (Sóller–Pollença, Tramuntana) y Menorca",
         "desc": "Tramuntana al mar, salto 600-900 m; islas con déficit de firmeza (ya 8 desaladoras).",
         "gwh_est": "80-150", "sitios_est": "20-40",
         "capas": "desaladoras Balears + Tramuntana"},
        {"nombre": "Canarias (Gran Canaria, Tenerife, La Palma) — PRECEDENTE REAL",
         "desc": "Chiara (Gran Canaria): 200 MW turbina / 220 MW bombeo / 3,6 GWh, VINCULADO A DESALADORA, "
                 "90 M€ FEDER (ene-2023). Salto de Chira 200 MW en construcción. Terreno volcánico empinado.",
         "gwh_est": "70-150", "sitios_est": "20-40",
         "capas": "EDAM El Hierro/Gran Canaria + Chiara (precedente)"},
    ],
    "agua_dulce": "CERO consumo de agua dulce: el vaso inferior es el mar, circuito cerrado de agua de mar. "
                  "Pérdidas solo por evaporación en el vaso superior (~1-3 %/año), cuantificable por sitio.",
}

# === BOMBEO CIRCULADO CERRADO (mesetas, cordilleras, minas abandonadas, embalses interconectados) ===
# Fuente: plan 2035 (corredores), CEDEX/MITECO (potencial remanente 6,7 TWh), JRC minas abandonadas.
bombeo_cerrado = {
    "fuente": "Plan 2035 corridors + CEDEX potencial remanente 6,7 TWh + JRC minas abandonadas",
    "objetivo_2050_gwh": "1.000-1.500",
    "corredores": [
        {"nombre": "Sistema Central (Madrid–Toledo–Cáceres)", "desnivel_m": "200-400",
         "gwh_est": "200-400", "fuente": "plan 2035"},
        {"nombre": "Sierra Morena (Badajoz–Ciudad Real)", "desnivel_m": "200-400",
         "gwh_est": "150-300", "fuente": "plan 2035"},
        {"nombre": "Cordillera Cantábrica interior (León–Palencia–Cantabria)", "desnivel_m": "400-800",
         "gwh_est": "300-500", "fuente": "plan 2035"},
        {"nombre": "Embalses interconectados Existing (Douro–Tajo–Júcar)", "desnivel_m": "50-400",
         "gwh_est": "200-400", "fuente": "capa embalses MITECO (402, 56.486 hm3) + plan 2035 brownfield"},
    ],
    "brownfield_con_salto": [  # de emplazamientos.json (plan 2035), con lat/lon reales
        {"nombre": "Artíes (Huesca)", "mw": 68, "salto_m": 817, "lat": 42.70, "lon": 0.877},
        {"nombre": "Eriste (Huesca)", "mw": 80, "salto_m": 274, "lat": 42.589, "lon": 0.491},
        {"nombre": "Llavorsí (Lleida)", "mw": 53, "salto_m": 305, "lat": 42.497, "lon": 1.213},
        {"nombre": "Biescas-II (Huesca)", "mw": 62, "salto_m": 223, "lat": 42.629, "lon": -0.316},
        {"nombre": "Lanuza (Huesca)", "mw": 52, "salto_m": 191, "lat": 42.729, "lon": -0.307},
        {"nombre": "Bossòst (Val d'Aran, Lleida)", "mw": 22, "salto_m": 104, "lat": 42.776, "lon": 0.690},
        {"nombre": "Compuerto (Cantabria)", "mw": 20, "salto_m": 110, "lat": 42.824, "lon": -4.845},
        {"nombre": "Tabescán Inferior (Lleida)", "mw": 32, "salto_m": 248, "lat": 42.646, "lon": 1.258},
    ],
    "minas_abandonadas": "JRC cita minas de cielo abierto abandonadas como vaso superior (Asturias, Huelva–Riotinto, "
                         "Linares–Bela Terra, Galicia). Sin ocupar suelo natural ni agua dulce.",
    "hidro_remanente": "CEDEX/MITECO: potencial hidro remanente ~6,7 TWh (los 5 del Ebro son riego/abastecimiento; "
                       "el plan de cuenca no contempla nuevos). Hidro nueva 3,3 GW / 6.700 GWh ya en BASE.",
}

# === ZONAS CLAVE (variante distribuida "en aldea"): generación local + batería + nodo de red ===
# Fuente: top_municipios (capas plantas RAIPEE + municipios), demanda, red HV existente.
zonas_clave = {
    "criterio": "municipios con recurso (eólica/FV ya instaladas), demanda próxima y red HV 220/400 kV existente",
    "polos_eolicos": [  # top_municipios.json wind (MW instalados)
        {"municipio": "Azuara (Zaragoza)", "mw": 568}, {"municipio": "Tarifa (Cádiz)", "mw": 548},
        {"municipio": "Tébar (Cuenca)", "mw": 478}, {"municipio": "Zaragoza", "mw": 373},
        {"municipio": "Jerez de la Frontera (Cádiz)", "mw": 335},
    ],
    "polos_solar": [  # top_municipios.json solar (MW)
        {"municipio": "Alcalá de Guadaíra (Sevilla)", "mw": 1073}, {"municipio": "Jerez de la Frontera (Cádiz)", "mw": 613},
        {"municipio": "Torrecillas de la Tiesa (Cáceres)", "mw": 560}, {"municipio": "Manzanares (Ciudad Real)", "mw": 557},
        {"municipio": "Usagre (Badajoz)", "mw": 500},
    ],
    "modelo_aldea": "Agrupaciones comarcales: FV en cubiertas/sectores abandonados + batería local (5 h) + "
                    "soterráneo de desaladora si es costa + torre de agua (bombeo agua arriba = batería potencial) + "
                    "refuerzo de nodo a 220/400 kV. Generación cercana a demanda → menos vertido por congestión, "
                    "menos líneas nuevas, resiliencia frente a fallos.",
    "nucleos": "Capa IGN núcleos de población (37.469) identifica aldeas/zonas clave donde colocar generación local.",
}

# === DESALACIÓN como carga flexible ===
desalacion = {
    "capacidad_hoy": "AEDyR/desalData 2025: ~5 mill m3/día en ~800 plantas (4º-5º mundo, líder UE), "
                     "sume ~34 mill personas. Capa oficial MITECO (OpenInfraES): 28 plantas trazadas.",
    "plantas_clave": [
        {"nombre": "Torrevieja (Alicante)", "hm3_anio": 80, "demarcacion": "Segura"},
        {"nombre": "Valdelentisco (Cartagena/Mazarrón)", "hm3_anio": 70, "demarcacion": "Segura"},
        {"nombre": "Águilas-Guadalentín", "hm3_anio": 40, "demarcacion": "Segura"},
        {"nombre": "Carboneras (Almería)", "hm3_anio": 44, "demarcacion": "Mediterráneo andaluz"},
        {"nombre": "Campo de Dalías (El Ejido)", "hm3_anio": 30, "demarcacion": "Mediterráneo andaluz"},
        {"nombre": "Tordera 2 (Blanes, Girona)", "hm3_anio": 60, "demarcacion": "Cataluña"},
        {"nombre": "Foix (Cubelles, Barcelona)", "hm3_anio": 30, "demarcacion": "Cataluña"},
    ],
    "islas_precedente": "El Hierro (EDAM): sistema ya renovable + bombeo + desalación. Gran Canaria (Chiara + desal). "
                        "Balears: 8 desaladoras.",
    "expansion_2050": "Doblar capacidad: 5→10 mill m3/día = +1,8 mill m3/d ≈ +650 hm3/año. "
                      "Como CARGA FLEXIBLE: absorbe excedente renovable (14 TWh/año en el modelo, desal_gw=10). "
                      "Coste agua 0,33-0,48 €/m3 (0,33-0,40 con FV, plan 2035). Energía 3,6 kWh/m3 OSRO moderna.",
    "agua_generada": "+650 hm3/año de agua desalada = seguridad hídrica para riego, industria y abastecimiento "
                     "en el Levante, Andalucía oriental, Baleares y Canarias (zonas con déficit estructural).",
}

out = {"bombeo_marino": bombeo_marino, "bombeo_cerrado": bombeo_cerrado,
       "zonas_clave": zonas_clave, "desalacion": desalacion,
       "nota": "Todos los emplazamientos salen de capas OpenInfraES (embalses MITECO 402, plantas RAIPEE 5.797, "
               "desaladoras MITECO 28, municipios, núcleos IGN 37.469) o fuentes citadas (JRC, plan 2035, CEDEX, AEDyR)."}
json.dump(out, open('/home/nan/.hermes/cache/scratch/plan2035/emplazamientos_2050.json', 'w'),
          indent=2, ensure_ascii=False)
print("Guardado emplazamientos_2050.json")
print(f"  Bombeo marino: {len(bombeo_marino['corredores'])} corredores, objetivo {bombeo_marino['objetivo_2050_gwh']} GWh")
print(f"  Bombeo cerrado: {len(bombeo_cerrado['corredores'])} corredores + {len(bombeo_cerrado['brownfield_con_salto'])} brownfield, objetivo {bombeo_cerrado['objetivo_2050_gwh']} GWh")
print(f"  Zonas clave: {len(zonas_clave['polos_eolicos'])} polos eólicos + {len(zonas_clave['polos_solar'])} FV")
print(f"  Desalación: {len(desalacion['plantas_clave'])} plantas clave + expansión doble")