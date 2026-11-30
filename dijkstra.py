#!/usr/bin/env python3
"""Problema 2: Dijkstra con listas de adyacencia y heap binario (heapq).

"""
import csv
import heapq
from pathlib import Path

INF = float('inf')


def leer_grafo(ruta):
    """Lee origen,destino,costo y construye listas de adyacencia.
    Devuelve (adyacencia, lista de aristas)."""
    ady, aristas = {}, []
    with Path(ruta).open(encoding='utf-8') as f:
        for fila in csv.DictReader(f):
            u, v, w = fila['origen'], fila['destino'], int(fila['costo'])
            if w < 0:
                raise ValueError(f'Peso negativo en {u}->{v}: Dijkstra no aplica')
            ady.setdefault(u, []).append((v, w))
            ady.setdefault(v, [])
            aristas.append((u, v, w))
    return ady, aristas


def dijkstra(ady, fuente, traza=None):
    """Distancias minimas desde `fuente` a todos los vertices.

    Devuelve (dist, pred, orden_fijacion). Si `traza` es una lista, se le
    agregan los eventos ('fija', u, d) y ('relaja', u, v, d_antigua, d_nueva).
    """
    dist = {v: INF for v in ady}
    pred = {v: None for v in ady}
    fijado = {v: False for v in ady}
    dist[fuente] = 0
    heap = [(0, fuente)]
    orden = []

    while heap:
        d, u = heapq.heappop(heap)
        if fijado[u]:            # entrada obsoleta (lazy deletion)
            continue
        fijado[u] = True         # eleccion greedy: menor distancia tentativa
        orden.append((u, d))
        if traza is not None:
            traza.append(('fija', u, d))
        for v, w in ady[u]:
            if fijado[v]:
                continue
            nueva = d + w
            if nueva < dist[v]:  # mejora estricta
                if traza is not None:
                    traza.append(('relaja', u, v, dist[v], nueva))
                dist[v] = nueva
                pred[v] = u
                heapq.heappush(heap, (nueva, v))
            elif traza is not None:
                traza.append(('sin_mejora', u, v, dist[v], nueva))
    return dist, pred, orden


def camino(pred, fuente, destino):
    """Recupera el camino fuente -> destino siguiendo predecesores."""
    if destino != fuente and pred.get(destino) is None:
        return None
    ruta = [destino]
    while ruta[-1] != fuente:
        ruta.append(pred[ruta[-1]])
    ruta.reverse()
    return ruta


def peso_camino(ady, ruta):
    """Suma los pesos de las aristas del camino (verificacion independiente)."""
    total = 0
    for u, v in zip(ruta, ruta[1:]):
        pesos = [w for x, w in ady[u] if x == v]
        if not pesos:
            raise ValueError(f'La arista {u}->{v} no existe')
        total += min(pesos)
    return total


def bellman_ford(aristas, vertices, fuente):
    """Verificacion cruzada independiente (no usa la eleccion greedy)."""
    dist = {v: INF for v in vertices}
    dist[fuente] = 0
    for _ in range(len(vertices) - 1):
        cambio = False
        for u, v, w in aristas:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                cambio = True
        if not cambio:
            break
    return dist


if __name__ == '__main__':
    import sys
    ruta_csv = sys.argv[1] if len(sys.argv) > 1 else 'datos_tarea2/dijkstra_n240.csv'
    ady, aristas = leer_grafo(ruta_csv)
    dist, pred, _ = dijkstra(ady, 'S')
    r = camino(pred, 'S', 'T')
    print(f'|V|={len(ady)} |E|={len(aristas)} costo S->T={dist["T"]}')
    print('camino:', ' -> '.join(r))
    
