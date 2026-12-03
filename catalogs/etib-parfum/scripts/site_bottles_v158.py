"""v158: отражение короткое (6% высоты флакона, плавно гаснет), чтобы флакон на сайтах стоял на прежнем месте и в прежнем размере,
а отражение помещалось на серой студии под ним (в CSS картинка сдвинута вниз на долю отражения: translate 0 5.66%).
Флаконы для сайтов (etibparfum-catalog/img/bottles): те же картинки, что в печатном каталоге v147 —
вырезка в хорошем качестве с отражением, после цветокоррекции prep_bottle. Имена файлов прежние (ЖЕН_A7.webp …),
поэтому cards.js не меняется. Невидимая метка ETIB встраивается как раньше.
Usage: python3 site_bottles_v156.py <copy of assets/data> <assets/fonts> none <site dir>"""
import sys, os
SITE_DIR = sys.argv[4]; sys.argv[4] = os.devnull
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_editorial_v147.py')
code = open(src, encoding='utf-8').read(); code = code[:code.index("tmp = f'{D}/ed_cards.pdf'")]
exec(compile(code, src, 'exec'))
import etib_mark as MARK
H_OUT = 900
REFL = 0.06                                   # длина отражения от высоты флакона                                   # высота картинки на сайте, px
os.makedirs(f'{SITE_DIR}/img/bottles', exist_ok=True); n = 0; miss = []
for sec in ORDER:
    for it in section(sec):
        if os.environ.get('ONLY') and f"{sec[:3]}_{it['code']}" not in os.environ['ONLY'].split(','): continue
        pb = prep_bottle(it['img'][0], it['code'])
        im = Image.open(pb).convert('RGBA'); a = np.array(im)
        al = a[..., 3]; rows = np.where(al.max(1) > 235)[0]; base = rows[-1] + 1; top_ = np.where(al.max(1) > 6)[0][0]
        rl = int(round((base - top_)*REFL)); a = a[:base + rl].copy()
        if rl: a[base:, :, 3] = (a[base:, :, 3]*np.linspace(1, 0, rl)[:, None]).astype(np.uint8)   # отражение плавно гаснет
        im = Image.fromarray(a); bb = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
        if bb: im = im.crop(bb)
        if im.height > H_OUT: im = im.resize((round(im.width*H_OUT/im.height), H_OUT), Image.LANCZOS)
        im = Image.fromarray(MARK.embed(np.array(im)))
        out = f"{SITE_DIR}/img/bottles/{sec[:3]}_{it['code']}.webp"
        if not os.path.exists(out): miss.append(os.path.basename(out))
        im.save(out, 'WEBP', quality=90, method=6); n += 1
print('bottles', n, 'new names:', miss)
