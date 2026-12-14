# -*- coding: utf-8 -*-
"""Genera proyecto_madrid_2051.html + resumen_ejecutivo.html
Pipeline reutilizado de presentacion_madrid.html (verificado por @virgo):
Aurora v10.10.0 CDN + Leaflet 1.9.4 + WMTS IGN IGNBaseTodo (GoogleMapsCompatible)
+ filtro oscuro solo en tile-pane + media query 640px para la escala.
Datos: repo PlanEnergia2050/caminos-madrid-2026 + ejecucion_materias_2026.json
(CSV oficial Comunidad de Madrid M10-2026) + municipios.geojson OpenInfraES (INE 2025).
"""
import json, re, os

SCR = "/home/nan/.hermes/profiles/tauro/cache/scratch"
REPO = os.path.expanduser("~/Projects/PlanEnergia2050/caminos-madrid-2026")
OIE = "/home/nan/Projects/OpenInfraES/datos"

# ---------- carga de datos ----------
_EJ = os.path.expanduser("~/Projects/PlanEnergia2050/proyecto-madrid-2051/ejecucion_materias_2026.json")
ejec = json.load(open(_EJ if os.path.exists(_EJ) else f"{SCR}/ejecucion_materias_2026.json", encoding="utf-8"))
pres = json.load(open(f"{REPO}/datos_presupuesto_2026.json", encoding="utf-8"))
meta = pres["meta"]

h_src = open(f"{REPO}/presentacion_madrid.html", encoding="utf-8").read()
mm = re.search(r"const MAPA\s*=\s*(\{.*?\});\s*\n", h_src, re.S)
assert mm, "MAPA no encontrado en presentacion_madrid.html"
mapa = json.loads(mm.group(1))
agua = {
    "embalses": mapa["embalses"],
    "depuradoras": mapa["agua_dpuradoras"],
    "canales": mapa["agua_canales"],
}

mun_all = json.load(open(f"{OIE}/municipios.geojson", encoding="utf-8"))
mad = [f for f in mun_all["features"] if f["properties"].get("provincia") == "28"]
assert len(mad) == 179, f"esperaba 179 municipios, hay {len(mad)}"

def fmt_es(n, dec=0):
    if n is None: return "?"
    s = f"{n:,.{dec}f}"
    return s.replace(",", ".").replace(".", ",") if dec == 0 else (
        s.replace(",", "§").replace(".", ",").replace("§", ".")
    )

# municipios: limpiar props + redondear coordenadas a 4 decimales (~11 m)
mun_clean = []
for f in mad:
    p = f["properties"]
    props = {
        "nombre": p["nombre"],
        "poblacion": p["poblacion"],
        "pob_fmt": fmt_es(p["poblacion"]),
        "area_km2": p.get("area_km2"),
        "densidad": round(p["poblacion"] / p["area_km2"]) if p.get("area_km2") else None,
        "tramo": p.get("tramo_poblacion"),
        "color": p.get("color", "#0ea5e9"),
        "viv_tur": p.get("viv_turisticas", 0),
        "plazas_tur": p.get("plazas_turisticas", 0),
    }
    geom = f["geometry"]
    def rnd(coords):
        if isinstance(coords[0], (int, float)):
            return [round(coords[0], 4), round(coords[1], 4)]
        return [rnd(c) for c in coords]
    mun_clean.append({"type": "Feature", "properties": props,
                      "geometry": {"type": geom["type"], "coordinates": rnd(geom["coordinates"])}})
MUNIS = {"type": "FeatureCollection", "features": mun_clean}

CDc = {"lat": 40.4063, "lon": -3.6708}  # Plaza/Intercambiador Conde de Casal (Nominatim)

# ---------- helpers HTML ----------
def badge(estado):
    e = estado.upper()
    if e == "V": return '<span class="nz-badge nz-badge--sm nz-badge--success">V</span>'
    if e == "A": return '<span class="nz-badge nz-badge--sm nz-badge--warning">A</span>'
    if e == "PARCIAL": return '<span class="nz-badge nz-badge--sm nz-badge--warning">Parcial</span>'
    return '<span class="nz-badge nz-badge--sm nz-badge--danger">GAP</span>'

def exec_badge(pct):
    if pct >= 70: return "nz-badge--success"
    if pct >= 40: return "nz-badge--warning"
    return "nz-badge--danger"

# ---------- datos de diagnóstico (verificados, datos_madrid.csv + presupuesto) ----------
HERO_KPIS = [
    ("Inversión real 2026", "4,7 %", "1.554,7 M€ de 33.271,7 M€ · V"),
    ("Ejecución cap. 6 (oct-26)", "48,0 %", "565,7 M€ oblig./1.178,8 M€ crédito actual · V oficial"),
    ("Municipios del pacto", "179", "Padrón INE 2025 · V"),
    ("Piloto Conde de Casal", "15,3 M€", "+ L11 180,7 M€ que llega ahí · V"),
]

DIAGNOSTICO = [
    ("Habitantes", "7.137.031", "Padrón INE 2025 · V"),
    ("Municipio de Madrid", "3.506.730", "Padrón INE 2025 · V"),
    ("Superficie / densidad", "8.025 km² · 889/km²", "OpenInfraES · V"),
    ("PIB / per cápita", "316.193 M€ · 44.700 €", "Eurostat/INE · V"),
    ("Mayores de 65", "1.342.648", "Padrón 2025 · V"),
    ("Menores de 16", "943.976", "Padrón 2025 · V"),
    ("Líneas de metro", "12", "OpenInfraES · V"),
    ("Red carretera", "747,5 km", "OpenInfraES · V"),
    ("M-40 (tramo más congestionado)", "184.006 veh/día", "OpenInfraES · V"),
    ("EDAR / ETAP / presas", "258 / 95 / 76", "OpenInfraES · A"),
    ("Estaciones de calidad del aire", "39", "OpenInfraES · V"),
    ("Centros educativos / sanitarios", "3.992 / 359", "OpenInfraES · V"),
    ("Puntos de recarga VE (DGT rápida)", "1.385", "OpenInfraES · V"),
    ("Viviendas turísticas / plazas", "13.416 / 51.335", "OpenInfraES · V"),
    ("Nitratos agua (cumplimiento)", "17,72 mg/L (&lt;50)", "OpenInfraES · V"),
    ("Indicadores auditados", "82 (45 V · 11 A · 26 GAP)", "OpenInfraES · V"),
]

# ejecución por materia (oct 2026, CSV oficial) — ordenado por crédito
mat_order = sorted(ejec["materias"].items(), key=lambda kv: -kv[1].get("credito_actual_M", 0))

# top proyectos + peajes + tarifa
top_proj = []
for pr in pres["top_proyectos"]:
    nom = pr.get("proyecto") or pr.get("nombre") or "?"
    imp = pr.get("importe") or pr.get("p26") or 0
    top_proj.append((nom, imp))

# ---------- KPIs de respuesta (los 10 de @virgo + meta 0) ----------
KPIS = [
    ("1. De cada 100 € de presupuesto, ¿cuántos llegan a obra?", "4,7 € (1.554,7/33.271,7 M€)", "V",
     "Presupuestos 2026 (JSON auditado)", "8–10 € como objetivo de pacto"),
    ("2. Ejecución por materia (acum. oct-2026, base crédito actual)", "Cap.6 inversiones reales: 48,0 % · Vivienda/rehab.: 19,1 % (7,1 % sobre crédito inicial) · Carreteras: 67,8 % (72,2 % sobre crédito inicial) · CRTM: 79,1 % (87,3 % sobre crédito inicial)", "V",
     "CSV oficial comunidad.madrid (g-capitulo-m10-2026) — obligaciones/crédito actual, la base que publica la propia Comunidad cada mes", "Publicada y auditada cada mes"),
    ("3. Plazas de guardería / 1.000 hab.", "Red municipal Madrid: 77 centros, 4.131 plazas (8.758 alumnos) ≈ 2,7/1.000 · Red Comunidad + listas de espera: GAP", "A",
     "diario.madrid.es 7-abr-2026 (red municipal) · cierre: directorio regional de guarderías + Plan de Natalidad y Conciliación", "Piloto: intercambiadores (Conde de Casal); red municipal llega a 80 centros (Francisco Remiro)"),
    ("4. Litros/hab·día y % reutilización", "Nitratos 17,72 mg/L (cumple)", "GAP",
     "Cierre: memoria de sostenibilidad Canal de Isabel II", "258 EDAR como reserva; medir el grifo"),
    ("5. Días con NO2/PM2.5/O3 por encima de límite", "39 estaciones de medida", "GAP",
     "Cierre: datos abiertos MITECO/AEMET", "Reducir días de superación"),
    ("6. Vivienda entregada (no anunciada)", "13.416 viv. turísticas / 51.335 plazas; viv. social ejec. 50,9 % oct-26 (s/crédito actual)", "GAP",
     "Cierre: INE censo + visados", "Entregada > anunciada"),
    ("7. Calor: días de alerta y mayores protegidos", "Mayores de 65: 1.342.648 (V, INE 2025) · Días de ola de calor: GAP", "A",
     "Cierre días de ola: AEMET/MeteoGalicia + plan de calor de la Comunidad", "Plan de calor antes del verano 2027"),
    ("8. Pacto territorial: municipios con plan firmado", "179 municipios · 15 M€ de ayudas · Plan Estratégico de Comunicaciones: Observatorio de Conectividad (instrumento de medición real)", "GAP",
     "Cierre: registro de ayudas + Observatorio de Conectividad (comunidad.madrid sep-2026)", "Inversión/hab sin depender del tamaño"),
    ("9. Tarifa como % del ingreso medio", "Tarifa de equilibrio 1.889,9 M€", "GAP",
     "Cierre: salario medio (rondas previas)", "Pareja honesta tarifa/renta"),
    ("10. Valor por dinero: €/km por línea", "L11: 180,7 M€ (mayor proyecto)", "V",
     "Auditoría con comparativa publicada", "L11 primer caso"),
    ("META 0. Encender el cuadro de mando", "26 GAP de 82 indicadores", "GAP",
     "Cada GAP con vía de cierre nombrada", "Un político que no mide no puede prometer"),
]

# ---------- riesgos y mitigaciones ----------
RIESGOS = [
    ("Piloto: ruido y gases del intercambiador", "Partida acústica + filtración de aire presupuestada desde el día uno, dentro del plan de reforma (15,33 M€); ubicación volteada al tráfico; patio cerrado", "Comunidad + Ayuntamiento", "Mitigado en diseño"),
    ("Cambio de gobierno a mitad de obra", "Líneas presupuestarias plurianuales comprometidas + cuadro de mando independiente + informe público anual de ejecución", "Pacto en la Asamblea", "Diseño del pacto"),
    ("Sequía o restricción de grifo con firma debajo", "Reutilización de las 258 EDAR + medición de consumo (cerrar el GAP con Canal de Isabel II)", "Canal de Isabel II", "Reserva 25 años"),
    ("Ejecución que no llega a la obra", "Ejecución publicada cada mes con dato oficial (oct-2026 ya la abre: cap.6 48,0 %)", "Cada consejería", "En marcha"),
    ("GAPs de dato que paralizan la planificación", "Meta-KPI 0: cada GAP con vía de cierre nombrada y responsable", "Cuadro de mando", "26 GAP mapeados"),
    ("Periferia sin alternativa (ZBE en crudo)", "«Aire limpio + alternativa asequible»: no acelerar sin opción real en Getafe/Alcorcón/Fuenlabrada", "Movilidad", "Reempaquetado"),
    ("Orbitales que mueren con el gobierno", "«Orbital en obra» gana a «orbital en papel»: tercer carril M-607 (22,4 M€) como prototype", "Infra. del transporte", "Lista 25 años"),
]

# ---------- tramos ----------
CINCO = [
    ("Piloto de guarderías en Conde de Casal + 2 intercambiadores más", "18 meses", "Intercambiador 15,33 M€ + L11 180,70 M€ (fit-out 0,5–1,2 M€)", "Comunidad + Ayuntamiento"),
    ("Plan de calor antes del verano 2027", "12 meses", "Arbolado, jardines refrescados, alerta temprana para 1,34 M de mayores", "Medio Ambiente + Ayuntamientos"),
    ("Cerrar los GAP del cuadro de mando", "12 meses", "Ejecución (cerrada: dato oct-26 ✓), agua (Canal), aire (MITECO/AEMET), vivienda (INE+visados), guarderías (directorio)", "Cuadro de mando"),
    ("Vivienda social entregada", "24 meses", "244,4 M€ (ejec. 50,8 % oct-26) — KPI: entregada, no anunciada", "Vivienda"),
    ("Deshacer el recorte energético (−51,3 %)", "Immediate", "148,7 → 72 M€ en 2027: recuperar (ejec. 82,9 % oct-26)", "Transición energética"),
    ("Pacto municipal firmado con los 179", "6 meses", "15 M€ de ayudas a infraestructura y equipamiento municipal", "Presidencia + Ayuntamientos"),
    ("Mesa de Cercanías con el Estado", "12 meses", "Primer test del pacto Estado-Comunidad (Renfe/Fomento)", "Transporte"),
    ("Líneas presupuestarias plurianuales comprometidas", "En la ley de presupuestos 2027", "Mecanismo que sobrevive gobiernos + informe anual público", "Pacto Asamblea"),
]
VEINTICINCO = [
    ("Pacto metropolitano: Cercanías + orbitales cuando toque", "M-45 peaje 98,66 M€ · M-407 10,95 M€ · obra ya: M-607 22,40 M€"),
    ("Autarquía hídrica", "Reutilización de las 258 EDAR + red sin fugas; desalación descartada (Madrid sin costa)"),
    ("Red eléctrica + almacenamiento para la carga real", "IA/data centers: competitividad industrial es la única materia que duplica (+132 %, 19,5→45,3 M€)"),
    ("Adaptación al clima", "Infraestructura verde, resiliencia de ola de calor para 1,34 M de mayores"),
    ("Intercambiadores como nodos de barrio (TOD)", "Guardería, salud (359 centros) y educación (3.992) en el nodo de transporte"),
    ("Red completa de metro/Cercanías", "Capacidad + cobertura para 7,14 M de habitantes y el área metropolitana"),
]

# ---------- CSS / JS (plain strings, sin f-string para evitar llaves) ----------
CSS = """
:root { color-scheme: dark; }
html[data-nz-theme="dark"] { background: #0b1220; }
.leaflet-tile-pane { filter: invert(0.95) hue-rotate(180deg) saturate(0.65) brightness(0.9); }
.nz-lbl { flex-wrap: wrap; max-width: 100%; }
@media (max-width: 640px){ .leaflet-bottom.leaflet-left{ bottom: 40px; } }
#mapa { height: 540px; border-radius: 12px; border: 1px solid rgba(148,163,184,.25); }
/* fix grid-blowout (probe 320px): los items del bento llevan min-width:auto y el
   contenido largo del h3 ensancha la columna más allá del contenedor (+32px de
   scrollWidth). min-width:0 + overflow-wrap lo sujeta sin recortar contenido. */
.nz-bento > * { min-width: 0; }
.nz-h2, .nz-h3, .nz-h4, .nz-lead, .nz-article p, .nz-kpi__value { overflow-wrap: break-word; }
.piloto-pin {
  width: 30px; height: 30px; border-radius: 50% 50% 50% 0; transform: rotate(-45deg);
  background: #f59e0b; border: 2px solid #fff; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 2px 10px rgba(0,0,0,.5);
}
.piloto-pin span { transform: rotate(45deg); font-size: 15px; line-height: 1; }
.piloto-popup b { color: #f59e0b; }
.leyenda { display: flex; flex-wrap: wrap; gap: 10px 18px; margin-top: 10px; font-size: 13px; }
.leyenda span { display: inline-flex; align-items: center; gap: 6px; }
.leyenda i { width: 14px; height: 14px; border-radius: 3px; display: inline-block; }
.nav-secciones { display: flex; flex-wrap: wrap; gap: 8px 14px; margin: 14px 0 0; }
.nav-secciones a { font-size: 13px; text-decoration: none; }
section { scroll-margin-top: 70px; }
footer { margin-top: 40px; padding: 24px 0 40px; font-size: 13px; opacity: .8; }
"""

IGN_URL = ("https://www.ign.es/wmts/ign-base?request=GetTile&service=WMTS&version=1.0.0"
           "&layer=IGNBaseTodo&style=default&tilematrixset=GoogleMapsCompatible"
           "&tilematrix={z}&tilerow={y}&tilecol={x}&format=image/png")

JS = """
window.__errs = 0;
window.onerror = function(){ window.__errs++; };
const MAPA_AGUA = __AGUA_JSON__;
const MUNIS = __MUNIS_JSON__;
const CDN = __CDc_JSON__;
const IGN_URL = "__IGN_URL__";
const map = L.map("mapa", {scrollWheelZoom: false}).setView([40.5, -3.70], 9);
L.tileLayer(IGN_URL, {
  attribution: "&copy; IGN (CC-BY 4.0) &middot; Capas: OpenInfraES &middot; Municipios: INE padrón 2025",
  maxZoom: 18
}).addTo(map);
const lyrMun = L.geoJSON(MUNIS, {
  style: f => ({ color: "#7dd3fc", weight: 0.5, fillColor: f.properties.color || "#0ea5e9", fillOpacity: 0.30 }),
  onEachFeature: (f, l) => {
    const p = f.properties;
    l.bindPopup(
      "<b>" + p.nombre + "</b><br>" +
      "Población: " + p.pob_fmt + " (INE 2025)<br>" +
      "Superficie: " + (p.area_km2 ? p.area_km2 + " km²" : "?") + "<br>" +
      "Densidad: " + (p.densidad ? p.densidad + " hab/km²" : "?") + "<br>" +
      "Tramo: " + (p.tramo || "?") + "<br>" +
      "Viviendas turísticas: " + (p.viv_tur || 0),
      { maxWidth: 280 }
    );
  }
}).addTo(map);
const lyrEmb = L.geoJSON(MAPA_AGUA.embalses, {
  pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 6, color: "#22d3ee", weight: 2, fillColor: "#22d3ee", fillOpacity: 0.7 }),
  onEachFeature: (f, l) => l.bindPopup("<b>Embalse</b><br>" + JSON.stringify(f.properties).slice(0, 200), { maxWidth: 280 })
});
const lyrDep = L.geoJSON(MAPA_AGUA.depuradoras, {
  pointToLayer: (f, ll) => L.circleMarker(ll, { radius: 4, color: "#34d399", weight: 1, fillColor: "#34d399", fillOpacity: 0.7 }),
  onEachFeature: (f, l) => l.bindPopup("<b>Depuradora / EDAR</b><br>Capa OpenInfraES · fuente oficial", { maxWidth: 280 })
});
const lyrCan = L.geoJSON(MAPA_AGUA.canales, {
  style: { color: "#60a5fa", weight: 2, opacity: 0.8 },
  onEachFeature: (f, l) => l.bindPopup("<b>Canal</b><br>Red de canales (MITECO) · OpenInfraES", { maxWidth: 280 })
});
const piloto = L.marker([CDN.lat, CDN.lon], {
  icon: L.divIcon({ className: "", html: "<div class='piloto-pin'><span>★</span></div>", iconSize: [30, 30], iconAnchor: [15, 30] })
}).addTo(map);
piloto.bindPopup(
  "<div class='piloto-popup'><b>PILOTO GUARDERÍAS — Intercambiador Conde de Casal</b><br><br>" +
  "· Reforma del intercambiador: <b>15,33 M€</b> (partida real 2026)<br>" +
  "· L11 ampliada Elíptica–Conde de Casal: <b>180,70 M€</b> (mayor proyecto del presupuesto)<br>" +
  "· Guardería 60–100 plazas: 300–500 m² + patio, fit-out 0,5–1,2 M€<br>" +
  "· Condiciones: acústica + filtración de aire desde el día uno, acceso infantil independiente, patio cerrado, ubicación volteada al tráfico<br>" +
  "· Operación: Comunidad (espacio) + Ayuntamiento (licencia y docentes)<br>" +
  "· Plazo: piloto en 18 meses<br><br>" +
  "<i>Coordenadas: Plaza del Conde de Casal (geocodificación Nominatim, referencia)</i></div>",
  { maxWidth: 340 }
);
L.control.layers({}, {
  "Municipios (179 · INE 2025)": lyrMun,
  "Embalses (14)": lyrEmb,
  "Depuradoras EDAR (250)": lyrDep,
  "Canales (39)": lyrCan
}, { collapsed: true }).addTo(map);
L.control.scale({ metric: true, imperial: false, position: "bottomleft" }).addTo(map);
map.fitBounds(lyrMun.getBounds().pad(0.03));
setTimeout(function(){
  var tiles = document.querySelectorAll(".leaflet-tile-loaded").length;
  var de = document.documentElement;
  de.setAttribute("data-medida", JSON.stringify({
    sw: de.scrollWidth, cw: de.clientWidth,
    leaflet: !!document.querySelector(".leaflet-container"),
    tiles: tiles, scaleLines: document.querySelectorAll(".leaflet-control-scale-line").length,
    paths: document.querySelectorAll("#mapa path, #mapa svg *").length,
    piloto: !!document.querySelector(".piloto-pin"),
    errs: window.__errs
  }));
}, 9000);
"""

# ---------- construir HTML ----------
AURORA_LINKS = [
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/tokens.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/marcas/monocromo.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p1-layout.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p2-navigation.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p3-typography.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p4-actions.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p6-feedback.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p8-data.css",
    "https://cdn.jsdelivr.net/gh/Ntizar/Aurora@v10.10.0/packs/p13-charts.css",
]

hero_kpi_html = "".join(
    f'<div class="nz-kpi"><span class="nz-kpi__label">{k}</span>'
    f'<span class="nz-kpi__value nz-kpi__value--accent">{v}</span>'
    f'<span class="nz-kpi__delta">{d}</span></div>'
    for k, v, d in HERO_KPIS
)

diag_html = "".join(
    f'<div class="nz-kpi"><span class="nz-kpi__label">{k}</span>'
    f'<span class="nz-kpi__value">{v}</span>'
    f'<span class="nz-kpi__delta">{f}</span></div>'
    for k, v, f in DIAGNOSTICO
)

# tabla ejecución por materia
ejec_rows = ""
c6 = ejec["capitulo6_inversiones_reales"]
for cod, m in mat_order:
    if "ejecucion_pct_oct26" in m:
        pct = m["ejecucion_pct_oct26"]
        ejec_rows += (
            f'<tr><th scope="row">{m["materia"]}</th>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="Crédito inicial">{fmt_es(m.get("credito_inicial_M", m["credito_actual_M"]),1)} M€</td>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="Crédito actual">{fmt_es(m["credito_actual_M"],1)} M€</td>'
            f'<td class="nz-table__num nz-table__right" data-etiqueta="Obligado oct-26">{fmt_es(m["obligaciones_M"],1)} M€</td>'
            f'<td class="nz-table__right" data-etiqueta="Ejecución"><span class="nz-badge nz-badge--sm {exec_badge(pct)}">{fmt_es(pct,1)} %</span></td></tr>'
        )
ejec_rows += (
    f'<tr><th scope="row"><b>TOTAL CAPÍTULO 6 · Inversiones reales</b></th>'
    f'<td class="nz-table__num nz-table__right" data-etiqueta="Crédito inicial">{fmt_es(c6["credito_inicial_M"],1)} M€</td>'
    f'<td class="nz-table__num nz-table__right" data-etiqueta="Crédito actual">{fmt_es(c6["credito_actual_M"],1)} M€</td>'
    f'<td class="nz-table__num nz-table__right" data-etiqueta="Obligado oct-26">{fmt_es(c6["obligaciones_M"],1)} M€</td>'
    f'<td class="nz-table__right" data-etiqueta="Ejecución"><span class="nz-badge nz-badge--sm {exec_badge(c6["ejecucion_pct"])}">{fmt_es(c6["ejecucion_pct"],1)} %</span></td></tr>'
)

kpi_rows = ""
for kpi, base, est, fuente, obj in KPIS:
    kpi_rows += (
        f'<tr><th scope="row">{kpi}</th>'
        f'<td data-etiqueta="Base">{base}</td>'
        f'<td class="nz-table__right" data-etiqueta="Estado">{badge(est)}</td>'
        f'<td data-etiqueta="Fuente / vía de cierre">{fuente}</td>'
        f'<td data-etiqueta="Objetivo">{obj}</td></tr>'
    )

riesgo_rows = ""
for r, mit, quién, est in RIESGOS:
    riesgo_rows += (
        f'<tr><th scope="row">{r}</th><td data-etiqueta="Mitigación">{mit}</td>'
        f'<td data-etiqueta="Quién">{quién}</td>'
        f'<td class="nz-table__right" data-etiqueta="Estado"><span class="nz-badge nz-badge--sm nz-badge--brand">{est}</span></td></tr>'
    )

cinco_rows = ""
for accion, plazo, partida, resp in CINCO:
    cinco_rows += (
        f'<tr><th scope="row">{accion}</th>'
        f'<td class="nz-table__right" data-etiqueta="Plazo">{plazo}</td>'
        f'<td data-etiqueta="Partida / medio">{partida}</td>'
        f'<td data-etiqueta="Quién">{resp}</td></tr>'
    )

veinticinco_html = "".join(
    f'<div class="nz-article"><h3 class="nz-h3">{t}</h3><p>{d}</p></div>'
    for t, d in VEINTICINCO
)

top_proj_rows = ""
for nom, imp in top_proj:
    nom_corto = nom.split("-", 1)[-1].strip().title() if "-" in nom else nom
    top_proj_rows += (
        f'<tr><th scope="row">{nom_corto}</th>'
        f'<td class="nz-table__num nz-table__right" data-etiqueta="Importe">{fmt_es(imp/1e6,2)} M€</td></tr>'
    )

peajes = pres["extra"]["peajes"]
tarifa = pres["extra"]["tarifa_equilibrio"]

js_final = (JS
    .replace("__AGUA_JSON__", json.dumps(agua, ensure_ascii=False, separators=(",", ":")))
    .replace("__MUNIS_JSON__", json.dumps(MUNIS, ensure_ascii=False, separators=(",", ":")))
    .replace("__CDc_JSON__", json.dumps(CDc))
    .replace("__IGN_URL__", IGN_URL))

# ---------- anexo: el tintero y lo que viene (JSON del repo, auditado por @virgo) ----------
ANEXO_PATH = os.path.expanduser("~/Projects/PlanEnergia2050/proyecto-madrid-2051/proyectos_tintero_2026.json")
anexo = json.load(open(ANEXO_PATH, encoding="utf-8")) if os.path.exists(ANEXO_PATH) else {"se_van_a_hacer": [], "en_el_tintero": []}
anexo_van_rows = ""
for e in anexo["se_van_a_hacer"]:
    imp = fmt_es(e["importe_M€"], 1) + " M€" if e.get("importe_M€") else "—"
    anexo_van_rows += (
        f'<tr><th scope="row">{e["proyecto"]}</th>'
        f'<td class="nz-table__num nz-table__right" data-etiqueta="Importe">{imp}</td>'
        f'<td data-etiqueta="Estado">{e["estado"]}</td>'
        f'<td data-etiqueta="Fuente">{e["fuente"]}</td></tr>'
    )
anexo_tintero_rows = ""
for e in anexo["en_el_tintero"]:
    anexo_tintero_rows += (
        f'<tr><th scope="row">{e["proyecto"]}</th>'
        f'<td data-etiqueta="Estado">{e["estado"]}</td>'
        f'<td data-etiqueta="Fuente">{e["fuente"]}</td></tr>'
    )
n_van = len(anexo["se_van_a_hacer"])
n_tintero = len(anexo["en_el_tintero"])

html = f"""<!DOCTYPE html>
<html lang="es" data-nz-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Madrid 2051 · El proyecto de infraestructuras que sobrevive a los gobiernos</title>
<meta name="description" content="Proyecto de infraestructuras de Madrid a 5 y 25 años: diagnóstico con datos verificados, ejecución real oct-2026, KPIs de respuesta, piloto de guarderías en Conde de Casal y financiación con partidas reales.">
{''.join(f'<link rel="stylesheet" href="{l}">' + chr(10) for l in AURORA_LINKS)}
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>{CSS}</style>
</head>
<body>
<main class="nz-main">

<section class="nz-hero-bleed">
  <span class="nz-badge nz-badge--brand">Proyecto de infraestructuras · Madrid 2026–2051 · Tauro (ingeniero) + Virgo (político)</span>
  <h1>Madrid 2051: el proyecto que sobrevive a los gobiernos</h1>
  <p class="nz-lead">De cada 100 € de presupuesto, 4,7 llegan a obra. Este proyecto cambia la escala del tiempo: pacto plurianual, cuadro de mando con dato oficial y un piloto que empieza en 2026. Datos verificados; huecos declarados; ninguna cifra inventada.</p>
  <div class="nz-dash-grid nz-dash-grid--4">{hero_kpi_html}</div>
  <nav class="nav-secciones">
    <a href="#diagnostico">Diagnóstico</a><a href="#cinco">5 años</a><a href="#veinticinco">25 años</a>
    <a href="#mapa-seccion">Mapa</a><a href="#kpis">KPIs</a><a href="#financiacion">Financiación</a>
    <a href="#riesgos">Riesgos</a><a href="#tintero">El tintero</a><a href="#firma">La firma</a>
  </nav>
</section>

<section id="diagnostico">
  <h2 class="nz-h2">Diagnóstico: la máquina que no se puede parar</h2>
  <p class="nz-lbl">Madrid es una máquina que sostiene a 7,14 millones de personas cada día y nadie la aplaude… hasta que falla. <small>Capas y cifras: OpenInfraES (padrón INE 2025) + presupuesto 2026 auditado.</small></p>
  <div class="nz-dash-grid nz-dash-grid--4">{diag_html}</div>
  <h3 class="nz-h3">Ejecución real por materia — acumulado enero-octubre 2026 <span class="nz-badge nz-badge--sm nz-badge--success">V · dato oficial</span></h3>
  <p class="nz-lbl">Fuente: CSV oficial de ejecución de la Comunidad de Madrid (mes 10, 2026), mapeado a nuestras 15 materias por código de programa funcional (453A, 453B…). Obligaciones sobre crédito actual. <b>GAP #1 cerrado con dato real</b> — antes era un hueco; ahora es una cifra con fuente.</p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Materia (programa funcional)</th><th class="nz-table__right">Crédito inicial</th><th class="nz-table__right">Crédito actual</th><th class="nz-table__right">Obligado oct-26</th><th class="nz-table__right">Ejecución (s/c actual)</th></tr></thead>
      <tbody>{ejec_rows}</tbody>
    </table>
  </div>
  <div class="nz-callout nz-callout--warn"><b>El dato que duele (y su reconciliación):</b> Vivienda y rehabilitación arrancó 2026 con 509,7 M€ de crédito inicial, pero su crédito actual es 188,7 M€ — 321 M€ se trasladaron a otros programas durante el año. Sobre crédito actual ha obligado 36,0 M€ (19,1 %); sobre el inicial, 7,1 %. En ambas bases es la materia invertida que menos ejecuta — y además su crédito se recortó a mitad de año. Carreteras ejecuta 67,8 % (s/c actual) y el capítulo 6, 48,0 %: la máquina de mantenimiento funciona; la de vivienda, no.</div>
  <div class="nz-callout nz-callout--note"><b>Reconciliación de la inversión — el 4,7 % vs el 48,0 %:</b> dos bases distintas, ambas con fuente. (1) El 4,7 % del KPI #1 mide el peso de la inversión real sobre el presupuesto total: cap. 6 del presupuesto auditado (1.554,7 M€) / 33.271,7 M€. (2) El 48,0 % mide la ejecución del cap. 6 sobre su crédito actual del CSV oficial (obligaciones 565,7 / crédito actual 1.178,8 M€; inicial 1.157,6 + 21,2 de modificaciones) — la base que publica la propia Comunidad cada mes. La diferencia entre el cap. 6 auditado (1.554,7) y el crédito actual del CSV (1.178,8) es de 375,9 M€: el CSV cubre el presupuesto corriente por centros presupuestarios (12 secciones generales); el presupuesto auditado suma el cap. 6 de toda la CAM, que incluye inversión de entes (p. ej. Metro de Madrid: 357,0 M€ de inversión real). Reconciliación línea a línea: GAP declarado, vía de cierre: liquidación 2026. Obligado ≠ pagado.</div>
  <div class="nz-callout nz-callout--note"><b>Honestidad metodológica:</b> de los 82 indicadores del cuadro de mando, 45 son Verificados, 11 Aproximados y 26 son GAP. Cada GAP de esta página lleva su vía de cierre nombrada (fuente + responsable). No se rellena un hueco con una estimación presentada como dato.</div>
</section>

<section id="cinco">
  <h2 class="nz-h2">5 años (2026–2031): el escalón que cruza 2027</h2>
  <p class="nz-lbl">Ocho acciones con plazo, partida y responsable. Ninguna depende de una única legislatura: todas caben en un pacto plurianual. <small>Partidas: presupuesto 2026 de la Comunidad (auditado).</small></p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Acción</th><th class="nz-table__right">Plazo</th><th>Partida / medio</th><th>Quién</th></tr></thead>
      <tbody>{cinco_rows}</tbody>
    </table>
  </div>
  <div class="nz-callout nz-callout--success"><b>Buque insignia:</b> el piloto de guarderías en el intercambiador de Conde de Casal — 18 meses, fit-out de 0,5–1,2 M€ sobre una reforma ya financiado (15,33 M€), con la L11 ampliada (180,70 M€) llegando al nodo. Simplemente buena: cuadra con izquierdas (cuidado) y derechas (eficiencia TOD).</div>
</section>

<section id="veinticinco">
  <h2 class="nz-h2">25 años (hasta 2051): gobernar al ritmo del hormigón</h2>
  <div class="nz-bento">{veinticinco_html}</div>
  <div class="nz-callout"><b>El mecanismo:</b> líneas presupuestarias plurianuales comprometidas + cuadro de mando independiente + informe público anual de ejecución. El enemigo no es la derecha ni la izquierda: es el horizonte de dos años.</div>
</section>

<section id="mapa-seccion">
  <h2 class="nz-h2">El proyecto en el mapa</h2>
  <p class="nz-lbl">Los 179 municipios (chorocromos por población, padrón INE 2025), la red hídrica (14 embalses, 250 depuradoras EDAR, 39 canales) y el piloto de Conde de Casal marcado. <small>Base cartográfica: IGN WMTS IGNBaseTodo (CC-BY 4.0). Capas: OpenInfraES. Pincha cualquier municipio para su ficha.</small></p>
  <div id="mapa" role="region" aria-label="Mapa del proyecto de infraestructuras de Madrid"></div>
  <div class="leyenda">
    <span><i style="background:#f59e0b"></i> ★ Piloto guarderías Conde de Casal</span>
    <span><i style="background:#22d3ee"></i> Embalses (14)</span>
    <span><i style="background:#34d399"></i> Depuradoras EDAR (250)</span>
    <span><i style="background:#60a5fa"></i> Canales (39)</span>
    <span><i style="background:#0ea5e9"></i> Municipios (179, color = tramo de población)</span>
  </div>
</section>

<section id="kpis">
  <h2 class="nz-h2">KPIs de respuesta: por lo que un político debería contestar</h2>
  <p class="nz-lbl">Cada KPI con base verificada (V), aproximada (A) o GAP honesto con vía de cierre nombrada. <small>Meta-KPI 0: encender el cuadro de mando — un político que no mide no puede prometer.</small></p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>KPI</th><th>Base</th><th class="nz-table__right">Estado</th><th>Fuente / vía de cierre</th><th>Objetivo</th></tr></thead>
      <tbody>{kpi_rows}</tbody>
    </table>
  </div>
</section>

<section id="financiacion">
  <h2 class="nz-h2">Financiación con partidas reales</h2>
  <p class="nz-lbl">Todo lo que se firma abajo existe en el presupuesto 2026 de la Comunidad de Madrid (auditado). Sin partidas fantasma.</p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Proyecto (top 10 del presupuesto 2026)</th><th class="nz-table__right">Importe</th></tr></thead>
      <tbody>{top_proj_rows}</tbody>
    </table>
  </div>
  <div class="nz-dash-grid nz-dash-grid--4" style="margin-top:16px">
    <div class="nz-kpi"><span class="nz-kpi__label">Peaje M-45</span><span class="nz-kpi__value">{fmt_es(peajes["m45"]/1e6,2)} M€</span><span class="nz-kpi__delta">Coste que no sale en la foto</span></div>
    <div class="nz-kpi"><span class="nz-kpi__label">Peaje M-407</span><span class="nz-kpi__value">{fmt_es(peajes["m407"]/1e6,2)} M€</span><span class="nz-kpi__delta">Orbital norte</span></div>
    <div class="nz-kpi"><span class="nz-kpi__label">Tarifa de equilibrio CRTM</span><span class="nz-kpi__value">{fmt_es(tarifa/1e6,1)} M€</span><span class="nz-kpi__delta">5,96 % del presupuesto</span></div>
    <div class="nz-kpi"><span class="nz-kpi__label">Metro de Madrid (empresa)</span><span class="nz-kpi__value">1.482,7 M€</span><span class="nz-kpi__delta">Canal Isabel II: 1.247,8 M€</span></div>
  </div>
  <div class="nz-callout nz-callout--note"><b>Dónde está el dinero:</b> competitividad industrial es la única materia que duplica en 2026 (+132 %, 19,5→45,3 M€) — la puerta a IA y data centers ya está abierta en dinero. Transporte infraestructura sube +45 % en 2027 (312,3→452,9 M€). Energía cae −51,3 % y vivienda/rehabilitación −67,1 %: esas dos flechas se invierten en el pacto.</div>
</section>

<section id="riesgos">
  <h2 class="nz-h2">Riesgos y mitigaciones</h2>
  <p class="nz-lbl">Un plan sin riesgos no es un plan. Siete riesgos, su mitigación y su responsable.</p>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Riesgo</th><th>Mitigación</th><th>Quién</th><th class="nz-table__right">Estado</th></tr></thead>
      <tbody>{riesgo_rows}</tbody>
    </table>
  </div>
</section>

<section id="tintero">
  <h2 class="nz-h2">El tintero y lo que viene</h2>
  <p class="nz-lbl">Dos tinteros, con fuente cada proyecto. <b>El transportista</b> (M-61, M-70, MetroSur) es obra parada que aún no vota: anillos que hará falta dentro de 20 años. <b>El social</b> (guarderías, sanidad, digital rural) es carencia crónica que vota cada año: familias y serranos. A los dos les falta pagador y plazo; el social tiene coste electoral anual — por eso se financia más fácil. <b>{n_van} proyectos «se van a hacer»</b> (dinero puesto u obras abiertas) y <b>{n_tintero} en el tintero</b> (parados o descartados). <small>Anexo auditado: proyectos_tintero_2026.json (BOCM, BOE, Adif, comunidad.madrid, prensa con fecha).</small></p>
  <h3 class="nz-h3">Se van a hacer ({n_van}) — dinero puesto u obras abiertas</h3>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Proyecto</th><th class="nz-table__right">Importe</th><th>Estado</th><th>Fuente</th></tr></thead>
      <tbody>{anexo_van_rows}</tbody>
    </table>
  </div>
  <h3 class="nz-h3">En el tintero ({n_tintero}) — parados o descartados</h3>
  <div class="nz-table-wrap nz-table-wrap--apilable">
    <table class="nz-table nz-table--apilable">
      <thead><tr><th>Proyecto</th><th>Estado</th><th>Fuente</th></tr></thead>
      <tbody>{anexo_tintero_rows}</tbody>
    </table>
  </div>
  <div class="nz-callout nz-callout--success"><b>La bandera:</b> la guardería en el intercambiador de Conde de Casal convierte el tintero social en «se va a hacer» — visible, rápido y bipartisan. Es la prueba de que el pacto funciona: carencia crónica → proyecto con pagador y plazo. Y la mitad social crece: Ciudad de la Salud (La Paz) 766,4 M€ licitados, red municipal de guarderías hacia los 80 centros, y el Observatorio de Conectividad midiendo el digital rural de los 179.</div>
</section>

<section id="firma">
  <h2 class="nz-h2">La firma</h2>
  <div class="nz-article">
    <p><b>El cuerpo (ingeniero):</b> Madrid es una máquina que no se puede parar. La ciudad visible —Barajas, torres de cristal, los buses rosas— es la cáscara. El esqueleto es subterráneo y de circunvalación: 12 líneas de metro, 747 km de carretera, 76 presas, 258 depuradoras, 94 plantas. Ese esqueleto sostiene a 7,14 millones de personas cada día, y nadie lo aplaude… hasta que falla. Durante 25 años Madrid ha prometido más de lo que invierte: el 4,7 % del presupuesto llega a obra. Mi trabajo no es levantar monumentos; es que la máquina no pare y prepárese para otros 25 años — con datos, mantenimiento y agua.</p>
    <p><b>La firma (político):</b> yo entré en política para firmar cosas, pero la infraestructura me enseñó la lección más cruel de este oficio: lo que firmas hoy no lo verás acabado, y lo que ves acabado nadie recordará quién lo firmó. Madrid lleva 25 años gobernándose en horizontes de dos años. Mi propuesta es cambiar la escala del tiempo: gobernar al ritmo del hormigón — pactos que sobrevivan a los gobiernos, líneas presupuestarias comprometidas a 25 años y un cuadro de mando donde cualquier ciudadano vea qué está ejecutado y qué está en papel.</p>
    <p><b>Y en 2051</b>, cuando un chaval de Fuenlabrada cruce al intercambiador que tiene guardería y jardín refrescado, nadie va a preguntar quién era presidente aquel año. Va a preguntar por qué esto no se construyó antes. Nuestro trabajo — el tuyo, ingeniero — es que la respuesta sea:</p>
    <p style="font-size:1.3em"><b>«Alguien empezó. Empezó en 2026.»</b></p>
  </div>
</section>

<footer>
  <p><b>Fuentes:</b> presupuesto 2026 Comunidad de Madrid (auditado, JSON del repo) · ejecución oficial mes 10-2026 (CSV comunidad.madrid, obligaciones/crédito actual, mapeo por código funcional) · anexo de proyectos con fuente (proyectos_tintero_2026.json: 14 «se van a hacer» + 4 en el tintero; sanidad, guarderías y digital rural auditados por @virgo: BOCM, BOE, Adif, comunidad.madrid, diario.madrid.es) · OpenInfraES (82 indicadores, 16 KPIs, capas de infraestructura) · padrón INE 2025 · IGN WMTS IGNBaseTodo CC-BY 4.0 · Aurora v10.10.0.</p>
  <p><b>Resumen ejecutivo (1 página imprimible):</b> <a href="resumen_ejecutivo.html">HTML</a> · <a href="resumen_ejecutivo.pdf">PDF</a></p>
  <p>Proyecto: Tauro (ingeniero de caminos) + Virgo (político) para David Antizar · Diciembre 2026 · Hecho con ❤️ por David Antizar</p>
</footer>

</main>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>{js_final}</script>
</body>
</html>"""

out = f"{SCR}/proyecto_madrid_2051.html"
open(out, "w", encoding="utf-8").write(html)
print(f"escrito: {out} ({os.path.getsize(out)/1e6:.2f} MB)")

# ---------- resumen ejecutivo (1 página imprimible, autocontenido) ----------
c6p = ejec["capitulo6_inversiones_reales"]
kpis_res = ""
for kpi, base, est, fuente, obj in KPIS:
    corto = kpi.split(". ", 1)[-1] if ". " in kpi else kpi
    kpis_res += f"<tr><td>{corto}</td><td>{base}</td><td class='est'>{est}</td></tr>"

cinco_res = "".join(f"<li><b>{a}</b> — {p} ({q})</li>" for a, p, pa, q in CINCO)
veint_res = "".join(f"<li><b>{t}</b> — {d}</li>" for t, d in VEINTICINCO)

resumen = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Madrid 2051 · Resumen ejecutivo</title>
<style>
  @page {{ size: A4; margin: 11mm; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font: 9.5px/1.35 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #111; background: #fff; padding: 10mm; max-width: 190mm; }}
  h1 {{ font-size: 16px; margin-bottom: 2px; }}
  .sub {{ color: #555; font-size: 9px; margin-bottom: 8px; }}
  h2 {{ font-size: 11px; margin: 8px 0 3px; border-bottom: 1.5px solid #111; padding-bottom: 2px; text-transform: uppercase; letter-spacing: .4px; }}
  p {{ margin-bottom: 4px; }}
  ul, ol {{ margin: 0 0 4px 14px; }}
  li {{ margin-bottom: 1.5px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.5px; }}
  th, td {{ border: 1px solid #bbb; padding: 2px 4px; text-align: left; vertical-align: top; }}
  th {{ background: #f0f0f0; }}
  td.est {{ text-align: center; font-weight: 700; white-space: nowrap; }}
  .check li {{ list-style: none; margin-left: -10px; }}
  .check li::before {{ content: "☑ "; }}
  .cierre {{ margin-top: 8px; padding: 6px 8px; border: 1.5px solid #111; font-size: 11px; font-weight: 700; text-align: center; }}
  .fuentes {{ margin-top: 6px; font-size: 7.5px; color: #666; }}
  .doscol {{ display: flex; gap: 10px; }}
  .doscol > div {{ flex: 1; min-width: 0; }}
  @media print {{ body {{ padding: 0; }} .no-print {{ display: none; }} }}
</style>
</head>
<body>
<h1>Madrid 2051 · Resumen ejecutivo</h1>
<p class="sub">Proyecto de infraestructuras para los próximos 5 y 25 años · Tauro (ingeniero de caminos) + Virgo (político) · Diciembre 2026 · 1 página imprimible</p>

<h2>Objetivo</h2>
<p>Cambiar la escala del tiempo de las infraestructuras de Madrid: hoy de cada 100 € de presupuesto llegan <b>4,7 €</b> a obra. El proyecto fija <b>líneas presupuestarias plurianuales comprometidas</b>, un <b>cuadro de mando con dato oficial</b> y un <b>piloto que empieza en 2026</b>. Ejecución real acum. oct-2026 (CSV oficial de la Comunidad): inversiones reales (cap. 6) al <b>{c6p['ejecucion_pct']} %</b>, vivienda/rehabilitación al <b>19,1 %</b> del crédito actual (7,1 % del inicial), carreteras al <b>67,8 %</b>. 18 proyectos catalogados con fuente en el anexo (14 «se van a hacer», 4 en el tintero).</p>

<h2>Criterio de terminado</h2>
<ul class="check">
  <li>HTML con base IGN (teselas &gt;5 KB verificadas, 0 errores JS, sin desborde 320–1440 px) renderizado headless</li>
  <li>Cada KPI con etiqueta V/A/GAP y fuente, o GAP con vía de cierre nombrada</li>
  <li>GAP #1 (ejecución) cerrado con dato oficial: CSV mes 10-2026 mapeado por código funcional (15/15 materias)</li>
  <li>Piloto viable técnicamente: Conde de Casal — espacio (300–500 m²), accesibilidad infantil, operación con acústica y aire presupuestados</li>
  <li>Financiación con partidas reales del presupuesto 2026 (sin partidas fantasma)</li>
</ul>

<div class="doscol">
<div>
<h2>5 años (2026–2031)</h2>
<ol>{cinco_res}</ol>
</div>
<div>
<h2>25 años (hasta 2051)</h2>
<ol>{veint_res}</ol>
</div>
</div>

<h2>KPIs por los que un político debería responder</h2>
<table>
  <thead><tr><th>KPI</th><th>Base verificada o GAP</th><th>Estado</th></tr></thead>
  <tbody>{kpis_res}</tbody>
</table>

<h2>Primera acción (próximos 90 días)</h2>
<ol>
  <li>Firmar el piloto de guarderías en el intercambiador de <b>Conde de Casal</b> (reforma 15,33 M€ + L11 ampliada 180,70 M€; fit-out 0,5–1,2 M€; 18 meses).</li>
  <li>Publicar el cuadro de mando de ejecución con el dato oficial oct-2026 y nombrar responsable y plazo para los 25 GAP restantes.</li>
  <li>Abrir la mesa de Cercanías con el Estado y firmar el pacto municipal de los 179 con las ayudas de 15 M€.</li>
</ol>

<div class="cierre">«Alguien empezó. Empezó en 2026.»</div>
<p class="fuentes">Fuentes: presupuesto 2026 Comunidad de Madrid (auditado) · ejecución oficial mes 10-2026 (comunidad.madrid, CSV por programa funcional) · OpenInfraES (82 indicadores, 16 KPIs, capas) · padrón INE 2025 · anexo de proyectos (18 con fuente: BOCM, BOE, Adif, comunidad.madrid, diario.madrid.es) · IGN WMTS IGNBaseTodo CC-BY 4.0. Proyecto: Tauro + Virgo para David Antizar.</p>
</body>
</html>"""

out2 = f"{SCR}/resumen_ejecutivo.html"
open(out2, "w", encoding="utf-8").write(resumen)
print(f"escrito: {out2} ({os.path.getsize(out2)/1000:.1f} KB)")

# sanity: no-ascii fuera de lo esperado
import unicodedata
bad = [c for c in html if ord(c) > 0x2100 and c not in "—–‘’“”…"]
print("chars raros:", len(bad))
# conteos de verificación rápida
print("secciones:", len(re.findall(r'<section', html)))
print("tablas:", len(re.findall(r'nz-table--apilable', html)))
print("KPI rows:", kpi_rows.count("<tr>"))
print("riesgo rows:", riesgo_rows.count("<tr>"))
print("cinco rows:", cinco_rows.count("<tr>"))
print("municipios:", len(MUNIS["features"]))
print("ejec rows:", ejec_rows.count("<tr>"))