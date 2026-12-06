# Rede de distribuição de farmácias — BFS e conectividade forte

Cada local (centro de distribuição ou loja) é um vértice e cada rota de caminhão
é uma aresta **dirigida** (mão única). O sistema responde:

- **Cobertura** de um CD: quais lojas ele abastece e com quantas paradas (BFS);
- **Rota com menos paradas** entre dois locais (BFS + árvore de pais);
- **Transferência de lote** que vai vencer para a loja candidata mais próxima;
- **Recall**: para qual CD uma loja consegue devolver um lote recolhido;
- **Lojas sem devolução**: uma BFS por CD no grafo reverso Gᴿ;
- **Diagnóstico de conectividade forte** (`src/conectividade.py`): componentes
  fortemente conexas e o mínimo de rotas novas para tornar a rede fortemente conexa.

## Estrutura

```
src/grafo.py         grafo dirigido com lista de adjacência (vizinhos em ordem crescente)
src/bfs.py           BFS, camadas, árvore BFS e reconstrução do caminho
src/rede.py          regras da rede de distribuição (consultas, salvar/carregar JSON)
src/conectividade.py diagnóstico de conectividade forte (parte do João)
dados/rede_df.json   base de exemplo: 2 CDs e 19 lojas no Distrito Federal
main.py              menu de terminal e demonstração
interface.py         interface gráfica (Tkinter)
tests/               testes automatizados (unittest)
```

## Como executar

Requer Python 3.8+ (só biblioteca padrão; Tkinter já vem com o Python no Windows).

```bash
python interface.py        # interface gráfica
python main.py             # menu interativo
python main.py --demo      # demonstração de todas as consultas
python -m unittest -v      # testes
```

Na interface, clique com o botão **esquerdo** num local para escolher a origem
e com o **direito** para escolher o destino.

## Capturas de tela

**Cobertura do CD SIA (BFS):** cada número é a quantidade de paradas a partir
da origem; as setas grossas formam a árvore BFS.

![Cobertura BFS](docs/img/cobertura_bfs.png)

**Recall:** Planaltina devolve o lote ao CD SIA em 3 paradas.

![Recall](docs/img/recall.png)

**Diagnóstico:** a rede não é fortemente conexa. Kosaraju encontra 3
componentes, e as 2 rotas sugeridas aparecem tracejadas.

![Diagnóstico](docs/img/diagnostico.png)
