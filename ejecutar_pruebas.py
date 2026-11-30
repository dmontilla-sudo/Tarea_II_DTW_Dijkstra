#!/usr/bin/env python3
"""Ejecuta todas las pruebas de la Tarea 2 y imprime los resultados del informe.

Uso:
    python3 generar_datos_tarea2.py
    python3 ejecutar_pruebas.py [--datos datos_tarea2]

Las pruebas aleatorias usan semillas fijas, por lo que la salida es
reproducible. Si una verificacion falla, el programa termina con
AssertionError.
"""
import argparse
import random
from pathlib import Path

import dtw as P1
import dijkstra as P2

SEMILLA_DTW = 2026
SEMILLA_DIJKSTRA = 3026
CASOS_ALEATORIOS = 300


def seccion(titulo):
    print('\n' + '=' * 72 + f'\n{titulo}\n' + '=' * 72)


def fmt_camino(c):
    return ' -> '.join(f'({i},{j})' for i, j in c)


# ----------------------------------------------------------------------
# Problema 1: DTW
# ----------------------------------------------------------------------
def verificar_dtw_contra_exhaustivo(x, y):
    """DP vs enumeracion exhaustiva. Devuelve (D, camino, total, optimos)."""
    n, m = len(x), len(y)
    D = P1.dtw(x, y)
    alin = P1.reconstruir(D, n, m)
    c_exh, total, optimos = P1.dtw_exhaustivo(x, y)
    assert abs(c_exh - D[n][m]) < 1e-9, 'DP difiere del exhaustivo'
    assert alin in optimos, 'el camino reconstruido no es optimo'
    assert P1.es_alineamiento_valido(alin, n, m)
    assert abs(P1.costo_camino(x, y, alin) - D[n][m]) < 1e-9
    assert abs(P1.dtw_costo_lineal(x, y) - D[n][m]) < 1e-9
    return D, alin, total, optimos


def problema_dtw(datos):
    seccion('PROBLEMA 1 - DTW')
    resumen = []

    # Ejemplo simple del enunciado: X' = (1,2,2), Y' = (1,2)
    D, alin, _, _ = verificar_dtw_contra_exhaustivo([1, 2, 2], [1, 2])
    assert D[3][2] == 0 and alin == [(1, 1), (2, 2), (3, 2)]
    print(f"\nEjemplo simple X'=(1,2,2), Y'=(1,2): costo {D[3][2]:g}, "
          f'alineamiento {fmt_camino(alin)}  -> OK')

    # Instancia manual
    x, y = P1.leer_series(datos / 'dtw_manual.csv')
    n, m = len(x), len(y)
    D, alin, total, optimos = verificar_dtw_contra_exhaustivo(x, y)
    print(f'\nInstancia manual: X={[int(v) for v in x]}  Y={[int(v) for v in y]}')
    print('\nTabla D[i][j] (* = celda del alineamiento elegido):')
    print(P1.formatear_tabla(D, x, y, alin))
    print(f'\nCosto optimo D[{n}][{m}] = {D[n][m]:g}')
    print('Alineamiento:', fmt_camino(alin))
    print('  desglose: ' + ' + '.join(
        f'|{x[i-1]:g}-{y[j-1]:g}|' for i, j in alin)
        + f' = {P1.costo_camino(x, y, alin):g}')
    print(f'\nVerificacion exhaustiva: {total} alineamientos validos, '
          f'{len(optimos)} de costo minimo:')
    for c in optimos:
        print('    ', fmt_camino(c))
    resumen.append(('Manual', n, m, D[n][m], len(alin)))

    # Instancias sinteticas
    for nombre, archivo in (('Sintetico 1', 'dtw_n40.csv'),
                            ('Sintetico 2', 'dtw_n160.csv')):
        x, y = P1.leer_series(datos / archivo)
        n, m = len(x), len(y)
        D = P1.dtw(x, y)
        alin = P1.reconstruir(D, n, m)
        costo = D[n][m]
        assert P1.es_alineamiento_valido(alin, n, m)
        assert abs(P1.costo_camino(x, y, alin) - costo) < 1e-9
        assert abs(P1.dtw_costo_lineal(x, y) - costo) < 1e-9
        assert max(n, m) <= len(alin) <= n + m - 1
        print(f'\n{nombre} ({archivo}): n={n}, m={m}, costo minimo = {costo:.3f}, '
              f'longitud = {len(alin)}')
        print('  checks: camino valido, costo del camino = D[n][m], '
              'version 2 filas = D[n][m]  -> OK')
        resumen.append((nombre, n, m, costo, len(alin)))

    # Pruebas aleatorias: 300 pares de longitud entre 1 y 6
    rng = random.Random(SEMILLA_DTW)
    for _ in range(CASOS_ALEATORIOS):
        x = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
        y = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
        verificar_dtw_contra_exhaustivo(x, y)
    print(f'\nPruebas aleatorias: {CASOS_ALEATORIOS} pares (longitudes 1..6, '
          f'valores enteros 0..9, semilla {SEMILLA_DTW}); DP = exhaustivo, '
          'camino optimo y valido, version 2 filas = DP  -> OK')

    print('\nTabla resumen DTW')
    print(f'{"Instancia":<12}{"n":>6}{"m":>6}{"Costo minimo":>15}{"Longitud":>10}')
    for nom, n, m, c, L in resumen:
        print(f'{nom:<12}{n:>6}{m:>6}{c:>15.3f}{L:>10}')


# ----------------------------------------------------------------------
# Problema 2: Dijkstra
# ----------------------------------------------------------------------
def verificar_dijkstra(ady, aristas, fuente='S'):
    """Compara con Bellman-Ford y verifica cada ruta con los pesos originales."""
    dist, pred, _ = P2.dijkstra(ady, fuente)
    bf = P2.bellman_ford(aristas, list(ady), fuente)
    assert dist == bf, 'Dijkstra difiere de Bellman-Ford'
    for v in ady:
        if dist[v] < float('inf'):
            assert P2.peso_camino(ady, P2.camino(pred, fuente, v)) == dist[v]
        else:
            assert P2.camino(pred, fuente, v) is None
    return dist, pred


def grafo_aleatorio(rng):
    """Grafo dirigido pequeno sin lazos, pesos enteros 0..9 (incluye 0)."""
    k = rng.randint(2, 8)
    vertices = ['S'] + [chr(ord('A') + i) for i in range(k - 2)] + ['T']
    aristas = []
    for u in vertices:
        for v in vertices:
            if u != v and rng.random() < 0.35:
                aristas.append((u, v, rng.randint(0, 9)))
    ady = P2.construir_grafo(aristas)
    for v in vertices:
        ady.setdefault(v, [])       # vertices aislados o inalcanzables
    return ady, aristas


def problema_dijkstra(datos):
    seccion('PROBLEMA 2 - DIJKSTRA')
    resumen = []

    # Ejemplo simple del enunciado: S->B 7, S->A 2, A->B 1
    ady = P2.construir_grafo([('S', 'B', 7), ('S', 'A', 2), ('A', 'B', 1)])
    dist, pred, _ = P2.dijkstra(ady, 'S')
    assert dist['B'] == 3 and P2.camino(pred, 'S', 'B') == ['S', 'A', 'B']
    print('\nEjemplo simple del enunciado: S->A->B cuesta 3 (no la arista '
          'directa de 7)  -> OK')

    # Ejemplo del informe: la arista local mas barata no sirve
    ady = P2.construir_grafo([('S', 'A', 1), ('A', 'T', 100),
                              ('S', 'B', 2), ('B', 'T', 2)])
    dist, pred, _ = P2.dijkstra(ady, 'S')
    assert dist['T'] == 4 and P2.camino(pred, 'S', 'T') == ['S', 'B', 'T']
    print('Ejemplo del informe: arista local mas barata da 101; '
          'Dijkstra obtiene 4 por S->B->T  -> OK')

    # Pesos negativos: deben rechazarse
    try:
        P2.construir_grafo([('S', 'A', 2), ('S', 'B', 3), ('B', 'A', -2)])
        raise AssertionError('no se rechazo un peso negativo')
    except ValueError:
        print('Grafo con peso negativo (S->A 2, S->B 3, B->A -2): rechazado  -> OK')

    # Ejecucion manual con traza
    ady, aristas = P2.leer_grafo(datos / 'dijkstra_manual.csv')
    traza = []
    dist, pred, orden = P2.dijkstra(ady, 'S', traza)
    print('\nTraza de la instancia manual:')
    for ev in traza:
        if ev[0] == 'fija':
            print(f'  FIJA  {ev[1]}  (d={ev[2]})')
        elif ev[0] == 'sin_mejora':
            _, u, v, actual, propuesta = ev
            print(f'        {u}->{v}: {propuesta} no mejora estrictamente '
                  f'd[{v}]={actual}; se conserva pred[{v}]')
        else:
            _, u, v, antes, despues = ev
            antes_s = 'inf' if antes == float('inf') else antes
            print(f'        relaja {u}->{v}: d[{v}] {antes_s} -> {despues}  '
                  f'(pred[{v}]={u})')
    print('\nOrden de fijacion:', ', '.join(f'{u}({d})' for u, d in orden))
    print('Predecesores:', ', '.join(f'pred[{v}]={pred[v]}'
                                     for v in sorted(pred) if pred[v]))

    # Tres instancias
    for nombre, archivo in (('Manual', 'dijkstra_manual.csv'),
                            ('Sintetico 1', 'dijkstra_n60.csv'),
                            ('Sintetico 2', 'dijkstra_n240.csv')):
        ady, aristas = P2.leer_grafo(datos / archivo)
        dist, pred = verificar_dijkstra(ady, aristas)
        ruta = P2.camino(pred, 'S', 'T')
        pesos = [next(w for x, w in ady[u] if x == v)
                 for u, v in zip(ruta, ruta[1:])]
        assert all(d < float('inf') for d in dist.values())
        print(f'\n{nombre} ({archivo}): |V|={len(ady)}, |E|={len(aristas)}')
        print(f'  ruta S->T: {"-".join(ruta)}')
        print(f'  pesos originales: {" + ".join(map(str, pesos))} = {sum(pesos)} '
              f'= d[T]; todas las distancias = Bellman-Ford  -> OK')
        resumen.append((nombre, len(ady), len(aristas), dist['T'], '-'.join(ruta)))

    # Pruebas aleatorias: 300 grafos pequenos
    rng = random.Random(SEMILLA_DIJKSTRA)
    for _ in range(CASOS_ALEATORIOS):
        ady, aristas = grafo_aleatorio(rng)
        verificar_dijkstra(ady, aristas)
    print(f'\nPruebas aleatorias: {CASOS_ALEATORIOS} grafos dirigidos pequenos '
          f'(2..8 vertices, pesos 0..9, semilla {SEMILLA_DIJKSTRA}); '
          'distancias = Bellman-Ford y rutas verificadas  -> OK')

    print('\nTabla resumen Dijkstra')
    print(f'{"Instancia":<12}{"|V|":>6}{"|E|":>6}{"Costo":>8}   Ruta')
    for nom, v, e, c, r in resumen:
        print(f'{nom:<12}{v:>6}{e:>6}{c:>8}   {r}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--datos', default='datos_tarea2')
    args = parser.parse_args()
    datos = Path(args.datos)
    if not datos.exists():
        raise SystemExit(f'No existe {datos}. Ejecute antes: '
                         'python3 generar_datos_tarea2.py')
    problema_dtw(datos)
    problema_dijkstra(datos)
    print('\nTodas las verificaciones pasaron.')


if __name__ == '__main__':
    main()
