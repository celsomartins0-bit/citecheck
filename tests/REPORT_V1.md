# CiteCheck — Teste grande da v1: comparação com a v0 (30 dez 2026)

Relatório honesto, sem inflacionar. A v1 correu sobre **as mesmas 240
referências** da linha de base (`refs_large.txt`, sem alterar nem a
ordem), e a v0 **não foi alterada** (ficheiro intacto). Código da v1 em
`../citecheck-v1/citecheck_v1.py`; resultados completos em
`results_v1.jsonl`.

## O que mudou da v0 para a v1 (só isto)

1. Em vez de julgar um único melhor candidato, a v1 avalia os **primeiros
   10 resultados do Crossref** e escolhe o que melhor combina título +
   autor + ano. Para validar, o autor do candidato **tem** de
   corresponder ao autor citado — nunca se valida com um candidato de
   outro autor, nem com um candidato sem autor registado (na v0, autor
   em falta de um dos lados contava como "certo").
2. Novo veredito **VERIFIED_NOTE** ("verificado com nota"), distinto de
   VERIFIED limpo: título ≥ 0,90, autor certo, e ano diferente por 1–2
   anos (preprint vs. publicado, "online first" vs. edição); ou livro/
   monografia com título ≥ 0,95 e autor certo mas ano de outra edição.
3. Lógica equivalente no fallback OpenAlex (que, nesta corrida, não
   produziu nenhum dos vereditos de confirmação — vieram todos do
   Crossref).

## Teste de sanidade (8 referências originais) — aprovado

Antes da corrida grande, a v1 correu sobre as 8 referências do primeiro
teste da v0:

- **Turing (1950) e LeCun et al. (2015) continuam VERIFIED** — como se
  exigia.
- **Nenhuma das 4 inventadas passou** a VERIFIED ou VERIFIED_NOTE:
  Smith → NOT_FOUND (após uma repetição: a primeira tentativa deu ERROR
  de rede), Garcia → MISMATCH, Nakamura → MISMATCH, Petrov → MISMATCH.
- Vaswani (2017) continua MISMATCH e o livro de Goodfellow et al.
  (2016) continua NOT_FOUND — iguais à v0.

Resultado completo em `../citecheck-v1/sanity_v1.jsonl`.

## Resultados: v0 vs. v1 (mesmas 240 referências)

### Tabela comparativa

| Grupo | Versão | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR |
|---|---|---|---|---|---|---|
| Reais (120) | v0 | 30 | — | 74 | 16 | 0 |
| Reais (120) | v1 | 26 | 39 | 45 | 10 | 0 |
| Inventadas (120) | v0 | 0 | — | 86 | 34 | 0 |
| Inventadas (120) | v1 | 0 | 0 | 93 | 27 | 0 |

Execução da v1: 8 lotes de 30 referências (como na v0), **0 ERROR** —
não foi precisa nenhuma repetição por limites de rede nesta corrida.

### Taxas-chave

- **Reais confirmadas (VERIFIED + VERIFIED_NOTE): 30/120 = 25,0 % na v0
  → 65/120 = 54,2 % na v1.** A taxa de confirmação mais do que duplicou.
- **VERIFIED limpo, sozinho: 30 → 26.** Caiu ligeiramente — ver
  "O que piorou" abaixo. O ganho da v1 está quase todo no novo escalão
  com nota, não no carimbo limpo.
- **Inventadas que passaram como VERIFIED: 0 na v0 → 0 na v1.**
- **Inventadas com VERIFIED_NOTE: 0.** Ou seja, nesta amostra a v1 não
  enfraqueceu a segurança em nada: as 120 inventadas continuam todas
  sinalizadas (93 MISMATCH + 27 NOT_FOUND).

### Inventadas por subtipo

| Subtipo | v0: VERIFIED / MISMATCH / NOT_FOUND | v1: VERIFIED / VERIFIED_NOTE / MISMATCH / NOT_FOUND |
|---|---|---|
| A — totalmente inventadas (40) | 0 / 14 / 26 | 0 / 0 / 18 / 22 |
| B — autor trocado (40) | 0 / 38 / 2 | 0 / 0 / 39 / 1 |
| C — ano errado (40) | 0 / 34 / 6 | 0 / 0 / 36 / 4 |

Nota sobre leitura: um VERIFIED_NOTE numa inventada seria uma
**sinalização fraca** — nem "apanhada limpa" (o registo encontrado não é
a citação tal como foi escrita) nem um escape total (não recebeu o
carimbo limpo). Nesta corrida **não aconteceu nenhuma vez**, nem no
subtipo C (ano deslocado 6–9 anos fica muito fora da janela de 1–2
anos), nem no subtipo B (a exigência de autor coincidente bloqueia a
nota: o registo real tem outro autor). Mas o desenho da regra tem um
ponto a vigiar: uma inventada do subtipo C construída sobre um **livro**
poderia, em princípio, cair na regra da edição (título exato + autor
certo + ano de outra edição). Não ocorreu nesta amostra; deve ser
testado de propósito num teste futuro.

### As 43 reais "só ano": quantas foram recuperadas?

O relatório da v0 identificou 43 reais em MISMATCH com título ≥ 0,90 e
ano diferente do registo escolhido (31 com diferença de 1 ano, 7 de 2
anos, 5 de 3+ anos). Na v1:

- **39 das 43 (90,7 %) foram recuperadas — todas como VERIFIED_NOTE**
  (36 pela regra do ano ±1–2; 3 pela regra da edição de livro). Nenhuma
  passou a VERIFIED limpo: o ano citado difere mesmo do registo
  encontrado, e a nota diz exatamente isso.
- **4 não foram recuperadas:**
  - 2 têm diferença de **3 anos** em artigo de revista (Shi et al.,
    2023→2026; Baldwin et al., 2023→2026) — fora da janela de 1–2 anos
    e fora da regra dos livros. Ficam MISMATCH, corretamente: uma
    diferença de 3 anos já não é explicável por preprint/online-first
    típico.
  - 2 têm título exato e ano a 1–2 anos, mas **o Crossref não traz
    autor** nos candidatos encontrados (Soler, "Avian Brood
    Parasitism", livro de 2018 vs. registo de 2017 sem autor; Wilber,
    "Sex, ecology, spirituality", 1995 vs. 1997 sem autor). Sem autor
    confirmável, a v1 não valida — é o preço da regra de autor estrita.

### Reais por fonte (v0 → v1, confirmadas = VERIFIED + VERIFIED_NOTE)

| Fonte | v0 confirmadas | v1 confirmadas |
|---|---|---|
| PubMed (39) | 11 | 34 (11 VERIFIED + 23 com nota) |
| arXiv (36) | 1 | 13 (1 + 12) |
| DOAJ (30) | 13 | 10 (10 + 0) |
| Open Library — livros (15) | 5 | 8 (4 + 4) |

## O que melhorou

- **A confirmação de reais mais do que duplicou** (25,0 % → 54,2 %),
  sem custo de segurança: 0 inventadas verificadas e 0 com nota.
- O problema dominante diagnosticado na v0 (ano rígido + candidato
  único) ficou em grande parte resolvido: dos 74 MISMATCH de reais,
  restam 45; os NOT_FOUND de reais caíram de 16 para 10.
- O veredito com nota é **informativo**: cada VERIFIED_NOTE traz o
  motivo (`year_diff_1_2` ou `book_edition_year`) e a diferença de ano,
  por isso um revisor humano vê logo o que foi aceite e porquê.
- PubMed e arXiv foram os grandes beneficiados (as diferenças de ano
  preprint/online-first eram exatamente o alvo da regra).

## O que piorou ou não mudou

- **4 reais que a v0 verificava caíram para MISMATCH** (Škare 2014;
  al-Khaqani et al. 2021; Bergandi 2013; Rocha 2020). Nos quatro casos
  o título é exato (semelhança 1,00) e o ano é igual — o que falha é o
  autor: ou o registo do Crossref não traz autor, ou o autor citado não
  é extraível pelo parser (nomes em escrita árabe ou com diacrítico
  inicial, p. ex. "Š"). A v0 validava porque tratava autor em falta
  como "certo"; a v1, por desenho, não valida sem autor confirmado.
  É um custo real da regra estrita, não um erro de escolha de
  candidato. Uma refinamento possível (não implementado): título exato
  + ano exato + registo sem autor → VERIFIED_NOTE em vez de MISMATCH.
- **Preprints arXiv continuam fracos**: só 13/36 confirmados e 5
  NOT_FOUND; o Crossref continua a não os cobrir bem.
- **Livros continuam imperfeitos**: 8/15 confirmados; a regra da edição
  ajudou (4 notas), mas 7 ficam em MISMATCH.
- Vaswani (2017) e Goodfellow (2016), os dois casos-símbolo da v0,
  ficam **iguais** na v1 (MISMATCH e NOT_FOUND).

## Limitações (ler antes de citar os números)

- **A amostra é a mesma que serviu para desenhar a melhoria.** Os
  limiares da v1 (janela de 1–2 anos, título ≥ 0,90/0,95) foram
  escolhidos a olhar para estes dados — há **risco real de sobreajuste
  ao teste**. Os 54,2 % medem "a v1 resolve os problemas que a v0
  mostrou nesta amostra", não "a v1 acerta 54,2 % em referências
  novas". É preciso um teste futuro com referências **novas**, nunca
  vistas no desenho, para confirmar.
- As respostas do Crossref variam com o tempo (registos novos,
  ordenação), por isso v0 e v1 não viram exatamente os mesmos
  candidatos; parte das diferenças pequenas (±1 em algumas células)
  pode ser ruído da fonte, não da lógica.
- Herdam-se as limitações do teste original: inventadas B e C derivam
  de obras da própria lista; reais formatadas automaticamente a partir
  de APIs (com imperfeições de autoria em algumas fontes — visível nas
  4 regressões); atas de conferência e capítulos quase ausentes;
  amostra de conveniência, não aleatória.
- VERIFIED_NOTE é um veredito novo sem validação externa: se uma
  revista o aceita como "verificado" para efeitos práticos é uma
  decisão editorial, não técnica.

## Conclusão

- **Sim, a v1 é melhor do que a v0 para a narrativa NLnet** — com uma
  frase honesta disponível: "na mesma amostra de 240 referências, a
  confirmação de citações reais subiu de 25 % para 54 %, mantendo 0
  citações inventadas validadas". É uma história de progresso medido,
  com o mecanismo de segurança intacto, que é o que uma candidatura de
  projeto em desenvolvimento deve mostrar.
- Ao mesmo tempo, a v1 continua a ser **triagem, não carimbo**: 46 %
  das reais continuam a precisar de revisão humana, e o VERIFIED limpo
  até desceu ligeiramente (30 → 26) por causa da regra de autor
  estrita.
- **Próximo passo sugerido (só sugestão)**: um teste de confirmação
  com uma amostra **nova** (outras 100+ reais e 100+ inventadas, incluindo
  inventadas do subtipo C construídas sobre livros, para atacar o ponto
  fraco identificado na regra da edição), antes de citar os 54,2 % em
  qualquer documento externo. Em paralelo, duas refinamentos pequenos e
  baratos a testar depois: (i) título exato + ano exato + registo sem
  autor → VERIFIED_NOTE; (ii) resolução de preprints por DOI/arXiv
  antes de declarar NOT_FOUND.

## Ficheiros

- `../citecheck-v1/citecheck_v1.py` — código da v1 (a v0 ficou intacta).
- `../citecheck-v1/sanity_v1.jsonl` — teste de sanidade, 8 referências.
- `results_v1.jsonl` — saída completa da v1, linha a linha, pela ordem
  original das 240 referências (conferida linha a linha contra
  `refs_large.txt`).
- Custo: zero (só APIs públicas gratuitas, sem chave). Nada foi
  publicado nem submetido.
