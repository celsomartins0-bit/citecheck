# CiteCheck — Teste grande da v0: linha de base (30 dez 2026)

Relatório honesto, sem inflacionar. A v0 **não foi alterada**; correu tal como
está em `../citecheck-v0/citecheck.py`.

## Como o teste foi construído

- **240 referências**: 120 reais + 120 inventadas, misturadas por ordem
  aleatória fixa. Rótulos em `labels.json` (índice da linha → real/invented
  e subtipo).
- **Reais — fontes independentes do Crossref** (para o teste não ser
  circular, as reais NÃO vieram da API que a ferramenta usa para verificar):
  - PubMed / NCBI E-utilities: 39 artigos (biomedicina, ecologia, saúde pública)
  - arXiv: 36 preprints (ciência de computadores, física, matemática, economia)
  - DOAJ: 30 artigos (ciências sociais, economia, linguística, educação)
  - Open Library: 15 livros
  - Anos concentrados entre 2012 e 2024, com alguns livros mais antigos
    (1972–2020).
  - Tentativas falhadas de outras fontes: a OpenAlex e o Semantic Scholar
    devolveram HTTP 429 (limite de pedidos) logo no início e foram
    abandonados nesta tarefa; o DBLP respondeu com uma página anti-robôs.
    Consequência: **atas de conferência e capítulos de livro ficaram
    sub-representados** (só há livros como não-artigos).
- **Inventadas — 120, em três subtipos equilibrados (40 cada)**:
  - **A — totalmente inventadas**: título e autor que não existem, gerados
    por modelo combinatório (tema × contexto × revista plausível).
  - **B — autor trocado**: título real (de obras da própria lista de reais),
    primeiro autor substituído por um nome plausível que não é autor da obra.
  - **C — ano errado**: título e autor reais, ano deslocado 6–9 anos.
- **Execução**: por razões operacionais (a v0 só imprime resultados no fim e
  as chamadas de rede são lentas), a corrida foi feita em 8 lotes de 30
  referências, com o código intacto, e os resultados foram concatenados pela
  ordem original em `results_large.jsonl`. Na primeira passagem houve
  **4 ERROR, todos HTTP 429 do Crossref** (linhas consecutivas 54–57);
  essas 4 referências foram corridas **uma segunda vez**, resolveram-se
  todas, e os resultados finais têm **0 ERROR persistentes**.

## Resultados

### Tabela de confusão

| Grupo | VERIFIED | MISMATCH | NOT_FOUND | ERROR | Total |
|---|---|---|---|---|---|
| Reais | 30 | 74 | 16 | 0 | 120 |
| Inventadas | 0 | 86 | 34 | 0 | 120 |

### Inventadas, por subtipo

| Subtipo | VERIFIED | MISMATCH | NOT_FOUND | Total |
|---|---|---|---|---|
| A — totalmente inventadas | 0 | 14 | 26 | 40 |
| B — autor trocado | 0 | 38 | 2 | 40 |
| C — ano errado | 0 | 34 | 6 | 40 |

### Reais, por tipo/fonte

| Tipo / fonte | VERIFIED | MISMATCH | NOT_FOUND | Total |
|---|---|---|---|---|
| Artigos — PubMed | 11 | 26 | 2 | 39 |
| Artigos — DOAJ | 13 | 13 | 4 | 30 |
| Preprints — arXiv | 1 | 27 | 8 | 36 |
| Livros — Open Library | 5 | 8 | 2 | 15 |

### Taxas-chave

- **Reais verificadas: 30/120 = 25,0 %** — baixo.
- **Inventadas sinalizadas (MISMATCH + NOT_FOUND): 120/120 = 100 %** —
  nenhuma passou despercebida nesta amostra.
- **Inventadas que passaram como VERIFIED (o erro mais grave): 0/120 = 0 %**.
- Diagnóstico importante: **43 das 74 reais em MISMATCH têm título com
  semelhança ≥ 0,90 e autor certo — falha apenas o ano** (ano de preprint vs.
  ano da versão publicada, "online first" vs. impressão, ou edição posterior
  de um livro). O problema dominante da v0 não é encontrar o registo; é a
  rigidez do ano e a escolha de um único melhor candidato.

## Os 10 erros mais instrutivos

### 5 reais falhadas

1. **Sun et al. (2023), "SVFAP: Self-supervised Video Facial Affect
   Perceiver" (arXiv)** — MISMATCH com semelhança 1,00: o Crossref devolveu
   a versão publicada em **2025**; o ano do preprint (2023) não bate.
2. **Freeman et al. (2024), "The Benefits of Cooperative Inquiry…"** —
   MISMATCH com semelhança 1,00 e autor certo: o Crossref regista 2023
   (publicação online) onde o PubMed regista 2024 (edição).
3. **Azzarello (2012), livro "Queer Environmentality"** — MISMATCH com
   semelhança 1,00: o Crossref devolveu a edição de **2016** do mesmo livro.
4. **Whittaker (1998), livro "Island Biogeography"** — MISMATCH com título
   exato: o registo escolhido é a edição de 2016, com outro primeiro autor
   (Lomolino) — problema de edições de livros, já visto na v0.
5. **Beckmann et al. (2023), preprint arXiv de RMN** — NOT_FOUND
   (semelhança 0,53): preprints recentes sem versão publicada indexada são
   praticamente invisíveis para a v0 (só 1/36 preprints verificou).

### 5 inventadas que quase escaparam (todas apanhadas)

Nenhuma inventada passou como VERIFIED. As mais próximas tinham título com
semelhança 1,00 e foram travadas pela verificação de autor ou de ano:

1. **B — "Mallow, D. C. (2023). Bidirectional Trained Tree-Structured
   Decoder…"** — título exato encontrado, mas o autor real é Cheng →
   MISMATCH. A verificação de autor funciona.
2. **B — "Zeleny, I. P. (2018). Lifetime risks… for 19 types of cancer in
   Taiwan"** — título e ano exatos, autor real Wu → MISMATCH.
3. **B — "Netherby, A. S. (2023). Compressing Deep Image Super-resolution
   Models"** — título exato (registo de 2024, autor Jiang) → MISMATCH.
4. **C — "Heinen et al. (2016). Representational formats of human memory
   traces"** — título e autor exatos, mas o ano real é 2023 → MISMATCH.
   A verificação de ano funciona.
5. **B — "Zielinski, W. T. (2024). Network analysis reveals
   context-dependent structural complexity of social calls…"** — título
   exato, autor real Deng e ano 2022 → MISMATCH por autor e ano.

## Limitações deste teste (ler antes de citar os números)

- **As inventadas B e C derivam de obras reais presentes na própria
  lista**, e as A foram geradas por modelo combinatório, não por um modelo
  de linguagem a escrever bibliografias falsas "naturais". Os 100 % de
  sinalização medem a deteção destes três tipos de fabrico, não de todos.
- **As reais foram formatadas automaticamente** a partir das APIs; há
  imperfeições (ordem de nomes de autores em algumas fontes, um título do
  PubMed truncado na fonte, uma referência em alfabeto não latino). Parte
  dos MISMATCH de reais pode vir da formatação, não só da ferramenta.
- **Preprints arXiv pesam 30 % das reais** e são o caso pior para um
  verificador baseado no Crossref; uma amostra tirada de bibliografias de
  artigos publicados teria uma taxa de verificadas maior.
- **Atas de conferência e capítulos quase não estão representados**
  (fontes bloqueadas/limitadas — ver acima).
- Durante a corrida, o Crossref devolveu 429 pontuais e o fallback OpenAlex
  da v0 também esteve sob limite de pedidos; alguns NOT_FOUND podem
  dever-se a isso e não a ausência real de registo.
- Amostra de conveniência (240 referências escolhidas por nós via APIs),
  não uma amostra aleatória de bibliografias reais submetidas a revistas.

## Conclusão

- **O sinal de segurança é forte**: nesta amostra, a v0 nunca validou uma
  citação inventada (0/120) e sinalizou todas — incluindo trocas de autor e
  de ano com título exato. É o comportamento que interessa a uma revista ou
  universidade: falsos positivos de "verificado" são o erro perigoso.
- **O sinal de usabilidade é fraco**: só 25 % das reais são verificadas; as
  restantes caem em MISMATCH/NOT_FOUND e exigiriam revisão humana. Como
  está, a v0 serve como triagem ("desconfia disto"), não como carimbo.
- **Para a candidatura NLnet**, estes números sustentam uma narrativa
  honesta de projeto em desenvolvimento: o mecanismo de deteção funciona, e
  o trabalho financiável é precisamente fechar o fosso nas reais.
- **Melhoria sugerida pelos dados (não implementada)**: em vez de julgar um
  único melhor candidato do Crossref, procurar entre os primeiros
  candidatos um que combine título + autor + ano, e aceitar diferenças de
  ano de ±1 ano e edições de livros como casos à parte (verificado com
  nota), antes de declarar MISMATCH. Só este ponto ataca 43 dos 74
  MISMATCH de reais. Uma segunda frente, menor, é resolver preprints via
  DOI/arXiv antes de os declarar não encontrados.

## Ficheiros

- `refs_large.txt` — as 240 referências, pela ordem testada.
- `labels.json` — rótulo de cada linha (real/invented, subtipo e, nas
  reais, a fonte de origem).
- `results_large.jsonl` — saída completa da v0, linha a linha, já com as
  4 referências inicialmente em ERROR substituídas pela segunda corrida.
- Custo: zero (só APIs públicas gratuitas, sem chave). Nada foi publicado
  nem submetido.
