"""Medición reproducible de PoW con entradas distintas y dificultad 1–4."""
import csv
import statistics
import time
from .bloque import Bloque
from .caso import RAIZ


def medir(repeticiones=5):
    filas = []
    for d in range(1, 5):
        for r in range(repeticiones):
            # El identificador cambia entre repeticiones; es un benchmark, no una cadena.
            b = Bloque(1, {'prueba': r, 'equipo': 'R1'}, '0'*64, d, marca_tiempo=r)
            inicio = time.perf_counter()
            intentos = b.minar()
            filas.append((d, r+1, intentos, time.perf_counter()-inicio))
    return filas


def ejecutar_medicion():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    filas = medir()
    destino = RAIZ/'informe'
    destino.mkdir(exist_ok=True)
    with (destino/'minado.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['dificultad','repeticion','intentos','segundos'])
        w.writerows(filas)
    ds, tiempos = [], []
    print('Dificultad | Intentos medios | Segundos medios (5 repeticiones)')
    for d in range(1, 5):
        sub = [f for f in filas if f[0] == d]
        t = statistics.mean(f[3] for f in sub)
        ds.append(d); tiempos.append(t)
        print(f'{d:10} | {statistics.mean(f[2] for f in sub):15.1f} | {t:.6f}')
    fig, ax = plt.subplots(figsize=(7,4))
    ax.bar(ds, tiempos)
    ax.set_yscale('log'); ax.set_xticks(ds)
    ax.set(xlabel='Dificultad (ceros hexadecimales)', ylabel='Tiempo medio (s, escala log)', title='NetTrace | Medición de Proof of Work')
    fig.tight_layout(); fig.savefig(destino/'tiempos_minado.png', dpi=180); plt.close(fig)
    return filas
