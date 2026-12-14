# Recocido simulado multiobjetivo (metaheurística aleatorizada).
#
# Se lanza varias veces, cada una con unos pesos distintos para distancia, riesgo y
# recargas, así cada ejecución "tira" hacia una zona distinta del frente.
# Empieza desde las rutas de la heurística geométrica y las va refinando:
#   - vecino: invertir un trozo de la ruta (2-opt) o cambiar dos destinos de sitio
#   - si el vecino es mejor se acepta; si es peor, se acepta con probabilidad exp(-delta / T)
#   - la temperatura T baja poco a poco
# Todas las soluciones que se visitan se intentan meter en un archivo de Pareto,
# que se limita a 40 soluciones usando la distancia de crowding de NSGA-II.
import math
import random

from comun.evaluar import evaluar, invertir_trozo
from comun.pareto import anadir_al_frente, recortar
from geo_heuristic.geo import resolver as heuristica_geo

ITERACIONES = 3000
T_INICIAL = 0.05
ENFRIAMIENTO = 0.998
TAM_ARCHIVO = 40
PESOS = [
    (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.5, 0.5, 0.0),
    (0.7, 0.3, 0.0), (0.3, 0.7, 0.0), (0.4, 0.4, 0.2),
]


def coste(obj, pesos, base):
    if obj is None:
        return math.inf
    return pesos[0] * obj[0] / base[0] + pesos[1] * obj[1] / base[1] + pesos[2] * obj[2] / base[2]


def vecino(orden):
    i = random.randint(0, len(orden) - 1)
    j = random.randint(0, len(orden) - 1)
    if i > j:
        aux = i
        i = j
        j = aux
    if random.random() < 0.5:
        # 2-opt: damos la vuelta al trozo entre i y j
        return invertir_trozo(orden, i, j)
    # intercambio de dos destinos
    nuevo = list(orden)
    aux = nuevo[i]
    nuevo[i] = nuevo[j]
    nuevo[j] = aux
    return nuevo


def resolver(g, semilla=1):
    random.seed(semilla)
    iniciales, info = heuristica_geo(g)

    archivo = []
    for sol in iniciales:
        anadir_al_frente(archivo, {"orden": list(sol["orden"]), "obj": sol["obj"]})

    # valores de referencia para que los tres objetivos pesen parecido
    base = [1, 1, 1]
    for m in range(3):
        suma = 0
        for sol in iniciales:
            suma = suma + sol["obj"][m]
        base[m] = suma / len(iniciales)
        if base[m] == 0:
            base[m] = 1

    for pesos in PESOS:
        # partimos de la mejor ruta inicial para estos pesos
        actual = None
        for sol in iniciales:
            if actual is None or coste(sol["obj"], pesos, base) < coste(actual["obj"], pesos, base):
                actual = sol
        orden = list(actual["orden"])
        c_actual = coste(actual["obj"], pesos, base)
        T = T_INICIAL
        for it in range(ITERACIONES):
            nuevo = vecino(orden)
            obj = evaluar(g, nuevo)
            c_nuevo = coste(obj, pesos, base)
            if c_nuevo == math.inf:
                continue
            delta = c_nuevo - c_actual
            if delta <= 0 or random.random() < math.exp(-delta / T):
                orden = nuevo
                c_actual = c_nuevo
            anadir_al_frente(archivo, {"orden": nuevo, "obj": obj})
            if len(archivo) > TAM_ARCHIVO:
                recortar(archivo, TAM_ARCHIVO)
            T = T * ENFRIAMIENTO
    return archivo, {}
