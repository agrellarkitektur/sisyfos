#!/usr/bin/env python3
"""
Tidfull 0.23.0 – fast pris och ÄTA (filformat 14).

Beloppen jämförs med en egen uträkning här (FACIT), inte med appens egna funktioner.
Lokalt (riktig webbläsare, klockan 2026-12-10):
  – testboken format 14: Kv. Linden med fast pris 200 000 kr och sju ÄTA (löpande, fast belopp, minus, väntar, ingår, avböjd, tak)
  – fastpriset räknar bara det som ingår; öppet är godkända ÄTA; underlaget på skärmen, i PDF och CSV säger samma sak
  – ej godkänd ÄTA hålls utanför när perioden hanteras, är öppen för ny tid, och kommer med exakt en gång när den godkänts
  – häv av den ena eller den andra rapporten, Ångra, projektdagboken, delad hantering per månad
  – taket gäller över flera underlag; fasta belopp faktureras en gång; en sparad rapport ändras inte när status, tak eller prisform ändras
  – slumpade följder av hantera, godkänna, häva och ångra: varje timme täcks av högst en rapport
  – dialogerna: Nytt projekt, Redigera projekt, + ÄTA (projektsidan och väljaren), timpris, spärrar, Ångra; enkelt läge; 390 px
  – faktura och kreditfaktura; smartshell; skriptkod i en bokfil; en bok utan fast pris får samma belopp som förut
Synk (servern startas här): ÄTA skapade på två enheter utan nät får olika nummer, och det sägs

Kör:  python3 test/fastpris_test.py [lokalt] [slump] [synk]     (startar servern själv; kräver php och poppler-utils)
"""
import copy, datetime, json, pathlib, random, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

ROT = pathlib.Path(__file__).resolve().parent.parent
src = (ROT / 'test' / 'rattning2_test.py').read_text(encoding='utf-8').split("\ndelar = sys.argv[1:]")[0]
H = {'__file__': str(ROT / 'test' / 'rattning2_test.py'), '__name__': 'hjalp'}; exec(compile(src, 'rattning2_test.py', 'exec'), H)
Server, enhet, ev, ok, synka, registrera, logga_in, nat, fel = (H[k] for k in 'Server enhet ev ok synka registrera logga_in nat fel'.split())
BOK = json.loads((ROT / 'test' / 'bocker' / 'format-14.json').read_text(encoding='utf-8'))
BILD = ROT / 'test' / '_bilder'; BILD.mkdir(exist_ok=True)
T0 = datetime.datetime(2026, 12, 10, 10, 0)
nb = lambda s: re.sub(r'[\xa0\u202f\u2009]', ' ', s)

def pdf(data):
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f: f.write(bytes(data)); p = f.name
    return nb(subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout)
def akt(pg, act, **d):
    a = ' '.join(f'data-{k}="{v}"' for k, v in d.items())
    pg.evaluate("(h) => { document.getElementById('tb')?.remove(); document.body.insertAdjacentHTML('beforeend', h); document.getElementById('tb').click(); }", f'<button id="tb" data-act="{act}" {a}>x</button>'); pg.wait_for_timeout(200)
def angra(pg): pg.click('#toast [data-act=toastAct]'); pg.wait_for_timeout(250)
def urval(pg, **k): ev(pg, "(k) => { st.page = 'rapporter'; rep().tab = 'invoice'; Object.assign(invSel(), { sel: 'p:projF', custom: true, old: true, show: 'open', rows: false, lay: 'rows', money: true, prev: false, fixT: true }, k); render(); }", k); pg.wait_for_timeout(120)
UND = "() => { const v = invSel(), [f, t] = invPeriod(), d = invoiceData(v.sel, f, t, v.old, v.rows, v.show); return { pdf: Array.from(invoicePdf(d, v.sel)), csv: invoiceCsv(d), h: d.hours, fixH: d.fixH, a: d.amount, cs: d.csA, pa: d.pA, net: d.amount + d.exA, wait: d.wait.map(x => [x.taskId, x.hours, x.amount]), spans: d.spans.length }; }"
SISTA = "() => { const r = REPS().at(-1); return r && JSON.parse(JSON.stringify(r)); }"
RITA = "(id) => { const r = REPS().find(x => x.id === id), d = repData(r); return [r.kind === 'diary' ? diaryPreview(d) : invPreview(d, r.sel), r.kind === 'invoice' ? invoiceCsv(d) : '']; }"
def markera(pg):
    pg.click('[data-act=invHandle]'); pg.wait_for_timeout(150); t = nb(pg.inner_text('#dlg')); pg.click('#dlg [data-act=invHandleDo]'); pg.wait_for_timeout(250); return t
csvsumma = lambda c: round(sum(float(r.split(';')[13].replace(',', '.')) for r in c.strip().split('\r\n')[1:]), 2)
ATA = "([id, x]) => { const t = taskOf(proj('projF'), id); Object.assign(t.ata, x); save(); render(); return 1; }"

# ── egen uträkning ur bokens händelser
def poster(bok, pid='projF'):
    ut = {}
    for L in bok['logs'].values():
        for e in L['events']:
            if e['type'] == 'create' and e['data']['projectId'] == pid: ut[e['entryId']] = dict(e['data'])
    return sorted(ut.values(), key=lambda e: e['date'])
def facit(fran, till, status=None):
    st = {'a1': 'run', 'a2': 'part', 'a3': 'wait', 'a4': 'part', 'a5': 'fix', 'a6': 'fix', 'a7': 'tak', 'f1': 'fix', 'f2': 'fix', **(status or {})}
    p = [e for e in poster(BOK) if fran <= e['date'] <= till]; s = lambda *k: [e for e in p if st[e['taskId']] in k]
    return {'fix': sum(e['hours'] for e in s('fix')), 'nedlagt': sum(e['hours'] * e['rate'] for e in s('fix')), 'run': sum(e['hours'] * e['rate'] for e in s('run')),
            'tak': min(10000, sum(e['hours'] * e['rate'] for e in s('tak'))), 'h': sum(e['hours'] for e in p if st[e['taskId']] != 'wait'), 'vh': sum(e['hours'] for e in s('wait')), 'va': sum(e['hours'] * e['rate'] for e in s('wait'))}

def sida(br, S, bok, bredd=1280, hojd=900):
    c = br.new_context(service_workers='block', viewport={'width': bredd, 'height': hojd}, accept_downloads=True)
    c.add_init_script(f"if (!localStorage.getItem('lagd')) {{ localStorage.setItem('sisyfos.bok', {json.dumps(json.dumps(bok))}); localStorage.setItem('lagd', '1'); }}")
    g = c.new_page(); g.fel = []; g.on('pageerror', lambda e: g.fel.append(str(e))); g.clock.install(time=T0); g.goto(S.url + '?test'); g.wait_for_function('() => window.SISYFOS?.S'); g.wait_for_timeout(400); return g

def lokalt():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = sida(br, S, BOK)
        F = facit('2026-01-01', '2026-12-31')
        # ── klassningen och projektsidan
        ok(ev(pg, "() => [S.version, isFix(proj('projF')), isFix(proj('proj1'))]") == [ev(pg, '() => FORMAT_VERSION'), True, False], 'Kv. Linden har fast pris')
        ok(abs(ev(pg, "() => used('projF')") - F['nedlagt']) < .01 and F['nedlagt'] == 26000, f'nedlagt i fastpriset: bara det som ingår ({F["nedlagt"]:.0f} kr)')
        m = ev(pg, "() => pMoney('projF')"); ok(abs(m['oa'] - (F['run'] + F['tak'] + 3000)) < .01, f'öppet = godkända ÄTA, aldrig tid inom fastpriset ({m["oa"]:.0f} kr)')
        akt(pg, 'openProject', p='projF'); t = nb(pg.inner_text('#mainBody'))
        for s in ('fast pris', '26 000 kr', 'av 200 000 kr', '26,0 h · faktiskt timpris 7 692 kr/h', 'ÄTA 3 – Altan', 'ej godkänd', 'godkänd 12 okt av Eva Strand', 'taket är nått, 3 000 kr faktureras inte', 'Godkänt 26 200 kr', 'väntar på godkännande 7 000 kr'): ok(s in t, f'projektsidan: {s!r}')
        pg.locator('.dpage').screenshot(path=str(BILD / 'fast_projekt.png'))
        # ── underlaget för allt
        urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10', 'rows': True}); u = ev(pg, UND); net = F['run'] + F['tak'] + 3000 + 1500
        ok([u['h'], u['fixH'], u['a'], u['cs'], u['pa'], u['net']] == [F['h'], F['fix'] + 4, F['run'] + F['tak'], 1500, 3000, net], f'underlaget stämmer med den egna uträkningen: {net:.0f} kr')
        ok(u['wait'] == [['a3', F['vh'], F['va'] + 900]], f'ÄTA 3 med sin kostnad väntar utanför summan ({u["wait"]})'); ok(csvsumma(u['csv']) == net, 'CSV:en ger samma summa')
        sk, pd = nb(pg.inner_text('.paper')), pdf(u['pdf'])
        for s in ('Inom fast pris 200 000 kr', 'Väntar på godkännande – ingår inte i summan', 'ÄTA 7 – Dagsljusutredning (tak 10 000 kr)', '27 700 kr', '7 900 kr', '34 625 kr'): ok(s in sk and re.sub(r'\s+', ' ', s) in re.sub(r'\s+', ' ', pd), f'på skärmen och i PDF:en: {s!r}')
        ok('Provritning altan' not in sk and 'Provritning' not in u['csv'], 'kostnaden på en ej godkänd ÄTA står inte bland kostnaderna'); ok('har fast pris (200 000 kr)' in nb(pg.inner_text('#mainBody')), 'raden om delbetalning visas')
        pg.locator('.paper').screenshot(path=str(BILD / 'fast_underlag.png'))
        # ── hantera oktober, sedan november
        urval(pg, **{'from': '2026-10-01', 'to': '2026-10-31'}); f1 = facit('2026-10-01', '2026-10-31'); u = ev(pg, UND); ok(u['net'] == f1['run'] == 5500, 'oktober: bara ÄTA 1 (de fasta beloppen godkändes i november)')
        d = markera(pg); ok('ÄTA 3 – Altan väntar på godkännande och hålls utanför' in d, 'dialogen säger att ÄTA 3 hålls utanför'); R1 = ev(pg, SISTA)
        ok(R1['spans'][0]['skip'] == ['a3'] and R1['sum']['total'] == 6875 and 'data' in R1, 'rapporten sparar omfånget och raderna')
        ok(ev(pg, "() => [!!handled('projF', '2026-10-21', 'f2'), !!handled('projF', '2026-10-21', 'a3'), hdCover('projF', '2026-10-01', '2026-10-31').all]") == [True, False, True], 'oktober är låst utom för ÄTA 3')
        ok(ev(pg, "() => { setCell('projF~a3', '2026-10-23', { hours: 1, note: 'till' }); return [cell('projF~a3', '2026-10-23')?.hours, setCell('projF~f2', '2026-10-23', { hours: 1 }), cell('projF~f2', '2026-10-23')]; }") == [1, False, None], 'ÄTA 3 tar emot tid i den hanterade perioden, de andra inte')
        ev(pg, "() => { setCell('projF~a3', '2026-10-23', { hours: 0, note: '' }); return 1; }")
        urval(pg, **{'from': '2026-11-01', 'to': '2026-11-30'}); u = ev(pg, UND); ok(u['net'] == net - 5500, f'november: resten ({u["net"]:.0f} kr)'); markera(pg); R2 = ev(pg, SISTA)
        ok(sorted(x['amount'] for x in R2['parts']) == [-5000, 8000] and R2['sum']['pa'] == 3000, 'de fasta beloppen följer med rapporten')
        ok(ev(pg, "() => [pMoney('projF').oa, openParts('projF').length, openSplit('projF').all.a]") == [0, 0, 0], 'inget öppet kvar')
        bild1, bild2 = ev(pg, RITA, R1['id']), ev(pg, RITA, R2['id'])
        # ── godkänn ÄTA 3: tiden kommer med exakt en gång
        ev(pg, ATA, ['a3', {'state': 'ok', 'okAt': '2026-12-05', 'okBy': 'Eva'}]); ok(ev(pg, "() => [hdCover('projF', '2026-10-01', '2026-10-31').all, hdMo('projF', '2026-10').done, pMoney('projF').oa]") == [False, False, 7000], 'godkänd: perioderna är inte helt hanterade längre')
        urval(pg, **{'from': '2026-12-01', 'to': '2026-12-10'}); u = ev(pg, UND); ok([u['h'], u['net'], u['wait']] == [7, 7900, []], f'decembers underlag: bara ÄTA 3 med kostnaden ({u["net"]:.0f} kr)')
        markera(pg); R3 = ev(pg, SISTA); ok([s.get('only') for s in R3['spans']][:-1] == [['a3']] * (len(R3['spans']) - 1), f'rapporten låser ÄTA 3 i de gamla perioderna ({[(s["from"], s.get("only")) for s in R3["spans"]]})')
        ok(ev(pg, "() => [!!handled('projF', '2026-10-21', 'a3'), !!handled('projF', '2026-11-06', 'a3'), hdCover('projF', '2026-10-01', '2026-11-30').all]") == [True, True, True], 'nu är allt låst')
        urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10'}); ok(ev(pg, UND)['net'] == 0, 'inget kommer med en gång till')
        ok(abs(sum(r['sum']['total'] / 1.25 for r in (R1, R2, R3)) - (net + 7900)) < .01, 'de tre rapporterna är tillsammans exakt allt')
        ok([ev(pg, RITA, R1['id']), ev(pg, RITA, R2['id'])] == [bild1, bild2], 'de första rapporterna ser likadana ut efter godkännandet')
        # ── häv var och en för sig
        akt(pg, 'repHav', id=R3['id']); ok(ev(pg, "() => [!!handled('projF', '2026-10-21', 'a3'), !!handled('projF', '2026-10-19', 'f2'), pMoney('projF').oa]") == [False, True, 7000], 'häv december: bara ÄTA 3 öppnas'); angra(pg); ok(ev(pg, "() => pMoney('projF').oa") == 0, 'Ångra')
        akt(pg, 'repHav', id=R1['id']); ok(ev(pg, "() => [!!handled('projF', '2026-10-21', 'a3'), !!handled('projF', '2026-10-19', 'f2'), pMoney('projF').oa]") == [True, False, 5500], 'häv oktober: ÄTA 3 förblir låst, den ligger i decembers rapport')
        urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10'}); ok(ev(pg, UND)['net'] == 5500, 'och oktober kan faktureras om utan ÄTA 3'); markera(pg); ok(ev(pg, "() => pMoney('projF').oa") == 0, 'hanterat igen'); angra(pg); akt(pg, 'repHav', id=R2['id'])
        ok(ev(pg, "() => openParts('projF').length") == 2, 'häv november: de fasta beloppen är öppna igen'); ok('hävd' in ev(pg, "() => { st.page = 'rapporter'; rep().tab = 'history'; render(); return document.querySelector('#hiBody').innerText; }"), 'historiken visar dem som hävda')
        # ── en sparad rapport ändras inte
        fore = {r['id']: ev(pg, RITA, r['id']) for r in (R1, R2, R3)}
        ev(pg, ATA, ['a3', {'state': 'no'}]); ev(pg, ATA, ['a7', {'cap': 500}]); ev(pg, ATA, ['a2', {'amount': 1}])
        akt(pg, 'projEdit', p='projF'); pg.select_option('#pjPay', 'bud'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(300)
        ok(ev(pg, "() => [isFix(proj('projF')), proj('projF').tasks.length]") == [False, 9], 'prisformen bytt till budget, alla ÄTA kvar'); ok({k: ev(pg, RITA, k) for k in fore} == fore, 'rapporterna är oförändrade efter ny status, nytt tak och ny prisform')
        ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── projektdagboken, och taket över flera underlag
        pg = sida(br, S, BOK); ev(pg, "() => { Object.assign(rep(), { tab: 'diary', pid: 'projF', ym: '2026-11', custom: false, amount: 'ex', budget: true }); st.page = 'rapporter'; render(); }"); t = nb(pg.inner_text('.paper'))
        for s in ('ingår i fastpriset', 'väntar på godkännande', 'ÄTA, fast belopp', 'varav väntar på godkännande', 'Fast pris 200 000 kr exkl. moms · nedlagt'): ok(s in t, f'dagboken: {s!r}')
        n = facit('2026-11-01', '2026-11-30'); ok(nb(ev(pg, "() => fkrT = String(Math.round(diaryData('projF', '2026-11-01', '2026-11-30', 'ex').amount + diaryData('projF', '2026-11-01', '2026-11-30', 'ex').exA))")) == str(round(n['run'] + n['tak'] + 3000 + 1500)), 'dagbokens summa = underlagets')
        ok(ev(pg, "() => pdf_ = Array.from(diaryPdf(diaryData('projF', '2026-11-01', '2026-11-30', 'inc'), true)).length") > 1000, 'dagboken som PDF')
        akt(pg, 'forceHandle', p='projF', ym='2026-11'); r = ev(pg, SISTA); ok(r['kind'] == 'diary' and len(r['parts']) == 2 and r['sum']['h'] == n['h'], 'hanterad med dagboken: de fasta beloppen följer med, ÄTA 3 räknas inte')
        ok(ev(pg, "() => [openParts('projF').length, !!handled('projF', '2026-11-06', 'a3')]") == [0, False], 'och är fakturerade; ÄTA 3 är öppen')
        ev(pg, "() => { setCell('projF~a7', '2026-12-02', { hours: 3, note: 'mer' }); return 1; }"); ok(ev(pg, "() => pMoney('projF').oa") == 5500, 'taket: tid över taket i december blir inte öppna kronor')
        ev(pg, ATA, ['a7', {'cap': 14000}]); ok(ev(pg, "() => pMoney('projF').oa") == 5500 + 1000, 'höjt tak: det som nu ryms i ny tid är öppet'); pg.context.close()

        # ── dialogerna
        pg = sida(br, S, BOK); akt(pg, 'newProject'); pg.fill('#npName', 'Fasta huset'); pg.fill('#npBud', '100000'); ok(pg.input_value('#npPay') == 'bud', 'ett belopp gör löpande till löpande mot budget')
        pg.select_option('#npPay', 'fix'); pg.fill('#npBud', ''); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(150); ok('fasta priset' in pg.inner_text('#npErr'), 'fast pris kräver ett belopp'); pg.fill('#npBud', '100 001'); pg.locator('#dlg').screenshot(path=str(BILD / 'fast_nytt.png')); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(300)
        N = ev(pg, "() => { const p = R().projects.at(-1); return [p.name, p.budgetKr, isFix(p), p.id]; }"); ok(N[:3] == ['Fasta huset', 100001, True], f'nytt projekt med fast pris ({N[:3]})'); nid = N[3]
        akt(pg, 'openProject', p=nid); pg.click('.dsec [data-act=ataNew]'); pg.click('#dlg button[type=submit]'); ok('Skriv vad' in pg.inner_text('#atErr'), 'beskrivningen krävs'); pg.fill('#atName', 'Bastu'); pg.select_option('#atPay', 'fixed'); pg.fill('#atAmt', '−2 500'); pg.select_option('#atState', 'ok'); pg.fill('#atOkBy', 'Bo <b>'); pg.wait_for_timeout(80); pg.locator('#dlg').screenshot(path=str(BILD / 'fast_ata.png')); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(250)
        a = ev(pg, f"() => {{ const p = proj('{nid}'); return [p.ataSeq, p.tasks.at(-1).name, p.tasks.at(-1).ata]; }}"); ok(a[:2] == [1, 'ÄTA 1 – Bastu'] and a[2]['amount'] == -2500 and a[2]['okAt'] == '2026-12-10', f'ÄTA 1 med minusbelopp ({a})')
        angra(pg); ok(ev(pg, f"() => [proj('{nid}').tasks.length, proj('{nid}').ataSeq]") == [1, 1], 'Ångra tar bort den'); pg.click('.dsec [data-act=ataNew]'); pg.fill('#atName', 'Brygga'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, f"() => proj('{nid}').tasks.at(-1).name") == 'ÄTA 2 – Brygga', 'numret återanvänds inte')
        akt(pg, 'projEdit', p=nid); ok(pg.locator('#pjTasks .tk-row').count() == 1 and pg.input_value('#pjPay') == 'fix', 'Redigera projekt visar inte ÄTA bland uppgifterna'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(250); ok(ev(pg, f"() => proj('{nid}').tasks.length") == 2, 'och de ligger kvar när man sparar')
        # timpriset på en ÄTA med tid går genom Så påverkas summan
        akt(pg, 'ataEdit', p='projF', t='a1'); pg.fill('#atRate', '1200'); pg.check('input[name=atRF][value=""]'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(250); ok('Så påverkas summan' in pg.inner_text('#dlg'), 'ändrat timpris visar Så påverkas summan'); t = nb(pg.inner_text('#dlg')); ok('Fast pris 13 % → 13 %' in t, 'fastpriset påverkas inte av ÄTA:ns pris'); pg.click('#dlg [data-act=pgGo]'); pg.wait_for_timeout(250); ok(ev(pg, "() => pMoney('projF').oa") == 12 * 1200 + 13000, 'öppen tid räknas om')
        urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10'}); markera(pg); akt(pg, 'ataEdit', p='projF', t='a2'); ok(pg.is_disabled('#atPay') and pg.is_disabled('#atState') and pg.is_disabled('#atAmt'), 'en fakturerad ÄTA är låst i dialogen'); pg.keyboard.press('Escape')
        # avböjd, och väljaren
        ok(ev(pg, "() => [setCell('projF~a6', '2026-12-09', { hours: 1 }), !!cell('projF~a6', '2026-12-09')]") == [False, False], 'en avböjd ÄTA tar inte emot ny tid')
        akt(pg, 'page', page='tid'); akt(pg, 'view', view='week'); pg.click('[data-act=addRow]'); pg.wait_for_timeout(150); pg.click('#pickList [data-act=pickGroup][data-p=projF]'); pg.wait_for_timeout(100); t = pg.inner_text('#pickList .pgrp:has([data-p=projF]) .ptasks'); ok('ÄTA 3 – Altan' in t and 'ej godkänd' in t and 'Pool' not in t, 'väljaren visar ÄTA med märke, inte den avböjda')
        pg.click('#pickList [data-act=ataNew][data-p=projF]'); pg.wait_for_timeout(150); pg.fill('#atName', 'Staket'); pg.click('#dlg button[type=submit]'); pg.wait_for_timeout(300); ok(ev(pg, "() => proj('projF').tasks.at(-1).name") == 'ÄTA 8 – Staket' and 'ÄTA 8 – Staket' in pg.inner_text('.wkv'), '+ ÄTA i väljaren lägger till raden i veckan'); ok('ej godkänd' in pg.inner_text('.wkv'), 'veckovyn märker den'); pg.locator('.wkv').screenshot(path=str(BILD / 'fast_vecka.png'))
        # smartshell
        q = ev(pg, "() => ['2 linden äta 8 stolpar', '2 linden äta8 stolpar', '2 linden äta 6 pool', '2 linden skiss'].map(s => { const q = parseQuick(s); return q.error || q.rk.split('~')[1] + '|' + q.note; })"); a8 = ev(pg, "() => proj('projF').tasks.at(-1).id"); ok(q == [a8 + '|Stolpar', a8 + '|Stolpar', 'Kv. Linden har ingen ÄTA 6 som tar emot tid.', 'f1|'], f'smartshell: äta 8 ({q})')
        pg.fill('#quickIn', 'budget linden löp'); pg.wait_for_timeout(250); ok('fast pris' in pg.inner_text('#quickHint'), 'budget-kommandot säger ifrån om löpande'); pg.fill('#quickIn', '')
        ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── faktura och kreditfaktura
        bok = copy.deepcopy(BOK); pg = sida(br, S, bok); urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10'}); ok(ev(pg, "() => invOn_ = !!document.querySelector('[data-act=invNew]')"), 'fakturor är på i testboken')
        pg.click('[data-act=invNew]'); pg.wait_for_timeout(300); X = ev(pg, "() => JSON.parse(JSON.stringify(R().invoices.at(-1)))")
        ok(abs(sum(l['amount'] for l in X['lines']) - net) < .01 and len(X['parts']) == 2 and any('tak 10 000' in nb(l['text']) for l in X['lines']), f'utkastet: rader för {sum(l["amount"] for l in X["lines"]):.0f} kr, inget inom fastpriset'); ok(ev(pg, "() => { const x = R().invoices.at(-1), n = invBasis(x.spans, x.parts); return n.h === x.basis.h && n.a === x.basis.a; }"), 'underlaget räknas som oförändrat (också med kostnader)')
        pg.fill('#ieName', 'Kund AB'); pg.click('#dlg [data-act=ieIssue]'); pg.wait_for_timeout(300); ok('har ändrats' not in pg.inner_text('#dlg'), 'ingen falsk varning'); pg.click('#dlg [data-act=ieIssueGo]'); pg.wait_for_timeout(1200)
        r = ev(pg, SISTA); ok(r['inv'] == X['id'] and len(r['parts']) == 2 and ev(pg, "() => [pMoney('projF').oa, !!handled('projF', '2026-10-21', 'a3')]") == [0, False], 'utfärdad: tiden låst utom ÄTA 3, beloppen fakturerade')
        akt(pg, 'invCredit', i=X['id']); ok('ÄTA 2 – Solceller' in pg.inner_text('#dlg'), 'krediteringen nämner beloppen som öppnas'); pg.click('#dlg [data-act=invCreditGo]'); pg.wait_for_timeout(1200); ok(abs(ev(pg, "() => pMoney('projF').oa") - (net - 1500)) < .01, 'krediterad: allt är öppet igen'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── enkelt läge, telefon, mörkt
        bok = copy.deepcopy(BOK); bok['register']['book']['mode'] = 'simple'; pg = sida(br, S, bok, 390, 844); pg.evaluate("() => document.documentElement.dataset.theme = 'dark'")
        akt(pg, 'openProject', p='projF'); ok(pg.evaluate("() => document.documentElement.scrollWidth <= 390"), '390 px: projektsidan ryms'); pg.locator('.dpage').screenshot(path=str(BILD / 'fast_390.png')); akt(pg, 'ataNew', p='projF'); pg.screenshot(path=str(BILD / 'fast_390_ata.png')); pg.keyboard.press('Escape')
        urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10', 'rows': True}); ok(ev(pg, UND)['net'] == net and pg.evaluate("() => document.documentElement.scrollWidth <= 390"), 'enkelt läge: samma summa, ryms på 390 px'); pg.locator('.paper').screenshot(path=str(BILD / 'fast_390_underlag.png')); markera(pg); ok(ev(pg, "() => pMoney('projF').oa") == 0, 'hanterat i enkelt läge'); ok(not pg.fel, f'inga skriptfel ({pg.fel[:2]})'); pg.context.close()

        # ── skriptkod i en bokfil
        X = '"><img src=x onerror="window.PWN=1">'; bok = copy.deepcopy(BOK); P = bok['register']['projects'][-1]
        for t in P['tasks']:
            if 'ata' in t: t['name'] += X; t['ata'].update({k: X for k in ('okBy', 'okHow', 'okAt')}); t['ata']['no'] = X
        P['tasks'][3]['ata']['amount'] = X; P['tasks'][8]['ata']['cap'] = X; P['tasks'][4]['ata']['state'] = X; P['ataSeq'] = X; bok['register']['handled']['projF'] = [{'id': 'h1', 'from': '2026-10-01', 'to': '2026-10-31', 'at': '2026-11-01T08:00:00.000Z', 'by': 'pers1', 'skip': [X, 'a3'], 'only': 'x'}]
        pg = sida(br, S, bok); akt(pg, 'openProject', p='projF'); akt(pg, 'ataEdit', p='projF', t='a1'); pg.keyboard.press('Escape'); urval(pg, **{'from': '2026-10-01', 'to': '2026-12-10', 'rows': True, 'show': 'both'}); pg.wait_for_timeout(300)
        ok(not pg.evaluate("() => window.PWN") and not pg.fel, f'skriptkod i ÄTA-fälten körs inte ({pg.fel[:2]})'); pg.context.close(); br.close()
    S.stop()

COV = """() => { const out = []; for (const e of pEs('projF')) { if (e.deleted || !(e.hours > 0)) continue; const n = REPS().flatMap(r => (r.undone ? r.undone.left || [] : r.spans).filter(s => s.pid === 'projF' && s.from <= e.date && s.to >= e.date && (s.only ? s.only.includes(e.taskId) : !(s.skip || []).includes(e.taskId)))).length, h = (R().handled.projF || []).filter(s => s.from <= e.date && s.to >= e.date && (s.only ? s.only.includes(e.taskId) : !(s.skip || []).includes(e.taskId))).length; if (n > 1 || h > 1 || n !== h) out.push([e.date, e.taskId, n, h]); }
  const ps = REPS().flatMap(r => r.undone ? r.undone.parts || [] : r.parts || []).map(p => p.taskId); if (new Set(ps).size !== ps.length) out.push(['belopp två gånger', ps]); return out; }"""
def slump(antal=12, steg=22):
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); bad = []; n = 0
        for frö in range(antal):
            rnd = random.Random(frö); pg = sida(br, S, BOK); hist = []
            for _ in range(steg):
                k = rnd.choice(['hant', 'hant', 'hant', 'godk', 'häv', 'häv', 'hävper', 'ångra', 'tid']); a, b = sorted(rnd.sample([f'2026-{m:02d}-{d:02d}' for m in (10, 11, 12) for d in (1, 9, 15, 22, 28)], 2)); x = None
                if k == 'hant': x = [a, b, rnd.random() < .5, rnd.random() < .5]; ev(pg, "([a, b, und, old]) => { if (und) { st.page = 'rapporter'; rep().tab = 'invoice'; Object.assign(invSel(), { sel: 'p:projF', custom: true, old, show: 'open', from: a, to: b }); render(); } return 1; }", x); (pg.locator('[data-act=invHandle]').count() and markera(pg)) if x[2] else akt(pg, 'forceHandle', p='projF', **{'from': a, 'to': b})
                elif k == 'godk': x = [rnd.choice(['a1', 'a2', 'a3', 'a4', 'a7']), rnd.choice(['new', 'ok', 'ok']), rnd.choice(['2026-10-10', '2026-11-10', '2026-12-05'])]; ev(pg, "([t, s, d]) => { const T = taskOf(proj('projF'), t), used = partRep(t) || pEs('projF').some(e => e.taskId === t && handled('projF', e.date, t)); if (used) return 0; T.ata.state = s; T.ata.okAt = d; save(); return 1; }", x)
                elif k == 'häv': x = ev(pg, "(i) => { const l = REPS(); return l.length ? l[i % l.length].id : null; }", rnd.randrange(99)); x and akt(pg, 'repHav', id=x)
                elif k == 'hävper': x = [a, b]; akt(pg, 'unhandle', p='projF', **{'from': a, 'to': b})
                elif k == 'ångra' and pg.locator('#toast [data-act=toastAct]:has-text("Ångra")').count() and pg.is_visible('#toast'): angra(pg)
                elif k == 'tid': x = [rnd.choice(['a1', 'a3', 'a7', 'f2']), rnd.choice(['2026-10-13', '2026-11-17', '2026-12-08']), rnd.randint(1, 6)]; ev(pg, "([t, d, h]) => { setCell('projF~' + t, d, { hours: h, note: 'x' }); return 1; }", x)
                hist.append([k, x]); n += 1; c = ev(pg, COV)
                m = ev(pg, "() => { const m = pMoney('projF'), cap = pEs('projF').filter(e => e.taskId === 'a7').reduce((s, e) => s + amountOf(e), 0), v = canon(migrate(JSON.parse(JSON.stringify(S))).register) === canon(S.register), j = canon(bookJoin(bookSplit(S), me())) === canon(S); return [cap <= 10000.01, v, j]; }")
                if c or m != [True, True, True] or pg.fel: bad.append([frö, hist, c, m, pg.fel[:1]]); break
            pg.context.close()
        ok(not bad, f'{n} slumpade steg: varje timme och belopp i högst en rapport, som stämmer med låsningen {json.dumps(bad[:1], ensure_ascii=False)[:1500] if bad else ""}'); br.close()
    S.stop()

def synk():
    S = Server()
    with sync_playwright() as p:
        br = p.chromium.launch(); A = enhet(br, S, BOK); registrera(A, S.kod(), 'fast@example.se'); B = enhet(br, S); logga_in(B, 'fast@example.se')
        NY = "(n) => { ataDlg('projF'); document.querySelector('#atName').value = n; document.querySelector('#ataForm button[type=submit]').click(); return proj('projF').tasks.at(-1).name; }"
        nat(A, False); nat(B, False); a = ev(A, NY, 'Från A'); b = ev(B, NY, 'Från B'); b2 = ev(B, NY, 'Från B igen'); ok([a, b, b2] == ['ÄTA 8 – Från A', 'ÄTA 8 – Från B', 'ÄTA 9 – Från B igen'], 'samma nummer på två enheter utan nät')
        ev(B, "() => { setCell(proj('projF').tasks.at(-2).id && 'projF~' + proj('projF').tasks.at(-2).id, '2026-12-09', { hours: 2, note: 'B' }); return 1; }")
        nat(A, True); synka(A); nat(B, True); synka(B); B.wait_for_timeout(1500); t = B.inner_text('#dlg') if B.is_visible('#dlg') else ''
        ok('ÄTA 8' in t and 'ÄTA 10 – Från B' in t and 'Vilken' not in t, f'den osynkade får nästa lediga, och det sägs ({t[:260]!r})'); B.click('#dlg [data-act=renumOk]'); synka(B); synka(A); A.wait_for_timeout(800)
        L = "() => proj('projF').tasks.filter(t => t.ata).map(t => t.name).slice(-3).sort().concat(String(proj('projF').ataSeq))"; ok(ev(A, L) == ev(B, L) and ev(A, L)[-1] == '10' and len(set(ev(A, L))) == 4, f'samma nummer på båda enheterna ({ev(A, L)})')
        ok(ev(A, "() => pEs('projF').filter(e => e.date === '2026-12-09').map(e => taskOf(proj('projF'), e.taskId).name)") == ['ÄTA 10 – Från B'], 'tiden följer sin ÄTA')
        ok(not A.fel and not B.fel if hasattr(A, 'fel') else True, 'inga skriptfel'); br.close()
    S.stop()

vill = sys.argv[1:] or ['lokalt', 'slump', 'synk']
if 'lokalt' in vill: lokalt()
if 'slump' in vill: slump()
if 'synk' in vill: synk()
n = len(fel)
print('\nAllt gick igenom.' if not n else f'\n{n} fel.'); sys.exit(1 if n else 0)
