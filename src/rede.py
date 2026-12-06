"""Rede de distribuição de uma rede de farmácias.

Cada local (centro de distribuição ou loja) é um vértice. Cada rota de
caminhão é uma aresta DIRIGIDA: o caminhão faz o trajeto num sentido só
(origem → destino), então "a loja A abastece a loja B" não implica o
contrário. É isso que torna o problema interessante: uma loja pode receber
mercadoria e não ter como devolver nada.

As perguntas que o sistema responde:

* cobertura(cd): quais lojas o CD consegue abastecer e com quantas paradas;
* rota(a, b): o trajeto com o menor número de paradas de a até b;
* transferir_lote(loja, candidatas): para onde mandar um lote que vai vencer
  (a loja candidata mais próxima em número de paradas);
* devolucao_recall(loja): para qual CD a loja consegue devolver um lote
  recolhido, e por qual trajeto;
* lojas_sem_devolucao(): lojas que não conseguem devolver nada a nenhum CD.

As quatro primeiras usam BFS (src/bfs.py). A última usa BFS no grafo
reverso Gᴿ: quem alcança um CD em G é exatamente quem o CD alcança em Gᴿ.
O diagnóstico de conectividade forte fica em src/conectividade.py.
"""

import json
import math
import os
from dataclasses import dataclass, asdict

from .grafo import Grafo
from .bfs import bfs, caminho

TIPOS = ("cd", "loja")
ARQUIVO_EXEMPLO = os.path.join(os.path.dirname(__file__), "..", "dados", "rede_df.json")


@dataclass
class Local:
    id: str
    nome: str
    tipo: str          # "cd" ou "loja"
    x: float = 0.0     # posição no mapa (só para desenhar e sugerir rotas)
    y: float = 0.0

    def __post_init__(self):
        if self.tipo not in TIPOS:
            raise ValueError(f"tipo deve ser 'cd' ou 'loja', veio {self.tipo!r}")


class RedeDistribuicao:
    def __init__(self, nome="Rede"):
        self.nome = nome
        self.locais = {}
        self.grafo = Grafo()

    # --------------------------------------------------------- cadastro
    def adicionar_local(self, local):
        if local.id in self.locais:
            raise ValueError(f"local {local.id!r} já existe")
        self.locais[local.id] = local
        self.grafo.adicionar_vertice(local.id)

    def remover_local(self, id_):
        self._exige(id_)
        del self.locais[id_]
        self.grafo.remover_vertice(id_)

    def adicionar_rota(self, origem, destino):
        self._exige(origem)
        self._exige(destino)
        return self.grafo.adicionar_aresta(origem, destino)

    def remover_rota(self, origem, destino):
        self.grafo.remover_aresta(origem, destino)

    def rotas(self):
        return self.grafo.arestas()

    def cds(self):
        return sorted(i for i, l in self.locais.items() if l.tipo == "cd")

    def lojas(self):
        return sorted(i for i, l in self.locais.items() if l.tipo == "loja")

    def nome_de(self, id_):
        return self.locais[id_].nome

    def descrever(self, ids):
        """'CD SIA → Asa Sul → Lago Sul' a partir de uma lista de ids."""
        return " → ".join(self.nome_de(i) for i in ids)

    def distancia_geo(self, a, b):
        la, lb = self.locais[a], self.locais[b]
        return math.hypot(la.x - lb.x, la.y - lb.y)

    def _exige(self, id_):
        if id_ not in self.locais:
            raise KeyError(f"local {id_!r} não existe")

    # --------------------------------------------------------- consultas
    def cobertura(self, cd):
        """Lojas que o CD abastece (com nº de paradas) e lojas fora do alcance."""
        self._exige(cd)
        res = bfs(self.grafo, cd)
        alcancadas = {v: d for v, d in res.dist.items()
                      if v != cd and self.locais[v].tipo == "loja"}
        fora = [l for l in self.lojas() if l not in res.dist]
        return alcancadas, fora

    def rota(self, origem, destino):
        """(caminho, paradas) com o menor número de paradas, ou None."""
        self._exige(origem)
        self._exige(destino)
        c = caminho(bfs(self.grafo, origem), destino)
        return None if c is None else (c, len(c) - 1)

    def transferir_lote(self, origem, candidatas):
        """Escolhe para qual loja candidata mandar um lote que vai vencer.

        Critério: menor número de paradas; empate pelo menor id (a mesma
        regra de desempate da BFS). Devolve (destino, caminho) ou None.
        """
        self._exige(origem)
        res = bfs(self.grafo, origem)
        validas = [c for c in candidatas if c != origem and c in res.dist]
        if not validas:
            return None
        destino = min(validas, key=lambda c: (res.dist[c], c))
        return destino, caminho(res, destino)

    def devolucao_recall(self, loja):
        """CD mais próximo (em paradas) que a loja alcança, e o trajeto."""
        self._exige(loja)
        res = bfs(self.grafo, loja)
        cds = [c for c in self.cds() if c in res.dist and c != loja]
        if not cds:
            return None
        cd = min(cds, key=lambda c: (res.dist[c], c))
        return cd, caminho(res, cd)

    def lojas_sem_devolucao(self):
        """Lojas que não alcançam nenhum CD.

        Em vez de rodar uma BFS a partir de cada loja (O(n·(n + m))), roda
        uma BFS por CD no grafo reverso Gᴿ: v alcança o CD em G se e só se o
        CD alcança v em Gᴿ. Custo O(c·(n + m)), com c = número de CDs.
        """
        reverso = self.grafo.reverso()
        devolvem = set()
        for cd in self.cds():
            devolvem |= set(bfs(reverso, cd).dist)
        return [l for l in self.lojas() if l not in devolvem]

    # --------------------------------------------------------- arquivo
    def para_dict(self):
        return {"nome": self.nome,
                "locais": [asdict(self.locais[i]) for i in sorted(self.locais)],
                "rotas": [{"origem": u, "destino": v} for u, v in self.rotas()]}

    @classmethod
    def de_dict(cls, d):
        r = cls(d.get("nome", "Rede"))
        for l in d["locais"]:
            r.adicionar_local(Local(**l))
        for rt in d["rotas"]:
            r.adicionar_rota(rt["origem"], rt["destino"])
        return r

    def salvar(self, caminho_arquivo):
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(self.para_dict(), f, ensure_ascii=False, indent=1)

    @classmethod
    def carregar(cls, caminho_arquivo):
        with open(caminho_arquivo, encoding="utf-8") as f:
            return cls.de_dict(json.load(f))

    @classmethod
    def exemplo(cls):
        """Base de exemplo: 2 CDs e 19 lojas no Distrito Federal."""
        return cls.carregar(ARQUIVO_EXEMPLO)
