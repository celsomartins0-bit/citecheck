#!/usr/bin/env python3
"""CiteCheck v2 — verifica se citações académicas existem mesmo.

Evolução da v1 (que fica intacta em ../citecheck-v1/citecheck_v1.py),
com apenas duas mudanças:

  a) Correspondência de autor em dois níveis:
       - FORTE: apelido normalizado igual, ou um apelido é prefixo do
         outro com pelo menos 3 letras (abreviatura truncada).
       - FRACA: o autor extraído da referência é uma forma curta
         (1–2 letras, ou uma sequência de 3 maiúsculas — iniciais, o
         artefacto típico dos formatos tipo PubMed, em que apelido e
         iniciais aparecem reduzidos/trocados) e as letras disponíveis
         coincidem com as do candidato, num de dois padrões:
           direto — a primeira letra da forma curta coincide com a do
             apelido do candidato e, havendo inicial do nome próprio
             na referência, esta coincide com a do candidato;
           trocado — a forma curta traz as iniciais do nome e a
             "inicial" traz a inicial do apelido (formato PubMed
             "Apelido IN" convertido ao contrário): a inicial citada
             coincide com a do apelido do candidato e a primeira letra
             da forma curta coincide com a inicial do nome dele.
         Correspondência fraca NUNCA dá VERIFIED limpo — no máximo
         VERIFIED_NOTE, com author_match="weak" no resultado (e
         author_match_pattern="direct"/"swapped").
       Um autor genuinamente diferente (apelido citado com >= 3 letras
       que não corresponde) não passa nem com correspondência fraca.
     A extração do autor foi também melhorada para formatos
     "Apelido AB" / "Apelido, A. B.": as iniciais depois do apelido
     não fazem parte dele.
  b) Regra de edição de livros apertada: o VERIFIED_NOTE por "outra
     edição" só se aplica quando, entre os candidatos avaliados, existe
     registo concreto de outra edição — o ano CITADO coincide com o ano
     de algum candidato com o mesmo título (>= 0,95) e autor forte (ou
     seja, a edição citada foi encontrada), caso em que há pelo menos
     esse ano atestado entre os candidatos. Ano citado que não
     corresponde a nenhuma edição encontrada -> MISMATCH, como num
     artigo.

Todo o resto é igual à v1: primeiros 10 resultados do Crossref,
lógica equivalente no fallback OpenAlex, janela de 1–2 anos para
VERIFIED_NOTE em artigos, mesmos limiares e formato de saída.

Vereditos:
  VERIFIED       — título muito parecido, mesmo ano, autor forte
  VERIFIED_NOTE  — existe e o autor bate certo (forte, com ano a
                   diferir 1–2 anos ou edição de livro atestada; ou
                   fraco, assinalado com author_match="weak")
  MISMATCH       — existe algo parecido, mas ano/autor/título diferem
  NOT_FOUND      — nenhum registo parecido: provável citação inventada

Uso: python3 citecheck_v2.py referencias.txt
"""
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

CROSSREF = "https://api.crossref.org/works"
UA = {"User-Agent": "CiteCheck/0.3 (mailto:celsomartins0@gmail.com)"}

# Tipos Crossref/OpenAlex tratados como livro/monografia para a regra
# da edição (veredito VERIFIED_NOTE).
BOOK_TYPES = {
    "book", "monograph", "edited-book", "reference-book",
    "book-chapter", "book-section", "book-part", "book-set",
    "book-series", "book-track",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).strip()


def parse_ref(line):
    """Extrai (titulo, ano, primeiro_autor, inicial_do_nome) da referência.

    Melhoria face à v1: as iniciais que seguem o apelido ("Apelido AB",
    "Apelido, A. B.") não fazem parte do apelido; a primeira inicial
    encontrada depois do apelido é devolvida à parte, para a
    correspondência fraca de autor.
    """
    year_m = re.search(r"\((19|20)\d{2}\)", line)
    year = None
    title = None
    if year_m:
        year = int(year_m.group(0)[1:-1])
        rest = line[year_m.end():].lstrip(" .")
        # O título é a primeira frase depois do ano (até ao próximo ". ").
        seg = re.split(r"\.\s+", rest, maxsplit=1)[0]
        if len(seg) > 10:
            title = seg.strip()
    if title is None:
        ym = re.search(r"\b(19|20)\d{2}\b", line)
        year = int(ym.group(0)) if ym else year
        q = re.search(r'["“](.+?)["”]', line)
        if q:
            title = q.group(1)
        else:
            parts = [p.strip() for p in re.split(r"\.\s+", line) if len(p.strip()) > 15]
            title = max(parts, key=len) if parts else line.strip()
    head = line[: year_m.start()] if year_m else line
    author = None
    given_initial = None
    m = re.match(r"\s*([^\s,;]+)", head)
    if m:
        author = m.group(1).strip(" .")
        # Inicial do nome próprio: primeiro token de 1–2 letras maiúsculas
        # depois do apelido (ex.: "Vaswani, A." -> "A"; "Smith JR" -> "J";
        # "M, T., CH, J." -> "T"). Tokens mais longos são outro apelido.
        rest_head = head[m.end():]
        for tok in re.split(r"[\s,;&]+", rest_head):
            t = tok.strip(" .")
            if not t:
                continue
            if re.fullmatch(r"[A-ZÀ-Þ]{1,2}", t):
                given_initial = t[0]
            break
    return title, year, author, given_initial


def author_match_level(ref_author, ref_given_initial, cand_family,
                       cand_given):
    """Nível de correspondência de autor: (nível, padrão).

    Nível: 'strong', 'weak' ou None. Padrão (só na fraca): 'direct'
    ou 'swapped'.

    Forte: apelidos normalizados iguais, ou um é prefixo do outro com
    pelo menos 3 letras. Fraca: o autor citado é uma forma curta
    (1–2 letras, ou 3 maiúsculas = iniciais) e as letras coincidem com
    as do candidato no padrão direto ou no padrão trocado (ver o
    cabeçalho do ficheiro). Sem autor de um dos lados, não há
    correspondência (como na v1).
    """
    if not ref_author or not cand_family:
        return None, None
    na, nf = norm(ref_author), norm(cand_family)
    if not na or not nf:
        return None, None
    if na == nf:
        return "strong", None
    shorter, longer = (na, nf) if len(na) <= len(nf) else (nf, na)
    if len(shorter) >= 3 and longer.startswith(shorter):
        return "strong", None
    raw = ref_author.strip(" .")
    short_form = (len(na) <= 2
                  or (len(na) == 3 and raw.isalpha() and raw.isupper()))
    if not short_form:
        return None, None
    ng = norm(cand_given) if cand_given else ""
    gi = norm(ref_given_initial)[0] if ref_given_initial else None
    # Padrão direto: forma curta ~ apelido; inicial ~ nome próprio.
    if na[0] == nf[0] and (gi is None or (ng and ng[0] == gi)):
        return "weak", "direct"
    # Padrão trocado (PubMed): forma curta ~ iniciais do nome;
    # "inicial" citada ~ inicial do apelido.
    if gi is not None and ng and nf[0] == gi and ng[0] == na[0]:
        return "weak", "swapped"
    return None, None


def judge_candidate(sim, ref_year, cand_year, level, cand_type,
                    edition_attested):
    """Classifica um candidato: 'VERIFIED', 'VERIFIED_NOTE' ou None.

    Devolve também o motivo quando o veredito é VERIFIED_NOTE.
    edition_attested: True se o ano citado coincide com o ano de algum
    candidato com título >= 0,95 e autor forte (regra b) da v2).
    """
    if level is None:
        return None, None
    year_ok = (ref_year is None or cand_year is None
               or ref_year == cand_year)
    diff = (abs(ref_year - cand_year)
            if ref_year is not None and cand_year is not None else None)
    if level == "strong":
        if sim >= 0.85 and year_ok:
            return "VERIFIED", None
        if diff is not None:
            if sim >= 0.90 and 1 <= diff <= 2:
                return "VERIFIED_NOTE", "year_diff_1_2"
            if (cand_type in BOOK_TYPES and sim >= 0.95 and diff != 0
                    and edition_attested):
                return "VERIFIED_NOTE", "book_edition_year"
        return None, None
    # level == "weak": nunca VERIFIED limpo; no máximo VERIFIED_NOTE.
    if sim >= 0.85 and year_ok:
        return "VERIFIED_NOTE", "author_weak"
    if diff is not None and sim >= 0.90 and 1 <= diff <= 2:
        return "VERIFIED_NOTE", "author_weak_year_diff"
    return None, None


def candidate_score(sim, ref_year, cand_year, level):
    """Pontuação para ordenar candidatos: título + autor + ano."""
    score = sim
    if level == "strong":
        score += 0.10
    elif level == "weak":
        score += 0.04
    if ref_year is not None and cand_year is not None:
        diff = abs(ref_year - cand_year)
        if diff == 0:
            score += 0.05
        elif diff <= 2:
            score += 0.03
    return score


def crossref_search(query, rows=10):
    url = CROSSREF + "?" + urllib.parse.urlencode(
        {"query.bibliographic": query, "rows": rows,
         "select": "title,author,issued,DOI,type"}
    )
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["message"]["items"]


def title_sim(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def openalex_search(title):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": title, "per-page": 10, "mailto": "celsomartins0@gmail.com",
         "select": "title,publication_year,authorships,doi,type"}
    )
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["results"]


def check_ref(line):
    title, year, author, given_initial = parse_ref(line)
    query = " ".join(x for x in [title, author or "", str(year or "")] if x)
    items = crossref_search(query)

    # Avaliar TODOS os candidatos devolvidos (até 10).
    cands = []
    for it in items:
        t = (it.get("title") or [""])[0]
        s = title_sim(title, t)
        try:
            iy = it["issued"]["date-parts"][0][0]
        except Exception:
            iy = None
        iauthors = it.get("author") or []
        ifamily = iauthors[0].get("family") if iauthors else None
        igiven = iauthors[0].get("given") if iauthors else None
        level, pattern = author_match_level(author, given_initial,
                                            ifamily, igiven)
        cands.append({
            "item": it, "sim": s, "year": iy, "family": ifamily,
            "level": level, "pattern": pattern, "type": it.get("type"),
            "score": candidate_score(s, year, iy, level),
        })
    # Regra (b): anos atestados de edições = anos de candidatos com
    # título >= 0,95 e autor forte. O VERIFIED_NOTE de livro exige que
    # o ano citado seja um desses anos (a edição citada foi encontrada).
    attested_years = {c["year"] for c in cands
                      if c["sim"] >= 0.95 and c["level"] == "strong"
                      and c["year"] is not None}
    edition_attested = year is not None and year in attested_years
    for c in cands:
        c["verdict"], c["note"] = judge_candidate(
            c["sim"], year, c["year"], c["level"], c["type"],
            edition_attested)

    def result_from(c, verdict, note=None):
        it = c["item"]
        out = {"ref": line, "verdict": verdict,
               "similarity": round(c["sim"], 2),
               "title_extracted": title, "year": year,
               "author_match": c["level"],
               "matched_title": (it.get("title") or [""])[0],
               "matched_year": c["year"], "matched_author": c["family"],
               "matched_type": c["type"], "doi": it.get("DOI")}
        if c.get("pattern"):
            out["author_match_pattern"] = c["pattern"]
        if note:
            out["note"] = note
        if c["year"] is not None and year is not None:
            out["year_diff"] = abs(year - c["year"])
        return out

    # 1) Melhor candidato que justifique VERIFIED limpo.
    verified = [c for c in cands if c["verdict"] == "VERIFIED"]
    if verified:
        return result_from(max(verified, key=lambda c: c["score"]), "VERIFIED")
    # 2) Melhor candidato que justifique VERIFIED_NOTE.
    noted = [c for c in cands if c["verdict"] == "VERIFIED_NOTE"]
    if noted:
        best_note = max(noted, key=lambda c: c["score"])
        return result_from(best_note, "VERIFIED_NOTE", best_note["note"])

    max_sim = max((c["sim"] for c in cands), default=0.0)
    if not cands or max_sim < 0.55:
        # Segunda fonte: OpenAlex, com a mesma lógica da v2.
        try:
            oa = openalex_search(title)
        except Exception:
            oa = []
        ocands = []
        for w in oa:
            s = title_sim(title, w.get("title") or "")
            oyear = w.get("publication_year")
            oauthors = w.get("authorships") or []
            ofamily = None
            ogiven = None
            if oauthors:
                disp = (oauthors[0].get("author") or {}).get(
                    "display_name", "")
                parts = disp.split()
                if parts:
                    ofamily = parts[-1]
                    ogiven = parts[0]
            level, pattern = author_match_level(author, given_initial,
                                                ofamily, ogiven)
            ocands.append({
                "work": w, "sim": s, "year": oyear, "family": ofamily,
                "level": level, "pattern": pattern, "type": w.get("type"),
                "score": candidate_score(s, year, oyear, level),
            })
        oattested = {c["year"] for c in ocands
                     if c["sim"] >= 0.95 and c["level"] == "strong"
                     and c["year"] is not None}
        oedition_attested = year is not None and year in oattested
        for c in ocands:
            c["verdict"], c["note"] = judge_candidate(
                c["sim"], year, c["year"], c["level"], c["type"],
                oedition_attested)

        def oresult_from(c, verdict, note=None):
            w = c["work"]
            out = {"ref": line, "verdict": verdict,
                   "similarity": round(c["sim"], 2),
                   "source": "openalex", "title_extracted": title,
                   "year": year, "author_match": c["level"],
                   "matched_title": w.get("title"),
                   "matched_year": c["year"],
                   "matched_author": c["family"],
                   "matched_type": c["type"], "doi": w.get("doi")}
            if c.get("pattern"):
                out["author_match_pattern"] = c["pattern"]
            if note:
                out["note"] = note
            if c["year"] is not None and year is not None:
                out["year_diff"] = abs(year - c["year"])
            return out

        overified = [c for c in ocands if c["verdict"] == "VERIFIED"]
        if overified:
            return oresult_from(max(overified, key=lambda c: c["score"]),
                                "VERIFIED")
        onoted = [c for c in ocands if c["verdict"] == "VERIFIED_NOTE"]
        if onoted:
            best_note = max(onoted, key=lambda c: c["score"])
            return oresult_from(best_note, "VERIFIED_NOTE",
                                best_note["note"])
        if ocands and max(c["sim"] for c in ocands) >= 0.55:
            obest = max(ocands, key=lambda c: c["score"])
            return oresult_from(obest, "MISMATCH")
        return {"ref": line, "verdict": "NOT_FOUND",
                "similarity": round(max_sim, 2),
                "title_extracted": title, "year": year}

    # 3) Há registo parecido, mas nenhum candidato valida: MISMATCH com
    # o candidato de melhor pontuação combinada (título + autor + ano).
    best = max(cands, key=lambda c: c["score"])
    return result_from(best, "MISMATCH")


def main():
    path = sys.argv[1]
    refs = [l.strip() for l in open(path, encoding="utf-8") if l.strip()]
    results = []
    for ref in refs:
        try:
            results.append(check_ref(ref))
        except Exception as e:
            results.append({"ref": ref, "verdict": "ERROR", "error": str(e)})
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    n = len(results)
    ok = sum(1 for r in results if r["verdict"] == "VERIFIED")
    okn = sum(1 for r in results if r["verdict"] == "VERIFIED_NOTE")
    print(f"# {n} referências: {ok} verificadas, {okn} verificadas com nota, "
          f"{sum(1 for r in results if r['verdict']=='MISMATCH')} com diferenças, "
          f"{sum(1 for r in results if r['verdict']=='NOT_FOUND')} não encontradas",
          file=sys.stderr)


if __name__ == "__main__":
    main()
