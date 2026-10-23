#!/usr/bin/env python3
"""Check every DOI in references.bib against Crossref and write bib_verification.md.

Usage: python3 paper/verify_bib.py      (needs network access to api.crossref.org)
For each entry with a DOI the script compares title, first author's family name, year, volume and
first page with the Crossref record. Entries without a DOI (books, pre-DOI journals, web pages)
are listed separately; they are standard citations that were not checked automatically.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIB = (HERE / "references.bib").read_text()

LATEX = [(r'\"o', "ö"), (r'\"u', "ü"), (r'\"a', "ä"), (r'\"O', "Ö"), (r'\"U', "Ü"), (r'\"A', "Ä"), (r"\ss{}", "ß"), (r"\ss", "ß"),
         (r"\`e", "è"), ("$\\mu$", "μ"), ("$^3$", "3")]


def detex(s):
    for a, b in LATEX:
        s = s.replace("{" + a + "}", b).replace(a, b)
    return re.sub(r"[{}\\]", "", s)


def norm(s):
    s = unicodedata.normalize("NFKD", detex(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).split()


def parse(bib):
    entries = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", bib, re.S):
        typ, key, body = m.groups()
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*\n", body + "\n", re.S):
            fields[fm.group(1).lower()] = " ".join(fm.group(2).split())
        entries.append((typ, key, fields))
    return entries


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.request.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "GEN-bib-check/1.0 (mailto:noreply@example.org)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["message"]
        except Exception as e:  # network hiccup or 404
            err = e
            time.sleep(1.5)
    raise err


def year_of(msg):
    for k in ("published-print", "issued", "published-online", "created"):
        if k in msg and msg[k].get("date-parts") and msg[k]["date-parts"][0][0]:
            return msg[k]["date-parts"][0][0]
    return None


rows, nodoi, problems = [], [], 0
for typ, key, f in parse(BIB):
    doi = f.get("doi")
    if not doi:
        nodoi.append((key, typ, detex(f.get("title", ""))))
        continue
    try:
        m = crossref(doi)
    except Exception as e:
        rows.append((key, doi, "NOT FOUND", str(e)))
        problems += 1
        continue
    issues = []
    ct = re.sub(r"<[^>]+>", " ", (m.get("title") or [""])[0])          # Crossref titles may carry MathML
    bt, ctn = norm(f.get("title", "")), norm(ct)
    sim = SequenceMatcher(None, " ".join(bt), " ".join(ctn)).ratio()
    subtitle = len(ctn) >= 3 and bt[:len(ctn)] == ctn                  # bib title = Crossref title + subtitle
    if sim < 0.85 and not subtitle:
        issues.append(f"title {sim:.2f}: Crossref '{ct}'")
    fam = ((m.get("author") or [{}])[0].get("family") or (m.get("editor") or [{}])[0].get("family") or "")
    bib_first = detex(f.get("author", "")).split(" and ")[0]
    bib_fam = bib_first.split(",")[0].strip() if "," in bib_first else bib_first.split()[-1] if bib_first else ""
    if fam and bib_fam and norm(fam) != norm(bib_fam) and not set(norm(fam)) & set(norm(bib_fam)):
        issues.append(f"first author: Crossref '{fam}' vs bib '{bib_fam}'")
    y = year_of(m)
    if y and str(y) != f.get("year"):
        issues.append(f"year: Crossref {y} vs bib {f.get('year')}")
    if m.get("volume") and f.get("volume") and m["volume"] != f["volume"]:
        issues.append(f"volume: Crossref {m['volume']} vs bib {f['volume']}")
    cp = (m.get("page") or m.get("article-number") or "")
    if cp and f.get("pages"):
        if cp.split("-")[0].strip() != f["pages"].split("-")[0].strip():
            issues.append(f"first page: Crossref {cp} vs bib {f['pages']}")
    status = "OK" if not issues else "CHECK"
    problems += bool(issues)
    rows.append((key, doi, status, "; ".join(issues) if issues else f"{(m.get('container-title') or [''])[0]} {m.get('volume', '')}, {cp} ({y})"))
    time.sleep(0.15)

out = ["# Bibliography check against Crossref", "",
       f"Checked {len(rows)} entries with a DOI; {len(rows) - problems} match on title, first author, year, volume and first page; "
       f"{problems} need attention. {len(nodoi)} entries have no DOI and were not checked automatically.", "",
       "| key | DOI | result | details |", "|---|---|---|---|"]
out += [f"| {k} | {d} | {s} | {x.replace('|', '/')} |" for k, d, s, x in rows]
out += ["", "## Entries without a DOI", "", "| key | type | title |", "|---|---|---|"]
out += [f"| {k} | {t} | {ti} |" for k, t, ti in nodoi]
(HERE / "bib_verification.md").write_text("\n".join(out) + "\n")
print("\n".join(out[:4]))
for k, d, s, x in rows:
    if s != "OK":
        print(k, d, s, x)
sys.exit(0)
