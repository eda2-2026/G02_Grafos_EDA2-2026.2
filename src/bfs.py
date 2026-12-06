"""Busca em largura (BFS) e caminho com o menor número de paradas.

A BFS visita os vértices em camadas: primeiro a origem (camada 0), depois
todos os vizinhos dela (camada 1), depois os vizinhos desses (camada 2) e
assim por diante. Como toda rota tem o mesmo "custo" (uma parada), a camada
de um vértice é exatamente o menor número de paradas até ele, e o pai na
árvore BFS permite reconstruir esse caminho.

Convenção (a mesma da disciplina): o vértice é marcado como visitado no
momento em que ENTRA na fila, e os vizinhos são olhados em ordem crescente.
"""

from collections import deque
from dataclasses import dataclass, field


@dataclass
class ResultadoBFS:
    origem: object
    dist: dict = field(default_factory=dict)   # vértice -> nº de paradas
    pai: dict = field(default_factory=dict)    # vértice -> antecessor na árvore BFS
    ordem: list = field(default_factory=list)  # ordem em que saíram da fila

    def alcancou(self, v):
        return v in self.dist

    def camadas(self):
        """Lista de camadas: camadas()[i] = vértices a i paradas da origem."""
        if not self.dist:
            return []
        L = [[] for _ in range(max(self.dist.values()) + 1)]
        for v in self.ordem:
            L[self.dist[v]].append(v)
        return L

    def arestas_arvore(self):
        return [(p, v) for v, p in self.pai.items() if p is not None]


def bfs(g, origem):
    """BFS a partir de `origem` no grafo `g`. O(n + m)."""
    if not g.tem_vertice(origem):
        raise KeyError(f"origem {origem!r} não existe")
    res = ResultadoBFS(origem)
    res.dist[origem] = 0
    res.pai[origem] = None
    fila = deque([origem])
    while fila:
        u = fila.popleft()
        res.ordem.append(u)
        for v in g.vizinhos(u):
            if v not in res.dist:          # ainda não visitado
                res.dist[v] = res.dist[u] + 1
                res.pai[v] = u
                fila.append(v)             # marca ao entrar na fila
    return res


def caminho(res, destino):
    """Caminho origem → destino pela árvore BFS, ou None se não alcança."""
    if destino not in res.dist:
        return None
    c = []
    v = destino
    while v is not None:
        c.append(v)
        v = res.pai[v]
    c.reverse()
    return c


def alcancaveis(g, origem):
    """Conjunto de vértices que `origem` alcança (inclui a própria origem)."""
    return set(bfs(g, origem).dist)
