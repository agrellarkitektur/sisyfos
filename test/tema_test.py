#!/usr/bin/env python3
"""
Tidfull 0.25.0 – temats variabler: utseendet Klassisk ska vara exakt som före omläggningen.

Öppnar samma bok i två versioner – en äldre ur git (standard 0.24.0, 4c66100) och arbetskopian – och jämför vy för vy:
  · skärmbilden, bildpunkt för bildpunkt (två steg av 255 tillåts – så mycket skiljer en version från sig själv)
  · uträknad kant, rundning, skugga, bakgrund och färg på varje element (också det som ligger utanför bilden)
Vyer: vecka, utfälld dagbok, dag, månad, menyer, smartmeny, projekt, kunder, rapporterna med pappret (förhandsvisningen av PDF:en),
historik, faktura, inställningar, dialoger och startrutan. 1280 och 390 px, ljust och mörkt, normalt och kompakt läge.
Dessutom: varje variabel som används i CSS:en är definierad, och webbläsarens utskriftsläge är oförändrat.

Körs för hand (inte i GitHub): när en senare version ändrar utseendet med flit skiljer sig bilderna, som de ska.
Jämför då med närmast föregående version:  python3 test/tema_test.py <git-ref>
Kör:  python3 test/tema_test.py [git-ref]      (startar servern själv; kräver git-historiken). Kräver Pillow. Skillnader sparas i test/_bilder/tema-*.png
"""
import datetime, functools, http.server, json, pathlib, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
REF = sys.argv[1] if len(sys.argv) > 1 else '4c66100'
BILDER = ROT / 'test' / '_bilder'; BILDER.mkdir(exist_ok=True)
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-15.json').read_text(encoding='utf-8'))
NY = (ROT / 'index.html').read_text(encoding='utf-8')
VER = re.compile(r"const APP_VERSION = '([^']+)'")
GAMMAL = subprocess.run(['git', '-C', str(ROT), 'show', f'{REF}:index.html'], capture_output=True, check=True).stdout.decode()
GAMMAL = GAMMAL.replace(VER.search(GAMMAL)[1], VER.search(NY)[1])  # versionsnumret på knappen räknas inte
BRUS = 2  # steg av 255: så mycket skiljer samma version från sig själv (kantutjämning av rundade hörn). Stilarna jämförs exakt.
fel = 0
def ok(cond, text):
    global fel
    print(('OK  ' if cond else 'FEL ') + text, flush=True); fel += not cond

class Tyst(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Tyst, directory=str(ROT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://localhost:{srv.server_port}/index.html?test'

def ev(pg, fn, arg=None):
    return pg.evaluate("([f, a]) => { with (window.SISYFOS) { return eval('(' + f + ')')(a); } }", [fn, arg])
def akt(pg, act, **data):
    pg.evaluate("""([a, d]) => { const b = document.createElement('button'); b.dataset.act = a; Object.assign(b.dataset, d);
        b.style.cssText = 'position:fixed;left:40px;top:120px;width:1px;height:1px;opacity:0'; document.body.append(b); b.click(); b.remove(); }""", [act, data])
def klick(pg, sel): pg.evaluate("s => document.querySelector(s).click()", sel)
def sida(pg, page, **rest):
    ev(pg, "a => { closeDlg(); Object.assign(st, { projId: null, custId: null, sel: null, selDay: null }, a); render(); }", {'page': page, **rest})
def tid(pg, view): sida(pg, 'tid', view=view, week='2026-10-19', day='2026-10-20', month='2026-10')
def rapport(pg, tab, **r): ev(pg, "a => { closeDlg(); Object.assign(rep(), { pop: false, hist: null }, a); st.page = 'rapporter'; render(); }", {'tab': tab, **r})

def dagbok(pg): rapport(pg, 'diary', pid='proj1', custom=True, **{'from': '2026-10-01', 'to': '2026-10-31'}, lay='week', empty=True)
VYER = [
    ('vecka', lambda p: tid(p, 'week')),
    ('ruta vald', lambda p: ev(p, "() => { select('proj1~upg1|2026-10-20'); }")),
    ('vecka utfälld', lambda p: (ev(p, "() => { S.prefs.expanded = ['proj1~upg1']; }"), tid(p, 'week'))),
    ('dag', lambda p: tid(p, 'day')),
    ('månad', lambda p: tid(p, 'month')),
    ('bokmenyn', lambda p: (tid(p, 'week'), klick(p, '#brandBtn'))),
    ('projekt', lambda p: (klick(p, '#brandBtn'), sida(p, 'projekt'))),
    ('projektsidan', lambda p: akt(p, 'openProject', p='proj1')),
    ('projekt med fast pris', lambda p: akt(p, 'openProject', p='projF')),
    ('redigera projekt', lambda p: akt(p, 'projEdit', p='projF')),
    ('ny ÄTA', lambda p: (ev(p, '() => closeDlg()'), akt(p, 'ataNew', p='projF'))),
    ('kunder', lambda p: sida(p, 'kunder')),
    ('kundsidan', lambda p: akt(p, 'openCustomer', c='kund1')),
    ('underlaget', lambda p: rapport(p, 'invoice')),
    ('innehållsmenyn', lambda p: klick(p, '#repInBtn')),
    ('projektdagboken', dagbok),
    ('historik', lambda p: rapport(p, 'history')),
    ('fakturor', lambda p: rapport(p, 'invoices')),
    # avsnittet Utseende är nytt i 0.26.0 och räknas inte
    ('inställningar', lambda p: (sida(p, 'installningar'), p.evaluate("() => document.querySelectorAll('#set-look, [data-to=set-look], .toc li:has([data-id=set-look])').forEach(e => e.remove())"))),
    ('kostnad', lambda p: (tid(p, 'week'), akt(p, 'costAdd', key='proj1~upg1|2026-10-20'))),
    ('kompakt vecka', lambda p: (ev(p, "() => { closeDlg(); S.prefs.compact = true; S.prefs.expanded = []; }"), tid(p, 'week'))),
    ('kompakt dag', lambda p: tid(p, 'day')),
]
STIL = """() => { const P = ['backgroundColor','backgroundImage','boxShadow','color','borderTop','borderRight','borderBottom','borderLeft','borderTopLeftRadius','borderBottomRightRadius','outline','opacity'];
  const ut = []; for (const e of document.querySelectorAll('body, body *')) { if (e.closest('script,style')) continue;
    for (const ps of [null, '::before', '::after']) { const c = getComputedStyle(e, ps); if (ps && c.content === 'none') continue;
      ut.push(e.tagName + '.' + (e.getAttribute('class') || '') + (e.id ? '#' + e.id : '') + (ps || '') + ' ' + P.map(k => c[k]).join('|')); } }
  return ut; }"""
def oppna(b, html, bredd, tema, bok=True):
    ctx = b.new_context(viewport={'width': bredd, 'height': 900 if bredd > 800 else 844}, service_workers='block', reduced_motion='reduce', color_scheme=tema, has_touch=bredd < 800)
    if bok: ctx.add_init_script(f"localStorage.getItem('sisyfos.bok') || localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(BOK))})")
    ctx.route('**/index.html*', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
    pg = ctx.new_page(); pg.js = []
    pg.on('pageerror', lambda e: pg.js.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 11, 18, 10, 0)); pg.goto(URL); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(900)
    pg.evaluate("() => window.SISYFOS.lookSet?.('klassisk', false)")  # Glas är standard från 0.26.0
    pg.evaluate('() => document.fonts.ready'); return pg

def skillnad(a, c, namn):
    """Antal bildpunkter som skiljer mer än BRUS; sparar båda bilderna"""
    if a == c: return 0
    import io; from PIL import Image, ImageChops
    x, y = (Image.open(io.BytesIO(q)).convert('RGB') for q in (a, c)); n = -1
    if x.size == y.size: n = sum(ImageChops.lighter(ImageChops.lighter(*(d := ImageChops.difference(x, y).split())[:2]), d[2]).histogram()[BRUS + 1:])
    if n: x.save(BILDER / f'tema-{namn}-fore.png'); y.save(BILDER / f'tema-{namn}-efter.png')
    return n
def bild(pg):
    pg.wait_for_timeout(260); pg.evaluate("() => { document.activeElement?.blur?.(); const t = document.querySelector('#toast'); if (t) t.hidden = true; }"); pg.wait_for_timeout(60)
    return pg.screenshot(animations='disabled', caret='hide'), pg.evaluate(STIL)
def jamfor(A, B, var, namn):
    (a, sa), (c, sc) = bild(A), bild(B)
    n = skillnad(a, c, re.sub(r'\W+', '-', f'{var} {namn}'))
    olika = [(x, y) for x, y in zip(sa, sc) if x != y]
    ok(n == 0 and not olika and len(sa) == len(sc), f'{var} · {namn}: {len(sa)} element' + (f' – {n} bildpunkter, {len(olika)} element skiljer: {olika[:2]}' if n or olika or len(sa) != len(sc) else ''))
    return hash(a)

# ── varje variabel som används finns
css = re.sub(r'/\*.*?\*/', '', NY[NY.index('<style>\n/* Layout'):NY.index('</head>')], flags=re.S)
finns = set(re.findall(r'(--[\w-]+)\s*:', NY)) | set(re.findall(r'@property (--[\w-]+)', css))
KANDA = {'--line'}  # .hd-list: linjen har saknats sedan 0.22.0 – definieras variabeln syns den
saknas = {v for v in re.findall(r'var\((--[\w-]+)\)', css)} - finns - KANDA
ok(not saknas, f'alla variabler i CSS:en är definierade {sorted(saknas) or ""}')

with sync_playwright() as p:
    b = p.chromium.launch()
    for bredd in (1280, 390):
        for tema in ('light', 'dark'):
            var = f'{bredd} {"ljust" if tema == "light" else "mörkt"}'
            A, B = oppna(b, GAMMAL, bredd, tema), oppna(b, NY, bredd, tema); bilder = set()
            for namn, gor in VYER:
                for q in (A, B): gor(q)
                bilder.add(jamfor(A, B, var, namn))
            ok(len(bilder) == len(VYER), f'{var}: {len(bilder)} av {len(VYER)} vyer ger egna bilder (testet visar det det säger)')
            for q in (A, B): dagbok(q); q.emulate_media(media='print')
            jamfor(A, B, var, 'utskriftsläget')
            ok(not A.js and not B.js, f'{var}: inga skriptfel {A.js + B.js or ""}')
            A.context.close(); B.context.close()
            A, B = oppna(b, GAMMAL, bredd, tema, False), oppna(b, NY, bredd, tema, False)
            jamfor(A, B, var, 'startrutan'); A.context.close(); B.context.close()
    b.close()
print('ALLT GRÖNT' if not fel else f'{fel} FEL'); sys.exit(1 if fel else 0)
