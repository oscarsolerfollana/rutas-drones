# Evaluación de una ruta: dado el orden de visita de los destinos, calcula
# (distancia total, riesgo total, número de recargas).
#
# Regla de recarga (la usan los tres algoritmos): antes de cada tramo a->b miramos
# si con la batería que queda llegamos a b y desde b todavía alcanzamos una estación.
# Si no, hacemos un desvío por la estación que añade menos distancia.


# Un tramo de a a b. Devuelve (distancia, riesgo, recargas, batería al llegar)
# o None si no hay forma de hacerlo.
def tramo(g, a, b, bateria, es_ultimo):
    if es_ultimo:
        necesito = g["consumo"][a][b]
    else:
        necesito = g["consumo"][a][b] + g["reserva"][b]

    if bateria >= necesito:
        return g["dist"][a][b], g["riesgo"][a][b], 0, bateria - g["consumo"][a][b]

    # no llega: buscamos la mejor estación para recargar por el camino
    mejor = None
    mejor_extra = 0
    for s in g["estaciones"]:
        if s == a:
            continue
        if g["consumo"][a][s] > bateria:
            continue
        resto = g["capacidad"] - g["consumo"][s][b]
        if not es_ultimo and resto < g["reserva"][b]:
            continue
        if es_ultimo and resto < 0:
            continue
        extra = g["dist"][a][s] + g["dist"][s][b]
        if mejor is None or extra < mejor_extra:
            mejor = s
            mejor_extra = extra
    if mejor is None:
        return None
    s = mejor
    d = g["dist"][a][s] + g["dist"][s][b]
    r = g["riesgo"][a][s] + g["riesgo"][s][b]
    return d, r, 1, g["capacidad"] - g["consumo"][s][b]


# Devuelve una copia de la ruta con el trozo entre las posiciones i y j (incluidas) al revés.
# Es el movimiento 2-opt.
def invertir_trozo(ruta, i, j):
    nueva = list(ruta)
    while i < j:
        aux = nueva[i]
        nueva[i] = nueva[j]
        nueva[j] = aux
        i = i + 1
        j = j - 1
    return nueva


# Evalúa una ruta completa: hub -> orden[0] -> ... -> orden[-1] -> hub
def evaluar(g, orden):
    bateria = g["capacidad"]
    d_total = 0
    r_total = 0
    recargas = 0
    actual = 0
    for i in range(len(orden) + 1):
        if i < len(orden):
            siguiente = orden[i]
            ultimo = False
        else:
            siguiente = 0
            ultimo = True
        res = tramo(g, actual, siguiente, bateria, ultimo)
        if res is None:
            return None
        d_total = d_total + res[0]
        r_total = r_total + res[1]
        recargas = recargas + res[2]
        bateria = res[3]
        actual = siguiente
    return (d_total, r_total, recargas)


# Lista de puntos por los que pasa el dron (para dibujar la ruta en el mapa)
def recorrido(g, orden):
    paradas = []
    bateria = g["capacidad"]
    actual = 0
    secuencia = orden + [0]
    for i in range(len(secuencia)):
        b = secuencia[i]
        ultimo = i == len(secuencia) - 1
        res = tramo(g, actual, b, bateria, ultimo)
        if res[2] == 1:
            # buscamos qué estación eligió (repetimos el cálculo)
            for s in g["estaciones"]:
                if s != actual and abs(g["dist"][actual][s] + g["dist"][s][b] - res[0]) < 1e-9:
                    paradas.append((actual, s))
                    paradas.append((s, b))
                    break
        else:
            paradas.append((actual, b))
        bateria = res[3]
        actual = b
    puntos = []
    for a, b in paradas:
        puntos = puntos + g["caminos"][a][b]
    return puntos
