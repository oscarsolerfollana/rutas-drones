# Ejecuta los tres algoritmos sobre una instancia .json y muestra los frentes de Pareto.
# Uso:  python3 main.py datos/n10.json
#       python3 main.py datos/n10.json bb        (solo un algoritmo: bb, geo o sa)
import json
import sys
import time

from comun.instancia import leer_instancia, construir_grafo
from exact_bb.bb import resolver as branch_and_bound
from geo_heuristic.geo import resolver as heuristica_geo
from metaheuristic.recocido import resolver as recocido


def ejecutar(nombre, g):
    if nombre == "bb":
        return branch_and_bound(g)
    elif nombre == "geo":
        return heuristica_geo(g)
    else:
        return recocido(g, 1)


def mostrar(nombre, frente, segundos, info):
    print()
    print("=== " + nombre + " (" + str(round(segundos, 3)) + " s, " + str(len(frente)) + " soluciones) " + str(info))
    ordenado = []
    for sol in frente:
        ordenado.append((sol["obj"], sol["orden"]))
    ordenado.sort()
    for obj, orden in ordenado:
        print("  ", round(obj[0], 2), "km  riesgo", round(obj[1], 2), " recargas", obj[2], " ", orden)


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 main.py <instancia.json> [bb|geo|sa]")
        return
    ruta = sys.argv[1]
    algoritmos = ["geo", "sa", "bb"]
    if len(sys.argv) > 2:
        algoritmos = [sys.argv[2]]

    inst = leer_instancia(ruta)
    g = construir_grafo(inst)
    print("Instancia " + inst["nombre"] + ": " + str(g["N"]) + " destinos, "
          + str(len(inst["no_fly"])) + " zonas no-fly, " + str(len(inst["estaciones"])) + " estaciones")

    salida = {}
    for nombre in algoritmos:
        inicio = time.process_time()
        frente, info = ejecutar(nombre, g)
        segundos = time.process_time() - inicio
        mostrar(nombre, frente, segundos, info)
        salida[nombre] = frente

    fichero = "resultados/frente_" + inst["nombre"] + ".json"
    f = open(fichero, "w", encoding="utf-8")
    json.dump(salida, f, indent=1)
    f.close()
    print()
    print("Frentes guardados en " + fichero)


main()
