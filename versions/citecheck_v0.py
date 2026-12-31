#!/usr/bin/env python3
"""CiteCheck v0 — verifica se citações académicas existem mesmo.

Para cada referência (uma por linha, formato livre), extrai título, ano e
primeiro autor, pergunta à base pública Crossref (grátis, sem chave) e
devolve um veredito:

  VERIFIED   — existe um registo com título muito parecido e ano igual
  MISMATCH   — existe algo parecido, mas ano/autor/título diferem
  NOT_FOUND  — nenhum registo parecido: provável citação inventada

Uso: python3 citecheck.py referencias.txt
"""
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

CROSSREF = "https://api.crossref.org/works"
UA = {"User-Agent": "CiteCheck/0.1 (mailto:celsomartins0@gmail.com)"}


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


def crossref_search(query, rows=5):
    url = CROSSREF + "?" + urllib.parse.urlencode(
        {"query.bibliographic": query, "rows": rows, "select": "title,author,issued,DOI"}
    )
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["message"]["items"]


def title_sim(a, b):
    return SequenceMatcher(None, norm(a), norm(b)).ratio()


def openalex_search(title):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": title, "per-page": 5, "mailto": "celsomartins0@gmail.com",
         "select": "title,publication_year,authorships,doi"}
    )
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["results"]


def check_ref(line):
    title, year, author = parse_ref(line)
    query = " ".join(x for x in [title, author or "", str(year or "")] if x)
    items = crossref_search(query)
    best, best_sim, best_score = None, 0.0, -1.0
    for it in items:
        t = (it.get("title") or [""])[0]
        s = title_sim(title, t)
        try:
            iy = it["issued"]["date-parts"][0][0]
        except Exception:
            iy = None
        score = s + (0.05 if year is not None and iy == year else 0.0)
        if score > best_score:
            best, best_sim, best_score = it, s, score
    if best is None or best_sim < 0.55:
        # Segunda fonte: OpenAlex (cobre melhor livros e conferências).
        try:
            oa = openalex_search(title)
        except Exception:
            oa = []
        obest, osim = None, 0.0
        for w in oa:
            s = title_sim(title, w.get("title") or "")
            if s > osim:
                obest, osim = w, s
        if obest is not None and osim >= 0.55:
            oyear = obest.get("publication_year")
            oauthors = obest.get("authorships") or []
            ofamily = None
            if oauthors:
                ofamily = (oauthors[0].get("author") or {}).get("display_name", "").split()[-1]
            year_ok = (year is None or oyear is None or year == oyear)
            author_ok = (author is None or ofamily is None
                         or norm(author) == norm(ofamily) or norm(author) in norm(ofamily))
            verdict = "VERIFIED" if (osim >= 0.85 and year_ok and author_ok) else "MISMATCH"
            return {"ref": line, "verdict": verdict, "similarity": round(osim, 2),
                    "source": "openalex", "title_extracted": title, "year": year,
                    "matched_title": obest.get("title"), "matched_year": oyear,
                    "matched_author": ofamily, "doi": obest.get("doi")}
        return {"ref": line, "verdict": "NOT_FOUND", "similarity": round(best_sim, 2),
                "title_extracted": title, "year": year}
    byear = None
    try:
        byear = best["issued"]["date-parts"][0][0]
    except Exception:
        pass
    bauthors = best.get("author") or []
    bfamily = bauthors[0].get("family") if bauthors else None
    year_ok = (year is None or byear is None or year == byear)
    author_ok = (author is None or bfamily is None
                 or norm(author) == norm(bfamily) or norm(author) in norm(bfamily))
    verdict = "VERIFIED" if (best_sim >= 0.85 and year_ok and author_ok) else "MISMATCH"
    return {"ref": line, "verdict": verdict, "similarity": round(best_sim, 2),
            "title_extracted": title, "year": year,
            "matched_title": (best.get("title") or [""])[0],
            "matched_year": byear, "matched_author": bfamily,
            "doi": best.get("DOI")}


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
    print(f"# {n} referências: {ok} verificadas, "
          f"{sum(1 for r in results if r['verdict']=='MISMATCH')} com diferenças, "
          f"{sum(1 for r in results if r['verdict']=='NOT_FOUND')} não encontradas",
          file=sys.stderr)


if __name__ == "__main__":
    main()
