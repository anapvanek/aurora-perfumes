"""Arma site/index.html a partir de src/template.html + src/data.js.
Las fotos viven en site/img/ (nombre = clave usada en data.js).
Uso: python3 src/build.py"""
import json,os,re,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(R,'src');SITE=os.path.join(R,'site')
URL="https://aurora-perfumes.tiendamendoza.workers.dev/"
data=open(os.path.join(SRC,'data.js'),encoding='utf8').read()
ph={f[:-4]:'img/'+f for f in sorted(os.listdir(os.path.join(SITE,'img'))) if f.endswith('.jpg')}
# Fotos de árabes originales: producto sobre fondo blanco -> se muestran enteras (contain)
m=re.search(r'const DATA=(\[.*?\n\]);',data,re.S)
contain=sorted({k for b,its in json.loads(m.group(1)) for it in its for k in it[4]})
# Decants: la foto es una placa cuadrada con texto -> también enteras
contain=sorted(set(contain)|{k for k in ph if k.startswith('dec-')})
s=open(os.path.join(SRC,'template.html'),encoding='utf8').read()
hd=sorted(f[:-4] for f in os.listdir(os.path.join(SITE,'img','hd')) if f.endswith('.jpg')) if os.path.isdir(os.path.join(SITE,'img','hd')) else []
_api=(re.search(r'const STOCK_API="([^"]*)"',data) or [None,''])[1]
fichas=open(os.path.join(SRC,'fichas.js'),encoding='utf8').read()
_pf=json.loads(re.search(r'const PERFIL=(\{.*?\n\});',fichas,re.S).group(1))
_sin=[it[0] for _,its in json.loads(m.group(1)) for it in its if it[0] not in _pf]
if _sin: print('SIN FICHA para el test (no se recomiendan):',', '.join(_sin))
s=s.replace('{{STOCK_API}}',_api).replace('{{DATA}}',data).replace('{{FICHAS}}',fichas).replace('{{HD}}',json.dumps(hd)).replace('{{PHOTOS}}',json.dumps(ph)).replace('{{CONTAIN}}',json.dumps(contain)).replace('{{SITE}}',URL)
open(os.path.join(SITE,'index.html'),'w',encoding='utf8').write(s)
shutil.copy(os.path.join(SRC,'og.jpg'),os.path.join(SITE,'og.jpg'))
missing=[k for k in re.findall(r'"((?:ext|tub|hog)-[\w-]+)"',data) if k not in ph]
print(f"site/index.html: {len(s)//1024} KB, {len(ph)} fotos", "| FALTAN: "+", ".join(sorted(set(missing))) if missing else "")
# Mapa de fotos para la planilla (lo usa tools/ponerFotos.gs): "MARCA|NOMBRE" -> [foto, ficha]
def _arr(name):
    return json.loads(re.search(r'const '+name+r'=(\[.*?\]);\s*\n',data,re.S).group(1))
def _par(p):
    a=[x for x in p if not x.startswith('fic-')];f=[x for x in p if x.startswith('fic-')]
    return [a[0] if a else '', f[0] if f else (a[1] if len(a)>1 else '')]
fotos={"ÁRABES ORIGINALES":{f"{b}|{it[0]}":_par(it[4]) for b,its in json.loads(m.group(1)) for it in its},
       "TUBITOS ÁRABES 35ML":{f"{b}|{it[0]}":_par(it[1]) for b,its in _arr('TUB') for it in its},
       "EXTRACTOS 60ML":{f"{b}|{it[0]}":_par(it[2]) for b,its in _arr('EXT') for it in its}}
json.dump(fotos,open(os.path.join(SITE,'fotos-planilla.json'),'w',encoding='utf8'),ensure_ascii=False)
# Hogar y auto: una foto general por pestaña, en la primera fila (columnas FOTO y FOTO 2)
_h=json.loads(re.search(r'const HMETA=(\{.*?\});\s*\n',data,re.S).group(1))
for k,tab in [("PERFUMINAS TEXTILES","PERFUMINAS TEXTILES 250ML"),("DIFUSORES DE AMBIENTE","DIFUSORES DE AMBIENTE 125ML"),("DIFUSORES PARA AUTO","DIFUSORES PARA AUTO 10ML")]:
    if k in _h: fotos[tab]={"_fila2":(_h[k]['ph']+['',''])[:2]}
json.dump(fotos,open(os.path.join(SITE,'fotos-planilla.json'),'w',encoding='utf8'),ensure_ascii=False)

# /admin: control de stock por cantidad (originales y extractos), habla con tools/stockApi.gs
def _img(p):
    a=[x for x in p if not x.startswith('fic-') and x in ph]
    return a[0] if a else ''
_items=[{"c":"A","b":b,"n":it[0],"img":_img(it[4])} for b,its in json.loads(m.group(1)) for it in its]+\
       [{"c":"E","b":b,"n":it[0],"img":_img(it[2])} for b,its in _arr('EXT') for it in its]
_a=open(os.path.join(SRC,'admin.html'),encoding='utf8').read().replace('{{STOCK_API}}',_api).replace('{{ITEMS}}',json.dumps(_items,ensure_ascii=False))
os.makedirs(os.path.join(SITE,'admin'),exist_ok=True)
open(os.path.join(SITE,'admin','index.html'),'w',encoding='utf8').write(_a)
print(f"site/admin/index.html: {len(_items)} productos")

# /test/: enlace para compartir el test (con su propio título en WhatsApp); lleva a la página con el test abierto
os.makedirs(os.path.join(SITE,'test'),exist_ok=True)
_t='¿Cuál es tu perfume ideal?';_d='Contestá 7 preguntas rápidas y te decimos qué original de Aurora Perfumes va con vos.'
open(os.path.join(SITE,'test','index.html'),'w',encoding='utf8').write(f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{_t}</title>
<meta name="description" content="{_d}"><meta property="og:type" content="website"><meta property="og:title" content="{_t}"><meta property="og:description" content="{_d}"><meta property="og:image" content="{URL}og.jpg"><meta property="og:url" content="{URL}test/"><meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0;url=../?test"><script>location.replace("../?test")</script><style>body{{background:#2f4528;color:#efe9dc;font:16px system-ui;padding:24px}}a{{color:inherit}}</style></head>
<body><a href="../?test">Hacer el test</a></body></html>
''')
