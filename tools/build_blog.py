"""Generate the static blog from blog/posts.json. No third-party dependencies."""

from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT / "blog"
SITE = "https://dr3wh4k.github.io"
BASE = "/blog/"
NAME = "Cuaderno de sistemas"
AUTHOR = "Andreu Sánchez Ferre"
DESCRIPTION = "Notas de laboratorio sobre Linux, redes, ciberseguridad y desarrollo."
LINKEDIN = "https://www.linkedin.com/in/andreusanchezferre/"
GITHUB = "https://github.com/dr3wh4k"
TRYHACKME = "https://tryhackme.com/p/dr3wh4k"
MONTHS = "ene feb mar abr may jun jul ago sept oct nov dic".split()


def shell(title, description, path, main, *, active="", article=False, script=False):
    links = [(BASE, "Publicaciones"), (BASE + "sobre-mi/", "Sobre mí"), ("/", "Portfolio"),
             (BASE + "feed.xml", "RSS")]
    nav_items = []
    for url, label in links:
        current = ' aria-current="page"' if label == active else ""
        nav_items.append(f'<a href="{url}"{current}>{label}</a>')
    nav = "\n".join(nav_items)
    kind = "article" if article else "website"
    scripts = '<script src="/blog/blog.js" defer></script>' if script else ""
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#100d18">
  <title>{escape(title)} · {NAME}</title>
  <meta name="description" content="{escape(description)}">
  <meta property="og:type" content="{kind}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:site_name" content="{NAME}">
  <link rel="canonical" href="{SITE}{path}">
  <link rel="icon" href="/favicon.png">
  <link rel="alternate" type="application/rss+xml" title="{NAME}" href="/blog/feed.xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&amp;family=Inter:wght@400;500;600&amp;family=Space+Grotesk:wght@500;600;700&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/blog/blog.css">
  {scripts}
</head>
<body>
  <a class="skip" href="#contenido">Saltar al contenido</a>
  <header class="site-header">
    <div class="wrap header-content">
      <a class="brand" href="/blog/"><span class="mark" aria-hidden="true">D3</span> dr3wh4k / blog</a>
      <nav aria-label="Navegación del blog">{nav}</nav>
    </div>
  </header>
  {main}
  <footer class="footer">
    <div class="wrap footer-content">
      <span>{AUTHOR}</span>
      <a href="/blog/feed.xml">Suscribirse por RSS</a>
    </div>
  </footer>
</body>
</html>
"""


def post_url(post):
    return BASE + post["slug"] + "/"


def metadata(post):
    date_value = date.fromisoformat(post["date"])
    label = f"{date_value.day} {MONTHS[date_value.month - 1]} {date_value.year}"
    return (f'<div class="meta"><time datetime="{date_value.isoformat()}">{label}</time>'
            f'<span class="category">{escape(post["category"])}</span></div>')


def social_links():
    return (f'<div class="author-links"><a href="{GITHUB}">GitHub</a>'
            f'<a href="{LINKEDIN}">LinkedIn</a><a href="{TRYHACKME}">TryHackMe</a></div>')


def home(posts):
    categories = list(dict.fromkeys(post["category"] for post in posts))
    controls = '<button type="button" data-category="" aria-pressed="true">Todas</button>'
    controls += "".join(f'<button type="button" data-category="{escape(c)}" aria-pressed="false">{escape(c)}</button>'
                        for c in categories)
    cards = "\n".join(f"""<li class="post-card" data-category="{escape(post["category"])}">
      <a href="{post_url(post)}">
        {metadata(post)}
        <h3>{escape(post["title"])}</h3>
        <p class="summary">{escape(post["description"])}</p>
      </a>
    </li>""" for post in posts)
    main = f"""<main id="contenido">
    <section class="hero">
      <div class="wrap hero-content">
        <h1>{NAME}</h1>
        <p>{DESCRIPTION}</p>
      </div>
    </section>
    <div class="wrap index-layout">
      <section aria-labelledby="publicaciones">
        <h2 class="section-heading" id="publicaciones">Publicaciones</h2>
        <div class="filters" hidden>
          <label for="buscar" class="sr-only">Buscar publicaciones</label>
          <input id="buscar" class="search" type="search" placeholder="Buscar publicaciones">
          <div class="chips" role="group" aria-label="Filtrar por tema">{controls}</div>
          <p class="sr-only" id="search-status" aria-live="polite"></p>
        </div>
        <ul class="feed">{cards}</ul>
        <p id="no-posts" hidden>No hay publicaciones que coincidan con la búsqueda.</p>
      </section>
      <aside class="author" aria-labelledby="autor">
        <div class="identity"><span class="mark" aria-hidden="true">D3</span><h2 id="autor">{AUTHOR}</h2></div>
        <p>Estudiante de ASIX en el CIPFP Batoi. Documento lo que aprendo al montar laboratorios, escribir herramientas y resolver retos.</p>
        {social_links()}
      </aside>
    </div>
  </main>"""
    return shell("Blog", DESCRIPTION, BASE, main, active="Publicaciones", script=True)


def article(post):
    content = ""
    for section in post["sections"]:
        content += f'<h2>{escape(section["heading"])}</h2>'
        content += "".join(f"<p>{escape(paragraph)}</p>" for paragraph in section["paragraphs"])
    if post.get("sources"):
        content += "<h2>Fuentes</h2><ul>"
        content += "".join(f'<li><a href="{escape(s["url"])}">{escape(s["label"])}</a></li>'
                           for s in post["sources"])
        content += "</ul>"
    main = f"""<main id="contenido" class="wrap">
    <article class="reading">
      <a class="back" href="/blog/">Todas las publicaciones</a>
      <header>
        {metadata(post)}
        <h1 class="page-title">{escape(post["title"])}</h1>
        <p class="lead">{escape(post["description"])}</p>
      </header>
      <div class="prose">{content}</div>
    </article>
  </main>"""
    return shell(post["title"], post["description"], post_url(post), main, article=True)


def about():
    main = f"""<main id="contenido" class="wrap">
    <article class="reading">
      <a class="back" href="/blog/">Todas las publicaciones</a>
      <h1 class="page-title">{AUTHOR}</h1>
      <p class="lead">Soy dr3wh4k, estudiante de Administración de Sistemas Informáticos en Red (ASIX) en el CIPFP Batoi.</p>
      <div class="prose">
        <h2>Sobre el blog</h2>
        <p>Este cuaderno reúne notas de laboratorio sobre Debian, virtualización y redes, junto con artículos sobre mis proyectos en Python y lo que aprendo de los CTF.</p>
        <p>En el <a href="/">portfolio</a> presento mis proyectos. En GitHub dejo el código y la documentación, y en LinkedIn comparto avances de mi formación.</p>
        {social_links()}
      </div>
    </article>
  </main>"""
    return shell("Sobre mí", f"Sobre {AUTHOR} y su blog técnico.", BASE + "sobre-mi/", main, active="Sobre mí")


def rss(posts):
    root = ET.Element("rss", {"version": "2.0", "xmlns:atom": "http://www.w3.org/2005/Atom"})
    channel = ET.SubElement(root, "channel")
    for tag, text in [("title", NAME), ("link", SITE + BASE), ("description", DESCRIPTION), ("language", "es")]:
        ET.SubElement(channel, tag).text = text
    ET.SubElement(channel, "atom:link", {"href": SITE + BASE + "feed.xml", "rel": "self",
                                        "type": "application/rss+xml"})
    for post in posts:
        item = ET.SubElement(channel, "item")
        url = SITE + post_url(post)
        published = datetime.fromisoformat(post["date"]).replace(tzinfo=timezone.utc)
        for tag, text in [("title", post["title"]), ("link", url), ("guid", url),
                          ("description", post["description"]), ("category", post["category"]),
                          ("pubDate", format_datetime(published, usegmt=True))]:
            ET.SubElement(item, tag).text = text
    ET.indent(root)
    ET.ElementTree(root).write(BLOG / "feed.xml", encoding="utf-8", xml_declaration=True)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main():
    posts = json.loads((BLOG / "posts.json").read_text(encoding="utf-8"))
    slugs = [post["slug"] for post in posts]
    if (len(slugs) != len(set(slugs)) or "sobre-mi" in slugs
            or any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) for slug in slugs)):
        raise ValueError("Cada entrada necesita un identificador de URL único y válido.")
    posts.sort(key=lambda post: date.fromisoformat(post["date"]), reverse=True)
    write(BLOG / "index.html", home(posts))
    write(BLOG / "sobre-mi" / "index.html", about())
    for post in posts:
        write(BLOG / post["slug"] / "index.html", article(post))
    rss(posts)


if __name__ == "__main__":
    main()
