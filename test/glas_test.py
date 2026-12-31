#!/usr/bin/env python3
"""
Tidfull 0.26.0 – temat Glas.

  · Glas är standard med styrkan 30 %; reglaget för styrkan är en testfunktion och kontrasten mäts bara vid 30 %
  · valet: Inställningar → Utseende och smartshell (glas/klassisk), sitter kvar efter omladdning, oberoende av ljust och mörkt
  · boken ändras inte: samma innehåll i IndexedDB före och efter, och valet följer inte med en säkerhetskopia eller in från en bok
  · bakgrundens färger: de aktiva projekt som har mest tid de senaste fyra veckorna; egna färger får temats ljushet
  · utskrift är klassisk, och pappret i rapporterna är detsamma i båda utseendena
  · kontrasten: varje text mäts mot den ljusaste och mörkaste bildpunkten bakom sig (WCAG AA 4,5:1) – också med svart, vit och gul projektfärg
  · rutnätets rader och celler har ingen oskärpa, och reserven med täta ytor gäller när användaren bett om mindre genomskinlighet
  · skärmbilder 1280/768/390 px i alla fyra kombinationerna i test/_bilder/glas-*.png, och ritningstiden i veckovyn (skrivs ut, inget krav)

Kör:  python3 test/glas_test.py      (startar servern själv, ~2 min). Kräver Pillow.
"""
import datetime, functools, http.server, io, json, pathlib, sys, threading
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
BILDER = ROT / 'test' / '_bilder'; BILDER.mkdir(exist_ok=True)
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-15.json').read_text(encoding='utf-8'))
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
def sida(pg, page, **rest):
    ev(pg, "a => { closeDlg(); Object.assign(st, { projId: null, custId: null, sel: null, selDay: null }, a); render(); }", {'page': page, **rest})
def tid(pg, view): sida(pg, 'tid', view=view, week='2026-10-19', day='2026-10-20', month='2026-10')
def rapport(pg, tab, **r): ev(pg, "a => { closeDlg(); Object.assign(rep(), { pop: false, hist: null }, a); st.page = 'rapporter'; render(); }", {'tab': tab, **r})
def shell(pg, text): pg.fill('#quickIn', text); pg.press('#quickIn', 'Enter'); pg.wait_for_timeout(150)
def lika(a, c):
    """Samma bild, så när som på två steg av 255 – så mycket skiljer en vy från sig själv"""
    x, y = (Image.open(io.BytesIO(q)).convert('RGB') for q in (a, c))
    return x.size == y.size and max(hi for _, hi in ImageChops.difference(x, y).getextrema()) <= 2
def look(pg): return pg.evaluate("() => document.documentElement.dataset.look || ''")
def oppna(b, bredd=1280, tema='light', bok=BOK, **kw):
    ctx = b.new_context(viewport={'width': bredd, 'height': 900 if bredd > 800 else 844}, service_workers='block', reduced_motion='reduce', color_scheme=tema, has_touch=bredd < 800, **kw)
    ctx.add_init_script(f"localStorage.getItem('sisyfos.bok') || localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))})")
    pg = ctx.new_page(); pg.js = []; pg.on('pageerror', lambda e: pg.js.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 10, 23, 10, 0)); start(pg); return pg
def start(pg):
    pg.goto(URL); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(600); pg.evaluate('() => document.fonts.ready')
VYER = [
    ('vecka', lambda p: tid(p, 'week')), ('månad', lambda p: tid(p, 'month')), ('dag', lambda p: tid(p, 'day')),
    ('projekt', lambda p: sida(p, 'projekt')), ('projektsidan', lambda p: akt(p, 'openProject', p='proj1')), ('fast pris', lambda p: akt(p, 'openProject', p='projF')),
    ('kunder', lambda p: sida(p, 'kunder')), ('underlag', lambda p: rapport(p, 'invoice')), ('månadsöversikt', lambda p: rapport(p, 'overview')), ('historik', lambda p: rapport(p, 'history')),
    ('inställningar', lambda p: sida(p, 'installningar')), ('dialog', lambda p: (tid(p, 'week'), akt(p, 'costAdd', key='proj1~upg1|2026-10-20'))),
    ('markerat projekt', lambda p: (tid(p, 'month'), ev(p, "() => { closeDlg(); st.mproj = 'proj1'; render(); }"))),
]

# ── kontrasten: alla texter med sina rutor, sedan en bild utan text
TEXTER = """() => { const ut = [], W = innerWidth, H = innerHeight, c = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgb = s => { c.clearRect(0, 0, 1, 1); c.fillStyle = s; c.fillRect(0, 0, 1, 1); const d = c.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while (n = w.nextNode()) { const e = n.parentElement, t = n.data.trim(); if (!t || !e || e.closest('script,style,svg,option,.nonote,.paper,[disabled],[aria-disabled=true],[hidden]')) continue;
    let o = 1; for (let x = e; x; x = x.parentElement) o *= +getComputedStyle(x).opacity; if (o < 1) continue;
    const r = document.createRange(); r.selectNodeContents(n); const q = r.getClientRects()[0]; if (!q || q.width < 4 || q.left < 0 || q.top < 0 || q.right > W || q.bottom > H) continue;
    if (!e.contains(document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2))) continue;
    const s = getComputedStyle(e); ut.push({ t: t.slice(0, 30), k: e.tagName + '.' + e.className, c: rgb(s.color), r: [q.left, q.top, q.right, q.bottom], f: parseFloat(s.fontSize), w: +s.fontWeight }); }
  return ut; }"""
def lum(p):
    a = [(v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in p[:3]]
    return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]
def kontrast(pg):
    """{(text, klass): (kontrast, krav)} – sämsta bildpunkten bakom texten"""
    pg.wait_for_timeout(150); pg.evaluate("() => { document.activeElement?.blur?.(); const t = document.querySelector('#toast'); if (t) t.hidden = true; }")
    T = pg.evaluate(TEXTER)
    st = pg.add_style_tag(content='*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-decoration-color:transparent!important}'); pg.wait_for_timeout(120)
    im = Image.open(io.BytesIO(pg.screenshot(animations='disabled', caret='hide'))).convert('RGB'); st.evaluate('e => e.remove()'); ut = {}
    for x in T:
        l, t, r, u = x['r']; h = u - t; px = im.crop((int(l), int(t + h * .25), max(int(r), int(l) + 1), max(int(u - h * .25), int(t + h * .25) + 1)))
        farger = sorted(px.getcolors(1 << 20), key=lambda q: -q[0]); tot = sum(n for n, _ in farger)
        # enstaka bildpunkter (en linje, en kant) räknas inte
        bak = [c for n, c in farger if n >= tot * .02] or [farger[0][1]]; bak += [tuple(sorted((c for _, c in farger), key=lum)[i]) for i in (len(farger) // 20, -1 - len(farger) // 20)]
        a = x['c'][3]; v = 99
        for c in bak:
            f = [x['c'][i] * a + c[i] * (1 - a) for i in range(3)]; A, B = sorted((lum(f), lum(c)), reverse=True); v = min(v, (A + .05) / (B + .05))
        k = (x['t'], x['k']); ut[k] = min(ut.get(k, (99, 0)), (round(v, 2), 3 if x['f'] >= 24 or (x['f'] >= 18.6 and x['w'] >= 700) else 4.5))
    return ut

with sync_playwright() as p:
    b = p.chromium.launch()
    # ── valet
    pg = oppna(b)
    ok(look(pg) == 'glas', 'nystartad enhet: Glas är standard'); ev(pg, "() => lookSet('klassisk')"); ok(look(pg) == '', 'Klassisk går att välja')
    BOK_JS = "async () => { const v = await kvGet('bok'); return typeof v === 'string' ? v : JSON.stringify(v); }"
    ev(pg, '() => save()'); pg.clock.run_for(400); pg.wait_for_timeout(300); fore = ev(pg, BOK_JS)
    sida(pg, 'installningar'); pg.evaluate("() => document.querySelector('[name=setLook][value=glas]').click()"); pg.clock.run_for(400); pg.wait_for_timeout(300)
    ok(look(pg) == 'glas' and pg.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--g1') !== ''"), 'Inställningar → Utseende → Glas')
    efter = ev(pg, BOK_JS)
    ok(fore and fore == efter, 'boken i IndexedDB är oförändrad')
    ev(pg, "() => lookSet('klassisk')"); ok('"look"' not in ev(pg, '() => JSON.stringify(S)') and 'klassisk' in pg.evaluate("() => localStorage.getItem('sisyfos.enhet')"), 'valet ligger på enheten, inte i boken eller en säkerhetskopia')
    ev(pg, "() => lookSet('glas')"); start(pg); ok(look(pg) == 'glas', 'sitter kvar efter omladdning')
    tid(pg, 'week'); shell(pg, 'mörkt'); ok(look(pg) == 'glas' and pg.evaluate("() => document.documentElement.dataset.theme") == 'dark', 'mörkt i smartshell: fortfarande Glas')
    shell(pg, 'klassisk'); ok(look(pg) == '' and pg.evaluate("() => document.documentElement.dataset.theme") == 'dark' and not pg.evaluate("() => document.documentElement.style.getPropertyValue('--g1')"), 'klassisk i smartshell: fortfarande mörkt, inga färger kvar')
    start(pg); ok(look(pg) == '', 'Klassisk sitter kvar efter omladdning')
    sida(pg, 'installningar'); shell(pg, 'glas'); ok(look(pg) == 'glas' and pg.evaluate("() => document.querySelector('[name=setLook]:checked').value") == 'glas', 'glas i smartshell ändrar också knappen i Inställningar')
    ok(not pg.js, f'inga skriptfel {pg.js or ""}'); pg.context.close()
    främ = json.loads(json.dumps(BOK)); främ['prefs']['look'] = '"><img src=x onerror=alert(1)>'
    pg = oppna(b, bok=främ); ok(look(pg) == 'glas' and not pg.js, 'ett ogiltigt värde i en bok ger standard'); pg.context.close()

    # ── styrkan: låst på 30 %, upplåst följer den reglaget
    pg = oppna(b); sida(pg, 'installningar'); VAR = "() => { const c = getComputedStyle(document.documentElement); return [c.getPropertyValue('--panel').trim(), c.getPropertyValue('--glow').trim()]; }"; bas = pg.evaluate(VAR)
    dra = lambda v: pg.evaluate("v => { const r = document.querySelector('#setTone'); r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); }", v)
    ok(bas == ['rgb(255 255 255 / .74)', '30%'] and pg.is_disabled('#setTone') and pg.input_value('#setTone') == '30', f'styrkan är låst på 30 % {bas}')
    pg.check('#setToneOn'); ok(pg.is_enabled('#setTone') and pg.evaluate(VAR) == bas, 'upplåst: samma utseende tills reglaget dras')
    dra(100); a = pg.evaluate(VAR); dra(0); c = pg.evaluate(VAR); ok(a == ['rgb(255 255 255 / 0.420)', '66.0%'] and c == ['rgb(255 255 255 / 0.920)', '0.0%'], f'reglaget ändrar ytor och färg {c} – {a}')
    dra(60); ok(pg.inner_text('#toneOut') == '60 %' and '"tone"' not in ev(pg, '() => JSON.stringify(S)'), 'procenten visas, inget sparas i boken')
    v60 = pg.evaluate(VAR); start(pg); sida(pg, 'installningar'); ok(pg.evaluate(VAR) == v60 and pg.input_value('#setTone') == '60', 'sitter kvar efter omladdning')
    pg.evaluate("() => document.querySelector('[name=setLook][value=klassisk]').click()"); ok(not pg.is_visible('#setTone'), 'reglaget syns inte i Klassisk')
    pg.evaluate("() => document.querySelector('[name=setLook][value=glas]').click()"); pg.uncheck('#setToneOn'); ok(pg.evaluate(VAR) == bas and pg.is_disabled('#setTone') and pg.input_value('#setTone') == '30', 'låst igen: tillbaka till 30 %')
    pg.context.close()

    # ── bakgrundens färger, mot en egen uträkning
    pg = oppna(b); ev(pg, "() => lookSet('glas')")
    vantat = ev(pg, """() => { const s = {}; for (const e of E.values()) if (!e.deleted && e.hours > 0 && e.person === me() && e.date >= '2026-09-26' && e.date <= '2026-10-23') s[e.projectId] = (s[e.projectId] || 0) + e.hours;
        return Object.entries(s).sort((a, b) => b[1] - a[1]).map(x => proj(x[0])).filter(P => P.status === 'active' && !P.internal && P.kind !== 'absence').map(P => `var(--p${P.color % 8})`); }""")
    har = ev(pg, '() => glowCols()'); ok(len(vantat) >= 3 and har[:len(set(vantat))] == list(dict.fromkeys(vantat)) and len(set(har)) == 5, f'färgerna följer projektens tid: {har}')
    ok(ev(pg, "() => [glowCol({ color: '#000000' }), glowCol({ color: '#ffff00' })]") == ['hsl(0 0% var(--gl))', 'hsl(60 70% var(--gl))'], 'egna färger får temats ljushet')
    ev(pg, "() => { proj('proj2').status = 'closed'; proj('proj1').color = 6; save(); }"); g = "() => document.documentElement.style.getPropertyValue('--g1')"
    forst = pg.evaluate(g); pg.clock.run_for(5000); snart = pg.evaluate(g); pg.clock.run_for(60000)
    ok(forst == snart != pg.evaluate(g), 'räknas om efter en ändring, högst en gång i minuten')
    pg.context.close()

    # ── utskrift, papper, oskärpa och reserv
    PAPPER = """() => [...document.querySelectorAll('.paper, .paper *')].map(e => { const c = getComputedStyle(e); return [e.tagName, c.color, c.backgroundColor, c.borderTop, c.borderBottom, c.boxShadow, c.borderRadius].join('|'); })"""
    for tema in ('light', 'dark'):
        pg = oppna(b, tema=tema); rapport(pg, 'diary', pid='proj1', custom=True, **{'from': '2026-10-01', 'to': '2026-10-31'}, lay='week', empty=True); A = pg.evaluate(PAPPER)
        pg.emulate_media(media='print'); pg.wait_for_timeout(100); P1 = pg.screenshot(animations='disabled'); pg.emulate_media(media='screen')
        ev(pg, "() => lookSet('glas')"); B = pg.evaluate(PAPPER); ok(len(A) > 50 and A == B, f'{tema}: pappret i rapporten är detsamma ({len(A)} element)')
        pg.emulate_media(media='print'); pg.wait_for_timeout(100); ok(lika(pg.screenshot(animations='disabled'), P1), f'{tema}: utskriften är densamma'); pg.emulate_media(media='screen')
        tid(pg, 'week'); ok(pg.evaluate("() => [...document.querySelectorAll('.row, .row *, .cell, .mc')].every(e => getComputedStyle(e).backdropFilter === 'none')"), f'{tema}: ingen oskärpa på rader och celler')
        c = pg.context.new_cdp_session(pg); alfa = "() => { const e = document.createElement('i'); e.style.background = 'var(--panel)'; document.body.append(e); const c = document.createElement('canvas').getContext('2d'); c.fillStyle = getComputedStyle(e).backgroundColor; c.fillRect(0, 0, 1, 1); e.remove(); return c.getImageData(0, 0, 1, 1).data[3] / 255; }"
        a0 = pg.evaluate(alfa); c.send('Emulation.setEmulatedMedia', {'features': [{'name': 'prefers-reduced-transparency', 'value': 'reduce'}, {'name': 'prefers-color-scheme', 'value': tema}]})
        a1 = pg.evaluate(alfa); ok(a0 < .8 and a1 >= .85, f'{tema}: mindre genomskinlighet på begäran ({a0:.2f} → {a1:.2f})'); pg.context.close()

    # ── kontrasten. Det Klassisk redan har under gränsen får inte bli sämre i Glas
    grell = json.loads(json.dumps(BOK))
    for P, f in zip([x for x in grell['register']['projects'] if not x.get('internal') and x.get('kind') != 'absence'], ('#000000', '#ffffff', '#ffee00', '#00ffff', '#ff0000')): P['color'] = f
    for namn, bok in (('testboken', BOK), ('grella projektfärger', grell)):
        for bredd in (1280, 390):
            for tema in ('light', 'dark'):
                pg = oppna(b, bredd, tema, bok); n = 0; svag = {}
                for vy, gor in VYER:
                    ev(pg, "() => { st.mproj = null; lookSet('klassisk'); }"); gor(pg); K = kontrast(pg)
                    ev(pg, "() => { st.mproj = null; lookSet('glas'); }"); gor(pg); G = kontrast(pg); n += len(G)
                    for k, (v, krav) in G.items():
                        if v < krav and v < K.get(k, (99,))[0] - .05: svag[(vy, *k)] = (v, K.get(k, (0,))[0])
                ok(n > 300 and not svag, f'kontrast {namn} {bredd} {tema}: {n} texter' + (f', {len(svag)} för svaga: ' + '; '.join(f'{k} {v}' for k, v in sorted(svag.items(), key=lambda q: q[1][0])[:14]) if svag else ''))
                ok(not pg.js, f'inga skriptfel {pg.js or ""}'); pg.context.close()

    # ── skärmbilder för ögat, och ritningstiden
    for bredd in (1280, 768, 390):
        for tema in ('light', 'dark'):
            pg = oppna(b, bredd, tema)
            for v in ('klassisk', 'glas'):
                ev(pg, 'v => lookSet(v)', v); tid(pg, 'week'); pg.wait_for_timeout(200); pg.screenshot(path=str(BILDER / f'glas-{bredd}-{tema}-{v}.png'))
            pg.context.close()
    # rullar veckovyn och räknar millisekunder per bildruta, utan låst klocka. Säger inget om en gammal platta – prova den för hand
    for bredd in (1280, 390):
        ctx = b.new_context(viewport={'width': bredd, 'height': 900}, service_workers='block'); ctx.add_init_script(f"localStorage.getItem('sisyfos.bok') || localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(BOK))})")
        pg = ctx.new_page(); start(pg); ms = {}
        for v in ('klassisk', 'glas', 'klassisk', 'glas'):
            ev(pg, 'v => lookSet(v)', v); tid(pg, 'week'); pg.wait_for_timeout(300)
            ms.setdefault(v, []).append(round(pg.evaluate("""async () => { const m = document.querySelector('#main'), s = document.querySelector('.board-scroll'), t = performance.now(); let n = 0;
                for (; n < 60; n++) { m.scrollTop = (n % 30) * 12; s.scrollTop = (n % 30) * 8; await new Promise(r => requestAnimationFrame(r)); } return (performance.now() - t) / n; }"""), 1))
        print(f'    ritningstid {bredd} px, ms per bildruta: {ms}', flush=True); ctx.close()
    b.close()
print('ALLT GRÖNT' if not fel else f'{fel} FEL'); sys.exit(1 if fel else 0)
