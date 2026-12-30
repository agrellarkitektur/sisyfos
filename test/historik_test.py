#!/usr/bin/env python3
"""
Tidfull 0.22.0 – rapporthistoriken, hanterad tid och den enklare panelen (filformat 13).

Lokalt (riktig webbläsare, klockan 2026-11-23):
  – en bok i format 12 får en tom historik; tid som hanterats förut står som "ingen sparad rapport" och kan återskapas
  – markera ett underlag: samma PDF och CSV ur historiken som före markeringen, egna rader följer med och töms, Ångra
  – byter kund, projekt, uppgift eller företag namn ändras inte den sparade rapporten; loggan sparas en gång
  – häv: rapporten märks hävd och visas som den var fast tiden ändrats; delvis hävd; varje tid hör till en rapport
  – ändrad tid utan hävning ger ett besked; Alla projekt; faktura och kreditering kopplas till rapporten
  – Tid: Öppen · Hanterad · Båda på skärmen, i PDF och CSV; bara öppen tid räknas i Att fakturera; Visa dem
  – länkarna i tidbokens panel och på projektsidan; snabbknappar per projekt; enkelt läge; 390 px
  – delarna (bara admin läser historiken), sammanslagning med en fil, skriptkod i en rapport från en bokfil
Synk (servern startas här): rapporten når den andra enheten; samma rapport hävd på båda ger ingen krockfråga

Kör:  python3 test/historik_test.py [lokalt] [synk]     (startar servrarna själv; kräver php och poppler-utils)
"""
import copy, datetime, json, pathlib, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

# Hjälparna delas med rattning2_test.py (samma sätt som i slaihop_test.py)
ROT = pathlib.Path(__file__).resolve().parent.parent
src = (ROT / 'test' / 'rattning2_test.py').read_text(encoding='utf-8').split("\ndelar = sys.argv[1:]")[0]
H = {'__file__': str(ROT / 'test' / 'rattning2_test.py'), '__name__': 'hjalp'}; exec(compile(src, 'rattning2_test.py', 'exec'), H)
Server, enhet, ev, ok, synka, registrera, logga_in, nat, fel = (H[k] for k in 'Server enhet ev ok synka registrera logga_in nat fel'.split())
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-12.json').read_text(encoding='utf-8'))
BILD = ROT / 'test' / '_bilder'; BILD.mkdir(exist_ok=True)
nb = lambda s: re.sub(r'[\xa0\u202f\u2009]', ' ', s)

def pdf(data):
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f: f.write(bytes(data)); p = f.name
    return nb(subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout)
def akt(pg, act, **d):
    a = ' '.join(f'data-{k}="{v}"' for k, v in d.items())
    pg.evaluate("(h) => { document.getElementById('tb')?.remove(); document.body.insertAdjacentHTML('beforeend', h); document.getElementById('tb').click(); }", f'<button id="tb" data-act="{act}" {a}>x</button>'); pg.wait_for_timeout(250)
def angra(pg): pg.click('#toast [data-act=toastAct]'); pg.wait_for_timeout(300)
def urval(pg, **k): ev(pg, "(k) => { st.page = 'rapporter'; rep().tab = 'invoice'; Object.assign(invSel(), { custom: true, old: true, show: 'open', rows: true, lay: 'rows', money: true, prev: false }, k); render(); }", k); pg.wait_for_timeout(150)
UND = "() => { const v = invSel(), [f, t] = invPeriod(), d = invoiceData(v.sel, f, t, v.old, v.rows, v.show); return { pdf: Array.from(invoicePdf(d, v.sel)), csv: invoiceCsv(d), h: d.hours, a: d.amount, cs: d.csA, xr: d.xrA, sk: null }; }"
HIS = "(id) => { const r = repGet(id), d = repData(r); return { pdf: Array.from(r.kind === 'diary' ? diaryPdf(d, d.showBud) : invoicePdf(d, r.sel)), csv: r.kind === 'invoice' ? invoiceCsv(d) : '', h: d.hours, a: d.amount }; }"
SISTA = "() => { const r = REPS().at(-1); return r && JSON.parse(JSON.stringify(r)); }"
def markera(pg): pg.click('[data-act=invHandle]'); pg.wait_for_timeout(200); pg.click('#dlg [data-act=invHandleDo]'); pg.wait_for_timeout(300)

def lokalt():
    S = Server(); T0 = datetime.datetime(2026, 11, 23, 10, 0)
    with sync_playwright() as p:
        br = p.chromium.launch()
        def ny(bok, bredd=1280, hojd=900):
            c = br.new_context(service_workers='block', viewport={'width': bredd, 'height': hojd}, accept_downloads=True)
            c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))}); localStorage.setItem('lagd', '1'); }}")
            g = c.new_page(); g.fel = []; g.on('pageerror', lambda e: g.fel.append(str(e))); g.clock.install(time=T0); g.goto(S.url + '?test'); g.wait_for_function('() => window.SISYFOS?.S'); g.wait_for_timeout(500); return g
        logo = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AR//Z'
        bok = copy.deepcopy(BOK); bok['register']['book']['logo'] = {'src': logo, 'w': 1, 'h': 1}
        pg = ny(bok)
        # ── format 12 → 13
        ok(ev(pg, "() => [S.version, REPS().length]") == [ev(pg, '() => FORMAT_VERSION'), 0], 'format 12 blir appens format med en tom historik')
        lo = ev(pg, "() => repAll().map(r => [r.id, r.re, r.sum.h])"); ok(len(lo) == 3 and all(x[1] for x in lo), f'hanterad tid sedan förut: tre perioder utan rapport ({lo})')
        ev(pg, "() => { st.page = 'rapporter'; rep().tab = 'history'; render(); }"); ok(pg.inner_text('#hiBody').count('ingen sparad rapport') == 3, 'de står i historiken som ingen sparad rapport')
        pg.locator('.hist-t button[data-act=repOpen]').last.click(); pg.wait_for_timeout(200)
        t = nb(pg.inner_text('#mainBody')); ok('Återskapad ur boken' in t and '25,5 h' in t, 'och går att öppna återskapade')
        ok(ev(pg, "() => REPS().length") == 0, 'att öppna sparar inget')
        # ── snabbknappar per projekt
        urval(pg, sel='p:proj1', **{'from': '2026-10-01', 'to': '2026-10-31'}, old=False)
        k = pg.locator('.rep-sug .sug[data-act=ivSuggest]'); s = [k.nth(i).get_attribute('data-s') for i in range(k.count())]
        ok(s[0] == 'all' and set(s[1:]) == {'p:proj1', 'p:proj3'}, f'fullt läge: en knapp per projekt ({s})')
        ok('Familjen Strand' in pg.locator('.sug[data-s="p:proj1"]').get_attribute('title') and pg.locator('.sug[data-s="p:proj1"] b').inner_text() == 'Villa Strand', 'projektets namn på knappen, kunden i verktygstipset')
        # ── markera ett underlag med egen rad
        ev(pg, "() => { xrList('inv').push({ id: 'x1', text: 'Underkonsult el', hours: null, rate: null, amount: 5000, markup: 10 }); render(); }")
        fore = ev(pg, UND); markera(pg); r1 = ev(pg, SISTA); efter = ev(pg, HIS, r1['id'])
        ok(r1['kind'] == 'invoice' and r1['spans'] == [{'pid': 'proj1', 'from': '2026-10-01', 'to': '2026-10-31'}], f"receptet låser perioden ({r1['spans']})")
        ok(pdf(fore['pdf']) == pdf(efter['pdf']) and 'Underkonsult el' in pdf(efter['pdf']), 'PDF:en ur historiken är densamma som före markeringen')
        ok(fore['csv'] == efter['csv'], 'CSV:en också')
        ok(abs(r1['sum']['h'] - fore['h']) < .01 and abs(r1['sum']['a'] - fore['a']) < .01 and r1['sum']['xr'] == 5500 and abs(r1['sum']['cs'] - fore['cs']) < .01, f"summorna ({r1['sum']})")
        ok(len(json.dumps(r1)) < 2500, f'receptet är litet ({len(json.dumps(r1))} tecken)')
        ok(ev(pg, "() => xrList('inv').length") == 0, 'den egna raden följde med rapporten')
        angra(pg); ok(ev(pg, "() => [REPS().length, xrList('inv').length, !!handled('proj1', '2026-10-10')]") == [0, 1, False], 'Ångra: rapporten borta, raden tillbaka, tiden öppen')
        markera(pg); r1 = ev(pg, SISTA)
        # ── tidboken och projektsidan
        ev(pg, "() => { st.page = 'tid'; st.view = 'week'; st.week = '2026-10-12'; select('proj1~upg1|2026-10-14'); render(); }"); pg.wait_for_timeout(200)
        ok('Hanterad 23 nov' in pg.inner_text('#panel .rep-cell') and '1–31 okt' in pg.inner_text('#panel .rep-cell'), f"tidbokens panel: {pg.inner_text('#panel .rep-cell')!r}")
        pg.click('#panel [data-act=repOpen]'); pg.wait_for_timeout(250); ok('Underkonsult el' in pg.inner_text('.paper') and pg.locator('[data-act=repPdf]').count() == 1, 'länken öppnar rapporten')
        with pg.expect_download() as dl: pg.click('[data-act=repPdf]')
        ok(dl.value.suggested_filename.startswith('Fakturaunderlag och dagbok 2026-07 Villa Strand 2026-10-01'), dl.value.suggested_filename)
        with pg.expect_download() as dl: pg.click('[data-act=repCsv]')
        ok(dl.value.suggested_filename.endswith('.csv'), 'CSV ur historiken')
        ev(pg, "() => { st.page = 'projekt'; st.pid = 'proj1'; render(); }"); t = pg.inner_text('.hd-list')
        ok('underlaget 1–31 okt' in t and 'ingen sparad rapport' in t, f'projektsidan visar rapporterna ({t!r})')
        # ── namnbyten ändrar inte rapporten
        fas = pdf(ev(pg, HIS, r1['id'])['pdf'])
        ev(pg, "() => { proj('proj1').name = 'Nytt namn'; proj('proj1').tasks[0].name = 'Ny uppgift'; R().customers.find(c => c.id === proj('proj1').customerId).name = 'Ny kund'; Object.assign(R().book, { company: 'Nytt AB', vatRate: 12 }); R().roles.forEach(x => x.name = 'Ny roll'); delete R().book.logo; save(); }")
        ny_ = pdf(ev(pg, HIS, r1['id'])['pdf']); ok(ny_ == fas and 'Nytt' not in ny_, 'nytt namn på projekt, uppgift, kund, roll och företag, och ny moms, ändrar inte rapporten')
        ok(ev(pg, "() => Object.keys(R().invoiceLogos).length") == 1 and ev(pg, "() => repData(REPS()[0]).co.logo?.src") == logo, 'loggan sparas och ligger kvar')
        # ── hävning och ändrad tid
        ev(pg, "() => { st.page = 'rapporter'; rep().tab = 'history'; rep().hist = REPS()[0].id; render(); }"); pg.click('[data-act=repHav]'); pg.wait_for_timeout(250)
        u = ev(pg, SISTA); ok(u.get('undone') and u['undone']['left'] == [] and u.get('data'), 'häv: rapporten märks och raderna sparas')
        ok(not ev(pg, "() => handled('proj1', '2026-10-14')"), 'tiden är upplåst')
        angra(pg); ok('undone' not in ev(pg, SISTA) and ev(pg, "() => !!handled('proj1', '2026-10-14')"), 'Ångra hävningen')
        pg.click('[data-act=repHav]'); pg.wait_for_timeout(250)
        ev(pg, "() => { setCell('proj1~upg1', '2026-10-14', { hours: 9, note: 'ändrad efteråt' }); return 1; }")
        ok(pdf(ev(pg, HIS, r1['id'])['pdf']) == fas, 'den hävda rapporten visas som den var fast tiden ändrats')
        ev(pg, "() => render()"); ok('Hanteringen hävdes 23 nov' in pg.inner_text('#mainBody') and pg.locator('[data-act=repHav]').count() == 0, 'rapporten säger att den är hävd')
        # ── ny hantering av samma tid: varje dag hör till en rapport
        urval(pg, sel='p:proj1', **{'from': '2026-10-01', 'to': '2026-10-31'}, old=False); markera(pg); r2 = ev(pg, SISTA)
        ok(ev(pg, "() => repFor('proj1', '2026-10-14').id") == r2['id'] != r1['id'], 'tiden hör till den nya rapporten')
        akt(pg, 'unhandle', p='proj1', **{'from': '2026-10-19', 'to': '2026-10-25'}); d = ev(pg, SISTA)
        ok([(x['from'], x['to']) for x in d['undone']['left']] == [('2026-10-01', '2026-10-18'), ('2026-10-26', '2026-10-31')], f"delvis hävd ({d['undone']['left']})")
        ok(ev(pg, "() => [repFor('proj1', '2026-10-14')?.id, repFor('proj1', '2026-10-20')]") == [r2['id'], None], 'resten hör fortfarande till rapporten')
        ev(pg, "() => { rep().tab = 'history'; rep().hist = null; render(); }"); ok('delvis hävd' in pg.inner_text('#hiBody') and pg.locator('.hist-t tr.cr').count() == 1, 'listan säger hävd och delvis hävd')
        # ── ändrad tid utan hävning
        akt(pg, 'forceHandle', p='proj3', **{'from': '2026-10-01', 'to': '2026-10-31'}); r3 = ev(pg, SISTA)
        ok(r3['kind'] == 'diary' and r3['sum']['h'] > 0, 'en projektdagbok sparas också')
        ev(pg, "(id) => { const e = [...E.values()].find(e => e.projectId === 'proj3' && !e.deleted && e.hours > 0 && e.date >= '2026-10-01'); const x = { id: uid(), entryId: e.id, type: 'update', at: new Date().toISOString(), by: me(), data: { hours: e.hours + 1 } }; log().push(x); derive(); rep().hist = id; render(); }", r3['id'])
        ok('Tiden har ändrats sedan rapporten gjordes' in pg.inner_text('#mainBody'), 'ändrad tid ger ett besked')
        # ── dagboken med grå rader från en tidigare rapport: den hävs, dagboken behåller sitt innehåll
        ev(pg, "() => { Object.assign(rep(), { tab: 'diary', pid: 'proj1', hist: null, custom: true, from: '2026-08-01', to: '2026-09-30', amount: 'ex', budget: true, lay: 'week' }); render(); }")
        fd = pdf(ev(pg, "() => { const d = diaryData('proj1', '2026-08-01', '2026-09-30', 'ex'); return Array.from(diaryPdf(d, true)); }"))
        akt(pg, 'forceHandle', p='proj1', **{'from': '2026-08-01', 'to': '2026-09-30'}); r4 = ev(pg, SISTA)
        ok(all(not (s['from'] <= '2026-09-10' <= s['to']) for s in r4['spans']) and len(r4['spans']) == 2, f"redan hanterade dagar låses inte av den nya ({r4['spans']})")
        ok(pdf(ev(pg, HIS, r4['id'])['pdf']) == fd, 'dagboken ur historiken är densamma, med grå rader och budget')
        akt(pg, 'unhandle', p='proj1', **{'from': '2026-09-01', 'to': '2026-09-15'}); d = ev(pg, SISTA)
        ok('undone' not in d and d.get('data'), 'hävs bara de grå dagarna är dagboken inte hävd men har sparat raderna')
        ev(pg, "() => { setCell('proj1~upg1', '2026-09-10', { hours: 1 }); return 1; }"); ok(pdf(ev(pg, HIS, r4['id'])['pdf']) == fd, 'och ser likadan ut')
        # ── hanterad tid i underlaget
        urval(pg, sel='p:proj1', **{'from': '2026-09-01', 'to': '2026-10-31'}, old=False)
        o = ev(pg, UND); urval(pg, sel='p:proj1', **{'from': '2026-09-01', 'to': '2026-10-31'}, old=False, show='both'); b = ev(pg, UND)
        ok((o['h'], o['a']) == (b['h'], b['a']) and o['h'] > 0, 'Båda: bara öppen tid räknas i Att fakturera')
        t = nb(pg.inner_text('.paper')); ok('Redan hanterat – ingår inte i summan' in t and pg.locator('.hd-t tr.hd').count() > 5, 'Båda: hanterade rader för sig och dämpade')
        x = pdf(b['pdf']); ok('Redan hanterat, ingår inte i summan' in x and 'Att fakturera' in x, 'Båda i PDF:en')
        rad = [r.split(';') for r in b['csv'].strip().split('\r\n')]; ok(rad[0][-1] == 'Status' and {r[-1].split(' ')[0] for r in rad[1:]} == {'Öppen', 'Hanterad'} and len({len(r) for r in rad}) == 1, 'CSV:en har kolumnen Status')
        ok('Status' not in o['csv'].split('\r\n')[0], 'CSV:en med bara öppen tid är som förut')
        summa = lambda csv, f: round(sum(float(r.split(';')[13].replace(',', '.')) for r in csv.strip().split('\r\n')[1:] if f(r)), 2)
        ok(summa(b['csv'], lambda r: r.endswith('Öppen')) == summa(o['csv'], lambda r: True), 'öppna belopp i CSV:en oförändrade')
        urval(pg, sel='p:proj1', **{'from': '2026-10-01', 'to': '2026-10-31'}, show='hd'); t = nb(pg.inner_text('.paper'))
        fac = ev(pg, "() => pEs('proj1').filter(e => !e.deleted && e.hours > 0 && billable(e) && handled('proj1', e.date) && e.date >= '2026-10-01' && e.date <= '2026-10-31').reduce((s, e) => [s[0] + e.hours, s[1] + amountOf(e)], [0, 0])")
        dd = ev(pg, "() => { const v = invSel(), d = invoiceData(v.sel, v.from, v.to, v.old, v.rows, 'hd'); return [d.hdH, d.hdA, d.hours, d.spans.length]; }")
        ok(dd[:2] == fac and dd[2:] == [0, 0] and 'Hanterad tid' in t and 'Att fakturera' not in t and 'Summa hanterat' in t, f'Hanterad: rätt timmar och belopp ({dd}, {fac})')
        ok(pg.locator('[data-act=invHandle], [data-act=invNew], [data-act=xrAdd]').count() == 0 and pg.locator('.hd-g [data-act=repOpen]').count() >= 1, 'inget att markera eller fakturera, länk till rapporten')
        ok('Summa hanterat' in pdf(ev(pg, UND)['pdf']), 'Hanterad i PDF:en')
        pg.evaluate("() => { document.getElementById('main').scrollTop = 600; }"); pg.wait_for_timeout(200)
        y = pg.evaluate("() => { const b = document.querySelector('.rep-bar [data-act=dlInvPdf]').getBoundingClientRect(), m = document.getElementById('main'); const e = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return [m.scrollTop > 300, !!e?.closest('[data-act=dlInvPdf]')]; }")
        ok(y == [True, True], f'åtgärdsraden syns och går att klicka när man har rullat ({y})')
        # ── tomt underlag: Visa dem, och summeringen utan öppen tid
        urval(pg, sel='p:proj2', **{'from': '2026-09-01', 'to': '2026-10-31'}, prev=True); t = nb(pg.inner_text('.paper'))
        ok('är redan hanterade' in t and pg.locator('.paper .prev-t').count() == 1, 'tomt underlag: summeringen visas ändå')
        pg.click('.paper [data-act=ivShow]'); pg.wait_for_timeout(200); ok('Hanterad tid' in pg.inner_text('.pp-title') and pg.locator('.hd-t tbody tr').count() > 10, 'Visa dem visar raderna med anteckningar')
        # ── alla projekt
        ev(pg, "() => { for (const p of ['proj1', 'proj3']) { hdSet(p, '2026-08-01', '2026-11-30', false); } save(); }")
        urval(pg, sel='all', **{'from': '2026-10-01', 'to': '2026-10-31'}, old=False); f = ev(pg, UND); markera(pg); r5 = ev(pg, SISTA); e = ev(pg, HIS, r5['id'])
        ok(len({s['pid'] for s in r5['spans']}) == 2 and pdf(f['pdf']) == pdf(e['pdf']) and f['csv'] == e['csv'], 'Alla projekt: samma PDF och CSV ur historiken')
        # ── sök och filter
        ev(pg, "() => { rep().tab = 'history'; rep().hist = null; render(); }"); n0 = pg.locator('.hist-t tbody tr').count(); pg.fill('#hiQ', 'smeden'); pg.wait_for_timeout(150)
        ok(0 < pg.locator('.hist-t tbody tr').count() < n0 and pg.evaluate("() => document.activeElement.id") == 'hiQ', 'sökningen filtrerar och behåller fokus')
        pg.fill('#hiQ', ''); pg.select_option('#hiP', 'proj3'); pg.wait_for_timeout(150); ok(0 < pg.locator('.hist-t tbody tr').count() < n0, 'projektfiltret')
        pg.select_option('#hiP', '')
        # ── delarna: bara admin
        r = ev(pg, "() => { const P = bookSplit(S), b = bookJoin(P, me()); delete P.adm; const m = migrate(JSON.parse(JSON.stringify(bookJoin(P, me())))); return [canon(b) === canon(S), 'reports' in P.reg.register, m.register.reports.length]; }"); ok(r == [True, False, 0], f'delarna: förlustfritt, historiken bara i admins del ({r})')
        ok(ev(pg, "() => { const a = JSON.stringify(S.register); return JSON.stringify(migrate(JSON.parse(JSON.stringify(S))).register) === a; }"), 'en sparad bok med rapporter ändras inte när den öppnas')
        # ── slå ihop med en fil
        r = ev(pg, "() => { const f = JSON.parse(JSON.stringify(S)); f.register.reports.push({ ...f.register.reports[0], id: 'franfil' }); const p = joinPlan(f); joinDlg(f, () => {}); return [p.any, p.RP.add.length, p.m.register.reports.length - REPS().length]; }")
        ok(r == [True, 1, 1] and 'sparad rapport' in pg.inner_text('#dlg'), f'en rapport i filen följer med och syns i förhandsvisningen ({r})'); pg.keyboard.press('Escape')
        pg.reload(); pg.wait_for_function('() => window.SISYFOS?.S'); pg.wait_for_timeout(400); ok(ev(pg, "() => REPS().length") == 5, 'historiken finns kvar efter omladdning')
        ok(not pg.fel, f'inga skriptfel {pg.fel[:2]}'); pg.context.close()

        # ── faktura och kreditering
        fb = copy.deepcopy(BOK); pg = ny(fb)
        ok(ev(pg, "() => !!R().book.invoicing?.on"), 'fakturor är på i testboken')
        urval(pg, sel='p:proj1', **{'from': '2026-10-01', 'to': '2026-10-31'}, old=False); f = ev(pg, UND); akt(pg, 'invNew'); pg.click('#dlg [data-act=ieIssue]'); pg.wait_for_timeout(300)
        with pg.expect_download() as dl: pg.click('#dlg [data-act=ieIssueGo]')
        pg.wait_for_timeout(500); r = ev(pg, SISTA); num = ev(pg, "() => R().invoices.find(x => x.id === REPS().at(-1).inv)?.num")
        ok(num and num in dl.value.suggested_filename and abs(r['sum']['a'] - f['a']) < .01, f'fakturan {num} har sin rapport')
        ev(pg, "() => { rep().tab = 'history'; render(); }"); ok(f'faktura {num}' in pg.inner_text('#hiBody'), 'fakturans nummer i listan')
        pg.locator('.hist-t button[data-act=repOpen]').first.click(); pg.click('[data-act=repHav]'); pg.wait_for_timeout(200); ok('ingår i faktura' in pg.inner_text('#dlg'), 'häv varnar när tiden är fakturerad'); pg.keyboard.press('Escape')
        ivs = ev(pg, "() => JSON.stringify(R().invoices)")
        akt(pg, 'invCredit', i=r['inv']); 
        with pg.expect_download(): pg.click('#dlg [data-act=invCreditGo]')
        pg.wait_for_timeout(500); d = ev(pg, SISTA); ok(d['id'] == r['id'] and d['undone']['left'] == [], 'krediteringen häver rapporten')
        ok(ev(pg, "() => JSON.stringify(R().invoices.slice(0, -1))") == ivs, 'de utfärdade fakturorna är orörda')
        ok(not pg.fel, f'inga skriptfel {pg.fel[:2]}'); pg.context.close()

        # ── enkelt läge
        eb = copy.deepcopy(BOK); eb['register']['book']['mode'] = 'simple'; pg = ny(eb)
        pg.click('.rail [data-page=rapporter]'); pg.wait_for_timeout(200); ok(pg.locator('.seg [data-tab=history]').count() == 1, 'enkelt läge har Historik')
        akt(pg, 'forceHandle', p='proj1', ym='2026-10'); r = ev(pg, SISTA); ok(r['kind'] == 'invoice' and r['opt']['rows'], 'enkelt läge: månaden sparas som underlag med dagboksrader')
        ev(pg, "() => { rep().tab = 'history'; render(); }"); ok(pg.locator('.hist-t tbody tr').count() == 4, 'historiken i enkelt läge'); pg.locator('.hist-t button[data-act=repOpen]').last.click(); pg.wait_for_timeout(150); ok('Återskapad' in pg.inner_text('#mainBody'), 'återskapad rapport i enkelt läge')
        # intern tid har inget underlag men en dagbok
        ev(pg, "() => { setCell('proj4~' + proj('proj4').tasks[0].id, '2026-11-02', { hours: 2, note: 'intern' }); return 1; }"); akt(pg, 'forceHandle', p='proj4', ym='2026-11'); ok(ev(pg, SISTA)['kind'] == 'diary', 'intern tid sparas som dagbok')
        n = ev(pg, "() => REPS().length"); akt(pg, 'forceHandle', p='proj1', ym='2025-01'); ok(ev(pg, "() => REPS().length") == n, 'en period utan tid ger ingen rapport')
        ok(not pg.fel, f'inga skriptfel {pg.fel[:2]}'); pg.context.close()

        # ── en bok från någon annan: skriptkod i en rapport
        ond = json.loads((ROT / 'test' / 'bocker' / 'format-13.json').read_text(encoding='utf-8')); X = '"><img src=x onerror="window.PWN=1">'
        for r in ond['register']['reports']:
            r['head'].update({'name': X, 'facts': [[X, X]], 'co': {k: X for k in ('company', 'address', 'orgNr', 'phone', 'email', 'web')}}); r['at'] = X; r['sum'] = {k: X for k in r['sum']}; r['opt']['lay'] = X; r['vat'] = X; r['id'] += X
            r['xr'] = [{'text': X, 'hours': X, 'rate': X, 'amount': X, 'markup': X}]; r['prev'] = {'rows': [{'name': X, 'before': X, 'now': X, 'total': X, 'budget': X}], 'sum': None, 'bud': True}
            for P in r['head']['P'].values(): P.update({'name': X, 'number': X, 'tasks': [[a, X] for a, _ in P['tasks']]})
            for D in (r.get('data') or {}).values():
                for e in D['e']: e.update({'note': X, 'rate': X, 'person': X})
        ond['register']['reports'].append({'id': 'trasig', 'kind': 'invoice', 'sel': X, 'spans': []}); pg = ny(ond)
        ev(pg, "() => { st.page = 'rapporter'; rep().tab = 'history'; render(); }"); n = ev(pg, "() => REPS().map(r => r.id)")
        for i in n: ev(pg, "(i) => { rep().hist = i; render(); }", i); pg.wait_for_timeout(150)
        ev(pg, "() => { st.page = 'projekt'; st.pid = 'proj1'; render(); }"); pg.wait_for_timeout(200)
        ok(len(n) == 2 and pg.evaluate('() => window.PWN') is None and pg.locator('#mainBody img[src=x]').count() == 0, f'skriptkod i en rapport körs inte, en trasig rapport hoppas över ({len(n)})')
        pg.context.close()

        # ── telefon
        pg = ny(json.loads((ROT / 'test' / 'bocker' / 'format-13.json').read_text(encoding='utf-8')), 390, 844)
        for tab in ('invoice', 'diary', 'history'):
            ev(pg, "(t) => { st.page = 'rapporter'; rep().tab = t; rep().pid = 'proj1'; render(); }", tab); pg.wait_for_timeout(200)
            ok(pg.evaluate("() => { const m = document.getElementById('main'); return m.scrollWidth <= m.clientWidth + 1; }"), f'390 px: {tab} ryms')
            if tab != 'history': y = pg.locator('.rep-bar').evaluate("e => { const r = e.getBoundingClientRect(), m = document.getElementById('main').getBoundingClientRect(); return [Math.round(m.bottom - r.bottom), e.scrollWidth - e.clientWidth]; }"); ok(abs(y[0]) <= 2 and y[1] <= 1, f'390 px: {tab} – åtgärdsraden ligger fast nertill och ryms ({y})')
        ev(pg, "() => { rep().tab = 'invoice'; render(); }"); pg.click('#repInBtn'); pg.wait_for_timeout(200); q = pg.locator('#repPop').bounding_box(); ok(abs(q['x']) < 1 and abs(q['width'] - 390) < 1 and abs(q['y'] + q['height'] - 844) < 2, f'390 px: Innehåll är en panel nedifrån ({q})')
        pg.click('#repPop [data-act=repPop]'); ok(pg.is_hidden('#repPop'), 'Klar stänger')
        ok(not pg.fel, f'inga skriptfel {pg.fel[:2]}'); pg.context.close(); br.close()
    S.stop()

def synk():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); A = enhet(br, S, BOK); registrera(A, S.kod(), 'historik@example.se'); B = enhet(br, S); logga_in(B, 'historik@example.se')
        akt(A, 'forceHandle', p='proj1', ym='2026-10'); synka(A); synka(B); ok(ev(B, SISTA) == ev(A, SISTA) and ev(B, SISTA), 'rapporten når den andra enheten')
        ok(pdf(ev(A, HIS, ev(A, SISTA)['id'])['pdf']) == pdf(ev(B, HIS, ev(B, SISTA)['id'])['pdf']), 'och ritas likadant där')
        nat(A, False); nat(B, False)
        akt(A, 'unhandle', p='proj1', ym='2026-10'); A.wait_for_timeout(50); akt(B, 'unhandle', p='proj1', ym='2026-10'); akt(B, 'forceHandle', p='proj3', ym='2026-10')
        nat(A, True); synka(A); nat(B, True); synka(B); synka(A)
        ok(A.is_hidden('#dlg') and B.is_hidden('#dlg'), 'hävd på båda enheterna: ingen krockfråga')
        a, b = (ev(x, "() => canon(REPS())") for x in (A, B)); ok(a == b and len(json.loads(a)) == 2, 'samma historik på båda efteråt')
        ok(not A.fel and not B.fel, f'inga skriptfel {A.fel[:1]}{B.fel[:1]}'); br.close()
    S.stop()

if __name__ == '__main__':
    delar = sys.argv[1:] or ['lokalt', 'synk']
    if 'lokalt' in delar: lokalt()
    if 'synk' in delar: synk()
    print('\nAlla test gick igenom.' if not fel else f'\n{len(fel)} fel:\n' + '\n'.join(fel)); sys.exit(1 if fel else 0)
