"""Client catalogue site (kookiehus/etib_client) built from the staff site (kookiehus/etibparfum-catalog).
Only the catalogue page: same search, filters, groups, bookmarks, «Новинки» and fragrance cards.
Removed: admin login/editing, «Как продать» (its descriptive part «Как пахнет» stays), staff navigation, Dobby helper.
Usage: python3 build_client_site.py <staff site dir> <client site dir>"""
import sys, os, re, json, shutil
SRC, DST = sys.argv[1:3]
os.makedirs(DST, exist_ok=True)
rd = lambda f: open(f'{SRC}/{f}', encoding='utf-8').read()
def wr(f, s):
    open(f'{DST}/{f}', 'w', encoding='utf-8').write(s)

# ---- static files
for f in ['etib-ui.css', 'etib-ui.js', 'cards.css', 'cards.js', 'pron.js', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png',
          'icon-maskable-512.png', 'welcome-9x16.png']:
    shutil.copy(f'{SRC}/{f}', f'{DST}/{f}')
for d in ['img', 'fonts']:
    if os.path.isdir(f'{SRC}/{d}'):
        shutil.rmtree(f'{DST}/{d}', ignore_errors=True); shutil.copytree(f'{SRC}/{d}', f'{DST}/{d}')

# ---- «Как продать» → only the description «Как пахнет»
t = rd('tips.js'); tips = json.loads(t[t.index('window.TIPS=') + 12:].rstrip().rstrip(';'))
desc = {k: v['how'] for k, v in tips.items() if v.get('how')}
wr('desc.js', '/* Описание аромата «Как пахнет». Собирается scripts/build_client_site.py из каталога для сотрудников. */\nwindow.DESC='
   + json.dumps(desc, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---- card window: no «Как продать», add «Как пахнет»
c = rd('card-ui.js')
c = c.replace("const tip=window.TIPS&&TIPS[k];", "const how=window.DESC&&DESC[k];")
c = re.sub(r"\$\{tip\?`<button class=\"btn\" type=\"button\" data-ctip=[^`]*`:''\}", '', c)
c = c.replace('<div class="nc-box"><div class="nc-two">', '<div class="nc-box">${how?`<div class="nc-how"><h3>Как пахнет</h3><p>${e(how)}</p></div>`:\'\'}<div class="nc-two">')
c = c.replace('<h3>Маркетинговое описание</h3>', '<h3>Об аромате</h3>')
assert 'Как продать' not in c and 'nc-how' in c
wr('card-ui.js', c)

# ---- page
h = rd('catalog.html')
cut = lambda s, a, b: s[:s.index(a)] + s[s.index(b, s.index(a)) + len(b):]
h = re.sub(r'<a class="adm-ico home"[^>]*>.*?</a>\s*', '', h, count=1, flags=re.S)
h = re.sub(r'<button class="adm-ico adm"[^>]*>.*?</button>', '<button id="adm" type="button" hidden></button>', h, count=1, flags=re.S)
h = h.replace('<script src="tips.js"></script>', '<script src="desc.js"></script>')
h = h.replace('<script src="helper.js" defer></script>', '')
h = h.replace("if(location.hash==='#admin')", "if(false)")
a = h.index('const tipBox=d=>{'); b = h.index('};', a) + 2
h = h[:a] + "const tipBox=d=>{const t=window.DESC&&DESC[d.category+'|'+d.number];return t?`<p class=\"desc\">${esc(t)}</p>`:''};" + h[b:]
a = '<div class="bot">${hc?`<button class="cardbtn" type="button" data-card="${esc(ck2)}">Карточка аромата</button>`:\'\'}${tipBox(d)}</div>'
assert a in h, 'bot'
h = h.replace(a, '<div class="bot">${tipBox(d)}${hc?`<button class="cardbtn" type="button" data-card="${esc(ck2)}">Карточка аромата</button>`:\'\'}</div>')
h = re.sub(r'<title>[^<]*</title>', '<title>ETIB PARFUM — каталог ароматов</title>', h, count=1)
base = json.loads(h[h.index('/*DATA_START*/') + 14:h.index('/*DATA_END*/')])
n = len(base)
hero = f'''<section class="hero wrap"><p class="kick">Коллекция ароматов</p><h2>Найдите свой аромат</h2>
<p>{n} ароматов: женские, мужские, унисекс и премиум. Ищите по ноте, названию или номеру, а в карточке аромата смотрите пирамиду нот и описание.</p></section>
'''
h = h.replace('<div class="bar"><div class="wrap"><div class="srow">', hero + '<div class="bar"><div class="wrap"><div class="srow">', 1)
h = h.replace('<link rel="stylesheet" href="cards.css">', '<link rel="stylesheet" href="cards.css">\n<link rel="stylesheet" href="client.css">', 1)
for bad in ('Как продать', 'helper.js', 'tips.js', 'sales.html', 'trainer.html'):
    assert bad not in h.replace('/* ---- «Как продать»', ''), bad
wr('index.html', h)

wr('client.css', '''/* Клиентский каталог ETIB PARFUM: оформление поверх стилей основного сайта */
#adm,#tools,#dLogin,#dEdit,#dDel,#dTip,.card .act{display:none!important}
header.hd{justify-content:center;text-align:center;padding-top:28px}
header.hd h1{font-family:"Playfair Display",var(--serif,serif);font-size:clamp(22px,6.4vw,30px);letter-spacing:.2em}
header.hd small{letter-spacing:.22em;text-transform:uppercase;font-size:11px}
body[data-sec] header.hd::after{left:50%;right:auto;width:64px;transform:translateX(-50%);height:2px;background:#b8935a}
.hero{text-align:center;padding:22px 16px 18px;max-width:640px;margin:0 auto}
.hero .kick{margin:0 0 6px;font:700 11px var(--sans,Manrope,sans-serif);letter-spacing:.24em;text-transform:uppercase;color:#b8935a}
.hero h2{margin:0 0 8px;font:500 clamp(28px,8.4vw,44px)/1.05 "Playfair Display",var(--serif,serif);letter-spacing:-.01em}
.hero p{margin:0;font-size:15px;line-height:1.55;color:var(--mute)}
.card .desc{margin:10px 0 12px;font:italic 400 14px/1.5 "Playfair Display",var(--serif,serif);color:#4a3d40;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.nc-how{margin:0 0 16px}
.nc-how p{font:italic 400 16px/1.55 "Playfair Display",var(--serif,serif)}
footer{text-align:center}
''')

m = json.loads(rd('manifest.webmanifest'))
m.update(name='ETIB PARFUM — каталог ароматов', short_name='ETIB PARFUM', start_url='index.html')
wr('manifest.webmanifest', json.dumps(m, ensure_ascii=False, indent=2) + '\n')

sw = rd('sw.js')
sw = re.sub(r"const V='[^']*'", "const V='etib-client-v%s'" % re.search(r"etib-v(\d+)", sw).group(1), sw)
sw = re.sub(r"const FILES=\[[^\]]*\];", "const FILES=['./','index.html','client.css','etib-ui.css','etib-ui.js','cards.css','cards.js','card-ui.js','desc.js','pron.js',"
            "'manifest.webmanifest','welcome-9x16.png','icon-192.png','icon-512.png','icon-maskable-512.png','apple-touch-icon.png'];", sw, flags=re.S)
wr('sw.js', sw)
open(f'{DST}/.nojekyll', 'w').close()
print('ok:', n, 'fragrances,', len(desc), 'descriptions')
