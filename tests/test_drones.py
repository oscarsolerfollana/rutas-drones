# Pruebas. Se ejecutan con: python3 -m unittest -v tests.test_drones
import itertools
import unittest

from comun.geometria import se_cortan, punto_dentro, segmento_libre
from comun.instancia import leer_instancia, construir_grafo
from comun.evaluar import evaluar
from comun.pareto import domina, anadir_al_frente, hipervolumen, hipervolumen_2d
from exact_bb.bb import resolver as branch_and_bound
from geo_heuristic.geo import resolver as heuristica_geo
from metaheuristic.recocido import resolver as recocido

CUADRADO = [(0, 0), (2, 0), (2, 2), (0, 2)]


# instancia pequeña sacada de n10 (solo 6 destinos) para poder comparar con fuerza bruta
def grafo_pequeno():
    inst = leer_instancia("datos/n10.json")
    inst["destinos"] = inst["destinos"][:6]
    return construir_grafo(inst)


class PruebasGeometria(unittest.TestCase):

    def test_segmentos_que_se_cortan(self):
        self.assertTrue(se_cortan((0, 0), (2, 2), (0, 2), (2, 0)))

    def test_segmentos_que_no_se_cortan(self):
        self.assertFalse(se_cortan((0, 0), (1, 0), (0, 1), (1, 1)))

    def test_punto_dentro(self):
        self.assertTrue(punto_dentro((1, 1), CUADRADO))
        self.assertFalse(punto_dentro((3, 1), CUADRADO))

    def test_segmento_que_atraviesa_zona(self):
        self.assertFalse(segmento_libre((-1, 1), (3, 1), [CUADRADO]))
        self.assertTrue(segmento_libre((-1, 3), (3, 3), [CUADRADO]))

    def test_caminos_no_cruzan_zonas(self):
        # todos los caminos del grafo tienen que evitar las zonas no-fly
        inst = leer_instancia("datos/n15.json")
        g = construir_grafo(inst)
        for i in range(len(g["puntos"])):
            for j in range(len(g["puntos"])):
                camino = g["caminos"][i][j]
                for k in range(len(camino) - 1):
                    self.assertTrue(segmento_libre(camino[k], camino[k + 1], inst["no_fly"]))


class PruebasPareto(unittest.TestCase):

    def test_domina(self):
        self.assertTrue(domina((1, 1, 0), (2, 1, 0)))
        self.assertFalse(domina((1, 2, 0), (2, 1, 0)))
        self.assertFalse(domina((1, 1, 0), (1, 1, 0)))

    def test_frente_quita_dominadas(self):
        frente = []
        anadir_al_frente(frente, {"orden": [], "obj": (3, 3, 1)})
        anadir_al_frente(frente, {"orden": [], "obj": (1, 1, 1)})
        self.assertEqual(len(frente), 1)

    def test_hipervolumen(self):
        # un punto en (0,0) con referencia (1,1) cubre un cuadrado de área 1
        self.assertAlmostEqual(hipervolumen_2d([(0, 0)], (1, 1)), 1)
        self.assertAlmostEqual(hipervolumen([(0, 0, 0)], (1, 1, 1)), 1)
        self.assertAlmostEqual(hipervolumen([(0, 0.5, 0), (0.5, 0, 0)], (1, 1, 1)), 0.75)


class PruebasAlgoritmos(unittest.TestCase):

    def test_bb_igual_que_fuerza_bruta(self):
        # con 6 destinos probamos las 720 rutas y comparamos con el branch and bound
        g = grafo_pequeno()
        exacto = []
        for orden in itertools.permutations(range(1, 7)):
            obj = evaluar(g, list(orden))
            if obj is not None:
                anadir_al_frente(exacto, {"orden": list(orden), "obj": obj})
        frente, info = branch_and_bound(g, 60)
        self.assertTrue(info["completo"])
        a = []
        for sol in exacto:
            a.append(sol["obj"])
        b = []
        for sol in frente:
            b.append(sol["obj"])
        a.sort()
        b.sort()
        self.assertEqual(len(a), len(b))
        for i in range(len(a)):
            for m in range(3):
                self.assertAlmostEqual(a[i][m], b[i][m])

    def test_rutas_validas(self):
        # cada solución visita todos los destinos una sola vez
        g = grafo_pequeno()
        for frente, info in [heuristica_geo(g), recocido(g, 1)]:
            self.assertTrue(len(frente) > 0)
            for sol in frente:
                self.assertEqual(sorted(sol["orden"]), list(range(1, 7)))
                self.assertEqual(evaluar(g, sol["orden"]), sol["obj"])

    def test_heuristicas_no_mejoran_al_exacto(self):
        # ninguna solución de las heurísticas puede dominar al frente exacto
        g = grafo_pequeno()
        exacto, info = branch_and_bound(g, 60)
        for frente, info in [heuristica_geo(g), recocido(g, 1)]:
            for sol in frente:
                for e in exacto:
                    self.assertFalse(domina(sol["obj"], e["obj"]))


if __name__ == "__main__":
    unittest.main()
