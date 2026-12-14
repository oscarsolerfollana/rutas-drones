# Planificación multiobjetivo de rutas de drones

Actividad 2 de algoritmia. Un dron sale del hub, visita todos los destinos una sola vez y vuelve, evitando las zonas no-fly. Se buscan las rutas que mejor equilibran tres objetivos a minimizar:

1. **Distancia total** (km)
2. **Riesgo acumulado** al sobrevolar zonas sensibles
3. **Número de recargas** de batería

Como los objetivos chocan entre sí, no hay una única ruta óptima: cada algoritmo devuelve una **aproximación a la frontera de Pareto**.

## Estructura

```
comun/            modelo compartido
  geometria.py      intersección de segmentos, punto en polígono, grafo de visibilidad, Dijkstra
  instancia.py      lee el .json y construye el grafo dirigido con pesos <distancia, riesgo, consumo>
  evaluar.py        evalúa una ruta e inserta las recargas cuando hacen falta
  pareto.py         dominancia, frente no dominado, crowding (NSGA-II), hipervolumen, diversidad
exact_bb/         branch and bound multiobjetivo con poda por cotas (exacto si termina)
geo_heuristic/    heurística geométrica: barrido angular, vecino más cercano y desenredado de cruces
metaheuristic/    recocido simulado multiobjetivo con archivo de Pareto
datos/            instancias n10, n15, n20 y n25 (.json)
tests/            pruebas (incluye comparar el B&B con fuerza bruta)
resultados/       CSV, frentes y gráficas de los experimentos
```

## Cómo ejecutarlo

Hace falta Python 3.10 o superior. Los algoritmos no usan ninguna librería; solo las gráficas usan matplotlib.

```bash
pip install -r requirements.txt            # solo la primera vez
make run                                   # los tres algoritmos sobre datos/n10.json
make run INST=datos/n20.json               # con otra instancia
python3 main.py datos/n15.json sa          # un solo algoritmo: bb, geo o sa
make test                                  # pruebas
make todo                                  # pruebas + experimentos + gráficas (unos 6 minutos)
```

`make run` muestra cada frente por pantalla y lo guarda en `resultados/frente_<instancia>.json`.

## Formato de las instancias

```json
{
 "nombre": "n10",
 "hub": [5.0, 5.0],
 "destinos": [[x, y], ...],
 "estaciones": [[x, y], ...],
 "no_fly": [[[x, y], [x, y], ...], ...],
 "zonas_sensibles": [{"centro": [x, y], "radio": 1.5, "peso": 2}, ...],
 "viento": [0.6, 0.3],
 "bateria": {"capacidad": 100, "consumo_km": 6}
}
```

Coordenadas en km sobre un mapa de 10 × 10 km. Las zonas no-fly son polígonos convexos. La batería va en % y el consumo depende del viento (a favor gasta menos y en contra, más), por eso el grafo es dirigido. Las instancias se generan con `make instancias` (semilla fija).

## Experimentos

- 4 instancias: N = 10, 15, 20 y 25 destinos, con 3 a 5 zonas no-fly y 3 estaciones (más el hub).
- 5 réplicas por algoritmo e instancia; el recocido usa una semilla distinta en cada una.
- Tiempo de CPU con `time.process_time()` y memoria pico con `tracemalloc`.
- Calidad: hipervolumen (objetivos normalizados, referencia 1,1) y diversidad (distancia media entre soluciones).
- El branch and bound tiene un límite de 15 s; con N = 10 termina y da el frente exacto.
