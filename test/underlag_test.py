#!/usr/bin/env python3
"""
Tidfull 0.25.1 – underlaget och projektets rapporter (filformat 15, oförändrat).

Lokalt (klockan 2026-12-10):
  – testarens väg: enkelt läge, fast pris, hela beloppet utan tid, eget periodnamn, byte till fullt läge, ny kund, koppla projektet
  – Andel mot en egen uträkning: ojämna belopp, minus, flera projekt, kostnader, egna rader; alltid 100 % tillsammans
  – Visa inte och Andel: inga timmar och inga à-priser på papperet, i PDF:en eller på dagboksraderna; CSV:en oförändrad
  – delbetalning, slutbetalning och fast pris; tomma rader; skede utanför perioden och Ta med
  – kunden i enkelt läge (byter namn i stället för att bli två), Välj kund, Koppla befintligt projekt, Ångra
  – knappen Rapporter, projektets flikar, från dagboken till underlaget; faktura; 390 px; skriptkod
Gamla: rapporter gjorda i 0.24.0 och 0.25.0 (ur git) ser likadana ut, underlag med kund och tid är oförändrade,
       och 0.25.0 öppnar en bok med de nya valen utan att tappa något

Kör:  python3 test/underlag_test.py [lokalt] [gamla]     (startar servern själv; kräver php, poppler-utils och git-historiken)
"""
import math, pathlib, sys
ROT = pathlib.Path(__file__).resolve().parent.parent
exec(compile((ROT / 'test' / 'betalplan_test.py').read_text(encoding='utf-8').split('\ndef lokalt():')[0], 'betalplan_test.py', 'exec'))
PAPPER = "() => document.querySelector('#main .paper').innerText"
NYPDF = "() => { const v = invSel(), [f, t] = invPeriod(); return Array.from(invoicePdf(invoiceData(v.sel, f, t, v.old, v.rows, v.show), v.sel)); }"
KOLL = "() => { const v = invSel(), [f, t] = invPeriod(), d = invoiceData(v.sel, f, t, v.old, v.rows, v.show); return { net: d.amount + d.exA, rader: [...d.projects.flatMap(x => [...x.lines.map(l => [l.amount, l.sh]), ...x.parts.map(l => [l.amount, l.sh]), ...x.costs.map(l => [l.total, l.sh])]), ...d.xr.map(l => [l.total, l.sh])], ex: d.ex }; }"
ren = lambda s: re.sub(r'\s+', ' ', nb(s))
def pap(pg): return ren(pg.evaluate(PAPPER))
def pdft(pg): return ren(pdf(ev(pg, NYPDF)))
def andelar(b):
    """Egen uträkning: hela procent, summan 100, de med störst rest får var sin till"""
    net = sum(b); e = [x / net * 100 for x in b]; f = [math.floor(x + 1e-9) for x in e]
    for i in sorted(range(len(b)), key=lambda i: -(e[i] - f[i]))[:100 - sum(f)]: f[i] += 1
    return f
def boka(pg, text): pg.fill('#quickIn', text); pg.press('#quickIn', 'Enter'); pg.wait_for_timeout(250)

def lokalt():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch()
        # ── testarens väg: enkelt läge, fast pris, ingen tid, ingen kund
        bok = copy.deepcopy(B15); bok['register']['book']['mode'] = 'simple'; pg = sida(br, S, bok); n0 = len(bok['register']['customers'])
        akt(pg, 'page', page='projekt'); akt(pg, 'newProject'); ok(pg.is_visible('#npCust') and pg.locator('#npCust[data-ac]').count() == 0, 'enkelt läge: Nytt projekt har ett kundfält i fritext')
        pg.fill('#npName', 'Sommarhus'); pg.select_option('#npPay', 'fix'); pg.fill('#npBud', '80000'); pg.click('#npForm button[type=submit]'); pg.wait_for_timeout(300); pid = ev(pg, "() => R().projects.at(-1).id")
        akt(pg, 'openProject', p=pid); b = pg.locator('.dp-acts [data-act=projReps]'); ok(b.inner_text().strip() == 'Rapporter', 'knappen på projektsidan heter Rapporter'); b.click(); pg.wait_for_timeout(250)
        ok(ev(pg, "() => [rep().tab, invSel().sel, invPeriod()[1], invSel().old]") == ['invoice', 'p:' + pid, '2026-12-10', True], 'och öppnar projektets underlag till och med i dag'); ok(pg.locator('#ivS').count() == 0 and pg.locator('.rep-sug').count() == 0 and 'Sommarhus' in pg.inner_text('.rep-fp'), 'utan projektväljare och andra projekt'); ok([x.strip() for x in pg.locator('.wk-head .seg .lg').all_inner_texts()] == ['Fakturaunderlag', 'Historik'], 'flikarna i enkelt läge')
        pg.click('.fx-a [data-act=planPart]'); pg.fill('#ptVal', '100'); pg.click('#partForm button[type=submit]'); pg.wait_for_timeout(300); t, q = pap(pg), pdft(pg)
        for n, x in (('skärmen', t), ('PDF:en', q)):
            ok('Hela fastpriset' in x and '80 000 kr' in x and 'elbetalning' not in x and 'lutbetalning' not in x, f'{n}: allt på en gång är inte en delbetalning'); ok(not any(s in x.lower() for s in ('kund ', 'ingen kund', '0,0', 'roll', 'timmar', 'kvar av fastpriset')), f'{n}: inga tomma rader eller kolumner'); ok('100 000 kr' in x and 'och dagbok' not in x, f'{n}: summan med moms, och ingen dagbok i rubriken när det inte finns någon')
        ok(pg.locator('.no-c').count() == 0, 'ingen påminnelse om kund i enkelt läge'); pg.locator('.paper').screenshot(path=str(BILD / 'underlag_fast.png'))
        pg.click('#repInBtn'); pg.fill('#ivPer', 'hösten 2026'); pg.wait_for_timeout(150); ok('hösten 2026' in pap(pg) and pg.evaluate("() => document.activeElement.id") == 'ivPer', 'Avser period ändras på papperet medan man skriver'); pg.screenshot(path=str(BILD / 'underlag_innehall.png')); pg.keyboard.press('Escape')
        ok('hösten 2026' in pdft(pg) and ev(pg, "() => invPeriod()") == ['2026-12-01', '2026-12-10'], 'PDF:en följer med, perioden som räknas är orörd'); pg.screenshot(path=str(BILD / 'underlag_sida.png'))
        # kunden som fritext
        akt(pg, 'projEdit', p=pid); pg.fill('#pjCust', 'Eva Lnd'); pg.click('#pjForm button[type=submit]'); pg.wait_for_timeout(250); ok('Eva Lnd' in pap(pg), 'kunden står på underlaget'); k = ev(pg, f"() => proj('{pid}').customerId")
        akt(pg, 'projEdit', p=pid); pg.fill('#pjCust', 'Eva Lind'); pg.click('#pjForm button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, f"() => [proj('{pid}').customerId, R().customers.length]") == [k, n0 + 1] and 'Eva Lind' in pap(pg), 'rättad text byter namn på kunden i stället för att göra en till')
        akt(pg, 'projEdit', p='projF'); pg.fill('#pjCust', 'Någon annan'); pg.click('#pjForm button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, "() => [R().customers.find(c => c.id === 'kund1').name, R().customers.length]") == ['Familjen Strand', n0 + 2], 'en kund med fler projekt eller uppgifter byter inte namn')
        akt(pg, 'projEdit', p=pid); pg.fill('#pjCust', ''); pg.click('#pjForm button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, f"() => proj('{pid}').customerId") is None, 'tomt fält = ingen kund')
        # till fullt läge, ny kund, koppla
        ev(pg, "() => { setMode('full'); return 1; }"); pg.wait_for_timeout(300); pg.keyboard.press('Escape'); akt(pg, 'projReps', p=pid); ok('utan kundrad' in pg.inner_text('.no-c'), 'fullt läge: påminnelse ovanför papperet'); ok('kundrad' not in pap(pg), 'men inte på det'); pg.screenshot(path=str(BILD / 'underlag_utan_kund.png'))
        ok([x.strip() for x in pg.locator('.wk-head .seg .lg').all_inner_texts()] == ['Fakturaunderlag', 'Projektdagbok', 'Historik'], 'projektets flikar i fullt läge')
        akt(pg, 'page', page='kunder'); pg.click('.wk-head [data-act=custEdit]'); pg.fill('#cuName', 'Lind Bygg AB'); pg.click('#cuForm button[type=submit]'); pg.wait_for_timeout(300); c = ev(pg, "() => R().customers.at(-1).id"); akt(pg, 'openCustomer', c=c); pg.click('.dp-acts [data-act=custLink]'); pg.wait_for_timeout(150); pg.locator('#dlg').screenshot(path=str(BILD / 'underlag_koppla.png'))
        ok(pg.locator('#clForm .cl-p').first.get_attribute('value') == pid and pg.locator('#clForm .cl-p[value=proj4], #clForm .cl-p[value=proj5]').count() == 0, 'projekt utan kund står först, interna och frånvaro inte alls'); pg.click('#clForm button[type=submit]'); ok('minst ett' in pg.inner_text('#clErr'), 'inget valt: besked'); pg.check(f'#clForm .cl-p[value={pid}]'); pg.click('#clForm button[type=submit]'); pg.wait_for_timeout(300)
        ok(ev(pg, f"() => {{ const P = proj('{pid}'); return [P.customerId, isFix(P), P.fix.plan.length, P.budgetKr]; }}") == [c, True, 1, 80000], 'projektet är kopplat, fast pris och betalplan följde med'); angra(pg); ok(ev(pg, f"() => proj('{pid}').customerId") is None, 'Ångra')
        akt(pg, 'openProject', p=pid); pg.click('.dp-sub [data-act=custPick]'); pg.wait_for_timeout(150); pg.locator('#dlg').screenshot(path=str(BILD / 'underlag_valjkund.png')); pg.click('#cpForm button[type=submit]'); ok('Skriv' in pg.inner_text('#cpErr'), 'Välj kund kräver ett namn'); pg.fill('#cpCust', 'lind bygg ab')
        pg.click('#cpForm button[type=submit]'); pg.wait_for_timeout(300); ok(ev(pg, f"() => proj('{pid}').customerId") == c, 'Välj kund på projektsidan hittar den befintliga'); n = ev(pg, "() => R().customers.length"); akt(pg, 'custPick', p=pid); pg.fill('#cpCust', 'Helt Ny AB'); pg.locator('#cpForm button[type=submit]').click(); pg.wait_for_timeout(300); ok(ev(pg, "() => R().customers.length") == n + 1, 'eller skapar en ny'); angra(pg); ok(ev(pg, f"() => [proj('{pid}').customerId, R().customers.length]") == [c, n], 'Ångra tar bort den igen')
        akt(pg, 'projReps', p=pid); pg.click('#repInBtn'); pg.fill('#ivPer', 'hösten 2026'); pg.keyboard.press('Escape'); ok('Lind Bygg AB' in pap(pg) and 'hösten 2026' in pap(pg) and pg.locator('.no-c').count() == 0, 'underlaget har kunden och perioden'); markera(pg); R1 = ev(pg, SISTA); h = nb(ev(pg, RITA, R1['id'])[0]); ok('hösten 2026' in h and 'Hela fastpriset' in h and 'Lind Bygg AB' in h and R1['opt']['lv'] == 2 and R1['head']['P'][pid]['pt'] == 'hel', 'och historiken visar samma sak'); ok(ev(pg, "() => invSel().per") == {}, 'periodtexten följde med rapporten och står inte kvar till nästa')
        ok(ev(pg, "(id) => { const f = REPS().find(r => r.id === id); const a = invPreview(repData(f), f.sel); proj(f.sel.slice(2)).budgetKr = 160000; const b = invPreview(repData(f), f.sel); return a === b; }", R1['id']), 'ändrat fastpris ändrar inte rapporten'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── delbetalning, sedan slutbetalning
        pg = sida(br, S, med([{'id': 'd1', 'name': 'Skiss', 'pct': 30, 'ready': '2026-11-01'}, {'id': 'd2', 'name': 'Resten', 'rest': True}])); ev(pg, "() => { const P = proj('projF'); P.tasks = P.tasks.filter(t => !t.ata); save(); derive(); render(); return 1; }"); underlag(pg); t = pap(pg); ok('Fast pris, delbetalning' in t and 'Kvar av fastpriset efter detta 140 000 kr' in t, 'en del, mer återstår: delbetalning'); markera(pg); R1 = ev(pg, SISTA); f1 = ev(pg, RITA, R1['id'])
        akt(pg, 'planReady', p='projF', id='d2'); underlag(pg); t, q = pap(pg), pdft(pg); c = ev(pg, UND)['csv']; ok(all('lutbetalning' in x and 'elbetalning' not in x and 'Kvar av fastpriset' not in x for x in (t, q)) and 'Fast pris, slutbetalning' in c, 'det sista: slutbetalning på skärmen, i PDF och CSV')
        ev(pg, "() => { Object.assign(rep(), { tab: 'diary', pid: 'projF', ym: '2026-12', custom: false }); render(); return 1; }"); t = pap(pg); ok('Fast pris, slutbetalning' in t and '0,0' not in t, 'dagboken säger samma sak och skriver inga tomma timmar'); q = ren(pdf(ev(pg, "() => Array.from(diaryPdf(diaryData('projF', '2026-12-01', '2026-12-31', 'ex'), true))"))); ok('slutbetalning' in q and '0,0' not in q and 'Ingen tid' not in q, 'också som PDF')
        underlag(pg); markera(pg); ok('lutbetalning' in ev(pg, RITA, ev(pg, SISTA)['id'])[0] and ev(pg, RITA, R1['id']) == f1, 'historiken: slutbetalning, och den första är fortfarande en delbetalning'); pg.context.close()

        # ── andelar mot en egen uträkning
        pg = sida(br, S, B15); XR = [{'id': 'e1', 'text': 'Material', 'hours': 0, 'rate': 0, 'amount': 7777.77, 'markup': 12}, {'id': 'e2', 'text': 'Underkonsult', 'hours': 7.5, 'rate': 913, 'amount': None, 'markup': 0}]
        for sel in ('p:projF', 'p:proj1', 'c:kund1', 'all'):
            for xr in ([], XR):
                urval(pg, sel=sel, **{'from': '2026-08-01', 'to': '2026-12-10', 'hrs': 'share', 'fixT': False, 'xr': {sel: xr}}); k = ev(pg, KOLL); r = [x for x in k['rader'] if abs(x[0]) > .004]; ok([x[1] for x in r] == andelar([x[0] for x in r]) and sum(x[1] for x in r) == 100, f'{sel}{" med egna rader" if xr else ""}: {[x[1] for x in r]} = 100 %')
        for i in range(40):
            rn = random.Random(i); b = [round(rn.uniform(-900, 20000), 2) if rn.random() < .8 else rn.choice([1, 100, 33.33]) for _ in range(rn.randint(1, 12))]
            if sum(b) <= 1: continue
            a = ev(pg, "(b) => { const d = { projects: [], xr: b.map(x => ({ total: x })) }; shareOut(d); return d.xr.map(x => x.sh); }", b)
            if a != andelar(b) or sum(a) != 100: ok(False, f'slumpade belopp {b}: {a}'); break
        else: ok(True, '40 slumpade uppsättningar, också med minus')
        ok(ev(pg, "() => { const d = { projects: [], xr: [{ total: 100 }, { total: -100 }] }; shareOut(d); return d.xr.map(x => x.sh ?? null); }") == [None, None], 'summan noll: inga andelar i stället för fel')
        # material och arbete
        urval(pg, sel='p:proj1', **{'from': '2026-08-01', 'to': '2026-12-10', 'hrs': 'h', 'rows': True, 'xr': {}}); full, csv = pap(pg), ev(pg, UND)['csv']; ok('à-pris' in full.lower() and 'timmar' in full.lower(), 'förval: timmar och à-pris som förut'); urval(pg, sel='p:proj1', hrs='share', rows=True, **{'from': '2026-08-01', 'to': '2026-12-10'}); k = ev(pg, KOLL); arb = sum(x[1] for x in k['rader']) - sum(x[2] for x in k['ex'])
        t = pap(pg); ok(f'Arbete {arb} %' in t and f"Kostnader {k['ex'][0][2]} %" in t and arb + k['ex'][0][2] == 100 and 'Summa exkl. moms 100 %' in t, f"fakturan fördelar sig: arbete {arb} %, kostnader {k['ex'][0][2]} %"); pg.locator('.paper').screenshot(path=str(BILD / 'underlag_andel.png'))
        for H in ('share', 'none'):
            for rader, lay in ((True, 'rows'), (True, 'week'), (False, 'rows')):
                for show in ('open', 'both'):
                    for sel in ('p:proj1', 'p:projF', 'all'):
                        urval(pg, sel=sel, hrs=H, rows=rader, lay=lay, show=show, **{'from': '2026-08-01', 'to': '2026-12-10'}); t, q = pap(pg), pdft(pg)
                        for x in (t, q):
                            if re.search(r'\d,\d h\b|\d h\b|timmar', x.lower().replace('underlag för', '')) or re.search(r'/h\b', x): ok(False, f'{H} {sel} {lay} {show}: timmar syns: …{re.search(r".{30}(,. h|. h|timmar).{10}", x.lower())}')
                            if (' % ' in x.replace('Moms 25 %', '').replace('Skiss, 30 %', '')) != (H == 'share'): ok(False, f'{H} {sel} {lay} {show}: procent {"saknas" if H == "share" else "syns"}')
        ok(True, 'Andel och Visa inte: gick igenom 36 underlag på skärmen och som PDF')
        urval(pg, sel='p:proj1', hrs='none', rows=True, **{'from': '2026-08-01', 'to': '2026-12-10'}); ok(ev(pg, UND)['csv'] == csv, 'CSV:en är oförändrad'); priser = ev(pg, "() => [...new Set(live().filter(e => e.projectId === 'proj1').map(e => e.rate))]"); ok(all(f'{x:,.0f} kr'.replace(',', ' ') not in pap(pg).split('Kostnader')[0].split('Summa projektet')[0].split('Uppgift')[-1] for x in priser), 'inget à-pris på de löpande raderna'); pg.locator('.paper').screenshot(path=str(BILD / 'underlag_utan_timmar.png'))
        urval(pg, sel='p:projF', hrs='share', rows=False, fixT=False, **{'from': '2026-08-01', 'to': '2026-12-10'}); t = pap(pg); ok('Skiss, 30 %' not in t and re.search(r'Skiss \d+ % delbetalning 60 000 kr', t) is not None and 'Skiss, 30 %' in ev(pg, UND)['csv'], 'skedet står med bara ett procenttal, CSV:en har sin andel av fastpriset'); pg.locator('.paper').screenshot(path=str(BILD / 'underlag_andel_fast.png'))
        urval(pg, sel='p:projF', hrs='share', money=False, fixT=False, **{'from': '2026-08-01', 'to': '2026-12-10'}); t, q = pap(pg), pdft(pg); ok(all('Fördelning' in x and '100 %' in x for x in (t, q)) and ' kr' not in t.replace('Fast pris 200 000 kr', '').replace('tak 10 000 kr', ''), 'andel utan belopp'); urval(pg, sel='p:projF', hrs='none', money=False, fixT=False, rows=True, **{'from': '2026-08-01', 'to': '2026-12-10'}); ok('Fördelning' not in pap(pg) and len(ev(pg, NYPDF)) > 1000, 'varken timmar eller belopp')
        urval(pg, sel='p:projF', hrs='share', fixT=False, **{'from': '2026-08-01', 'to': '2026-12-10'}); f = pg.evaluate("() => document.querySelector('#main .paper .spec-t').outerHTML"); markera(pg); r = ev(pg, SISTA); ok(r['opt']['hrs'] == 'share' and [x['name'] for x in r['parts'] if 'planId' in x] == ['Skiss'] and [x['pct'] for x in r['parts'] if 'planId' in x] == [30] and f in ev(pg, "(id) => { const d = document.createElement('div'); d.innerHTML = invPreview(repData(REPS().find(x => x.id === id)), 'p:projF'); return d.querySelector('.spec-t').outerHTML; }", r['id']), 'rapporten i historiken har samma andelar')
        pg.click('#repInBtn'); ok(pg.locator('#ivHrs').input_value() == 'share', 'valet finns under Innehåll'); pg.select_option('#ivShow', 'hd'); pg.wait_for_timeout(150); ok(pg.locator('#ivHrs').is_disabled() and ' h' in pap(pg), 'hanterad tid visar alltid timmarna'); pg.keyboard.press('Escape'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── utanför perioden
        pg = sida(br, S, med([{'id': 's1', 'name': 'Skiss', 'pct': 30, 'ready': '2026-12-10'}, {'id': 's2', 'name': 'Resten', 'rest': True}])); underlag(pg, '2026-11-01', '2026-11-30'); u = ev(pg, UND); t = nb(pg.inner_text('.out-p')); ok('Skiss, 30 %' in t and '10 dec' in t and 'inte med' in t and u['pa'] == 3000, 'ett skede som blev klart efter perioden: det sägs'); pg.click('.out-p [data-act=ivInc]'); pg.wait_for_timeout(200)
        u2 = ev(pg, UND); ok(u2['net'] == u['net'] + 60000 and u2['h'] == u['h'] and ev(pg, 'invPeriod') == ['2026-11-01', '2026-11-30'] and 'men är med' in pg.inner_text('.out-p'), 'Ta med: skedet kommer med, perioden och tiden är oförändrade'); pg.screenshot(path=str(BILD / 'underlag_tamed.png')); markera(pg); ok(ev(pg, "() => [planPaid('projF'), !!handled('projF', '2026-12-01', 'f1'), Object.keys(invSel().inc).length]") == [60000, False, 0], 'det räknas som fakturerat, december låses inte'); pg.context.close()

        # ── flikarna
        pg = sida(br, S, B15); ev(pg, "() => { st.page = 'rapporter'; render(); return 1; }"); akt(pg, 'showDiary', p='proj3', ym='2026-10'); pg.click('.seg [data-tab=invoice]'); pg.wait_for_timeout(200); ok(ev(pg, "() => [invSel().sel, invPeriod()]") == ['p:proj3', ['2026-10-01', '2026-10-31']], 'från dagboken till underlaget: samma projekt och period')
        pg.select_option('#ivS', 'c:kund2'); pg.wait_for_timeout(150); pg.click('.seg [data-tab=diary]'); pg.click('.seg [data-tab=invoice]'); pg.wait_for_timeout(150); ok(ev(pg, "() => invSel().sel") == 'c:kund2', 'en vald kund står kvar när man bara tittar i dagboken'); pg.select_option('#ivS', 'p:proj1'); pg.wait_for_timeout(150); pg.click('.seg [data-tab=diary]'); ok(ev(pg, "() => rep().pid") == 'proj1', 'och åt andra hållet')
        akt(pg, 'projReps', p='proj1'); ok('inte är med' not in pap(pg) and ev(pg, "() => { const o = openSplit('proj1'), v = invSel(), [f, t] = invPeriod(), d = invoiceData(v.sel, f, t, v.old); return d.amount > 0 && Math.abs(d.amount - o.all.a) < .01 && f === o.first; }"), 'projektets underlag börjar vid den äldsta öppna tiden'); pg.click('.seg [data-tab=diary]'); ok(ev(pg, "() => [rep().pid, diaryPeriod()[1]]") == ['proj1', '2026-12-10'] and pg.locator('#rpP').count() == 0, 'dagboken för samma projekt'); pg.click('.seg [data-tab=history]'); ok(pg.locator('#hiP').count() == 0 and ev(pg, "() => rep().hp") == 'proj1' and 'Smeden' not in pg.inner_text('#hiBody'), 'historiken för samma projekt'); pg.click('.seg [data-tab=invoice]')
        akt(pg, 'ivPick', s='p:proj2'); ok('Smeden' in pg.inner_text('.rep-fp'), 'välj ett annat i panelen: fokus följer med'); pg.click('[data-act=repAllP]'); pg.wait_for_timeout(200); ok(pg.locator('#ivS').input_value() == 'all' and pg.locator('.rep-fp').count() == 0 and pg.locator('.seg [data-tab=month]').count() == 1, 'Alla projekt'); akt(pg, 'projReps', p='proj1'); akt(pg, 'page', page='rapporter'); ok(pg.locator('.rep-fp').count() == 0, 'menyn Rapporter visar allt igen'); akt(pg, 'projReps', p='proj4'); ok(ev(pg, "() => rep().tab") == 'diary' and pg.locator('.seg [data-tab=invoice]').count() == 0, 'internt projekt: dagboken')
        akt(pg, 'projReps', p='proj1'); akt(pg, 'repTab', tab='history'); i = ev(pg, "() => repAll().find(r => r.sel === 'p:projF')?.id || ''")
        if i: akt(pg, 'repOpen', id=i); ok(pg.locator('.rep-fp').count() == 0, 'en rapport från ett annat projekt släpper fokus')
        ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── faktura: perioden och slaget följer med
        pg = sida(br, S, med([{'id': 'd1', 'name': 'Allt', 'pct': 100, 'ready': '2026-11-01'}])); ev(pg, "() => { const P = proj('projF'); P.tasks = P.tasks.filter(t => !t.ata); save(); derive(); render(); return 1; }"); underlag(pg, per={'p:projF': 'hösten 2026.'}); pg.click('[data-act=invNew]'); pg.wait_for_timeout(300); ok(pg.locator('#iePer').input_value() == 'hösten 2026.', 'utkastet har periodtexten'); X = ev(pg, "() => JSON.parse(JSON.stringify(R().invoices.at(-1)))"); ok(nb(X['lines'][0]['text']).endswith('Fast pris: Allt, 100 %') and X['perTxt'] == 'hösten 2026.', f"raden: {X['lines'][0]['text']}")
        pg.fill('#ieName', 'Kund AB'); pg.click('#dlg [data-act=ieIssue]'); pg.wait_for_timeout(300); pg.click('#dlg [data-act=ieIssueGo]'); pg.wait_for_timeout(1200); r = ev(pg, SISTA); ok(['Period', 'hösten 2026.'] in r['head']['facts'] and r['head']['P']['projF']['pt'] == 'hel', 'rapporten i historiken också'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── 390 px mörkt, och skriptkod
        bredd = "() => document.documentElement.scrollWidth <= 390"
        for läge in ('simple', 'full'):
            bok = copy.deepcopy(B15); bok['register']['book']['mode'] = läge; pg = sida(br, S, bok, 390, 844); pg.evaluate("() => document.documentElement.dataset.theme = 'dark'"); akt(pg, 'openProject', p='projF'); ok(pg.evaluate(bredd), f'390 px {läge}: projektsidan'); pg.click('.dp-acts [data-act=projReps]'); pg.wait_for_timeout(250); ok(pg.evaluate(bredd), 'underlaget'); pg.screenshot(path=str(BILD / f'underlag_390_{läge}.png')); pg.click('#repInBtn'); pg.select_option('#ivHrs', 'share'); pg.wait_for_timeout(200); pg.screenshot(path=str(BILD / f'underlag_390_{läge}_meny.png')); ok(pg.evaluate(bredd), 'Innehåll'); pg.keyboard.press('Escape'); pg.locator('.paper').scroll_into_view_if_needed(); pg.context.close()
        X = '"><img src=x onerror="window.PWN=1">'; bok = med([{'id': 's1', 'name': X, 'pct': 30, 'ready': '2026-12-10'}]); linden(bok)['name'] = X; linden(bok)['customerId'] = None; pg = sida(br, S, bok); akt(pg, 'projReps', p='projF'); ev(pg, "(x) => { invSel().per = { 'p:projF': x }; invSel().from = '2026-11-01'; invSel().to = '2026-11-30'; render(); return 1; }", X); pg.click('#repInBtn'); pg.keyboard.press('Escape'); pg.click('.out-p [data-act=ivInc]'); markera(pg); akt(pg, 'repOpen', id=ev(pg, SISTA)['id']); akt(pg, 'custLink', c='kund1'); pg.keyboard.press('Escape'); akt(pg, 'custPick', p='projF'); pg.fill('#cpCust', X); pg.click('#cpForm button[type=submit]'); pg.wait_for_timeout(300); akt(pg, 'openProject', p='projF'); akt(pg, 'custPick', p='projF'); pg.wait_for_timeout(200)
        b2 = ev(pg, "() => { const b = JSON.parse(JSON.stringify(S)); b.register.reports.at(-1).opt.hrs = b.register.reports.at(-1).opt.lv = b.register.reports.at(-1).head.P.projF.pt = '\"><img src=x onerror=\"window.PWN=1\">'; const m = migrate(b), r = m.register.reports.at(-1); return [r.opt.hrs, r.opt.lv, r.head.P.projF.pt]; }"); ok(b2 == ['', 0, ''], 'de nya fälten rensas'); ok(not pg.evaluate("() => window.PWN") and not pg.fel, f'skriptkod körs inte ({pg.fel[:2]})'); pg.context.close(); br.close()
    S.stop()

def gamla():
    S = Server(); fine = 0
    HEL = "(ids) => ids.map(id => { const r = REPS().find(x => x.id === id), d = repData(r); return [r.kind === 'diary' ? diaryPreview(d) : invPreview(d, r.sel), r.kind === 'invoice' ? invoiceCsv(d) : '', Array.from(r.kind === 'diary' ? diaryPdf(d, true) : invoicePdf(d, r.sel)).join()]; })"
    ALLT = "() => { const v = invSel(), ut = []; for (const s0 of ['p:proj1', 'p:proj2', 'p:proj3', 'c:kund2', 'all']) for (const [f, t] of [['2026-08-01', '2026-09-30'], ['2026-08-01', '2026-10-31']]) for (const m of [true, false]) for (const s of ['open', 'both', 'hd']) { Object.assign(v, { rows: m, money: m, prev: m, lay: m && f === t ? 'week' : 'rows', fixT: true }); const d = invoiceData(s0, f, t, m, m, s); if (s0 !== 'all') ut.push(invPreview(d, s0), invoiceCsv(d), Array.from(invoicePdf(d, s0)).join()); } for (const p of ['proj1', 'proj2', 'proj3']) { const q = diaryData(p, '2026-09-01', '2026-10-31', 'ex'); ut.push(diaryPreview(q), Array.from(diaryPdf(q, true)).join()); } return ut; }"
    ver = lambda x: re.sub(r'<td class="[^"]*"></td>', '<td></td>', re.sub(r'(?<=84,105,100,102,117,108,108,32,48,46,50,)\d+,46,\d+', '', x)).replace(' class=""', '') if isinstance(x, str) else [ver(y) for y in x]  # versionen i PDF:ens metadata, klasser på tomma celler
    def skillnad(a, b):
        for i, (x, y) in enumerate(zip(ver(a), ver(b))):
            if isinstance(x, list):
                if x != y: return f'{i}: ' + skillnad(x, y)
            elif x != y: k = next((j for j, (m, n) in enumerate(zip(x, y)) if m != n), min(len(x), len(y))); return f'{i}: {x[max(0, k - 80):k + 80]!r} / {y[max(0, k - 80):k + 80]!r}'
        return ''
    with sync_playwright() as p:
        br = p.chromium.launch()
        def gammal(kod, bok):
            c = br.new_context(service_workers='block', viewport={'width': 1280, 'height': 900}); c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))}); localStorage.setItem('lagd', '1'); }}")
            pg = c.new_page(); pg.fel = []; pg.on('pageerror', lambda e: pg.fel.append(str(e))); pg.clock.install(time=T0); pg.route(lambda u: u.split('?')[0] == S.url, lambda r: r.fulfill(body=kod, content_type='text/html; charset=utf-8')); pg.goto(S.url + '?test'); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(400); return pg
        for sha, v in (('4c66100', '0.24.0'), ('1083d4c', '0.25.0')):
            g = subprocess.run(['git', 'show', sha + ':index.html'], cwd=ROT, capture_output=True)
            if g.returncode: print(f'--   hoppar över {v} (historiken finns inte i den här klonen)'); continue
            kod = g.stdout.decode()
            # rapporter av alla slag: delbetalning, hela resten, utan kund, utan belopp, dagbok, faktura
            bok = copy.deepcopy(B15); linden(bok)['customerId'] = None; pg = gammal(kod, bok); ok(f"'{v}'" in kod.split('const APP_VERSION = ')[1][:12], f'kör {v}'); a = ev(pg, ALLT)
            underlag(pg, rows=True, prev=True); markera(pg)
            for i, sid in enumerate(('s2', 's3')): akt(pg, 'planReady', p='projF', id=sid); underlag(pg, '2026-12-01', '2026-12-10', money=i == 0); markera(pg)
            akt(pg, 'handle', p='proj1', ym='2026-10'); pg.click('#dlg .btn.primary') if pg.is_visible('#dlg') else None; pg.wait_for_timeout(300)
            ids = ev(pg, "() => REPS().map(r => r.id)"); fore = ev(pg, HEL, ids); b = ev(pg, "() => JSON.parse(JSON.stringify(S))"); pg.context.close()
            pg = sida(br, S, b); nu = ev(pg, HEL, ids); ok(len(ids) >= 5 and any('Kvar av fastpriset' in x[0] for x in fore), f'{len(ids)} rapporter från {v}'); ok(ver(nu) == ver(fore), f'rapporterna från {v} ser likadana ut på skärmen, i CSV och PDF {skillnad(fore, nu)}'); pg.context.close()
            pg = sida(br, S, bok); b = ev(pg, ALLT); ok(ver(b) == ver(a), f'{len(a)} underlag och dagböcker med kund och tid är oförändrade sedan {v} {skillnad(a, b)}')
            if v == '0.25.0':  # och tillbaka: en enhet som inte laddats om
                underlag(pg, hrs='share', per={'p:projF': 'etapp 1'}); markera(pg); b = ev(pg, "() => JSON.parse(JSON.stringify(S))"); i = ev(pg, SISTA); pg.context.close(); pg = gammal(kod, b); ok(ev(pg, "() => S.version") == 15 and ev(pg, "(id) => { const r = REPS().find(x => x.id === id); return [r.opt.hrs, r.opt.lv, r.head.P.projF.pt, planPaid('projF'), repSig(r) === r.chk]; }", i['id']) == ['share', 2, 'del', i['parts'][0]['amount'] if 'planId' in i['parts'][0] else 60000, True], '0.25.0 öppnar boken, behåller de nya valen och räknar likadant'); ok('etapp 1' in ev(pg, RITA, i['id'])[0] and not pg.fel, 'och kan visa rapporten')
            pg.context.close()
        br.close()
    S.stop()

vill = sys.argv[1:] or ['lokalt', 'gamla']
for n, f in (('lokalt', lokalt), ('gamla', gamla)):
    if n in vill: f()
print('\nAllt gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(map(str, fel))); sys.exit(1 if fel else 0)
