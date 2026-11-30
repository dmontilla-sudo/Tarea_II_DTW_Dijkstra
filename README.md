# Tarea 2 – Análisis de Algoritmos: DTW y Dijkstra

Implementación en Python de dos estrategias de diseño de algoritmos aplicadas a problemas de Inteligencia Artificial:

- **Problema 1 – Programación dinámica:** *Dynamic Time Warping* (DTW) para alinear señales unidimensionales de distinta longitud.
- **Problema 2 – Greedy:** algoritmo de Dijkstra con listas de adyacencia y heap binario para planificar rutas en un grafo dirigido con pesos no negativos.

---

## Requisitos

- Python 3.8 o superior.
- Solo se usa la biblioteca estándar (`csv`, `heapq`, `pathlib`, `argparse`). No hay que instalar nada.
- `heapq` se usa únicamente como estructura de heap binario. La lógica de Dijkstra es una implementación propia y no se usan bibliotecas como `networkx`.

## Estructura del repositorio

```
.
├── README.md
├── generar_datos_tarea2.py   # Generador entregado (semillas fijas)
├── dtw.py                    # Problema 1: DTW
├── dijkstra.py               # Problema 2: Dijkstra
├── ejecutar_pruebas.py       # Ejecuta y verifica las 6 instancias
├── resultados.txt            # Salida de referencia de ejecutar_pruebas.py
├── grafo_azul.png            # Figura del grafo de la instancia manual
└── datos_tarea2/             # Se crea al ejecutar el generador
    ├── dtw_manual.csv
    ├── dtw_n40.csv
    ├── dtw_n160.csv
    ├── dijkstra_manual.csv
    ├── dijkstra_n60.csv
    └── dijkstra_n240.csv
```

## Cómo reproducir los resultados

Desde la carpeta raíz del repositorio:

```bash
# 1. Generar los datos (crea datos_tarea2/)
python3 generar_datos_tarea2.py

# 2. Ejecutar todas las pruebas de ambos problemas
python3 ejecutar_pruebas.py
```

El segundo comando imprime:

- **DTW:** la tabla `D` de la instancia manual con el predecesor elegido en cada celda, el alineamiento óptimo, la verificación por fuerza bruta y los resultados de las instancias sintéticas.
- **Dijkstra:** la traza de la instancia manual (orden de fijación, relajaciones exitosas y relajaciones sin mejora estricta), los caminos S→T y sus verificaciones.
- Las dos tablas resumen pedidas en el enunciado.

Si alguna verificación falla, el programa se detiene con un `AssertionError`. Si termina con `Todas las verificaciones pasaron.`, todo resultó correcto.

Para comparar con la salida de referencia:

```bash
python3 ejecutar_pruebas.py > salida.txt
diff salida.txt resultados.txt
```

### Ejecutar una sola instancia

```bash
python3 dtw.py datos_tarea2/dtw_n40.csv
python3 dijkstra.py datos_tarea2/dijkstra_n60.csv
```

Sin argumentos, cada script usa la instancia manual correspondiente.

Si los datos están en otra carpeta: `python3 ejecutar_pruebas.py --datos ruta/a/datos`.

---

## Resultados

### DTW

| Instancia   |   n |   m | Costo mínimo |
|-------------|----:|----:|-------------:|
| Manual      |   4 |   3 |        1.000 |
| Sintético 1 |  40 |  50 |        1.311 |
| Sintético 2 | 160 | 200 |        4.766 |

Alineamiento óptimo de la instancia manual, con X = (1, 2, 3, 8) e Y = (1, 3, 8):

```
(1,1) → (2,1) → (3,2) → (4,3)      costo = 0 + 1 + 0 + 0 = 1
```

### Dijkstra

| Instancia   | \|V\| | \|E\| | Costo S→T | Camino S→T            |
|-------------|------:|------:|----------:|-----------------------|
| Manual      |     7 |    12 |        10 | S→B→A→C→E→T           |
| Sintético 1 |    60 |   240 |        13 | S→V1→V12→T            |
| Sintético 2 |   240 |   960 |        26 | S→V220→V159→T         |

Orden de fijación en la instancia manual: S(0), B(2), A(4), C(5), D(7), E(8), T(10).

![Grafo de la instancia manual](grafo_azul.png)

---

## Verificaciones automáticas

`ejecutar_pruebas.py` comprueba lo siguiente:

**DTW**
- En la instancia manual, el costo de la programación dinámica coincide con el mínimo obtenido al enumerar los 25 alineamientos válidos, y el alineamiento reconstruido es uno de los óptimos.
- En todas las instancias, el camino reconstruido es un alineamiento válido: empieza en (1,1), termina en (n,m) y solo usa pasos (1,0), (0,1) o (1,1).
- La suma de los costos locales del camino es igual a `D[n][m]`.
- La versión que guarda solo dos filas (espacio lineal) entrega el mismo costo mínimo.

**Dijkstra**
- La suma de los pesos de las aristas del camino S→T es igual a `d[T]`.
- Las distancias a todos los vértices coinciden con las de Bellman-Ford, que se usa como método de control independiente.
- Todos los vértices son alcanzables desde S, como garantiza el enunciado.

## Convenciones de desempate

Las fija el enunciado y el código las respeta:

- **DTW:** si hay predecesores con el mismo costo, se prioriza el paso diagonal `(i-1, j-1)`, luego el vertical `(i-1, j)` y al final el horizontal `(i, j-1)`. Se implementa reemplazando el candidato solo cuando otro es estrictamente menor.
- **Dijkstra:**
  - Con distancias tentativas iguales se fija primero el vértice de nombre alfabéticamente menor. El heap ordena tuplas `(distancia, nombre)`. La comparación es lexicográfica entre strings, así que `'V10' < 'V2'`.
  - Si una relajación no mejora estrictamente la distancia, se conserva el predecesor anterior.

## Complejidad (resumen)

El análisis completo y justificado está en el informe PDF.

| Algoritmo | Tiempo | Espacio |
|-----------|--------|---------|
| DTW (tabla + reconstrucción) | Θ(nm) | Θ(nm) |
| DTW (solo costo, dos filas) | Θ(nm) | Θ(min(n, m)) |
| Verificación exhaustiva DTW | exponencial (número de Delannoy) | Θ(n + m) por camino |
| Dijkstra (heap binario, *lazy deletion*) | O((\|V\| + \|E\|) log \|V\|) | O(\|V\| + \|E\|) |

## Informe

El informe con la formulación, la ejecución manual, las demostraciones y el análisis de complejidad está en: _[enlace o ruta al PDF]_.
