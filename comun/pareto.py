# Utilidades de optimización multiobjetivo: dominancia de Pareto, frente no dominado,
# distancia de crowding (la de NSGA-II), hipervolumen y diversidad.
# Todos los objetivos se minimizan: (distancia, riesgo, recargas).
import math


def domina(a, b):
    mejor_en_alguno = False
    for i in range(len(a)):
        if a[i] > b[i] + 1e-9:
            return False
        if a[i] < b[i] - 1e-9:
            mejor_en_alguno = True
    return mejor_en_alguno


def iguales(a, b):
    for i in range(len(a)):
        if abs(a[i] - b[i]) > 1e-9:
            return False
    return True


# Intenta meter una solución en el frente. Devuelve True si entra.
# Cada solución es un diccionario {"orden": [...], "obj": (d, r, k)}
def anadir_al_frente(frente, sol):
    for otra in frente:
        if domina(otra["obj"], sol["obj"]) or iguales(otra["obj"], sol["obj"]):
            return False
    i = 0
    while i < len(frente):
        if domina(sol["obj"], frente[i]["obj"]):
            frente.pop(i)
        else:
            i = i + 1
    frente.append(sol)
    return True


# Distancia de crowding de NSGA-II: cuánto "hueco" hay alrededor de cada solución
def crowding(frente):
    n = len(frente)
    dist = [0.0] * n
    if n <= 2:
        return [math.inf] * n
    for m in range(3):
        # ordenamos los índices según el objetivo m
        pares = []
        for i in range(n):
            pares.append((frente[i]["obj"][m], i))
        pares.sort()
        indices = []
        for valor, i in pares:
            indices.append(i)
        minimo = frente[indices[0]]["obj"][m]
        maximo = frente[indices[-1]]["obj"][m]
        dist[indices[0]] = math.inf
        dist[indices[-1]] = math.inf
        if maximo - minimo == 0:
            continue
        for k in range(1, n - 1):
            antes = frente[indices[k - 1]]["obj"][m]
            despues = frente[indices[k + 1]]["obj"][m]
            dist[indices[k]] = dist[indices[k]] + (despues - antes) / (maximo - minimo)
    return dist


# Si el frente es muy grande quitamos las soluciones más "amontonadas"
def recortar(frente, maximo):
    while len(frente) > maximo:
        c = crowding(frente)
        peor = 0
        for i in range(len(c)):
            if c[i] < c[peor]:
                peor = i
        frente.pop(peor)


# Normaliza los objetivos entre 0 (ideal) y 1 (nadir) para poder comparar
def normalizar(puntos, ideal, nadir):
    resultado = []
    for p in puntos:
        q = []
        for i in range(3):
            rango = nadir[i] - ideal[i]
            if rango == 0:
                rango = 1
            q.append((p[i] - ideal[i]) / rango)
        resultado.append(q)
    return resultado


# Hipervolumen en 2D (minimizando) respecto al punto de referencia
def hipervolumen_2d(puntos, ref):
    ordenados = sorted(puntos)
    area = 0
    mejor_y = ref[1]
    for p in ordenados:
        if p[0] < ref[0] and p[1] < mejor_y:
            area = area + (ref[0] - p[0]) * (mejor_y - p[1])
            mejor_y = p[1]
    return area


# Hipervolumen en 3D por "rebanadas": se ordena por el tercer objetivo y
# cada rebanada es un hipervolumen 2D por su grosor
def hipervolumen(puntos, ref=(1.1, 1.1, 1.1)):
    validos = []
    for p in puntos:
        if p[0] < ref[0] and p[1] < ref[1] and p[2] < ref[2]:
            validos.append(p)
    # ordenamos por el tercer objetivo
    pares = []
    for p in validos:
        pares.append((p[2], p[0], p[1]))
    pares.sort()
    validos = []
    for z, x, y in pares:
        validos.append((x, y, z))
    total = 0
    for i in range(len(validos)):
        z = validos[i][2]
        if i + 1 < len(validos):
            z_sig = validos[i + 1][2]
        else:
            z_sig = ref[2]
        if z_sig == z:
            continue
        hasta_aqui = []
        for p in validos[:i + 1]:
            hasta_aqui.append((p[0], p[1]))
        total = total + hipervolumen_2d(hasta_aqui, ref) * (z_sig - z)
    return total


# Diversidad: distancia media entre todas las parejas de soluciones (normalizadas)
def diversidad(puntos):
    n = len(puntos)
    if n < 2:
        return 0
    suma = 0
    parejas = 0
    for i in range(n):
        for j in range(i + 1, n):
            d = 0
            for m in range(3):
                d = d + (puntos[i][m] - puntos[j][m]) ** 2
            suma = suma + math.sqrt(d)
            parejas = parejas + 1
    return suma / parejas
