"""Build the research site from the profile and Markdown posts."""

import json
import re
from datetime import date
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUTPUT = ROOT / "docs"
LAYOUT = Template((ROOT / "templates/layout.html").read_text(encoding="utf-8"))
HOME = Template((ROOT / "templates/home.html").read_text(encoding="utf-8"))
RESEARCH = Template((ROOT / "templates/research.html").read_text(encoding="utf-8"))

INLINE = re.compile(r"`([^`]+)`|\*\*([^*]+)\*\*|\*([^*]+)\*|\[([^\]]+)\]\(([^\s)]+)\)")


def web_url(value):
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError(f"Use a full http or https URL for {value!r}")
    return escape(value)


def inline(text):
    chunks = []
    end = 0
    for match in INLINE.finditer(text):
        chunks.append(escape(text[end:match.start()]))
        code, bold, italic, label, url = match.groups()
        if code is not None:
            chunks.append(f"<code>{escape(code)}</code>")
        elif bold is not None:
            chunks.append(f"<strong>{escape(bold)}</strong>")
        elif italic is not None:
            chunks.append(f"<em>{escape(italic)}</em>")
        else:
            chunks.append(f'<a href="{web_url(url)}">{escape(label)}</a>')
        end = match.end()
    chunks.append(escape(text[end:]))
    return "".join(chunks)


def markdown(text):
    blocks = []
    for block in re.split(r"\n[ \t]*\n", text.strip()):
        lines = block.splitlines()
        if len(lines) == 1 and lines[0].startswith(("## ", "### ")):
            hashes, heading = lines[0].split(" ", 1)
            level = len(hashes)
            blocks.append(f"<h{level}>{inline(heading)}</h{level}>")
        elif all(line.startswith("- ") for line in lines):
            items = "".join(f"<li>{inline(line[2:])}</li>" for line in lines)
            blocks.append(f"<ul>{items}</ul>")
        else:
            blocks.append(f'<p>{inline(" ".join(lines))}</p>')
    return "\n".join(blocks)


def read_post(path):
    first, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    if first or not body.strip():
        raise ValueError(f"Expected a header and body in {path.name}")
    values = dict(line.split(":", 1) for line in header.splitlines())
    values = {key.strip(): value.strip() for key, value in values.items()}
    if any(not values.get(field) for field in ("title", "topic", "summary")):
        raise ValueError(f"Add a title, topic, and summary to {path.name}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
        raise ValueError(f"Use lowercase letters, digits, and hyphens in {path.name}")
    values["slug"] = path.stem
    values["date"] = date.fromisoformat(values["date"]) if values.get("date") else None
    values["sample"] = values.get("sample", "").lower() == "true"
    if not values["sample"] and values["date"] is None:
        raise ValueError(f"Add a date to {path.name}")
    values["html"] = markdown(body)
    return values


def metadata(post):
    pieces = [escape(post["topic"])]
    if post["sample"]:
        pieces.append("Sample post")
    if post["date"]:
        day = post["date"]
        pieces.append(date_label(day))
    return '<p class="meta">' + '<span aria-hidden="true">·</span>'.join(
        f"<span>{piece}</span>" for piece in pieces
    ) + "</p>"


def date_label(day):
    return f'<time datetime="{day.isoformat()}">{day.strftime("%b")} {day.day}, {day.year}</time>'


def post_row(post):
    url = web_url(post["url"]) if post.get("url") else f'posts/{post["slug"]}.html'
    return f"""
    <article class="post entry">
      <h3><a href="{url}">{escape(post["title"])}</a></h3>
      <p>{escape(post["summary"])}</p>
      {metadata(post)}
    </article>"""


def link_row(links):
    return "".join(f'<a href="{web_url(url)}">{escape(label)}</a>' for label, url in links.items() if url)


def publication_row(paper):
    links = link_row(paper.get("links", {}))
    link_html = f'\n      <div class="item-links">{links}</div>' if links else ""
    return f"""
    <article class="publication">
      <h3>{escape(paper["title"])}</h3>
      <p>{escape(paper["authors"])}</p>
      <p class="meta">{escape(paper["venue"])}</p>{link_html}
    </article>"""


def news_section(items):
    if not items:
        return ""
    rows = []
    for item in sorted(items, key=lambda entry: entry["date"], reverse=True):
        day = date_label(date.fromisoformat(item["date"]))
        rows.append(f'<li>{day}<span>{inline(item["text"])}</span></li>')
    return f"""
  <section id="news" class="section" aria-labelledby="news-title" data-section>
    <h2 id="news-title" class="section-heading">News</h2>
    <ul class="news-list">{"".join(rows)}</ul>
  </section>"""


def portrait(site):
    photo = site.get("photo", "")
    if not photo:
        return """
    <div class="portrait portrait-placeholder" aria-hidden="true">
      <svg viewBox="0 0 48 48" fill="currentColor">
        <circle cx="24" cy="17" r="7"/>
        <path d="M10 37a14 14 0 0 1 28 0v2H10z"/>
      </svg>
    </div>"""
    if not re.fullmatch(r"[a-zA-Z0-9_-]+\.(?:avif|jpe?g|png|webp)", photo):
        raise ValueError("Use a local portrait filename such as profile.jpg")
    if not (OUTPUT / "assets" / photo).is_file():
        raise ValueError(f"Put {photo!r} in dist/assets before building")
    return f'\n    <img class="portrait" src="assets/{photo}" alt="Portrait of {escape(site["name"])}" width="140" height="157">'


PROFILE_ICONS = {
    "Email": '<path fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round" d="M1.5 3.5h13v9h-13zm0 .5L8 8.5 14.5 4"/>',
    "GitHub": '<path d="M8 0a8 8 0 0 0-2.53 15.59c.4.075.55-.17.55-.38l-.01-1.5c-2.23.49-2.7-1.07-2.7-1.07-.36-.92-.89-1.16-.89-1.16-.73-.5.06-.49.06-.49.8.06 1.22.83 1.22.83.71 1.22 1.87.86 2.33.66.07-.52.28-.86.51-1.06-1.78-.2-3.65-.89-3.65-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.13 0 0 .67-.21 2.2.82a7.65 7.65 0 0 1 4 0c1.53-1.03 2.2-.82 2.2-.82.44 1.11.16 1.93.08 2.13.51.56.82 1.28.82 2.15 0 3.07-1.88 3.74-3.67 3.94.29.25.55.74.55 1.49v2.31c0 .21.14.46.55.38A8 8 0 0 0 8 0Z"/>',
    "LinkedIn": '<path d="M0 1.15C0 .52.52 0 1.17 0h13.66C15.48 0 16 .52 16 1.15v13.7c0 .63-.52 1.15-1.17 1.15H1.17C.52 16 0 15.48 0 14.85Zm4.74 12.24V6.17H2.34v7.22ZM3.54 5.18c.84 0 1.36-.56 1.36-1.25-.02-.71-.52-1.25-1.34-1.25-.83 0-1.37.54-1.37 1.25 0 .69.52 1.25 1.33 1.25Zm4.89 8.21V9.36c0-.22.02-.43.08-.59.17-.43.57-.88 1.24-.88.88 0 1.23.67 1.23 1.64v3.86h2.4V9.25c0-2.22-1.19-3.25-2.77-3.25-1.28 0-1.86.71-2.18 1.2h.02V6.17H6.04c.03.68 0 7.22 0 7.22Z"/>',
    "Twitter": '<path d="M5.03 14.87c6.03 0 9.33-5 9.33-9.33 0-.14 0-.28-.01-.42A6.67 6.67 0 0 0 16 3.42a6.57 6.57 0 0 1-1.88.52 3.28 3.28 0 0 0 1.44-1.81 6.55 6.55 0 0 1-2.08.8 3.28 3.28 0 0 0-5.59 2.99A9.3 9.3 0 0 1 1.13 2.5a3.28 3.28 0 0 0 1.02 4.38A3.26 3.26 0 0 1 .67 6.47v.04a3.28 3.28 0 0 0 2.63 3.22 3.28 3.28 0 0 1-1.48.06 3.28 3.28 0 0 0 3.06 2.28A6.58 6.58 0 0 1 0 13.43a9.27 9.27 0 0 0 5.03 1.44Z"/>',
}


def profile_links(site):
    links = {label: web_url(url) for label, url in site.get("links", {}).items() if url}
    if site.get("email"):
        links = {"Email": f'mailto:{escape(site["email"])}', **links}
    items = []
    for label, url in links.items():
        if label in PROFILE_ICONS:
            icon = f'<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">{PROFILE_ICONS[label]}</svg>'
            items.append(f'<a class="icon-button" href="{url}" aria-label="{label}" title="{label}">{icon}</a>')
        else:
            items.append(f'<a href="{url}">{escape(label)}</a>')
    return f'<div class="profile-links">{"".join(items)}</div>' if items else ""


def page(site, main, title, description, root="", research_current=False):
    home = f"{root}index.html" if root else ""
    cv = site.get("cv")
    if cv and re.fullmatch(r"[A-Za-z0-9_-]+\.pdf", cv):
        if not (OUTPUT / cv).is_file():
            raise ValueError(f"Put {cv!r} in {OUTPUT.name} before building")
        cv_url = f"{root}{cv}"
    else:
        cv_url = web_url(cv) if cv else ""
    return LAYOUT.substitute(
        name=escape(site["name"]), main=main, root=root, home=home,
        news_nav=f'\n      <a href="{home}#news">News</a>' if site.get("news") else "",
        research_current=' aria-current="page"' if research_current else "",
        cv_nav=f'\n      <a href="{cv_url}">CV</a>' if cv_url else "",
        title=escape(title), description=escape(description),
    )


def build():
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    posts = [read_post(path) for path in sorted((CONTENT / "posts").glob("*.md"))]
    posts = [post for post in posts if not post["sample"]]
    posts_folder = OUTPUT / "posts"
    posts_folder.mkdir(parents=True, exist_ok=True)
    generated = set()
    for post in posts:
        main = f"""
  <main id="main" class="reading">
      <a class="text-link back" href="../index.html#writing">Back to writing</a>
    <article>
      {metadata(post)}
      <h1>{escape(post["title"])}</h1>
      <p class="article-summary">{escape(post["summary"])}</p>
      <div class="article-body">{post["html"]}</div>
    </article>
  </main>"""
        target = posts_folder / f'{post["slug"]}.html'
        target.write_text(page(site, main, f'{post["title"]} | {site["name"]}', post["summary"], "../"), encoding="utf-8")
        generated.add(target)

    for stale in set(posts_folder.glob("*.html")) - generated:
        stale.unlink()

    affiliation = escape(site.get("affiliation", ""))
    interests = escape(site.get("interests", ""))
    writing = posts + [
        {**entry, "sample": False, "date": date.fromisoformat(entry["date"])}
        for entry in site.get("external_writing", [])
    ]
    writing.sort(key=lambda post: post["date"], reverse=True)
    main = HOME.substitute(
        name=escape(site["name"]), about=inline(site["about"]),
        affiliation=f'<p class="affiliation">{affiliation}</p>' if affiliation else "",
        interests=f'<p class="interests"><strong>Research interests</strong> {interests}</p>' if interests else "",
        profile_links=profile_links(site), portrait=portrait(site),
        news_section=news_section(site.get("news", [])),
        publications="".join(map(publication_row, site.get("publications", []))),
        posts="".join(map(post_row, writing)) or "<p>Posts will appear here as they’re published.</p>",
    )
    description = site.get("intro") or f'{site["name"]} — research projects and writing.'
    (OUTPUT / "index.html").write_text(page(site, main, site["name"], description), encoding="utf-8")

    research = site["research"]
    main = RESEARCH.substitute(
        name=escape(site["name"]), title=escape(research["title"]),
        intro=escape(research["intro"]), email=escape(site["email"]),
        body=markdown((CONTENT / "research.md").read_text(encoding="utf-8")),
    )
    research_folder = OUTPUT / "research"
    research_folder.mkdir(exist_ok=True)
    (research_folder / "index.html").write_text(
        page(site, main, f'{research["title"]} | {site["name"]}', research["intro"],
             root="../", research_current=True),
        encoding="utf-8",
    )


if __name__ == "__main__":
    build()
