"""Experimento: teste de conectividade forte ingênuo x ótimo.

Gera redes aleatórias que SÃO fortemente conexas (um ciclo passando por todos
os locais + rotas extras), porque esse é o pior caso do teste ingênuo: ele só
para quando confere todos os vértices. Mede, para cada tamanho n (com m = 4n
rotas):

* ingenuo    — uma DFS por vértice, O(n · (n + m));
* otimo      — DFS em G e em Gᴿ, O(n + m) (src/conectividade.py);
* otimo_bfs  — o mesmo teste ótimo feito com a BFS de src/bfs.py, O(n + m).

O ingênuo só roda até um teto de tamanho (depois disso levaria minutos).

    python comparacao.py                 # tamanhos padrão
    python comparacao.py 200 400 800     # tamanhos do ingênuo personalizados
"""

import json
import os
import random
import sys
import time

from src.grafo import Grafo
from src.bfs import bfs
from src.conectividade import fortemente_conexo, fortemente_conexo_ingenuo

TAMANHOS_INGENUO = [250, 500, 1000, 2000, 4000]
TAMANHOS_OTIMO = [250, 500, 1000, 2000, 4000, 10_000, 30_000, 100_000, 300_000]
REPETICOES = 3
SAIDA = os.path.join(os.path.dirname(__file__), "assets", "ultimos_resultados.json")


def rede_fortemente_conexa(n, grau=4, semente=0):
    rnd = random.Random(semente)
    g = Grafo()
    ordem = list(range(n))
    rnd.shuffle(ordem)
    for i in range(n):                         # ciclo: garante conectividade forte
        g.adicionar_aresta(ordem[i], ordem[(i + 1) % n])
    while g.m < grau * n:
        u, v = rnd.randrange(n), rnd.randrange(n)
        if u != v:
            g.adicionar_aresta(u, v)
    return g


def fortemente_conexo_bfs(g, s=0):
    """Teste ótimo com BFS no lugar da DFS (mesma ideia, mesmo custo)."""
    return len(bfs(g, s).dist) == g.n and len(bfs(g.reverso(), s).dist) == g.n


def medir(f, *args):
    melhor = float("inf")
    for _ in range(REPETICOES):
        t0 = time.perf_counter()
        r = f(*args)
        melhor = min(melhor, time.perf_counter() - t0)
    return melhor, r


def main():
    tam_ing = [int(x) for x in sys.argv[1:]] or TAMANHOS_INGENUO
    tamanhos = sorted(set(tam_ing) | set(TAMANHOS_OTIMO))
    resultados = []
    print(f"{'n':>8} {'m':>9} {'ingênuo (s)':>12} {'ótimo DFS (s)':>14} {'ótimo BFS (s)':>14} {'razão':>8}")
    for n in tamanhos:
        g = rede_fortemente_conexa(n, semente=n)
        t_ot, r_ot = medir(fortemente_conexo, g)
        t_bf, r_bf = medir(fortemente_conexo_bfs, g)
        assert r_ot.conexo and r_bf
        t_in = None
        if n in tam_ing:
            t_in, r_in = medir(fortemente_conexo_ingenuo, g)
            assert r_in
        razao = f"{t_in / t_ot:8.0f}x" if t_in else ""
        print(f"{n:>8} {g.m:>9} {t_in if t_in else float('nan'):>12.4f} {t_ot:>14.4f} {t_bf:>14.4f} {razao}")
        resultados.append({"n": n, "m": g.m, "ingenuo": t_in, "otimo": t_ot, "otimo_bfs": t_bf})
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w") as f:
        json.dump({"repeticoes": REPETICOES, "grau": 4, "resultados": resultados}, f, indent=1)
    print(f"\nResultados salvos em {SAIDA}. Rode python plot_results.py para os gráficos.")


if __name__ == "__main__":
    main()
