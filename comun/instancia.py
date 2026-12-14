# Lectura de una instancia .json y construcción del grafo dirigido ponderado.
#
# Nodos del grafo:  0 = hub,  1..N = destinos,  N+1..N+S = estaciones de recarga
# Cada arista i->j tiene un peso vectorial <distancia, riesgo, consumo>:
#   - distancia: camino más corto que rodea las zonas no-fly (grafo de visibilidad)
#   - riesgo: cuánto tramo del camino pasa por zonas sensibles, por su peso
#   - consumo: % de batería; depende del viento, por eso i->j y j->i no cuestan lo mismo
import json
import math

from comun.geometria import distancia, puntos_de_paso, grafo_visibilidad, dijkstra, reconstruir_camino

MUESTRAS_RIESGO = 20   # puntos que miramos en cada segmento para calcular el riesgo


def leer_instancia(ruta):
    f = open(ruta, encoding="utf-8")
    datos = json.load(f)
    f.close()
    return datos


def riesgo_segmento(p, q, zonas):
    largo = distancia(p, q)
    riesgo = 0
    for k in range(MUESTRAS_RIESGO):
        t = (k + 0.5) / MUESTRAS_RIESGO
        x = p[0] + t * (q[0] - p[0])
        y = p[1] + t * (q[1] - p[1])
        for z in zonas:
            if distancia((x, y), z["centro"]) <= z["radio"]:
                riesgo = riesgo + z["peso"] * largo / MUESTRAS_RIESGO
    return riesgo


# Consumo de un segmento: % por km, más caro con viento en contra y más barato a favor
def consumo_segmento(p, q, inst):
    largo = distancia(p, q)
    if largo == 0:
        return 0
    vx = inst["viento"][0]
    vy = inst["viento"][1]
    # componente del viento en la dirección del vuelo (entre -1 y 1)
    a_favor = ((q[0] - p[0]) * vx + (q[1] - p[1]) * vy) / largo
    factor = 1 - 0.3 * a_favor
    return largo * inst["bateria"]["consumo_km"] * factor


def construir_grafo(inst):
    hub = inst["hub"]
    destinos = inst["destinos"]
    estaciones = inst["estaciones"]
    poligonos = inst["no_fly"]
    zonas = inst["zonas_sensibles"]

    importantes = [hub] + destinos + estaciones
    n = len(importantes)
    paso = puntos_de_paso(poligonos)
    todos = importantes + paso
    vecinos = grafo_visibilidad(todos, poligonos)

    dist = []
    riesgo = []
    consumo = []
    caminos = []
    for i in range(n):
        d_i, anterior = dijkstra(vecinos, i)
        fila_d = []
        fila_r = []
        fila_c = []
        fila_cam = []
        for j in range(n):
            camino = reconstruir_camino(anterior, j)
            r = 0
            c = 0
            for k in range(len(camino) - 1):
                p = todos[camino[k]]
                q = todos[camino[k + 1]]
                r = r + riesgo_segmento(p, q, zonas)
                c = c + consumo_segmento(p, q, inst)
            fila_d.append(d_i[j])
            fila_r.append(r)
            fila_c.append(c)
            puntos_camino = []
            for k in camino:
                puntos_camino.append(todos[k])
            fila_cam.append(puntos_camino)
        dist.append(fila_d)
        riesgo.append(fila_r)
        consumo.append(fila_c)
        caminos.append(fila_cam)

    N = len(destinos)
    g = {
        "N": N,
        "puntos": importantes,
        "dist": dist,
        "riesgo": riesgo,
        "consumo": consumo,
        "caminos": caminos,
        "capacidad": inst["bateria"]["capacidad"],
        # el hub también sirve para recargar
        "estaciones": [0] + list(range(N + 1, n)),
    }

    # reserva[b]: batería mínima para ir desde b a la estación más cercana
    g["reserva"] = []
    for b in range(n):
        mejor = math.inf
        for s in g["estaciones"]:
            if s != b and consumo[b][s] < mejor:
                mejor = consumo[b][s]
        if b in g["estaciones"]:
            mejor = 0
        g["reserva"].append(mejor)
    return g
