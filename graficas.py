# Gráficas a partir de resultados/resultados.csv y resultados/frentes.json
import csv
import json
import matplotlib.pyplot as plt

from comun.instancia import leer_instancia, construir_grafo
from comun.evaluar import recorrido

NOMBRES = {"bb": "Branch and Bound", "geo": "Heurística geométrica", "sa": "Recocido simulado"}
COLORES = {"bb": "#C0392B", "geo": "#2E86C1", "sa": "#27AE60"}
ALGORITMOS = ["bb", "geo", "sa"]
TAMANOS = [10, 15, 20, 25]

# ---- leer resultados
datos = {}
for a in ALGORITMOS:
    datos[a] = {}
f = open("resultados/resultados.csv")
for fila in csv.DictReader(f):
    datos[fila["algoritmo"]][int(fila["n"])] = fila
f.close()

f = open("resultados/frentes.json", encoding="utf-8")
frentes = json.load(f)
f.close()


# ---- 1. tiempo frente a N (escala logarítmica)
plt.figure(figsize=(5, 3.4), dpi=150)
for a in ALGORITMOS:
    ys = []
    for n in TAMANOS:
        ys.append(float(datos[a][n]["tiempo_medio_s"]))
    plt.plot(TAMANOS, ys, marker="o", label=NOMBRES[a], color=COLORES[a])
plt.yscale("log")
plt.axhline(15, color="#999999", linestyle="--", linewidth=1)
plt.text(17.5, 9, "límite del B&B (15 s)", fontsize=7, color="#666666")
plt.xticks(TAMANOS)
plt.xlabel("Número de destinos (N)")
plt.ylabel("Tiempo medio de CPU (s, escala log)")
plt.title("Tiempo frente a N (media de 5 réplicas)", fontsize=10)
plt.grid(alpha=0.3)
plt.legend(fontsize=7)
plt.tight_layout()
plt.savefig("resultados/tiempo.png")
plt.close()


# ---- 2 y 3. hipervolumen y diversidad (barras agrupadas por N)
def barras(columna, desviacion, titulo, eje_y, fichero):
    plt.figure(figsize=(5, 3.4), dpi=150)
    ancho = 0.8
    for k in range(len(ALGORITMOS)):
        a = ALGORITMOS[k]
        xs = []
        ys = []
        errores = []
        for i in range(len(TAMANOS)):
            n = TAMANOS[i]
            xs.append(i * 3.2 + k * ancho)
            ys.append(float(datos[a][n][columna]))
            if desviacion != "":
                errores.append(float(datos[a][n][desviacion]))
            else:
                errores.append(0)
        plt.bar(xs, ys, width=ancho, yerr=errores, capsize=2, label=NOMBRES[a], color=COLORES[a])
    posiciones = []
    for i in range(len(TAMANOS)):
        posiciones.append(i * 3.2 + ancho)
    etiquetas = []
    for n in TAMANOS:
        etiquetas.append("N = " + str(n))
    plt.xticks(posiciones, etiquetas)
    plt.ylabel(eje_y)
    plt.title(titulo, fontsize=10)
    plt.grid(alpha=0.3, axis="y")
    plt.legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(fichero)
    plt.close()


barras("hipervolumen", "hipervolumen_desv", "Hipervolumen dominado (más es mejor)",
       "Hipervolumen (normalizado)", "resultados/hipervolumen.png")
barras("diversidad", "", "Diversidad del frente", "Distancia media entre soluciones",
       "resultados/diversidad.png")


# ---- 4. frentes de N = 20 (distancia frente a riesgo; el número es la cantidad de recargas)
plt.figure(figsize=(5, 3.6), dpi=150)
marcas = {"bb": "s", "geo": "^", "sa": "o"}
for a in ALGORITMOS:
    xs = []
    ys = []
    for sol in frentes["20"][a]:
        xs.append(sol["obj"][0])
        ys.append(sol["obj"][1])
    plt.scatter(xs, ys, marker=marcas[a], s=28, label=NOMBRES[a], color=COLORES[a], alpha=0.75)
for sol in frentes["20"]["sa"]:
    plt.annotate(str(sol["obj"][2]), (sol["obj"][0], sol["obj"][1]), fontsize=6,
                 xytext=(3, 3), textcoords="offset points", color="#1E8449")
plt.xlabel("Distancia total (km)")
plt.ylabel("Riesgo acumulado")
plt.title("Frentes aproximados, N = 20 (número = recargas)", fontsize=10)
plt.grid(alpha=0.3)
plt.legend(fontsize=7)
plt.tight_layout()
plt.savefig("resultados/frentes_n20.png")
plt.close()


# ---- 5. mapa de la instancia N = 15 con la ruta más corta del recocido
inst = leer_instancia("datos/n15.json")
g = construir_grafo(inst)
mejor = None
for sol in frentes["15"]["sa"]:
    if mejor is None or sol["obj"][0] < mejor["obj"][0]:
        mejor = sol

plt.figure(figsize=(5, 5), dpi=150)
for z in inst["zonas_sensibles"]:
    circulo = plt.Circle(z["centro"], z["radio"], color="#F5B041", alpha=0.12 + 0.08 * z["peso"])
    plt.gca().add_patch(circulo)
for pol in inst["no_fly"]:
    xs = []
    ys = []
    for v in pol + [pol[0]]:
        xs.append(v[0])
        ys.append(v[1])
    plt.fill(xs, ys, color="#C0392B", alpha=0.35)
    plt.plot(xs, ys, color="#922B21", linewidth=1)
puntos = recorrido(g, mejor["orden"])
xs = []
ys = []
for p in puntos:
    xs.append(p[0])
    ys.append(p[1])
plt.plot(xs, ys, color="#1F618D", linewidth=1.2)
for p in inst["destinos"]:
    plt.plot(p[0], p[1], "o", color="#1F618D", markersize=4)
for p in inst["estaciones"]:
    plt.plot(p[0], p[1], "s", color="#27AE60", markersize=6)
plt.plot(inst["hub"][0], inst["hub"][1], "*", color="black", markersize=12)
plt.xlim(0, 10)
plt.ylim(0, 10)
plt.gca().set_aspect("equal")
plt.title("N = 15: ruta de menor distancia (" + str(round(mejor["obj"][0], 1)) + " km, recargas: "
          + str(mejor["obj"][2]) + ")", fontsize=9)
plt.xlabel("x (km)")
plt.ylabel("y (km)")
plt.tight_layout()
plt.savefig("resultados/mapa_n15.png")
plt.close()

print("Gráficas guardadas en resultados/")
