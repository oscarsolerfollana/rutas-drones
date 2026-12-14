# Branch and Bound multiobjetivo.
#
# Recorre en profundidad todos los órdenes de visita (backtracking). En cada nodo calcula
# una cota optimista de lo que costará terminar la ruta. Si esa cota ya está dominada
# por alguna solución del frente, esa rama no puede dar nada mejor y se poda.
#
# Si termina, el frente es el exacto. Como el número de rutas crece como N!,
# tiene un límite de tiempo: si se agota, devuelve el mejor frente encontrado.
import time

from comun.evaluar import tramo
from comun.pareto import domina, iguales, anadir_al_frente
from geo_heuristic.geo import resolver as heuristica_geo


# Cota inferior de cada nodo: lo mínimo que cuesta llegar a él desde cualquier otro,
# directo o pasando por una estación (por si hay que recargar)
def calcular_cotas(g):
    n = len(g["puntos"])
    N = g["N"]
    cota_d = [0] * (N + 1)
    cota_r = [0] * (N + 1)
    for b in range(N + 1):
        mejor_d = None
        mejor_r = None
        for a in range(N + 1):
            if a == b:
                continue
            opciones = [(g["dist"][a][b], g["riesgo"][a][b])]
            for s in g["estaciones"]:
                if s != a and s != b:
                    opciones.append((g["dist"][a][s] + g["dist"][s][b], g["riesgo"][a][s] + g["riesgo"][s][b]))
            for d, r in opciones:
                if mejor_d is None or d < mejor_d:
                    mejor_d = d
                if mejor_r is None or r < mejor_r:
                    mejor_r = r
        cota_d[b] = mejor_d
        cota_r[b] = mejor_r
    return cota_d, cota_r


def podar(frente, cota):
    for sol in frente:
        if domina(sol["obj"], cota) or iguales(sol["obj"], cota):
            return True
    return False


def explorar(g, est, actual, orden, visitado, d, r, k, bateria, resto_d, resto_r):
    if est["parado"]:
        return
    est["nodos"] = est["nodos"] + 1
    if est["nodos"] % 2000 == 0 and time.process_time() - est["inicio"] > est["limite"]:
        est["parado"] = True
        return

    N = g["N"]
    # ruta completa: volvemos al hub
    if len(orden) == N:
        res = tramo(g, actual, 0, bateria, True)
        if res is None:
            return
        obj = (d + res[0], r + res[1], k + res[2])
        anadir_al_frente(est["frente"], {"orden": list(orden), "obj": obj})
        return

    # cota: lo que llevamos + lo mínimo para llegar a los que faltan y volver al hub
    cota = (d + resto_d + est["cota_d"][0], r + resto_r + est["cota_r"][0], k)
    if podar(est["frente"], cota):
        est["podas"] = est["podas"] + 1
        return

    # probamos primero los destinos más cercanos (así salen antes buenas soluciones)
    candidatos = []
    for b in range(1, N + 1):
        if not visitado[b]:
            candidatos.append((g["dist"][actual][b], b))
    candidatos.sort()

    for dd, b in candidatos:
        res = tramo(g, actual, b, bateria, False)
        if res is None:
            continue
        visitado[b] = True
        orden.append(b)
        explorar(g, est, b, orden, visitado, d + res[0], r + res[1], k + res[2], res[3],
                 resto_d - est["cota_d"][b], resto_r - est["cota_r"][b])
        orden.pop()
        visitado[b] = False


def resolver(g, limite_segundos=15):
    cota_d, cota_r = calcular_cotas(g)
    N = g["N"]
    # empezamos con las rutas de la heurística geométrica como cota: así se poda
    # desde el principio en vez de esperar a encontrar buenas soluciones por nuestra cuenta
    iniciales, nada = heuristica_geo(g)
    est = {
        "frente": iniciales,
        "cota_d": cota_d,
        "cota_r": cota_r,
        "inicio": time.process_time(),
        "limite": limite_segundos,
        "parado": False,
        "nodos": 0,
        "podas": 0,
    }
    resto_d = 0
    resto_r = 0
    for b in range(1, N + 1):
        resto_d = resto_d + cota_d[b]
        resto_r = resto_r + cota_r[b]
    visitado = [False] * (N + 1)
    explorar(g, est, 0, [], visitado, 0, 0, 0, g["capacidad"], resto_d, resto_r)
    info = {"completo": not est["parado"], "nodos": est["nodos"], "podas": est["podas"]}
    return est["frente"], info
