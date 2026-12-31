#!/usr/bin/env python3
"""
Tidfull 0.24.0 – betalplan, delfakturering och ÄTA-lista (filformat 15).

Beloppen jämförs med en egen uträkning här (skeden), inte med appens egna funktioner.
Lokalt (klockan 2026-12-10, Kv. Linden med fast pris 200 000 kr):
  – procent, kronor och resten, också när det inte går jämnt ut (33/33/34 % av 100 001 kr); dialogens spärrar
  – klart skede: öppet på projektsidan, i underlaget på skärmen, i PDF och CSV; timmarna inom fastpriset dolda tills de slås på
  – delbetalning utan plan och utan öppen tid; kvar av fastpriset; tidigare hanterat; projektdagboken
  – ändrat fastpris, namn och plan efter första fakturan: det fakturerade står kvar och rapporten ändras inte; häv och Ångra
  – faktura och kreditfaktura; skriptkod i planen; enkelt läge, 390 px; ÄTA-listan
Gamla: rapporter gjorda i 0.23.0 (ur git) ser likadana ut i den här versionen, och böcker utan plan får samma belopp
Slump: slumpade följder av klart, hantera, häva, ångra och nytt fastpris – inget skede två gånger, summan alltid fastpriset
Synk (servern startas här): planen ändras på två enheter utan nät

Kör:  python3 test/betalplan_test.py [lokalt] [gamla] [slump] [synk]     (kräver php, poppler-utils och git-historiken)
"""
import pathlib, sys
ROT = pathlib.Path(__file__).resolve().parent.parent
exec(compile((ROT / 'test' / 'fastpris_test.py').read_text(encoding='utf-8').split('\ndef lokalt():')[0], 'fastpris_test.py', 'exec'))
B15 = json.loads((ROT / 'test' / 'bocker' / 'format-15.json').read_text(encoding='utf-8'))
def linden(bok): return next(x for x in bok['register']['projects'] if x['id'] == 'projF')
def med(plan, pris=200000):
    b = copy.deepcopy(B15); P = linden(b); P['budgetKr'] = pris; P['fix'] = {'plan': plan} if plan else {}; return b
RAD = "() => planRows(proj('projF')).map(x => [x.name, x.amount, !!x.b])"

def skeden(pris, plan, fakt={}):
    """Egen uträkning: [(namn, andel i procent | kr-belopp som str | None)], fakt = {namn: belopp}"""
    ut = {n: fakt[n] if n in fakt else 0 if a is None else float(a) if isinstance(a, str) else int(pris * a / 100 + .5) for n, a in plan}
    fria = [n for n, _ in plan if n not in fakt]; tar = next((n for n, a in plan if a is None and n not in fakt), fria[-1] if fria else None)
    if tar: ut[tar] = pris - sum(v for n, v in ut.items() if n != tar)
    return [ut[n] for n, _ in plan]
def bp(pg, rader):
    """Fyller betalplansdialogen: [(namn, andel, enhet)]"""
    while pg.locator('#bpList .bp-row:not(.inv)').count() < len(rader): pg.click('[data-act=bpAdd]')
    for i, (n, a, u) in enumerate(rader):
        q = pg.locator('#bpList .bp-row:not(.inv)').nth(i); q.locator('.bp-v').fill(''); q.locator('.bp-u').select_option(u); q.locator('.bp-n').fill(n); q.locator('.bp-v').fill(a)
def spara(pg): pg.click('#planForm button[type=submit]'); pg.wait_for_timeout(200)
def underlag(pg, fran='2026-10-01', till='2026-12-10', **k): urval(pg, **{'from': fran, 'to': till, 'fixT': False, **k}); return ev(pg, UND)

def lokalt():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = sida(br, S, med(None)); P0 = [('Skiss', 30), ('Bygglov', 40), ('Bygghandling', 30)]
        # ── dialogen
        akt(pg, 'openProject', p='projF'); pg.click('.dsec [data-act=planEdit]'); ok(pg.locator('#bpList .bp-row').count() == 3, 'dialogen börjar med tre tomma skeden')
        bp(pg, [('Skiss', '30', 'pct'), ('Bygglov', '40', 'pct'), ('Bygghandling', '20', 'pct')]); ok('20 000 kr fattas' in nb(pg.inner_text('#bpSum')), 'dialogen säger vad som fattas'); spara(pg); ok(pg.is_visible('#planForm') and 'fattas' in pg.inner_text('#bpErr'), 'och sparar inte en plan som inte går ihop')
        bp(pg, [('Skiss', '30', 'pct'), ('Bygglov', '80000', 'kr'), ('Bygghandling', '', 'pct')]); ok([nb(x) for x in pg.locator('#bpList .bp-a').all_inner_texts()] == ['60 000 kr', '40 %', '60 000 kr'], 'procent ger kronor, kronor ger procent, tomt tar resten')
        pg.locator('#bpList .bp-u').nth(1).select_option('pct'); ok(pg.locator('#bpList .bp-v').nth(1).input_value() == '40', 'byte av enhet räknar om värdet'); pg.locator('#dlg').screenshot(path=str(BILD / 'plan_dialog.png'))
        bp(pg, [('Skiss', '', 'pct'), ('Bygglov', '40', 'pct'), ('Bygghandling', '', 'pct')]); spara(pg); ok('Bara ett skede' in pg.inner_text('#bpErr'), 'bara ett skede kan ta resten')
        bp(pg, [('Skiss', '60', 'pct'), ('Bygglov', '50', 'pct'), ('Bygghandling', '', 'pct')]); spara(pg); ok('inget blir kvar' in pg.inner_text('#bpErr'), 'och resten måste vara något')
        bp(pg, [('Skiss', '30', 'pct'), ('Bygglov', '40', 'pct'), ('Bygghandling', '30', 'pct')]); spara(pg); ok([x[1] for x in ev(pg, RAD)] == skeden(200000, P0) == [60000, 80000, 60000], '30/40/30 % av 200 000 kr'); angra(pg); ok(ev(pg, "() => proj('projF').fix") == {}, 'Ångra tar bort planen'); akt(pg, 'planEdit', p='projF'); bp(pg, [('Skiss', '30', 'pct'), ('Bygglov', '40', 'pct'), ('Bygghandling', '30', 'pct')]); spara(pg)
        # ── ojämna belopp
        for pris, plan in [(100001, [33, 33, 34]), (100001, [33.3, 33.3, 33.4]), (99999, ['12345.5', 50, None]), (77777, [None, 25, '10000']), (100, [33, 33, 34]), (123456.78, [12.5, 12.5, 25, 50])]:
            namn = [(f's{i}', a) for i, a in enumerate(plan)]; r = ev(pg, "([pris, l]) => planCalc(pris, l).a", [pris, [{} if a is None else {'kr': float(a)} if isinstance(a, str) else {'pct': a} for a in plan]]); ok([round(x, 2) for x in r] == [round(x, 2) for x in skeden(pris, namn)] and abs(sum(r) - pris) < .005, f'{plan} av {pris} kr: {r}')
        # ── klart
        fore = ev(pg, "() => pMoney('projF').oa"); u = underlag(pg); ok(fore == 26200 and u['pa'] == 3000, 'inget skede är klart: bara ÄTA är öppet'); t = nb(pg.inner_text('.paper'))
        ok('Inget skede att fakturera' in t and '26,0 h inom fastpriset visas inte' in nb(pg.inner_text('#mainBody')) and 'Bygglov' not in t and 'Bygglov' not in u['csv'], 'timmarna inom fastpriset är dolda för kunden')
        pg.click('#repInBtn'); pg.check('#ivFixT'); pg.wait_for_timeout(150); t = nb(pg.inner_text('.paper')); ok('Inom fast pris 200 000 kr' in t and 'Bygglov' in t, 'och kan slås på under Innehåll'); pg.uncheck('#ivFixT'); pg.keyboard.press('Escape')
        akt(pg, 'openProject', p='projF'); pg.click('.bp-t tr:has-text("Skiss") [data-act=planReady]'); pg.wait_for_timeout(200); ok(ev(pg, "() => pMoney('projF').oa") == fore + 60000 and 'att fakturera' in pg.inner_text('.bp-t'), 'Skiss är klart: 60 000 kr till är öppet'); pg.locator('.bp-t').screenshot(path=str(BILD / 'plan_projekt.png'))
        ok(ev(pg, "() => openSplit('projF').all.a") == fore + 60000, 'rapportförslagen räknar likadant'); ok(underlag(pg, till='2026-12-09')['pa'] == 3000, 'ett skede som blev klart efter perioden är inte med')
        u = underlag(pg, prev=True); net = 13200 + 10000 + 3000 + 1500 + 60000; ok(u['net'] == net and csvsumma(u['csv']) == net, f'underlaget och CSV:en: {net} kr'); sk, pd = re.sub(r'\s+', ' ', nb(pg.inner_text('.paper'))), re.sub(r'\s+', ' ', pdf(u['pdf']))
        for s in ('Fast pris 200 000 kr', 'Skiss, 30 %', 'delbetalning', 'Kvar av fastpriset efter detta', '140 000 kr', 'Fast pris, delbetalning', '87 700 kr'): ok(s in sk and s in pd, f'på skärmen och i PDF:en: {s!r}')
        pg.locator('.paper').screenshot(path=str(BILD / 'plan_underlag.png')); d = markera(pg); ok('Skiss, 30 %, 60 000 kr' in d, 'dialogen säger vad som räknas som fakturerat'); ok('av fastpriset: Skiss, 30 %' in nb(pg.inner_text('#toast')), 'och beskedet'); R1 = ev(pg, SISTA)
        ok([x for x in R1['parts'] if 'planId' in x][0]['amount'] == 60000 and R1['sum']['total'] == net * 1.25 and R1['opt']['fixT'] is False, 'rapporten har skedet med beloppet'); ok(ev(pg, "() => [pMoney('projF').oa, planPaid('projF'), !!handled('projF', '2026-10-19', 'f2')]") == [0, 60000, True], 'inget öppet, 60 000 kr fakturerat, tiden låst')
        bild = ev(pg, RITA, R1['id']); ok('Kvar av fastpriset efter detta' in bild[0] and 'Inom fast pris' not in bild[0] and 'Bygglov' not in bild[0], 'historiken visar samma sak, utan de dolda timmarna'); u = underlag(pg); ok(u['net'] == 0, 'skedet kommer inte med en gång till')
        # ── ändrat fastpris: bara det ofakturerade räknas om
        pg.fill('#quickIn', 'budget linden 220k'); pg.press('#quickIn', 'Enter'); pg.wait_for_timeout(250); r = ev(pg, RAD); ok([x[1] for x in r] == skeden(220000, P0, {'Skiss': 60000}) == [60000, 88000, 72000], f'220 000 kr: {r}')
        akt(pg, 'planEdit', p='projF'); ok(pg.locator('.bp-row.inv').count() == 1 and pg.locator('.bp-row.inv .bp-n').is_disabled() and pg.locator('#bpList .bp-v').nth(2).input_value() == '', 'det fakturerade skedet är låst i dialogen, det sista tar resten')
        pg.locator('#bpList .bp-row:not(.inv) [data-act=bpDel]').first.click(); spara(pg); ok([x[:2] for x in ev(pg, RAD)] == [['Skiss', 60000], ['Bygghandling', 160000]], 'ett borttaget skede läggs på resten'); angra(pg)
        ev(pg, "() => { const P = proj('projF'); P.fix = { plan: P.fix.plan.slice(1).map(s => ({ ...s, name: 'Nytt namn ' + s.id })) }; save(); render(); return 1; }"); r = ev(pg, RAD); ok(r[0] == ['Skiss', 60000, True] and sum(x[1] for x in r) == 220000, 'försvinner ett fakturerat skede ur planen står det ändå kvar som fakturerat'); ok(ev(pg, RITA, R1['id']) == bild, 'rapporten är oförändrad efter nytt fastpris och ny plan')
        # ── sänkt under det som är fakturerat
        ev(pg, "() => { proj('projF').budgetKr = 50000; save(); render(); return 1; }"); ok('större än fastpriset' in ev(pg, "() => planWarn(proj('projF'))"), 'varning när skedena är större än fastpriset'); ok(ev(pg, RITA, R1['id']) == bild, 'rapporten står sig'); ev(pg, "() => { proj('projF').budgetKr = 200000; save(); render(); return 1; }")
        # ── delbetalning utan öppen tid
        akt(pg, 'planReady', p='projF', id=ev(pg, "() => proj('projF').fix.plan[0].id")); u = underlag(pg, '2026-12-01', '2026-12-10', prev=True); ok(u['h'] == 0 and u['net'] == 80000, 'en delbetalning utan tid i perioden'); t = nb(pg.inner_text('.paper')); ok(re.search(r'Kv\. Linden\s+87 700 kr\s+80 000 kr\s+167 700 kr', t) is not None, 'tidigare hanterat räknar fakturerade delar, inte timmar'); ok('\nTid\t' not in t, 'ingen rad för tid')
        markera(pg); R2 = ev(pg, SISTA); ok(ev(pg, "() => planPaid('projF')") == 140000, '140 000 kr fakturerat'); urval(pg, **{'from': '2026-12-01', 'to': '2026-12-10', 'show': 'hd'}); ok('80 000 kr' in nb(pg.inner_text('.paper')), 'den syns bland det hanterade')
        # ── häv var för sig
        akt(pg, 'repHav', id=R2['id']); ok(ev(pg, "() => [planPaid('projF'), planOpen(proj('projF')).map(x => x.amount)]") == [60000, [80000]], 'häv: skedet är öppet igen'); angra(pg); ok(ev(pg, "() => planPaid('projF')") == 140000, 'Ångra'); akt(pg, 'repHav', id=R1['id']); ok(ev(pg, "() => planPaid('projF')") == 80000, 'häv den första: bara dess del öppnas'); ok(ev(pg, RITA, R1['id']) == bild, 'och rapporten ser ut som förut'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── direkt i underlaget, utan plan
        pg = sida(br, S, med(None)); underlag(pg, '2026-11-01', '2026-11-30'); pg.click('.fx-a [data-act=planPart]'); pg.click('#partForm button[type=submit]'); ok('Skriv' in pg.inner_text('#ptErr') or 'Välj' in pg.inner_text('#ptErr'), 'en andel krävs'); pg.fill('#ptVal', '110'); pg.click('#partForm button[type=submit]'); ok('mer än' in pg.inner_text('#ptErr'), 'inte mer än det som är kvar')
        pg.fill('#ptVal', '25'); ok('50 000 kr' in nb(pg.inner_text('#ptHint')), 'beloppet visas'); pg.click('#partForm button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, RAD) == [['Delbetalning 1', 50000, False], ['Resten', 150000, False]] and ev(pg, "() => proj('projF').fix.plan[0].ready") == '2026-11-30', 'delen och Resten; klar på periodens sista dag'); ok(ev(pg, UND)['pa'] == 53000, 'den ligger i underlaget'); markera(pg)
        underlag(pg); pg.click('.fx-a [data-act=planPart]'); pg.select_option('#ptUnit', 'kr'); pg.fill('#ptVal', '30000'); pg.fill('#ptName', 'Bygglov inlämnat'); pg.click('#partForm button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, RAD) == [['Delbetalning 1', 50000, True], ['Bygglov inlämnat', 30000, False], ['Resten', 120000, False]], 'nästa del i kronor'); markera(pg)
        underlag(pg); pg.click('.fx-a [data-act=planPart]'); pg.select_option('#ptUnit', 'kr'); pg.fill('#ptVal', '120000'); pg.click('#partForm button[type=submit]'); pg.wait_for_timeout(250); markera(pg); ok(ev(pg, "() => [planPaid('projF'), proj('projF').fix.plan.length]") == [200000, 3] and pg.locator('.fx-a [data-act=planPart]').count() == 0, 'hela resten: allt är fakturerat'); t = nb(ev(pg, RITA, ev(pg, SISTA)['id'])[0]); ok('Kvar av fastpriset' not in t and 'Fast pris, slutbetalning' in t and 'elbetalning' not in t, 'den sista delen heter slutbetalning, och kvar 0 kr skrivs inte ut')
        akt(pg, 'projEdit', p='projF'); pg.select_option('#pjPay', 'run'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(300); ok('betalplanen borttagen' in pg.inner_text('#toast'), 'byte av prisform säger att planen försvinner'); angra(pg); ok(ev(pg, "() => proj('projF').fix.plan.length") == 3, 'Ångra lägger tillbaka den'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── projektdagboken
        pg = sida(br, S, B15); ev(pg, "() => { Object.assign(rep(), { tab: 'diary', pid: 'projF', ym: '2026-11', custom: false, amount: 'ex' }); st.page = 'rapporter'; render(); }"); t = nb(pg.inner_text('.paper')); ok('Fast pris, delbetalning' in t and 'Skiss, 30 %' in t and ev(pg, "() => Array.from(diaryPdf(diaryData('projF', '2026-11-01', '2026-11-30', 'inc'), true)).length") > 1000, 'dagboken har skedet'); akt(pg, 'forceHandle', p='projF', ym='2026-11'); ok(ev(pg, "() => planPaid('projF')") == 60000 and ev(pg, SISTA)['sum']['pa'] == 63000, 'hanterad med dagboken')
        akt(pg, 'planReady', p='projF', id='s1'); ok(ev(pg, "() => proj('projF').fix.plan[0].ready") == '2026-11-28', 'ett fakturerat skede går inte att öppna från planen'); pg.context.close()

        # ── fakturan
        pg = sida(br, S, B15); underlag(pg); pg.click('[data-act=invNew]'); pg.wait_for_timeout(300); X = ev(pg, "() => JSON.parse(JSON.stringify(R().invoices.at(-1)))"); ok(any(nb(l['text']).endswith('Fast pris, delbetalning: Skiss, 30 %') and l['amount'] == 60000 for l in X['lines']) and sum(l['amount'] for l in X['lines']) == 87700, 'utkastet har skedet som en rad')
        pg.fill('#ieName', 'Kund AB'); pg.click('#dlg [data-act=ieIssue]'); pg.wait_for_timeout(300); ok('har ändrats' not in pg.inner_text('#dlg'), 'ingen falsk varning'); pg.click('#dlg [data-act=ieIssueGo]'); pg.wait_for_timeout(1200); ok(ev(pg, "() => [planPaid('projF'), pMoney('projF').oa]") == [60000, 0], 'utfärdad: skedet är fakturerat')
        akt(pg, 'invCredit', i=X['id']); ok('Skiss, 30 %' in nb(pg.inner_text('#dlg')), 'krediteringen nämner skedet'); pg.click('#dlg [data-act=invCreditGo]'); pg.wait_for_timeout(1200); ok(ev(pg, "() => [planPaid('projF'), pMoney('projF').oa]") == [0, 86200], 'krediterad: öppet igen')
        akt(pg, 'planReady', p='projF', id='s1'); ev(pg, "() => { const P = proj('projF'); P.tasks = P.tasks.filter(t => !t.ata); save(); derive(); render(); return 1; }"); underlag(pg, till='2026-10-31'); n = ev(pg, "() => R().invoices.length"); pg.click('[data-act=invNew]'); pg.wait_for_timeout(200); ok(ev(pg, "() => R().invoices.length") == n and pg.is_visible('#partForm'), 'inget att fakturera: appen frågar vad av fastpriset, inget tomt utkast'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── ÄTA-listan
        pg = sida(br, S, B15); t = re.sub(r'[ \n]+', ' ', pdf(ev(pg, "() => Array.from(ataPdf(proj('projF')))")))
        for s in ('ÄTA-lista', 'Ny planlösning plan 2', 'Löpande, 12,0 h à 1 100 kr', '13 200 kr', 'Avböjd', 'Ej godkänd', '-5 000 kr', '226 200 kr', '7 900 kr'): ok(s in t, f'ÄTA-listan: {s!r}')
        with pg.expect_download() as dl: akt(pg, 'ataPdf', p='projF')
        ok(dl.value.suggested_filename.startswith('ÄTA-lista 2026-14 Kv. Linden'), f'laddas ner ({dl.value.suggested_filename})'); pg.context.close()

        # ── enkelt läge på telefon, mörkt
        bok = copy.deepcopy(B15); bok['register']['book']['mode'] = 'simple'; pg = sida(br, S, bok, 390, 844); pg.evaluate("() => document.documentElement.dataset.theme = 'dark'"); bredd = "() => document.documentElement.scrollWidth <= 390 && [...document.querySelectorAll('#dlg:not([hidden]) *')].every(x => x.getBoundingClientRect().right <= 391)"
        akt(pg, 'openProject', p='projF'); pg.locator('.bp-t').scroll_into_view_if_needed(); pg.screenshot(path=str(BILD / 'plan_390.png')); ok(pg.evaluate(bredd), '390 px: projektsidan'); akt(pg, 'planEdit', p='projF'); pg.screenshot(path=str(BILD / 'plan_390_dialog.png')); ok(pg.evaluate(bredd), '390 px: dialogen'); pg.keyboard.press('Escape'); u = underlag(pg); ok(u['net'] == 87700 and pg.evaluate(bredd), 'enkelt läge: samma summa'); pg.screenshot(path=str(BILD / 'plan_390_underlag.png')); markera(pg); ok(ev(pg, "() => planPaid('projF')") == 60000, 'hanterat'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── skriptkod och trasig plan i en bokfil
        X = '"><img src=x onerror="window.PWN=1">'; pg = sida(br, S, med([{'id': X, 'name': X, 'pct': X, 'ready': X}, {'id': 's2', 'name': X, 'kr': 5000, 'ready': '2026-11-01'}, 'skräp', None, {'name': 'utan id'}])); ok(ev(pg, "() => proj('projF').fix.plan.length") == 2, 'trasiga skeden sorteras bort'); akt(pg, 'openProject', p='projF'); akt(pg, 'planEdit', p='projF'); pg.keyboard.press('Escape'); akt(pg, 'planPart', p='projF'); pg.keyboard.press('Escape'); underlag(pg); markera(pg); urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10', 'show': 'both'}); akt(pg, 'repOpen', id=ev(pg, SISTA)['id']); pg.wait_for_timeout(300); ok(not pg.evaluate("() => window.PWN") and not pg.fel, f'skriptkod i planen körs inte ({pg.fel[:2]})'); pg.context.close(); br.close()
    S.stop()

def gamla():
    g = subprocess.run(['git', 'show', '17649c2:index.html'], cwd=ROT, capture_output=True)
    if g.returncode: print('--   hoppar över 0.23.0 (historiken finns inte i den här klonen)'); return
    S = Server()
    ALLT = "() => { const v = invSel(), ut = []; for (const P of R().projects.filter(p => p.kind !== 'absence')) for (const [f, t] of [['2026-08-01', '2026-10-31'], ['2026-11-01', '2026-12-10']]) for (const m of [true, false]) { Object.assign(v, { rows: m, money: m, prev: m, lay: m ? 'week' : 'rows', fixT: true, old: m }); if (!P.internal && !(P.fix)) for (const s of ['open', 'both', 'hd']) { const d = invoiceData('p:' + P.id, f, t, m, m, s); ut.push(invPreview(d, 'p:' + P.id), invoiceCsv(d), Array.from(invoicePdf(d, 'p:' + P.id)).join()); } const q = diaryData(P.id, f, t, m ? 'inc' : 'ex'); ut.push(diaryPreview(q), Array.from(diaryPdf(q, true)).join()); } return ut; }"
    ver = lambda l: [re.sub(r'<td class="[^"]*"></td>', '<td></td>', re.sub(r'(?<=84,105,100,102,117,108,108,32,48,46,50,)\d+,46,\d+', '', x)).replace(' class=""', '') for x in l]  # versionen i PDF:ens metadata, klasser på tomma celler
    with sync_playwright() as p:
        br = p.chromium.launch(); c = br.new_context(service_workers='block', viewport={'width': 1280, 'height': 900}); c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(BOK))}); localStorage.setItem('lagd', '1'); }}")
        pg = c.new_page(); pg.fel = []; pg.on('pageerror', lambda e: pg.fel.append(str(e))); pg.clock.install(time=T0); pg.route(lambda u: u.split('?')[0] == S.url, lambda r: r.fulfill(body=g.stdout.decode(), content_type='text/html; charset=utf-8')); pg.goto(S.url + '?test'); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(400)
        a = ev(pg, ALLT); ok(ev(pg, '() => S.version') == 14, 'boken i 0.23.0')
        for f, t in (('2026-10-01', '2026-10-31'), ('2026-11-01', '2026-11-30')): urval(pg, **{'from': f, 'to': t, 'rows': f[5:7] == '10'}); ev(pg, "() => { st.rep.inv.xr = { 'p:projF': [{ id: 'e1', text: 'Delbetalning skiss', hours: 0, rate: 0, amount: 60000, markup: 0 }] }; render(); return 1; }"); markera(pg)
        akt(pg, 'forceHandle', p='projF', ym='2026-12'); ids = ev(pg, "() => REPS().filter(r => r.sel === 'p:projF').map(r => r.id)"); fore = {i: ev(pg, RITA, i) for i in ids}; bok = ev(pg, "() => JSON.parse(JSON.stringify(S))"); c.close()
        pg = sida(br, S, bok); ok(len(ids) >= 2 and ev(pg, '() => S.version') == 15, f'{len(ids)} rapporter följde med'); ok({i: ver(ev(pg, RITA, i)) for i in ids} == {i: ver(x) for i, x in fore.items()}, 'rapporterna från 0.23.0 ser likadana ut'); ok(ev(pg, "() => planPaid('projF')") == 0, 'egna rader räknas inte som betalplan'); pg.context.close()
        pg = sida(br, S, BOK); b = ev(pg, ALLT); ok(ver(a) == ver(b), f'{len(a)} underlag, dagböcker, PDF och CSV är oförändrade för projekt utan plan'); pg.context.close(); br.close()
    S.stop()

def slump(antal=10, steg=24):
    S = Server()
    KOLL = "() => { const P = proj('projF'), l = planRows(P), ids = REPS().flatMap(r => (r.undone ? r.undone.parts || [] : r.parts || [])).map(p => p.planId || p.taskId), paid = REPS().flatMap(r => (r.undone ? r.undone.parts || [] : r.parts || [])).filter(p => p.planId).reduce((s, p) => s + p.amount, 0), fel = []; if (new Set(ids).size !== ids.length) fel.push('två gånger'); if (l.some(x => !x.b) && Math.abs(l.reduce((s, x) => s + x.amount, 0) - P.budgetKr) > .01) fel.push('summan'); if (Math.abs(paid - planPaid('projF')) > .01) fel.push('fakturerat'); const oa = pMoney('projF').oa, sp = openSplit('projF').all.a; if (Math.abs(oa - sp) > .01) fel.push(['öppet', oa, sp]); if (canon(migrate(JSON.parse(JSON.stringify(S))).register) !== canon(S.register)) fel.push('migrering'); if (canon(bookJoin(bookSplit(S), me())) !== canon(S)) fel.push('delar'); return fel; }"
    with sync_playwright() as p:
        br = p.chromium.launch(); bad = []; n = 0
        for frö in range(antal):
            rnd = random.Random(frö); pg = sida(br, S, B15); hist = []; bilder = {}
            for _ in range(steg):
                k = rnd.choice(['klart', 'klart', 'hant', 'hant', 'häv', 'ångra', 'pris', 'dagbok']); x = None
                if k == 'klart': x = rnd.choice(['s1', 's2', 's3']); akt(pg, 'planReady', p='projF', id=x)
                elif k == 'hant':
                    x = rnd.choice(['2026-10-31', '2026-11-30', '2026-12-10']); underlag(pg, '2026-10-01', x)
                    if pg.locator('[data-act=invHandle]').count(): markera(pg); r = ev(pg, SISTA); bilder[r['id']] = ev(pg, RITA, r['id'])
                elif k == 'häv':
                    l = ev(pg, "() => REPS().filter(repParts_ => repParts(repParts_).length).map(r => r.id)")
                    if l: x = rnd.choice(l); akt(pg, 'repHav', id=x)
                elif k == 'ångra':
                    if pg.locator('#toast [data-act=toastAct]').is_visible(): angra(pg)
                elif k == 'pris': x = rnd.choice([200000, 199999, 250000, 180001]); ev(pg, f"() => {{ proj('projF').budgetKr = {x}; save(); render(); return 1; }}")
                else: x = rnd.choice(['2026-10', '2026-11', '2026-12']); akt(pg, 'forceHandle', p='projF', ym=x)
                hist.append([k, x]); n += 1; f = ev(pg, KOLL); kvar = ev(pg, "() => REPS().map(r => r.id)")
                f += [['rapporten ändrades', i] for i, b in bilder.items() if i in kvar and ev(pg, RITA, i) != b]
                if f or pg.fel: bad.append([frö, hist, f, pg.fel[:1]]); break
            pg.context.close()
        ok(not bad, f'{n} slumpade steg: varje skede högst en gång, summan alltid fastpriset, rapporterna oförändrade {json.dumps(bad[:1], ensure_ascii=False)[:1500] if bad else ""}'); br.close()
    S.stop()

def synk():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); A = enhet(br, S, B15); registrera(A, S.kod(), 'plan@example.se'); B = enhet(br, S); logga_in(B, 'plan@example.se'); nat(A, False); nat(B, False)
        ev(A, "() => { const P = proj('projF'); planSet(P, P.fix.plan.map(s => s.id === 's2' ? { ...s, ready: '2026-12-01' } : s), 'x'); return 1; }")
        ev(B, "() => { const P = proj('projF'); planSet(P, [P.fix.plan[0], { id: 'sB', name: 'Från B', kr: 10000 }, ...P.fix.plan.slice(1)], 'x'); return 1; }"); akt(B, 'forceHandle', p='projF', ym='2026-11')
        nat(A, True); synka(A); nat(B, True); synka(B); B.wait_for_timeout(1200); synka(A); A.wait_for_timeout(800); L = "() => planRows(proj('projF')).map(x => [x.id, x.amount, !!x.b, x.ready || ''])"; a, b = ev(A, L), ev(B, L)
        ok(a == b and {x[0] for x in a} == {'s1', 's2', 's3', 'sB'}, f'samma plan på båda enheterna ({a})'); ok({x[0]: x[1] for x in a} == {'s1': 60000, 's2': 80000, 'sB': 10000, 's3': 50000}, 'skedet från B behåller sitt belopp, samma skede som förut tar resten'); ok(abs(sum(x[1] for x in a) - 200000) < .01 and next(x for x in a if x[0] == 's1')[2] and next(x for x in a if x[0] == 's2')[3] == '2026-12-01', 'klart på den ena och fakturerat på den andra kom med, summan är fastpriset'); br.close()
    S.stop()

vill = sys.argv[1:] or ['lokalt', 'gamla', 'slump', 'synk']
for n, f in (('lokalt', lokalt), ('gamla', gamla), ('slump', slump), ('synk', synk)):
    if n in vill: f()
print('\nAllt gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(map(str, fel))); sys.exit(1 if fel else 0)
