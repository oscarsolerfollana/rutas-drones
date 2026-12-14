# Heurística geométrica: construye rutas factibles muy rápido aprovechando la geometría.
#
# 1. Grafo de visibilidad (en comun/): los caminos entre puntos rodean las zonas no-fly
#    usando los tests de intersección de segmentos.
# 2. Barrido angular: visitar los destinos ordenados por el ángulo que forman con el hub
#    (en los dos sentidos de giro).
# 3. Vecino más cercano con distintos pesos entre distancia y riesgo.
# 4. Desenredado: si dos tramos de la ruta se cruzan, se da la vuelta al trozo entre
#    ellos (movimiento 2-opt). En el plano, una ruta que se cruza nunca es la más corta.
# Al final nos quedamos solo con las rutas no dominadas.
import math

from comun.evaluar import evaluar, invertir_trozo
from comun.geometria import se_cortan
from comun.pareto import anadir_al_frente

PESOS = [0.0, 0.25, 0.5, 0.75, 1.0]   # peso de la distancia (el resto es riesgo)


# empieza en el destino "inicio" y sigue girando alrededor del hub
def barrido_angular(g, sentido, inicio):
    hub = g["puntos"][0]
    lista = []
    for b in range(1, g["N"] + 1):
        p = g["puntos"][b]
        angulo = math.atan2(p[1] - hub[1], p[0] - hub[0])
        lista.append((sentido * angulo, b))
    lista.sort()
    orden = []
    for angulo, b in lista:
        orden.append(b)
    k = orden.index(inicio)
    return orden[k:] + orden[:k]


# vecino más cercano empezando por el destino "primero"
def vecino_mas_cercano(g, peso_d, escala_d, escala_r, primero):
    actual = primero
    pendientes = list(range(1, g["N"] + 1))
    pendientes.remove(primero)
    orden = [primero]
    while len(pendientes) > 0:
        mejor = None
        mejor_coste = 0
        for b in pendientes:
            coste = peso_d * g["dist"][actual][b] / escala_d + (1 - peso_d) * g["riesgo"][actual][b] / escala_r
            if mejor is None or coste < mejor_coste:
                mejor = b
                mejor_coste = coste
        orden.append(mejor)
        pendientes.remove(mejor)
        actual = mejor
    return orden


# Coste para comparar dos rutas cuando desenredamos (suma ponderada normalizada)
def coste_escalar(obj, peso_d, escala_d, escala_r):
    if obj is None:
        return math.inf
    return peso_d * obj[0] / escala_d + (1 - peso_d) * obj[1] / escala_r + 0.05 * obj[2]


def desenredar(g, orden, peso_d, escala_d, escala_r):
    puntos = g["puntos"]
    ruta = list(orden)
    mejor_coste = coste_escalar(evaluar(g, ruta), peso_d, escala_d, escala_r)
    mejora = True
    vueltas = 0
    while mejora and vueltas < 50:
        mejora = False
        vueltas = vueltas + 1
        completa = [0] + ruta + [0]
        for i in range(len(completa) - 3):
            for j in range(i + 2, len(completa) - 1):
                a = puntos[completa[i]]
                b = puntos[completa[i + 1]]
                c = puntos[completa[j]]
                d = puntos[completa[j + 1]]
                if se_cortan(a, b, c, d):
                    # damos la vuelta al trozo entre los dos tramos que se cruzan
                    # (en "completa" el hub está al principio y al final, por eso i y j - 1)
                    nueva = invertir_trozo(ruta, i, j - 1)
                    coste = coste_escalar(evaluar(g, nueva), peso_d, escala_d, escala_r)
                    if coste < mejor_coste:
                        ruta = nueva
                        mejor_coste = coste
                        mejora = True
                        break
            if mejora:
                break
    return ruta


def resolver(g):
    # escalas para poder sumar distancia y riesgo (media de todas las aristas)
    suma_d = 0
    suma_r = 0
    cuantas = 0
    for a in range(g["N"] + 1):
        for b in range(g["N"] + 1):
            if a != b:
                suma_d = suma_d + g["dist"][a][b]
                suma_r = suma_r + g["riesgo"][a][b]
                cuantas = cuantas + 1
    escala_d = suma_d / cuantas
    escala_r = suma_r / cuantas
    if escala_r == 0:
        escala_r = 1

    # rutas candidatas: barridos en los dos sentidos y vecino más cercano con cada peso,
    # probando a empezar por cada destino
    candidatas = []
    for primero in range(1, g["N"] + 1):
        candidatas.append((barrido_angular(g, 1, primero), 0.5))
        candidatas.append((barrido_angular(g, -1, primero), 0.5))
        for peso in PESOS:
            candidatas.append((vecino_mas_cercano(g, peso, escala_d, escala_r, primero), peso))

    frente = []
    for orden, peso in candidatas:
        obj = evaluar(g, orden)
        if obj is not None:
            anadir_al_frente(frente, {"orden": orden, "obj": obj})
        ruta = desenredar(g, orden, peso, escala_d, escala_r)
        obj = evaluar(g, ruta)
        if obj is not None:
            anadir_al_frente(frente, {"orden": ruta, "obj": obj})
    return frente, {"candidatas": len(candidatas)}
