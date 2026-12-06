"""Grafo dirigido com lista de adjacência.

Cada vértice guarda a lista dos vizinhos de saída em ordem crescente. Assim
todos os algoritmos percorrem os vizinhos sempre na mesma ordem (a mesma
convenção usada na disciplina: empate decidido pelo menor rótulo), e o
resultado de uma busca é sempre o mesmo para o mesmo grafo.
"""

from bisect import bisect_left, insort


class Grafo:
    """Grafo dirigido G = (V, E) com lista de adjacência.

    Memória O(n + m). Inserir uma aresta custa O(grau) por causa da lista
    ordenada; percorrer os vizinhos de um vértice custa O(grau).
    """

    def __init__(self):
        self._adj = {}
        self._m = 0

    # ------------------------------------------------------------ vértices
    def adicionar_vertice(self, v):
        if v not in self._adj:
            self._adj[v] = []

    def remover_vertice(self, v):
        """Remove v e todas as arestas que entram ou saem dele. O(n + m)."""
        if v not in self._adj:
            raise KeyError(f"vértice {v!r} não existe")
        self._m -= len(self._adj.pop(v))
        for u, viz in self._adj.items():
            i = bisect_left(viz, v)
            if i < len(viz) and viz[i] == v:
                viz.pop(i)
                self._m -= 1

    def tem_vertice(self, v):
        return v in self._adj

    def vertices(self):
        """Vértices em ordem crescente."""
        return sorted(self._adj)

    # ------------------------------------------------------------- arestas
    def adicionar_aresta(self, u, v):
        """Aresta dirigida u → v. Cria os vértices se não existirem.

        Devolve False se a aresta já existia (não há arestas repetidas).
        """
        if u == v:
            raise ValueError("laço (u → u) não faz sentido numa rota")
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        viz = self._adj[u]
        i = bisect_left(viz, v)
        if i < len(viz) and viz[i] == v:
            return False
        viz.insert(i, v)
        self._m += 1
        return True

    def remover_aresta(self, u, v):
        viz = self._adj.get(u, [])
        i = bisect_left(viz, v)
        if i == len(viz) or viz[i] != v:
            raise KeyError(f"aresta {u!r} → {v!r} não existe")
        viz.pop(i)
        self._m -= 1

    def tem_aresta(self, u, v):
        viz = self._adj.get(u, [])
        i = bisect_left(viz, v)
        return i < len(viz) and viz[i] == v

    def vizinhos(self, v):
        """Vizinhos de saída de v, em ordem crescente."""
        return self._adj[v]

    def arestas(self):
        """Todas as arestas (u, v), em ordem."""
        return [(u, v) for u in sorted(self._adj) for v in self._adj[u]]

    # ------------------------------------------------------------ medidas
    @property
    def n(self):
        return len(self._adj)

    @property
    def m(self):
        return self._m

    # ------------------------------------------------------------ reverso
    def reverso(self):
        """Gᴿ: mesmo conjunto de vértices, toda aresta u → v vira v → u. O(n + m)."""
        r = Grafo()
        for v in self._adj:
            r.adicionar_vertice(v)
        for u, viz in self._adj.items():
            for v in viz:
                insort(r._adj[v], u)
        r._m = self._m
        return r

    def copia(self):
        c = Grafo()
        c._adj = {v: list(viz) for v, viz in self._adj.items()}
        c._m = self._m
        return c

    def __repr__(self):
        return f"Grafo(n={self.n}, m={self.m})"
