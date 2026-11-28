"""Builds the printable PDF kit of both labs from data/*.json.

Usage: python3 source/docs/make_docs.py   (needs google-chrome for printing)
Writes docs/*.pdf in this repository (EN, A4) and in ../lab-lacientificadehigiene (ES, Letter).
Rules: only numbers that exist in data/spots.json or below with their [n] source; no bleach; no medical or food advice.
"""
import base64, json, pathlib, re, subprocess, sys, tempfile, html
here = pathlib.Path(__file__).parent
src = here.parent
repo_en = src.parent
repo_es = repo_en.parent / 'lab-lacientificadehigiene'
SP = json.loads((src/'data/spots.json').read_text(encoding='utf-8'))
SC = json.loads((src/'data/scenes.json').read_text(encoding='utf-8'))
SRC = json.loads((src/'data/sources.json').read_text(encoding='utf-8'))
EXTRA = json.loads((src/'data/extra_points.json').read_text(encoding='utf-8'))

def font(fam, w, f):
    b = base64.b64encode((here/'fonts'/f).read_bytes()).decode()
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
FONTS = ''.join([font('Bricolage',600,'geologica-latin-600-normal.woff2'),font('Bricolage',800,'geologica-latin-800-normal.woff2'),font('Tenor',400,'tenor-sans-latin-400-normal.woff2'),
  font('Caveat',600,'caveat-latin-600-normal.woff2'),font('Plex Mono',400,'ibm-plex-mono-latin-400-normal.woff2'),font('Plex Mono',600,'ibm-plex-mono-latin-600-normal.woff2'),
  font('Plex',400,'geist-sans-latin-400-normal.woff2'),font('Plex',600,'geist-sans-latin-600-normal.woff2'),font('Plex',700,'geist-sans-latin-700-normal.woff2')])

CSS = FONTS + '''
@page{size:%(size)s;margin:0}
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{font-family:'Plex',sans-serif;font-size:9.8pt;line-height:1.4;color:#00425C;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:%(w)s;min-height:calc(%(h)s - 1mm);padding:13mm 15mm 11mm 22mm;page-break-after:always;
 background-image:linear-gradient(rgba(39,181,195,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(39,181,195,.07) 1px,transparent 1px);background-size:6mm 6mm;background-color:#fbfdfc;display:flex;flex-direction:column}
.page:last-child{page-break-after:auto}
.page>*{flex-shrink:0}
.page::before{content:"";position:absolute;left:14mm;top:0;bottom:0;border-left:1.2pt solid rgba(130,185,112,.75)}
.hole{position:absolute;left:5.5mm;width:5mm;height:5mm;border-radius:50%%;background:#e3e9e8;box-shadow:inset 0 1px 2px rgba(0,66,92,.25)}
.hd{display:grid;grid-template-columns:1.6fr 1.3fr .5fr;gap:8mm;border-bottom:1.2pt solid #00425C;padding-bottom:2mm;margin-bottom:5mm}
.hd span{display:block;font-family:'Tenor';font-size:6.4pt;letter-spacing:.14em;text-transform:uppercase;color:#237192}
.hd b{font-size:9pt;font-weight:700}
.tape{display:inline-block;font-family:'Tenor';font-weight:400;font-size:7pt;letter-spacing:.12em;text-transform:uppercase;background:#cfe5c6;color:#00425C;padding:1.2mm 3.4mm;transform:rotate(-1deg);margin-bottom:3mm;align-self:flex-start}
.tape.o{background:#82B970;color:#00303f}.tape.g{background:#cfe5c6;color:#00425C}
h1{font-family:'Bricolage';font-weight:800;font-size:23pt;line-height:1.04;margin:0 0 2.5mm;letter-spacing:-.01em}
h1 em{font-style:normal;color:inherit;background:linear-gradient(transparent 60%%,rgba(130,185,112,.6) 60%%,rgba(130,185,112,.6) 94%%,transparent 94%%);padding:0 .8mm}
h2{font-family:'Bricolage';font-weight:800;font-size:13pt;margin:4.5mm 0 1.8mm;line-height:1.1}
h3{font-size:10.2pt;font-weight:700;margin:0}
p{margin:0 0 2mm}.lead{font-size:11pt;max-width:150mm;margin-bottom:3.5mm}
.small{font-size:8.4pt}.dim{color:#4a6b7a}.mono{font-family:'Plex Mono'}
.hand{font-family:'Caveat';font-weight:600;font-size:15pt;color:#237192;line-height:1.05}
.cap{font-family:'Tenor';font-size:6.6pt;letter-spacing:.13em;text-transform:uppercase;color:#4a6b7a}
sup{font-family:'Plex Mono';font-size:6.6pt;color:#237192;font-weight:600}
table{width:100%%;border-collapse:collapse;background:#fff;font-size:9pt}
th{font-family:'Tenor';font-weight:400;font-size:6.6pt;letter-spacing:.11em;text-transform:uppercase;text-align:left;color:#237192;border-bottom:1.2pt solid #00425C;padding:1.6mm 2mm;background:#eef4f3}
td{border-bottom:.6pt solid #c5d3d3;padding:1.45mm 2mm;vertical-align:top}
td.z{font-weight:700;background:#eef4f3;font-size:8.4pt;letter-spacing:.02em}
td.c,th.c{text-align:center;width:11mm}
.bx{display:inline-block;width:3.6mm;height:3.6mm;border:1pt solid #00425C;border-radius:.6mm;background:#fff;vertical-align:-.6mm}
.card{background:#fff;border:1pt solid #00425C;border-radius:1.6mm;padding:3mm 3.6mm;box-shadow:1.2mm 1.2mm 0 rgba(0,66,92,.1);break-inside:avoid}
.card.o{border-left:2mm solid #82B970}.card.g{border-left:2mm solid #82B970;background:#f3f9f0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}
.stack>*+*{margin-top:3mm}
ol,ul{margin:0 0 2mm;padding-left:5mm}li{margin-bottom:1mm}
.line{display:inline-block;border-bottom:.8pt solid #00425C;min-width:34mm;height:4.2mm;vertical-align:bottom}
.fields{display:flex;flex-wrap:wrap;gap:2mm 7mm;font-size:9pt;margin-bottom:3.5mm}
.pills{display:flex;gap:1.5mm;margin:1.2mm 0}.pills span{font-family:'Plex Mono';font-size:6.6pt;border:.8pt solid #c5d3d3;border-radius:1mm;padding:.4mm 1.6mm;color:#8a9aa0;background:#fff}
.pills span.y{border-color:#82B970;color:#00425C;background:#e6f2e1;font-weight:600}
.lcd{white-space:nowrap;font-family:'Plex Mono';font-weight:600;background:#00303f;color:#7fe3ee;border-radius:1.4mm;padding:1.6mm 3.4mm;font-size:13pt;display:inline-block}
.ft{margin-top:auto;border-top:1.2pt solid #00425C;padding-top:2mm;display:grid;grid-template-columns:1fr auto;gap:6mm;align-items:end}
.ft .src{font-size:6.6pt;line-height:1.32;color:#4a6b7a}
.ft .sig{text-align:right;font-size:7.4pt;white-space:nowrap}.ft .sig b{font-size:8.6pt}
.steps{counter-reset:s;list-style:none;padding:0}.steps li{counter-increment:s;display:grid;grid-template-columns:7mm 1fr;gap:2mm;margin-bottom:2mm}
.steps li::before{content:counter(s);font-family:'Plex Mono';font-weight:600;font-size:8pt;background:#00425C;color:#fff;border-radius:1mm;height:5.2mm;display:flex;align-items:center;justify-content:center}
'''

def cite(text):
    return re.sub(r' ?\[(\d+)\]', lambda m: f'<sup>[{m.group(1)}]</sup>', html.escape(text, quote=False))
def refs_used(body):
    return sorted({int(n) for n in re.findall(r'<sup>\[(\d+)\]</sup>', body)})
def short(n):
    t = SRC[str(n)]['t']
    return t if len(t) < 190 else t[:187].rsplit(' ', 1)[0] + '…'

T = {
 'es': dict(lang='es', size='Letter', w='215.9mm', h='279.4mm', pub='La Científica de Higiene', dr='Dra. Luisa Javier', proj='Proyecto', entry='Entrada', pg='Página',
   lab='lab.lacientificadehigiene.com', sub='Suscríbete gratis: lacientificadehigiene.com', srcs='Fuentes', rec='Registró', own='Regla práctica de la Dra. Luisa Javier, no un estudio.',
   org='estudio de una organización, no de revista', conf='prueba de laboratorio presentada en congreso, sin publicación revisada', fq={'d':'Cada día','w':'Cada semana','m':'Cada mes'},
   wet='Húmedo', dark='Oscuro', hands='Muchas manos', info='Información general sobre limpieza e higiene. No es consejo médico.'),
 'en': dict(lang='en', size='A4', w='210mm', h='297mm', pub='The Hygiene Scientist', dr='Dr. Luisa Javier', proj='Project', entry='Entry', pg='Page',
   lab='lab.thehygienescientist.com', sub='Subscribe free: thehygienescientist.com', srcs='Sources', rec='Recorded by', own='Rule of thumb by Dr. Luisa Javier, not a study.',
   org='organization study, not a journal', conf='lab test presented at a conference, not peer reviewed', fq={'d':'Every day','w':'Every week','m':'Every month'},
   wet='Wet', dark='Dark', hands='Many hands', info='General information about cleaning and hygiene. Not medical advice.')}

def page(t, entry, n, total, body):
    used = refs_used(body)
    src_html = ''
    if used:
        items = []
        for k in used:
            kind = SRC[str(k)]['k']; note = f" ({t[kind]})" if kind in ('org', 'conf') else ''
            items.append(f"<b>[{k}]</b> {html.escape(short(k))}{note}")
        src_html = f"<span class='cap'>{t['srcs']}</span><br>" + ' '.join(items)
    return f'''<section class="page"><i class="hole" style="top:42mm"></i><i class="hole" style="top:50%"></i><i class="hole" style="bottom:42mm"></i>
<div class="hd"><div><span>{t['proj']}</span><b>{t['pub']} · Lab</b></div><div><span>{t['entry']}</span><b>{entry}</b></div><div><span>{t['pg']}</span><b>{n} / {total}</b></div></div>
{body}
<div class="ft"><div class="src">{src_html}{'<br>' if src_html else ''}{t['info']}</div><div class="sig"><span class="cap">{t['rec']}</span><br><b>{t['dr']}</b><br>{t['lab']}<br>{t['sub']}</div></div></section>'''

def tx(id, t): return SP[id][t['lang']]
def pills(id, t):
    a = SP[id]['t']; return '<div class="pills">' + ''.join(f"<span class='{'y' if a[i] else ''}'>{'+' if a[i] else '·'} {t[k]}</span>" for i, k in enumerate(('wet','dark','hands'))) + '</div>'
BX = '<i class="bx"></i>'
def L(t, es, en): return es if t['lang'] == 'es' else en

# ------------- content authored for the kit (no numbers here without a source) -------------
DONE = {  # how you can tell it was done
 'holder': ('El fondo del vaso no tiene película y está seco.', 'The bottom of the cup has no film and is dry.'),
 'faucet': ('La base y la parte de atrás se sienten lisas y están secas.', 'The base and the back feel smooth and are dry.'),
 'shower': ('Los orificios se ven libres por dentro. Fecha del último cambio anotada.', 'The nozzles look clear inside. Date of the last replacement written down.'),
 'switch': ('Sin marcas de dedos. Seco, nunca mojado.', 'No finger marks. Dry, never wet.'),
 'drawer': ('El hueco de atrás se siente limpio al tacto. El cajón se queda abierto.', 'The chamber behind feels clean to the touch. The drawer stays open.'),
 'seal': ('El pliegue de abajo está seco y sin película. La puerta se queda abierta.', 'The lower fold is dry with no film. The door stays open.'),
 'bowl': ('El fondo no se siente resbaloso al pasar el dedo. Seco por completo.', 'The base does not feel slippery under a fingertip. Fully dry.'),
 'toys': ('Secos por completo antes de regresarlos.', 'Fully dry before they go back.')}
ZONES = [(('Baño','Bathroom'), ['holder','faucet','shower','switch']), (('Lavandería','Laundry'), ['drawer','seal']), (('Rincón de la mascota','Pet corner'), ['bowl','toys'])]

def doc_handover(t):
    rows = ''
    for z, ids in ZONES:
        rows += f"<tr><td class='z' colspan='5'>{L(t,*z)}</td></tr>"
        for id in ids:
            rows += f"<tr><td><b>{html.escape(tx(id,t)['n'])}</b></td><td>{html.escape(tx(id,t)['d'])}</td><td>{L(t,*DONE[id])}</td><td>{t['fq'][SP[id]['fq']]}</td><td class='c'>{BX}</td></tr>"
    xrows = ''
    for name in EXTRA[t['lang']][:4]:
        xrows += f"<tr><td><b>{html.escape(name)}</b></td><td>{L(t,'Trapo apenas húmedo, de su propia zona. Seca al final.','A barely damp cloth from its own zone. Dry at the end.')}</td><td>{L(t,'Sin marcas de dedos y seco.','No finger marks, and dry.')}</td><td>{t['fq']['w']}</td><td class='c'>{BX}</td></tr>"
    thead = f"""<tr><th style="width:27mm">{L(t,'Punto','Spot')}</th><th>{L(t,'Qué hacer','What to do')}</th><th>{L(t,'Cómo se nota que quedó','How you can tell it is done')}</th><th style="width:19mm">{L(t,'Cada cuánto','How often')}</th><th class="c">{L(t,'Hecho','Done')}</th></tr>"""
    b = f'''<span class="tape">{L(t,'Laboratorio en casa · Hoja 01','Home Lab · Sheet 01')}</span>
<h1>{L(t,'Hoja para quien <em>limpia en tu casa</em>','Sheet for whoever <em>cleans your home</em>')}</h1>
<p class="lead">{L(t,'Los puntos donde mirar no alcanza, escritos para entregarse. Cada renglón dice qué hacer y cómo se nota que quedó hecho, para que nadie tenga que adivinar.','The spots where looking is not enough, written to be handed over. Each row says what to do and how you can tell it was done, so nobody has to guess.')}</p>
<div class="fields"><span>{L(t,'Semana del','Week of')} <i class="line"></i></span><span>{L(t,'Hecho por','Done by')} <i class="line"></i></span></div>
<table>{thead}{rows}</table>
<p class="small dim" style="margin-top:2mm">{L(t,'Las frecuencias son mi regla práctica, no vienen de un estudio. Ajústalas a tu casa.','The frequencies are my rule of thumb, they do not come from a study. Adjust them to your home.')}</p>'''
    b2 = f'''<span class="tape o">{L(t,'Acuerdos de la casa','House agreements')}</span>
<h1>{L(t,'Tres acuerdos y <em>un permiso</em>','Three agreements and <em>one permission</em>')}</h1>
<div class="grid3" style="margin:3mm 0 4mm">
<div class="card o"><h3>{L(t,'Un trapo por zona','One cloth per zone')}</h3><p class="small">{cite(L(t,'Los trapos del baño nunca salen del baño. En un hotel, varias superficies tuvieron conteos más altos después de limpiar que antes, y los autores apuntan a trapos contaminados [15]. Un color por zona ayuda a verlo de lejos.','Bathroom cloths never leave the bathroom. In a hotel, several surfaces had higher counts after cleaning than before, and the authors point to contaminated cloths [15]. One color per zone helps you see it from a distance.'))}</p></div>
<div class="card o"><h3>{L(t,'Secar al final','Dry at the end')}</h3><p class="small">{L(t,'Lo que se queda mojado vuelve a ensuciarse por dentro. Cada punto de esta hoja termina seco. Es mi regla práctica.','What stays wet gets dirty again from the inside. Every spot on this sheet ends dry. This is my rule of thumb.')}</p></div>
<div class="card o"><h3>{L(t,'Abierto lo que guarda agua','Open what holds water')}</h3><p class="small">{cite(L(t,'Puerta de la lavadora y cajón del detergente se quedan abiertos. La parte baja del empaque, donde se junta el agua, tenía unas 280 veces más bacterias que la parte alta [12].','The washer door and the detergent drawer stay open. The bottom of the seal, where water pools, carried about 280 times more bacteria than the top [12].'))}</p></div></div>
<h2>{L(t,'Lo que tocan todos','What everyone touches')}</h2><table>{thead}{xrows}</table>
<div class="card g" style="margin-top:4mm"><span class="cap">{L(t,'El permiso: esto se puede soltar','The permission: this you can let go')}</span><p style="margin-top:1.5mm">{L(t,'Superficies secas, abiertas y a la vista: mesas, repisas, espejos. Si no es húmeda, no está escondida y no la tocan muchas manos, mirar basta. No hace falta otra rutina para eso. Es mi regla práctica, no un estudio.','Dry, open surfaces in plain sight: tables, shelves, mirrors. If it is not wet, not hidden and not touched by many hands, looking is enough. No extra routine is needed for that. This is my rule of thumb, not a study.')}</p></div>
<h2>{L(t,'Cómo hablarlo','How to talk about it')}</h2>
<p>{L(t,'Esta hoja mide la rutina, no a la persona. Recórranla juntos la primera vez, punto por punto, y pregunta qué renglón no se entiende o no cabe en el tiempo. Lo que no quepa, se quita de la lista: mejor ocho puntos que sí se hacen que veinte que nadie alcanza.','This sheet measures the routine, not the person. Walk through it together the first time, spot by spot, and ask which row is unclear or does not fit in the time. Whatever does not fit comes off the list: eight spots that get done beat twenty nobody reaches.')}</p>'''
    b3 = f'''<span class="tape g">{L(t,'La evidencia','The evidence')}</span>
<h1>{L(t,'Por qué <em>estos puntos</em>','Why <em>these spots</em>')}</h1>
<p class="lead">{L(t,'Cada punto de la hoja está ahí por algo que alguien midió. Aquí está el dato y su fuente, para quien quiera revisarlo.','Every spot on the sheet is there because of something someone measured. Here is the number and its source, for anyone who wants to check it.')}</p>
<table><tr><th style="width:38mm">{L(t,'Punto','Spot')}</th><th>{L(t,'Lo que se midió','What was measured')}</th></tr>{''.join(f"<tr><td><b>{html.escape(tx(i,t)['n'])}</b></td><td>{cite(tx(i,t)['f'])}</td></tr>" for i in ['holder','faucet','switch','drawer','seal','shower','bowl','toys'])}</table>
'''
    return L(t,'hoja-para-quien-limpia-en-tu-casa','sheet-for-whoever-cleans-your-home'), L(t,'H01 · Hoja de entrega','H01 · Handover sheet'), [b, b2, b3]

def doc_calendar(t):
    home = SC['home']['spots']
    def col(f):
        ids = [i for i in home if SP[i]['fq'] == f]
        return f"<div class='card'><span class='cap'>{t['fq'][f]}</span>" + ''.join(f"<p style='margin:1.4mm 0 0'><b>{html.escape(tx(i,t)['n'])}</b> <span class='mono small dim'>{SP[i]['min']} min</span></p>" for i in ids) + "</div>"
    wk = [i for i in home if SP[i]['fq'] == 'w']; tot = sum(SP[i]['min'] for i in wk)
    head = ''.join(f"<th class='c'>{L(t,'Sem','Wk')} {n}</th>" for n in range(1,5))
    rows = ''.join(f"<tr><td><b>{html.escape(tx(i,t)['n'])}</b></td>" + f"<td class='c'>{BX}</td>"*4 + "</tr>" for i in wk)
    days = L(t,'L M M J V S D','M T W T F S S').split()
    daily = [i for i in home if SP[i]['fq'] == 'd']
    drows = ''.join(f"<tr><td><b>{html.escape(tx(i,t)['n'])}</b></td>" + ''.join("<td class='c' style='width:auto;white-space:nowrap'>" + ' '.join(f"<i class='bx' style='width:3mm;height:3mm'></i>" for _ in days) + "</td>" for _ in range(4)) + "</tr>" for i in daily)
    mon = [i for i in home if SP[i]['fq'] == 'm']
    mrows = ''.join(f"<tr><td><b>{html.escape(tx(i,t)['n'])}</b></td><td>{html.escape(tx(i,t)['d'])}</td><td class='c'>{BX}</td></tr>" for i in mon)
    b = f'''<span class="tape">{L(t,'Laboratorio en casa · Hoja 02','Home Lab · Sheet 02')}</span>
<h1>{L(t,'El mes en <em>una página</em>','The month on <em>one page</em>')}</h1>
<p class="lead">{L(t,f'Para pegar en la lavandería. Lo de cada semana suma unos {tot} minutos entre todos los puntos; lo diario toma dos. Minutos estimados por mí, no medidos en un estudio.',f'To stick up in the laundry room. The weekly spots add up to about {tot} minutes in total; the daily one takes two. Minutes estimated by me, not measured in a study.')}</p>
<div class="fields"><span>{L(t,'Mes','Month')} <i class="line"></i></span></div>
<h2>{t['fq']['d']}</h2><table><tr><th>{L(t,'Punto','Spot')}</th>{head}</tr>{drows}</table>
<p class="small dim">{L(t,'Siete casillas por semana: ','Seven boxes per week: ')}{' '.join(days)}</p>
<h2>{t['fq']['w']}</h2><table><tr><th>{L(t,'Punto','Spot')}</th>{head}</tr>{rows}<tr><td><b>{L(t,'Lo que tocan todos: manijas, llaves, barandal','What everyone touches: handles, faucets, handrail')}</b></td>{("<td class='c'>"+BX+"</td>")*4}</tr></table>
<h2>{t['fq']['m']}</h2><table><tr><th style="width:38mm">{L(t,'Punto','Spot')}</th><th>{L(t,'Qué hacer','What to do')}</th><th class="c">{L(t,'Hecho','Done')}</th></tr>{mrows}<tr><td><b>{L(t,'Ronda de 10 marcas','10 mark round')}</b></td><td>{L(t,'Opcional. Diez marcas UV antes de limpiar y luz UV después. Usa la hoja 04.','Optional. Ten UV marks before cleaning and a UV light after. Use sheet 04.')}</td><td class="c">{BX}</td></tr></table>
<p class="hand" style="margin-top:4mm">{L(t,'Si una semana no se pudo, no pasa nada. Se retoma la siguiente.','If a week did not happen, that is fine. Pick it up the next one.')}</p>'''
    return L(t,'calendario-del-mes','the-month-on-one-page'), L(t,'H02 · Calendario','H02 · Calendar'), [b]

def doc_zones(t):
    pages = []
    for n, (z, ids) in enumerate([(('Baño','Bathroom'), ['holder','faucet','shower']), ZONES[1], (('Mascota y apagadores','Pets and light switches'), ['bowl','toys','switch'])]):
        cards = ''.join(f'''<div class="card o"><div style="display:flex;justify-content:space-between;gap:4mm;align-items:baseline"><h3>{html.escape(tx(i,t)['n'])}</h3><span class="cap">{t['fq'][SP[i]['fq']]} · {SP[i]['min']} min</span></div>{pills(i,t)}
<p><span class="cap">{L(t,'Hallazgo','Finding')}</span><br>{cite(tx(i,t)['f'])}</p><p style="margin:0"><span class="cap">{L(t,'Protocolo','Protocol')}</span><br>{html.escape(tx(i,t)['d'])}</p></div>''' for i in ids)
        intro = f'''<span class="tape">{L(t,'Laboratorio en casa · Hoja 03','Home Lab · Sheet 03')}</span><h1>{L(t,'Guía por zona: <em>','Zone guide: <em>')}{L(t,*z).lower()}</em></h1>'''
        if n == 0:
            intro += f'''<p class="lead">{L(t,'En cada punto, tres preguntas: si está húmedo, si está oscuro o escondido, si lo tocan muchas manos. Con dos respuestas que sí, tus ojos no alcanzan y toca revisar con el tacto o desarmar.','At each spot, three questions: is it wet, is it dark or hidden, do many hands touch it. With two yes answers, your eyes are not enough and it is time to check by touch or take it apart.')} <span class="small dim">{t['own']}</span></p>'''
        extra = ''
        if n == 1:
            extra = f'''<div class="card g" style="margin-top:3.5mm"><span class="cap">{L(t,'Si la ropa sigue oliendo','If the clothes still smell')}</span><p style="margin-top:1.5mm">{L(t,'Empieza por el empaque y el cajón antes de cambiar de detergente. Son los dos lugares donde el agua se queda. Mira, talla, seca y deja abierto.','Start with the seal and the drawer before you change detergent. They are the two places where water stays. Look, scrub, dry and leave open.')}</p></div>'''
        if n == 2:
            extra = f'''<div class="card g" style="margin-top:3.5mm"><span class="cap">{L(t,'La prueba del dedo','The fingertip test')}</span><p style="margin-top:1.5mm">{L(t,'Pasa la yema por el fondo del plato. Si resbala, casi siempre es biopelícula: una capa viva que se pega a la superficie y que un enjuague no quita. Se quita tallando, con agua caliente y jabón, y secando por completo.','Run a fingertip along the base of the bowl. If it slides, it is usually biofilm: a living layer that sticks to the surface and that a rinse does not remove. It comes off by scrubbing, with hot soapy water, and drying fully.')}</p></div>'''
        pages.append(intro + f'<div class="stack">{cards}</div>' + extra + f'<p class="small dim" style="margin-top:3mm">{L(t,"Frecuencias y minutos: mi regla práctica, no un estudio.","Frequencies and minutes: my rule of thumb, not a study.")}</p>')
    return L(t,'guia-por-zona','zone-guide'), L(t,'H03 · Guía por zona','H03 · Zone guide'), pages

def round_scale(t):
    X = lambda v: 20 + v * 4.6
    s = '<svg viewBox="0 0 500 78" style="width:100%;margin:2mm 0">'
    for v in range(0, 101, 5): s += f'<line x1="{X(v)}" y1="{30 if v%10 else 24}" x2="{X(v)}" y2="40" stroke="#00425C" stroke-width="{1 if v%10 else 1.6}"/>'
    s += '<line x1="20" y1="40" x2="480" y2="40" stroke="#00425C" stroke-width="2"/>'
    for v in (48, 61, 77, 89): s += f'<path d="M{X(v)} 43l-5 9h10z" fill="#237192"/><text x="{X(v)}" y="66" text-anchor="middle" font-family="Plex Mono" font-size="11" font-weight="600" fill="#237192">{v}%</text>'
    s += f'<text x="20" y="66" text-anchor="middle" font-family="Plex Mono" font-size="9">0</text><text x="480" y="66" text-anchor="middle" font-family="Plex Mono" font-size="9">100</text><text x="20" y="14" font-family="Caveat" font-size="15" fill="#237192">{L(t,"marca aquí tu resultado ↓","mark your result here ↓")}</text></svg>'
    return s
def bench(t):
    return cite(L(t,'48% y 77%: 36 hospitales, antes y después de medir y dar retroalimentación al equipo [8]. 61% y 89%: hospitales de Iowa, al inicio y los 22 de 56 que completaron el programa [10]. Son referencias de hospitales. Sirven para ubicarte, no para calificarte.','48% and 77%: 36 hospitals, before and after measuring and giving the team feedback [8]. 61% and 89%: Iowa hospitals, at the start and the 22 of 56 that completed the program [10]. These are hospital benchmarks. They help you place yourself, not grade you.'))

def doc_home_round(t):
    pts = [tx(i,t)['n'] for i in SC['home']['spots'] if i != 'shower'] + EXTRA[t['lang']][:3]
    rows = ''.join(f"<tr><td class='c mono'>{n+1}</td><td><b>{html.escape(p)}</b></td>" + f"<td class='c'>{BX}</td>"*4 + "</tr>" for n, p in enumerate(pts[:10]))
    b = f'''<span class="tape">{L(t,'Laboratorio en casa · Hoja 04','Home Lab · Sheet 04')}</span>
<h1>{L(t,'La ronda de <em>10 marcas</em> en casa','The <em>10 mark</em> round at home')}</h1>
<p class="lead">{cite(L(t,'Es el método con el que 36 hospitales pasaron de 48% a 77% de superficies limpiadas: marcar sin que se vea, limpiar como siempre y revisar con luz [8]. En casa sirve para saber si la rutina llega a donde crees.','It is the method that took 36 hospitals from 48% to 77% of surfaces cleaned: mark without it showing, clean as usual and check with a light [8]. At home it tells you whether the routine reaches where you think it does.'))}</p>
<div class="grid2"><div class="card"><span class="cap">{L(t,'Necesitas','You need')}</span><ul style="margin-top:1.5mm"><li>{L(t,'Un marcador UV invisible','An invisible UV marker')}</li><li>{L(t,'Una lámpara UV pequeña','A small UV light')}</li><li>{L(t,'Esta hoja','This sheet')}</li></ul></div>
<div class="card o"><span class="cap">{L(t,'Antes de empezar','Before you start')}</span><p style="margin-top:1.5mm">{L(t,'Avísale a quien limpia. Se mide la rutina, no a la persona. Si limpias tú, mídete tú primero.','Tell whoever cleans. You are measuring the routine, not the person. If you clean, measure yourself first.')}</p></div></div>
<h2>{L(t,'Protocolo','Protocol')}</h2><ol class="steps"><li>{L(t,'Antes de la limpieza, pon una marca pequeña en cada punto de la tabla.','Before cleaning, place a small mark on each spot in the table.')}</li><li>{L(t,'Después, revisa con la luz UV. Marca borrada quiere decir que ahí sí pasó el trapo.','Afterwards, check with the UV light. A mark that is gone means the cloth did pass there.')}</li><li>{L(t,'Cuenta las borradas, divide entre las puestas y multiplica por 100.','Count the ones removed, divide by the ones placed and multiply by 100.')}</li><li>{L(t,'Revisen juntos el resultado y repitan la siguiente semana.','Review the result together and repeat next week.')}</li></ol>
<div class="card g" style="margin-top:4mm"><span class="cap">{L(t,'Cómo leer el resultado','How to read the result')}</span><p style="margin-top:1.5mm">{L(t,'Un resultado bajo la primera vez es normal y es buena noticia: ya sabes a dónde no llega la rutina. Elige dos puntos para la semana siguiente, no todos.','A low result the first time is normal and it is good news: now you know where the routine does not reach. Pick two spots for the following week, not all of them.')} <span class="small dim">{t['own']}</span></p></div>@@SPLIT@@<span class="tape o">{L(t,'Hoja de registro','Record sheet')}</span><h1>{L(t,'Cuatro semanas, <em>diez marcas</em>','Four weeks, <em>ten marks</em>')}</h1><div class="fields"><span>{L(t,'Mes','Month')} <i class="line"></i></span></div>
<table><tr><th class="c">#</th><th>{L(t,'Punto con marca','Marked spot')}</th>{''.join(f"<th class='c'>{L(t,'Sem','Wk')} {n}</th>" for n in range(1,5))}</tr>{rows}
<tr><td></td><td><b>{L(t,'Borradas ÷ puestas × 100','Removed ÷ placed × 100')}</b></td>{"<td class='c mono'>__%</td>"*4}</tr></table>
<p class="small dim" style="margin-top:1.5mm">{L(t,'Marca la casilla si la marca se borró. El marcador muestra si se limpió, no qué quedó en la superficie.','Tick the box if the mark was removed. The marker shows whether it was cleaned, not what was left on the surface.')}</p>
{round_scale(t)}<p class="small dim">{bench(t)}</p>'''
    return L(t,'ronda-de-10-marcas-en-casa','10-mark-round-at-home'), L(t,'H04 · Ronda en casa','H04 · Home round'), b.split('@@SPLIT@@')

SECT = ['hotel','air','fac','pet']
POINTS = {  # points you can mark, per sector (names only, no claims)
 'hotel': (['Apagador de la entrada','Superficie del buró','Interruptor de la lámpara de cama','Teléfono del cuarto','Manija interior de la puerta','Manija de la puerta del baño','Llave del lavabo','Botón o palanca del inodoro','Jaladera del clóset','Asiento del inodoro'],
           ['Entry light switch','Nightstand surface','Bedside lamp switch','Room phone','Inside door handle','Bathroom door handle','Sink faucet handle','Toilet button or lever','Closet pull','Toilet seat']),
 'air': (['Descansabrazos','Mesita, cara superior','Seguro de la mesita','Borde de la bolsa del asiento','Hebilla del cinturón','Botones de llamada y de luz','Persiana de la ventana','Botón del inodoro','Seguro de la puerta del baño','Llave del lavabo del baño'],
         ['Armrest','Tray table, top face','Tray table latch','Seat pocket edge','Seat belt buckle','Call and light buttons','Window shade','Lavatory flush button','Lavatory door lock','Lavatory faucet']),
 'fac': (['Manija de la entrada principal','Manija de la sala de juntas','Botones del elevador','Barandal o pasamanos','Apagador principal','Teléfono compartido','Botones de la impresora compartida','Manija de la puerta del baño','Llave del lavabo','Asiento del inodoro'],
         ['Main entrance handle','Meeting room handle','Elevator buttons','Handrail','Main light switch','Shared phone','Shared printer buttons','Restroom door handle','Sink faucet handle','Toilet seat']),
 'pet': (['Pestillo de jaula o corral','Manija de la puerta de recepción','Mostrador de recepción','Mesa de grooming o de exploración','Báscula','Llave de la tina de baño','Manija del área de juego','Manija del cuarto de baño de animales','Apagador principal','Llave del lavabo del personal'],
         ['Kennel or pen latch','Reception door handle','Reception counter','Grooming or exam table','Scale','Wash tub faucet','Play area handle','Animal wash room handle','Main light switch','Staff sink faucet'])}
def doc_audit(t):
    pages = []
    for s in SECT:
        sc = SC[s]; ids = [i for i in sc['spots'] if i != 'uv']
        pts = POINTS[s][0 if t['lang']=='es' else 1]
        rows = ''.join(f"<tr><td class='c mono'>{n+1}</td><td><b>{html.escape(p)}</b></td><td class='c'>{BX}</td><td class='c'>{BX}</td><td></td></tr>" for n, p in enumerate(pts))
        why = ''.join(f"<tr><td><b>{html.escape(tx(i,t)['n'])}</b></td><td>{cite(tx(i,t)['f'])}</td><td>{html.escape(tx(i,t)['d'])}</td></tr>" for i in ids)
        name = sc['name'][0 if t['lang']=='es' else 1]
        pages.extend((f'''<span class="tape">{L(t,'Laboratorio de campo · Hoja 01','Field Lab · Sheet 01')} · {html.escape(name)}</span>
<h1>{L(t,'Auditoría por turno: <em>','Shift audit: <em>')}{html.escape(name.lower())}</em></h1>
<div class="fields"><span>{L(t,'Sitio','Site')} <i class="line"></i></span><span>{L(t,'Fecha','Date')} <i class="line" style="min-width:24mm"></i></span><span>{L(t,'Turno','Shift')} <i class="line" style="min-width:20mm"></i></span><span>{L(t,'Auditó','Audited by')} <i class="line"></i></span></div>
<p class="small">{L(t,'Antes del turno: una marca UV invisible en cada punto, puesta por alguien que no limpia. Al terminar: revisa con luz UV. Marca borrada es punto limpiado. Ajusta los puntos a tu operación y mantenlos fijos para poder comparar.','Before the shift: one invisible UV mark on each point, placed by someone who does not clean. After: check with a UV light. A mark that is gone is a point cleaned. Adjust the points to your operation and keep them fixed so you can compare.')}</p>
<table><tr><th class="c">#</th><th>{L(t,'Punto','Point')}</th><th class="c" style="width:17mm">{L(t,'Marca puesta','Mark placed')}</th><th class="c" style="width:17mm">{L(t,'Borrada','Removed')}</th><th style="width:52mm">{L(t,'Nota','Note')}</th></tr>{rows}</table>
<div style="display:flex;gap:5mm;align-items:center;margin:3mm 0 0"><span class="lcd">___ %</span><p style="margin:0"><b>{L(t,'Resultado: borradas ÷ puestas × 100.','Result: removed ÷ placed × 100.')}</b> {L(t,'Compártelo con el equipo el mismo día. La retroalimentación fue lo que movió los números en los estudios.','Share it with the team the same day. Feedback was what moved the numbers in the studies.')}</p></div>
{round_scale(t)}<p class="small dim">{bench(t)}</p>
@@SPLIT@@<span class="tape g">{html.escape(name)} · {L(t,'La evidencia','The evidence')}</span><h1>{L(t,'Por qué <em>estos puntos</em>','Why <em>these points</em>')}</h1>
<ol class="steps"><li>{L(t,'Antes del turno, pon 10 marcas UV invisibles en puntos de alto contacto.','Before the shift, place 10 invisible UV marks on high touch points.')}</li><li>{L(t,'Al terminar, revisa con luz UV. Marca borrada es punto limpiado.','After, check with a UV light. A mark that is gone is a point cleaned.')}</li><li>{L(t,'Calcula: marcas borradas entre marcas puestas, por 100.','Calculate: marks removed divided by marks placed, times 100.')}</li><li>{L(t,'Comparte el resultado con el equipo el mismo día.','Share the result with the team the same day.')}</li></ol>
<table><tr><th style="width:34mm">{L(t,'Punto','Point')}</th><th>{L(t,'Lo que se midió','What was measured')}</th><th style="width:50mm">{L(t,'Qué pedir','What to ask for')}</th></tr>{why}</table>
<h2>{L(t,'Acuerdos con el equipo','Agreements with the team')}</h2><div class="card">{"".join('<div style="border-bottom:.6pt solid #c5d3d3;height:8mm"></div>' for _ in range(4))}<p class="small dim" style="margin:2mm 0 0">{L(t,'Qué dos puntos se corrigen primero, quién y para cuándo.','Which two points get fixed first, by whom and by when.')}</p></div>
<p class="small dim" style="margin-top:3mm">{L(t,'El marcador muestra si se limpió, no qué quedó en la superficie. Para eso están el ATP y el cultivo: mira la hoja 03.','The marker shows whether it was cleaned, not what was left on the surface. ATP and culture are for that: see sheet 03.')}</p>''').split('@@SPLIT@@'))
    return L(t,'hoja-de-auditoria-por-turno','shift-audit-sheet'), L(t,'F01 · Auditoría por turno','F01 · Shift audit'), pages

def doc_log(t):
    rows = ("<tr>" + "<td style='height:6.6mm'></td>"*6 + f"<td class='c'>{BX}</td></tr>") * 21
    X = lambda d: 34 + d * 14.6; Y = lambda v: 150 - v * 1.3
    g = '<svg viewBox="0 0 500 172" style="width:100%;background:#fff;border:1pt solid #00425C;border-radius:1.6mm">'
    for v in range(0, 101, 10): g += f'<line x1="34" y1="{Y(v)}" x2="486" y2="{Y(v)}" stroke="#c5d3d3" stroke-width=".6"/><text x="28" y="{Y(v)+3}" text-anchor="end" font-family="Plex Mono" font-size="7.5">{v}</text>'
    for d in range(1, 32): g += f'<line x1="{X(d-1)}" y1="{Y(0)}" x2="{X(d-1)}" y2="{Y(100)}" stroke="#e3e9e8" stroke-width=".5"/><text x="{X(d-1)}" y="162" text-anchor="middle" font-family="Plex Mono" font-size="6.5">{d}</text>'
    for v, lab in ((48, '48%'), (77, '77%')): g += f'<line x1="34" y1="{Y(v)}" x2="486" y2="{Y(v)}" stroke="#237192" stroke-width="1" stroke-dasharray="4 3"/><text x="484" y="{Y(v)-3}" text-anchor="end" font-family="Plex Mono" font-size="7.5" font-weight="600" fill="#237192">{lab}</text>'
    g += '</svg>'
    b = f'''<span class="tape">{L(t,'Laboratorio de campo · Hoja 02','Field Lab · Sheet 02')}</span>
<h1>{L(t,'Bitácora <em>del mes</em>','The <em>monthly</em> log')}</h1>
<p class="lead">{L(t,'Un renglón por ronda. Lo que le enseñas a un cliente o a un auditor es esta hoja: el porcentaje de marcas borradas por turno, con fecha.','One row per round. What you show a client or an auditor is this sheet: the share of marks removed per shift, dated.')}</p>
<div class="fields"><span>{L(t,'Sitio','Site')} <i class="line"></i></span><span>{L(t,'Mes','Month')} <i class="line"></i></span><span>{L(t,'Responsable','Owner')} <i class="line"></i></span></div>
<table><tr><th style="width:20mm">{L(t,'Fecha','Date')}</th><th style="width:18mm">{L(t,'Turno','Shift')}</th><th>{L(t,'Área','Area')}</th><th style="width:17mm">{L(t,'Puestas','Placed')}</th><th style="width:17mm">{L(t,'Borradas','Removed')}</th><th style="width:14mm">%</th><th class="c" style="width:24mm">{L(t,'Compartido con el equipo','Shared with the team')}</th></tr>{rows}</table>
@@SPLIT@@<span class="tape o">{L(t,'Tendencia','Trend')}</span><h1>{L(t,'Un punto <em>por día</em>','One dot <em>per day</em>')}</h1><p class="lead">{L(t,'Pon un punto con el porcentaje de cada día y únelos. Lo que importa es hacia dónde va la línea, más que un día suelto.','Put a dot with the percentage of each day and join them. What matters is where the line is heading, more than any single day.')}</p>{g}
<p class="small dim" style="margin-top:1.5mm">{cite(L(t,'Líneas punteadas: 48% y 77%, 36 hospitales antes y después de medir y dar retroalimentación [8]. Son referencias de hospitales, no una meta para tu sector. Tu primera semana es tu línea base.','Dashed lines: 48% and 77%, 36 hospitals before and after measuring and giving feedback [8]. These are hospital benchmarks, not a target for your sector. Your first week is your baseline.'))}</p>'''
    return L(t,'bitacora-del-mes','monthly-log'), L(t,'F02 · Bitácora','F02 · Log'), b.split('@@SPLIT@@')

def doc_ladder(t):
    M = [
     (L(t,'1 · Vista','1 · Eye'), L(t,'Suciedad visible, orden, manchas.','Visible soil, order, stains.'),
      L(t,'No ve residuo ni microbios. En cuatro hospitales, más de 3,000 evaluaciones mostraron que mirar no es un indicador confiable de limpieza [6]. En otro, de 100 superficies ya limpiadas, la vista marcó 18 como inaceptables y la prueba ATP 76 [7].','It does not see residue or microbes. In four hospitals, more than 3,000 assessments showed that looking is not a reliable indicator of cleanliness [6]. In another, out of 100 surfaces already cleaned, the eye flagged 18 as unacceptable and the ATP test 76 [7].'),
      L(t,'Al momento. Sirve como primer filtro y para lo seco, abierto y a la vista.','Right away. Useful as a first filter and for what is dry, open and in plain sight.')),
     (L(t,'2 · Marcador UV','2 · UV marker'), L(t,'Si el trapo pasó por ese punto.','Whether the cloth passed over that point.'),
      L(t,'No dice qué quedó en la superficie. Con este método, 36 hospitales pasaron de 48% a 77% de superficies limpiadas al medir y dar retroalimentación [8].','It does not say what was left on the surface. With this method, 36 hospitals went from 48% to 77% of surfaces cleaned once they measured and gave feedback [8].'),
      L(t,'El mismo turno. Es el paso que casi no cuesta y el que más rápido cambia la rutina.','The same shift. It is the step that costs almost nothing and changes the routine fastest.')),
     (L(t,'3 · ATP','3 · ATP'), L(t,'Residuo orgánico en la superficie.','Organic residue on the surface.'),
      L(t,'No cuenta microbios. Un estudio en hoteles no encontró correlación entre ATP y los conteos microbianos [15].','It does not count microbes. A hotel study found no correlation between ATP and microbial counts [15].'),
      L(t,'En segundos. Úsalo en puntos fijos para comparar antes y después, no como veredicto.','In seconds. Use it at fixed points to compare before and after, not as a verdict.')),
     (L(t,'4 · Cultivo','4 · Culture'), L(t,'Microbios vivos que crecen en el laboratorio.','Living microbes that grow in the lab.'),
      L(t,'No da respuesta el mismo día y solo habla del punto muestreado.','It gives no answer the same day and only speaks for the point sampled.'),
      L(t,'Días. Combínalo con marcas UV por turno: el cultivo tarda, la marca responde hoy.','Days. Pair it with UV marks every shift: culture takes time, the mark answers today.'))]
    rows = ''.join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{cite(c)}</td><td>{d}</td></tr>" for a, b, c, d in M)
    b = f'''<span class="tape">{L(t,'Laboratorio de campo · Hoja 03','Field Lab · Sheet 03')}</span>
<h1>{L(t,'La escalera <em>de evidencia</em>','The evidence <em>ladder</em>')}</h1>
<p class="lead">{L(t,'Cuatro formas de decir "quedó limpio". Cada una demuestra una cosa distinta. Saber cuál usas hoy te dice cuál es tu siguiente paso.','Four ways to say "it is clean". Each one proves a different thing. Knowing which one you use today tells you your next step.')}</p>
<table><tr><th style="width:26mm">{L(t,'Método','Method')}</th><th style="width:34mm">{L(t,'Qué demuestra','What it proves')}</th><th>{L(t,'Qué no demuestra','What it does not prove')}</th><th style="width:44mm">{L(t,'Cuándo responde y para qué','When it answers and what for')}</th></tr>{rows}</table>
<h2>{L(t,'Dónde estás hoy','Where you are today')}</h2>
<div class="grid2">
<div class="card"><p style="margin:0">{BX} <b>{L(t,'Inspección visual o checklist firmado','Visual inspection or signed checklist')}</b><br><span class="small">{L(t,'Tu evidencia es que alguien miró. Siguiente paso: una ronda de 10 marcas UV esta semana.','Your evidence is that someone looked. Next step: one round of 10 UV marks this week.')}</span></p></div>
<div class="card"><p style="margin:0">{BX} <b>{L(t,'Marcador UV','UV marker')}</b><br><span class="small">{L(t,'Ya mides si se limpió. Siguiente paso: ATP en puntos fijos para comparar antes y después.','You already measure whether it was cleaned. Next step: ATP at fixed points to compare before and after.')}</span></p></div>
<div class="card"><p style="margin:0">{BX} <b>ATP</b><br><span class="small">{L(t,'Ya mides residuo. Úsalo para comparar, y suma cultivo donde el riesgo lo pida.','You already measure residue. Use it to compare, and add culture where the risk calls for it.')}</span></p></div>
<div class="card"><p style="margin:0">{BX} <b>{L(t,'Cultivo de laboratorio','Lab culture')}</b><br><span class="small">{L(t,'Tienes el nivel más alto. Súmale marcas UV por turno para tener respuesta el mismo día.','You have the highest level. Add UV marks every shift to get an answer the same day.')}</span></p></div></div>
'''
    return L(t,'escalera-de-evidencia','evidence-ladder'), L(t,'F03 · Escalera de evidencia','F03 · Evidence ladder'), [b]

def doc_contractor(t):
    Q = [
     (L(t,'¿Cómo demuestran el resultado, no solo el procedimiento?','How do you prove the result, not only the procedure?'), L(t,'Un checklist firmado dice que alguien pasó. Pide una medición de la superficie.','A signed checklist says someone came by. Ask for a measurement of the surface.')),
     (L(t,'¿Quién pone las marcas y quién las revisa?','Who places the marks and who checks them?'), L(t,'Que no sea la misma persona que limpia. La medición es de la rutina, no de la persona.','Not the same person who cleans. The measurement is of the routine, not the person.')),
     (L(t,'¿Con qué frecuencia miden y en qué puntos?','How often do you measure, and at which points?'), L(t,'Puntos fijos por área para poder comparar turno contra turno.','Fixed points per area so you can compare shift against shift.')),
     (L(t,'¿Qué hacen con el resultado ese mismo día?','What do you do with the result that same day?'), cite(L(t,'En 36 hospitales, medir y dar retroalimentación al equipo llevó de 48% a 77% de superficies limpiadas [8].','In 36 hospitals, measuring and giving the team feedback took surfaces cleaned from 48% to 77% [8].'))),
     (L(t,'¿Cómo manejan trapos y trapeadores entre áreas?','How do you handle cloths and mops between areas?'), cite(L(t,'En un hotel, varias superficies tuvieron conteos más altos después de limpiar que antes; los autores apuntan a trapos contaminados [15]. La esponja y el trapeador del carrito estuvieron entre los mayores riesgos [14].','In a hotel, several surfaces had higher counts after cleaning than before; the authors point to contaminated cloths [15]. The cart sponge and mop were among the top hazards [14].'))),
     (L(t,'¿Qué pasa cuando un turno sale bajo?','What happens when a shift comes out low?'), L(t,'Pide el plan: qué se revisa, quién lo corrige y cuándo se vuelve a medir.','Ask for the plan: what gets reviewed, who corrects it and when it is measured again.'))]
    rows = ''.join(f"<tr><td class='c mono'>{n+1}</td><td><b>{a}</b></td><td>{b}</td></tr>" for n, (a, b) in enumerate(Q))
    W = [L(t,'La lista de puntos fijos por área.','The list of fixed points per area.'), L(t,'El resultado de cada ronda: marcas puestas, marcas borradas, porcentaje, fecha y turno.','The result of each round: marks placed, marks removed, percentage, date and shift.'),
         L(t,'Un reporte mensual con la tendencia.','A monthly report with the trend.'), L(t,'La regla de trapos: uno por zona, cambiados entre cuartos o áreas, y cómo se identifica.','The cloth rule: one per zone, changed between rooms or areas, and how it is identified.'),
         L(t,'Qué pasa si el resultado baja de la meta acordada.','What happens if the result falls below the agreed target.')]
    b = f'''<span class="tape">{L(t,'Laboratorio de campo · Hoja 04','Field Lab · Sheet 04')}</span>
<h1>{L(t,'Cómo pedir evidencia <em>a tu contratista</em>','How to ask <em>your contractor</em> for proof')}</h1>
<p class="lead">{L(t,'Si tu contrato solo describe el procedimiento, lo único que puedes comparar entre proveedores es el precio. Estas preguntas ponen el resultado sobre la mesa.','If your contract only describes the procedure, the only thing you can compare between providers is price. These questions put the result on the table.')}</p>
<h2>{L(t,'Seis preguntas para la próxima reunión','Six questions for the next meeting')}</h2>
<table><tr><th class="c">#</th><th style="width:66mm">{L(t,'Pregunta','Question')}</th><th>{L(t,'Por qué importa','Why it matters')}</th></tr>{rows}</table>
<div class="grid2" style="margin-top:4mm"><div class="card o"><span class="cap">{L(t,'Pídelo por escrito','Ask for it in writing')}</span><ul style="margin-top:1.5mm">{''.join(f'<li>{w}</li>' for w in W)}</ul></div>
<div class="stack"><div class="card"><span class="cap">{L(t,'Cómo fijar la meta','How to set the target')}</span><p style="margin-top:1.5mm">{cite(L(t,'Mide dos semanas sin cambiar nada: esa es tu línea base. Acuerda la meta desde ahí. Como referencia, los hospitales del estudio llegaron a 77% [8] y los de Iowa que completaron el programa a 89% [10]. No son una norma para tu sector.','Measure for two weeks without changing anything: that is your baseline. Agree the target from there. As a reference, the hospitals in the study reached 77% [8] and the Iowa hospitals that completed the program reached 89% [10]. They are not a standard for your sector.'))}</p></div>
</div></div></div>
<p class="small dim" style="margin-top:4mm">{L(t,'Esta hoja es una guía de conversación. No es asesoría legal ni sustituye la revisión de tu contrato.','This sheet is a conversation guide. It is not legal advice and does not replace a review of your contract.')}</p>'''
    return L(t,'como-pedir-evidencia-a-tu-contratista','how-to-ask-your-contractor-for-proof'), L(t,'F04 · Evidencia del contratista','F04 · Contractor proof'), [b]

DOCS = [('home', doc_handover), ('home', doc_calendar), ('home', doc_zones), ('home', doc_home_round), ('field', doc_audit), ('field', doc_log), ('field', doc_ladder), ('field', doc_contractor)]

def build(t, out):
    out.mkdir(parents=True, exist_ok=True); index = []
    for aud, fn in DOCS:
        slug, entry, bodies = fn(t)
        pages = ''.join(page(t, entry, n + 1, len(bodies), b) for n, b in enumerate(bodies))
        doc = f"<!DOCTYPE html><html lang='{t['lang']}'><head><meta charset='utf-8'><title>{entry} · {t['pub']}</title><style>{CSS % t}</style></head><body>{pages}</body></html>"
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f: f.write(doc); tmp = f.name
        pdf = out / f'{slug}.pdf'
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', 'file://' + tmp], check=True, capture_output=True, timeout=120)
        index.append({'aud': aud, 'file': f'docs/{slug}.pdf', 'pages': len(bodies)}); print(t['lang'], pdf.name, len(bodies))
    return index

if __name__ == '__main__':
    build(T['en'], repo_en / 'docs'); build(T['es'], repo_es / 'docs')
