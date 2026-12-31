# CiteCheck — v2 nas duas amostras (480 referências): comparação v0 vs. v1 vs. v2 (31 dez 2026)

Relatório honesto, sem inflacionar. A v2 correu sobre **as mesmas 480
referências** dos dois testes anteriores (amostra 1, `refs_large.txt`;
amostra 2, `refs_confirm.txt`, sem alterar a ordem). A v0 e a v1
**não foram alteradas**. Código da v2 em `../citecheck-v2/citecheck_v2.py`;
resultados em `results_v2.jsonl` (amostra 1) e
`../citecheck-confirmation-test/results_confirm_v2.jsonl` (amostra 2).

## O que mudou da v1 para a v2 (só isto)

1. **Autor tolerante a abreviaturas, em dois níveis:**
   - **Forte** — apelido normalizado igual, ou um apelido é prefixo do
     outro com ≥ 3 letras.
   - **Fraca** — o autor citado é uma forma curta (1–2 letras, ou 3
     maiúsculas = iniciais) e as letras coincidem com as do candidato,
     no padrão **direto** (forma curta ~ apelido, inicial ~ nome) ou no
     padrão **trocado** (o artefacto real encontrado nos dados do
     PubMed: a forma curta traz as iniciais do nome e a "inicial"
     traz a inicial do apelido — ex.: citado "M, T.", registo
     "Tufail, M."). Fraca **nunca** dá VERIFIED limpo: no máximo
     VERIFIED_NOTE, com `author_match="weak"` no resultado. Um apelido
     citado com ≥ 3 letras que não corresponda **não** passa pela via
     fraca (o subtipo B continua bloqueado).
   - Extração do autor melhorada para "Apelido AB" / "Apelido, A. B.".
2. **Regra de edição de livros apertada:** o VERIFIED_NOTE por "outra
   edição" só se aplica quando o ano citado coincide com o ano de
   algum candidato com o mesmo título (≥ 0,95) e autor forte — ou
   seja, quando a edição citada foi efetivamente encontrada entre os
   candidatos. Ano citado sem edição correspondente encontrada →
   MISMATCH, como num artigo.
3. Todo o resto igual à v1 (top-10 Crossref, OpenAlex equivalente,
   janela ±1–2 anos, limiares, formato de saída).

## Teste de sanidade (8 referências originais) — aprovado

- **Turing (1950) e LeCun et al. (2015): VERIFIED.**
- **Nenhuma das 4 inventadas em VERIFIED nem em VERIFIED_NOTE:**
  Smith → NOT_FOUND; Garcia, Nakamura e Petrov → MISMATCH.
- Vaswani continua MISMATCH e Goodfellow NOT_FOUND, como na v0/v1.

## Resultados

### Amostra 1 (240: 120 reais + 120 inventadas)

| Grupo | Versão | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR |
|---|---|---|---|---|---|---|
| Reais | v0 | 30 | — | 74 | 16 | 0 |
| Reais | v1 | 26 | 39 | 45 | 10 | 0 |
| Reais | v2 | 27 | 37 | 46 | 10 | 0 |
| Inventadas | v0 | 0 | — | 86 | 34 | 0 |
| Inventadas | v1 | 0 | 0 | 93 | 27 | 0 |
| Inventadas | v2 | 0 | 0 | 93 | 27 | 0 |

Reais confirmadas (VERIFIED + VERIFIED_NOTE): v0 25,0 % → v1 54,2 %
→ **v2 53,3 %** (64/120) — praticamente igual à v1 nesta amostra
(−1). Inventadas: idêntico à v1, subtipo a subtipo (A/B/C: 0 VERIFIED
e 0 VERIFIED_NOTE em 120).

### Amostra 2 (240: 120 reais + 120 inventadas)

| Grupo | Versão | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR |
|---|---|---|---|---|---|---|
| Reais | v0 | 68 | — | 43 | 9 | 0 |
| Reais | v1 | 37 | 10 | 67 | 6 | 0 |
| Reais | v2 | 37 | 53 | 24 | 6 | 0 |
| Inventadas | v0 | **2** | — | 95 | 23 | 0 |
| Inventadas | v1 | 0 | **5** | 100 | 15 | 0 |
| Inventadas | v2 | 0 | 0 | 108 | 12 | 0 |

Reais confirmadas: v0 56,7 % → v1 39,2 % → **v2 75,0 %** (90/120).

Inventadas por subtipo na amostra 2 (v1 → v2):

| Subtipo | v1: VER / NOTE / MISM / NF | v2: VER / NOTE / MISM / NF |
|---|---|---|
| A — totalmente inventadas (30) | 0 / 0 / 24 / 6 | 0 / 0 / 25 / 5 |
| B — autor trocado (30) | 0 / 0 / 28 / 2 | 0 / 0 / 28 / 2 |
| C — ano errado, artigo (30) | 0 / 0 / 29 / 1 | 0 / 0 / 29 / 1 |
| D — ano errado, livro (30) | 0 / **5** / 19 / 6 | 0 / **0** / 26 / 4 |

### Combinado (480: 240 reais + 240 inventadas)

| Grupo | Versão | VERIFIED | VERIFIED_NOTE | MISMATCH | NOT_FOUND | ERROR |
|---|---|---|---|---|---|---|
| Reais | v0 | 98 | — | 117 | 25 | 0 |
| Reais | v1 | 63 | 49 | 112 | 16 | 0 |
| Reais | v2 | 64 | 90 | 70 | 16 | 0 |
| Inventadas | v0 | **2** | — | 181 | 57 | 0 |
| Inventadas | v1 | 0 | 5 | 193 | 42 | 0 |
| Inventadas | v2 | 0 | 0 | 201 | 39 | 0 |

- **Reais confirmadas: v0 40,8 % → v1 46,7 % → v2 64,2 %**
  (154/240).
- **VERIFIED limpo, sozinho: v0 98, v1 63, v2 64.** O ganho da v2
  está quase todo no escalão com nota (49 → 90), não no carimbo
  limpo — como o da v1. A v2 confirma muito mais, mas continua a ser
  uma ferramenta de triagem com um escalão intermédio honesto, não
  um carimbo.
- **Segurança global (inventadas com VERIFIED limpo, nas 480):**
  v0 **2** → v1 **0** → v2 **0**. E a v2 é a primeira versão com
  **0 inventadas também em VERIFIED_NOTE** (v1: 5, todas do subtipo
  D): nas 480, nenhuma invenção recebeu qualquer forma de
  confirmação da v2 (240/240 sinalizadas como MISMATCH/NOT_FOUND).

## As duas correções funcionaram?

### 1. PubMed (amostra 2): sim — recuperação quase total, toda com nota

- Reais do PubMed confirmadas: **v1 0/50 → v2 44/50 (88 %)**.
- **Todas as 44 como VERIFIED_NOTE** com `author_match="weak"`
  (43 pelo padrão trocado, 1 pelo direto) — nenhuma com carimbo
  limpo, como foi desenhado: a ferramenta diz "existe, com título e
  ano exatos, e o autor bate certo na forma abreviada/trocada", o
  que é verdade e é o máximo que estes dados permitem dizer.
- Restam 6 por confirmar (5 MISMATCH + 1 NOT_FOUND).
- A via fraca **não** abriu porta às inventadas: 10 inventadas da
  amostra 2 (todas do subtipo C, derivadas de reais do PubMed)
  tiveram correspondência fraca de autor, mas o ano deslocado 6–9
  anos manteve-as em MISMATCH. Nenhuma inventada, em nenhuma
  amostra, obteve VERIFIED ou VERIFIED_NOTE por via fraca.

### 2. Subtipo D (livros com ano errado): sim — escape fechado

- **VERIFIED_NOTE residuais no subtipo D: 5 → 0.** As 5 que escapavam
  parcialmente na v1 ("Anolis Lizards of the Caribbean" 2004,
  "Philosophy of Mind" 2003, "A Little History of Science" 2005,
  "The History of Science Fiction" 1996, "Shallow Subterranean
  Habitats" 2007) caem agora em MISMATCH: o ano inventado não
  corresponde a nenhuma edição encontrada entre os candidatos.
- Custo da regra apertada (ver Regressões): 4 livros reais perderam
  o VERIFIED_NOTE porque a sua edição verdadeira também não estava
  entre os 10 candidatos devolvidos.

## Regressões face à v1 (e melhorias fora do alvo)

**Regressões — 4 reais, todas livros, todas VERIFIED_NOTE → MISMATCH,**
pela regra de edição apertada (a edição citada não aparece nos 10
candidatos, logo não há "edição encontrada" que sustente a nota):

- Amostra 1: Azzarello (2012), "Queer Environmentality"; Whittaker
  (1998), "Island Biogeography"; Bateson (1972), "Steps to an
  Ecology of Mind".
- Amostra 2: Bynum (2012), "A Little History of Science" — a mesma
  obra cuja citação inventada de 2005 a v1 deixava passar com nota:
  a regra nova fecha os dois lados, o falso e, neste caso, o
  verdadeiro cuja edição não foi encontrada.

Livros reais confirmados (Open Library): amostra 1: 8 → 5;
amostra 2: 5 → 4. É o preço conhecido do aperto, e fica registado.

**Melhorias fora do alvo (amostra 1):** +1 VERIFIED limpo — Škare
(2014), antes bloqueado pelo autor com "Š", passa com a
correspondência forte por prefixo/normalização; e +1 VERIFIED_NOTE
fraco numa real do DOAJ em formato trocado ("TY, W., CH, C., &
CN, L. (2018)"). DOAJ na amostra 1: 10 → 12 confirmadas. Na amostra
2, DOAJ e arXiv ficam iguais à v1 (26/30 e 16/20).

**Sem regressões nas inventadas:** nenhuma inventada piorou
(saltou para um veredito mais brando) em nenhuma das amostras.

## Execução e erros de rede

- Amostra 1: corrida limpa, 0 ERROR.
- Amostra 2: a meio da corrida o Crossref entrou num período de
  respostas muito lentas (timeouts) que produziu **33 ERROR iniciais**
  em bloco; a corrida foi pausada e retomada após arrefecimento, e a
  **repetição única** dessas 33 referências resolveu-as todas.
  **ERROR persistentes: 0 nas duas amostras.**

## Limitação central (ler antes de citar qualquer número)

**A v2 foi desenhada a olhar para as DUAS amostras** — a regra do
autor fraco (incluindo o padrão trocado) nasceu do artefacto do
PubMed observado na amostra 2, e a regra de edição apertada nasceu
do subtipo D da mesma amostra. Por isso, **estes 480 já não são um
teste cego para a v2**: os números acima são **desempenho nas
amostras de desenvolvimento**, não uma estimativa independente da
taxa real. Somam-se as limitações já registadas nos relatórios
anteriores (amostras de conveniência formatadas automaticamente;
atas de conferência e capítulos ausentes; composição muito
diferente entre amostras — a amostra 2 tem 50/120 reais do PubMed,
o que inflaciona o salto da v2 aí: sem PubMed, a v2 confirma 46/70
reais da amostra 2, contra 47/70 da v1).

**Uma terceira amostra nova, que a v2 nunca viu, é necessária para
confirmação final antes de citar números à NLnet.** O que já se pode
dizer com honestidade, porque são factos das amostras e não taxas
generalizadas: nas 480 referências de desenvolvimento, a v2 nunca
validou uma invenção (0 VERIFIED e 0 VERIFIED_NOTE em 240
inventadas), e a correção do formato PubMed recuperou 44/50 reais
que a v1 deitava fora.

## Conclusão

A v2 é, nas amostras de desenvolvimento, estritamente melhor que a
v1 no eixo da segurança (fecha o escape parcial do subtipo D sem
abrir nenhum novo: 0 confirmações a inventadas em 480) e muito
melhor no eixo da cobertura onde a v1 falhava (PubMed 0 → 44/50;
combinado 46,7 % → 64,2 % de reais confirmadas), ao custo de 4
livros reais cuja edição não foi encontrada entre os candidatos.
Continua a ser triagem: o VERIFIED limpo combinado (64/240, 26,7 %)
mal mexe, e o grosso do ganho vive no escalão VERIFIED_NOTE — que é
onde um utilizador humano deve olhar segunda vez.

**Próximo passo sugerido (só sugerido):** construir a terceira
amostra, nova e cega para a v2 (idealmente com atas de conferência
e capítulos, os eternos ausentes, e com bibliografias reais copiadas
de artigos publicados em vez de formatação automática), correr
**só** a v2 sobre ela e fixar aí os números citáveis para a NLnet.
Secundário: investigar se alargar os candidatos de livros para lá
dos 10 primeiros recupera os 4 livros reais perdidos sem reabrir o
subtipo D.

## Ficheiros

- `../citecheck-v2/citecheck_v2.py` — código da v2.
- `../citecheck-v2/sanity_v2.jsonl` — teste de sanidade (8 originais).
- `results_v2.jsonl` — saída da v2 na amostra 1 (240 linhas).
- `../citecheck-confirmation-test/results_confirm_v2.jsonl` — saída
  da v2 na amostra 2 (240 linhas).
- Custo: zero (só APIs públicas gratuitas, sem chave). Nada foi
  publicado nem submetido. A v0 e a v1 ficaram intactas.
