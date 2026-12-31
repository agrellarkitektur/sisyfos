#!/usr/bin/env python3
"""
Tidfull 0.21.3 – slå ihop två bokfiler, raden om ny version, och besked när boken inte når kontot.

  1  Utan konto: två kopior av samma bok med olika ny tid – förhandsvisningen, valen per ruta, summorna, Ångra,
     samma fil en gång till (inget nytt), Ersätt min bok, en annan bok kan bara ersätta
  2  Särfall: samma post ändrad på båda hållen, tömd ruta, flyttad tid, tre poster, hanterad och signerad tid, kostnader,
     dagsanteckningar, fakturanummer, nytt projekt, krockande projektuppgifter, äldre filformat, klocka som gått före
  3  Med konto: resultatet når den andra enheten, Ångra når också dit och river inte upp den andra enhetens tid; en fil
     som är äldre än senaste synken tar inte bort något; krypterade kopior (samma nyckel och en annan nyckel)
  4  Ny version: raden visas, laddar aldrig om av sig själv, sparar det som skrivs och synkar före omladdningen
  5  Inget nät / når inte servern / inte sparad i kontot sedan …

Kör:  python3 test/slaihop_test.py     (startar servern själv; kräver php)
"""
import copy, importlib.util, json, pathlib, re, sys, time
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
src = (ROT / 'test' / 'rattning2_test.py').read_text(encoding='utf-8').split("\ndelar = sys.argv[1:]")[0]
H = {'__file__': str(ROT / 'test' / 'rattning2_test.py'), '__name__': 'hjalp'}; exec(compile(src, 'rattning2_test.py', 'exec'), H)
Server, enhet, akt, ev, synka, registrera, logga_in, nat, fel, ok, BOK, PW, WEB_JS = (H[k] for k in 'Server enhet akt ev synka registrera logga_in nat fel ok BOK PW WEB_JS'.split())
BILD = ROT / 'test' / '_bilder'; BILD.mkdir(exist_ok=True)
D = [f'2026-12-{d:02d}' for d in range(1, 32)]
A1, A2 = 'proj1~upg1', 'proj1~upg2'

n = [0]
def post(rk, d, h, note='', at='2026-12-28T10:00:00.000Z', eid=None, **x):
    n[0] += 1; p, t = rk.split('~'); eid = eid or f'ent{n[0]}'
    return {'id': f'hv{n[0]}', 'entryId': eid, 'type': 'create', 'at': at, 'by': 'pers1', 'data': {'date': d, 'projectId': p, 'taskId': t, 'roleId': 'roll1', 'hours': h, 'note': note, 'rate': 1000, **x}}
def handelse(typ, eid, data=None, at='2026-12-28T12:00:00.000Z', **x):
    n[0] += 1; return {'id': f'hv{n[0]}', 'entryId': eid, 'type': typ, 'at': at, 'by': 'pers1', **({'data': data} if data is not None else {}), **x}
def bok(*evs, fran=None):
    b = copy.deepcopy(fran or BOK); b['logs']['pers1']['events'] += [copy.deepcopy(e) for e in evs]; return b
cell = lambda pg, rk, d: ev(pg, "([k, d]) => { const c = cell(k, d); return c && [c.hours, c.note]; }", [rk, d])
summa = lambda pg: ev(pg, "() => Math.round(live().reduce((s, e) => s + e.hours, 0) * 100) / 100")
def plan(pg, b): return ev(pg, "(b) => { const p = joinPlan(b); return { clash: p.clash.map(x => [x.k.split('|').slice(1).join('|'), x.o?.hours ?? null, x.t?.hours ?? null, x.j?.hours ?? null, x.pick]), add: p.diff.add.length, chg: p.diff.chg.length, del: p.diff.del.length, lock: p.lock.length, twin: p.twin.length, costs: p.costs.length, dn: p.dn.length, P: [p.P.add.length, p.P.chg.length, p.P.del.length], cf: p.cf.map(c => c.label), any: p.any, base: p.base, renum: p.renum.length }; }", b)
def oppna(pg, b, S, namn='bok.json'):
    f = pathlib.Path(S.tmp, namn); f.write_text(b if isinstance(b, str) else json.dumps(b), encoding='utf-8')
    akt(pg, 'importBook'); pg.set_input_files('#imFile', str(f)); pg.click('#dlg [data-act=doImport]'); pg.wait_for_timeout(400)
def ihop(pg): pg.click('#dlg [data-act=joinGo]'); pg.wait_for_timeout(500)
def angra(pg): pg.click('#toast [data-act=toastAct]'); pg.wait_for_timeout(400)
def valj(pg, dag, v): i = ev(pg, "(d) => st.join.p.clash.findIndex(x => x.k.endsWith(d))", dag); pg.select_option(f'#dlg [data-jn="{i}"]', v)

def lokalt(br, S):
    mina = [post(A1, D[0], 4, 'mötet'), post(A1, D[1], 3, 'samma'), post(A1, D[2], 2, 'ritning'), post(A2, D[3], 5, 'bara här')]
    fil = [post(A1, D[1], 3, 'samma'), post(A1, D[2], 1.5, 'telefon'), post(A2, D[4], 6, 'bara filen'), post(A1, D[7], 2, 'också filen')]
    pg = enhet(br, S, bok(*mina)); s0 = summa(pg); fore = ev(pg, "() => JSON.stringify(S)")
    oppna(pg, bok(*fil), S); t = pg.inner_text('#dlg')
    ok('Slå ihop med min bok?' in t and '2 nya rutor med tid' in t and '(8,0 h)' in t, '1: förhandsvisningen säger vad som kommer från filen')
    ok(pg.locator('#dlg .jn-c').count() == 2 and ev(pg, "() => JSON.stringify(S)") == fore, '1: två rutor att välja, inget är ändrat än')
    ok([pg.input_value(f'#dlg [data-jn="{i}"]') for i in (0, 1)] == ['o', 'j'], '1: lika tid → behåll en, olika tid → lägg ihop')
    for w, namn in ((1280, 'dator'), (390, 'telefon')):
        pg.set_viewport_size({'width': w, 'height': 844}); pg.wait_for_timeout(200)
        if w == 390: pg.evaluate("() => document.documentElement.dataset.theme = 'dark'")
        ok(pg.evaluate("() => { const d = document.getElementById('dlg'); return d.scrollWidth <= d.clientWidth + 1; }"), f'1: rutan får plats i bredd ({w} px)'); pg.screenshot(path=str(BILD / f'slaihop-{namn}.png'))
    pg.evaluate("() => document.documentElement.dataset.theme = 'light'"); pg.set_viewport_size({'width': 1280, 'height': 900})
    pg.select_option('#jnAll', 't'); ok([pg.input_value(f'#dlg [data-jn="{i}"]') for i in (0, 1)] == ['t', 't'], '1: Välj för alla'); pg.select_option('#jnAll', '')
    ok([pg.input_value(f'#dlg [data-jn="{i}"]') for i in (0, 1)] == ['o', 'j'], '1: tillbaka till förslagen')
    ihop(pg)
    ok([cell(pg, A1, D[1]), cell(pg, A1, D[2])[0], cell(pg, A2, D[3])[0], cell(pg, A2, D[4])[0]] == [[3, 'samma'], 3.5, 5, 6], f'1: rutorna efter sammanslagningen ({cell(pg, A1, D[1])}, {cell(pg, A1, D[2])})')
    ok(summa(pg) == s0 + 1.5 + 6 + 2, f'1: summan stämmer ({s0} → {summa(pg)})')
    ids = ev(pg, "() => S.logs.pers1.events.map(e => e.id)"); ok(len(ids) == len(set(ids)), '1: ingen händelse dubblerad')
    s1 = summa(pg); ev(pg, "() => { derive(); return 1; }"); ok(summa(pg) == s1, '1: samma summa när boken räknas om ur loggen')
    pg.reload(); pg.wait_for_function('() => window.SISYFOS?.S'); ok(summa(pg) == s1, '1: och efter omladdning')
    oppna(pg, bok(*fil), S); ok('inget nytt' in pg.inner_text('#dlg'), '1: samma fil en gång till innehåller inget nytt'); pg.click('#dlg .btn.primary')
    # Ångra
    ny = bok(post(A1, D[8], 7, 'ångras')); oppna(pg, ny, S); ihop(pg); ok(cell(pg, A1, D[8]) == [7, 'ångras'], '1: en ny ruta till')
    angra(pg); ok(cell(pg, A1, D[8]) is None and summa(pg) == s1, '1: Ångra lägger tillbaka boken')
    ok(ev(pg, "async () => { const r = indexedDB.open('sisyfos'); const db = await new Promise(s => r.onsuccess = () => s(r.result)); const q = db.transaction('snaps').objectStore('snaps').getAll(); const l = await new Promise(s => q.onsuccess = () => s(q.result)); db.close(); return l.filter(x => x.reason === 'Före sammanslagning med fil').length; }") >= 2, '1: en ögonblicksbild togs före')
    # Valen skrivs rätt
    for v, h in (('o', 2), ('t', 1.5), ('j', 3.5)):
        q = enhet(br, S, bok(*mina)); oppna(q, bok(*fil), S); valj(q, D[2], v); ihop(q); ev(q, "() => { derive(); return 1; }")
        ok(cell(q, A1, D[2])[0] == h, f'1: valet {v} ger {h} h ({cell(q, A1, D[2])})'); ok(not q.fel, f'1: inga skriptfel ({q.fel[:1]})'); q.context.close()
    # Ersätt
    oppna(pg, bok(*fil), S); pg.click('#dlg [data-act=joinReplace]'); pg.wait_for_timeout(400); ok(cell(pg, A2, D[3]) is None and cell(pg, A2, D[4])[0] == 6, '1: Ersätt min bok ersätter')
    angra(pg); ok(summa(pg) == s1, '1: och går att ångra')
    annan = bok(); annan['register']['org']['id'] = 'oannan'; annan['register']['book']['name'] = 'En annan'; oppna(pg, annan, S)
    ok(ev(pg, "() => R().book.name") == 'En annan' and not pg.is_visible('#dlg'), '1: en annan bok ersätter som förut')
    ok(not pg.fel, f'1: inga skriptfel ({pg.fel[:1]})'); pg.context.close()

def sarfall(br, S):
    pg = enhet(br, S, bok()); ladda = lambda b: ev(pg, "(b) => { S = migrate(b); derive(); render(); return 1; }", b)
    k = [post(A1, D[i], 4, 'grund', at='2026-12-20T08:00:00.000Z', eid=f'g{i}') for i in range(8)]; g = bok(*k)
    upp = lambda i, h, at, **x: handelse('update', f'g{i}', {'hours': h, **x}, at=at)
    # samma post ändrad på båda hållen (0), bara i filen (1), tömd i filen och ändrad här (2), tömd i filen (3)
    ladda(bok(upp(0, 6, '2026-12-21T08:00:00.000Z'), upp(2, 5, '2026-12-22T08:00:00.000Z'), fran=g))
    f = bok(upp(0, 5, '2026-12-22T08:00:00.000Z'), upp(1, 7, '2026-12-22T08:00:00.000Z'), handelse('delete', 'g2', at='2026-12-21T08:00:00.000Z'), handelse('delete', 'g3'), fran=g); p = plan(pg, f)
    ok(p['clash'] == [[f'{A1}|{D[0]}', 6, 5, None, 't'], [f'{A1}|{D[2]}', 5, None, None, 'o']] and (p['add'], p['chg'], p['del']) == (0, 1, 1), f'2: samma post på två håll, tömd mot ändrad ({p})')
    oppna(pg, f, S); valj(pg, D[0], 'o'); ihop(pg); ev(pg, "() => { derive(); return 1; }")
    ok([cell(pg, A1, D[i]) for i in range(4)] == [[6, 'grund'], [7, 'grund'], [5, 'grund'], None], f'2: valen gäller, tiden som ändrats här står kvar ({[cell(pg, A1, D[i]) for i in range(4)]})')
    # flyttad här, timmarna ändrade i filen: inte två rutor att välja, och tiden räknas en gång
    ladda(bok(handelse('update', 'g4', {'date': D[14]}, at='2026-12-21T08:00:00.000Z'), fran=g)); s = summa(pg); p = plan(pg, bok(upp(4, 5, '2026-12-22T08:00:00.000Z'), fran=g)); ok(p['clash'] == [] and p['chg'] == 1, f'2: flyttad tid ({p["clash"]})')
    oppna(pg, bok(upp(4, 5, '2026-12-22T08:00:00.000Z'), fran=g), S); ihop(pg); ok(cell(pg, A1, D[14]) == [5, 'grund'] and cell(pg, A1, D[4]) is None and summa(pg) == s + 1, '2: tiden finns på den nya dagen, en gång')
    # tre poster: rutan har redan två ihopslagna här
    x, y, z = post(A2, D[20], 1, 'a'), post(A2, D[20], 2, 'b', at='2026-12-28T10:01:00.000Z'), post(A2, D[20], 4, 'c', at='2026-12-28T10:02:00.000Z')
    for v, h in (('o', 3), ('t', 4), ('j', 7)):
        ladda(bok(x, y)); oppna(pg, bok(z), S); valj(pg, D[20], v); ihop(pg); ev(pg, "() => { derive(); return 1; }"); ok(cell(pg, A2, D[20])[0] == h, f'2: 1 + 2 h här och 4 h i filen, val {v} → {h} h ({cell(pg, A2, D[20])})')
    # klocka som gått före i filen
    ladda(bok(post(A2, D[21], 2, 'här'))); oppna(pg, bok(post(A2, D[21], 3, 'framtid', at='2027-03-01T08:00:00.000Z')), S); valj(pg, D[21], 'o'); ihop(pg)
    ok(ev(pg, "() => { const b = JSON.parse(JSON.stringify(S)); b.logs.pers1.events.sort((a, c) => a.at < c.at ? -1 : a.at > c.at ? 1 : 0); S = migrate(b); derive(); return cell('proj1~upg2', '2026-12-22').hours; }") == 2, '2: valet gäller fast en klocka gått före')
    # hanterad och signerad
    h = bok(post(A1, D[10], 4, 'fakturerad')); h['register']['handled'].setdefault('proj1', []).append({'id': 'hdX', 'from': D[7], 'to': D[12], 'at': '2026-12-27T08:00:00.000Z', 'by': 'pers1', 'hours': 4, 'amount': 4000})
    h['register']['signed']['pers1|2026-12-21'] = {'at': '2026-12-27T08:00:00.000Z', 'by': 'pers1'}
    ladda(h); f = bok(post(A1, D[10], 2, 'annat'), post(A1, D[8], 1, 'missad'), post(A2, D[22], 1, 'signerad')); p = plan(pg, f)
    ok(p['clash'][0][4] == 'o' and p['lock'] == 2, f'2: låst tid behålls som förslag, och ny tid i låst period varnas ({p})')
    oppna(pg, f, S); ok('hanterad eller signerad tid' in pg.inner_text('#dlg'), '2: varningen syns'); ihop(pg); ok(cell(pg, A1, D[10]) == [4, 'fakturerad'] and ev(pg, f"() => !!handled('proj1', '{D[10]}')"), '2: den hanterade rutan är oförändrad')
    ladda(f); p = plan(pg, h); ok(p['clash'][0][4] == 't', '2: hanterad i filen → filens som förslag')
    # kostnader, dagsanteckning, fakturanummer, projekt
    kost = lambda i, txt: {'id': 'ke' + i, 'entryId': 'kx' + i, 'type': 'cost', 'at': '2026-12-28T10:00:00.000Z', 'by': 'pers1', 'data': {'date': D[15], 'projectId': 'proj1', 'taskId': 'upg1', 'text': txt, 'amount': 500, 'markup': 0}}
    dn = lambda i, txt: {'id': 'dn' + i, 'entryId': None, 'type': 'daynote', 'at': f'2026-12-28T1{i}:00:00.000Z', 'by': 'pers1', 'data': {'date': D[15], 'text': txt}}
    inv = lambda i, at, to: {'id': i, 'kind': 'invoice', 'status': 'issued', 'no': 904, 'num': '904', 'prefix': '', 'at': at, 'created': at, 'by': 'pers1', 'issued': '2026-12-28', 'due': '2027-01-27', 'buyer': {'name': to}, 'lines': [], 'vat': 25, 'net': 100, 'vatA': 25, 'total': 125, 'round': 0, 'pay': 125, 'ocrMode': 'std', 'ocr': '1', 'spans': [], 'seller': {}}
    a, b = bok(kost('1', 'Taxi'), dn('1', 'platsbesök')), bok(kost('2', 'taxi '), kost('3', 'Kopior'), dn('2', 'regn'), post('projNy~tN', D[16], 3, 'nytt'))
    a['register']['invoices'].append(inv('fA', '2026-12-28T11:00:00.000Z', 'Min kund')); b['register']['invoices'].append(inv('fB', '2026-12-28T09:00:00.000Z', 'Filens kund'))
    np = copy.deepcopy(BOK['register']['projects'][0]); np.update({'id': 'projNy', 'name': 'Nya huset', 'number': '26900', 'tasks': [{'id': 'tN', 'name': 'Utredning', 'billable': True}], 'roleRates': {}, 'personRates': {}}); b['register']['projects'].append(np)
    a['register']['projects'][0]['budgetKr'] = 111000; b['register']['projects'][0]['budgetKr'] = 222000
    for val, bud in (('o', 111000), ('t', 222000)):
        ladda(copy.deepcopy(a)); p = plan(pg, b); oppna(pg, b, S); t = pg.inner_text('#dlg')
        if val == 'o':
            ok(p['twin'] == 1 and p['costs'] == 2 and p['dn'] == 1 and p['P'][0] == 1 and p['cf'] and p['renum'] == 1, f'2: kostnad i båda, dagsanteckning, nytt projekt, krock, fakturanummer ({p})')
            ok('Nya huset' in t and 'Filens kund' in t and 'Olika uppgifter' in t, '2: allt står i rutan'); pg.screenshot(path=str(BILD / 'slaihop-allt.png'))
        pg.check(f'#dlg [name=jnCf][value={val}]'); ihop(pg)
        ok(ev(pg, "() => R().projects.find(p => p.id === 'proj1').budgetKr") == bud, f'2: olika uppgifter – {val} ger budgeten {bud}')
        ok(sorted(ev(pg, f"() => costsAt('{A1}', '{D[15]}').map(c => c.text.trim())")) == ['Kopior', 'Taxi'], '2: samma kostnad räknas en gång')
        ok(ev(pg, "() => { const x = Object.fromEntries(R().invoices.map(f => [f.id, f.num])); return [x.fA, x.fB]; }") == ['904', '905'], '2: fakturan här behåller numret')
        ok(cell(pg, 'projNy~tN', D[16]) == [3, 'nytt'], '2: tiden på det nya projektet')
        ok(ev(pg, "() => S.logs.pers1.events.filter(e => e.type === 'daynote').pop().data.text") == 'platsbesök. regn', '2: dagsanteckningarna efter varandra')
        pg.wait_for_timeout(500)
        if pg.is_visible('#dlg [data-act=renumOk]'): pg.click('#dlg [data-act=renumOk]')
    # äldre format av samma bok
    g10 = json.loads((ROT / 'test' / 'bocker' / 'format-10.json').read_text(encoding='utf-8')); ladda(bok(post(A1, D[1], 4, 'ny'))); s = summa(pg); oppna(pg, g10, S)
    ok('Slå ihop' in pg.inner_text('#dlg') or 'inget nytt' in pg.inner_text('#dlg'), '2: en fil i format 10 känns igen som samma bok')
    if pg.locator('#dlg [data-act=joinGo]').count(): ihop(pg)
    else: pg.click('#dlg .btn.primary')
    ok(cell(pg, A1, D[1]) == [4, 'ny'] and summa(pg) >= s, '2: och inget försvinner'); ok(not pg.fel, f'2: inga skriptfel ({pg.fel[:2]})'); pg.context.close()

def konto(br, S):
    A = enhet(br, S, BOK); registrera(A, S.kod(), 'ihop@example.se'); fil0 = ev(A, "() => JSON.parse(JSON.stringify(S))")
    B = enhet(br, S); logga_in(B, 'ihop@example.se'); satt = lambda pg, rk, d, h, note: ev(pg, "([k, d, h, n]) => { setCell(k, d, { hours: h, note: n }); return 1; }", [rk, d, h, note])
    ok(ev(B, "() => canon(S.register) ") == ev(A, "() => canon(S.register)"), '3: två enheter i samma konto')
    satt(B, A1, D[0], 2, 'från B'); ev(B, "() => { R().projects.push({ ...JSON.parse(JSON.stringify(R().projects[0])), id: 'projB', name: 'Bara B', number: '26901', handled: undefined }); save(); return 1; }"); synka(B); synka(A)
    # filen är äldre än senaste synken: inget av det som tillkommit sedan dess får läsas som borttaget
    f = bok(post(A1, D[1], 8, 'jobbdatorn'), fran=fil0); p = plan(A, f); ok(not p['base'] and p['P'][2] == 0 and p['del'] == 0 and p['add'] == 1, f'3: en äldre fil tar inte bort något ({p})')
    ny = bok(handelse('delete', ev(A, f"() => cell('{A1}', '{D[0]}').id"), at=ev(A, '() => new Date(Date.now() + 60000).toISOString()')), fran=ev(A, "() => JSON.parse(JSON.stringify(S))")); p = plan(A, ny); ok(p['base'] and p['del'] == 1, '3: en fil som utgår från senaste synken slås ihop med den som bas')
    oppna(A, f, S); ihop(A); synka(A); synka(B)
    ok([cell(x, A1, D[1]) for x in (A, B)] == [[8, 'jobbdatorn']] * 2 and [cell(x, A1, D[0]) for x in (A, B)] == [[2, 'från B']] * 2, '3: tiden från filen når den andra enheten')
    ok(all(ev(x, "() => R().projects.some(p => p.id === 'projB')") for x in (A, B)) and not A.evaluate(WEB_JS).get('replace'), '3: projektet från B finns kvar, ingen ersättning i kontot')
    # Ångra efter att den andra enheten hunnit skriva
    oppna(A, bok(post(A1, D[2], 5, 'ångras'), fran=fil0), S); ihop(A)
    satt(B, A1, D[3], 1, 'B under tiden'); synka(B); angra(A); synka(A); synka(B); synka(A)
    ok([cell(x, A1, D[2]) for x in (A, B)] == [None] * 2 and [cell(x, A1, D[3]) for x in (A, B)] == [[1, 'B under tiden']] * 2, '3: Ångra tar bort filens tid men inte den andra enhetens')
    # samma nyckel och en annan nyckel
    txt = ev(B, "async (h) => { const b = JSON.parse(JSON.stringify(S)); b.logs.pers1.events.push(h); return encBookText(b); }", post(A1, D[5], 3, 'krypterad'))
    oppna(A, txt, S, 'k.sisyfos'); A.fill('#ulPw', PW); A.click('#dlg [data-act=encOpenGo]'); A.wait_for_selector('#dlg [data-act=joinGo]', timeout=30000); ihop(A); synka(A); synka(B); ok(cell(B, A1, D[5]) == [3, 'krypterad'], '3: krypterad kopia från kontot slås ihop')
    C = enhet(br, S, bok(post(A1, D[6], 4, 'gammalt konto'), fran=fil0)); registrera(C, S.kod(), 'gammal-ihop@example.se'); txt = ev(C, "async () => encBookText(JSON.parse(JSON.stringify(S)))"); fp = ev(A, "() => R().people[0].keys?.fp")
    oppna(A, txt, S, 'g.sisyfos'); A.fill('#ulPw', PW); A.click('#dlg [data-act=encOpenGo]'); A.wait_for_selector('#dlg [data-act=joinGo]', timeout=30000); ihop(A); synka(A); synka(B)
    ok(cell(B, A1, D[6]) == [4, 'gammalt konto'] and ev(A, "() => !!st.web?.token && R().people[0].keys?.fp") == fp, '3: en kopia med ett annat kontos nyckel slås ihop; inloggningen och nyckeln här står kvar')
    B.reload(); B.wait_for_function('() => window.SISYFOS?.S'); synka(B); ok(cell(B, A1, D[6]) == [4, 'gammalt konto'], '3: kontots bok går att läsa efter omladdning')
    ok(not (A.fel or B.fel or C.fel), f'3: inga skriptfel ({A.fel[:1]}{B.fel[:1]}{C.fel[:1]})'); C.context.close()

    # ── 4 Ny version
    ok(ev(A, "() => [verNewer('0.21.10', '0.21.9'), verNewer('0.21.3', '0.21.3'), verNewer('0.21.2', '0.21.3'), verNewer('1.0.0', '0.99.0')]") == [True, False, False, True], '4: versioner jämförs som tal')
    ok(not A.is_visible('#verBar'), '4: ingen rad när versionen är den senaste')
    sw = pathlib.Path(S.web, 'sw.js'); gammal = sw.read_text(encoding='utf-8'); sw.write_text(re.sub(r"VERSION = '[^']+'", "VERSION = '0.99.0'", gammal, count=1), encoding='utf-8')
    ev(A, "() => verCheck()"); A.wait_for_timeout(300); ok(not A.is_visible('#verBar'), '4: frågar högst en gång i timmen')
    A.evaluate("() => window.__samma = 1"); ev(A, "() => verAgain()"); A.wait_for_timeout(500); ok(A.is_visible('#verBar') and '0.99.0' in A.inner_text('#verBar') and A.evaluate('() => window.__samma') == 1, '4: raden visas, sidan laddas inte om av sig själv')
    A.screenshot(path=str(BILD / 'slaihop-version.png')); A.click('#verBar [data-act=verLater]'); ok(not A.is_visible('#verBar'), '4: Senare döljer raden'); ev(A, "() => verAgain()"); A.wait_for_timeout(500)
    ev(A, f"() => {{ st.page = 'tid'; st.view = 'day'; st.day = '{D[9]}'; st.week = monday(st.day); setCell('{A1}', '{D[9]}', {{ hours: 1 }}); render(); return 1; }}"); A.wait_for_timeout(500)
    inp = A.locator(f'[id="h_{A1}_{D[9]}"]'); inp.click(); inp.fill('6'); A.click('#verBar [data-act=verReload]'); A.wait_for_function('() => !window.__samma && window.SISYFOS?.S', timeout=20000)
    ok(cell(A, A1, D[9])[0] == 6, f'4: det som skrevs sparades före omladdningen ({cell(A, A1, D[9])})'); synka(B); ok(cell(B, A1, D[9])[0] == 6, '4: och hade hunnit till kontot'); sw.write_text(gammal, encoding='utf-8')

    # ── 5 Nätet och servern
    st_ = lambda pg: pg.inner_text('#saveState .t'); synka(A)
    nat(A, False); satt(A, A1, D[10], 1, 'x'); A.wait_for_timeout(500); akt(A, 'webSyncNow'); A.wait_for_timeout(500); ok('Offline' in st_(A), f'5: inget nät ({st_(A)})'); nat(A, True); synka(A)
    A.route('**/api.php*', lambda r: r.abort()); satt(A, A1, D[11], 1, 'y'); A.wait_for_timeout(500); akt(A, 'webSyncNow'); A.wait_for_timeout(800)
    ok('Når inte servern' in st_(A) and ev(A, "() => webWhy()").startswith('Webbläsaren har nät'), f'5: nät men ingen server ({st_(A)})'); ok(A.locator('.alert.unsync').count() == 0, '5: ingen varning första dagen')
    aldre = """(d) => new Promise(res => { const t = Date.now() - d * 864e5, w = SISYFOS.st.web; w.saved = Math.floor(t / 1000); w.okAt = new Date(t).toISOString();
        SISYFOS.S.logs.pers1.events.slice(-1)[0].at = new Date(t + 60000).toISOString(); SISYFOS.webState('noserver'); res(1); })"""
    A.evaluate(aldre, 2); A.wait_for_timeout(200); ok(A.locator('.alert.unsync').count() == 0, '5: ingen varning efter två dagar')
    A.evaluate(aldre, 21); A.wait_for_timeout(200); t = A.inner_text('.alert.unsync'); ok('Inte sparad i kontot sedan' in t and 'säkerhetskopia' in t and 'webbfilter' in t and 'Inte sparad i kontot sedan' in st_(A), '5: tydlig varning efter tre veckor')
    A.screenshot(path=str(BILD / 'slaihop-osynkad.png')); ev(A, "() => { st.page = 'installningar'; render(); return 1; }"); A.wait_for_timeout(600); ok('webbfilter' in A.inner_text('#svMode'), '5: förklaringen finns i Spara boken'); ev(A, "() => { st.page = 'tid'; render(); return 1; }")
    # en gammal fil som just slagits ihop är inte försenad; bara gammal kontakt utan ändringar är inget problem
    A.unroute('**/api.php*'); synka(A); ok(A.locator('.alert.unsync').count() == 0 and 'Sparad i kontot' in st_(A), '5: varningen försvinner när boken sparats')
    A.evaluate("() => { const w = SISYFOS.st.web; w.saved = 1; w.okAt = null; SISYFOS.webState('noserver'); }"); A.wait_for_timeout(200); ok(A.locator('.alert.unsync').count() == 0, '5: ingen varning när allt redan är sparat')
    A.evaluate("() => { SISYFOS.st.web.okAt = new Date().toISOString(); }"); oppna(A, bok(post(A1, D[12], 2, 'gammal', at='2026-10-01T08:00:00.000Z'), fran=fil0), S); ihop(A); A.evaluate("() => SISYFOS.webState('noserver')"); ok(A.locator('.alert.unsync').count() == 0, '5: ingen falsk varning efter en sammanslagning')
    ok(not A.fel, f'5: inga skriptfel ({A.fel[:2]})')

S = Server()
try:
    with sync_playwright() as p:
        br = p.chromium.launch()
        for f in (lokalt, sarfall, konto):
            if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f(br, S)
        br.close()
finally: S.stop()
print('\nAlla test gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(fel)); sys.exit(1 if fel else 0)
