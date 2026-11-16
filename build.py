#!/usr/bin/env python3
"""Build the Ridenhour Lab website.

Edit the files in data/ (publications, teaching) or src/ (page text), then run:

    python3 build.py

This regenerates the .html pages in this folder. Commit and push to publish.
Only the Python standard library is needed.
"""
import html, json, os, re, sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
NAV = [("index.html", "Home"), ("research.html", "Research"),
       ("publications.html", "Publications"), ("teaching.html", "Teaching")]
CV_PATH = "cv/Ridenhour-CV.pdf"
PHOTO_PATH = "assets/headshot.jpg"
ME = re.compile(r"(B\.\s?J\.\s?Ridenhour|Ridenhour,\s?B\.\s?J\.|Ridenhour, B\.(?!\s?J)|B\. Ridenhour)")


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def pub_html(p):
    authors = ME.sub(r'<span class="me">\1</span>', html.escape(p["authors"], quote=False))
    title = p["title"].rstrip(".?") + ("?" if p["title"].endswith("?") else ".")
    venue = p["venue"]
    details = f" {p['details']}" if p.get("details") else ""
    venue_html = (f'{venue}{details}.' if venue.startswith("In ")
                  else f'<span class="venue">{venue}</span>{details}.')
    link = ""
    if p.get("url"):
        label = "DOI" if "doi.org/" in p["url"] else "arXiv" if "arxiv.org/" in p["url"] else "Link"
        link = f'<a class="doi" href="{html.escape(p["url"])}">{label}</a>'
    badges = "".join(
        f'<span class="altmetric-embed" data-badge-type="4" data-badge-popover="right" '
        f'data-hide-no-mentions="true" data-doi="{html.escape(d)}"></span>'
        for d in (p.get("doi"), p.get("preprint_doi")) if d)
    if p.get("arxiv"):
        badges += (f'<span class="altmetric-embed" data-badge-type="4" data-badge-popover="right" '
                   f'data-hide-no-mentions="true" data-arxiv-id="{html.escape(p["arxiv"])}"></span>')
    code = ""
    if p.get("code"):
        code = (f'<a class="doi code" href="{html.escape(p["code"]["repo"])}" '
                f'title="Machine-checked proofs (Lean 4) on GitHub">Lean proofs</a>')
    tag = {"chapter": '<span class="tag">Chapter</span>',
           "preprint": '<span class="tag">Preprint</span>'}.get(p["type"], "")
    code_attr = ' data-code="1"' if p.get("code") else ""
    return (f'<li class="pub" data-type="{p["type"]}" data-year="{p["year"]}"{code_attr}>'
            f'<div class="title">{title}{tag}</div>'
            f'<div class="meta"><span class="authors">{authors}</span>{"" if p["authors"].endswith(".") else "."} {p["year"]}. '
            f'{venue_html}{link}{code}{badges}</div></li>')


def code_cards(pubs):
    cards = []
    for p in pubs:
        c = p.get("code")
        if not c:
            continue
        repo_name = c["repo"].rstrip("/").split("/")[-1]
        cards.append(
            f'<div class="card code-card"><p class="kicker">Lean 4 · Mathlib</p>'
            f'<h3>{c["name"]}</h3>'
            f'<p>Machine-checked proofs for {c["paper"]}.</p>'
            f'<p class="code-links"><a class="btn" href="{html.escape(c["repo"])}">'
            f'<svg aria-hidden="true" viewBox="0 0 16 16" width="15" height="15"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
            f' {repo_name}</a>'
            f'<a class="archive" href="https://doi.org/{html.escape(c["archive_doi"])}">Archived: doi:{c["archive_doi"]}</a></p></div>')
    return '<div class="grid">\n' + "\n".join(cards) + "\n</div>"


def pub_list(pubs):
    return '<ul class="pubs">\n' + "\n".join(pub_html(p) for p in pubs) + "\n</ul>"


def all_pubs(pubs):
    groups = OrderedDict()
    for p in sorted(pubs, key=lambda p: -p["year"]):
        groups.setdefault(p["year"], []).append(p)
    return "\n".join(f'<section class="year-group"><h2>{y}</h2>\n{pub_list(ps)}\n</section>'
                     for y, ps in groups.items())


def courses_html(t):
    out = []
    for c in t["courses"]:
        former = f'<span class="formerly">formerly {c["formerly"]}</span>' if c.get("formerly") else ""
        terms = []
        for o in c["offerings"]:
            cls = ' class="now"' if o["term"] == t.get("current_term") else ""
            label = o["term"] + (" (current)" if cls else "")
            if o.get("syllabus"):
                if not exists(o["syllabus"]):
                    print(f"  warning: missing syllabus {o['syllabus']}", file=sys.stderr)
                terms.append(f'<li{cls}><a href="{o["syllabus"]}" title="Download syllabus (PDF)">{label}</a></li>')
            else:
                terms.append(f'<li{cls}><span>{label}</span></li>')
        out.append(f'<div class="course"><div class="code">{c["code"]}{former}</div>'
                   f'<div><div class="ctitle">{c["title"]}</div><ul class="terms">{"".join(terms)}</ul></div></div>')
    return "\n".join(out)


def table(rows, cols):
    head = "".join(f"<th>{h}</th>" for h, _ in cols)
    body = "".join("<tr>" + "".join(f"<td>{r.get(k, '')}</td>" for _, k in cols) + "</tr>" for r in rows)
    return f'<div class="table-scroll"><table class="simple"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def main():
    pubs = load("publications.json")
    teaching = load("teaching.json")
    by_url = {p["url"].lower(): p for p in pubs if p.get("url")}
    layout = open(os.path.join(SRC, "_layout.html"), encoding="utf-8").read()
    has_cv, has_photo = exists(CV_PATH), exists(PHOTO_PATH)

    for page, _ in NAV:
        src = open(os.path.join(SRC, page), encoding="utf-8").read()
        title = re.search(r"<!-- title: (.*?) -->", src).group(1)
        desc = re.search(r"<!-- description: (.*?) -->", src).group(1)
        body = re.sub(r"<!-- (title|description): .*? -->\n", "", src)

        def pubs_token(m):
            sel = []
            for doi in m.group(1).split("|"):
                hit = next((p for u, p in by_url.items() if doi.lower() in u), None)
                if hit: sel.append(hit)
                else: print(f"  warning: no publication matches {doi}", file=sys.stderr)
            return pub_list(sel)
        body = re.sub(r"\{\{PUBS:(.*?)\}\}", pubs_token, body)
        repl = {
            "RECENT_PUBS": pub_list(sorted(pubs, key=lambda p: -p["year"])[:5]),
            "ALL_PUBS": all_pubs(pubs),
            "CODE_CARDS": code_cards(sorted(pubs, key=lambda p: -p["year"])),
            "CODE_COUNT": str(sum(1 for p in pubs if p.get("code"))),
            "PUB_COUNT": str(len(pubs)),
            "COURSES": courses_html(teaching),
            "MENTORED": table(teaching["mentored"], [("Course", "code"), ("Title", "title"), ("Terms", "terms")]),
            "EARLIER": table(teaching["earlier"], [("Course", "code"), ("Title", "title"), ("Institution", "where"), ("Terms", "terms")]),
            "CV_BUTTON": f'<li><a class="btn primary" href="{CV_PATH}">CV (PDF)</a></li>' if has_cv else "",
            "CV_LINK": f' A full list is also in my <a href="{CV_PATH}">CV (PDF)</a>.' if has_cv else "",
            "PHOTO": f'<img class="photo" src="{PHOTO_PATH}" alt="Ben Ridenhour" width="240" height="240">' if has_photo else "",
            "HERO_CLASS": " has-photo" if has_photo else "",
        }
        for k, v in repl.items():
            body = body.replace("{{" + k + "}}", v)

        cur = ' aria-current="page"'
        nav = "\n".join(
            '        <li><a href="%s"%s>%s</a></li>'
            % ("./" if href == "index.html" else href, cur if href == page else "", label)
            for href, label in NAV)
        scripts = ""
        if 'class="pub"' in body:
            scripts += '<script async src="https://d1bxh8uas1mnw7.cloudfront.net/assets/embed.js"></script>'
        if page == "publications.html":
            scripts += '\n<script src="assets/pubs.js"></script>'
        out = (layout.replace("{{TITLE}}", html.escape(title)).replace("{{DESCRIPTION}}", html.escape(desc))
               .replace("{{PATH}}", "" if page == "index.html" else page).replace("{{NAV}}", nav)
               .replace("{{CONTENT}}", body.strip()).replace("{{SCRIPTS}}", scripts))
        left = re.findall(r"\{\{[A-Z_:]+", out)
        if left:
            print(f"  warning: unreplaced placeholders in {page}: {left}", file=sys.stderr)
        with open(os.path.join(ROOT, page), "w", encoding="utf-8") as f:
            f.write(out)
        print(f"built {page}")
    print(f"{len(pubs)} publications; CV {'found' if has_cv else 'missing'}; photo {'found' if has_photo else 'missing'}")


if __name__ == "__main__":
    main()
