#!/usr/bin/env python3
"""Bajar ERA5 (Open-Meteo Archive) 2021-2024 para los 22 puntos del modelo 2035."""
import json, os, time, urllib.request, urllib.parse

ERA5 = "/home/nan/.hermes/cache/scratch/plan2035/era5"
OUT = "/home/nan/.hermes/cache/scratch/plan2035"
START, END = "2021-01-01", "2024-12-31"

locs = sorted(f[:-5] for f in os.listdir(ERA5) if f.endswith(".json") and "_" not in f)
print(f"{len(locs)} puntos: {locs}")

ok, fail = [], []
for loc in locs:
    dest = os.path.join(ERA5, f"{loc}_2021_2024.json")
    if os.path.exists(dest) and os.path.getsize(dest) > 100000:
        ok.append(loc); continue
    meta = json.load(open(os.path.join(ERA5, f"{loc}.json")))
    lat, lon = meta["latitude"], meta["longitude"]
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "hourly": "wind_speed_100m,shortwave_radiation,temperature_2m",
        "start_date": START, "end_date": END, "timezone": "GMT",
    })
    url = f"https://archive-api.open-meteo.com/v1/archive?{q}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (plan2035)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode())
            n = len(data["hourly"]["time"])
            assert n > 35000, f"solo {n} horas"
            json.dump(data, open(dest, "w"))
            ok.append(loc)
            print(f"  {loc}: {n} h OK")
            break
        except Exception as e:
            print(f"  {loc}: intento {attempt+1} fallido: {e}")
            time.sleep(3 * (attempt + 1))
    else:
        fail.append(loc)
    time.sleep(0.4)

print(f"\nOK: {len(ok)}/{len(locs)}  FALLOS: {fail}")
json.dump({"ok": ok, "fail": fail}, open(os.path.join(OUT, "era5_multianio_estado.json"), "w"))
