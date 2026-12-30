#!/usr/bin/env python3
"""
Tidfull – uppgraderingen till det senaste filformatet (15 sedan 0.24.0) från riktiga gamla versioner, och gamla enheter mot en bok i det nya formatet.

De gamla versionerna hämtas ur git (0.20.6, 0.21.2, 0.21.3, 0.22.0 och 0.23.0) och körs mot den riktiga servern (php -S):
  1  direkt uppgradering med tre veckors osynkad tid, ett nytt projekt, en kostnad och en hanterad period – medan en enhet i
     den nya versionen har skrivit tid och sparat en rapport i historiken (boken i kontot är då i det nya formatet)
  2  samma sak när ingen annan enhet har uppgraderats (boken i kontot är kvar i det gamla formatet)
  3  den gamla enheten försöker synka utan att ha uppgraderats: kontots bok rörs inte, enhetens tid ligger kvar, och allt
     kommer med när den till slut laddar om
  4  den gamla appen loggar in på nytt i ett konto med det nya formatet, och importerar en fil i det: den säger ifrån
  5  den gamla versionen i en flik och den nya i en annan i samma webbläsare: den gamla fliken skriver inte över den nya bokens
     innehåll, varken på enheten eller i kontot
  6  med service workern på: sidan byter version vid omladdningen och boken följer med

Kör:  python3 test/uppgradering_test.py [version …]     (startar servern själv; kräver php och git-historiken)
"""
import json, pathlib, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
src = (ROT / 'test' / 'rattning2_test.py').read_text(encoding='utf-8').split("\ndelar = sys.argv[1:]")[0]
H = {'__file__': str(ROT / 'test' / 'rattning2_test.py'), '__name__': 'hjalp'}; exec(compile(src, 'rattning2_test.py', 'exec'), H)
Server, ev, ok, akt, synka, registrera, logga_in, BOK, PW, WEB_JS, fel = (H[k] for k in 'Server ev ok akt synka registrera logga_in BOK PW WEB_JS fel'.split())
REF = {'0.20.6': '38d5495', '0.21.2': '1323bff', '0.21.3': 'abb723e', '0.22.0': 'a219ddb', '0.23.0': '17649c2'}
FORM = {'0.22.0': 13, '0.23.0': 14}  # äldre: 12
NF = int((ROT / 'index.html').read_text(encoding='utf-8').split('FORMAT_VERSION = ')[1].split(',')[0].split(';')[0])
NY = (ROT / 'index.html').read_text(encoding='utf-8').split("APP_VERSION = '")[1].split("'")[0]
VER = "() => document.querySelector('#alfaBtn .v-num')?.textContent"
DAGAR = [f'2026-12-{d:02d}' for d in range(9, 31)]
SYNK = "() => /ynkad|Sparad p|Sparad i kontot/.test(document.querySelector('#saveState .t')?.textContent || '') && SISYFOS.st.web?.rev >= 1"

def gammal(ref, fil='index.html'):
    g = subprocess.run(['git', 'show', f'{ref}:{fil}'], cwd=ROT, capture_output=True); return g.stdout if g.returncode == 0 else None

def main(vill):
    S = Server(); pub, sw = pathlib.Path(S.web, 'index.html'), pathlib.Path(S.web, 'sw.js'); ny, nysw = pub.read_bytes(), sw.read_bytes()
    for f in ROT.glob('*.png'): shutil.copy(f, S.web)  # service workern cachar ikonerna; saknas en installeras den inte
    with sync_playwright() as p:
        br = p.chromium.launch()
        def sida(c, html=None, url=S.url + '?test'):
            """html = den gamla versionen som en cachad sida: allt annat (api.php) går till servern"""
            pg = c.new_page(); pg.fel = []; pg.on('pageerror', lambda e: pg.fel.append(str(e)))
            if html is not None: pg.route(lambda u: u.split('?')[0] == S.url, lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
            pg.goto(url); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(600); return pg
        def ctx(bok=None, **k):
            c = br.new_context(**{'service_workers': 'block', 'viewport': {'width': 1280, 'height': 900}, **k})
            if bok: c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))}); localStorage.setItem('lagd', '1'); }}")
            return c
        def konto(T, email):
            """Skapa konto i en gammal version: guiden (0.20.7–) eller dialogerna före den"""
            akt(T, 'webReg'); T.fill('#wInv', S.kod()); T.fill('#wEmail', email); T.click('#dlg .btn.primary'); T.wait_for_selector('#encPw', timeout=20000)
            T.fill('#encPw', PW); T.fill('#encPw2', PW); T.click('#dlg .btn.primary'); T.wait_for_selector('.rk-key', timeout=30000)
            T.fill('#rkLast', T.inner_text('.rk-key').replace('\n', '').replace(' ', '')[-4:]); T.click('#dlg [data-act=rkConfirm]'); T.wait_for_function(SYNK, timeout=30000); T.wait_for_timeout(300)
        def osynkat(T):
            ev(T, """(ds) => { ds.forEach((d, i) => setCell('proj1~upg2', d, { hours: 1 + i % 4, note: 'osynkad ' + d })); setCell('proj1~upg2', ds[3], { hours: 7 });
              const P = JSON.parse(JSON.stringify(proj('proj1'))); Object.assign(P, { id: 'projN', number: '2026-99', name: 'Osynkat projekt', tasks: [{ id: 'uppgN', name: 'Skiss', billable: true }] }); R().projects.push(P); save(); derive();
              setCell('projN~uppgN', ds[1], { hours: 3, note: 'nytt projekt' }); costPut({ date: ds[2], projectId: 'proj1', taskId: 'upg2', text: 'Osynkad kostnad', amount: 750, markup: 0 }); hdSet('proj3', '2026-10-01', '2026-10-09', true); save(); return 1; }""", DAGAR)
            T.wait_for_timeout(900)
        LAS = "(ds) => [ds.map(d => [d, cell('proj1~upg2', d)?.hours, cell('proj1~upg2', d)?.note]), cell('projN~uppgN', ds[1])?.hours, [...COST.values()].filter(c => c.text === 'Osynkad kostnad' && !c.deleted).length, !!handled('proj3', '2026-10-05')]"
        def anvand(M):
            """Den nya enheten: tid, och en rapport i historiken"""
            ev(M, "() => { setCell('proj1~upg1', '2026-12-10', { hours: 2, note: 'från mobilen' }); return 1; }"); M.evaluate("() => { document.getElementById('tb')?.remove(); document.body.insertAdjacentHTML('beforeend', '<button id=tb data-act=forceHandle data-p=proj1 data-ym=2026-10>x</button>'); document.getElementById('tb').click(); }"); M.wait_for_timeout(300); synka(M)
        FMT = "async () => { const w = await kvGet('web'); return [JSON.parse(w.base).version, w.rev]; }"
        def allt(T, facit, namn, *andra, rapp=1):
            for x in (T, *andra): ok(ev(x, LAS, DAGAR) == facit, f'{namn}: osynkad tid, projekt, kostnad och hanterad period finns ({"enheten" if x is T else "andra enheten"})')
            ok(all(ev(x, "() => [S.version, REPS().length]") == [NF, rapp] for x in (T, *andra)), f'{namn}: format {NF} och historiken hel')

        for v in vill:
            html = gammal(REF[v])
            if html is None: print(f'--   hoppar över {v} (historiken finns inte i den här klonen)'); continue
            html = html.replace(b'https://tidfull.se', S.url.rstrip('/').encode()).decode(); mejl = lambda n: f'{n}-{v.replace(".", "")}@example.se'
            # ── 1 och 3
            c = ctx(BOK); T = sida(c, html); ok(T.evaluate(VER) == v and ev(T, '() => S.version') == FORM.get(v, 12), f'{v}: öppen i format {FORM.get(v, 12)}')
            konto(T, mejl('ett')); M = sida(ctx()); logga_in(M, mejl('ett')); T.route('**/api.php*', lambda r: r.abort())
            osynkat(T); facit = ev(T, LAS, DAGAR); ok(facit[1:] == [3, 1, True] and all(x[1] for x in facit[0]), f'{v}: osynkat arbete inlagt'); anvand(M); f, rev = ev(M, FMT); ok(f == NF, f'{v} · 1: boken i kontot är i format {NF} (version {rev})')
            T.unroute('**/api.php*'); ev(T, "() => { save(); return 1; }"); akt(T, 'webSyncNow'); T.wait_for_timeout(2500)
            t = T.inner_text('#saveState .t'); ok('nyare' in t, f'{v} · 3: den gamla appen säger ifrån ({t!r})')
            for _ in range(2): ev(T, "() => { setCell('proj1~upg2', '2026-12-31', { hours: 1 + (cell('proj1~upg2', '2026-12-31')?.hours || 0) }); return 1; }"); T.wait_for_timeout(400); akt(T, 'webSyncNow'); T.wait_for_timeout(1200)
            akt(M, 'webSyncNow'); M.wait_for_timeout(1200); ok(ev(M, FMT) == [NF, rev], f'{v} · 3: kontots bok är orörd (version {ev(M, FMT)[1]})')
            T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); T.wait_for_timeout(2500); ok(T.evaluate(VER) == v and ev(T, LAS, DAGAR) == facit and T.is_hidden('#dlg'), f'{v} · 3: omladdad ur cachen – tiden ligger kvar på enheten')
            ok(not T.fel, f'{v}: inga skriptfel i den gamla ({T.fel[:1]})')
            T.close(); T = sida(c); T.wait_for_function(SYNK, timeout=30000); T.wait_for_timeout(800); synka(M); synka(T)
            ok(T.evaluate(VER) == NY, f'{v} · 1: uppgraderad till {NY}'); allt(T, facit, f'{v} · 1', M)
            ok(all(ev(x, "() => [cell('proj1~upg1', '2026-12-10')?.hours, cell('proj1~upg2', '2026-12-31')?.hours, !!handled('proj1', '2026-10-14')]") == [2, 2, True] for x in (T, M)), f'{v} · 1: den andra enhetens tid och hantering också')
            n = T.evaluate("() => new Promise(r => { const q = indexedDB.open('sisyfos'); q.onsuccess = () => { const t = q.result.transaction('snaps').objectStore('snaps').getAll(); t.onsuccess = () => { r(t.result.map(x => [x.reason, JSON.parse(x.raw).version])); q.result.close(); }; }; })")
            ok([f'Före uppgradering från format {FORM.get(v, 12)}', FORM.get(v, 12)] in n, f'{v} · 1: ögonblicksbild före uppgraderingen')
            ok(ev(T, "() => canon(S.register) ") == ev(M, "() => canon(S.register)"), f'{v} · 1: samma register på båda enheterna')
            ok(ev(T, "() => REPS()[0].chk === repSig(REPS()[0])"), f'{v} · 1: rapporten stämmer med boken')
            ok(not T.fel and not M.fel, f'{v} · 1: inga skriptfel ({T.fel[:1]}{M.fel[:1]})')
            # ── 4: ny inloggning från den gamla appen, och en fil
            c4 = ctx(); G = sida(c4, html); akt(G, 'webLogin'); G.fill('#wEmail', mejl('ett')); G.fill('#wPw', PW); G.click('#dlg [data-act=webLoginGo]'); G.wait_for_timeout(5000)
            t = (G.inner_text('#dlg') if G.is_visible('#dlg') else '') + ' ' + G.inner_text('#saveState .t'); rev = ev(M, FMT)[1]
            ok('nyare' in t, f'{v} · 4: inloggningen säger att boken är nyare ({t[-160:]!r})')
            G.wait_for_timeout(6500); akt(M, 'webSyncNow'); M.wait_for_timeout(1200); ok(ev(M, FMT) == [NF, rev] and ev(M, LAS, DAGAR) == facit, f'{v} · 4: kontots bok är orörd efteråt')
            c4.close(); c5 = ctx(BOK); G = sida(c5, html); akt(G, 'importBook'); G.set_input_files('#imFile', str(ROT / 'test' / 'bocker' / f'format-{NF}.json')); G.click('#dlg [data-act=doImport]'); G.wait_for_timeout(600)
            t = G.inner_text('#dlg') + G.inner_text('#toast'); ok('nyare version' in t and ev(G, '() => R().book.name') == 'Testbok format 12', f'{v} · 4: en fil i format {NF} öppnas inte och ersätter inget'); c5.close()
            T.context.close(); M.context.close()
            # ── 2: ingen annan enhet
            c = ctx(BOK); T = sida(c, html); konto(T, mejl('tva')); T.route('**/api.php*', lambda r: r.abort()); osynkat(T); facit = ev(T, LAS, DAGAR); T.close()
            T = sida(c); T.wait_for_function(SYNK, timeout=30000); T.wait_for_timeout(500); M = sida(ctx()); logga_in(M, mejl('tva')); allt(T, facit, f'{v} · 2', M, rapp=0); ok(not T.fel, f'{v} · 2: inga skriptfel ({T.fel[:1]})'); M.context.close(); T.context.close()
            # ── 5: två flikar i samma webbläsare
            c = ctx(BOK); T = sida(c, html); konto(T, mejl('fem')); ev(T, "() => { setCell('proj1~upg2', '2026-12-09', { hours: 4, note: 'i gamla fliken' }); return 1; }"); T.wait_for_timeout(500)
            N = sida(c); N.wait_for_function(SYNK, timeout=30000); ok(ev(N, "() => [S.version, cell('proj1~upg2', '2026-12-09')?.hours]") == [NF, 4], f'{v} · 5: den nya fliken har den gamla flikens tid')
            anvand(N); T.wait_for_timeout(600); N.close()  # den nya fliken är stängd när den gamla fortsätter
            try: ev(T, "() => { if (S.version === " + str(FORM.get(v, 12)) + ") { setCell('proj1~upg2', '2026-12-11', { hours: 5, note: 'gamla fliken efteråt' }); st.web && st.webS; } return 1; }")
            except Exception: pass
            T.wait_for_timeout(700); akt(T, 'webSyncNow'); T.wait_for_timeout(2500); N = sida(c); N.wait_for_function(SYNK, timeout=30000); synka(N)
            lag = N.evaluate("() => new Promise(r => { const q = indexedDB.open('sisyfos'); q.onsuccess = () => { const t = q.result.transaction('kv').objectStore('kv').get('bok'); t.onsuccess = () => { r(JSON.parse(t.result.raw).version); q.result.close(); }; }; })")
            M = sida(ctx()); logga_in(M, mejl('fem'))
            K = "() => [S.version, REPS().length, cell('proj1~upg1', '2026-12-10')?.hours, cell('proj1~upg2', '2026-12-09')?.hours]"
            ok(lag == NF and ev(N, K) == [NF, 1, 2, 4] == ev(M, K), f'{v} · 5: den gamla fliken skrev inte över något, på enheten eller i kontot ({lag}, {ev(N, K)}, {ev(M, K)})')
            T.unroute_all(); T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); T.wait_for_timeout(1500); ok(ev(T, K) == [NF, 1, 2, 4], f'{v} · 5: den gamla fliken visar samma bok när den laddats om'); M.context.close(); c.close()
            # ── 6: med service workern
            pub.write_bytes(html.encode()); sw.write_bytes(gammal(REF[v], 'sw.js')); c = ctx(BOK, service_workers='allow'); T = sida(c); T.wait_for_timeout(1500); T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); ok(T.evaluate(VER) == v and T.evaluate('() => !!navigator.serviceWorker.controller'), f'{v} · 6: installerad med service worker')
            ev(T, "() => { setCell('proj1~upg2', '2026-12-09', { hours: 4, note: 'före' }); return 1; }"); T.wait_for_timeout(600); pub.write_bytes(ny); sw.write_bytes(nysw)
            T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); T.wait_for_timeout(1500); ok(T.evaluate(VER) == NY and ev(T, "() => [S.version, cell('proj1~upg2', '2026-12-09')?.note]") == [NF, 'före'], f'{v} · 6: nya versionen och hela boken efter omladdningen')
            c.set_offline(True); T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); ok(T.evaluate(VER) == NY, f'{v} · 6: utan nät startar den nya versionen, inte den gamla'); c.close()
        br.close()
    S.stop()

main(sys.argv[1:] or list(REF))
print('\nAlla test gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(fel)); sys.exit(1 if fel else 0)
