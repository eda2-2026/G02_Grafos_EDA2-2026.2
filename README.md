# G02_Grafos_EDA2-2026.2 — Rede de distribuição de farmácias

**Disciplina:** Estruturas de Dados 2 (EDA2) — 2026.2
**Professor:** Maurício Serrano
**Trabalho:** Grafos
**Dupla:** João Pedro Araújo de Freitas Lyra (232003661) e Rivadalvio Joaquim da Silva Filho (232024026)

**Vídeo de apresentação:** [youtu.be/ID_DO_VIDEO](https://www.youtube.com/watch?v=ID_DO_VIDEO)

[![Assistir à apresentação](https://img.youtube.com/vi/ID_DO_VIDEO/hqdefault.jpg)](https://www.youtube.com/watch?v=ID_DO_VIDEO)

---

## 1. Problema

No trabalho de árvores, a dupla montou o estoque de uma farmácia com
controle de validade (FEFO). Este trabalho sobe um nível: uma **rede** de
farmácias, com centros de distribuição (CDs) e lojas espalhadas pelo
Distrito Federal, ligados por **rotas de caminhão de mão única**. Cada
caminhão faz um circuito fixo, num sentido só: o caminhão que leva
mercadoria do CD até a loja não necessariamente volta pelo mesmo caminho.

Essa mão única é o que cria os problemas reais da rede:

| Pergunta | Quando aparece |
|---|---|
| "Quais lojas o CD consegue abastecer, e com quantas paradas?" | planejar a entrega da semana |
| "Qual o trajeto com menos paradas de A até B?" | entrega urgente ou falta de produto |
| "Este lote vai vencer aqui. Para qual loja que vende mais eu mando?" | evitar perda por validade (a FEFO da rede inteira) |
| "Esta loja consegue devolver um lote recolhido ao CD?" | **recall**: lote com alerta sanitário precisa voltar |
| "Qualquer local consegue mandar mercadoria para qualquer outro?" | auditoria da malha logística |

A última pergunta é a de **conectividade forte**. Quando a resposta é não,
existe pelo menos um local que recebe mercadoria mas não consegue devolver
nada: num recall, o lote fica preso lá.

## 2. Objetivo e divisão

Cada integrante implementou um algoritmo de grafos da disciplina:

| Integrante | Algoritmo | O que ele responde na rede |
|---|---|---|
| **Rivadalvio** | **BFS** (busca em largura), `src/bfs.py` | cobertura do CD, rota com menos paradas, transferência de lote, recall e lojas que não conseguem devolver nada (BFS no grafo reverso) |
| **João Pedro** | **DFS** (busca em profundidade, com pre/post e backtrack), `src/conectividade.py` | DFS(G) com laço externo e o teste de **conectividade forte** (DFS em G e em Gᴿ), com sugestão das rotas que faltam |

Além disso:

1. a rede é um **grafo dirigido** com lista de adjacência implementada do
   zero (`src/grafo.py`);
2. um **experimento** mostra que o teste ótimo de conectividade forte é
   linear e que o ingênuo (uma busca por vértice) fica inviável quando a
   rede cresce.

## 3. O que o software faz

Três formas de uso: a **interface gráfica** (`interface.py`, em Tkinter),
o menu de terminal (`main.py`) e uma demonstração roteirizada
(`main.py --demo`). A base de exemplo (`dados/rede_df.json`) tem 2 CDs
(SIA e Gama), 19 lojas em regiões administrativas do DF e 27 rotas.

![Interface — cobertura pela BFS](assets/interface_cobertura.png)

*BFS a partir do CD SIA: o número em cima de cada local é a quantidade de
paradas (a camada da BFS), a cor escurece quanto mais perto, e as setas
grossas são a árvore BFS. O CD alcança todas as lojas, Planaltina com 7
paradas.*

![Interface — DFS com pre/post](assets/interface_dfs.png)

*DFS(G) a partir do CD SIA: cada local mostra pre/post, e as setas grossas
são a árvore DFS. A busca desce até Planaltina (pre 8, post 9) e só então
volta (backtrack) até o CD para descer pelo CD Gama.*

![Interface — diagnóstico](assets/interface_diagnostico.png)

*Diagnóstico: a fase 1 (DFS em G a partir do CD SIA) alcança todos, mas a
fase 2 (DFS em Gᴿ) mostra que Brazlândia, Sobradinho e Planaltina (em
laranja) recebem mercadoria e não voltam ao CD. As setas tracejadas são as
2 rotas sugeridas, ligando os locais mais próximos no mapa.*

![Interface — recall depois das rotas novas](assets/interface_recall.png)

*Depois de aplicar as sugestões, a rede fica fortemente conexa e
Planaltina consegue devolver um lote ao CD SIA em 3 paradas.*

## 4. Núcleo técnico

### 4.1 Grafo dirigido — `src/grafo.py`

Lista de adjacência (`dict` de listas), memória O(n + m). A lista de cada
vértice fica **em ordem crescente**, então todas as buscas visitam os
vizinhos sempre na mesma ordem (a convenção da disciplina: empate pelo
menor rótulo) e os resultados são reprodutíveis. O método `reverso()`
monta Gᴿ em O(n + m).

### 4.2 BFS — `src/bfs.py` (Rivadalvio)

Fila, vértice marcado **quando entra na fila**, distância e pai de cada
vértice. Como toda rota "custa" uma parada, a camada da BFS é o menor
número de paradas, e subir pelos pais dá o trajeto. O(n + m).

Usos na rede (`src/rede.py`):

| Consulta | Como |
|---|---|
| `cobertura(cd)` | uma BFS a partir do CD |
| `rota(a, b)` | BFS a partir de `a` + caminho pela árvore de pais |
| `transferir_lote(loja, candidatas)` | BFS a partir da loja; vence a candidata com menos paradas (empate: menor id) |
| `devolucao_recall(loja)` | BFS a partir da loja; vence o CD mais próximo |
| `lojas_sem_devolucao()` | uma BFS **por CD em Gᴿ**: v chega ao CD em G ⇔ o CD chega em v em Gᴿ |

A última troca n buscas (uma por loja) por c buscas (uma por CD): com 2
CDs e centenas de lojas, a diferença é enorme.

### 4.3 DFS e conectividade forte — `src/conectividade.py` (João Pedro)

**DFS (`dfs`).** A busca desce sempre no primeiro vizinho ainda não
visitado, em ordem crescente. Quando um vértice não tem mais vizinho novo,
ele recebe o **post** e a busca volta para quem o chamou (**backtrack**).
Com `completa=True` é a DFS(G): o **laço externo** recomeça no menor
vértice ainda não visitado, e o relógio de pre/post não reinicia. A pilha é
explícita, para redes grandes não estourarem o limite de recursão do
Python. O(n + m).

**Teste de conectividade forte (`fortemente_conexo`).** Escolhe um vértice
s (na rede, o CD SIA) e roda uma DFS em G e outra em Gᴿ. Se as duas
alcançam todos, a rede é fortemente conexa; se não, quem ficou de fora é a
prova do "não".

> **Lema.** G é fortemente conexo ⇔ s alcança todos em G **e** todos
> alcançam s em G.
> (⇐) Para quaisquer u e v: u ⇝ s (segunda parte) e s ⇝ v (primeira),
> então u ⇝ v. (⇒) é a própria definição.
> "Todos alcançam s em G" é o mesmo que "s alcança todos em Gᴿ", por isso
> a segunda busca é no grafo reverso.

| Algoritmo | Ideia | Custo |
|---|---|---|
| 1 | uma BFS a partir de cada vértice | O(n · (n + m)) |
| 2 (ingênuo, `fortemente_conexo_ingenuo`) | uma DFS a partir de cada vértice | O(n · (n + m)) |
| 3 (ótimo, `fortemente_conexo`) | busca de s em G e em Gᴿ | O(n + m) |

**Sugestão de rotas (`sugerir_rotas`).** Quando a resposta é não, o sistema
conserta um problema por vez: um local que não volta ao CD ganha uma rota
para o local mais próximo (no mapa) que volta; um local que o CD não
alcança ganha uma rota vinda do local alcançado mais próximo. Depois de
cada rota nova o teste roda de novo, até dar SIM. Na base de exemplo bastam
2 rotas: Brazlândia → Ceilândia e Planaltina → Paranoá (a segunda resolve
Sobradinho junto).

## 5. Experimento

### 5.1 Corretude

`python -m unittest` roda **28 testes**:

* BFS × força bruta (relaxação de todas as arestas até parar de mudar),
  em 40 grafos aleatórios e 3 origens cada; todo caminho devolvido existe
  e tem o tamanho da distância;
* DFS: os pre/post do exemplo da aula; o laço externo com relógio contínuo;
  em 120 grafos, os números formam "parênteses" (todo filho começa depois
  e termina antes do pai) e o alcance é o mesmo da BFS; um caminho de
  20.000 vértices roda sem recursão;
* teste ótimo e ingênuo × matriz de alcance por força bruta, nos mesmos
  120 grafos (esparsos e densos);
* as rotas sugeridas sempre deixam o grafo fortemente conexo;
* as regras da rede sobre a base de exemplo (cobertura, rota, recall,
  transferência, salvar e carregar).

### 5.2 Ingênuo × ótimo

Redes aleatórias **fortemente conexas** (um ciclo por todos os locais +
rotas extras, m = 4n), que é o pior caso do ingênuo: ele só pode dizer
"sim" depois de conferir todos os vértices. Melhor de 3 execuções. Para
comparar, o mesmo teste ótimo também foi medido com a BFS do Rivadalvio no
lugar da DFS.

| n | m | ingênuo, DFS de cada vértice (s) | ótimo com DFS (s) | ótimo com BFS (s) | ingênuo ÷ ótimo |
|---:|---:|---:|---:|---:|---:|
| 250 | 1.000 | 0,0181 | 0,0003 | 0,0002 | 68× |
| 500 | 2.000 | 0,0869 | 0,0006 | 0,0004 | 145× |
| 1.000 | 4.000 | 0,3512 | 0,0013 | 0,0009 | 279× |
| 2.000 | 8.000 | 1,4205 | 0,0026 | 0,0018 | 554× |
| 4.000 | 16.000 | 6,8790 | 0,0053 | 0,0038 | 1.291× |
| 10.000 | 40.000 | — | 0,0175 | 0,0127 | |
| 30.000 | 120.000 | — | 0,0841 | 0,0630 | |
| 100.000 | 400.000 | — | 0,4352 | 0,3349 | |
| 300.000 | 1.200.000 | — | 2,5558 | 1,9812 | |

![Tempo dos testes](assets/tempo_conectividade.png)

![Razão ingênuo/ótimo](assets/razao_ingenuo_otimo.png)

### 5.3 Leituras

* **A diferença cresce com n.** Dobrar a rede multiplica o tempo do
  ingênuo por cerca de 4 a 5 (1,42 s → 6,88 s de 2.000 para 4.000 locais)
  e o do ótimo por cerca de 2. A razão entre os dois fica perto de 0,29·n:
  é o n a mais de O(n · (n + m)).
* **Com 4.000 locais, o ingênuo já leva quase 7 s.** Seguindo a curva
  quadrática (75× mais locais → cerca de 75² vezes mais tempo), com
  300.000 locais ele levaria mais de 10 horas. O ótimo responde em 2,6 s.
* **DFS e BFS empatam na ordem de grandeza**: as duas são O(n + m), e o
  lema vale para qualquer busca que diga "quem s alcança". A BFS ficou uns
  25% mais rápida aqui porque a fila é mais simples que a pilha de
  iteradores da DFS; o que a DFS dá a mais é o pre/post e a árvore DFS.
* O custo por vértice + aresta sobe um pouco nas redes maiores: é efeito
  de memória e de cache dos `dict` do Python, não do algoritmo, que
  continua fazendo um passo por vértice e por aresta.

## 6. Análise de complexidade

| Operação | Custo |
|---|---|
| inserir rota | O(grau) (lista de vizinhos ordenada) |
| montar Gᴿ | O(n + m) |
| BFS, cobertura, rota, transferência, recall | O(n + m) |
| lojas sem devolução | O(c · (n + m)), c = número de CDs |
| DFS e DFS(G) | O(n + m) |
| fortemente conexo (ótimo) | O(n + m) |
| fortemente conexo (ingênuo) | O(n · (n + m)) |
| sugestão de rotas | O(k · (n + m)), k = rotas sugeridas |

## 7. Estrutura do projeto

```
src/
├── grafo.py           grafo dirigido, lista de adjacência e Gᴿ
├── bfs.py             BFS, camadas e caminho com menos paradas      (Rivadalvio)
├── rede.py            a rede de farmácias: consultas de negócio       (Rivadalvio)
└── conectividade.py   DFS com pre/post, conectividade forte, sugestões (João Pedro)

tests/
├── test_bfs.py            grafo e BFS × força bruta
├── test_rede.py           regras da rede na base de exemplo
└── test_conectividade.py  DFS e teste forte × força bruta

dados/rede_df.json   base de exemplo: 2 CDs, 19 lojas, 27 rotas
interface.py         interface gráfica (Tkinter) com o mapa da rede
main.py              menu interativo e demonstração (--demo)
comparacao.py        experimento: ingênuo × ótimo (DFS e BFS)
plot_results.py      gera os gráficos em assets/
assets/              gráficos e capturas da interface
```

## 8. Como executar

Pré-requisito: Python 3.10+. Só os gráficos precisam de dependência externa.

```bash
pip install matplotlib

python interface.py        # interface gráfica (Tkinter já vem com o Python)
python main.py --demo      # demonstração de todas as consultas
python main.py             # menu interativo

python -m unittest -v      # testes

python comparacao.py       # experimento (menos de 1 minuto)
python plot_results.py     # gera os gráficos em assets/
```

No Linux, se o Tkinter não vier instalado: `sudo apt install python3-tk`.

## 9. Bibliografia

- CORMEN, T. H. et al. *Introduction to Algorithms*. 3ª ed. MIT Press,
  2009. (capítulo 22: busca em largura e busca em profundidade)
- KLEINBERG, J.; TARDOS, É. *Algorithm Design*. Pearson, 2006. (capítulo
  3: grafos, conectividade forte e o teste com Gᴿ)
- SEDGEWICK, R.; WAYNE, K. *Algorithms*. 4ª ed. Addison-Wesley, 2011.
- Material da disciplina EDA2 (slides de grafos: BFS, DFS, grafos
  direcionados e conectividade forte).
