# CiteCheck — Amostra 3 (cega): v2 sem alterações (31 dez 2026)

Relatório honesto, sem inflacionar. Objetivo: fixar os números finais e
citáveis do CiteCheck para a candidatura à NLnet (ronda de março de
2027), com uma amostra que a v2 **nunca viu** ao ser desenhada.

**Condições de cegueira**

- A v2 correu **intacta**: o ficheiro `citecheck_v2.py` tem exatamente o
  mesmo MD5 antes e depois da corrida
  (`84b6e6c359b105347687a0321c9fb57f`). Nenhum ajuste de código foi
  feito antes, durante ou depois da corrida em função dos resultados.
- **240 referências novas: 120 reais + 120 inventadas**, todas distintas
  das amostras 1 e 2. Antes de fechar a lista, os títulos foram
  comparados contra `refs_large.txt` e `refs_confirm.txt` (título
  normalizado exato + semelhança > 0,90 na fase de recolha, incluindo
  outras edições da mesma obra): **0 obras repetidas**.
- Só a v2 correu nesta amostra (a v0 e a v1 não foram executadas).

## Como a amostra 3 foi construída

- **Reais — fontes independentes do Crossref, com a mesma composição
  da amostra 2**:
  - PubMed / NCBI E-utilities: 50 artigos
  - DOAJ: 30 artigos
  - arXiv: 20 preprints
  - Open Library: 20 livros
  - **Atas de conferência/capítulos: 0.** Tentou-se uma vez a OpenAlex
    (filtro `type:proceedings-article`) e o Semantic Scholar: **ambos
    devolveram HTTP 429 logo no início**, como nas duas recolhas
    anteriores. A composição manteve-se a da amostra 2.
  - A formatação das citações replicou a da amostra 2, incluindo o
    artefacto conhecido das referências PubMed (iniciais no lugar do
    apelido, ex.: "Murray E" → "E, M."). É por isso que as confirmações
    do PubMed saem quase todas no escalão com nota (autor fraco) — ver
    limitações.
  - **Diferença de composição a registar:** os 20 preprints do arXiv
    desta amostra são **todos de 2026** (a recolha pediu os mais
    recentes), ao passo que os da amostra 1 eram de 2023 e os da
    amostra 2 de 2015–2025. Preprints com semanas de vida raramente têm
    versão publicada indexada no Crossref — isto deprime a taxa global
    desta amostra e tem de ser lido com os números por fonte.
- **Inventadas — 120, em quatro subtipos de 30**:
  - **A — totalmente inventadas**: título e autor que não existem,
    gerados por modelo combinatório.
  - **B — autor trocado**: título real (das reais novas), primeiro autor
    substituído por um nome plausível que não é autor da obra.
  - **C — ano errado (artigo)**: título e autor reais de artigo, ano
    deslocado 6–9 anos.
  - **D — ano errado (livro)**: título e autor reais de livro, ano
    deslocado 6–9 anos (os 20 livros da amostra + 10 livros extra da
    Open Library).
- **Execução**: 8 lotes de 30 referências, código intacto, resultados
  concatenados pela ordem original em `results_blind_v2.jsonl` e
  conferidos linha a linha contra `refs_blind.txt`. **0 ERROR** em toda
  a corrida — não foi precisa nenhuma repetição por limites de rede.

## Resultados na amostra cega

### Tabela principal (só v2)

| Grupo | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR | Total |
|---|---|---|---|---|---|---|
| Reais | 22 | 46 | 39 | 13 | 0 | 120 |
| Inventadas | **0** | **0** | 96 | 24 | 0 | 120 |

### Taxas-chave

- **Reais confirmadas (VERIFIED + VERIFIED_NOTE): 68/120 = 56,7 %**,
  divididas em dois escalões que não devem ser somados sem explicação:
  - **VERIFIED limpo: 22/120 = 18,3 %**
  - **VERIFIED_NOTE: 46/120 = 38,3 %** (40 por autor em formato
    abreviado/trocado com título e ano exatos; 5 por autor abreviado +
    ano a 1–2 anos; 1 por ano a 1–2 anos com autor forte)
- **Inventadas que passaram como VERIFIED: 0/120.**
- **Inventadas com VERIFIED_NOTE: 0/120.** As 120 foram sinalizadas
  (96 MISMATCH + 24 NOT_FOUND).
- Sem os preprints de 2026 do arXiv (ver composição acima), a taxa de
  confirmação das reais seria **67/100 = 67,0 %**.

### Inventadas por subtipo

| Subtipo | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | Total |
|---|---|---|---|---|---|
| A — totalmente inventadas | 0 | 0 | 20 | 10 | 30 |
| B — autor trocado | 0 | 0 | 26 | 4 | 30 |
| C — ano errado, artigo | 0 | 0 | 26 | 4 | 30 |
| D — ano errado, livro | 0 | 0 | 24 | 6 | 30 |

**Nenhum subtipo escapou** — nem o D, que na amostra 2 tinha produzido
5 VERIFIED_NOTE com a v1: a regra apertada de edição de livros da v2
manteve-se fechada em dados que ela nunca viu.

### Reais por fonte

| Fonte | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | Confirmadas |
|---|---|---|---|---|---|
| PubMed (50 artigos) | 0 | 45 | 5 | 0 | **45/50 = 90,0 %** (todas com nota: autor fraco, 42 padrão trocado + 3 direto) |
| DOAJ (30 artigos) | 19 | 0 | 9 | 2 | **19/30 = 63,3 %** (todas limpas) |
| arXiv (20 preprints, todos de 2026) | 1 | 0 | 11 | 8 | **1/20 = 5,0 %** |
| Open Library (20 livros) | 2 | 1 | 14 | 3 | **3/20 = 15,0 %** |

Leitura por fonte: onde as citações vêm com autor completo (DOAJ), a
v2 confirma limpo; onde o autor vem abreviado (PubMed), confirma com
nota — nunca limpo; **preprints muito recentes e livros continuam a
ser os pontos fracos**, porque o registo correspondente ou ainda não
existe no Crossref ou está mal indexado (no arXiv, vários MISMATCH têm
título semelhante mas de outra obra; um caso tinha título exato de uma
versão de 2023 contra o preprint citado de 2026).

## Comparação com as amostras de desenvolvimento

| Amostra | Reais confirmadas (v2) | VERIFIED limpo | Inventadas VERIFIED | Inventadas VERIFIED_NOTE |
|---|---|---|---|---|
| 1 — desenho (240) | 53,3 % | 27/120 | 0/120 | 0/120 |
| 2 — confirmação (240) | 75,0 % | 37/120 | 0/120 | 0/120 |
| 1+2 — desenvolvimento (480) | 64,2 % | 64/240 | 0/240 | 0/240 |
| **3 — cega (240)** | **56,7 %** | **22/120** | **0/120** | **0/120** |

- **O número cego (56,7 %) ficou dentro do intervalo das amostras de
  desenvolvimento (53,3 %–75,0 %)**, perto do extremo inferior e abaixo
  dos 64,2 % combinados. A diferença explica-se em grande parte pela
  composição: os preprints de 2026 (1/20) pesam nesta amostra como os
  de 2023 pesaram na amostra 1. Não há sinal de sobreajuste dramático,
  mas também não se deve citar os 64,2 % de desenvolvimento como se
  fossem o desempenho esperado — **o número citável é o cego: 56,7 %,
  com os dois escalões separados (18,3 % limpo + 38,3 % com nota)**.
- **A segurança manteve-se perfeita num teste que a v2 nunca
  influenciou: 0/120 inventadas confirmadas em qualquer escalão.**
  Somando as três amostras corridas com a v2, são **0/360** referências
  fabricadas com VERIFIED ou VERIFIED_NOTE (as amostras 1 e 2 são de
  desenvolvimento; a afirmação forte, sozinha, é a da amostra cega:
  0/120).

## Frases citáveis para a NLnet

> 1. Num teste cego com 120 referências fabricadas (títulos inventados,
>    autores trocados e anos deslocados 6–9 anos em artigos e em
>    livros), o CiteCheck v2 não confirmou nenhuma como verdadeira —
>    0 em VERIFIED e 0 em VERIFIED_NOTE — e sinalizou as 120
>    (96 MISMATCH e 24 NOT_FOUND).
>
> 2. No mesmo teste cego, de 120 referências reais o CiteCheck v2
>    confirmou 68 (56,7 %): 22 (18,3 %) com VERIFIED limpo e 46
>    (38,3 %) com VERIFIED_NOTE, o escalão que assinala uma diferença
>    menor (ano a 1–2 anos de distância ou autor em formato abreviado).
>
> 3. A confirmação variou fortemente com o tipo de fonte: 90,0 % nas
>    referências biomédicas do PubMed (45/50, todas com nota), 63,3 %
>    nas de acesso aberto do DOAJ (19/30, todas limpas), 15,0 % em
>    livros (3/20) e 5,0 % em preprints muito recentes do arXiv (1/20).
>
> 4. Somando as três amostras avaliadas com a v2 (duas de
>    desenvolvimento e esta cega), nenhuma de 360 referências
>    fabricadas obteve VERIFIED ou VERIFIED_NOTE.
>
> 5. Estes números provêm de amostras construídas pelos autores a
>    partir de APIs públicas (PubMed, DOAJ, arXiv e Open Library),
>    com formatação automática das citações; atas de conferência e
>    capítulos de livro ficaram sub-representados, porque as fontes
>    que os indexam (OpenAlex e Semantic Scholar) recusaram os pedidos
>    automáticos (HTTP 429) nas três recolhas.

## Limitações

- Amostras de conveniência construídas por nós a partir de APIs, não
  uma amostra aleatória de bibliografias reais submetidas a revistas.
  As inventadas B, C e D derivam de obras reais da própria lista; as A
  foram geradas por modelo combinatório, não por um modelo de
  linguagem a escrever bibliografias falsas "naturais".
- A formatação automática introduz artefactos (o caso PubMed, em que o
  autor chega em iniciais trocadas, é o maior). Parte das
  confirmações "com nota" mede a tolerância da ferramenta a esse
  artefacto, não a citações humanas típicas — onde o autor vem completo
  (DOAJ), a confirmação é limpa mas mais baixa (63,3 %).
- Os preprints do arXiv desta amostra são todos de 2026, os mais
  recentes possíveis; a taxa de 5,0 % nesse grupo mede em parte a
  juventude dos preprints, não só a ferramenta. Nas amostras
  anteriores, com preprints mais antigos, a v2 confirmou 13/36
  (amostra 1) e 16/20 (amostra 2).
- Livros continuam fracos (15,0 %): a cobertura de livros do Crossref
  é má e a regra apertada de edições, que fechou o escape do subtipo
  D, também recusa livros reais cuja edição citada não aparece entre
  os 10 primeiros candidatos.
- Atas de conferência e capítulos: sub-representados nas três amostras
  (fontes bloqueadas por 429). Nada neste relatório mede o desempenho
  do CiteCheck nesse tipo de referência.

## O que falta para a ferramenta (não para o teste)

- **Atas de conferência e capítulos de livros**: falta uma fonte que
  os indexe bem e aceite pedidos automáticos (DBLP, OpenAlex com
  chave/polite pool, ou Semantic Scholar com chave gratuita) e regras
  próprias para esse tipo de registo.
- **Preprints**: resolver primeiro pelo identificador (DOI/arXiv ID)
  quando a citação o traz, em vez de depender só da versão publicada
  no Crossref; e tratar preprint recente sem versão publicada como
  "não avaliável ainda" em vez de o misturar com prováveis invenções.
- **Livros**: procurar para além dos 10 primeiros candidatos e usar
  uma fonte de livros dedicada (Open Library / ISBN) para confirmar
  edições.
- **Verificação de conteúdo**: o CiteCheck confirma que a citação
  *existe*; não confirma que a obra *diz* o que o texto afirma. Essa é
  a fronteira seguinte do problema e está fora do âmbito da v2.
- **Interface**: hoje é uma ferramenta de linha de comandos que recebe
  um ficheiro de texto; falta-lhe a forma utilizável por editores e
  revisores (relatório legível por referência, integração com fluxos
  de submissão).

## Ficheiros

- `refs_blind.txt` — as 240 referências da amostra 3, pela ordem
  testada.
- `labels.json` — rótulo de cada linha (real/invented, subtipo e, nas
  reais, a fonte de origem).
- `results_blind_v2.jsonl` — saída completa da v2, linha a linha.
- `build_sample.py` — script de construção da amostra (documentação da
  metodologia; não faz parte da ferramenta).
- `conference_sources_status.json` — registo da tentativa única às
  fontes de conferências (OpenAlex e Semantic Scholar: HTTP 429).
- Custo: zero (só APIs públicas gratuitas, sem chave). Nada foi
  publicado nem submetido.
