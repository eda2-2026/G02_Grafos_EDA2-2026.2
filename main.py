"""Menu de terminal e demonstração da rede de distribuição.

    python main.py          menu interativo (já começa com a base de exemplo)
    python main.py --demo   demonstração roteirizada de todas as consultas
"""

import sys

from src.rede import RedeDistribuicao, Local
from src.bfs import bfs


def _conectividade():
    """Importa o módulo do diagnóstico (parte do João) só quando precisa."""
    try:
        from src import conectividade
        return conectividade
    except ImportError:
        print("  (o módulo src/conectividade.py ainda não está no repositório)")
        return None


def escolher_mais_perto(rede):
    """Para o diagnóstico: liga as componentes pelos dois locais mais próximos no mapa."""
    def escolher(comp_origem, comp_destino):
        return min(((u, v) for u in comp_origem for v in comp_destino),
                   key=lambda p: (rede.distancia_geo(*p), p))
    return escolher


# ------------------------------------------------------------------ saídas
def titulo(t):
    print("\n" + t)
    print("-" * len(t))


def mostrar_locais(rede):
    titulo(f"{rede.nome}: {len(rede.locais)} locais, {rede.grafo.m} rotas")
    for i in sorted(rede.locais):
        l = rede.locais[i]
        saidas = ", ".join(rede.grafo.vizinhos(i)) or "(nenhuma)"
        print(f"  {i}  {l.nome:<20} {l.tipo:<4}  rotas para: {saidas}")


def mostrar_cobertura(rede, cd):
    titulo(f"Cobertura do {rede.nome_de(cd)} (BFS)")
    camadas = bfs(rede.grafo, cd).camadas()
    for d, cam in enumerate(camadas):
        print(f"  {d} parada(s): " + ", ".join(f"{v} ({rede.nome_de(v)})" for v in cam))
    _, fora = rede.cobertura(cd)
    print("  Fora do alcance: " + (", ".join(rede.nome_de(v) for v in fora) or "nenhuma loja"))


def mostrar_rota(rede, a, b):
    r = rede.rota(a, b)
    if r is None:
        print(f"  Não existe rota de {rede.nome_de(a)} até {rede.nome_de(b)}.")
    else:
        c, p = r
        print(f"  {rede.descrever(c)}  ({p} parada(s))")


def mostrar_transferencia(rede, origem, candidatas):
    r = rede.transferir_lote(origem, candidatas)
    nomes = ", ".join(rede.nome_de(c) for c in candidatas)
    print(f"  Lote vencendo em {rede.nome_de(origem)}; lojas que vendem mais o produto: {nomes}")
    if r is None:
        print("  Nenhuma dessas lojas é alcançável a partir daqui.")
    else:
        dest, c = r
        print(f"  Mandar para {rede.nome_de(dest)}: {rede.descrever(c)} ({len(c) - 1} parada(s))")


def mostrar_recall(rede, loja):
    r = rede.devolucao_recall(loja)
    if r is None:
        print(f"  {rede.nome_de(loja)}: NÃO consegue devolver o lote a nenhum CD!")
    else:
        cd, c = r
        print(f"  {rede.nome_de(loja)} devolve ao {rede.nome_de(cd)}: {rede.descrever(c)}")


def mostrar_diagnostico(rede, aplicar=False):
    con = _conectividade()
    if con is None:
        return
    titulo("Diagnóstico: a rede é fortemente conexa?")
    res = con.fortemente_conexo(rede.grafo, rede.cds()[0] if rede.cds() else None)
    print(f"  Fase 1 (BFS em G a partir de {res.s}): "
          + (f"não alcança {', '.join(res.fora_ida)}" if res.fora_ida else "alcança todos"))
    print(f"  Fase 2 (BFS em Gᴿ a partir de {res.s}): "
          + (f"{', '.join(res.fora_volta)} não chega(m) em {res.s}" if res.fora_volta
             else f"todos chegam em {res.s}"))
    print("  Resposta: " + ("SIM" if res.conexo else "NÃO"))
    if res.conexo:
        return
    d = con.diagnostico(rede.grafo, escolher_mais_perto(rede))
    print(f"\n  {len(d.componentes)} componentes fortemente conexas:")
    for i, c in enumerate(d.componentes):
        marca = []
        if i in d.fontes:
            marca.append("sem entrada")
        if i in d.sumidouros:
            marca.append("sem saída")
        nomes = ", ".join(rede.nome_de(v) for v in c)
        print(f"   [{i}] {nomes}" + (f"  ({'; '.join(marca)})" if marca else ""))
    print(f"\n  Mínimo de rotas novas: {d.minimo_rotas}. Sugestão (locais mais próximos no mapa):")
    for u, v in d.sugestoes:
        print(f"   + {rede.nome_de(u)} → {rede.nome_de(v)}  ({rede.distancia_geo(u, v):.0f} km no mapa)")
    if aplicar:
        for u, v in d.sugestoes:
            rede.adicionar_rota(u, v)
        print("  Rotas adicionadas. Novo teste: "
              + ("SIM" if con.fortemente_conexo(rede.grafo).conexo else "NÃO"))


# ------------------------------------------------------------------ demo
def demo():
    rede = RedeDistribuicao.exemplo()
    mostrar_locais(rede)
    mostrar_cobertura(rede, "CDS")

    titulo("Rota com o menor número de paradas (BFS + árvore de pais)")
    mostrar_rota(rede, "CDS", "SMA")
    mostrar_rota(rede, "TAG", "LSU")
    mostrar_rota(rede, "PLA", "CDS")

    titulo("Transferência de lote que vai vencer")
    mostrar_transferencia(rede, "TAG", ["ASU", "SMA", "PAR"])

    titulo("Recall: devolução de lote recolhido ao CD")
    for loja in ("SAM", "BRZ", "PLA"):
        mostrar_recall(rede, loja)
    print("  Lojas sem nenhuma devolução possível (BFS em Gᴿ a partir dos CDs): "
          + ", ".join(rede.nome_de(l) for l in rede.lojas_sem_devolucao()))

    mostrar_diagnostico(rede, aplicar=True)

    titulo("Depois das rotas novas")
    for loja in ("BRZ", "PLA"):
        mostrar_recall(rede, loja)


# ------------------------------------------------------------------ menu
MENU = """
[1] Listar locais e rotas         [6] Recall: devolução ao CD
[2] Cobertura de um CD            [7] Lojas sem devolução
[3] Rota com menos paradas        [8] Diagnóstico de conectividade forte
[4] Transferir lote que vence     [9] Diagnóstico e aplicar sugestões
[5] Adicionar / remover rota      [S] Salvar   [C] Carregar   [0] Sair
"""


def ler_id(rede, msg):
    while True:
        v = input(msg).strip().upper()
        if v in rede.locais:
            return v
        print("  id inválido; ids: " + ", ".join(sorted(rede.locais)))


def menu():
    rede = RedeDistribuicao.exemplo()
    print("Base de exemplo carregada:", rede.nome)
    while True:
        op = input(MENU + "Opção: ").strip().upper()
        try:
            if op == "1":
                mostrar_locais(rede)
            elif op == "2":
                mostrar_cobertura(rede, ler_id(rede, "CD: "))
            elif op == "3":
                mostrar_rota(rede, ler_id(rede, "Origem: "), ler_id(rede, "Destino: "))
            elif op == "4":
                o = ler_id(rede, "Loja com o lote: ")
                cands = input("Lojas candidatas (ids separados por espaço): ").upper().split()
                mostrar_transferencia(rede, o, [c for c in cands if c in rede.locais])
            elif op == "5":
                a, b = ler_id(rede, "Origem: "), ler_id(rede, "Destino: ")
                if rede.grafo.tem_aresta(a, b):
                    rede.remover_rota(a, b)
                    print("  Rota removida.")
                else:
                    rede.adicionar_rota(a, b)
                    print("  Rota adicionada.")
            elif op == "6":
                mostrar_recall(rede, ler_id(rede, "Loja: "))
            elif op == "7":
                print("  " + (", ".join(rede.nome_de(l) for l in rede.lojas_sem_devolucao()) or "nenhuma"))
            elif op in ("8", "9"):
                mostrar_diagnostico(rede, aplicar=(op == "9"))
            elif op == "S":
                rede.salvar(input("Arquivo: ").strip() or "rede.json")
            elif op == "C":
                rede = RedeDistribuicao.carregar(input("Arquivo: ").strip())
            elif op == "0":
                break
        except (KeyError, ValueError, OSError) as e:
            print("  erro:", e)


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        menu()
