"""Build both welcome labs from app.template plus the JSON files in data/.

Usage: python3 build.py [OUT_EN_DIR] [OUT_ES_DIR]
Default output: the root of this repository (EN) and the sibling clone lab-lacientificadehigiene (ES).
The agent only edits data/*.json; app.template holds design and logic.
"""
import json, pathlib, re, sys
root = pathlib.Path(__file__).parent
src = (root / 'app.template').read_text(encoding='utf-8')

def inline(m):
    name = m.group(1)
    data = json.loads((root / 'data' / f'{name}.json').read_text(encoding='utf-8'))
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

src = re.sub(r'/\*@data:([a-z_]+)\*/null', inline, src)
assert '@data:' not in src, 'a data block was not filled'

V = {'en': {'TITLE': 'What Looks Clean Lab · The Hygiene Scientist',
            'DESC': 'A pocket lab by Dr. Luisa Javier to find what your eyes miss, at home or in your operation. Every number with its source.'},
     'es': {'TITLE': 'Laboratorio Lo que parece limpio · La Científica de Higiene',
            'DESC': 'Un laboratorio de bolsillo de la Dra. Luisa Javier para encontrar lo que tus ojos no ven, en casa o en tu operación. Cada número con su fuente.'}}
outs = {'en': pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root.parent,
        'es': pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else root.parent.parent / 'lab-lacientificadehigiene'}
for lang, v in V.items():
    out = src.replace('__LANG__', lang).replace('__TITLE__', v['TITLE']).replace('__DESC__', v['DESC'])
    outs[lang].mkdir(parents=True, exist_ok=True)
    (outs[lang] / 'index.html').write_text(out, encoding='utf-8')
    print(lang, len(out), '->', outs[lang] / 'index.html')
