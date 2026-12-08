#!/usr/bin/env python3
"""Descargar ERA5 (Open-Meteo Archive) 2021-2025 para islas Canarias y Baleares."""
import json, os, time, urllib.request, urllib.parse

ERA5 = "/home/nan/.hermes/cache/scratch/plan2035/era5"
OUT = "/home/nan/.hermes/cache/scratch/plan2035"

# Islas Canarias (7)
ISLAS_CANARIAS = {
    "tenerife": {"lat": 28.3, "lon": -16.5, "nombre": "Tenerife"},
    "gran_canaria": {"lat": 28.0, "lon": -15.5, "nombre": "Gran Canaria"},
    "lanzarote": {"lat": 29.0, "lon": -13.6, "nombre": "Lanzarote"},
    "fuerteventura": {"lat": 28.4, "lon": -14.0, "nombre": "Fuerteventura"},
    "la_palma": {"lat": 28.7, "lon": -17.8, "nombre": "La Palma"},
    "el_hierro": {"lat": 27.7, "lon": -18.0, "nombre": "El Hierro"},
    "la_gomera": {"lat": 28.1, "lon": -17.2, "nombre": "La Gomera"},
}

# Islas Baleares (4)
ISLAS_BALEARES = {
    "mallorca": {"lat": 39.6, "lon": 2.9, "nombre": "Mallorca"},
    "menorca": {"lat": 39.9, "lon": 4.1, "nombre": "Menorca"},
    "ibiza": {"lat": 38.9, "lon": 1.4, "nombre": "Ibiza"},
    "formentera": {"lat": 38.7, "lon": 1.5, "nombre": "Formentera"},
}

TODAS_ISLAS = {**ISLAS_CANARIAS, **ISLAS_BALEARES}

def download_isla(loc, lat, lon, nombre):
    """Descarga ERA5 para una isla: 2025 (fichero suelto) y 2021-2024 (multi-año)."""
    # 2025 (enero-diciembre 2025)
    fp_2025 = os.path.join(ERA5, f"{loc}.json")
    if not os.path.exists(fp_2025) or os.path.getsize(fp_2025) < 100000:
        q = urllib.parse.urlencode({
            "latitude": lat, "longitude": lon,
            "hourly": "wind_speed_100m,shortwave_radiation,temperature_2m",
            "start_date": "2025-01-01", "end_date": "2025-12-31", "timezone": "GMT",
        })
        url = f"https://archive-api.open-meteo.com/v1/archive?{q}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (plan2035-islas)"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = json.loads(r.read().decode())
                n = len(data["hourly"]["time"])
                assert n > 8700, f"solo {n} horas"
                json.dump(data, open(fp_2025, "w"))
                print(f"  {nombre} ({loc}) 2025: {n} h OK")
                break
            except Exception as e:
                print(f"  {nombre} ({loc}) 2025 intento {attempt+1} fallido: {e}")
                time.sleep(3 * (attempt + 1))
        else:
            return False
        time.sleep(0.5)
    
    # 2021-2024 (multi-año)
    fp_multi = os.path.join(ERA5, f"{loc}_2021_2024.json")
    if not os.path.exists(fp_multi) or os.path.getsize(fp_multi) < 100000:
        q = urllib.parse.urlencode({
            "latitude": lat, "longitude": lon,
            "hourly": "wind_speed_100m,shortwave_radiation,temperature_2m",
            "start_date": "2021-01-01", "end_date": "2024-12-31", "timezone": "GMT",
        })
        url = f"https://archive-api.open-meteo.com/v1/archive?{q}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (plan2035-islas)"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = json.loads(r.read().decode())
                n = len(data["hourly"]["time"])
                assert n > 35000, f"solo {n} horas"
                json.dump(data, open(fp_multi, "w"))
                print(f"  {nombre} ({loc}) 2021-2024: {n} h OK")
                break
            except Exception as e:
                print(f"  {nombre} ({loc}) 2021-2024 intento {attempt+1} fallido: {e}")
                time.sleep(3 * (attempt + 1))
        else:
            return False
        time.sleep(0.5)
    
    return True

# Descargar todas las islas
print("Descargando ERA5 para islas Canarias y Baleares...")
ok, fail = [], []
for loc, info in TODAS_ISLAS.items():
    if download_isla(loc, info["lat"], info["lon"], info["nombre"]):
        ok.append(loc)
    else:
        fail.append(loc)

print(f"\nOK: {len(ok)}/{len(TODAS_ISLAS)}  FALLOS: {fail}")
json.dump({"ok": ok, "fail": fail}, open(os.path.join(OUT, "era5_islas_estado.json"), "w"))