#!/usr/bin/env python3
"""Problema 1: Dynamic Time Warping (programacion dinamica).

"""
import csv
from pathlib import Path

INF = float('inf')

# Codigos de predecesor (en el orden de prioridad pedido)
DIAG, VERT, HORIZ = 'D', 'V', 'H'


def leer_series(ruta):
    """Lee un CSV serie,indice,valor y devuelve (X, Y) ordenadas por indice."""
    datos = {'X': [], 'Y': []}
    with Path(ruta).open(encoding='utf-8') as f:
        for fila in csv.DictReader(f):
            datos[fila['serie']].append((int(fila['indice']), float(fila['valor'])))
    x = [v for _, v in sorted(datos['X'])]
    #print(x) # valor de cada x
    y = [v for _, v in sorted(datos['Y'])]
    #print(y) # valor de cada y
    return x, y


def costo_local(x, y, i, j):
    """c(i,j) = |x_i - y_j| con indices 1-based."""
    #Subestructura optima a (i-1, j-1), (i-1, j), (i, j-1)
    return abs(x[i - 1] - y[j - 1])


def dtw(x, y):
    """Calcula la tabla D (fila/columna 0 como borde: D[0][0]=0, resto INF)
    y la tabla de predecesores P. Tiempo Theta(n*m), espacio Theta(n*m)."""
    n, m = len(x), len(y)
    if n == 0 or m == 0:
        raise ValueError('Las series deben ser no vacias')
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = abs(x[i-1] - y[j-1])
            mejor, paso = D[i-1][j-1], DIAG
            if D[i-1][j] < mejor:
                mejor, paso = D[i-1][j], VERT
            if D[i][j-1] < mejor:
                mejor, paso = D[i][j-1], HORIZ
            D[i][j] = c + mejor
            P[i][j] = paso
    return D, P

def reconstruir(P, n, m):
    """Recorre los predecesores desde (n,m) hasta (1,1). Theta(n+m)."""
    camino = [(n, m)]
    i, j = n, m
    while (i, j) != (1, 1):
        paso = P[i][j]
        if paso == DIAG:
            i, j = i - 1, j - 1
        elif paso == VERT:
            i -= 1
        else:
            j -= 1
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
    """Solo el costo minimo usando dos filas: espacio Theta(min(n,m))."""
    if len(y) > len(x):
        x, y = y, x               # la fila recorre la serie mas corta
    m = len(y)
    anterior = [INF] * (m + 1)
    for i in range(1, len(x) + 1):
        actual = [INF] * (m + 1)
        for j in range(1, m + 1):
            c = abs(x[i - 1] - y[j - 1])
            if i == 1 and j == 1:
                actual[j] = c
            else:
                actual[j] = c + min(anterior[j - 1], anterior[j], actual[j - 1])
        anterior = actual
    return anterior[m]


def enumerar_alineamientos(n, m):
    """Genera todos los alineamientos validos de (1,1) a (n,m) (fuerza bruta).
    Su cantidad es el numero de Delannoy D(n-1, m-1): exponencial."""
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


def dtw_exhaustivo(x, y):
    """Devuelve (costo minimo, cantidad de alineamientos, caminos optimos)."""
    mejor, optimos, total = INF, [], 0
    for camino in enumerar_alineamientos(len(x), len(y)):
        total += 1
        c = costo_camino(x, y, camino)
        if c < mejor - 1e-12:
            mejor, optimos = c, [camino]
        elif abs(c - mejor) <= 1e-12:
            optimos.append(camino)
    return mejor, total, optimos


def formatear_tabla(D, P, x, y):
    """Tabla D en texto, con la flecha del predecesor elegido."""
    n, m = len(x), len(y)
    flecha = {DIAG: '↖', VERT: '↑', HORIZ: '←', None: ' '}
    def fmt(v):
        return f'{v:g}'
    ancho = 9
    lineas = [' ' * 12 + ''.join(f'j={j} (y={fmt(y[j-1])})'.rjust(ancho + 6)
                                 for j in range(1, m + 1))]
    for i in range(1, n + 1):
        celdas = ''.join(f'{fmt(D[i][j])} {flecha[P[i][j]]}'.rjust(ancho + 6)
                         for j in range(1, m + 1))
        lineas.append(f'i={i} (x={fmt(x[i-1])})'.ljust(12) + celdas)
    return '\n'.join(lineas)


if __name__ == '__main__':
    import sys
    #cambiar el archivo dtw_n160.csv a n40 y manual
    ruta = sys.argv[1] if len(sys.argv) > 1 else 'datos_tarea2/dtw_n160.csv'
    x, y = leer_series(ruta)
    D, P = dtw(x, y)
    camino = reconstruir(P, len(x), len(y))
    print(f'n={len(x)} m={len(y)} costo={D[len(x)][len(y)]:.6g}')
    #print('camino:', camino)
    print(len(camino), 'pasos')
