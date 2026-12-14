# Experimentos: para cada instancia y algoritmo mide el tiempo medio (5 réplicas),
# la memoria pico y la calidad del frente (hipervolumen y diversidad).
# Guarda resultados/resultados.csv y resultados/frentes.json
import csv
import json
import math
import time
import tracemalloc

from comun.instancia import leer_instancia, construir_grafo
from comun.pareto import normalizar, hipervolumen, diversidad
from exact_bb.bb import resolver as branch_and_bound
from geo_heuristic.geo import resolver as heuristica_geo
from metaheuristic.recocido import resolver as recocido

INSTANCIAS = ["datos/n10.json", "datos/n15.json", "datos/n20.json", "datos/n25.json"]
ALGORITMOS = ["bb", "geo", "sa"]
REPLICAS = 5
LIMITE_BB = 15   # segundos


def ejecutar(nombre, g, replica):
    if nombre == "bb":
        return branch_and_bound(g, LIMITE_BB)
    elif nombre == "geo":
        return heuristica_geo(g)
    else:
        return recocido(g, replica)   # la semilla cambia en cada réplica


def media_y_desviacion(valores):
    media = sum(valores) / len(valores)
    suma = 0
    for v in valores:
        suma = suma + (v - media) ** 2
    return media, math.sqrt(suma / len(valores))


def main():
    filas = []
    frentes_guardados = {}
    for ruta in INSTANCIAS:
        inst = leer_instancia(ruta)
        g = construir_grafo(inst)
        n = g["N"]
        print("Instancia N =", n)

        datos = {}
        for nombre in ALGORITMOS:
            tiempos = []
            frentes = []
            infos = []
            for replica in range(1, REPLICAS + 1):
                inicio = time.process_time()
                frente, info = ejecutar(nombre, g, replica)
                tiempos.append(time.process_time() - inicio)
                frentes.append(frente)
                infos.append(info)
            # memoria pico en una ejecución aparte (tracemalloc hace el programa más lento)
            tracemalloc.start()
            ejecutar(nombre, g, 1)
            actual, pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            datos[nombre] = {"tiempos": tiempos, "frentes": frentes, "infos": infos, "memoria": pico / 1024}
            print("  ", nombre, "tiempo medio:", round(sum(tiempos) / REPLICAS, 3), "s")

        # punto ideal y nadir con todas las soluciones de todos los algoritmos,
        # para normalizar igual a los tres
        todos = []
        for nombre in ALGORITMOS:
            for frente in datos[nombre]["frentes"]:
                for sol in frente:
                    todos.append(sol["obj"])
        ideal = []
        nadir = []
        for m in range(3):
            valores = []
            for p in todos:
                valores.append(p[m])
            ideal.append(min(valores))
            nadir.append(max(valores))

        frentes_guardados[str(n)] = {}
        for nombre in ALGORITMOS:
            hvs = []
            divs = []
            tamanos = []
            for frente in datos[nombre]["frentes"]:
                puntos = []
                for sol in frente:
                    puntos.append(sol["obj"])
                normal = normalizar(puntos, ideal, nadir)
                hvs.append(hipervolumen(normal))
                divs.append(diversidad(normal))
                tamanos.append(len(frente))
            t_media, t_desv = media_y_desviacion(datos[nombre]["tiempos"])
            hv_media, hv_desv = media_y_desviacion(hvs)
            div_media, div_desv = media_y_desviacion(divs)
            completo = ""
            if nombre == "bb":
                completo = datos[nombre]["infos"][0]["completo"]
            filas.append([n, nombre, round(t_media, 4), round(t_desv, 4), round(datos[nombre]["memoria"], 1),
                          round(hv_media, 4), round(hv_desv, 4), round(div_media, 4),
                          round(sum(tamanos) / len(tamanos), 1), completo])
            frentes_guardados[str(n)][nombre] = datos[nombre]["frentes"][0]

    f = open("resultados/resultados.csv", "w", newline="")
    escritor = csv.writer(f)
    escritor.writerow(["n", "algoritmo", "tiempo_medio_s", "tiempo_desv_s", "memoria_pico_kib",
                       "hipervolumen", "hipervolumen_desv", "diversidad", "tam_frente", "bb_completo"])
    for fila in filas:
        escritor.writerow(fila)
    f.close()

    f = open("resultados/frentes.json", "w", encoding="utf-8")
    json.dump(frentes_guardados, f)
    f.close()
    print("Resultados guardados en resultados/resultados.csv y resultados/frentes.json")


main()
