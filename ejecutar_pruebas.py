#!/usr/bin/env python3
"""Ejecuta todas las pruebas de la Tarea 2 y imprime los resultados pedidos.

Uso:
    python3 generar_datos_tarea2.py
    python3 ejecutar_pruebas.py [--datos datos_tarea2]
"""
import argparse
from pathlib import Path

import dtw as P1
import dijkstra as P2


def seccion(titulo):
    print('\n' + '=' * 72 + f'\n{titulo}\n' + '=' * 72)


def problema_dtw(datos):
    seccion('PROBLEMA 1 - DTW')
    resumen = []

    # ---- (b) y (c): instancia manual ----
    x, y = P1.leer_series(datos / 'dtw_manual.csv')
    n, m = len(x), len(y)
    D, P = P1.dtw(x, y)
    alin = P1.reconstruir(P, n, m)
    print(f'\nInstancia manual: X={x}  Y={y}')
    print('\nTabla D[i][j] (flecha = predecesor elegido; '
          '↖ diagonal, ↑ vertical, ← horizontal):')
    print(P1.formatear_tabla(D, P, x, y))
    print(f'\nCosto optimo D[{n}][{m}] = {D[n][m]:g}')
    print('Alineamiento:', ' -> '.join(f'({i},{j})' for i, j in alin))
    print('  desglose: ' + ' + '.join(
        f'|{x[i-1]:g}-{y[j-1]:g}|' for i, j in alin)
        + f' = {P1.costo_camino(x, y, alin):g}')

    c_exh, total, optimos = P1.dtw_exhaustivo(x, y)
    print(f'\nVerificacion exhaustiva: {total} alineamientos validos enumerados')
    print(f'  costo minimo exhaustivo = {c_exh:g}  '
          f'({"COINCIDE" if abs(c_exh - D[n][m]) < 1e-9 else "NO COINCIDE"} con DP)')
    print(f'  alineamientos de costo minimo: {len(optimos)}')
    for c in optimos:
        print('    ', ' -> '.join(f'({i},{j})' for i, j in c))
    assert abs(c_exh - D[n][m]) < 1e-9
    assert alin in optimos
    resumen.append(('Manual', n, m, D[n][m]))

    # ---- (c): instancias sinteticas ----
    for nombre, archivo in (('Sintetico 1', 'dtw_n40.csv'),
                            ('Sintetico 2', 'dtw_n160.csv')):
        x, y = P1.leer_series(datos / archivo)
        n, m = len(x), len(y)
        D, P = P1.dtw(x, y)
        alin = P1.reconstruir(P, n, m)
        costo = D[n][m]
        # Verificaciones: camino valido, su costo = D[n][m], version lineal igual
        assert P1.es_alineamiento_valido(alin, n, m)
        assert abs(P1.costo_camino(x, y, alin) - costo) < 1e-9
        assert abs(P1.dtw_costo_lineal(x, y) - costo) < 1e-9
        print(f'\n{nombre} ({archivo}): n={n}, m={m}, costo minimo = {costo:.3f}')
        print(f'  largo del alineamiento = {len(alin)} pares '
              f'(entre max(n,m)={max(n, m)} y n+m-1={n + m - 1})')
        print(f'  primeros pares: {alin[:5]} ... ultimos: {alin[-3:]}')
        print('  checks: camino valido, costo del camino = D[n][m], '
              'version 2 filas = D[n][m]  -> OK')
        resumen.append((nombre, n, m, costo))

    print('\nTabla resumen DTW')
    print(f'{"Instancia":<12}{"n":>6}{"m":>6}{"Costo minimo":>16}')
    for nom, n, m, c in resumen:
        print(f'{nom:<12}{n:>6}{m:>6}{c:>16.3f}')


def problema_dijkstra(datos):
    seccion('PROBLEMA 2 - DIJKSTRA')
    resumen = []

    # ---- (b): ejecucion manual con traza ----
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
            antes_s = '∞' if antes == float('inf') else antes
            print(f'        relaja {u}->{v}: d[{v}] {antes_s} -> {despues}  '
                  f'(pred[{v}]={u})')
    print('\nOrden de fijacion:', ', '.join(f'{u}({d})' for u, d in orden))
    print('Distancias finales:', {v: dist[v] for v in sorted(dist)})
    print('Predecesores     :', {v: pred[v] for v in sorted(pred)})

    instancias = (('Manual', 'dijkstra_manual.csv'),
                  ('Sintetico 1', 'dijkstra_n60.csv'),
                  ('Sintetico 2', 'dijkstra_n240.csv'))
    for nombre, archivo in instancias:
        ady, aristas = P2.leer_grafo(datos / archivo)
        dist, pred, _ = P2.dijkstra(ady, 'S')
        ruta = P2.camino(pred, 'S', 'T')
        suma = P2.peso_camino(ady, ruta)
        bf = P2.bellman_ford(aristas, list(ady), 'S')
        assert suma == dist['T'], 'costo != suma de pesos'
        assert bf == dist, 'Dijkstra difiere de Bellman-Ford'
        alcanzables = sum(1 for d in dist.values() if d < float('inf'))
        print(f'\n{nombre} ({archivo}): |V|={len(ady)}, |E|={len(aristas)}, '
              f'alcanzables desde S={alcanzables}')
        print(f'  camino S->T: {" -> ".join(ruta)}')
        pesos = [next(w for x, w in ady[u] if x == v)
                 for u, v in zip(ruta, ruta[1:])]
        print(f'  suma de pesos: {" + ".join(map(str, pesos))} = {suma}  '
              f'(d[T]={dist["T"]}, Bellman-Ford={bf["T"]}) -> OK')
        resumen.append((nombre, len(ady), len(aristas), dist['T']))

    print('\nTabla resumen Dijkstra')
    print(f'{"Instancia":<12}{"|V|":>6}{"|E|":>6}{"Costo S->T":>14}')
    for nom, v, e, c in resumen:
        print(f'{nom:<12}{v:>6}{e:>6}{c:>14}')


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
