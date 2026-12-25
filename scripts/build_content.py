"""Builds the publication list and news from publications.bib and news.txt.

Quarto runs this before every render. It needs only the Python standard library.
"""
import html
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_generated"
ME = "imran"  # surname shown in bold
LINKS = [("pdf", "PDF"), ("arxiv", "arXiv"), ("code", "Code"),
         ("slides", "Slides"), ("video", "Video")]
SITE_ONLY = {k for k, _ in LINKS} | {"award"}
ACCENTS = {"'": "\u0301", "`": "\u0300", '"': "\u0308", "^": "\u0302",
           "~": "\u0303", "c": "\u0327", "v": "\u030c"}


def parse_bib(text):
    entries, i = [], 0
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("%"))
    while (m := re.compile(r"@(\w+)\s*\{").search(text, i)):
        depth, j = 1, m.end()
        while depth and j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        if depth:
            sys.exit(f"publications.bib: unclosed brace in: {text[m.start():m.start()+50]!r}")
        i = j
        if m[1].lower() in ("comment", "string", "preamble"):
            continue
        key, _, body = text[m.end():j - 1].partition(",")
        entries.append({"type": m[1].lower(), "key": key.strip(), "fields": parse_fields(body)})
    return entries


def parse_fields(body):
    fields, i = {}, 0
    while (m := re.compile(r"([\w-]+)\s*=\s*").search(body, i)):
        i = m.end()
        start = i
        if body[i:i + 1] == "{":
            depth, i = 1, i + 1
            while depth and i < len(body):
                depth += {"{": 1, "}": -1}.get(body[i], 0)
                i += 1
            value = body[start + 1:i - 1]
        elif body[i:i + 1] == '"':
            i = body.index('"', i + 1) + 1
            value = body[start + 1:i - 1]
        else:
            i = (body + ",").index(",", i)
            value = body[start:i]
        fields[m[1].lower()] = " ".join(value.split())
    return fields


def plain(s):
    s = re.sub(r"\\(['`\"^~cv])\s*\{?(\w)\}?",
               lambda m: unicodedata.normalize("NFC", m[2] + ACCENTS[m[1]]), s)
    s = re.sub(r"\\([&%$#_])", r"\1", s).replace("---", "\u2014").replace("--", "\u2013")
    return html.escape(re.sub(r"[{}]", "", s), quote=False)


def authors(s):
    out = []
    for a in re.split(r"\s+and\s+", s):
        last, _, first = a.partition(",")
        if not first:
            first, _, last = a.rpartition(" ")
        name = plain(f"{first.strip()} {last.strip()}".strip())
        out.append(f"<strong>{name}</strong>" if plain(last).strip().lower() == ME else name)
    return ", ".join(out)


def venue(f):
    v = f"<em>{plain(f.get('journal') or f.get('booktitle') or f.get('publisher', ''))}</em>"
    if f.get("volume"):
        v += f", {plain(f['volume'])}" + (f"({plain(f['number'])})" if f.get("number") else "")
    if f.get("pages"):
        v += f", pp. {plain(f['pages'])}"
    return v


def clean_bibtex(e):
    rows = [(k, v) for k, v in e["fields"].items() if k not in SITE_ONLY]
    w = max(len(k) for k, _ in rows)
    return f"@{e['type']}{{{e['key']},\n" + ",\n".join(
        f"  {k:<{w}} = {{{v}}}" for k, v in rows) + "\n}"


def render_pub(e):
    f = e["fields"]
    url = "https://doi.org/" + f["doi"] if f.get("doi") else f.get("url", "")
    title = plain(f["title"])
    if url:
        title = f'<a href="{html.escape(url)}">{title}</a>'
    links = [f'<a href="{html.escape(f[k])}">{label}</a>' for k, label in LINKS if f.get(k)]
    if f.get("doi"):
        links.insert(0, f'<a href="{html.escape(url)}">DOI</a>')
    award = f'<p class="pub-award">{plain(f["award"])}</p>\n' if f.get("award") else ""
    return (f'::: {{.pub #{e["key"]}}}\n```{{=html}}\n<p class="pub-title">{title}</p>\n'
            f'<p class="pub-authors">{authors(f["author"])}</p>\n'
            f'<p class="pub-venue">{venue(f)}</p>\n{award}'
            f'<div class="pub-links">{"".join(links)}<details><summary>BibTeX</summary>\n```\n\n'
            f'```bibtex\n{clean_bibtex(e)}\n```\n\n```{{=html}}\n</details></div>\n```\n:::\n')


def build_publications():
    entries = parse_bib((ROOT / "publications.bib").read_text(encoding="utf-8"))
    for e in entries:
        missing = [k for k in ("title", "author", "year") if not e["fields"].get(k)]
        if missing:
            sys.exit(f"publications.bib: {e['key']} is missing {', '.join(missing)}")
    parts = []
    for year in sorted({e["fields"]["year"] for e in entries}, reverse=True):
        parts.append(f"## {year}\n")
        parts += [render_pub(e) for e in entries if e["fields"]["year"] == year]
    return "\n".join(parts)


def build_news():
    items = []
    for n, line in enumerate((ROOT / "news.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cols = [c.strip() for c in line.split("|", 2)]
        if len(cols) != 3 or not re.fullmatch(r"\d{4}-\d{2}", cols[0]):
            sys.exit(f"news.txt line {n}: expected 'YYYY-MM | label | text'")
        items.append(cols)
    items.sort(key=lambda c: c[0], reverse=True)
    rows = [f"::: {{.news-item}}\n[{label}]{{.news-date}}\n\n{text}\n:::\n" for _, label, text in items]
    return "\n".join(rows), "\n".join(rows[:4])


def write(name, text):
    path = OUT / name
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


OUT.mkdir(exist_ok=True)
write("publications.md", build_publications())
news, latest = build_news()
write("news.md", news)
write("news-latest.md", latest)
