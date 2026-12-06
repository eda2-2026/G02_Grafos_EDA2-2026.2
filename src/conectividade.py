"""DFS e conectividade forte.

Um grafo dirigido é FORTEMENTE CONEXO quando todo vértice alcança todo
vértice. Numa rede de distribuição isso quer dizer: qualquer local consegue
mandar mercadoria para qualquer outro, inclusive devolver um lote ao CD.

Este módulo usa a busca em PROFUNDIDADE (DFS): a busca desce sempre no
primeiro vizinho ainda não visitado (em ordem crescente) e, quando um
vértice não tem mais vizinhos novos, termina (post) e volta para quem o
chamou (backtrack). Cada vértice recebe dois números do mesmo relógio:
pre (quando é visitado) e post (quando termina).

Três jeitos de testar a conectividade forte (os mesmos da aula):

1. uma BFS a partir de CADA vértice;               O(n · (n + m))
2. uma DFS a partir de CADA vértice (ingênuo daqui); O(n · (n + m))
3. ótimo: escolhe um vértice s e roda só duas buscas, uma em G e uma em
   Gᴿ (aqui, duas DFS).                            O(n + m)

Por que o ótimo funciona (lema): G é fortemente conexo se e só se s alcança
todo mundo em G E todo mundo alcança s em G. "Todo mundo alcança s em G" é
o mesmo que "s alcança todo mundo em Gᴿ", por isso a segunda busca é em Gᴿ.
Se valem as duas, quaisquer u e v se ligam passando por s: u ⇝ s ⇝ v.

Quando a resposta é NÃO, `sugerir_rotas` diz quais rotas novas resolvem.
"""

from dataclasses import dataclass, field


# --------------------------------------------------------------------------
# DFS com pre/post e backtrack
# --------------------------------------------------------------------------
@dataclass
class ResultadoDFS:
    pre: dict = field(default_factory=dict)     # vértice -> número pre
    post: dict = field(default_factory=dict)    # vértice -> número post
    pai: dict = field(default_factory=dict)     # vértice -> pai na árvore (None = raiz)
    raizes: list = field(default_factory=list)  # onde cada árvore da floresta começou

    def alcancou(self, v):
        return v in self.pre

    def arestas_arvore(self):
        return [(p, v) for v, p in self.pai.items() if p is not None]


def dfs(g, origem=None, completa=False):
    """DFS a partir de `origem`; com `completa=True`, DFS(G) com laço externo.

    Vizinhos e recomeços em ordem crescente; o relógio de pre/post não
    reinicia entre as árvores. Iterativa (pilha explícita) para não
    estourar o limite de recursão do Python em redes grandes. O(n + m).
    """
    res = ResultadoDFS()
    relogio = 0
    if origem is not None and not g.tem_vertice(origem):
        raise KeyError(f"origem {origem!r} não existe")
    raizes = [origem] if origem is not None else []
    if completa:
        raizes += [v for v in g.vertices() if v != origem]   # laço externo
    for raiz in raizes:
        if raiz in res.pre:
            continue
        relogio += 1
        res.pre[raiz] = relogio
        res.pai[raiz] = None
        res.raizes.append(raiz)
        pilha = [(raiz, iter(g.vizinhos(raiz)))]
        while pilha:
            v, vizinhos = pilha[-1]
            for w in vizinhos:
                if w not in res.pre:               # desce em w
                    relogio += 1
                    res.pre[w] = relogio
                    res.pai[w] = v
                    pilha.append((w, iter(g.vizinhos(w))))
                    break
            else:                                  # sem vizinho novo: post
                relogio += 1
                res.post[v] = relogio
                pilha.pop()                        # backtrack para o pai
    return res


def alcancaveis_dfs(g, origem):
    return set(dfs(g, origem).pre)


# --------------------------------------------------------------------------
# Conectividade forte
# --------------------------------------------------------------------------
@dataclass
class ResultadoForte:
    conexo: bool
    s: object
    fora_ida: list = field(default_factory=list)    # s não alcança estes (DFS em G)
    fora_volta: list = field(default_factory=list)  # estes não alcançam s (DFS em Gᴿ)

    def par_testemunha(self):
        """Um par (u, v) em que u não alcança v, ou None se é conexo."""
        if self.fora_ida:
            return (self.s, self.fora_ida[0])
        if self.fora_volta:
            return (self.fora_volta[0], self.s)
        return None


def fortemente_conexo(g, s=None):
    """Algoritmo ótimo: DFS de s em G e DFS de s em Gᴿ. O(n + m)."""
    vs = g.vertices()
    if not vs:
        return ResultadoForte(True, None)
    if s is None:
        s = vs[0]
    ida = dfs(g, s).pre
    volta = dfs(g.reverso(), s).pre
    fora_ida = [v for v in vs if v not in ida]
    fora_volta = [v for v in vs if v not in volta]
    return ResultadoForte(not fora_ida and not fora_volta, s, fora_ida, fora_volta)


def fortemente_conexo_ingenuo(g):
    """Algoritmo ingênuo: uma DFS a partir de cada vértice. O(n · (n + m)).

    Fica aqui para o experimento: dá a mesma resposta do ótimo, mas o
    tempo cresce de forma quadrática.
    """
    n = g.n
    for v in g.vertices():
        if len(dfs(g, v).pre) != n:
            return False
    return True


def _escolha_padrao(origens, destinos):
    return min(origens), min(destinos)


def sugerir_rotas(g, s=None, escolher=_escolha_padrao):
    """Rotas novas que deixam a rede fortemente conexa.

    Repete o teste ótimo e conserta um problema por vez:

    * se algum vértice não volta para s, liga esse vértice (o de menor id)
      a algum vértice que volta para s;
    * se s não alcança algum vértice, liga algum vértice que s alcança a
      esse vértice (o de menor id).

    `escolher(origens, destinos)` decide o par exato da rota nova (por
    padrão, o menor id de cada lado; a rede escolhe o par mais perto no
    mapa). Cada rota nova põe pelo menos um vértice a mais do lado certo,
    então o processo termina em no máximo 2n rodadas.
    """
    h = g.copia()
    if s is None and h.n:
        s = h.vertices()[0]
    novas = []
    while True:
        r = fortemente_conexo(h, s)
        if r.conexo:
            return novas
        if r.fora_volta:
            v = r.fora_volta[0]
            voltam = [x for x in h.vertices() if x not in r.fora_volta]
            u, w = escolher([v], voltam)
        else:
            v = r.fora_ida[0]
            alcancados = [x for x in h.vertices() if x not in r.fora_ida]
            u, w = escolher(alcancados, [v])
        h.adicionar_aresta(u, w)
        novas.append((u, w))
