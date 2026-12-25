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

## Corrida del 4 dic 2026
- wayakit.sa sin categorías: el sitemap es la vía barata. https://wayakit.sa/sitemap.xml es índice; los productos viven en /ar/sitemap-2.xml (trae ligas /ar y /en, 34 productos en inglés el 4 dic). Tres llamadas sin wait (índice, sitemap-1 de páginas y categorías, sitemap-2 de productos) y queda una para una ficha.
- El 4 dic la tienda cambió el slug de todos los productos del laboratorio (mismo número p...). Actualicé los seis que aparecen en el sitemap. Home Cleaning Kit p76364144 NO aparece en el sitemap, pero su ficha abre, In Stock, y su canonical sigue siendo home-cleaning-kit-no-bleach-5-cleaners-wayakit: se queda igual. Si sigue fuera del sitemap la próxima corrida, leer su ficha otra vez.
- Nombres de Arabia sin confirmar el 4 dic (no alcanzaron las llamadas): leer la próxima corrida las fichas de baby (p296131509, slug nuevo "baby-toy-disinfectant-spray-quick-dry") y pet (p1003016328), que son las que pudieron cambiar de uso declarado.
- Ligas de fuentes y de empresas: revisadas con Apify web-fetch (unos 0.0015 USD por llamada) y Crossref en lote: https://api.crossref.org/works?filter=doi:A,doi:B (formats raw, unwrap). Todas OK el 4 dic.
- business_links mx (hotel, fac, pet) apunta a wayakit.mx/pages/empresas, que es B2B pero en el dominio de Fátima. mx.wayakit.com no tiene páginas de hoteles, facility ni veterinarias. Va a Luisa, no se toca.
- México: mismo catálogo de 18 productos; 14 presentaciones Refill 1 L agotadas (el Eliminador de olores ya tiene Refill).

## Corrida del 11 dic 2026
- Tiendas: mismo método que el 4 dic. wayakit.mx bajó de 18 a 16 productos: salieron los dos paquetes de Cyber Week del eliminador (no estaban en el laboratorio). wayakit.sa: mismos 34 productos en el sitemap, mismas ligas. Home Cleaning Kit p76364144 sigue fuera del sitemap por segunda corrida, pero su ficha abre e In Stock: se queda. Fichas leídas hoy: kit, baby y pet; nombres y usos sin cambio. Todas las fichas de Salla muestran un "0" suelto junto al precio (parece del tema de la tienda, no del producto).
- Refill 1 L agotado en 14 productos de México por tercera corrida, incluidos los dos del laboratorio; el producto sigue en venta en otras presentaciones, así que no cuenta como producto agotado.
- Evidencia publicada: Raspa 2023 [18] en el punto bowl. Verificador independiente: MATCH en ES y EN (texto de PMC guardado en archivo y pasado al subagente; así no necesita WebFetch).
- Los veredictos del 28 nov proponían [18], [19] y [20]. Ahora la siguiente llave libre es [19]: Moreno Montoya pasa a [19], Moreira da Silva a [20], Abdul Bari a [21].
- En espera, no automático: Whitehead 2025 (Frontiers, lavadoras de casa) tiene autores de Reckitt y su discusión recomienda cloro y sanitizantes; no entra sin Luisa.
- Hueco nuevo del Golfo: aire acondicionado y moho (8 menciones de Fátima en 7 días). Buscar fuente abierta revisada por pares para la próxima corrida.
- Crossref por autor (query.author=Vaglenov) no trae artículo de aviones: [16] sigue como congreso.

## Corrida del 18 dic 2026
- Tiendas: wayakit.mx sigue con 16 productos (Refill 1 L agotado en 14, cuarta corrida; no cuenta como producto agotado). wayakit.sa: mismos 34 en el sitemap, mismas ligas. Home Cleaning Kit p76364144 fuera del sitemap por tercera corrida; su ficha abre (formato markdown sin wait; con text y wait 4000 dio 500), In Stock, canonical igual. Su oferta JSON LD apunta a otro slug (home-cleaning-kit-without-bleach-wayakit/p76364144). Se queda. Apify a wayakit.sa: 3 llamadas.
- sa.wayakit.com se rediseñó (Odoo): horeca-industry, transportation-industry y facilitiesmanagement-industry dan 404 real. Nuevas: /industries/aviation, /industries/transportation, /industries/facilities-management (menciona hoteles y restaurantes), /industries/hajj-umrah, /industries/industrial. Cambié hotel y fac a facilities-management y air a transportation (misma página movida). air a /industries/aviation queda como propuesta a Luisa.
- Evidencia publicada: Snyder 2013 [19] en el punto uv. Texto completo del sitio de ARIC con Apify (markdown), guardado y pasado al verificador. Ojo: la extracción convierte "<" en ">" (dice "RLU > 250" y "p>0.001"); por eso la nota de [19] dice "punto de corte de 250 RLU" sin dirección.
- Siguiente llave libre: [20]. Moreno Montoya pasa a [20], Moreira da Silva a [21] y Abdul Bari a [22] si Luisa aprueba.
- Hueco nuevo: termo y botella reutilizable (México 6 menciones, una con 839 likes; Golfo 4). Buscar fuente revisada por pares con texto completo (pulso 16 nov citó Sun 2017, empaque de silicón; LAB-27).

## Corrida del 25 dic 2026
- Tiendas: wayakit.mx sigue con 16 productos; Refill 1 L agotado en 14 (quinta corrida; las otras presentaciones sí hay). wayakit.sa: 34 productos en /ar/sitemap-2.xml, mismas ligas de los seis del laboratorio. Home Cleaning Kit p76364144 fuera del sitemap por cuarta corrida; ficha abre (markdown sin wait), In Stock, canonical igual. Apify a wayakit.sa: 2 llamadas (sitemap-2 directo, sin el índice, y la ficha del kit).
- Lista de ids de Arabia (para comparar la próxima vez): p2129154417 p1914537587 p1166606975 p1630748793 p1879328833 p1247460437 p14017119 p1529501091 p296131509 p505340088 p686286976 p1110995853 p1003016328 p1251072144 p1702543512 p1842484707 p514599430 p870757635 p1430212616 p171653399 p237739371 p2101954417 p419202419 p377741950 p1617428863 p202526585 p94547012 p340443838 p906507656 p1087454608 p938534814 p1652764128 p1369626606 p1328624873.
- Evidencia publicada: Perkins 2020 [20] (Can Vet J, PMC7238483, sin DOI) en el punto platch. Primer verificador: NO MATCH (faltaba la especie, "25% de las respuestas" y la no significancia); frase corregida, segundo verificador nuevo: MATCH en las cuatro partes.
- PDF: el de inglés conservó páginas; en español hoja-de-auditoria-por-turno pasó de 8 a 9 páginas con el texto nuevo, así que se regresaron los PDF de español (git checkout docs/). El kit en español todavía no trae [20]. Propuesta a Luisa: acortar la frase o permitir 9 páginas.
- Siguiente llave libre: [21]. Moreno Montoya pasa a [21], Moreira da Silva a [22] y Abdul Bari a [23] si Luisa aprueba.
- Shell: api.crossref.org y mx.wayakit.com siguen bloqueados (403 del proxy); Apify web-fetch funciona. El PDF de JEH con formato text se pasa de 120 s; con raw da 200.
