"""DFS e conectividade forte, comparados com força bruta."""

import random
import unittest

from src.grafo import Grafo
from src.bfs import alcancaveis
from src.conectividade import (dfs, alcancaveis_dfs, fortemente_conexo,
                               fortemente_conexo_ingenuo, sugerir_rotas)
from src.rede import RedeDistribuicao


def grafo_aleatorio(n, m, semente):
    rnd = random.Random(semente)
    g = Grafo()
    for v in range(n):
        g.adicionar_vertice(v)
    m = min(m, n * (n - 1))
    while g.m < m:
        u, v = rnd.randrange(n), rnd.randrange(n)
        if u != v:
            g.adicionar_aresta(u, v)
    return g


def forte_forca_bruta(g):
    return all(len(alcancaveis(g, v)) == g.n for v in g.vertices())


def casos():
    """Grafos esparsos (quase nunca fortemente conexos) e densos (quase sempre)."""
    for semente in range(60):
        n = 3 + semente % 25
        yield grafo_aleatorio(n, n + semente % 7, semente)
        yield grafo_aleatorio(n, 3 * n, 1000 + semente)


def nao_direcionado(pares):
    g = Grafo()
    for u, v in pares:
        g.adicionar_aresta(u, v)
        g.adicionar_aresta(v, u)
    return g


class TestDFS(unittest.TestCase):
    def test_exemplo_da_aula(self):
        # mesmo grafo do material: pre/post 1:1/16 2:2/15 3:3/14 4:5/6 5:4/9 6:7/8 7:10/13 8:11/12
        g = nao_direcionado([(1, 2), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (3, 7), (3, 8),
                             (4, 5), (5, 6), (7, 8)])
        r = dfs(g, 1)
        esperado = {1: (1, 16), 2: (2, 15), 3: (3, 14), 4: (5, 6), 5: (4, 9),
                    6: (7, 8), 7: (10, 13), 8: (11, 12)}
        self.assertEqual({v: (r.pre[v], r.post[v]) for v in r.pre}, esperado)

    def test_laco_externo_com_relogio_continuo(self):
        # questão de treino: 1/12 2/11 3/3..8 ... 7 13/16 8 14/15 9 17/18
        g = nao_direcionado([(1, 2), (2, 3), (1, 3), (3, 4), (4, 5), (3, 5), (2, 6), (7, 8)])
        g.adicionar_vertice(9)
        r = dfs(g, 1, completa=True)
        self.assertEqual(r.raizes, [1, 7, 9])
        self.assertEqual((r.pre[6], r.post[6]), (9, 10))
        self.assertEqual((r.pre[7], r.post[7], r.pre[9], r.post[9]), (13, 16, 17, 18))
        self.assertEqual(sorted(r.pre), g.vertices())

    def test_alcance_igual_ao_da_bfs(self):
        for g in casos():
            for s in g.vertices()[:3]:
                self.assertEqual(alcancaveis_dfs(g, s), alcancaveis(g, s))

    def test_parenteses_de_pre_post(self):
        # todo filho começa depois e termina antes do pai
        for g in casos():
            r = dfs(g, completa=True)
            nums = sorted(list(r.pre.values()) + list(r.post.values()))
            self.assertEqual(nums, list(range(1, 2 * g.n + 1)))
            for v, p in r.pai.items():
                if p is not None:
                    self.assertTrue(r.pre[p] < r.pre[v] < r.post[v] < r.post[p])
                    self.assertTrue(g.tem_aresta(p, v))

    def test_grafo_grande_sem_recursao(self):
        g = Grafo()
        n = 20000
        for i in range(n - 1):
            g.adicionar_aresta(i, i + 1)        # um caminho de 20.000 vértices
        self.assertEqual(len(dfs(g, 0).pre), n)


class TestConectividadeForte(unittest.TestCase):
    def test_exemplos_da_aula(self):
        g1 = Grafo()   # 4, 5, 6, 7, 8 não voltam ao 1 → NÃO
        for u, v in [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 6), (6, 4), (6, 7), (7, 8), (8, 7)]:
            g1.adicionar_aresta(u, v)
        r1 = fortemente_conexo(g1, 1)
        self.assertFalse(r1.conexo)
        self.assertEqual(r1.fora_ida, [])
        self.assertEqual(r1.fora_volta, [4, 5, 6, 7, 8])
        g2 = Grafo()   # SIM
        for u, v in [(1, 2), (2, 3), (3, 4), (4, 1), (2, 5), (5, 3), (4, 6), (6, 5)]:
            g2.adicionar_aresta(u, v)
        self.assertTrue(fortemente_conexo(g2, 1).conexo)

    def test_otimo_e_ingenuo_contra_forca_bruta(self):
        for g in casos():
            esperado = forte_forca_bruta(g)
            for s in (None, g.vertices()[-1]):
                self.assertEqual(fortemente_conexo(g, s).conexo, esperado)
            self.assertEqual(fortemente_conexo_ingenuo(g), esperado)

    def test_par_testemunha_realmente_nao_se_alcanca(self):
        for g in casos():
            r = fortemente_conexo(g)
            par = r.par_testemunha()
            if r.conexo:
                self.assertIsNone(par)
            else:
                u, v = par
                self.assertNotIn(v, alcancaveis(g, u))

    def test_sugestoes_deixam_fortemente_conexo(self):
        for g in casos():
            novas = sugerir_rotas(g)
            if forte_forca_bruta(g):
                self.assertEqual(novas, [])
                continue
            h = g.copia()
            for u, v in novas:
                self.assertFalse(g.tem_aresta(u, v))
                h.adicionar_aresta(u, v)
            self.assertTrue(forte_forca_bruta(h))

    def test_rede_de_exemplo(self):
        r = RedeDistribuicao.exemplo()
        res = fortemente_conexo(r.grafo, "CDS")
        self.assertFalse(res.conexo)
        self.assertEqual(res.fora_ida, [])
        self.assertEqual(res.fora_volta, ["BRZ", "PLA", "SOB"])
        novas = sugerir_rotas(r.grafo, "CDS")
        self.assertEqual(len(novas), 2)


if __name__ == "__main__":
    unittest.main()
