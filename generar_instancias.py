# Genera las instancias de prueba en datos/ (mapa de 10 x 10 km).
# Uso: python3 generar_instancias.py
import json
import math
import random

SEMILLA = 7
TAMANOS = [10, 15, 20, 25]
NUM_POLIGONOS = {10: 3, 15: 4, 20: 4, 25: 5}


# Polígono convexo: vértices sobre una circunferencia, en orden de ángulo
def poligono_convexo(cx, cy, radio, lados):
    angulos = []
    for i in range(lados):
        angulos.append(2 * math.pi * i / lados + random.uniform(-0.3, 0.3))
    angulos.sort()
    vertices = []
    for a in angulos:
        vertices.append([round(cx + radio * math.cos(a), 3), round(cy + radio * math.sin(a), 3)])
    return vertices


# punto al azar que no caiga dentro ni muy cerca de una zona no-fly
def punto_libre(circulos):
    while True:
        x = random.uniform(0.3, 9.7)
        y = random.uniform(0.3, 9.7)
        if lejos_de_zonas(x, y, circulos, 0.3):
            return [round(x, 3), round(y, 3)]


def lejos_de_zonas(x, y, circulos, margen):
    for c in circulos:
        if math.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2) < c[2] + margen:
            return False
    return True


def generar(n):
    hub = [5.0, 5.0]
    # zonas no-fly: círculos que no se pisen entre ellos ni con el hub
    circulos = []
    poligonos = []
    while len(poligonos) < NUM_POLIGONOS[n]:
        cx = random.uniform(1.5, 8.5)
        cy = random.uniform(1.5, 8.5)
        r = random.uniform(0.7, 1.3)
        if not lejos_de_zonas(cx, cy, circulos + [[hub[0], hub[1], 0.3]], r + 0.4):
            continue
        circulos.append([cx, cy, r])
        poligonos.append(poligono_convexo(cx, cy, r, random.randint(5, 7)))

    destinos = []
    for i in range(n):
        destinos.append(punto_libre(circulos))
    estaciones = []
    for i in range(3):
        estaciones.append(punto_libre(circulos))

    zonas = []
    for i in range(3):
        zonas.append({
            "centro": [round(random.uniform(1, 9), 3), round(random.uniform(1, 9), 3)],
            "radio": round(random.uniform(1.0, 2.0), 3),
            "peso": random.randint(1, 3),
        })

    return {
        "nombre": "n" + str(n),
        "hub": hub,
        "destinos": destinos,
        "estaciones": estaciones,
        "no_fly": poligonos,
        "zonas_sensibles": zonas,
        "viento": [0.6, 0.3],
        "bateria": {"capacidad": 100, "consumo_km": 6},
    }


if __name__ == "__main__":
    random.seed(SEMILLA)
    for n in TAMANOS:
        inst = generar(n)
        f = open("datos/n" + str(n) + ".json", "w", encoding="utf-8")
        json.dump(inst, f, indent=1)
        f.close()
        print("datos/n" + str(n) + ".json creado")
