#!/usr/bin/env python3
"""Problema 1: Dynamic Time Warping (programacion dinamica).

Subproblema: D[i][j] = costo minimo de un alineamiento desde (1,1) hasta (i,j).
Respuesta: D[n][m].

Casos base (fila y columna auxiliares):
    D[0][0] = 0,  D[i][0] = INF (i > 0),  D[0][j] = INF (j > 0).
Recurrencia (1 <= i <= n, 1 <= j <= m):
    D[i][j] = |x_i - y_j| + min(D[i-1][j-1], D[i-1][j], D[i][j-1]).

Reconstruccion: desde (n,m) se elige el predecesor de menor costo acumulado
con prioridad diagonal, vertical y horizontal. La funcion min de Python
conserva el primer elemento en caso de empate, por lo que basta listar los
candidatos en ese orden.

Python indexa desde cero: x_i corresponde a x[i-1].
Solo se usa la biblioteca estandar.
"""
import csv
from pathlib import Path

INF = float('inf')


def leer_series(ruta):
    """Lee un CSV serie,indice,valor y devuelve (X, Y) ordenadas por indice."""
    datos = {'X': [], 'Y': []}
    with Path(ruta).open(encoding='utf-8') as f:
        for fila in csv.DictReader(f):
            datos[fila['serie']].append((int(fila['indice']), float(fila['valor'])))
    x = [v for _, v in sorted(datos['X'])]
    y = [v for _, v in sorted(datos['Y'])]
    return x, y


def costo_local(x, y, i, j):
    """c(i,j) = |x_i - y_j| con indices 1-based."""
    return abs(x[i - 1] - y[j - 1])


def dtw(x, y):
    """Llena la tabla D de (n+1) x (m+1) por filas.
    Tiempo Theta(nm), espacio Theta(nm)."""
    n, m = len(x), len(y)
    if n == 0 or m == 0:
        raise ValueError('Las series deben ser no vacias')
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = costo_local(x, y, i, j) + min(D[i - 1][j - 1],   # diagonal
                                                    D[i - 1][j],       # vertical
                                                    D[i][j - 1])       # horizontal
    return D


def reconstruir(D, n, m):
    """Retroceso desde (n,m) hasta (1,1). En cada paso se elige el
    predecesor de menor costo acumulado; ante empate, min conserva el
    primero de la lista (diagonal, vertical, horizontal). Theta(n+m)."""
    camino = [(n, m)]
    i, j = n, m
    while (i, j) != (1, 1):
        candidatos = [(i - 1, j - 1), (i - 1, j), (i, j - 1)]
        i, j = min(candidatos, key=lambda p: D[p[0]][p[1]])
        camino.append((i, j))
    camino.reverse()
    return camino


def costo_camino(x, y, camino):
    return sum(costo_local(x, y, i, j) for i, j in camino)


def es_alineamiento_valido(camino, n, m):
    if camino[0] != (1, 1) or camino[-1] != (n, m):
        return False
    pasos = {(1, 0), (0, 1), (1, 1)}
    return all((b[0] - a[0], b[1] - a[1]) in pasos
               for a, b in zip(camino, camino[1:]))


def dtw_costo_lineal(x, y):
    """Solo el costo minimo usando dos filas. Las columnas recorren la
    secuencia mas corta: espacio auxiliar Theta(min(n,m)), tiempo Theta(nm).
    No permite reconstruir el camino."""
    if len(y) > len(x):
        x, y = y, x
    m = len(y)
    anterior = [0] + [INF] * m          # fila auxiliar 0
    for i in range(1, len(x) + 1):
        actual = [INF] * (m + 1)        # columna auxiliar 0 = INF
        for j in range(1, m + 1):
            actual[j] = abs(x[i - 1] - y[j - 1]) + min(anterior[j - 1],
                                                       anterior[j],
                                                       actual[j - 1])
        anterior = actual
    return anterior[m]


def enumerar_alineamientos(n, m):
    """Genera todos los alineamientos validos de (1,1) a (n,m) explorando
    recursivamente los tres pasos y descartando los que salen de la tabla.
    Cada alineamiento corresponde a una unica secuencia de decisiones, por
    lo que no hay duplicados. Cantidad: numero de Delannoy D(n-1, m-1)."""
    def rec(i, j, camino):
        if (i, j) == (n, m):
            yield list(camino)
            return
        for di, dj in ((1, 1), (1, 0), (0, 1)):
            a, b = i + di, j + dj
            if a <= n and b <= m:
                camino.append((a, b))
                yield from rec(a, b, camino)
                camino.pop()
    yield from rec(1, 1, [(1, 1)])


def dtw_exhaustivo(x, y, tol=1e-9):
    """Devuelve (costo minimo, cantidad de alineamientos, caminos optimos)."""
    mejor, optimos, total = INF, [], 0
    for camino in enumerar_alineamientos(len(x), len(y)):
        total += 1
        c = costo_camino(x, y, camino)
        if c < mejor - tol:
            mejor, optimos = c, [camino]
        elif abs(c - mejor) <= tol:
            optimos.append(camino)
    return mejor, total, optimos


def formatear_tabla(D, x, y, camino):
    """Tabla D en texto; las celdas del alineamiento se marcan con *."""
    n, m = len(x), len(y)
    en_camino = set(camino)
    lineas = [' ' * 12 + ''.join(f'y{j}={y[j-1]:g}'.rjust(10)
                                 for j in range(1, m + 1))]
    for i in range(1, n + 1):
        celdas = ''.join((f'{D[i][j]:g}' + ('*' if (i, j) in en_camino else ' ')).rjust(10)
                         for j in range(1, m + 1))
        lineas.append(f'x{i}={x[i-1]:g}'.ljust(12) + celdas)
    return '\n'.join(lineas)


if __name__ == '__main__':
    import sys
    ruta = sys.argv[1] if len(sys.argv) > 1 else 'datos_tarea2/dtw_manual.csv'
    x, y = leer_series(ruta)
    n, m = len(x), len(y)
    D = dtw(x, y)
    camino = reconstruir(D, n, m)
    print(f'n={n} m={m} costo={D[n][m]:.6g} longitud={len(camino)}')
    print('camino:', ' -> '.join(f'({i},{j})' for i, j in camino))
