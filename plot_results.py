"""Gera os gráficos do experimento a partir de assets/ultimos_resultados.json.

    python comparacao.py      # mede e salva o JSON
    python plot_results.py    # desenha os PNGs em assets/
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASTA = os.path.join(os.path.dirname(__file__), "assets")
COR = {"ingenuo": "#eb6834", "otimo": "#2a78d6", "otimo_bfs": "#1baf7a"}
NOME = {"ingenuo": "Ingênuo: DFS de cada vértice, O(n·(n+m))",
        "otimo": "Ótimo: DFS em G e em Gᴿ, O(n+m)",
        "otimo_bfs": "Ótimo com BFS em G e em Gᴿ, O(n+m)"}


def estilo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#8a8984")
    ax.spines["bottom"].set_color("#8a8984")
    ax.tick_params(colors="#52514e")
    ax.grid(True, which="major", color="#e4e3df", linewidth=0.8)
    ax.set_axisbelow(True)


def carregar():
    with open(os.path.join(PASTA, "ultimos_resultados.json")) as f:
        return json.load(f)["resultados"]


def grafico_tempos(res):
    fig, ax = plt.subplots(figsize=(8, 5), dpi=130)
    for chave in ("ingenuo", "otimo", "otimo_bfs"):
        pts = [(r["n"], r[chave]) for r in res if r[chave]]
        xs, ys = zip(*pts)
        ax.plot(xs, ys, marker="o", markersize=6, linewidth=2, color=COR[chave],
                label=NOME[chave], markeredgecolor="white", markeredgewidth=1.5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("número de locais n (com m = 4n rotas)")
    ax.set_ylabel("tempo (s), escala log")
    ax.set_title("Teste de conectividade forte: ingênuo x ótimo", loc="left", fontsize=12)
    ultimo = [r for r in res if r["ingenuo"]][-1]
    ax.annotate(f"n = {ultimo['n']}: {ultimo['ingenuo'] / ultimo['otimo']:.0f}× mais lento",
                (ultimo["n"], ultimo["ingenuo"]), xytext=(10, -4),
                textcoords="offset points", color="#52514e", fontsize=9)
    estilo(ax)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "tempo_conectividade.png"))
    plt.close(fig)


def grafico_razao(res):
    """Quantas vezes o ingênuo é mais lento. Se ele faz n vezes o trabalho do
    ótimo, a razão cresce em linha reta com n."""
    pts = [(r["n"], r["ingenuo"] / r["otimo"]) for r in res if r["ingenuo"]]
    xs, ys = zip(*pts)
    k = sum(y / x for x, y in pts) / len(pts)          # razão ≈ k·n
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=130)
    ax.plot([0, max(xs)], [0, k * max(xs)], linestyle="--", linewidth=1.2,
            color="#8a8984", label=f"reta de referência: {k:.2f} · n")
    ax.plot(xs, ys, marker="o", markersize=6, linewidth=2, color=COR["ingenuo"],
            label="tempo do ingênuo ÷ tempo do ótimo",
            markeredgecolor="white", markeredgewidth=1.5)
    for x, y in pts:
        ax.annotate(f"{y:.0f}×", (x, y), xytext=(6, -12), textcoords="offset points",
                    color="#52514e", fontsize=9)
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("número de locais n (com m = 4n rotas)")
    ax.set_ylabel("quantas vezes mais lento")
    ax.set_title("A diferença cresce junto com n", loc="left", fontsize=12)
    estilo(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "razao_ingenuo_otimo.png"))
    plt.close(fig)


if __name__ == "__main__":
    r = carregar()
    grafico_tempos(r)
    grafico_razao(r)
    print("Gráficos salvos em assets/: tempo_conectividade.png, razao_ingenuo_otimo.png")
