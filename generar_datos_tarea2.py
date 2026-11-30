#!/usr/bin/env python3
"""Datos reproducibles para la Tarea 2: DTW y Dijkstra.

Uso: python3 generar_datos_tarea2.py [--salida datos_tarea2]
No requiere bibliotecas externas.
"""
import argparse
import csv
import math
import random
from pathlib import Path


def escribir_dtw(ruta, x, y):
    with ruta.open('w', newline='', encoding='utf-8') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(['serie', 'indice', 'valor'])
        for nombre, serie in [('X', x), ('Y', y)]:
            for indice, valor in enumerate(serie, 1):
                escritor.writerow([nombre, indice, valor])


def escribir_grafo(ruta, aristas):
    with ruta.open('w', newline='', encoding='utf-8') as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(['origen', 'destino', 'costo'])
        for (u, v), peso in sorted(aristas.items()):
            escritor.writerow([u, v, peso])


def generar_dtw(n, semilla):
    rng = random.Random(semilla)
    senal = [math.sin(4 * math.pi * i / (n - 1))
             + 0.25 * math.cos(10 * math.pi * i / (n - 1))
             for i in range(n)]
    x = [round(v + rng.gauss(0, 0.02), 3) for v in senal]
    m = (5 * n) // 4
    y = []
    for j in range(m):
        i = round(j * (n - 1) / (m - 1))
        y.append(round(senal[i] + rng.gauss(0, 0.03), 3))
    return x, y


def generar_grafo(n, semilla):
    rng = random.Random(semilla)
    vertices = ['S'] + [f'V{i}' for i in range(1, n - 1)] + ['T']
    aristas = {}
    # Este camino asegura que todos los vertices sean alcanzables desde S.
    for i in range(n - 1):
        aristas[(vertices[i], vertices[i + 1])] = rng.randint(1, 20)
    # Agregar aristas dirigidas sin lazos ni duplicados.
    while len(aristas) < 4 * n:
        u, v = rng.sample(vertices, 2)
        aristas.setdefault((u, v), rng.randint(1, 20))
    return aristas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--salida', default='datos_tarea2')
    args = parser.parse_args()
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)

    escribir_dtw(salida / 'dtw_manual.csv', [1, 2, 3, 8], [1, 3, 8])
    aristas_manual = {
        ('S', 'A'): 6, ('S', 'B'): 2, ('S', 'C'): 7,
        ('B', 'A'): 2, ('B', 'D'): 5, ('A', 'C'): 1,
        ('A', 'D'): 3, ('C', 'E'): 3, ('C', 'T'): 9,
        ('D', 'E'): 1, ('D', 'T'): 6, ('E', 'T'): 2,
    }
    escribir_grafo(salida / 'dijkstra_manual.csv', aristas_manual)

    for n in (40, 160):
        x, y = generar_dtw(n, semilla=2026 + n)
        escribir_dtw(salida / f'dtw_n{n}.csv', x, y)
    for n in (60, 240):
        escribir_grafo(salida / f'dijkstra_n{n}.csv',
                       generar_grafo(n, semilla=3026 + n))
    print(f'Datos generados en {salida.resolve()}')
    print('6 archivos CSV: 2 manuales y 4 sinteticos.')


if __name__ == '__main__':
    main()
