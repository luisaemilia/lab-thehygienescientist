# Notas de trabajo de A21 (revisión semanal)

Notas para la siguiente corrida. El reporte de cada semana vive en el proyecto de claude.ai: claude/reporte-semanal/lab-bienvenida-AAAA-MM-DD.md.

## Cómo leer las tiendas desde la nube (28 nov 2026)
- El shell no llega a la web abierta: el proxy da 403 a wayakit.mx, wayakit.sa, doi.org, api.crossref.org y PubMed. GitHub sí funciona.
- wayakit.mx es Shopify: una sola llamada a Apify web-fetch, sin wait, a https://wayakit.mx/products.json?limit=250 trae todo el catálogo (título, handle, variantes con disponibilidad, imágenes, body_html con usos). El resultado pasa de 200 KB y se guarda en archivo; leerlo con python.
- wayakit.sa es Salla. La portada con wait 8000 trae los más vendidos. Las páginas de categoría cargan los productos con scroll: /en/all-products/c865341040 con wait 3000 trajo solo 15 ligas, con wait 10000 se pasó de 120 s, y /en/home/c2101862931 con wait 3000 trajo cero. Las fichas sueltas sí funcionan: formato text con wait 4000 trae la ficha completa (JSON LD con nombre, disponibilidad y usos). Usar fichas, no categorías.
- WebFetch de los subagentes pidió permiso y nadie lo contestó: no sirve en corridas sin Luisa. Frontiers, Dialnet y el repositorio ERA de la U. de Alberta sí abrieron con WebFetch; Crossref no.

## Línea base de productos (28 nov 2026)
- México (18 productos): los tres del laboratorio siguen en venta. surf = hogar-desinfectante (Refill 1 L agotado, las demás presentaciones sí). pet = wayakit-desinfectante-y-limpiador-para-mascotas (Refill 1 L agotado). odor = eliminador-de-olores-de-mascotas (todo disponible). Nuevos del 27 nov con etiqueta Cyber Week 2026: 2-eliminadores-de-olores-750ml y rinde-para-meses-eliminador-de-olores-5l-750ml (paquetes del mismo eliminador; promoción, no entran). Existe kit-de-cuidado-total-... (Kit de Cuidado Total para Mascotas) que el laboratorio no usa en México.
- Arabia: vistos en la portada pet p1003016328, odor p686286976, petkit p2129154417, baby p296131509, cloth p870757635. Fichas leídas y en venta: surf p1630748793 y homekit p76364144; la tienda les dio ligas nuevas con el mismo número (surface-cleaner-and-disinfectant-without-bleach-wayakit y home-cleaning-kit-without-bleach-wayakit), pero la canónica sigue siendo la del laboratorio.

## Revisión antes de subir
- index.html de cada sitio trae en sus datos las ligas de los dos mercados (products.json y business_links.json completos). La app fija el mercado por idioma (MK = "sa" en inglés, "mx" en español) y solo muestra el suyo. Una búsqueda literal de wayakit.mx en el sitio inglés da positivos que no se ven en pantalla. Revisar ligas mostradas, o pedir a Luisa que build.py filtre los datos por mercado.
