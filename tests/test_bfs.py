"""Grafo e BFS: comparados com uma referência de força bruta."""

import random
import unittest

from src.grafo import Grafo
from src.bfs import bfs, caminho, alcancaveis


def grafo_aleatorio(n, m, semente):
    rnd = random.Random(semente)
    g = Grafo()
    for v in range(n):
        g.adicionar_vertice(v)
    while g.m < m:
        u, v = rnd.randrange(n), rnd.randrange(n)
        if u != v:
            g.adicionar_aresta(u, v)
    return g


def distancias_forca_bruta(g, s):
    """Relaxa todas as arestas até parar de mudar (Bellman-Ford com peso 1)."""
    INF = float("inf")
    d = {v: INF for v in g.vertices()}
    d[s] = 0
    mudou = True
    while mudou:
        mudou = False
        for u, v in g.arestas():
            if d[u] + 1 < d[v]:
                d[v] = d[u] + 1
                mudou = True
    return {v: x for v, x in d.items() if x != INF}


class TestGrafo(unittest.TestCase):
    def test_vizinhos_em_ordem_e_sem_repeticao(self):
        g = Grafo()
        for v in (5, 1, 3, 1, 4):
            g.adicionar_aresta(0, v)
        self.assertEqual(g.vizinhos(0), [1, 3, 4, 5])
        self.assertEqual(g.m, 4)

    def test_laco_proibido(self):
        with self.assertRaises(ValueError):
            Grafo().adicionar_aresta(1, 1)

    def test_remover_aresta_e_vertice(self):
        g = Grafo()
        g.adicionar_aresta(1, 2)
        g.adicionar_aresta(2, 3)
        g.adicionar_aresta(3, 2)
        g.remover_aresta(1, 2)
        self.assertFalse(g.tem_aresta(1, 2))
        g.remover_vertice(2)
        self.assertEqual((g.n, g.m), (2, 0))
        with self.assertRaises(KeyError):
            g.remover_aresta(1, 2)

    def test_reverso(self):
        g = grafo_aleatorio(30, 90, 1)
        r = g.reverso()
        self.assertEqual(sorted((v, u) for u, v in g.arestas()), r.arestas())
        self.assertEqual(r.m, g.m)
        self.assertEqual(r.reverso().arestas(), g.arestas())


class TestBFS(unittest.TestCase):
    def test_exemplo_da_aula(self):
        # grafo não direcionado como pares de arcos: camadas {1} {2,3} {4,5,7,8} {6}
        pares = [(1, 2), (1, 3), (2, 3), (2, 4), (2, 5), (3, 7), (3, 8), (4, 5), (5, 6), (7, 8)]
        g = Grafo()
        for u, v in pares:
            g.adicionar_aresta(u, v)
            g.adicionar_aresta(v, u)
        self.assertEqual(bfs(g, 1).camadas(), [[1], [2, 3], [4, 5, 7, 8], [6]])

    def test_contra_forca_bruta(self):
        for semente in range(40):
            g = grafo_aleatorio(40, 100, semente)
            for s in (0, 7, 23):
                res = bfs(g, s)
                self.assertEqual(res.dist, distancias_forca_bruta(g, s))

    def test_caminho_valido_e_minimo(self):
        for semente in range(20):
            g = grafo_aleatorio(50, 120, 100 + semente)
            res = bfs(g, 0)
            for v in g.vertices():
                c = caminho(res, v)
                if v not in res.dist:
                    self.assertIsNone(c)
                    continue
                self.assertEqual(c[0], 0)
                self.assertEqual(c[-1], v)
                self.assertEqual(len(c) - 1, res.dist[v])
                for a, b in zip(c, c[1:]):
                    self.assertTrue(g.tem_aresta(a, b))

    def test_ordem_de_saida_respeita_camadas(self):
        g = grafo_aleatorio(60, 200, 7)
        res = bfs(g, 3)
        dists = [res.dist[v] for v in res.ordem]
        self.assertEqual(dists, sorted(dists))

    def test_alcancaveis_e_origem_invalida(self):
        g = Grafo()
        g.adicionar_aresta("a", "b")
        g.adicionar_vertice("c")
        self.assertEqual(alcancaveis(g, "a"), {"a", "b"})
        with self.assertRaises(KeyError):
            bfs(g, "z")


if __name__ == "__main__":
    unittest.main()
