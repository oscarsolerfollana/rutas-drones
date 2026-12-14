# Funciones geométricas (tema 7): orientación, intersección de segmentos,
# punto dentro de polígono y grafo de visibilidad con Dijkstra.
import math

EPS = 1e-9


def distancia(p, q):
    return math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)


# Devuelve 1 si p, q, r giran a la izquierda, -1 si giran a la derecha y 0 si están alineados
def orientacion(p, q, r):
    v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if v > EPS:
        return 1
    if v < -EPS:
        return -1
    return 0


# ¿Se cortan los segmentos p1-p2 y q1-q2? (solo cortes "de verdad", no si se tocan en un extremo)
def se_cortan(p1, p2, q1, q2):
    o1 = orientacion(p1, p2, q1)
    o2 = orientacion(p1, p2, q2)
    o3 = orientacion(q1, q2, p1)
    o4 = orientacion(q1, q2, p2)
    if o1 == 0 or o2 == 0 or o3 == 0 or o4 == 0:
        return False
    return o1 != o2 and o3 != o4


# Punto dentro de polígono con el método del rayo: contamos cuántas veces
# una semirrecta horizontal desde el punto corta los lados del polígono
def punto_dentro(p, poligono):
    dentro = False
    n = len(poligono)
    for i in range(n):
        a = poligono[i]
        b = poligono[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]):
            x_corte = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if p[0] < x_corte:
                dentro = not dentro
    return dentro


# Un segmento es válido si no cruza ningún lado de ninguna zona no-fly
# y ninguno de sus puntos intermedios cae dentro (por si pasa justo por un vértice)
def segmento_libre(p, q, poligonos):
    for pol in poligonos:
        n = len(pol)
        for i in range(n):
            if se_cortan(p, q, pol[i], pol[(i + 1) % n]):
                return False
        for t in [0.1, 0.3, 0.5, 0.7, 0.9]:
            m = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
            if punto_dentro(m, pol):
                return False
    return True


# Vértices de los polígonos desplazados un poco hacia fuera.
# Sirven de puntos de paso para rodear las zonas no-fly sin tocarlas.
def puntos_de_paso(poligonos, margen=0.1):
    puntos = []
    for pol in poligonos:
        cx = 0
        cy = 0
        for v in pol:
            cx = cx + v[0]
            cy = cy + v[1]
        cx = cx / len(pol)
        cy = cy / len(pol)
        for v in pol:
            dx = v[0] - cx
            dy = v[1] - cy
            largo = math.sqrt(dx * dx + dy * dy)
            puntos.append((v[0] + dx / largo * margen, v[1] + dy / largo * margen))
    return puntos


# Grafo de visibilidad: une cada par de puntos que se "ven" (el segmento no cruza ninguna zona)
def grafo_visibilidad(puntos, poligonos):
    n = len(puntos)
    vecinos = []
    for i in range(n):
        vecinos.append([])
    for i in range(n):
        for j in range(i + 1, n):
            if segmento_libre(puntos[i], puntos[j], poligonos):
                d = distancia(puntos[i], puntos[j])
                vecinos[i].append((j, d))
                vecinos[j].append((i, d))
    return vecinos


# Dijkstra sencillo (sin montículo, el grafo es pequeño).
# Devuelve las distancias y el anterior de cada nodo para reconstruir los caminos.
def dijkstra(vecinos, origen):
    n = len(vecinos)
    dist = [math.inf] * n
    anterior = [-1] * n
    hecho = [False] * n
    dist[origen] = 0
    for vuelta in range(n):
        u = -1
        for i in range(n):
            if not hecho[i] and (u == -1 or dist[i] < dist[u]):
                u = i
        if u == -1 or dist[u] == math.inf:
            break
        hecho[u] = True
        for v, d in vecinos[u]:
            if dist[u] + d < dist[v]:
                dist[v] = dist[u] + d
                anterior[v] = u
    return dist, anterior


def reconstruir_camino(anterior, destino):
    camino = []
    v = destino
    while v != -1:
        camino.append(v)
        v = anterior[v]
    camino.reverse()
    return camino
