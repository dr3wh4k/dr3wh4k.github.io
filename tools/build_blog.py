"""Generate the static blog from blog/posts.json. No third-party dependencies."""

from datetime import date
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
    links = [("/", "posts"), (BASE + "sobre-mi/", "sobre mí"), (BASE + "feed.xml", "rss")]
    nav_items = []
    for url, label in links:
        current = ' aria-current="page"' if label == active else ""
        nav_items.append(f'<a href="{url}"{current}>{label}</a>')
    nav = "\n".join(nav_items)
    kind = "article" if article else "website"
    scripts = '  <script src="/blog/blog.js" defer></script>\n' if script else ""
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#0a0a0a">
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
  <link href="https://fonts.googleapis.com/css2?family=Inconsolata:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/blog/blog.css">
{scripts}</head>
<body>
  <a class="skip" href="#contenido">Saltar al contenido</a>
  <header class="site-header">
    <div class="wrap header-content">
      <a class="brand" href="/"><img class="avatar" src="/favicon.png" alt="" width="32" height="32">dr3wh4k.github.io</a>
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


def metadata(post, *, show_date_label=False):
    date_value = date.fromisoformat(post["date"])
    label = f"{date_value.day} {MONTHS[date_value.month - 1]} {date_value.year}"
    context = f'<span class="date-label">{escape(post["date_label"])}</span>' if show_date_label else ""
    return (f'<div class="meta">{context}<time datetime="{date_value.isoformat()}">{label}</time>'
            f'<span class="category">{escape(post["category"])}</span></div>')


def social_links():
    return (f'<div class="author-links"><a href="{GITHUB}">GitHub</a>'
            f'<a href="{LINKEDIN}">LinkedIn</a><a href="{TRYHACKME}">TryHackMe</a></div>')


def featured_articles(posts):
    featured_slugs = {"gusano-morris-internet-1988", "wireshark-ethereal-una-conversacion"}
    cards = []
    for post in posts:
        if post["slug"] not in featured_slugs or not post.get("cover"):
            continue
        cover = post["cover"]
        cards.append(f"""<li><a href="{post_url(post)}">
          <img src="{BASE}imagenes/{escape(cover["file"])}" width="{cover["width"]}" height="{cover["height"]}"
               alt="" loading="lazy" decoding="async">
          <span>{escape(post["title"])}</span>
        </a></li>""")
    if not cards:
        return ""
    return f"""<section class="featured" aria-labelledby="destacadas">
        <h2 id="destacadas">Lecturas destacadas</h2>
        <ul>{"".join(cards)}</ul>
      </section>"""


def home(posts):
    categories = list(dict.fromkeys(post["category"] for post in posts))
    years = sorted({date.fromisoformat(post["date"]).year for post in posts}, reverse=True)
    year_options = "".join(f'<option value="{year}">{year}</option>' for year in years)
    controls = '<button type="button" data-category="" aria-pressed="true">Todas</button>'
    controls += "".join(f'<button type="button" data-category="{escape(c)}" aria-pressed="false">{escape(c)}</button>'
                        for c in categories)
    cards = "\n".join(f"""<li class="post-card" data-category="{escape(post["category"])}" data-year="{date.fromisoformat(post["date"]).year}">
      <a href="{post_url(post)}">
        {metadata(post)}
        <h2>{escape(post["title"])}</h2>
        <p class="summary">{escape(post["description"])}</p>
      </a>
    </li>""" for post in posts)
    main = f"""<main id="contenido" class="wrap index-layout">
    <section aria-labelledby="publicaciones">
      <header class="index-heading">
        <h1 id="publicaciones">{NAME}</h1>
        <p>Writeups de CTF, proyectos, herramientas e historias de ciberseguridad.</p>
        <img class="index-hero" src="{BASE}imagenes/mesa-del-cuaderno.webp" width="1440" height="720"
             alt="" fetchpriority="high" decoding="async">
      </header>
      {featured_articles(posts)}
      <section class="filters" aria-label="Buscar y filtrar publicaciones" hidden>
        <div class="filter-fields">
          <label for="buscar" class="sr-only">Buscar publicaciones</label>
          <input id="buscar" class="search" type="search" placeholder="Buscar publicaciones">
          <label for="anio" class="sr-only">Año del archivo</label>
          <select id="anio" class="archive-year"><option value="">Todos los años</option>{year_options}</select>
        </div>
        <div class="chips" role="group" aria-label="Filtrar por tema">{controls}</div>
        <p class="sr-only" id="search-status" aria-live="polite"></p>
      </section>
      <ul class="feed">{cards}</ul>
      <p id="no-posts" hidden>No hay publicaciones que coincidan con la búsqueda.</p>
    </section>
    <aside class="sidebar" aria-label="Sobre el autor">
      <section class="author panel" aria-labelledby="autor">
        <div class="identity">
          <img class="avatar" src="/favicon.png" alt="" width="46" height="46">
          <h2 id="autor">{AUTHOR}</h2>
        </div>
        <p>Estudiante de ASIX en el CIPFP Batoi. Escribo sobre Linux, redes, ciberseguridad y proyectos en Python.</p>
        {social_links()}
      </section>
    </aside>
  </main>"""
    return shell("Publicaciones", DESCRIPTION, "/", main, active="posts", script=True)


def cover_figure(cover):
    if not cover:
        return ""
    kind = " cover-logo" if cover.get("kind") == "logo" else ""
    return f"""      <figure class="cover{kind}">
        <img src="{BASE}imagenes/{escape(cover["file"])}" width="{cover["width"]}" height="{cover["height"]}"
             alt="{escape(cover["alt"])}" decoding="async">
        <figcaption>{escape(cover["caption"])}</figcaption>
      </figure>
"""


def article(post):
    content = ""
    for section in post["sections"]:
        content += f'<h2>{escape(section["heading"])}</h2>'
        content += "".join(f"<p>{escape(paragraph)}</p>" for paragraph in section["paragraphs"])
    sources = ""
    if post.get("sources"):
        sources = "<h2>Referencias</h2><ul>"
        sources += "".join(f'<li><a href="{escape(s["url"])}">{escape(s["label"])}</a></li>'
                           for s in post["sources"])
        sources += "</ul>"
    if post.get("evidence_note"):
        sources += f'<p class="evidence-note">{escape(post["evidence_note"])}</p>'
    main = f"""<main id="contenido" class="wrap">
    <article class="reading">
      <a class="back" href="/">Todas las publicaciones</a>
      <header>
        {metadata(post, show_date_label=True)}
        <h1 class="page-title">{escape(post["title"])}</h1>
        <p class="lead">{escape(post["description"])}</p>
      </header>
{cover_figure(post.get("cover"))}      <div class="prose">{content}{sources}</div>
    </article>
  </main>"""
    return shell(post["title"], post["description"], post_url(post), main, article=True)


def about():
    main = f"""<main id="contenido" class="wrap">
    <article class="reading">
      <a class="back" href="/">Todas las publicaciones</a>
      <h1 class="page-title">{AUTHOR}</h1>
      <p class="lead">Soy dr3wh4k, estudiante de Administración de Sistemas Informáticos en Red (ASIX) en el CIPFP Batoi.</p>
      <div class="prose">
        <h2>Sobre el blog</h2>
        <p>Este cuaderno reúne notas de laboratorio sobre Debian, virtualización y redes, junto con artículos sobre mis proyectos en Python y lo que aprendo de los CTF.</p>
        <p>En GitHub publico el código y la documentación de mis proyectos. En LinkedIn comparto avances de mi formación.</p>
        {social_links()}
      </div>
    </article>
  </main>"""
    return shell("Sobre mí", f"Sobre {AUTHOR} y su blog técnico.", BASE + "sobre-mi/", main, active="sobre mí")


def rss(posts):
    root = ET.Element("rss", {"version": "2.0", "xmlns:atom": "http://www.w3.org/2005/Atom"})
    channel = ET.SubElement(root, "channel")
    for tag, text in [("title", NAME), ("link", SITE + "/"), ("description", DESCRIPTION), ("language", "es")]:
        ET.SubElement(channel, tag).text = text
    ET.SubElement(channel, "atom:link", {"href": SITE + BASE + "feed.xml", "rel": "self",
                                        "type": "application/rss+xml"})
    for post in posts:
        item = ET.SubElement(channel, "item")
        url = SITE + post_url(post)
        for tag, text in [("title", post["title"]), ("link", url), ("guid", url),
                          ("description", post["description"]), ("category", post["category"])]:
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
    for post in posts:
        cover = post.get("cover")
        if cover and not (BLOG / "imagenes" / cover["file"]).is_file():
            raise ValueError(f'No se encuentra la imagen de {post["slug"]}.')
    posts.sort(key=lambda post: date.fromisoformat(post["date"]), reverse=True)
    write(ROOT / "index.html", home(posts))
    write(BLOG / "index.html", f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url=/">
  <link rel="canonical" href="{SITE}/">
  <title>{NAME}</title>
</head>
<body><p><a href="/">Ir a las publicaciones</a></p></body>
</html>
""")
    write(BLOG / "sobre-mi" / "index.html", about())
    for post in posts:
        write(BLOG / post["slug"] / "index.html", article(post))
    rss(posts)


if __name__ == "__main__":
    main()
