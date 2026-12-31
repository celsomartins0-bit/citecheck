#!/usr/bin/env python3
"""CiteCheck v1 — verifica se citações académicas existem mesmo.

Evolução da v0 (que fica intacta em ../citecheck-v0/citecheck.py), com
apenas três mudanças:

  a) Em vez de julgar um único melhor candidato, avalia os primeiros 10
     resultados do Crossref e escolhe o candidato que melhor combina
     título + autor + ano com a referência. Para validar, o autor do
     candidato TEM de corresponder ao autor citado na referência —
     nunca se valida com base num candidato de outro autor.
  b) Novo veredito VERIFIED_NOTE ("verificado com nota"), distinto de
     VERIFIED limpo, para:
       - semelhança de título >= 0,90, autor certo, e diferença de ano
         de 1 ou 2 anos (preprint vs. versão publicada, "online first"
         vs. edição); ou
       - candidato do tipo livro/monografia com título praticamente
         exato (>= 0,95) e autor certo, mas ano de edição diferente.
  c) Lógica equivalente no fallback OpenAlex (avalia os primeiros
     resultados, com os mesmos critérios).

Vereditos:
  VERIFIED       — existe um registo com título muito parecido, mesmo
                   ano e mesmo autor
  VERIFIED_NOTE  — existe e o autor bate certo, mas o ano difere 1–2
                   anos ou é outra edição do mesmo livro (ver "note")
  MISMATCH       — existe algo parecido, mas ano/autor/título diferem
  NOT_FOUND      — nenhum registo parecido: provável citação inventada

Uso: python3 citecheck_v1.py referencias.txt
"""
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

CROSSREF = "https://api.crossref.org/works"
UA = {"User-Agent": "CiteCheck/0.2 (mailto:celsomartins0@gmail.com)"}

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
    """Extrai (titulo, ano, primeiro_autor) de uma linha de referência."""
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
    m = re.match(r"\s*([A-ZÀ-Þ][\wÀ-ÿ'’-]+)", head)
    if m:
        author = m.group(1)
    return title, year, author


def author_matches(ref_author, cand_family):
    """O autor do candidato corresponde ao autor citado na referência?

    Na v1 a correspondência de autor é obrigatória para validar: se a
    referência não tem autor extraível, ou o candidato não tem autor,
    NÃO há correspondência (nunca se valida sem autor confirmado).
    """
    if not ref_author or not cand_family:
        return False
    na, nf = norm(ref_author), norm(cand_family)
    if not na or not nf:
        return False
    return na == nf or na in nf


def judge_candidate(sim, ref_year, cand_year, author_ok, cand_type):
    """Classifica um candidato: 'VERIFIED', 'VERIFIED_NOTE' ou None.

    Devolve também o motivo quando o veredito é VERIFIED_NOTE.
    """
    if not author_ok:
        return None, None
    if sim >= 0.85:
        year_ok = (ref_year is None or cand_year is None
                   or ref_year == cand_year)
        if year_ok:
            return "VERIFIED", None
    if ref_year is not None and cand_year is not None:
        diff = abs(ref_year - cand_year)
        if sim >= 0.90 and 1 <= diff <= 2:
            return "VERIFIED_NOTE", "year_diff_1_2"
        if (cand_type in BOOK_TYPES and sim >= 0.95 and diff != 0):
            return "VERIFIED_NOTE", "book_edition_year"
    return None, None


def candidate_score(sim, ref_year, cand_year, author_ok):
    """Pontuação para ordenar candidatos: título + autor + ano."""
    score = sim
    if author_ok:
        score += 0.10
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
    title, year, author = parse_ref(line)
    query = " ".join(x for x in [title, author or "", str(year or "")] if x)
    items = crossref_search(query)

    # Avaliar TODOS os candidatos devolvidos (até 10): guardar, para cada
    # um, semelhança, autor, ano, tipo e o veredito que ele justificaria.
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
        a_ok = author_matches(author, ifamily)
        verdict, note = judge_candidate(s, year, iy, a_ok, it.get("type"))
        cands.append({
            "item": it, "sim": s, "year": iy, "family": ifamily,
            "author_ok": a_ok, "type": it.get("type"),
            "verdict": verdict, "note": note,
            "score": candidate_score(s, year, iy, a_ok),
        })

    def result_from(c, verdict, note=None):
        it = c["item"]
        out = {"ref": line, "verdict": verdict,
               "similarity": round(c["sim"], 2),
               "title_extracted": title, "year": year,
               "matched_title": (it.get("title") or [""])[0],
               "matched_year": c["year"], "matched_author": c["family"],
               "matched_type": c["type"], "doi": it.get("DOI")}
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
        # Segunda fonte: OpenAlex, com a mesma lógica de avaliação de
        # todos os resultados e os mesmos critérios de veredito.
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
            if oauthors:
                ofamily = (oauthors[0].get("author") or {}).get(
                    "display_name", "").split()[-1]
            a_ok = author_matches(author, ofamily)
            verdict, note = judge_candidate(s, year, oyear, a_ok,
                                            w.get("type"))
            ocands.append({
                "work": w, "sim": s, "year": oyear, "family": ofamily,
                "author_ok": a_ok, "type": w.get("type"),
                "verdict": verdict, "note": note,
                "score": candidate_score(s, year, oyear, a_ok),
            })

        def oresult_from(c, verdict, note=None):
            w = c["work"]
            out = {"ref": line, "verdict": verdict,
                   "similarity": round(c["sim"], 2),
                   "source": "openalex", "title_extracted": title,
                   "year": year, "matched_title": w.get("title"),
                   "matched_year": c["year"],
                   "matched_author": c["family"],
                   "matched_type": c["type"], "doi": w.get("doi")}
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
