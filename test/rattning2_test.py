#!/usr/bin/env python3
"""
Tidfull 0.21.2 – rättningarna ur granskningen av 0.21.1 (claude/granskning-0.21.md i projektet).

Servern (php -S):
  A2  full disk: put svarar 507, förra boken och kontofilen är hela, versionen räknas inte upp
  B2  rkbox svarar likadant för en känd och en okänd adress
  B3  felförsök från en annan avsändare låser inte ute ägaren; samtidiga försök smiter inte förbi gränsen; en inloggad
      enhet kan byta valv fast någon gissar på kontot; det gemensamma taket finns
  B4  feedback.php skickar inget när räknaren inte går att skriva
  B7  en kod som förbrukats av samma adress ger 409, annars 403
Appen (riktig webbläsare, tre enheter mot servern):
  A1  en bokfil med skriptkod i id:n, datum och tal kör ingenting – via lagringen och via Importera bok; vanliga böcker ändras inte
  A3  hopslagna rutor: en annan enhets ändring backas inte (6 h), och inga timmar försvinner med tre enheter (9 h)
  B1  tal från servern skrivs aldrig som HTML
  B5  Importera bok på en inloggad enhet: fråga, jämförelse, Ångra
  B6  ett svar utan versionsnummer är inget kvitto; ett konto som backats tar inte bort något här
  B7  tappat svar vid registreringen: nästa försök blir klart med samma konto
  B8  ett konto utan bok tar inte enhetens bok utan fråga
  B12 1,5 × 99,99 = 149,99
  B13 fakturan på servern behåller numret; den andra byter, med ett besked som ligger kvar tills det kvitteras
  Uppgraderingen: en bok från 0.20.6 med tre veckors osynkad tid synkar utan förlust (kräver historiken i git)

Kör:  python3 test/rattning2_test.py     (startar servern själv; kräver php och rätt att montera en liten tmpfs)
"""
import concurrent.futures, copy, hashlib, http.client, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time, base64
from urllib.parse import quote
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-12.json').read_text(encoding='utf-8'))
ADMIN, PW = 'Testnyckel rättning2', 'korrekt häst batteri rättning'
fel = []
def ok(c, t):
    print(('OK  ' if c else 'FEL ') + t, flush=True)
    if not c: fel.append(t)
def port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
def ev(pg, fn, arg=None):
    return pg.evaluate("([f, a]) => { with (window.SISYFOS) { return eval('(' + f + ')')(a); } }", [fn, arg])
b64 = lambda b: base64.b64encode(b).decode()

class Server:
    def __init__(s, data=None, ini=()):
        s.tmp = tempfile.mkdtemp(prefix='tidfull-r2-'); s.web = os.path.join(s.tmp, 'pub', 'sisyfos'); os.makedirs(s.web)
        s.data = data or os.path.join(s.tmp, 'data'); os.makedirs(s.data, exist_ok=True)
        for f in ['index.html', 'sw.js', 'api.php', 'feedback.php', 'manifest.webmanifest', 'icon.svg', 'favicon-32.png']: shutil.copy(ROT / f, s.web)
        s.cfg(s.data); s.port = port()
        s.p = subprocess.Popen(['php', *ini, '-S', f'127.0.0.1:{s.port}', '-t', os.path.join(s.tmp, 'pub')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**os.environ, 'PHP_CLI_SERVER_WORKERS': '8'}, start_new_session=True)
        for _ in range(60):
            try: socket.create_connection(('127.0.0.1', s.port), 0.2).close(); break
            except OSError: time.sleep(0.1)
        s.url = f'http://127.0.0.1:{s.port}/sisyfos/'
    def cfg(s, data):
        pathlib.Path(s.web, 'api-config.php').write_text("<?php return ['admin' => '%s', 'data' => '%s'];\n" % (hashlib.sha256(ADMIN.encode()).hexdigest(), data))
    def req(s, a, body=None, src='127.0.0.1', head=None, fil='api.php'):
        c = http.client.HTTPConnection('127.0.0.1', s.port, timeout=60, source_address=(src, 0))
        h = {'Content-Type': 'application/json', **(head or {})}
        c.request('POST' if body is not None else 'GET', f'/sisyfos/{fil}' + (f'?a={a}' if a else ''), None if body is None else body if isinstance(body, (str, bytes)) else json.dumps(body), h)
        r = c.getresponse(); raw = r.read(); c.close()
        try: return r.status, json.loads(raw)
        except ValueError: return r.status, raw
    def kod(s, n=1): return s.req('invite', {'max': n}, head={'X-Sisyfos-Admin': quote(ADMIN)})[1]['code']
    def stop(s):
        try: os.killpg(s.p.pid, 15)
        except ProcessLookupError: pass
        shutil.rmtree(s.tmp, ignore_errors=True)

def valv(vid='valv1'):
    return {'v': 1, 'id': vid, 'created': '2026-10-23T10:00:00Z', 'kdf': {'name': 'PBKDF2-SHA-256', 'iter': 600000, 'salt': b64(b's' * 16)}, 'pw': {'iv': 'a', 'ct': 'b'}, 'pwAt': '2026-10-23T10:00:00Z', 'rk': {'salt': b64(b'r' * 16), 'iv': b64(b'i' * 12), 'ct': b64(b'c' * 48)}, 'rkAt': '2026-10-23T10:00:00Z'}
LOGIN, PROOF, FELL = b64(b'L' * 32), b64(b'P' * 32), b64(b'X' * 32)
def bokfil(n, vid='valv1'): return json.dumps({'format': 'sisyfos-krypterad', 'vault': {'id': vid}, 'data': {'iv': 'x', 'ct': 'y' * n}})
def konto(S, email, vid='valv1'):
    s, j = S.req('register', {'email': email, 'login': LOGIN, 'proof': PROOF, 'vault': valv(vid), 'invite': S.kod(), 'device': 'prov'}); assert s == 201, j
    return {'X-Sisyfos-Token': j['token']}

def servern():
    root = [] if os.geteuid() == 0 else ['sudo', '-n']
    disk = tempfile.mkdtemp(prefix='tidfull-disk-')
    subprocess.run([*root, 'mount', '-t', 'tmpfs', '-o', 'size=600k,mode=777', 'tmpfs', disk], check=True)
    S = Server(data=disk)
    try:
        T = konto(S, 'disk@example.se')
        put = lambda n, rev: S.req('put', bokfil(n), head={**T, 'X-Sisyfos-Base': str(rev)})
        s1, j1 = put(200_000, 0); s2, j2 = put(250_000, 1); s3, j3 = put(300_000, 2)
        ok((s1, s2, s3) == (200, 200, 507) and j3['error'] == 'disk', f'A2: full disk ger 507, inte OK ({s1}, {s2}, {s3})')
        s, j = S.req('get', head=T); ok(s == 200 and len(j['data']['ct']) == 250_000, 'A2: förra boken är hel')
        ok(S.req('info', head=T)[1]['rev'] == 2, 'A2: versionen räknades inte upp')
        ok(put(1000, 2)[0] == 200, 'A2: en bok som får plats går att spara efteråt')
        fyll = os.path.join(disk, 'fyll')
        with open(fyll, 'wb', buffering=0) as f:
            try:
                while True: f.write(b'0' * 4096)
            except OSError: pass
        s, j = S.req('login', {'email': 'disk@example.se', 'login': LOGIN, 'device': 'x'})
        ok(s == 507, f'A2: helt full disk – inloggningen säger att servern är full, inte fel lösenord ({s})')
        ok(S.req('info', head=T)[0] == 200, 'A2: en inloggad enhet kan fortfarande läsa')
        os.unlink(fyll)
        ok(S.req('login', {'email': 'disk@example.se', 'login': LOGIN, 'device': 'x'})[0] == 200, 'A2: kontofilen klarade sig – inloggningen fungerar igen')
    finally:
        S.stop(); time.sleep(0.3); subprocess.run([*root, 'umount', '-l', disk], check=False); os.rmdir(disk)

    S = Server()
    try:
        # B2
        T = konto(S, 'kand@example.se', 'aB3dE6gH9jK1')
        form = lambda v: {k: form(x) if isinstance(x, dict) else (type(x).__name__, len(x) if isinstance(x, str) and k != 'id' else None) for k, x in v.items()}
        a, b = (S.req('rkbox', {'email': e})[1]['vault'] for e in ('kand@example.se', 'okand@example.se'))
        ok(form(a) == form(b) and a['created'] is None and a['rkAt'] is None, f'B2: samma form för känd och okänd adress')
        ok(all(re.fullmatch(r'[A-Za-z0-9]{6,12}', x['id']) for x in (a, b)), 'B2: id:t ser ut som appens')
        # B3
        inl = lambda h, src='127.0.0.1': S.req('login', {'email': 'kand@example.se', 'login': h, 'device': 'x'}, src=src)[0]
        r = [S.req('recover', {'email': 'kand@example.se', 'proof': FELL, 'login': LOGIN, 'vault': valv('aB3dE6gH9jK1')}, src='127.0.0.9')[0] for _ in range(9)]
        ok(r == [401] * 8 + [429], f'B3: den som gissar spärras själv efter åtta ({r})')
        ok(inl(LOGIN) == 200, 'B3: ägaren kan logga in från sin adress')
        with concurrent.futures.ThreadPoolExecutor(40) as ex: r = list(ex.map(lambda _: inl(FELL, '127.0.0.10'), range(40)))
        ok(r.count(401) <= 8 and r.count(429) >= 32, f'B3: fyrtio samtidiga gissningar – högst åtta prövas ({r.count(401)} prövade)')
        for i in range(20, 28): [inl(FELL, f'127.0.0.{i}') for _ in range(8)]
        ok(inl(FELL, '127.0.0.40') == 429, 'B3: det gemensamma taket finns kvar')
        s, j = S.req('vault', {'vault': valv('aB3dE6gH9jK1'), 'login': LOGIN, 'old': LOGIN}, head=T)
        ok(s == 200, f'B3: en inloggad enhet kan byta lösenord ändå ({s})')
        ok(S.req('info', head=T)[0] == 200, 'B3: och fortsätter att synka')
        r = [S.req('delete', {'login': FELL}, head=T)[0] for _ in range(9)]
        ok(r == [401] * 8 + [429], 'B3: men den kan inte gissa lösenordet hur många gånger som helst')
        # B7
        kod = S.kod(); reg = lambda e: S.req('register', {'email': e, 'login': LOGIN, 'proof': PROOF, 'vault': valv(), 'invite': kod, 'device': 'x'}, src='127.0.0.50')[0]
        r = [reg('sju@example.se'), reg('sju@example.se'), reg('annan@example.se'), reg('kand@example.se')]
        ok(r == [201, 409, 403, 403], f'B7: förbrukad kod säger bara till sin egen adress att kontot finns ({r})')
    finally: S.stop()

    # B4
    brev = tempfile.mkdtemp(); logg = os.path.join(brev, 'brev')
    S = Server(ini=['-d', f"sendmail_path=sh -c 'cat >/dev/null; echo x >> {logg}'"])
    try:
        m = {'kind': 'Fel', 'message': 'prov', 'ms': 9999}
        s1 = S.req('', m, fil='feedback.php')[0]
        ok(s1 == 200 and os.path.exists(os.path.join(S.data, 'sisyfos-feedback-rate.json')), 'B4: skickas, och räknaren ligger i datamappen')
        ok(S.req('', None, fil='feedback.php')[1].get('rate') == 'ok', 'B4: läget syns när feedback.php öppnas')
        r = [S.req('', m, fil='feedback.php')[0] for _ in range(31)]
        ok(r.count(200) == 29 and r[-1] == 429, f'B4: högst 30 i timmen ({r.count(200) + 1})')
    finally: S.stop()
    S = Server(ini=['-d', f"sendmail_path=sh -c 'cat >/dev/null; echo y >> {logg}'", '-d', 'sys_temp_dir=/finns/inte'])
    try:
        S.cfg('/finns/inte/heller')
        r = [S.req('', m, fil='feedback.php')[0] for _ in range(3)]
        n = open(logg).read().split(); ok(r == [503] * 3 and 'y' not in n, f'B4: utan räknare skickas inget ({r}, {n[-3:]})')
    finally: S.stop(); shutil.rmtree(brev, ignore_errors=True)

WEB_JS = """() => new Promise(res => { const r = indexedDB.open('sisyfos'); r.onsuccess = () => { const db = r.result, g = db.transaction('kv').objectStore('kv').get('web'); g.onsuccess = () => { res(g.result || null); db.close(); }; }; })"""
def enhet(br, S, bok=None, url=None):
    c = br.new_context(service_workers='block', viewport={'width': 1280, 'height': 900})
    if bok: c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))}); localStorage.setItem('lagd', '1'); }}")
    pg = c.new_page(); pg.fel = []; pg.on('pageerror', lambda e: pg.fel.append(str(e)))
    pg.goto((url or S.url) + '?test'); pg.wait_for_selector('#saveState'); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(500)
    return pg
def akt(pg, act):
    pg.evaluate("(a) => { document.getElementById('tb')?.remove(); document.body.insertAdjacentHTML('beforeend', `<button id=tb data-act=${a}>x</button>`); document.getElementById('tb').click(); }", act); pg.wait_for_timeout(250)
SYNKAD = "() => /Sparad i kontot/.test(document.querySelector('#saveState .t')?.textContent || '')"
def synka(pg):
    ev(pg, "() => { save(); return true; }"); pg.wait_for_timeout(400); akt(pg, 'webSyncNow'); pg.wait_for_timeout(500)
    try: pg.wait_for_function(SYNKAD, timeout=30000)
    except Exception: print('synken fastnade:', pg.inner_text('#saveState .t'), ev(pg, "() => [st.webS, st.web && { rev: st.web.rev }, document.getElementById('dlg').hidden ? '' : document.getElementById('dlg').innerText.slice(0, 200), document.activeElement?.id]")); raise
    pg.wait_for_timeout(200)
def registrera(pg, kod, email, vanta=True):
    akt(pg, 'webReg'); pg.fill('#wInv', kod); pg.fill('#wEmail', email); pg.click('#regGo'); pg.fill('#encPw', PW); pg.fill('#encPw2', PW); pg.click('#regGo'); pg.wait_for_selector('.rk-key', timeout=30000)
    rk = pg.inner_text('.rk-key').replace('\n', '').replace(' ', ''); pg.fill('#rkLast', rk[-4:]); pg.click('#dlg [data-act=rkConfirm]')
    if vanta: pg.wait_for_function(SYNKAD, timeout=30000)
def logga_in(pg, email, vanta=True):
    akt(pg, 'webLogin'); pg.fill('#wEmail', email); pg.fill('#wPw', PW); pg.click('#dlg [data-act=webLoginGo]')
    if vanta: pg.wait_for_function(SYNKAD, timeout=30000); pg.wait_for_timeout(500)
RK, D = 'proj1~upg2', '2026-12-28'
satt = lambda pg, **k: ev(pg, f"(p) => {{ setCell('{RK}', '{D}', p); return true; }}", k)
tim = lambda pg: ev(pg, f"() => cell('{RK}', '{D}')?.hours")
not_ = lambda pg: ev(pg, f"() => cell('{RK}', '{D}')?.note")
nat = lambda pg, pa: pg.context.set_offline(not pa)

def appen():
    S = Server(); S.kodn = S.kod(20)
    with sync_playwright() as p:
        br = p.chromium.launch()
        # ── A1
        ond = 'z"><img src=x onerror="window.__x=(window.__x||0)+1">'
        def giftig():
            b = copy.deepcopy(BOK); L = b['logs']['pers1']['events']; bas = {'at': '2026-12-28T08:00:00.000Z', 'by': 'pers1'}
            L.append({**bas, 'id': 'evX', 'entryId': 'entX', 'type': 'create', 'data': {'date': '2026-12-28', 'projectId': ond, 'taskId': 'upg1', 'roleId': 'roll1', 'hours': 1, 'note': 'x', 'rate': 1}})
            L.append({**bas, 'id': 'evY' + ond, 'entryId': 'entY' + ond, 'type': 'create', 'data': {'date': '2026-12-29', 'projectId': 'proj1', 'taskId': ond, 'roleId': ond, 'hours': 2, 'note': ond, 'rate': ond}})
            L.append({**bas, 'id': 'evZ', 'entryId': 'entZ', 'type': 'create', 'data': {'date': ond, 'projectId': 'proj1', 'taskId': 'upg1', 'roleId': 'roll1', 'hours': ond, 'note': 'x', 'rate': 1}})
            L.append({**bas, 'id': 'evK', 'entryId': 'entK' + ond, 'type': 'cost', 'data': {'date': '2026-12-28', 'projectId': 'proj1', 'taskId': ond, 'text': ond, 'amount': ond, 'markup': [ond]}})
            R = b['register']; R['handled']['proj2'] = [{'id': 'h1', 'from': ond, 'to': ond, 'at': ond, 'by': ond, 'hours': ond}]
            R['roles'][0]['rate'] = [{'from': ond, 'rate': ond}]; R['book']['logo'] = {'src': ond, 'w': ond, 'h': 10}
            R['customers'].append({'id': ond, 'name': ond, 'terms': ond}); R['projects'].append({'id': 'pOnd' + ond, 'name': ond, 'number': ond, 'customerId': ond, 'color': ond, 'status': ond, 'budgetKr': ond, 'tasks': [{'id': ond, 'name': ond, 'rate': ond}]})
            b['prefs'].setdefault('weekRows', {})['2026-12-28'] = [ond + '~' + ond]; b['prefs']['expanded'] = [ond]
            return b
        kor = "() => window.__x || 0"
        sidor = """() => { for (const v of ['week', 'day', 'month']) { st.page = 'tid'; st.view = v; render(); }
            for (const s of ['projekt', 'kunder', 'rapporter', 'installningar']) { st.page = s; render(); } for (const t of ['invoice', 'diary', 'invoices', 'person']) { st.page = 'rapporter'; rep().tab = t; render(); }
            st.page = 'projekt'; for (const P of R().projects) { st.pid = P.id; render(); } st.page = 'kunder'; st.pid = null; for (const C of R().customers) { st.cid = C.id; render(); } st.cid = null; st.page = 'tid'; st.view = 'week'; render(); return document.querySelectorAll('img[src="x"]').length; }"""
        pg = enhet(br, S, giftig()); n = ev(pg, sidor); pg.wait_for_timeout(500)
        ok(pg.evaluate(kor) == 0 and n == 0, f'A1: bok i lagringen med skriptkod kör inget på någon sida ({pg.evaluate(kor)} körningar, {n} element)')
        ok(ev(pg, "() => S.logs.pers1.events.length") == len(BOK['logs']['pers1']['events']) + 4 and ev(pg, "() => live().filter(e => e.date === '2026-12-28' && e.note === 'x').length") == 1, 'A1: inga händelser kastas')
        pg.context.close()
        f = pathlib.Path(S.tmp, 'ond.json'); f.write_text(json.dumps(giftig()), encoding='utf-8')
        pg = enhet(br, S); akt(pg, 'importBook'); pg.set_input_files('#imFile', str(f)); pg.click('#dlg [data-act=doImport]'); pg.wait_for_timeout(800); ev(pg, sidor); pg.wait_for_timeout(400)
        ok(ev(pg, "() => R().book.name") == BOK['register']['book']['name'] and pg.evaluate(kor) == 0, f'A1: Importera bok med samma fil kör inget ({pg.evaluate(kor)})')
        # ovanligare fält som en riktig bok kan ha – ska vara orörda
        ov = copy.deepcopy(BOK); P = ov['register']['projects'][0]; P['notices'] = {'90': '2026-12-01', 'snooze': {'until': '2027-01-08', 'level': '90'}, 'runUntil': '2027-02-01', 'runOff': '2026-12-01'}; P['color'] = '#3d6fb6'
        P['personRates'] = {'pers1': {'roll1': [{'from': '', 'rate': 900}, {'from': '2027-01-01', 'rate': None}]}}
        ov['register']['book'].update({'serialStart': {'re': "^(?=2)'?(\\d+)$", 'n': 7}, 'calendar': {'2026': {'days': {'2026-12-24': 4}, 'hours': 1900, 'at': '2026-12-01T08:00:00.000Z', 'by': 'pers1'}}, 'name': 'Ek & <Bok> "AB"', 'logo': {'src': 'data:image/jpeg;base64,/9j/4A+=', 'w': 10, 'h': 5}})
        ov['register']['people'][0]['vacation'] = {'perYear': 25, 'yearStart': '04-01', 'from': '2026-04-01', 'saved': [4, 2]}; ov['prefs']['aliases'] = {'db ner': "log '3 h' & <x>"}
        ok(ev(pg, "(b) => { const a = JSON.stringify(b); return JSON.stringify(tidyBook(b)) === a; }", ov), 'A1: påminnelser, prislistor, löpnummer, kalender, logga, egna kommandon och text med tecken är orörda')
        for v in range(6, 15):
            raw = (ROT / 'test' / 'bocker' / f'format-{v}.json').read_text(encoding='utf-8')
            lika = ev(pg, "(raw) => { const m = JSON.stringify(migrate(JSON.parse(raw))); return m === JSON.stringify(tidyBook(JSON.parse(m))) && !/x[0-9a-f]{16}/.test(m) && !m.includes('2000-01-01'); }", raw)
            if v in (13, 14, 15): lika = lika and ev(pg, "(raw) => { const a = JSON.parse(raw); return JSON.stringify(tidyBook(JSON.parse(raw))) === JSON.stringify(a); }", raw)
            ok(lika, f'A1: vanlig bok i format {v} ändras inte av kontrollen')
        # ── B12
        ok(ev(pg, "() => [r2(1.5 * 99.99), r2(0.15 * 56.3), r2(-1.5 * 99.99), r2(1.005), r2(0.1 + 0.2), r2(2.675)]") == [149.99, 8.45, -149.99, 1.01, 0.3, 2.68], 'B12: öret stämmer')
        # ── B1
        ok(ev(pg, "() => [int('7\"><img>'), int([1]), int(null), int('12'), int(3.7)]") == [0, 0, 0, 12, 3], 'B1: bara heltal från servern')
        pg.context.close()

        # ── A3, tre enheter
        A = enhet(br, S, BOK); registrera(A, S.kodn, 'tre@example.se')
        B = enhet(br, S); logga_in(B, 'tre@example.se'); C = enhet(br, S); logga_in(C, 'tre@example.se')
        for x in (A, B): nat(x, False)
        satt(A, hours=4, note='a'); A.wait_for_timeout(50); satt(B, hours=3, note='b')
        for x in (A, B): nat(x, True); synka(x)
        synka(A); ok((tim(A), tim(B)) == (7, 7), f'A3a: 4 + 3 = 7 på båda ({tim(A)}, {tim(B)})')
        nat(B, False); satt(A, hours=6); synka(A); satt(B, note='bara en anteckning'); nat(B, True); synka(B); synka(A)
        ok((tim(A), tim(B)) == (6, 6), f'A3a: A:s ändring till 6 h står kvar ({tim(A)}, {tim(B)})')
        ok(not_(A) == not_(B) == 'bara en anteckning', f'A3a: anteckningen från B finns med ({not_(A)!r})')
        D0 = D; globals()['D'] = '2026-12-29'
        synka(C)
        for x in (A, B, C): nat(x, False)
        satt(C, hours=2, note='c'); C.wait_for_timeout(50); satt(A, hours=4, note='a'); A.wait_for_timeout(50); satt(B, hours=3, note='b')
        nat(A, True); synka(A); nat(B, True); synka(B); synka(A); ok(tim(A) == tim(B) == 7, 'A3b: A och B ser 7 h')
        nat(A, False); nat(C, True); synka(C); synka(B); ok(tim(B) == tim(C) == 9, f'A3b: C och B ser 9 h ({tim(B)}, {tim(C)})')
        nat(B, False); satt(B, note=not_(B) + ' B-tillägg'); B.wait_for_timeout(1500); satt(A, note=not_(A) + ' A-tillägg')
        for x in (A, B): nat(x, True); synka(x)
        for x in (A, C, B): synka(x)
        ok([tim(x) for x in (A, B, C)] == [9, 9, 9], f'A3b: 9 h på alla tre ({[tim(x) for x in (A, B, C)]})')
        ok(not_(A) == not_(B) == not_(C) and 'A-tillägg' in not_(A) and all(re.search(rf'\b{t}\b', not_(A)) for t in 'abc'), f'A3b: anteckningarna från alla tre och det senaste tillägget finns kvar ({not_(A)!r})')
        for x in (A, B, C): ev(x, "() => { derive(); return true; }")
        ok([tim(x) for x in (A, B, C)] == [9, 9, 9], 'A3b: samma summa när boken räknas om ur loggen')
        satt(C, hours=0, note=''); synka(C); synka(A); synka(B)
        ok([tim(x) for x in (A, B, C)] == [None] * 3, 'A3: en tömd ruta förblir tömd på alla')
        globals()['D'] = '2026-12-31'
        for x in (A, B, C): nat(x, False)
        satt(C, hours=2); C.wait_for_timeout(50); satt(A, hours=4); A.wait_for_timeout(50); satt(B, hours=3)
        nat(A, True); synka(A); nat(B, True); synka(B); synka(A); nat(A, False); nat(C, True); synka(C); synka(B); satt(B, note='x'); synka(B)
        satt(A, hours=8); nat(A, True); synka(A); synka(B); synka(C)
        ok([tim(x) for x in (A, B, C)] == [10] * 3, f'A3: en ändring 7 → 8 h på en enhet som inte sett den tredjes 2 h ger 10 h ({[tim(x) for x in (A, B, C)]})')
        satt(A, hours=0, note=''); synka(A); synka(B); synka(C)
        globals()['D'] = D0
        ok(not (A.fel or B.fel or C.fel), f'inga skriptfel ({A.fel[:1]}{B.fel[:1]}{C.fel[:1]})')

        # ── B5
        post = lambda pg: ev(pg, "() => bookFacts(S)")
        fore = post(A); annan = copy.deepcopy(BOK); annan['register']['book']['name'] = 'En annan bok'; annan['register']['org']['id'] = 'oannan'
        f = pathlib.Path(S.tmp, 'annan.json'); f.write_text(json.dumps(annan), encoding='utf-8')
        akt(A, 'importBook'); A.set_input_files('#imFile', str(f)); A.click('#dlg [data-act=doImport]'); A.wait_for_timeout(300)
        t = A.inner_text('#dlg'); ok('i kontot och på dina andra enheter' in t and 'En annan bok' in t and fore['name'] in t and str(fore['posts']) in t, 'B5: rutan säger var boken ersätts och jämför böckerna')
        (ROT / 'test' / '_bilder').mkdir(exist_ok=True); A.screenshot(path=str(ROT / 'test' / '_bilder' / 'rattning2-ersatt.png'))
        ok(post(A) == fore, 'B5: inget är ersatt än'); A.click('#dlg [data-act=closeDlg]'); ok(post(A) == fore, 'B5: Avbryt ändrar inget')
        akt(A, 'importBook'); A.set_input_files('#imFile', str(f)); A.click('#dlg [data-act=doImport]'); A.wait_for_timeout(200); A.click('#dlg [data-act=replaceGo]'); A.wait_for_timeout(300)
        ok(post(A)['name'] == 'En annan bok', 'B5: ersatt efter bekräftelse'); A.click('#toast [data-act=toastAct]'); synka(A); synka(B)
        ok(post(A) == fore and post(B) == fore, 'B5: Ångra lägger tillbaka boken, också i kontot')

        txt = ev(B, "async () => { const b = JSON.parse(JSON.stringify(S)); b.register.book.name = 'Krypterad kopia'; return encBookText(b); }")
        f = pathlib.Path(S.tmp, 'kopia.sisyfos'); f.write_text(txt, encoding='utf-8')
        akt(B, 'importBook'); B.set_input_files('#imFile', str(f)); B.click('#dlg [data-act=doImport]'); B.fill('#ulPw', PW); B.click('#dlg [data-act=encOpenGo]'); B.wait_for_selector('#dlg [data-act=joinReplace]', timeout=20000); B.click('#dlg [data-act=joinReplace]'); B.wait_for_selector('#dlg [data-act=replaceGo]', timeout=20000)  # samma bok: 0.21.3 föreslår att slå ihop först
        ok(post(B) == fore, 'B5: också en krypterad kopia från samma konto frågar först'); B.click('#dlg [data-act=replaceGo]'); B.wait_for_timeout(800)
        ok(post(B)['name'] == 'Krypterad kopia', 'B5: och öppnas efter bekräftelse'); B.click('#toast [data-act=toastAct]'); synka(B); synka(A)
        ok(post(A) == fore and post(B) == fore, 'B5: Ångra fungerar även där')

        # ── B6
        synka(A); w0 = A.evaluate(WEB_JS)
        A.route('**/api.php?a=put*', lambda r: r.fulfill(status=200, content_type='application/json', body='{}'))
        globals()['D'] = '2026-12-30'; satt(A, hours=5, note='utan kvitto'); A.wait_for_timeout(500); akt(A, 'webSyncNow'); A.wait_for_timeout(1500)
        ok('Kunde inte spara i kontot' in A.inner_text('#saveState .t') and A.evaluate(WEB_JS)['base'] == w0['base'], 'B6: ett tomt 200-svar räknas inte som sparat')
        ev(A, "() => { st.page = 'installningar'; render(); return true; }"); A.wait_for_timeout(800)
        ok('Kunde inte spara i kontot' in A.inner_text('#svMode'), 'C: Spara boken visar samma läge som statusraden'); ev(A, "() => { st.page = 'tid'; render(); return true; }")
        A.unroute('**/api.php?a=put*'); synka(A); synka(B); ok(tim(A) == tim(B) == 5, 'B6: ändringen kom fram nästa gång')
        acc = next(pathlib.Path(S.data, 'acc').glob('*/account.json')); spar = {x: x.read_bytes() for x in acc.parent.iterdir()}
        satt(A, hours=8); synka(A); globals()['D'] = '2026-12-31'; satt(A, hours=1, note='efter kopian'); synka(A)
        for x in acc.parent.iterdir(): x.unlink()
        for x, d in spar.items(): x.write_bytes(d)
        synka(A); ok(tim(A) == 1, f'B6: servern återställd från en äldre kopia – tiden här finns kvar ({tim(A)})'); synka(B); ok(tim(B) == 1, 'B6: och når kontot igen')
        globals()['D'] = D0

        # ── B13
        for x in (A, B):  # samma händelse ändrad på två sätt efter återställningen: krocken frågas som vanligt
            x.wait_for_timeout(300)
            if x.is_visible('#dlg [data-act=webCfKeep]'): x.click('#dlg [data-act=webCfKeep]')
        inv = lambda i, no, at, to: {'id': i, 'kind': 'invoice', 'status': 'issued', 'no': no, 'num': str(no), 'prefix': '', 'at': at, 'created': at, 'by': 'pers1', 'issued': '2026-12-30', 'due': '2027-01-29', 'buyer': {'name': to}, 'lines': [{'text': 'x', 'qty': 1, 'unit': 'st', 'price': 100, 'amount': 100}], 'vat': 25, 'net': 100, 'vatA': 25, 'total': 125, 'round': 0, 'pay': 125, 'ocrMode': 'std', 'ocr': '1', 'spans': [], 'seller': {}}
        for x in (A, B): synka(x)
        for x in (A, B): nat(x, False)
        lagg = "(x) => { R().invoices.push(x); save(); return true; }"
        ev(B, lagg, inv('fB', 904, '2026-12-30T10:05:00.000Z', 'Bengt')); ev(A, lagg, inv('fA', 904, '2026-12-30T10:00:00.000Z', 'Anders'))   # A utfärdade först men synkar sist
        nat(B, True); synka(B); nat(A, True); synka(A); A.wait_for_timeout(600); synka(B)
        nr = lambda pg: {k: ev(pg, f"() => R().invoices.find(x => x.id === '{k}')?.no") for k in ('fA', 'fB')}
        ok(nr(A) == nr(B) == {'fA': 905, 'fB': 904}, f'B13: fakturan på servern behåller numret, den osynkade byter ({nr(A)}, {nr(B)})')
        ok('fått nytt nummer' in A.inner_text('#dlg') and '904' in A.inner_text('#dlg') and '905' in A.inner_text('#dlg') and B.is_hidden('#dlg'), 'B13: besked på enheten vars faktura bytte nummer')
        A.screenshot(path=str(ROT / 'test' / '_bilder' / 'rattning2-nummer.png'))
        A.keyboard.press('Escape'); A.reload(); A.wait_for_timeout(2500); ok('fått nytt nummer' in A.inner_text('#dlg'), 'B13: beskedet ligger kvar efter omladdning')
        A.click('#dlg [data-act=renumOk]'); A.wait_for_timeout(300); A.reload(); A.wait_for_timeout(2500); ok(A.is_hidden('#dlg'), f"B13: kvitterat – visas inte igen ({A.inner_text('#dlg')[:80] if A.is_visible('#dlg') else ''})")
        for x in (A, B, C): x.context.close()

        # ── B7 + B8
        N = enhet(br, S, BOK); kod = S.kod()
        def tappa(r): r.fetch(); r.abort()
        N.route('**/api.php?a=register*', tappa); registrera(N, kod, 'tappat@example.se', False); N.wait_for_selector('#regForm', timeout=15000)
        ok('Ingen kontakt' in N.inner_text('#encErr'), 'B7: svaret försvann'); N.unroute('**/api.php?a=register*')
        N.click('#regGo'); N.wait_for_function(SYNKAD, timeout=30000); ok(N.is_hidden('#dlg') and N.evaluate(WEB_JS)['rev'] >= 1, 'B7: nästa försök blir klart med samma konto')
        N.context.close()
        N = enhet(br, S, BOK); N.route('**/api.php?a=put*', lambda r: r.abort()); registrera(N, S.kod(), 'tom@example.se', False); N.wait_for_timeout(2500)
        Y = copy.deepcopy(BOK); Y['register']['book']['name'] = 'Bok Y'; L = enhet(br, S, Y); logga_in(L, 'tom@example.se', False); L.wait_for_selector('#dlg [data-act=webLoginPut]', timeout=20000)
        ok('Bok Y' in L.inner_text('#dlg') and L.evaluate(WEB_JS) is None, 'B8: frågar innan enhetens bok läggs in i kontot')
        L.screenshot(path=str(ROT / 'test' / '_bilder' / 'rattning2-tomt-konto.png'))
        L.click('#dlg [data-act=webLoginCancel]'); L.wait_for_timeout(300); ok(L.evaluate(WEB_JS) is None and post(L)['name'] == 'Bok Y', 'B8: Avbryt – inget ändrat')
        logga_in(L, 'tom@example.se', False); L.wait_for_selector('#dlg [data-act=webLoginEmpty]', timeout=20000); L.click('#dlg [data-act=webLoginEmpty]'); L.wait_for_function(SYNKAD, timeout=30000)
        ok(post(L)['posts'] == 0, 'B8: börja med en tom bok')
        N.context.close(); L.context.close()

        # ── Uppgraderingen från 0.20.6 med osynkad tid
        g = subprocess.run(['git', 'show', '38d5495:index.html'], cwd=ROT, capture_output=True)
        if g.returncode: print('--   hoppar över uppgraderingen från 0.20.6 (historiken finns inte i den här klonen)')
        else:
            pub = pathlib.Path(S.web, 'index.html'); ny = pub.read_bytes(); pub.write_bytes(g.stdout.replace(b'https://tidfull.se', S.url.rstrip('/').encode()))
            T = enhet(br, S, BOK); ok(ev(T, "() => document.querySelector('#alfaBtn .v-num').textContent") == '0.20.6', 'Uppgradering: 0.20.6 öppen')
            T.evaluate("() => { document.body.insertAdjacentHTML('beforeend', '<button id=tb data-act=webReg>x</button>'); document.getElementById('tb').click(); }"); T.wait_for_timeout(400)
            T.fill('#wInv', S.kod()); T.fill('#wEmail', 'gammal@example.se'); T.click('#dlg .btn.primary'); T.wait_for_selector('#encPw', timeout=20000)
            T.fill('#encPw', PW); T.fill('#encPw2', PW); T.click('#dlg .btn.primary'); T.wait_for_selector('.rk-key', timeout=30000)
            T.fill('#rkLast', T.inner_text('.rk-key').replace('\n', '').replace(' ', '')[-4:]); T.click('#dlg [data-act=rkConfirm]')
            T.wait_for_function("() => /ynkad|Sparad p/.test(document.querySelector('#saveState .t')?.textContent || '') && SISYFOS.st.web?.rev >= 1", timeout=30000)
            # en andra enhet i kontot, som skriver tid i den nya versionen medan den gamla är utan kontakt
            pub.write_bytes(ny); M = enhet(br, S); logga_in(M, 'gammal@example.se'); T.route('**/api.php*', lambda r: r.abort())
            dagar = [f'2026-12-{d:02d}' for d in range(9, 31)]
            ev(T, "(ds) => { ds.forEach((d, i) => setCell('proj1~upg2', d, { hours: 1 + i % 4, note: 'osynkad ' + d })); setCell('proj1~upg2', ds[3], { hours: 7 }); save(); return true; }", dagar); T.wait_for_timeout(1200)
            ev(M, "() => { setCell('proj1~upg1', '2026-12-10', { hours: 2, note: 'från mobilen' }); return true; }"); synka(M)
            facit = ev(T, "(ds) => ds.map(d => [d, cell('proj1~upg2', d).hours, cell('proj1~upg2', d).note])", dagar)
            T.unroute('**/api.php*'); T.reload(); T.wait_for_function('() => window.SISYFOS?.S'); T.wait_for_function(SYNKAD, timeout=30000); synka(M)
            las = "(ds) => ds.map(d => [d, cell('proj1~upg2', d)?.hours, cell('proj1~upg2', d)?.note])"
            ok(T.inner_text('#alfaBtn .v-num') == ny.decode().split("APP_VERSION = '")[1].split("'")[0], 'Uppgradering: nya versionen öppen')
            ok(ev(T, las, dagar) == facit and ev(M, las, dagar) == facit, f'Uppgradering: {len(dagar)} dagars osynkad tid finns på båda enheterna')
            ok(all(ev(x, "() => cell('proj1~upg1', '2026-12-10')?.hours") == 2 for x in (T, M)), 'Uppgradering: tiden från den andra enheten också')
            ok(not T.fel and not M.fel, f'Uppgradering: inga skriptfel ({T.fel[:1]}{M.fel[:1]})')
        br.close()
    S.stop()

delar = sys.argv[1:] or ['servern', 'appen']
if 'servern' in delar: servern()
if 'appen' in delar: appen()
print('\nAlla test gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(fel)); sys.exit(1 if fel else 0)
