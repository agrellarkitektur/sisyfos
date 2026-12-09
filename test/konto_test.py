#!/usr/bin/env python3
"""Sisyfos 0.20.7 – startrutan med tre val, exemplet i eget fönster och Skapa konto som guide i tre steg.

  1 Startrutan: tre val + importlänk, ingen exempelbok bakom (tom platshållare), inget sparas förrän man väljer.
  2 Exemplet öppnas i en iframe (?exempel): exempelboken syns där, ändringar sparas inte, inget hamnar i den
    riktiga lagringen, inloggning och import är spärrade; stängs med krysset och med menyn inne i exemplet.
  3 Guiden med en bok från fil (dator 1280 × 800): steg 1 (kod, e-post, fil), steg 2 (lösenord i ett formulär med
    användarnamnet), steg 3 (nyckeln, de fyra sista tecknen) → kontot skapat, boken ur filen synkad.
  4 Guiden med tom bok på iPad (820 × 1180): fel kod → tillbaka till steg 1 med nycklarna kvar → rätt kod → konto,
    en riktig tom bok (inte platshållaren) synkad.
  5 Logga in från startrutan på en tredje enhet: boken från steg 3 öppnas.
  6 Ny bok utan konto (Prova utan konto) via guiden för ny bok.

Skärmbilder i test/_bilder/konto-*.png. Kräver php och Playwright med Chromium. Startar php -S själv.
"""
from urllib.parse import quote
import hashlib, json, os, shutil, socket, subprocess, sys, tempfile, time, urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILD = os.path.join(ROOT, 'test', '_bilder'); os.makedirs(BILD, exist_ok=True)
ADMIN = 'Testnyckel för admin – konto'
PW = 'korrekt häst batteri konto'
BOKFIL = os.path.join(ROOT, 'test', 'bocker', 'format-12.json')
fel = []


def ok(cond, text):
    print(('OK  ' if cond else 'FEL ') + text, flush=True)
    if not cond: fel.append(text)


def ledig_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def ev(page, fn, arg=None):
    return page.evaluate("([f, a]) => { with (window.SISYFOS) { return eval('(' + f + ')')(a); } }", [fn, arg])


LAGRING_JS = """() => new Promise(res => { const r = indexedDB.open('sisyfos'); r.onsuccess = () => { const db = r.result;
  if (!db.objectStoreNames.contains('kv')) { res({ bok: null, ls: localStorage.getItem('sisyfos.bok') }); db.close(); return; }
  const g = db.transaction('kv').objectStore('kv').get('bok'); g.onsuccess = () => { res({ bok: g.result ? JSON.parse(g.result.raw).register.book.name : null, ls: localStorage.getItem('sisyfos.bok') }); db.close(); }; };
  r.onerror = () => res({ bok: 'fel', ls: null }); })"""


def vanta_synk(page, ms=30000):
    page.wait_for_function("() => /Sparad i kontot/.test(document.querySelector('#saveState .t')?.textContent || '')", timeout=ms)


def bild(page, namn, el=None):
    page.wait_for_timeout(250)
    (page.locator(el) if el else page).screenshot(path=os.path.join(BILD, f'konto-{namn}.png'))


def main():
    tmp = tempfile.mkdtemp(prefix='sisyfos-konto-')
    web = os.path.join(tmp, 'pub', 'sisyfos'); os.makedirs(web)
    for f in ['index.html', 'sw.js', 'api.php', 'manifest.webmanifest', 'icon.svg', 'favicon-32.png']:
        shutil.copy(os.path.join(ROOT, f), web)
    with open(os.path.join(web, 'api-config.php'), 'w') as f:
        f.write("<?php return ['admin' => '%s'];\n" % hashlib.sha256(ADMIN.encode()).hexdigest())
    port = ledig_port()
    srv = subprocess.Popen(['php', '-S', f'127.0.0.1:{port}', '-t', os.path.join(tmp, 'pub')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f'http://127.0.0.1:{port}/sisyfos/'

    def kod():
        req = urllib.request.Request(url + 'api.php?a=invite', data=json.dumps({'note': 'konto', 'max': 1}).encode(), headers={'X-Sisyfos-Admin': quote(ADMIN), 'Content-Type': 'application/json'})
        return json.loads(urllib.request.urlopen(req).read())['code']

    try:
        for _ in range(50):
            try: socket.create_connection(('127.0.0.1', port), 0.2).close(); break
            except OSError: time.sleep(0.1)
        with sync_playwright() as p:
            br = p.chromium.launch()
            js = []

            def sida(w, h, mork=False):
                c = br.new_context(service_workers='block', viewport={'width': w, 'height': h}, accept_downloads=True, color_scheme='dark' if mork else 'light',
                                   **({'has_touch': True, 'is_mobile': False, 'device_scale_factor': 1} if w < 1000 else {}))
                pg = c.new_page(); pg.on('pageerror', lambda e: js.append(str(e)))
                pg.goto(url + '?test'); pg.wait_for_selector('#saveState'); pg.wait_for_selector('.wel-v'); return pg

            # ── 1 Startrutan ──
            A = sida(1280, 800)
            ok(all(A.locator(f'.wel-c[data-act={a}]').count() == 1 for a in ('webLogin', 'webReg', 'askNew')), '1: tre val – logga in, inbjudningskod, prova utan konto')
            ok(A.locator('.wel-more [data-act=importBook]').count() == 1 and A.locator('.wel [data-act=welcomeSample]').count() == 1, '1: importlänk och exemplet som liten länk')
            ok(ev(A, "() => [R().book.placeholder, R().projects.length, R().customers.length]") == [True, 2, 0], '1: bakom startrutan ligger en tom platshållare (inte exempelboken)')
            ok('Exempel' not in A.inner_text('#bookName'), '1: ingen Exempel-bricka')
            ok('kryptering' not in A.inner_text('.wel').lower() and 'krypterad' not in A.inner_text('.wel').lower(), '1: startrutan säger inget om kryptering')
            ok(A.evaluate(LAGRING_JS)['bok'] is None and A.evaluate(LAGRING_JS)['ls'] is None, '1: inget sparat förrän man valt')
            bild(A, '1-startrutan-dator')

            # ── 2 Exemplet i eget fönster ──
            A.click('.wel [data-act=welcomeSample]'); A.wait_for_selector('#dlg.demo iframe')
            fr = A.frame_locator('#dlg.demo iframe')
            fr.locator('#saveState').wait_for(); fr.locator('#quickIn').wait_for()
            A.wait_for_timeout(500)
            ok('Exempel' in fr.locator('#bookName').inner_text() and 'sparas inte' in fr.locator('#saveState .t').inner_text(), '2: exempelboken i fönstret, ”Exempel – sparas inte”')
            bild(A, '2-exemplet-dator')
            fr.locator('#quickIn').fill('proj Prov i exemplet'); fr.locator('#quickIn').press('Enter'); A.wait_for_timeout(600)
            fr.locator('#brandBtn').click(); A.wait_for_timeout(200)
            ok(fr.locator('#menu [data-act=demoClose]').count() == 1 and fr.locator('#menu [data-act=importBook]').count() == 0, '2: menyn i exemplet har bara Stäng exemplet')
            fr.locator('.rail [data-page=installningar]').click(); A.wait_for_timeout(300)
            if fr.locator('[data-act=webLogin]').count():
                fr.locator('[data-act=webLogin]').first.click(); A.wait_for_timeout(200)
                ok(fr.locator('#dlg:not([hidden]) #wPw').count() == 0, '2: inloggning spärrad i exemplet')
            l = A.evaluate(LAGRING_JS)
            ok(l['bok'] is None and l['ls'] is None, f'2: inget av exemplet hamnar i lagringen ({l["bok"]}, {bool(l["ls"])})')
            fr.locator('#brandBtn').click(); fr.locator('#menu [data-act=demoClose]').click(); A.wait_for_timeout(300)
            ok(A.locator('#dlg:not([hidden])').count() == 0 and A.locator('#dlg iframe').count() == 0, '2: Stäng exemplet stänger fönstret')
            ok(A.locator('.wel-v').count() == 1 and ev(A, "() => R().book.placeholder") is True, '2: startrutan och platshållaren kvar efteråt')

            # ── 3 Guiden med en bok från fil ──
            k1 = kod()
            A.click('.wel [data-act=webReg]'); A.wait_for_selector('#regForm')
            ok('Steg 1 av 3' in A.inner_text('#dlg'), '3: steg 1 av 3')
            ok(A.locator('input[name=regSrc][value=empty]').is_checked(), '3: tom bok förvald (ingen bok på enheten)')
            A.fill('#wInv', k1); A.fill('#wEmail', 'Fil@Example.se')
            bild(A, '3a-steg1-dator', '#dlg')
            A.check('input[name=regSrc][value=file]', force=True); A.wait_for_timeout(100)
            A.click('#regGo'); A.wait_for_timeout(200)
            ok('Välj filen' in A.inner_text('#encErr'), '3: fil vald men ingen fil → fel')
            A.set_input_files('#regFile', BOKFIL); A.wait_for_timeout(300)
            ok('Testbok format 12' in A.inner_text('#regFileName'), '3: filens bok visas')
            bild(A, '3b-steg1-fil-dator', '#dlg')
            A.click('#regGo'); A.wait_for_selector('#encPw')
            ok('Steg 2 av 3' in A.inner_text('#dlg') and A.input_value('#regUser') == 'fil@example.se', '3: steg 2 med e-postadressen som användarnamn')
            ok(A.get_attribute('#encPw', 'autocomplete') == 'new-password' and A.get_attribute('#regUser', 'autocomplete') == 'username' and A.locator('form#regForm #encPw').count() == 1, '3: lösenordet i ett formulär med new-password och username')
            A.fill('#encPw', PW); A.fill('#encPw2', PW); bild(A, '3c-steg2-dator', '#dlg')
            A.fill('#encPw2', PW + 'x'); A.click('#regGo'); A.wait_for_timeout(200)
            ok('inte lika' in A.inner_text('#encErr'), '3: olika lösenord → fel')
            A.fill('#encPw2', PW)
            A.click('#regGo'); A.wait_for_selector('.rk-key', timeout=30000)
            t = A.inner_text('#dlg')
            ok('Steg 3 av 3' in t and 'inte ens serverns ägare' in t and 'skärmbild' in t, '3: steg 3 – nyckeln, ingen kan återställa, ta en skärmbild')
            ok(all(A.locator(f'#dlg [data-act={a}]').count() == 1 for a in ('rkPdf', 'rkPrint', 'rkCopy')), '3: Spara som PDF, Skriv ut, Kopiera')
            bild(A, '3d-steg3-dator', '#dlg')
            with A.expect_download() as d: A.click('[data-act=rkPdf]')
            ok(d.value.suggested_filename.startswith('Återställningsnyckel fil@example.se'), f'3: PDF:en heter efter kontot ({d.value.suggested_filename})')
            rk = A.inner_text('.rk-key').replace('\n', '').replace(' ', '')
            A.fill('#rkLast', 'XXXX'); A.click('[data-act=rkConfirm]'); A.wait_for_timeout(200)
            ok('stämmer inte' in A.inner_text('#encErr'), '3: fel tecken → fel')
            A.click('[data-act=regBack]'); A.wait_for_selector('#encPw')
            ok(ev(A, "() => st.encNew") is None, '3: Tillbaka från steg 3 kastar nycklarna')
            A.fill('#encPw', PW); A.fill('#encPw2', PW); A.click('#regGo'); A.wait_for_selector('.rk-key', timeout=30000)
            rk = A.inner_text('.rk-key').replace('\n', '').replace(' ', '')
            A.fill('#rkLast', rk[-4:]); A.click('[data-act=rkConfirm]'); vanta_synk(A)
            ok(ev(A, "() => [R().book.name, !!st.web?.token, st.welcome, st.reg]") == ['Testbok format 12', True, False, None], '3: konto skapat, boken ur filen öppnad och synkad')
            ok(A.evaluate(LAGRING_JS)['bok'] == 'Testbok format 12', '3: boken sparad på enheten')
            bild(A, '3e-klart-dator')

            # ── 4 Guiden med tom bok på iPad, fel kod först ──
            B = sida(820, 1180)
            bild(B, '4a-startrutan-ipad')
            B.click('.wel [data-act=webReg]'); B.wait_for_selector('#regForm')
            B.fill('#wInv', 'FEL-KOD'); B.fill('#wEmail', 'tom@example.se'); B.click('#regGo')
            B.wait_for_selector('#encPw'); B.fill('#encPw', PW); B.fill('#encPw2', PW)
            bild(B, '4b-steg2-ipad', '#dlg')
            B.click('#regGo'); B.wait_for_selector('.rk-key', timeout=30000)
            bild(B, '4c-steg3-ipad', '#dlg')
            rk = B.inner_text('.rk-key').replace('\n', '').replace(' ', ''); B.fill('#rkLast', rk[-4:]); B.click('[data-act=rkConfirm]')
            B.wait_for_function("() => /gäller inte|inbjudningskod/i.test(document.querySelector('#encErr')?.textContent || '')", timeout=20000)
            ok(B.locator('#wInv').count() == 1 and B.locator('#regGo:has-text("Skapa kontot")').count() == 1 and B.locator('input[name=regSrc]').count() == 0, '4: fel kod → steg 1 med Skapa kontot, nycklarna kvar')
            bild(B, '4d-felkod-ipad', '#dlg')
            B.fill('#wInv', kod()); B.click('#regGo'); vanta_synk(B)
            ok(ev(B, "() => [R().book.name, !!R().book.example, !!R().book.placeholder, !!st.web?.token]") == ['Min bok', False, False, True], '4: konto med en riktig tom bok')
            ok(B.evaluate(LAGRING_JS)['bok'] == 'Min bok', '4: den tomma boken sparad på enheten')
            bild(B, '4e-klart-ipad')

            # ── 5 Logga in från startrutan ──
            C = sida(820, 1180)
            C.click('.wel [data-act=webLogin]'); C.fill('#wEmail', 'fil@example.se'); C.fill('#wPw', PW)
            bild(C, '5-logga-in-ipad', '#dlg')
            C.click('[data-act=webLoginGo]'); vanta_synk(C)
            ok(ev(C, "() => R().book.name") == 'Testbok format 12', '5: inloggad – boken från webben')
            # 0.21.0: läget i statusraden, rutan bakom den och Inställningar → Spara boken med konto
            ok(C.inner_text('#saveState .t').startswith('Sparad i kontot · '), '5: statusraden säger Sparad i kontot')
            C.click('#saveState'); C.wait_for_selector('#dlg:not([hidden])')
            ok('fil@example.se' in C.inner_text('#dlg') and C.inner_text('#dlg h2') == 'Sparad i kontot', '5: rutan bakom statusraden')
            bild(C, '5b-sparad-i-kontot-ipad')
            C.click('#dlg [data-act=webGo]'); C.wait_for_selector('#webBox .sf-grid'); C.wait_for_timeout(500)
            ok('Sparad i kontot' in C.inner_text('#svMode') and C.locator('#webBox [data-act=encPw]').count() == 1, '5: Inställningar – läget och kontot med Byt lösenord')
            bild(C, '5c-installningar-konto-ipad', '#set-book')

            # ── 6 Prova utan konto ──
            D = sida(1280, 800)
            D.click('.wel [data-act=askNew]'); D.wait_for_selector('#wzForm')
            ok(D.locator('#wzForm .alert').count() == 0, '6: guiden för ny bok varnar inte för att ersätta platshållaren')
            for _ in range(6):
                if D.locator('#dlg:not([hidden]) #wzForm').count() == 0: break
                D.click('#dlg:not([hidden]) #wzForm [type=submit]'); D.wait_for_timeout(250)
            ok(D.locator('.wel-v').count() == 0 and ev(D, "() => !!R().book.example") is False, '6: ny bok utan konto')
            D.reload(); D.wait_for_selector('#saveState'); D.wait_for_timeout(400)
            ok(D.locator('.wel-v').count() == 0, '6: efter omladdning: boken, ingen startruta')

            # ── 7 Mörkt läge och telefon ──
            E = sida(390, 844, mork=True); bild(E, '7a-startrutan-telefon-morkt')
            E.click('.wel [data-act=webReg]'); E.wait_for_selector('#regForm'); bild(E, '7b-steg1-telefon-morkt')
            E.click('#dlg [data-act=closeDlg]'); E.click('.wel [data-act=welcomeSample]'); E.wait_for_selector('#dlg.demo iframe'); E.wait_for_timeout(1500); bild(E, '7c-exemplet-telefon-morkt')

            ok(not js, 'inga sidfel' + (': ' + '; '.join(js[:3]) if js else ''))
            br.close()
    finally:
        srv.terminate(); shutil.rmtree(tmp, ignore_errors=True)
    print(f'\n{len(fel)} fel' if fel else '\nAlla prov gick igenom')
    sys.exit(1 if fel else 0)


if __name__ == '__main__':
    main()
