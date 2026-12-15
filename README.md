# Cuaderno de sistemas

Blog personal de Andreu Sánchez Ferre sobre Linux, redes, ciberseguridad y desarrollo. Publicado en [dr3wh4k.github.io](https://dr3wh4k.github.io/).

## Publicar una entrada

1. Añade la entrada a `blog/posts.json` con un identificador de URL único, una fecha documentada y uno o más apartados. Describe qué fecha es en `date_label` y añade una referencia o nota de evidencia cuando corresponda.
2. Ejecuta `python3 tools/build_blog.py` desde la raíz para generar las páginas y el [RSS](https://dr3wh4k.github.io/blog/feed.xml).
3. Versiona el JSON y las páginas generadas. GitHub Pages publica los cambios de `main`.

Para una vista previa local, ejecuta `python3 -m http.server 8000` desde la raíz y abre `http://localhost:8000/`.

La portada del blog está en la raíz. Los enlaces a las entradas y al RSS conservan el prefijo `/blog/`.

El archivo se ordena por la fecha del trabajo que documenta cada entrada. El RSS sigue ese orden y omite la fecha de publicación.
