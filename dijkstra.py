#!/usr/bin/env python3
"""Problema 2: Dijkstra con listas de adyacencia y heap binario (heapq).

Implementacion propia: heapq solo aporta la estructura de heap binario.
El heap guarda tuplas (distancia, nombre). Cada mejora estricta inserta una
nueva entrada; al extraer se descartan las entradas obsoletas o ya fijadas
(eliminacion perezosa). El heap tiene a lo mas |E| + 1 entradas.

Desempates exigidos por el enunciado:
  * Con igual distancia tentativa se fija primero el vertice de nombre
    alfabeticamente menor (comparacion lexicografica de la tupla).
  * Si una relajacion no mejora ESTRICTAMENTE, se conserva el predecesor.

El algoritmo rechaza pesos negativos, pues con ellos la eleccion greedy
deja de ser segura.
"""
import csv
import heapq
from pathlib import Path

INF = float('inf')


def construir_grafo(aristas):
    """Construye listas de adyacencia a partir de (u, v, w).
    Lanza ValueError si hay un peso negativo."""
    ady = {}
    for u, v, w in aristas:
        if w < 0:
            raise ValueError(f'Peso negativo en {u}->{v}: Dijkstra no aplica')
        ady.setdefault(u, []).append((v, w))
        ady.setdefault(v, [])
    return ady


def leer_grafo(ruta):
    """Lee origen,destino,costo. Devuelve (adyacencia, lista de aristas)."""
    with Path(ruta).open(encoding='utf-8') as f:
        aristas = [(fila['origen'], fila['destino'], int(fila['costo']))
                   for fila in csv.DictReader(f)]
    return construir_grafo(aristas), aristas


def dijkstra(ady, fuente, traza=None):
    """Distancias minimas desde `fuente` a todos los vertices.

    Devuelve (dist, pred, orden_fijacion). Si `traza` es una lista, se le
    agregan los eventos ('fija', u, d), ('relaja', u, v, d_antigua, d_nueva)
    y ('sin_mejora', u, v, d_actual, d_propuesta).
    """
    for u in ady:
        for _, w in ady[u]:
            if w < 0:
                raise ValueError('Dijkstra requiere pesos no negativos')
    dist = {v: INF for v in ady}
    pred = {v: None for v in ady}
    fijado = {v: False for v in ady}
    dist[fuente] = 0
    heap = [(0, fuente)]
    orden = []

    while heap:
        d, u = heapq.heappop(heap)
        if fijado[u]:            # entrada obsoleta (eliminacion perezosa)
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
    """Recupera el camino fuente -> destino siguiendo predecesores. O(|V|)."""
    if destino != fuente and pred.get(destino) is None:
        return None
    ruta = [destino]
    while ruta[-1] != fuente:
        ruta.append(pred[ruta[-1]])
    ruta.reverse()
    return ruta


def peso_camino(ady, ruta):
    """Suma los pesos originales de las aristas del camino."""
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
    ruta_csv = sys.argv[1] if len(sys.argv) > 1 else 'datos_tarea2/dijkstra_manual.csv'
    ady, aristas = leer_grafo(ruta_csv)
    dist, pred, _ = dijkstra(ady, 'S')
    r = camino(pred, 'S', 'T')
    print(f'|V|={len(ady)} |E|={len(aristas)} costo S->T={dist["T"]}')
    print('camino:', ' -> '.join(r) if r else 'T no alcanzable')
