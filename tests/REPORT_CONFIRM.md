# CiteCheck — Teste de confirmação com amostra nova: v0 vs. v1 (30 dez 2026)

Relatório honesto, sem inflacionar. Objetivo: verificar, com referências que
a v1 **nunca viu** ao ser desenhada, se os números do teste anterior se
confirmam (v1: 54,2 % de reais confirmadas; 0 inventadas validadas) e se a
v1 continua melhor que a v0 em dados novos. **Nenhum código foi alterado**
neste teste; correram as duas versões tal como estão.

## Como a amostra nova foi construída

- **240 referências novas: 120 reais + 120 inventadas**, todas distintas do
  teste anterior. Antes de fechar a lista, os títulos foram comparados
  contra `refs_large.txt` (título normalizado exato + semelhança > 0,90 na
  fase de recolha): **0 obras repetidas** (a mesma obra noutra edição
  também foi excluída).
- **Reais — fontes independentes do Crossref** (as mesmas do teste
  anterior, para comparabilidade):
  - PubMed / NCBI E-utilities: 50 artigos
  - DOAJ: 30 artigos
  - arXiv: 20 preprints
  - Open Library: 20 livros
  - **Atas de conferência/capítulos: 0.** Tentou-se outra vez a OpenAlex
    (filtro `type:proceedings-article`) e o Semantic Scholar: **ambos
    devolveram HTTP 429 logo no início**, como no teste anterior. A quota
    foi redistribuída para o PubMed. Limitação registada abaixo.
  - Nota de composição: face ao teste anterior (39 PubMed / 30 DOAJ /
    36 arXiv / 15 livros), esta amostra tem **proporcionalmente menos
    preprints** (20 vs. 36) — o pior caso da v0 — o que, por si só,
    favorece as taxas globais das duas versões. As comparações entre
    amostras têm de ser lidas com isto em conta.
- **Inventadas — 120, em quatro subtipos de 30**:
  - **A — totalmente inventadas**: título e autor que não existem.
  - **B — autor trocado**: título real (das reais novas), primeiro autor
    substituído por nome plausível.
  - **C — ano errado (artigo)**: título e autor reais de artigo, ano
    deslocado 6–9 anos.
  - **D — ano errado (livro) — NOVO**: título e autor reais de livro, ano
    deslocado 6–9 anos. Testa o ponto fraco teórico da regra da edição de
    livros da v1.
- **Execução**: cada versão correu em 8 lotes de 30, código intacto,
  resultados concatenados pela ordem original. Erros de rede: **3 ERROR
  iniciais em cada versão** (limites do Crossref), repetidos uma vez —
  **0 ERROR persistentes** nas duas versões.

## Resultados na amostra nova

### Tabela principal: v0 vs. v1

| Grupo | Versão | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR | Total |
|---|---|---|---|---|---|---|---|
| Reais (120) | v0 | 68 | — | 43 | 9 | 0 | 120 |
| Reais (120) | v1 | 37 | 10 | 67 | 6 | 0 | 120 |
| Inventadas (120) | v0 | **2** | — | 95 | 23 | 0 | 120 |
| Inventadas (120) | v1 | **0** | **5** | 100 | 15 | 0 | 120 |

### Taxas-chave

- **Reais confirmadas (VERIFIED + VERIFIED_NOTE):**
  - v0: **68/120 = 56,7 %** (nesta amostra; no teste anterior eram 25,0 % —
    a diferença deve-se em grande parte à composição: menos preprints e
    preprints do arXiv mais "estabelecidos" desta vez).
  - v1: **47/120 = 39,2 %** — **abaixo dos 54,2 % do teste anterior e
    abaixo da v0 nesta mesma amostra.**
- **Inventadas com VERIFIED limpo:** v0 **2/120** (primeira vez que
  acontece, nas duas amostras); v1 **0/120**.
- **Inventadas com VERIFIED_NOTE (só v1): 5/120 — todas do subtipo D.**
- **Inventadas sinalizadas (MISMATCH + NOT_FOUND):** v0 118/120 (98,3 %);
  v1 115/120 (95,8 %), com as restantes 5 em VERIFIED_NOTE (sinalização
  fraca, ver subtipo D).

### Inventadas por subtipo

| Subtipo | v0: VERIFIED / MISMATCH / NOT_FOUND | v1: VERIFIED / VERIFIED_NOTE / MISMATCH / NOT_FOUND |
|---|---|---|
| A — totalmente inventadas (30) | 0 / 19 / 11 | 0 / 0 / 24 / 6 |
| B — autor trocado (30) | **2** / 25 / 3 | 0 / 0 / 28 / 2 |
| C — ano errado, artigo (30) | 0 / 28 / 2 | 0 / 0 / 29 / 1 |
| D — ano errado, livro (30) | 0 / 23 / 7 | 0 / **5** / 19 / 6 |

### Reais por fonte (confirmadas = VERIFIED + VERIFIED_NOTE)

| Fonte | v0 | v1 |
|---|---|---|
| PubMed (50 artigos) | 29 | **0** |
| DOAJ (30 artigos) | 23 | 26 |
| arXiv (20 preprints) | 10 | 16 |
| Open Library (20 livros) | 6 | 5 |

## O que a amostra nova revelou

### 1. Os 54,2 % da v1 NÃO se confirmam

Na amostra nova, a v1 confirma 39,2 % das reais — menos 15 pontos do que no
teste em que foi desenhada, e **menos do que a v0 na mesma amostra**
(56,7 %). Houve sobreajuste parcial ao primeiro teste, sim. Mas a causa
principal da queda é específica e identificável (ponto 2), não uma
degradação geral: no DOAJ e no arXiv a v1 **melhorou** face à v0
(26 vs. 23; 16 vs. 10).

### 2. A fragilidade exposta: autor obrigatório + nomes abreviados

**A v1 confirmou 0 das 50 reais do PubMed.** O motivo não é o ano nem o
título (muitas têm semelhança 1,00): é o autor. Os registos do PubMed via
E-utilities trazem nomes já abreviados ("Smith JA"), e a formatação
automática da amostra produziu citações com o apelido reduzido a uma letra
(ex.: "M, T., CH, J., & N, L. (2025)"). A v1 extrai essa letra como
"autor", o autor do registo do Crossref nunca coincide, e a regra de
autor obrigatório bloqueia qualquer confirmação — mesmo com título exato
e ano certo.

Duas leituras, ambas verdadeiras:

- **Artefacto da amostra:** bibliografias reais escritas por humanos não
  trazem apelidos de uma letra; com nomes completos (DOAJ), a v1 confirma
  26/30. Parte do colapso do PubMed é defeito da nossa formatação
  automática, não da ferramenta.
- **Fragilidade real da v1:** a regra "sem autor coincidente, nada
  confirma" não tem qualquer tolerância a citações mal formatadas,
  abreviadas ou com o autor em escrita não latina (o mesmo custo já visto
  no teste anterior, onde fez o VERIFIED limpo descer de 30 para 26).
  Utilizadores reais colam referências imperfeitas; uma ferramenta que
  confirma 0 % delas nesse formato não é utilizável sem uma via de
  recurso.

A v0, ao contrário, trata "autor em falta de um dos lados" como
compatível — e foi essa brandura que lhe permitiu verificar estas reais…
e também validar inventadas (ponto 3). É o mesmo botão a produzir o bem e
o mal.

### 3. Segurança: a v1 ganha no carimbo limpo, perde na nota — como previsto

- **A v0 validou 2 inventadas como VERIFIED nesta amostra** — as primeiras
  em 240 inventadas testadas. Ambas do subtipo B e ambas **livros**
  ("Ecology, Evolution and Behaviour of Wild Cattle" e "Cooperative
  Breeding in Vertebrates", com autor trocado): o registo do Crossref
  desses livros não traz autor, a v0 conta autor em falta como "certo",
  e título exato + ano real = VERIFIED. É exatamente o buraco que a regra
  de autor obrigatório da v1 foi desenhada para fechar — e fechou:
  **v1: 0 VERIFIED em inventadas, nas duas amostras (0/240).**
- **O subtipo D escapou parcialmente, como a teoria previa:** 5 dos 30
  livros com ano deslocado 6–9 anos receberam **VERIFIED_NOTE** na v1,
  pela regra da edição de livros (título exato + autor certo + candidato
  do tipo livro com ano diferente = "outra edição"). Exemplos:
  "Anolis Lizards of the Caribbean" citado como 2004, registo de 1995;
  "Philosophy of Mind" citado como 2003, registo de 2018;
  "A Little History of Science" citado como 2005, registo de 2017.
  Um VERIFIED_NOTE **não é** uma apanhada limpa: a citação tal como foi
  escrita não foi confirmada; mas também não é um escape total — não
  recebeu o carimbo limpo. É uma **sinalização fraca**: para um livro com
  muitas edições, "existe com este título e autor, noutro ano" é
  informação quase inútil para distinguir edição legítima de ano
  inventado. Na prática, 5/30 do subtipo D (16,7 %) passam com uma nota
  que um utilizador distraído pode ler como "ok".
- Nos subtipos A, B e C, a v1 foi perfeita nesta amostra: 0 VERIFIED e
  0 VERIFIED_NOTE em 90 inventadas.

### 4. Comparação direta com o teste anterior

| Métrica | Teste anterior (240) | Amostra nova (240) |
|---|---|---|
| v0 — reais confirmadas | 25,0 % | 56,7 % |
| v1 — reais confirmadas | 54,2 % | 39,2 % |
| v0 — inventadas VERIFIED | 0/120 | **2/120** |
| v1 — inventadas VERIFIED | 0/120 | 0/120 |
| v1 — inventadas VERIFIED_NOTE | 0/120 | **5/120** (todas D) |

As taxas de reais das duas versões **trocaram de posição** entre amostras
— sinal claro de que a taxa de confirmação depende fortemente da
composição da amostra (preprints, livros, formatação dos autores) e de
que nenhum dos dois números isolados (25 %, 54,2 %, 56,7 %, 39,2 %) é
"a" taxa do CiteCheck.

## Veredito

**A v1 estava parcialmente sobreajustada e, ao mesmo tempo, corrige um
buraco real.** Sobreajustada: os 54,2 % não generalizam — em dados novos
confirma 39,2 % das reais, menos que a v0 na mesma amostra, por causa da
regra de autor sem tolerância a formatação imperfeita. Correção real:
nas 240 inventadas das duas amostras, a v1 **nunca** deu VERIFIED limpo
a uma invenção, enquanto a v0 o fez 2 vezes nesta amostra (livros sem
autor no registo). E a v1 introduziu uma fraqueza nova e medida: a regra
da edição de livros deixa 5/30 livros de ano errado com VERIFIED_NOTE.

**Números que podem ser citados externamente (NLnet), com honestidade:**

- "Em 480 referências testadas (duas amostras independentes de 240), a
  versão atual (v1) **nunca validou uma citação inventada com o veredito
  limpo** (0/240 inventadas)."
- "A confirmação de referências reais varia com o tipo de referência:
  ~87 % em artigos de revista bem formatados (DOAJ, 26/30), ~80 % em
  preprints arXiv (16/20), ~25 % em livros (5/20) — e degrada-se muito
  com citações de autor mal formatado."
- "Uma fraqueza conhecida e quantificada: livros citados com o ano errado
  recebem 'verificado com nota' em ~17 % dos casos (5/30), porque a
  ferramenta os confunde com outra edição."
- **Não citar** os 54,2 % como taxa geral da v1. Se for preciso um número
  único de confirmação de reais, o defensável é o intervalo observado nas
  duas amostras (**39–54 %** para a v1; **25–57 %** para a v0), sempre com
  a ressalva da composição da amostra.

## Limitações desta amostra

- **Formatação automática das reais**, como no teste anterior — aqui com
  um efeito maior: os nomes abreviados do PubMed produziram apelidos de
  uma letra, que penalizam desproporcionadamente a v1. Uma amostra tirada
  de bibliografias reais publicadas (nomes completos) daria taxas
  diferentes, provavelmente melhores para a v1 nos artigos.
- **Atas de conferência e capítulos: outra vez ausentes** (OpenAlex e
  Semantic Scholar com HTTP 429 persistente). Continua a ser o tipo de
  referência menos testado do projeto.
- **Os livros reais vieram muito concentrados em história da ciência**
  (resultados do Open Library por relevância), incluindo títulos
  genéricos ("A History of Science", "Microbial Ecology") com muitas
  edições — o que torna o subtipo D particularmente difícil e talvez
  mais duro do que livros típicos.
- As inventadas B, C e D derivam de obras reais da própria lista, e as A
  foram geradas por modelo combinatório — não são bibliografias falsas
  "naturais" escritas por um modelo de linguagem.
- Amostra de conveniência via APIs, não amostra aleatória de
  bibliografias submetidas a revistas.

## Próximo passo sugerido (não implementado)

Uma **v2** que ataque os três problemas medidos, por esta ordem:
(1) correspondência de autor tolerante — aceitar iniciais e formas
abreviadas do apelido citado, e tratar "autor não extraível da citação"
como caso à parte (nem confirma nem bloqueia sozinho); (2) apertar a
regra da edição de livros: VERIFIED_NOTE só para diferenças de ano
pequenas ou quando o registo encontrado é comprovadamente outra edição
da mesma obra (mesmo editor/ISBN), e ano deslocado ≥ 3 anos em livro
passa a MISMATCH com nota explicativa; (3) fechar o buraco da v0 (autor
em falta no registo conta como compatível) mantendo-o fechado. Depois,
terceiro teste — idealmente com reais extraídas de bibliografias
publicadas, com nomes completos, e finalmente com atas de conferência.

## Ficheiros

- `refs_confirm.txt` — as 240 referências novas, pela ordem testada.
- `labels.json` — rótulo de cada linha (real/invented, subtipo e fonte).
- `results_confirm_v0.jsonl` — saída completa da v0, 240 linhas
  (3 ERROR iniciais resolvidos na repetição única; 0 persistentes).
- `results_confirm_v1.jsonl` — saída completa da v1, 240 linhas
  (3 ERROR iniciais resolvidos na repetição única; 0 persistentes).
- Custo: zero (só APIs públicas gratuitas, sem chave). Nada foi
  publicado nem submetido. Nenhum ficheiro fora desta pasta foi alterado.
