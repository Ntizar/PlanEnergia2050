#!/usr/bin/env python3
"""Driver de barrido del arreglo zonal.
Ejecuta configuraciones de sim_param.py y recoge LOLE/EENS por zona.
Uso: python sweep_arreglo.py <config_set>
"""
import json, os, subprocess, sys, time

BASE = '/home/nan/.hermes/cache/scratch/plan2035'
PY = '/home/nan/.hermes/cache/scratch/pdfenv/bin/python'
YEARS = os.environ.get('YEARS', '2023,2024')          # ventana de barrido (2 peores años por defecto)
SOC_ITERS = os.environ.get('SOC_ITERS', '6')
ALLOC = 'demand'
LOLE_TARGET = 1.5

# EENS por zona del baseline (para repartir generación cercana)
with open(f'{BASE}/zonal_results_demand.json') as f:
    base_res = json.load(f)
DEFICIT_EENS = {}
for z in base_res['zonas']:
    # peor EENS entre 2023 y 2024
    e = max(base_res['por_año'][y]['ns_gwh'][z] for y in ('2023', '2024'))
    if base_res['por_año']['2023']['ns_hours'][z] > LOLE_TARGET or \
       base_res['por_año']['2024']['ns_hours'][z] > LOLE_TARGET:
        DEFICIT_EENS[z] = e
TOT_EENS = sum(DEFICIT_EENS.values())

def gen_boost_json(total_gw):
    """Reparte total_gw entre zonas deficitarias proporcionalmente a su EENS."""
    if total_gw <= 0:
        return ''
    boost = {z: round(total_gw * e / TOT_EENS, 2) for z, e in DEFICIT_EENS.items()}
    return json.dumps(boost, ensure_ascii=False)

def run_config(tag, corredor, storage, gen_total, firm=0):
    env = dict(os.environ)
    env.update({
        'ALLOC_MODE': ALLOC,
        'YEARS': YEARS,
        'SOC_ITERS': SOC_ITERS,
        'CORREDOR_GW': str(corredor),
        'STORAGE_FACTOR': str(storage),
        'GEN_BOOST_JSON': gen_boost_json(gen_total),
        'FIRM_GW': str(firm),
        'OUT_SUFFIX': f'_sw_{tag}',
    })
    t0 = time.time()
    r = subprocess.run([PY, f'{BASE}/sim_param.py'], env=env,
                       capture_output=True, text=True, timeout=120)
    dt = time.time() - t0
    if r.returncode != 0:
        return {'tag': tag, 'error': r.stderr[-300:], 'dt': dt}
    with open(f'{BASE}/zonal_results_{ALLOC}_sw_{tag}.json') as f:
        res = json.load(f)
    zonas = res['zonas']
    n_pass = sum(1 for z in zonas if zonas[z]['worst_lole_h'] <= LOLE_TARGET)
    worst = max(zonas[z]['worst_lole_h'] for z in zonas)
    worst_z = max(zonas, key=lambda z: zonas[z]['worst_lole_h'])
    total_eens = sum(zonas[z]['worst_eens_gwh'] for z in zonas)
    return {
        'tag': tag, 'corredor': corredor, 'storage': storage, 'gen': gen_total, 'firm': firm,
        'n_pass': n_pass, 'n_fail': 11 - n_pass, 'worst_lole': worst, 'worst_zone': worst_z,
        'total_eens': round(total_eens, 1), 'dt': round(dt, 1),
        'per_zone': {z: zonas[z]['worst_lole_h'] for z in zonas},
    }

# Sets de configuración
SETS = {
    'diag': [
        ('A_base',   4,  1.0,  0),
        ('B_corr12', 12, 1.0,  0),
        ('C_corr16', 16, 1.0,  0),
        ('D_stor2',  4,  2.0,  0),
        ('E_gen20',  4,  1.0, 20),
        ('F_mix',   12,  1.5, 10),
        ('G_max',   16,  2.0, 20),
    ],
    'agr': [
        ('H_s3g20',   16, 3.0, 20),
        ('I_s4g20',   16, 4.0, 20),
        ('J_s3g40',   16, 3.0, 40),
        ('K_s4g60',   16, 4.0, 60),
        ('L_s2g60',   16, 2.0, 60),
        ('M_s5g40',   16, 5.0, 40),
        ('N_s6g80',   20, 6.0, 80),
    ],
    'firm': [
        # Capacidad firme sola (sin otras palancas) → ¿cuánta firme se necesita?
        ('F20',         4, 1.0,  0, 20),
        ('F30',         4, 1.0,  0, 30),
        ('F40',         4, 1.0,  0, 40),
        ('F50',         4, 1.0,  0, 50),
        # Firme + palancas moderadas → ¿configuración realista 11/11?
        ('F30_s15g10',  8, 1.5, 10, 30),
        ('F40_s15g10', 16, 1.5, 10, 40),
        ('F40_s2g20',  16, 2.0, 20, 40),
        ('F50_s15g10', 16, 1.5, 10, 50),
    ],
    'pv': [
        # Focalizado en rematar País Vasco–Navarra (queda en 3 h con F40_s2g20)
        ('pv_c20',   20, 2.0, 20, 40),
        ('pv_g30',   16, 2.0, 30, 40),
        ('pv_g40',   16, 2.0, 40, 40),
        ('pv_s25',   16, 2.5, 20, 40),
        ('pv_f50',   16, 2.0, 20, 50),
        ('pv_s3g30', 16, 3.0, 30, 40),
    ],
    'test': [
        ('test_f40', 16, 2.0, 20, 40),
    ],
    'cheap': [
        # Configuraciones decrecientes para hallar la más barata que cumpla 11/11
        ('f40_only',      4, 1.0,  0, 40),  # solo firme + arregal
        ('f40_s1g0',     16, 1.0,  0, 40),  # + corredores 16, almacén base
        ('f40_s15g0',    16, 1.5,  0, 40),  # + almacén ×1.5
        ('f40_s15g10',   16, 1.5, 10, 40),  # + generación +10
        ('f30_s15g10',   16, 1.5, 10, 30),  # firme 30
        ('f40_s15g10c8',  8, 1.5, 10, 40),  # corredores 8
    ],
}

set_name = sys.argv[1] if len(sys.argv) > 1 else 'diag'
configs = SETS[set_name]
results = []
print(f"=== BARRIDO '{set_name}' · años {YEARS} · target LOLE ≤{LOLE_TARGET} h ===")
print(f"Zonas deficitarias (baseline): {list(DEFICIT_EENS.keys())}")
print(f"EENS total déficit: {TOT_EENS:.0f} GWh\n")

for cfg in configs:
    tag, corr, stor, gen = cfg[0], cfg[1], cfg[2], cfg[3]
    firm = cfg[4] if len(cfg) > 4 else 0
    r = run_config(tag, corr, stor, gen, firm)
    results.append(r)
    if 'error' in r:
        print(f"  {tag:<12} ERROR: {r['error']}")
    else:
        print(f"  {tag:<12} C{corr:>2} S{stor} G{gen:>2} F{firm:>2} | cumplen {r['n_pass']:>2}/11 | "
              f"peor {r['worst_lole']:>4} h ({r['worst_zone'][:14]}) | EENS {r['total_eens']:>7.1f} | {r['dt']}s")

# Guardar resultados
with open(f'{BASE}/sweep_results_{set_name}.json', 'w') as f:
    json.dump({'configs': results, 'deficit_eens': DEFICIT_EENS, 'worst_years': YEARS}, f,
              ensure_ascii=False, indent=1)
print(f"\nGuardado: sweep_results_{set_name}.json")

# Tabla por zona de la mejor config
best = max((r for r in results if 'n_pass' in r), key=lambda r: (r['n_pass'], -r['worst_lole']))
print(f"\n=== MEJOR: {best['tag']} (C{best['corredor']} S{best['storage']} G{best['gen']}) — {best['n_pass']}/11 ===")
print(f"{'Zona':<22} {'LOLE h':>7} {'¿ok?':>5}")
for z, l in sorted(best['per_zone'].items(), key=lambda x: -x[1]):
    print(f"  {z:<22} {l:>7} {'✓' if l <= LOLE_TARGET else '✗'}")