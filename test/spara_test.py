#!/usr/bin/env python3
"""
Tidfull 0.21.0 – namnbytet och det enklare sparandet.

I en riktig webbläsare:
  1  en bok som 0.20.7 sparat i IndexedDB öppnas efter uppgraderingen (samma lagring, samma namn under huven)
  2  det synliga namnet är Tidfull: titeln, loggan, Om-dialogen, manifestet; service workern rensar gamla cacher
  3  bokmenyn: Konto, Säkerhetskopia, Exportera, Importera bok – inga sparposter som förut
  4  statusraden: Sparad bara på den här enheten → rutan som förklarar, med vägen till konto och säkerhetskopia
  5  Säkerhetskopia: vanlig fil (.sisyfos.json) och Skydda med lösenord (utan nycklar → Slå på kryptering)
  6  Exportera: fakturaunderlaget öppnas i Rapporter, hela boken som text
  7  Inställningar → Spara boken: läget, Konto, Säkerhetskopia och Avancerat (hopfällt), Ögonblicksbilder öppnar det
  8  återställningsnyckeln tål prefixet SISYFOS och TIDFULL (QR-koder på gamla utskrifter)
  9  skärmbilder: dator 1280, iPad 820, telefon 390 mörkt

Kör:  python3 -m http.server 8765 &  python3 test/spara_test.py
"""
import json, pathlib, re, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
BAS = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
URL = BAS + 'index.html?test'
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-12.json').read_text(encoding='utf-8'))
BILDER = ROT / 'test' / '_bilder'; BILDER.mkdir(exist_ok=True)
VER = re.search(r"APP_VERSION = '([\d.]+)'", (ROT / 'index.html').read_text(encoding='utf-8')).group(1)
GAMMAL = ROT / '_v0207'  # ignoreras av git (.gitignore: /_v*/)
fel = 0
def ev(page, fn, arg=None):
    return page.evaluate("([f, a]) => { with (window.SISYFOS) { return eval('(' + f + ')')(a); } }", [fn, arg])
def ok(cond, text):
    global fel
    print(('OK  ' if cond else 'FEL ') + text); fel += not cond

# 0.20.7 bredvid den nya – samma ursprung, alltså samma IndexedDB
GAMMAL.mkdir(exist_ok=True)
try:
    (GAMMAL / 'index.html').write_bytes(subprocess.run(['git', 'show', 'b9de5aa:index.html'], cwd=ROT, capture_output=True, check=True).stdout)
    gammal_ok = True
except Exception as e:
    print('(0.20.7 finns inte i klonen – hoppar över steg 1:', e, ')'); gammal_ok = False

try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 1280, 'height': 860}, service_workers='block', accept_downloads=True)
        pg = ctx.new_page(); js = []
        pg.on('pageerror', lambda e: js.append(str(e)))

        # ── 1: bok sparad av 0.20.7 i IndexedDB
        if gammal_ok:
            pg.goto(BAS + '_v0207/index.html?test'); pg.wait_for_selector('#saveState'); pg.wait_for_timeout(600)
            pg.evaluate("(b) => { with (window.SISYFOS) { replaceBook(migrate(b), null); save(); } }", BOK); pg.wait_for_timeout(1200)
            fore = pg.evaluate("() => [document.querySelector('#alfaBtn .v-num').textContent, window.SISYFOS.R().book.name, window.SISYFOS.log().length]")
            idb = pg.evaluate("() => new Promise(r => { const q = indexedDB.open('sisyfos'); q.onsuccess = () => { const t = q.result.transaction('kv').objectStore('kv').get('bok'); t.onsuccess = () => r(!!t.result?.raw); }; q.onerror = () => r(false); })")
            ok(fore[0] == '0.20.7' and idb, f'1: 0.20.7 har sparat boken i IndexedDB ({fore[0]}, {fore[1]})')
            pg.goto(URL); pg.wait_for_selector('#saveState'); pg.wait_for_timeout(800)
            efter = ev(pg, "() => [document.querySelector('#alfaBtn .v-num').textContent, R().book.name, log().length, !!document.querySelector('.wel-v')]")
            ok(efter[0] == VER and efter[1] == fore[1] and efter[2] == fore[2] and not efter[3], f'1: {VER} öppnar samma bok, ingen startruta ({efter})')
        else:
            pg.add_init_script(f"if (!sessionStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(BOK))}); sessionStorage.setItem('lagd', '1'); }}")
            pg.goto(URL); pg.wait_for_selector('#saveState'); pg.wait_for_timeout(800)

        # ── 2: namnet
        ok(pg.title() == 'Tidfull' and pg.inner_text('#brandBtn').strip() == 'Tidfull', f'2: titeln och loggan ({pg.title()})')
        man = json.loads((ROT / 'manifest.webmanifest').read_text(encoding='utf-8'))
        ok(man['short_name'] == 'Tidfull' and man['name'].startswith('Tidfull') and man['id'] == './', '2: manifestet (samma id – installerade appar följer med)')
        sw = (ROT / 'sw.js').read_text(encoding='utf-8')
        ok("'tidfull-' + VERSION" in sw and '/^(sisyfos|tidfull)-/' in sw, '2: service workern rensar både sisyfos- och tidfull-cacher')
        pg.click('#brandBtn'); pg.click('#menu [data-act=about]'); pg.wait_for_timeout(200)
        ok('Tidfull' in pg.inner_text('#dlg') and 'Sisyfos' not in pg.inner_text('#dlg'), '2: Om-dialogen')
        pg.click('#dlg [data-act=closeDlg]')
        txt = pg.inner_text('body')
        ok('Sisyfos' not in txt, '2: inget Sisyfos synligt på sidan')

        # ── 3: bokmenyn
        pg.click('#brandBtn'); pg.wait_for_timeout(150)
        acts = pg.eval_on_selector_all('#menu [data-act]', 'els => els.map(e => e.dataset.act)')
        ok(all(a in acts for a in ['webGo', 'backupDlg', 'exportMenu', 'importBook']), f'3: Konto, Säkerhetskopia, Exportera, Importera bok')
        ok(not any(a in acts for a in ['backupFile', 'encSave', 'webSyncNow', 'storageInfo']), '3: inga gamla sparposter (kopia, krypterad kopia, synka, spara och återställ)')
        ok('bara på den här enheten' in pg.inner_text('#menu'), '3: menyns sista rad säger var boken sparas')
        pg.click('#brandBtn'); pg.wait_for_timeout(100)

        # ── 4: statusraden
        t = pg.inner_text('#saveState .t')
        ok(re.match(r'^Sparad bara på den här enheten( · \d\d:\d\d)?$', t) is not None, f'4: statusraden ({t})')
        pg.click('#saveState'); pg.wait_for_timeout(200)
        d = pg.inner_text('#dlg')
        ok('Sparad bara på den här enheten' in d and pg.locator('#dlg [data-act=backupDlg]').count() == 1 and pg.locator('#dlg [data-act=webGo]').count() == 1, '4: rutan förklarar och visar vägen till konto och säkerhetskopia')
        pg.screenshot(path=str(BILDER / 'spara-statusruta-1280.png'))

        # ── 5: säkerhetskopian
        pg.click('#dlg [data-act=backupDlg]'); pg.wait_for_timeout(200)
        ok(pg.locator('#dlg h2').inner_text() == 'Säkerhetskopia' and not pg.is_checked('#bkProt'), '5: Säkerhetskopia, utan lösenord som förval')
        pg.screenshot(path=str(BILDER / 'spara-sakerhetskopia-1280.png'))
        with pg.expect_download() as dl:
            pg.click('#dlg [data-act=backupGo]')
        f = dl.value.suggested_filename
        data = json.loads(open(dl.value.path(), encoding='utf-8').read())
        ok(f.endswith('.sisyfos.json') and data['format'] == 'sisyfos', f'5: vanlig säkerhetskopia ({f})')
        pg.wait_for_timeout(300)
        ok(ev(pg, "() => !!st.meta.lastBackup"), '5: senaste säkerhetskopian noterad')
        ev(pg, "() => closeDlg()"); pg.click('#brandBtn'); pg.click('#menu [data-act=backupDlg]'); pg.wait_for_timeout(150)
        pg.check('#bkProt'); pg.click('#dlg [data-act=backupGo]'); pg.wait_for_timeout(200)
        ok('Slå på kryptering' in pg.inner_text('#dlg h2'), '5: Skydda med lösenord utan nycklar → välj lösenord först')
        ev(pg, "() => closeDlg()")

        # ── 6: Exportera
        pg.click('#brandBtn'); pg.click('#menu [data-act=exportMenu]'); pg.wait_for_timeout(150)
        tabs = pg.eval_on_selector_all('#dlg [data-act=exportGo]', 'els => els.map(e => e.dataset.tab)')
        ok(tabs == ['invoice', 'diary'] and pg.locator('#dlg [data-act=exportBook]').count() == 1, f'6: fakturaunderlag, projektdagbok, hela boken ({tabs})')
        ok(pg.locator('#dlg [data-act=exportSie]').count() == (1 if (lambda i: i.get('on') and i.get('accepted'))(BOK['register']['book'].get('invoicing') or {}) else 0), '6: SIE bara med utfärdade fakturor')
        pg.screenshot(path=str(BILDER / 'spara-exportera-1280.png'))
        pg.click('#dlg [data-act=exportGo][data-tab=invoice]'); pg.wait_for_timeout(300)
        ok(ev(pg, "() => st.page") == 'rapporter' and ev(pg, "() => rep().tab") == 'invoice' and pg.is_hidden('#dlg'), '6: fakturaunderlaget öppnas i Rapporter')
        pg.click('#brandBtn'); pg.click('#menu [data-act=exportMenu]'); pg.click('#dlg [data-act=exportBook]'); pg.wait_for_timeout(150)
        ok('Hela boken som text' in pg.inner_text('#dlg h2') and '"format"' in pg.input_value('#exTxt'), '6: hela boken som text (JSON)')
        ev(pg, "() => closeDlg()")

        # ── 7: Inställningar → Spara boken
        pg.click('#brandBtn'); pg.click('#menu [data-act=webGo]'); pg.wait_for_selector('#set-web'); pg.wait_for_timeout(600)
        ok(pg.inner_text('#set-web') == 'Konto' and 'Sparad bara på den här enheten' in pg.inner_text('#svMode'), '7: Konto … går till Inställningar → Spara boken → Konto, läget överst')
        ok(pg.locator('#webBox [data-act=webReg]').count() == 1 and pg.locator('#webBox [data-act=webLogin]').count() == 1 or 'svarar inte' in pg.inner_text('#webBox'), '7: Logga in och Skapa konto (eller: servern svarar inte – http.server kör inte PHP)')
        ok(pg.locator('#set-backup').count() == 1 and pg.locator('#safeBox [data-act=backupDlg]').count() == 1, '7: Säkerhetskopia')
        ok(not pg.eval_on_selector('#set-adv', 'e => e.open') and pg.is_hidden('#set-snaps'), '7: Avancerat hopfällt')
        ok(pg.locator('#set-adv [data-act=encSetup]').count() == 1 and pg.locator('#set-adv [data-act=askPersist], #set-adv .sf-row').count() > 2, '7: kryptering och lagringen under Avancerat')
        pg.locator('#set-book').screenshot(path=str(BILDER / 'spara-installningar-1280.png'))
        ev(pg, "() => { st.advOpen = false; }")
        ev(pg, "() => { st.page = 'tid'; render(); }"); pg.wait_for_timeout(200)
        ev(pg, "() => { st.loadErr = 'prov'; }")
        pg.evaluate("() => { const b = document.createElement('button'); b.dataset.act = 'snapsGo'; b.id = 'provSnaps'; document.body.append(b); }")
        pg.click('#provSnaps'); pg.wait_for_selector('#set-snaps'); pg.wait_for_timeout(500)
        ok(pg.eval_on_selector('#set-adv', 'e => e.open') and pg.is_visible('#set-snaps'), '7: Ögonblicksbilder öppnar Avancerat')
        pg.locator('#set-book').screenshot(path=str(BILDER / 'spara-avancerat-1280.png'))

        # ── 8: återställningsnyckeln
        k = 'ABCD-EFGH-JKMN-PQRS-TVWX-YZ01-2345-6789'
        r = [ev(pg, f"(x) => !!rkParse(x)", x) for x in [k, 'SISYFOS ' + k, 'TIDFULL ' + k, 'tidfull ' + k.lower()]]
        ok(all(r), f'8: nyckeln med och utan prefix ({r})')

        # ── 9: iPad och telefon
        for (w, h, namn, morkt) in [(820, 1180, 'ipad', False), (390, 844, 'telefon', True)]:
            c2 = b.new_context(viewport={'width': w, 'height': h}, service_workers='block', color_scheme='dark' if morkt else 'light', has_touch=w < 900, is_mobile=w < 500)
            c2.add_init_script(f"if (!sessionStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(BOK))}); sessionStorage.setItem('lagd', '1'); }}")
            p2 = c2.new_page(); p2.on('pageerror', lambda e: js.append(str(e)))
            p2.goto(URL); p2.wait_for_selector('#saveState'); p2.wait_for_timeout(800)
            p2.click('#brandBtn'); p2.wait_for_timeout(200); p2.screenshot(path=str(BILDER / f'spara-meny-{namn}.png'))
            p2.click('#brandBtn'); p2.wait_for_timeout(100)
            p2.click('#saveState'); p2.wait_for_timeout(200)
            ok(p2.is_visible('#dlg') and 'Sparad bara på den här enheten' in p2.inner_text('#dlg'), f'9: {namn}: statusraden (pricken) öppnar rutan')
            p2.screenshot(path=str(BILDER / f'spara-statusruta-{namn}.png'))
            p2.click('#dlg [data-act=backupDlg]'); p2.wait_for_timeout(200); p2.screenshot(path=str(BILDER / f'spara-sakerhetskopia-{namn}.png'))
            p2.click('#dlg [data-act=closeDlg]')
            ev(p2, "() => { st.page = 'installningar'; st.toBook = true; render(); }"); p2.wait_for_selector('#set-web'); p2.wait_for_timeout(600)
            p2.locator('#set-book').screenshot(path=str(BILDER / f'spara-installningar-{namn}.png'))
            ovf = p2.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1")
            ok(not ovf, f'9: {namn}: inget sidled')
            c2.close()

        ok(not js, f'inga sidfel {js[:3]}')
        b.close()
finally:
    shutil.rmtree(GAMMAL, ignore_errors=True)

print('\nAllt OK' if not fel else f'\n{fel} FEL'); sys.exit(1 if fel else 0)
