"""Interface gráfica (Tkinter) da rede de distribuição.

    python interface.py

O mapa desenha cada local na sua posição e cada rota como uma seta (mão
única). Clique com o botão ESQUERDO num local para escolher a origem e com o
DIREITO para escolher o destino. Os botões à direita rodam as consultas e
pintam o resultado no próprio mapa:

* Cobertura (BFS): cor por número de paradas a partir da origem; setas
  grossas = árvore BFS.
* Rota: o caminho com menos paradas da origem ao destino.
* Recall: a devolução da origem ao CD mais próximo.
* DFS: a árvore da DFS(G) com laço externo, com pre/post em cada local.
* Diagnóstico: DFS em G e em Gᴿ a partir do CD SIA; azul = vai e volta,
  laranja = recebe mas não volta, vermelho = não é alcançado; as rotas
  sugeridas aparecem tracejadas.
"""

import tkinter as tk
from tkinter import ttk

from src.rede import RedeDistribuicao
from src.bfs import bfs, caminho

try:
    from src import conectividade
except ImportError:          # parte do João ainda não está no repositório
    conectividade = None

L, A = 760, 640              # tamanho do mapa
MARGEM = 40
CAMADAS = ["#0b3d91", "#1f5fbf", "#3f80dd", "#6ea2ea", "#9cc3f2", "#c5dcf8", "#e1edfb", "#f1f6fd"]
TINTA, TINTA2, FUNDO = "#1f1f1d", "#6b6a65", "#fbfbf9"


class App:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("Rede de distribuição — BFS e conectividade forte")
        self.rede = RedeDistribuicao.exemplo()
        self.destaque = {}      # id -> cor de preenchimento
        self.rotulo = {}        # id -> texto extra embaixo do nó
        self.arestas_fortes = set()
        self.cor_aresta = "#d9590f"
        self.sugeridas = []

        self.canvas = tk.Canvas(raiz, width=L, height=A, bg=FUNDO, highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.canvas.bind("<Button-1>", lambda e: self._clique(e, "origem"))
        self.canvas.bind("<Button-3>", lambda e: self._clique(e, "destino"))

        painel = ttk.Frame(raiz, padding=10)
        painel.grid(row=0, column=1, sticky="n")
        ids = self._ids_com_nome()
        ttk.Label(painel, text="Origem (clique esquerdo)").pack(anchor="w")
        self.origem = ttk.Combobox(painel, values=ids, state="readonly", width=30)
        self.origem.pack(fill="x", pady=(0, 6))
        ttk.Label(painel, text="Destino (clique direito)").pack(anchor="w")
        self.destino = ttk.Combobox(painel, values=ids, state="readonly", width=30)
        self.destino.pack(fill="x", pady=(0, 10))
        self.origem.set(self._rot("CDS"))
        self.destino.set(self._rot("SMA"))

        botoes = [
            ("Cobertura da origem (BFS)", self.cobertura),
            ("Rota com menos paradas", self.rota),
            ("Recall: devolver ao CD", self.recall),
            ("Lojas sem devolução (BFS em Gᴿ)", self.sem_devolucao),
            ("DFS(G) com pre/post", self.dfs),
            ("Diagnóstico: fortemente conexa?", self.diagnostico),
            ("Aplicar rotas sugeridas", self.aplicar),
            ("Adicionar / remover rota origem → destino", self.alternar_rota),
            ("Limpar destaques", self.limpar),
            ("Recarregar base de exemplo", self.recarregar),
        ]
        for txt, cmd in botoes:
            ttk.Button(painel, text=txt, command=cmd).pack(fill="x", pady=2)

        self.log = tk.Text(raiz, width=46, height=18, wrap="word", font=("TkDefaultFont", 9))
        self.log.grid(row=1, column=1, sticky="nsew", padx=10, pady=(0, 10))
        raiz.columnconfigure(0, weight=1)
        raiz.rowconfigure(1, weight=1)
        self.escrever(f"{self.rede.nome}\n{len(self.rede.locais)} locais e "
                      f"{self.rede.grafo.m} rotas de mão única.")
        self.desenhar()

    # ------------------------------------------------------------ apoio
    def _rot(self, i):
        return f"{i} — {self.rede.nome_de(i)}"

    def _ids_com_nome(self):
        return [self._rot(i) for i in sorted(self.rede.locais)]

    def _id(self, combo):
        return combo.get().split(" — ")[0]

    def escrever(self, txt, limpar=True):
        if limpar:
            self.log.delete("1.0", "end")
        self.log.insert("end", txt + "\n")

    def _xy(self, i):
        l = self.rede.locais[i]
        xs = [v.x for v in self.rede.locais.values()]
        ys = [v.y for v in self.rede.locais.values()]
        sx = (L - 2 * MARGEM) / max(max(xs) - min(xs), 1)
        sy = (A - 2 * MARGEM - 30) / max(max(ys) - min(ys), 1)
        return MARGEM + (l.x - min(xs)) * sx, MARGEM + (l.y - min(ys)) * sy

    def _clique(self, ev, qual):
        for i in self.rede.locais:
            x, y = self._xy(i)
            if (x - ev.x) ** 2 + (y - ev.y) ** 2 <= 16 ** 2:
                (self.origem if qual == "origem" else self.destino).set(self._rot(i))
                return

    # ------------------------------------------------------------ desenho
    def desenhar(self):
        c = self.canvas
        c.delete("all")
        r = 13
        for u, v in self.rede.rotas():
            self._seta(u, v, r, forte=(u, v) in self.arestas_fortes)
        for u, v in self.sugeridas:
            self._seta(u, v, r, forte=True, cor="#008300", tracejada=True)
        for i, l in self.rede.locais.items():
            x, y = self._xy(i)
            cor = self.destaque.get(i, "white")
            if l.tipo == "cd":
                c.create_rectangle(x - r, y - r, x + r, y + r, fill=cor, outline=TINTA, width=2)
            else:
                c.create_oval(x - r, y - r, x + r, y + r, fill=cor, outline=TINTA, width=1.5)
            escuro = cor in CAMADAS[:3] or cor in ("#2a78d6", "#008300", "#6250d6")
            c.create_text(x, y, text=i, font=("TkDefaultFont", 7, "bold"),
                          fill="white" if escuro else TINTA)
            c.create_text(x, y + r + 8, text=l.nome, font=("TkDefaultFont", 8), fill=TINTA2)
            if i in self.rotulo:
                c.create_text(x, y - r - 8, text=self.rotulo[i],
                              font=("TkDefaultFont", 8, "bold"), fill=TINTA)
        c.create_text(10, A - 12, anchor="w", fill=TINTA2, font=("TkDefaultFont", 8),
                      text="□ centro de distribuição   ○ loja   → rota de mão única   "
                           "clique esq. = origem, dir. = destino")

    def _seta(self, u, v, r, forte=False, cor=None, tracejada=False):
        (x1, y1), (x2, y2) = self._xy(u), self._xy(v)
        dx, dy = x2 - x1, y2 - y1
        d = max((dx * dx + dy * dy) ** 0.5, 1)
        ux, uy = dx / d, dy / d
        off = 4 if self.rede.grafo.tem_aresta(v, u) else 0      # ida e volta lado a lado
        nx, ny = -uy * off, ux * off
        self.canvas.create_line(x1 + ux * r + nx, y1 + uy * r + ny,
                                x2 - ux * (r + 2) + nx, y2 - uy * (r + 2) + ny,
                                arrow="last", arrowshape=(9, 11, 4),
                                width=3 if forte else 1.2,
                                fill=cor or (self.cor_aresta if forte else "#9a9993"),
                                dash=(6, 4) if tracejada else None)

    def limpar(self, redesenhar=True):
        self.destaque, self.rotulo = {}, {}
        self.arestas_fortes, self.sugeridas = set(), []
        if redesenhar:
            self.desenhar()

    # ------------------------------------------------------------ ações
    def cobertura(self):
        self.limpar(False)
        o = self._id(self.origem)
        res = bfs(self.rede.grafo, o)
        for v, d in res.dist.items():
            self.destaque[v] = CAMADAS[min(d, len(CAMADAS) - 1)]
            self.rotulo[v] = str(d)
        self.arestas_fortes = set(res.arestas_arvore())
        self.cor_aresta = "#1f5fbf"
        linhas = [f"BFS a partir de {self.rede.nome_de(o)} (número = paradas):"]
        for d, cam in enumerate(res.camadas()):
            linhas.append(f"  {d}: " + ", ".join(cam))
        fora = [v for v in sorted(self.rede.locais) if v not in res.dist]
        linhas.append("Não alcançados: " + (", ".join(fora) or "nenhum"))
        self.escrever("\n".join(linhas))
        self.desenhar()

    def _pintar_caminho(self, c, cor="#d9590f"):
        self.arestas_fortes = set(zip(c, c[1:]))
        self.cor_aresta = cor
        for k, v in enumerate(c):
            self.destaque[v] = "#ffd84d"
            self.rotulo[v] = str(k)

    def rota(self):
        self.limpar(False)
        o, d = self._id(self.origem), self._id(self.destino)
        r = self.rede.rota(o, d)
        if r is None:
            self.destaque[o], self.destaque[d] = "#ffd84d", "#f4b4b4"
            self.escrever(f"Não existe rota de {self.rede.nome_de(o)} até "
                          f"{self.rede.nome_de(d)} (as rotas são de mão única).")
        else:
            c, p = r
            self._pintar_caminho(c)
            self.escrever(f"Rota com menos paradas ({p}):\n{self.rede.descrever(c)}")
        self.desenhar()

    def recall(self):
        self.limpar(False)
        o = self._id(self.origem)
        r = self.rede.devolucao_recall(o)
        if r is None:
            self.destaque[o] = "#f4b4b4"
            self.escrever(f"{self.rede.nome_de(o)} NÃO consegue devolver um lote "
                          "recolhido a nenhum CD. Rode o diagnóstico.")
        else:
            cd, c = r
            self._pintar_caminho(c, "#6250d6")
            self.escrever(f"Devolução ao {self.rede.nome_de(cd)} ({len(c) - 1} paradas):\n"
                          f"{self.rede.descrever(c)}")
        self.desenhar()

    def sem_devolucao(self):
        self.limpar(False)
        presas = self.rede.lojas_sem_devolucao()
        for v in presas:
            self.destaque[v] = "#f4b4b4"
        self.escrever("Lojas que não alcançam nenhum CD (uma BFS por CD em Gᴿ):\n  "
                      + (", ".join(self.rede.nome_de(v) for v in presas) or "nenhuma"))
        self.desenhar()

    def _escolher(self):
        def escolher(origens, destinos):
            return min(((u, v) for u in origens for v in destinos if u != v),
                       key=lambda p: (self.rede.distancia_geo(*p), p))
        return escolher

    def dfs(self):
        if conectividade is None:
            self.escrever("O módulo src/conectividade.py ainda não está no repositório.")
            return
        self.limpar(False)
        o = self._id(self.origem)
        r = conectividade.dfs(self.rede.grafo, o, completa=True)
        for v in r.pre:
            self.rotulo[v] = f"{r.pre[v]}/{r.post[v]}"
            self.destaque[v] = "#c5dcf8"
        for raiz in r.raizes:
            self.destaque[raiz] = "#ffd84d"
        self.arestas_fortes = set(r.arestas_arvore())
        self.cor_aresta = "#1f5fbf"
        linhas = [f"DFS(G) a partir de {self.rede.nome_de(o)} (pre/post em cima de cada local).",
                  "Raízes (amarelo; a partir da 2ª, vieram do laço externo): " + ", ".join(r.raizes),
                  "Ordem de visita: " + ", ".join(sorted(r.pre, key=r.pre.get))]
        self.escrever("\n".join(linhas))
        self.desenhar()

    def diagnostico(self):
        if conectividade is None:
            self.escrever("O módulo src/conectividade.py ainda não está no repositório.")
            return
        self.limpar(False)
        g = self.rede.grafo
        s = "CDS" if "CDS" in self.rede.locais else None
        res = conectividade.fortemente_conexo(g, s)
        for v in self.rede.locais:
            self.destaque[v] = ("#f4b4b4" if v in res.fora_ida else
                                "#eb6834" if v in res.fora_volta else "#2a78d6")
        linhas = [f"Teste com s = {res.s}:",
                  "  Fase 1, DFS em G: " + (f"não alcança {', '.join(res.fora_ida)}"
                                            if res.fora_ida else "alcança todos"),
                  "  Fase 2, DFS em Gᴿ: " + (f"{', '.join(res.fora_volta)} não chegam em {res.s}"
                                             if res.fora_volta else f"todos chegam em {res.s}"),
                  "  Fortemente conexa? " + ("SIM" if res.conexo else "NÃO")]
        if not res.conexo:
            self.sugeridas = conectividade.sugerir_rotas(g, res.s, self._escolher())
            linhas.append("\nAzul: vai e volta. Laranja: recebe, mas não volta ao "
                          f"{res.s}. Vermelho: o {res.s} não alcança.")
            linhas.append("\nRotas novas sugeridas (tracejadas):")
            for u, v in self.sugeridas:
                linhas.append(f"  + {self.rede.nome_de(u)} → {self.rede.nome_de(v)}")
        self.escrever("\n".join(linhas))
        self.desenhar()

    def aplicar(self):
        if not self.sugeridas:
            self.diagnostico()
        if not self.sugeridas:
            return
        for u, v in self.sugeridas:
            self.rede.adicionar_rota(u, v)
        n = len(self.sugeridas)
        self.limpar(False)
        self.diagnostico()
        self.escrever(f"\n{n} rota(s) adicionada(s).", limpar=False)

    def alternar_rota(self):
        o, d = self._id(self.origem), self._id(self.destino)
        if o == d:
            self.escrever("Origem e destino iguais: escolha dois locais diferentes.")
            return
        if self.rede.grafo.tem_aresta(o, d):
            self.rede.remover_rota(o, d)
            msg = "removida"
        else:
            self.rede.adicionar_rota(o, d)
            msg = "adicionada"
        self.limpar(False)
        self.escrever(f"Rota {self.rede.nome_de(o)} → {self.rede.nome_de(d)} {msg}.")
        self.desenhar()

    def recarregar(self):
        self.rede = RedeDistribuicao.exemplo()
        self.limpar(False)
        self.escrever("Base de exemplo recarregada.")
        self.desenhar()


if __name__ == "__main__":
    raiz = tk.Tk()
    App(raiz)
    raiz.mainloop()
