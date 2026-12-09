"""
Tiny static site generator for my blog.

    content/posts/*.md   ->  blog posts (front matter: title, date, summary)
    content/*.md         ->  standalone pages (about, projects)
    static/              ->  copied as-is (css, banner)
    templates/base.html  ->  page shell

Run `python build.py` and open _site/index.html. Every public GitHub repo
gets its own page at /projects/<repo>/, written from its README (or from
content/projects/<repo>.md if that exists), and is listed wherever
content/projects.md has the <!-- REPOS --> marker. On GitHub, the workflow in
.github/workflows/pages.yml runs this on every push and publishes _site/.

Math: write LaTeX between $...$ (inline) or $$...$$ (display); KaTeX renders
it in the browser. It is shielded from Markdown so underscores survive.
"""

import json
import os
import re
import shutil
import urllib.request
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
SITE = {
    "name": "Felix Su",
    "url": "https://felixyufengsu.github.io",
    "github": "https://github.com/FelixYUFENGSU",
    "linkedin": "",            # e.g. "https://www.linkedin.com/in/your-handle"
    "email": "",               # e.g. "you@nyu.edu"
}
GITHUB_USER = "FelixYUFENGSU"
SKIP_REPOS = {"felixyufengsu.github.io"}   # repos never listed (lowercase)
NAV = [("Home", "/"), ("Blog", "/blog/"), ("Notes", "/notes/"), ("Experience", "/experience/"),
       ("Projects", "/projects/"), ("About", "/about/")]


# ------------------------------------------------------------ helpers
def parse(path):
    """Split '---' front matter (key: value lines) from the Markdown body."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        _, head, text = text.split("---", 2)
        for line in head.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip('"')
    return meta, text


def render_md(text):
    """Markdown -> HTML, keeping $...$ / $$...$$ math untouched for KaTeX."""
    stash = []

    def hide(m):
        stash.append(m.group(0))
        return f"\x00MATH{len(stash) - 1}\x00"

    text = re.sub(r"\$\$.+?\$\$", hide, text, flags=re.S)
    text = re.sub(r"(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$", hide, text)
    html = markdown.markdown(text, extensions=["fenced_code", "tables", "footnotes", "smarty"])
    return re.sub(r"\x00MATH(\d+)\x00", lambda m: stash[int(m.group(1))], html)


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"


def page(template, title, body, active):
    on = ' class="on"'
    nav = "".join(
        f'<a href="{href}"{on if label == active else ""}>{label}</a>'
        for label, href in NAV
    )
    social = [f'<a href="{SITE["github"]}">GitHub</a>']
    if SITE["linkedin"]:
        social.append(f'<a href="{SITE["linkedin"]}">LinkedIn</a>')
    if SITE["email"]:
        social.append(f'<a href="mailto:{SITE["email"]}">Email</a>')
    full_title = SITE["name"] if title == SITE["name"] else f'{title} · {SITE["name"]}'
    return (template.replace("{{title}}", full_title)
                    .replace("{{nav}}", nav)
                    .replace("{{social}}", " ".join(social))
                    .replace("{{year}}", str(date.today().year))
                    .replace("{{name}}", SITE["name"])
                    .replace("{{body}}", body))


def write(rel, html):
    path = OUT / rel / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def post_list(posts):
    return "".join(
        f'<article class="item"><time>{nice_date(p["date"])}</time>'
        f'<h2><a href="{p["href"]}">{p["title"]}</a></h2>'
        f'<p>{p.get("summary", "")}</p></article>'
        for p in posts
    )


# ------------------------------------------------------------ GitHub repos
# Every public repo gets its own page at /projects/<repo>/, written from its
# README. To write a page by hand instead, add content/projects/<repo>.md
# (front matter: title, summary). Visitors never get sent to GitHub.
SKIP_SECTIONS = re.compile(
    r"^(getting started|install(ation|ing)?|set ?up|quick ?start|running( it)? locally|"
    r"development|scripts|requirements|prerequisites|build(ing)?|contributing|license)\b", re.I)


def gh_get(url, raw=False):
    headers = {"Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
               "User-Agent": "site-builder"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        body = r.read().decode("utf-8", "replace")
    return body if raw else json.loads(body)


def readme_summary(text, limit=320):
    """First real paragraph of a README: skips headings, badges, images,
    HTML and code blocks, and flattens Markdown links to their text."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        if not p or p.startswith(("#", "<", "!", "|", ">", "-", "*", "[![")):
            continue
        p = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", p)
        p = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", p)
        p = re.sub(r"[`*_]", "", " ".join(p.split()))
        if len(p) < 25:
            continue
        return p if len(p) <= limit else p[:limit].rsplit(" ", 1)[0] + "…"
    return ""


def clean_readme(text, repo, branch):
    """Turn a README into an on-site article: drop the top title (the page has
    its own), drop setup/install sections, load images from the repo, and turn
    links to repo files into plain text so readers stay on the site."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\A\s*#\s[^\n]*\n", "", text)            # leading "# Title"
    out, skipping, level, fence = [], False, 0, False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            if skipping and len(m.group(1)) <= level:
                skipping = False
            if not skipping and SKIP_SECTIONS.match(m.group(2).strip()):
                skipping, level = True, len(m.group(1))
        if not skipping:
            out.append(line)
    text = "\n".join(out).strip()
    raw = f"https://raw.githubusercontent.com/{GITHUB_USER}/{repo}/{branch}/"

    def image(m):
        src = m.group(2)
        return m.group(0) if re.match(r"https?://|data:", src) else f"![{m.group(1)}]({raw}{src.lstrip('./')})"

    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)", image, text)
    text = re.sub(r'(<img[^>]*src=")(?!https?://)\.?/?([^"]+)"', lambda m: f'{m.group(1)}{raw}{m.group(2)}"', text)
    # [text](relative/path) -> text ; [text](https://github.com/...) -> text
    text = re.sub(r"(?<!!)\[([^\]]+)\]\((?!https?://(?!github\.com))[^)]*\)", r"\1", text)
    return text


def fetch_repos():
    """Public, non-fork repos, most recently pushed first, each with its README.
    Set REPOS_JSON to a file path to build offline from a saved list."""
    if os.environ.get("REPOS_JSON"):
        return json.loads(Path(os.environ["REPOS_JSON"]).read_text())
    api = f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&sort=pushed"
    repos = []
    for r in gh_get(api):
        if r["fork"] or r["private"] or r["name"].lower() in SKIP_REPOS or r["name"] == GITHUB_USER:
            continue
        try:
            readme = gh_get(f"https://api.github.com/repos/{GITHUB_USER}/{r['name']}/readme", raw=True)
        except Exception:
            readme = ""
        repos.append({"name": r["name"], "description": r["description"] or "", "readme": readme,
                      "branch": r.get("default_branch", "main"), "language": r["language"],
                      "topics": r.get("topics", []), "homepage": r.get("homepage") or "",
                      "pushed": r["pushed_at"][:10]})
    return repos


LANG_COLORS = {"Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "C": "#555555",
               "C++": "#f34b7d", "Jupyter Notebook": "#DA5B0B", "R": "#198CE7", "HTML": "#e34c26"}


def pretty(name):
    words = re.split(r"[-_]+", name)
    return " ".join(w if any(c.isdigit() for c in w) or w.isupper() else w.capitalize() for w in words)


def load_projects():
    """Merge GitHub repos with any hand-written content/projects/<repo>.md."""
    try:
        repos = fetch_repos()
    except Exception as exc:                      # never fail the whole build over this
        print(f"warning: could not load GitHub repos ({exc})")
        repos = []
    projects = []
    for r in repos:
        override = ROOT / "content" / "projects" / f"{r['name']}.md"
        meta, body = parse(override) if override.exists() else ({}, "")
        if not body.strip():
            body = clean_readme(r["readme"], r["name"], r["branch"]) if r["readme"] else ""
        projects.append({
            **r,
            "title": meta.get("title") or pretty(r["name"]),
            "summary": meta.get("summary") or r["description"] or readme_summary(r["readme"]),
            "body": body,
            "href": f"/projects/{r['name']}/",
            "topic": meta.get("topic", ""), "thumb": meta.get("thumb", ""), "blurb": meta.get("blurb", ""),
        })

    # Hand-written entries that aren't their own repo (e.g. the Fourier banner):
    # content/projects/<slug>.md with `link:` and `date:` in the front matter.
    repo_names = {r["name"] for r in repos}
    for path in sorted((ROOT / "content" / "projects").glob("*.md")):
        if path.stem in repo_names:
            continue
        meta, _ = parse(path)
        if not meta.get("link") or not meta.get("date"):
            continue
        projects.append({
            "name": path.stem, "title": meta.get("title") or pretty(path.stem),
            "summary": meta.get("summary", ""), "body": "", "href": meta["link"],
            "language": meta.get("language"), "topics": [], "homepage": "",
            "pushed": meta["date"], "external": True,
            "topic": meta.get("topic", ""), "thumb": meta.get("thumb", ""), "blurb": meta.get("blurb", ""),
        })

    # One list, most recently updated first.
    projects.sort(key=lambda p: p["pushed"], reverse=True)
    return projects


def meta_line(p):
    d = date.fromisoformat(p["pushed"])
    bits = []
    if p["language"]:
        color = LANG_COLORS.get(p["language"], "#999")
        bits.append(f'<span><i class="dot" style="background:{color}"></i>{p["language"]}</span>')
    bits.append(f'<span>Updated {d:%b} {d.year}</span>')
    if p["homepage"]:
        bits.append(f'<span><a href="{p["homepage"]}">Live demo</a></span>')
    return "".join(bits)


def repo_cards(projects):
    """The Projects list: one row per project, newest first. A thumbnail on the
    left; on the right a lead line (month · topic), the title and a one- or
    two-line description. The whole row is the link."""
    if not projects:
        return '<p class="muted">More projects coming soon.</p>'
    rows = []
    for p in projects:
        d = date.fromisoformat(p["pushed"])
        lead = f"{d:%b} {d.year}" + (f' · {p["topic"]}' if p.get("topic") else "")
        text = p.get("blurb") or p["summary"] or '<span class="muted">Write-up coming soon.</span>'
        thumb = (f'<img src="{p["thumb"]}" alt="" loading="lazy">' if p.get("thumb")
                 else f'<span class="initial">{p["title"][:1]}</span>')
        demo = f' <a class="demo" href="{p["homepage"]}">Live demo</a>' if p.get("homepage") else ""
        rows.append(
            f'<div class="proj"><div class="thumb">{thumb}</div><div class="proj-text">'
            f'<div class="proj-lead">{lead}{demo}</div>'
            f'<h3><a class="card-link" href="{p["href"]}">{p["title"]}</a></h3>'
            f'<p>{text}</p></div></div>'
        )
    return '<div class="projects">' + "".join(rows) + "</div>"


def project_page(template, p):
    body = render_md(p["body"]) if p["body"].strip() else \
        '<p class="muted">A full write-up for this project is coming soon.</p>'
    lead = f'<p class="lead">{p["summary"]}</p>' if p["summary"] and not p["body"].strip() else ""
    html = (f'<article class="post"><time>Project · {p["language"] or "code"} · '
            f'updated {nice_date(p["pushed"])}</time><h1>{p["title"]}</h1>{lead}{body}</article>'
            f'<p class="back"><a href="/projects/">← All projects</a></p>')
    return page(template, p["title"], html, "Projects")


# ------------------------------------------------------------ notes
# content/notes/YYYY-MM-DD-<slug>.md -> /notes/<slug>/
# A `category:` in the front matter groups notes on /notes/ (newest category first).
# Scanned originals, if kept, live in static/notes/<slug>/page-N.jpg.
def build_notes(template):
    root = ROOT / "content" / "notes"
    notes = []
    for path in sorted(root.glob("*.md")) if root.exists() else []:
        if path.name.startswith("_"):
            continue
        meta, body = parse(path)
        if meta.get("draft", "").lower() == "true":
            continue
        slug = path.stem[11:] if re.match(r"\d{4}-\d{2}-\d{2}-", path.stem) else path.stem
        meta["href"] = f"/notes/{slug}/"
        meta.setdefault("date", path.stem[:10])
        notes.append(meta)
        originals = sorted((ROOT / "static" / "notes" / slug).glob("page-*.jpg"),
                           key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
        scans = ""
        if originals:
            thumbs = "".join(
                f'<a href="/notes/{slug}/{img.name}"><img src="/notes/{slug}/{img.name}" '
                f'alt="Page {i + 1} of the handwritten original" loading="lazy"></a>'
                for i, img in enumerate(originals)
            )
            scans = (f'<details class="scans"><summary>Original handwritten pages ({len(originals)})</summary>'
                     f'<div>{thumbs}</div></details>')
        where = f'{meta["category"]} · ' if meta.get("category") else ""
        html = (f'<article class="post note"><time>{where}{nice_date(meta["date"])}</time>'
                f'<h1>{meta["title"]}</h1>{render_md(body)}{scans}</article>'
                f'<p class="back"><a href="/notes/">← All notes</a></p>')
        write(f"notes/{slug}", page(template, meta["title"], html, "Notes"))
    notes.sort(key=lambda m: m["date"], reverse=True)

    n = len(notes)
    intro = (f'<h1>Notes</h1><p class="lead">📝 Handwritten notes, scanned from paper and transcribed to LaTeX. '
             f'{n} note{"s" if n != 1 else ""} so far.</p><hr>')
    groups: dict[str, list] = {}
    for m in notes:  # notes are newest-first, so groups come out ordered by latest note
        groups.setdefault(m.get("category") or "", []).append(m)
    if not notes:
        listing = '<p class="muted">Notes coming soon.</p>'
    elif list(groups) == [""]:
        listing = post_list(notes)
    else:
        named = [(c, ms) for c, ms in groups.items() if c]
        if "" in groups:
            named.append(("Other notes", groups[""]))
        listing = "".join(f'<h2 class="category">{c}</h2>' + post_list(ms) for c, ms in named)
    write("notes", page(template, "Notes", intro + listing, "Notes"))
    return notes


# ------------------------------------------------------------ experience
# content/experience.md: each "## Name" starts an entry; the "key: value" lines
# right under it (role, when, where, group, tags) are details, and the rest is
# the Markdown description. "group" collects entries under their own heading.
def render_experience(body: str) -> str:
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    entries = []
    for chunk in re.split(r"^## +", body, flags=re.M)[1:]:
        name, _, rest = chunk.partition("\n")
        details, lines = {}, rest.split("\n")
        while lines and re.match(r"^[a-z]+:\s", lines[0]):
            key, _, value = lines.pop(0).partition(":")
            details[key.strip()] = value.strip()
        entries.append({"name": name.strip(), **details, "text": "\n".join(lines).strip()})

    groups: dict[str, list] = {}
    for e in entries:
        groups.setdefault(e.get("group", ""), []).append(e)

    def item(e):
        tags = "".join(f'<span class="topic">{t.strip()}</span>' for t in e.get("tags", "").split(",") if t.strip())
        where = f'<span class="where">{e["where"]}</span>' if e.get("where") else ""
        return (
            '<li class="job">'
            f'<div class="when">{e.get("when", "")}</div>'
            '<div class="job-body">'
            f'<h3><span class="role">{e.get("role", "")}</span> <span class="at">·</span> '
            f'<span class="org">{e["name"]}</span></h3>{where}'
            f'<div class="job-text">{render_md(e["text"])}</div>'
            + (f'<div class="topics">{tags}</div>' if tags else "")
            + "</div></li>"
        )

    html = ""
    for group, items in groups.items():
        if group:
            html += f'<h2 class="category">{group}</h2>'
        html += '<ol class="timeline">' + "".join(item(e) for e in items) + "</ol>"
    return html


# ------------------------------------------------------------ build
def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    template = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")

    # posts
    posts = []
    for path in sorted((ROOT / "content" / "posts").glob("*.md")):
        meta, body = parse(path)
        if meta.get("draft", "").lower() == "true":
            continue
        slug = path.stem[11:] if re.match(r"\d{4}-\d{2}-\d{2}-", path.stem) else path.stem
        meta["href"] = f"/blog/{slug}/"
        posts.append(meta)
        html = (f'<article class="post"><time>{nice_date(meta["date"])}</time>'
                f'<h1>{meta["title"]}</h1>{render_md(body)}</article>'
                f'<p class="back"><a href="/blog/">← All posts</a></p>')
        write(f"blog/{slug}", page(template, meta["title"], html, "Blog"))
    posts.sort(key=lambda p: p["date"], reverse=True)

    # blog index
    n = len(posts)
    # The Blog page's own text lives in content/_blog.md (title, intro, and the
    # `empty:` message shown while there are no posts).
    blog_meta, blog_body = parse(ROOT / "content" / "_blog.md")
    blog_title = blog_meta.get("title") or "Blog"
    intro = f'<h1>{blog_title}</h1><div class="lead prose">{render_md(blog_body)}</div><hr>'
    if n:
        listing = post_list(posts)
    else:
        listing = f'<p class="muted">{blog_meta.get("empty") or "No posts yet."}</p>'
    write("blog", page(template, blog_title, intro + listing, "Blog"))

    # notes
    notes = build_notes(template)

    # project pages (one per GitHub repo)
    projects = load_projects()
    for p in projects:
        if not p.get("external"):
            write(f"projects/{p['name']}", project_page(template, p))

    # standalone pages
    for path in (ROOT / "content").glob("*.md"):
        if path.name.startswith("_"):
            continue
        meta, body = parse(path)
        content = render_experience(body) if path.stem == "experience" else render_md(body)
        if "<!-- REPOS -->" in content:
            content = content.replace("<!-- REPOS -->", repo_cards(projects))
        html = f'<h1>{meta["title"]}</h1><div class="prose">{content}</div>'
        write(path.stem, page(template, meta["title"], html, meta["title"]))

    # home
    _, body = parse(ROOT / "content" / "_home.md")
    home = (
        '<figure class="banner"><img src="/banner-light.svg" '
        'alt="My name, Felix Su, written by a chain of spinning Fourier circles"></figure>'
        f'<div class="prose home">{render_md(body)}</div>'
        + ('<h3 class="section">Recent writing</h3>' + post_list(posts[:5]) if posts else "")
    )
    write("", page(template, SITE["name"], home, "Home"))
    (OUT / ".nojekyll").touch()
    print(f"built {n} post(s), {len(notes)} note(s) and {len(projects)} project page(s) into {OUT}")


if __name__ == "__main__":
    build()
