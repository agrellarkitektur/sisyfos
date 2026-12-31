# Tidfull

Tidrapport och projektdagbok för en- och fåmansföretag. Körs i webbläsaren, även utan nät – inget konto behövs, ingen AI, ingen spårning. Vill du nå boken från flera enheter kan den sparas krypterad på webben, utan att servern kan läsa den.

## Om Tidfull

<!--
  OM TIDFULL – skriv själv utifrån stödorden och ta sedan bort kommentaren:
  · tidrapport + projektdagbok, en- och fåmansföretag
  · kunder, projekt, tid per dag med anteckning
  · helt lokal: ingen server, inget konto, inget moln, ingen AI, ingen spårning
  · valfritt: krypterad lagring på webben för flera enheter – servern kan inte läsa boken
  · inte bokföring/fakturering – PDF-underlag till egna system
  · löpande mot budget, påminnelser 50/75/90 %, öppet vs hanterat
  · smartshell: tid, kommandon och frågor på en rad, överst på alla sidor (nytt i 0.9)
  · dag-, vecka- och månadsvy, mobil
  · fungerar utan nät, kan installeras som app (nytt i 0.7)
  · boken skyddas: ögonblicksbilder, påminnelse om kopia, autospar till mapp (nytt i 0.7)
  · alfa, synpunkter välkomna
  · namnet: Tidfull (hette Sisyfos till 0.21.0 – stenen i loggan är kvar)
-->

## Prova

Öppna **https://tidfull.se/**. Appen hette **Sisyfos** fram till 0.21.0 och låg på agrellarkitektur.se/sisyfos/, som nu skickar hit (se *Flytten* nedan). Första gången väljer du hur du börjar: *Jag har ett konto* (logga in), *Jag har en inbjudningskod* (skapa ett konto i tre steg) eller *Prova utan konto* (boken sparas bara på enheten). En bok som fil importerar du med länken under valen. Vill du bara se hur det fungerar öppnar *Se hur det ser ut* exempelboken i ett eget fönster – där sparas ingenting, och den blandas aldrig ihop med din egen bok (också i menyn *Sisyfos*).

I tidboken finns vyerna Månad, Vecka och Dag. I **månadsvyn** markerar du ett projekt genom att klicka på dess rad under kalendern (raden öppnar också smartmenyn med dagbok och hantering); projektets uppgifter fälls ut och kan markeras för sig, och *+ Projekt eller uppgift* markerar ett projekt utan tid i månaden. Klickar du sedan på en dag öppnas samma smartmeny som i veckan – timmar, snabbval och anteckning, med uppgifterna som knappar.

I **veckovyn** kan en ruta med tid **dras till en annan dag** i samma rad (på telefon: långt tryck, sedan dra). Finns det redan tid i samma projekt och uppgift den dagen läggs timmarna ihop och anteckningarna efter varandra. Håll kvar nära veckans början eller slut så byter veckan, så att tiden kan flyttas till en annan vecka. Låsta dagar (avcheckade, signerade eller hanterade) tar inte emot tid; *Ångra* i beskedet flyttar tillbaka.

Tidfull är en **alfaversion**. Den fungerar, men ändras fortfarande. Skapa ett konto, eller spara en säkerhetskopia av boken regelbundet (menyn *Tidfull → Säkerhetskopia …*).

## Smartshell

Fältet överst på alla sidor – tryck **Enter** när inget annat har fokus så hamnar markören där. Raden under fältet säger vad Enter gör innan något händer, och nästan allt kan ångras direkt efteråt. Klicka i fältet (eller skriv `?`) för hela förteckningen.

| Skriv | Gör |
|---|---|
| `3,5 strand ritade fasad` · `tor 8 strand` · `3 strand tor möte` · `v43 fl` | tid – timmarna först, sedan projekt och anteckning; dagen före timmarna eller direkt efter projektet |
| `v43` · `okt` · `idag` | går dit i tidboken |
| `ch` · `ch v43` · `öppna v43` · `sign v43` | checkar av, öppnar, signerar (bekräfta med `sign` eller `ok` + Enter, Esc avbryter); `öppna` på en signerad vecka låser upp den (administratören, bekräfta med `ok`) |
| `db strand` · `db okt strand` · `db ner okt strand` | visar eller laddar ner projektdagboken – med bara projektet all ohanterad tid |
| `pers fv` · `översikt 2025` | personsammanställning, månadsöversikt |
| `fakt strand` · `fakt kund smeden` · `fakt ner fm strand` · `fakt csv öppet strand` | visar eller laddar ner fakturaunderlaget (PDF eller CSV) |
| `hant fm strand` · `hant 1/10-15/10 strand` · `häv okt strand` | markerar en period som hanterad och låser, eller häver |
| `dag tor studieresa Sthlm` · `dag bort tor` | dagsanteckning – en kort text för hela dagen |
| `kost strand kartunderlag 1500` · `kost strand tor plottning 6 st à 85` · `kost strand underkonsult 12000 10 %` | kostnad på en dag – belopp, antal × à-pris, påslag sist (0.20.0) |
| `förk dbn = db ner` · `förk bort dbn` | egna kommandon: `dbn okt strand` blir `db ner okt strand` |
| `proj strand` · `proj Kv. Lärkan 2 100000 Diamanten` · `proj Tennis 100k 850` · `proj Golf 850/h` | öppnar eller skapar projekt (budget, timpris och kund valfritt – ett tal direkt efter budgeten är timpriset) |
| `kund Diamanten Bygg` · `uppg strand Bygglov` · `ant strand …` · `budget strand 180k` · `avsluta strand` | kunder, uppgifter, anteckningar, budget, status |
| `? strand` · `? öppet` · `? saldo` · `? v43` | frågor – svaret visas i panelen |

Perioder: `idag`, `tor`, `mån-fre`, `15/10-22/10`, `v40-43`, `fv` (förra veckan), `okt`, `sept-okt`, `fm` (förra månaden), `sept-`, `2026`, `öppet`. Ett projekt anges med ett ord ur namnet, numret eller en egen förkortning; namn med siffror kan skrivas inom citattecken.

## Enkelt läge

För dig som fakturerar din egen tid – till exempel konsult med eget bolag. Väljs i guiden för ny bok eller under *Inställningar → Läge*, och kan bytas när som helst utan att något försvinner.

- **Projekt med timpris och budget.** Timpriset anges direkt på projektet; tomt = ditt vanliga pris. Interna projekt (administration och liknande) finns kvar.
- **Kunden är fri text** (0.25.1): fältet *Kund* i Nytt projekt och Redigera projekt är frivilligt och står på underlaget. Texten sparas som en kund i boken, så att den finns kvar i fullständigt läge.
- **Inga kundsidor, ingen normtid, inget kompsaldo, ingen semester eller frånvaro.** Det som döljs ligger kvar i boken och syns igen i fullständigt läge.
- **En rapport: Fakturaunderlag** (hette *Öppen tid* före 0.25.1) – timmar och belopp som inte är hanterade, för alla projekt eller ett projekt, till och med vald månad. Med eller utan dagboksrader, som PDF eller CSV, och med *Markera som hanterat* när fakturan är skickad. Det som markerats finns under **Historik**.

## Timpriser

Timpriset kan sättas på fem nivåer. Det mest specifika gäller:

1. **Uppgiften** – ett pris för alla roller, t.ex. restid (*Redigera projekt → Uppgifter*).
2. **Du i projektet** – ditt pris i en roll (i enkelt läge projektets timpris).
3. **Projektet** – pris per roll.
4. **Kunden** – pris per roll för alla kundens projekt, t.ex. ett ramavtal (*Redigera kund → Timpriser för kunden*).
5. **Boken** – rollens centrala pris (*Inställningar → Roller och timpriser*).

Tomt fält = nästa nivå. **Varje pris gäller från ett datum.** När du ändrar ett pris väljer du *från* ett datum (i dag som standard) eller *från början*. Priset blir då en prislista – tid som skrivs in i efterhand för en tidigare dag får priset som gällde den dagen. Prislistan visas under priserna och på projektsidan.

**Rapporterad tid följer prislistan.** Varje tidpost sparar sitt pris. När ett pris ändras får de egna tidposter som omfattas det nya priset från datumet – också poster som redan hade ett annat pris, om du skriver priset igen eller väljer ett tidigare datum. **Innan ändringen sparas** visar Tidfull dialogen *Så påverkas summan* – oavsett varifrån priset ändras: rapporterade timmar och belopp före och efter per projekt och uppgift, skillnaden och budgetens nya procent. Finns det tid i avcheckade veckor väljer du där om de ska få det nya priset eller ha kvar sina gamla. *Avbryt* lämnar allt som det var. Signerad tid behåller sitt pris (lås upp veckan först om den ska räknas om), och hanterad och fakturerad tid räknas aldrig om. Beskedet säger hur många tidposter som fick det nya priset, och *Ångra* lägger tillbaka både priset och posterna. Kommer ändringen från en annan enhet eller från organisationens admin räknas den här enhetens olåsta tid om vid synken. **Med flera personer** tar dialogen med medarbetarnas tid också; admin godkänner där (också för avcheckad tid), och medarbetarens app räknar om hennes egen tid vid nästa synk – admin skriver aldrig i någon annans tid.

## Fast pris, betalplan och ÄTA (0.23.0–0.24.0)

Varje projekt har en **prisform**: *Löpande*, *Löpande mot budget* eller *Fast pris*. Den väljs i Nytt projekt och Redigera projekt, i båda lägena.

- **Fast pris:** beloppet anges exkl. moms och projektets vanliga uppgifter ingår. Timpriset är måttstocken: projektsidan visar nedlagt mot fastpriset och det faktiska timpriset (fastpriset delat med nedlagda timmar), och varningarna vid 90 och 100 % gäller fastpriset. *Öppet* räknar aldrig med tid inom fastpriset.
- **Betalplan** (0.24.0) på projektsidan delar upp fastpriset i skeden, i procent eller kronor. Procent avrundas till hela kronor, och ett skede med tom andel (annars det sista som inte är fakturerat) tar resten, så att summan alltid är exakt fastpriset. Ett skede som markeras **Klart** är öppet tills det står i en hanterad rapport eller utfärdad faktura. Ändras fastpriset räknas bara det som inte är fakturerat om.
- **Delbetalning, slutbetalning eller fast pris** (0.25.1): en del där mer återstår kallas *delbetalning*, det sista efter tidigare delar *slutbetalning*, och hela beloppet på en gång bara *Fast pris* – i underlaget, projektdagboken, CSV:en, fakturan och historiken.
- **ÄTA** (ändringar, tillägg och avgående arbeten) läggs till med **+ ÄTA** på projektsidan eller i projektväljaren, och fungerar i alla kundprojekt. Varje ÄTA är en egen uppgift med löpnummer; numret återanvänds aldrig.

| Ersättning | Så räknas den |
|---|---|
| Löpande | timmar × timpris när den är godkänd, högst till ett tak om det finns ett |
| Fast belopp | hela beloppet i nästa underlag efter att den godkänts; minus för avgående arbete |
| Ingår i fastpriset | räknas mot fastpriset men går att följa för sig |

- **Ej godkänd** ÄTA tar emot tid och kostnader men står för sig i underlaget (*Väntar på godkännande*) och räknas inte i summan. Hanteras perioden låses allt utom den. När den godkänns kommer tiden med i nästa underlag, en gång.
- **Avböjd** ÄTA tar inte emot ny tid. Redan skriven tid räknas mot fastpriset, eller faktureras inte om projektet är löpande.
- Budgeten i ett löpande projekt påverkas inte av ÄTA.
- När en ÄTA har hanterad tid eller ett fakturerat belopp är ersättning och status låsta tills rapporten hävs.
- **Underlaget** visar klara skeden med belopp och vad som är kvar av fastpriset. *+ Delbetalning* fakturerar en del utan plan. Timmarna inom fastpriset är dolda för kunden men låses med underlaget; *Innehåll → Visa timmar inom fast pris* tar med dem utan belopp.
- **ÄTA-lista (PDF)** på projektsidan sammanställer alla ÄTA med ersättning, status och belopp.
- I smartshell pekar `3 strand äta 2` ut ÄTA 2.

## Avcheckning och signering

När veckans tid är klar **checkar du av veckan** – rutorna låses tills du öppnar den igen. Avcheckade veckor räcker för att hantera och fakturera tiden.

**Avcheckningen är ett val** (0.19.0, *Inställningar → Avcheckning och signering → Checka av veckorna*). Den är **av som standard när du är ensam i boken** och på med flera personer. Den passar när du arbetar en fast vecka, på heltid eller deltid. Avstängd finns ingen knapp för veckan och `ch` i smartshell säger ifrån – tiden låses i stället när den **markeras som hanterad** i rapportflödet, och en avslutad månad är redo att hanteras utan avcheckning. Hanterad tid syns alltid i tidboken: ett grönt hänglås i rutans vänstra kant i vecko- och dagvyn (0.20.3; tidigare en grön prick) och ett grönt streck under dagen i månadsvyn. Tid **utan anteckning** är uttonad – svagare fyllning, gråare siffror och streckad kant – och har en orange ring i hörnet. Veckor som checkats av tidigare låser inte medan avcheckningen är av, men gäller igen om den slås på.

**Signering** är administratörens slutliga markering och kräver avcheckning. Den är **av som standard när du är ensam i boken** och slås på under *Inställningar → Avcheckning och signering* (med flera personer är den på). En signerad vecka är låst; **administratören kan låsa upp den** igen (veckans status → *Lås upp veckan …*, eller `öppna v43` i smartshell) – då är veckan öppen och tiden kan rättas. Tid som är hanterad eller fakturerad förblir låst.

### Flera personer (0.18.0)

- **Vems tidbok:** administratören väljer med knappen *Din tid* ovanför veckan vems tidbok som visas. Menyn visar vilka veckor varje person inte har checkat av (de senaste tolv veckorna). En annans tidbok är skrivskyddad – var och en skriver sin egen tid.
- **Åt andra:** i en medarbetares tidbok öppnar admin en avcheckad vecka (*Öppna åt Anna*), signerar den eller låser upp en signerad vecka. Markeringen ligger i personens kort; checkar personen av igen gäller det på nytt. Smartshell: `sign v43 Anna`, `öppna v40-42 Anna Berg`.
- **Personkortet** – anställning, saldo och semester – ändrar admin i personens tidbok. Medarbetaren ser det men ändrar det inte.
- **Timpris för en person:** `proj Tennishallen 100k Anna 850` (nytt projekt) eller `proj strand Anna 1100` (befintligt, från i dag).
- **Projektsidans Medarbetare** visar varje person med pris, timmar, öppet och veckor som inte är avcheckade, med genväg till tidboken. Personsammanställningen har ett val av person.

## Fakturaunderlag

Tidfull gör alltid ett **underlag** att föra in i bokföringsprogrammet: *Rapporter → Fakturaunderlag*, knappen *Fakturaunderlag* på kundsidan eller *Rapporter* på projektsidan. Riktiga fakturor är ett tillägg som slås på särskilt – se *Fakturor* nedan.

- Underlaget tar med **öppen debiterbar tid** för en kund (alla projekt) eller ett projekt i perioden **Från – Till** (pilarna går en hel månad i taget) – som standard även äldre öppen tid. Hanterad tid ingår inte, men kan visas – se *Innehåll* nedan.
- **Rapportförslagen** under reglagen (0.20.2) har en knapp per projekt med öppen tid i båda lägena (0.22.0; hela kunden väljs i listan) och ger all öppen tid **till och med i dag**, oavsett vad perioden står på, och underlaget säger dagen (*10 aug 2026 – 23 nov 2026*), inte månaden.
- Tiden summeras per projekt, uppgift, roll och timpris, med summa exkl. moms, moms och summa inkl. moms. Kundens fakturaadress, org.nr och referens står med.
- **PDF** att läsa eller bifoga och **CSV** (semikolon, decimalkomma, UTF-8) att öppna i Excel eller föra in i bokföringsprogrammet. Projektdagboken är specifikationen.
- **Bara tid med timmar** blir rader (0.20.3): har timmarna i en ruta tömts men anteckningen står kvar ligger anteckningen kvar i boken (och syns i den utfällda dagboken), men projektdagboken får ingen rad med 0,0.
- **Loggan** (0.20.3): en PNG med genomskinlig botten visas utan vit ruta i rapporterna på skärmen, och en svart eller grå logga inverteras i mörkt läge så att den syns. PDF:erna och fakturorna använder som förut loggan på vit botten. En logga som valts före 0.20.3 behöver väljas igen för att få detta.
- **Dagboksrader** (valet *Dagboksrader med datum och anteckning*) kan ställas upp **en rad per tidpost** eller **per dag och vecka** (0.19.0) – se *Per dag och vecka* nedan.
- **Markera som hanterat** låser tiden i underlaget per projekt – från den äldsta öppna tiden som ingår till periodens slut – så att den inte kommer med nästa gång. Det som redan är hanterat rörs inte. Rapporten sparas i historiken.

### Per dag och vecka (0.19.0)

Projektdagboken (*Uppställning*) och fakturaunderlagets dagboksrader kan visas **per dag och vecka** i stället för per uppgift eller tidpost: en rad per dag – flera uppgifter samma dag står på samma rad, med uppgiftens namn före anteckningen – och efter varje kalendervecka en rad med veckans timmar och belopp. Med **Visa veckor utan tid** står också veckor i perioden utan rapporterad tid med, som *Vecka 44 · 26 okt – 1 nov – ingen rapporterad tid*. Sammanställningen och summorna är desamma som i den vanliga uppställningen. Gäller skärmen och PDF:en (CSV:en har en rad per uppgift och pris som förut). Veckans summarad har ett streck ovanför och en tom rad efter (0.19.1).

### Utan belopp och egna rader (0.19.1)

- **Visa belopp** under *Innehåll* i fakturaunderlaget: av ger ett underlag med bara timmar – inga belopp, à-priser eller moms, och rubriken *Öppen tid*. Projektdagboken har samma val under *Belopp → Visa inte belopp*. CSV:en har alltid beloppen.
- **Egna rader** – t.ex. *Underkonsult, se separat dagbok* – läggs till med *+ Egen rad* ovanför förhandsvisningen: beskrivning, timmar och timpris (självkostnad) eller ett belopp direkt, och påslag i procent (0 % går bra). Totalt = belopp × (1 + påslag). Raderna står i en egen tabell och ingår i summan (och momsen) i projektdagboken och fakturaunderlaget, på skärmen, i PDF:en och i CSV:en. De gäller projektet (projektdagboken) eller urvalet (fakturaunderlaget), och påverkar inte budget eller fakturor. De finns kvar tills appen laddas om, eller tills rapporten markeras som hanterad – då **sparas de med rapporten i historiken** (0.22.0) och tas bort från underlaget, så att de inte kommer med på nästa.

### Innehåll och hanterad tid i underlaget (0.22.0)

Reglagen är en rad: projekt, period och **Innehåll ▾**, som visar läget kort (*Dagbok, belopp*) och öppnar en meny med resten. Menyn står kvar medan man kryssar och stängs med Esc eller ett klick utanför; på telefon är den en panel nedifrån. Precis ovanför förhandsvisningen ligger *+ Egen rad*, *PDF*, *CSV*, *Skapa faktura* och *Markera som hanterat*, och raden står kvar när man rullar (på telefon nertill). Projektdagboken har samma uppställning, med belopp, budgetläge och *Per dag och vecka* i menyn.

- **Tid: Öppen · Hanterad · Båda.** *Hanterad* visar samma rader som för öppen tid – datum, uppgift, anteckning, timmar och belopp – grupperade per rapport, med länk till rapporten. Med *Båda* står den hanterade tiden för sig och dämpad. **Bara öppen tid räknas i *Att fakturera*.** PDF:en har en rubrik och CSV:en en kolumn *Status* som säger vad som redan är hanterat. Finns ingen öppen tid visar knappen *Visa dem* den hanterade.
- **Summering av tidigare hanterat** (hette *Hanterat före och med detta underlag* före 0.22.0) ger en tabell per projekt med det som redan är hanterat (fakturerat) – tid och kostnader –, det här underlaget och totalt, och mot budgeten när projektet har en (inte för medarbetare). Egna rader står på en egen rad. Belopp exkl. moms. Tabellen visas också när det inte finns någon öppen tid.

### Timmar, andel, period och tomma rader (0.25.1)

- **Timmar** under *Innehåll*: *Visa timmar* (förval), *Andel av beloppet, %* eller *Visa inte*. **Andelen är radens del av det här underlagets belopp exkl. moms**, inte av fastpriset, och visar hur fakturan fördelar sig, till exempel material 30 % och arbete 70 %. Det är hela procent som tillsammans alltid blir 100; de rader som har störst rest avrundas uppåt. Avgående ÄTA får en negativ andel. Med *Andel* och *Visa inte* döljs också à-priset på löpande rader och dagboksradernas timmar, annars går timmarna att räkna ut. CSV:en har alltid timmarna.
- **Avser period** under *Innehåll*: egen text i stället för datumen, till exempel *hösten 2026*. Ändrar bara texten på papperet och på fakturan, aldrig vilken tid som räknas eller låses.
- **Tomma rader skrivs inte ut**: kund när ingen är vald, timmar när det inte finns några, en tom kolumn *Roll* och *Kvar av fastpriset* när det är 0 kr. I fullständigt läge påminner en rad ovanför papperet om att kund saknas, med *Välj kund*.
- **Utanför perioden:** ett klart skede eller en godkänd ÄTA vars dag ligger utanför Från – Till nämns ovanför papperet, med *Ta med*. Perioden och tiden som låses ändras inte.
- **Projektets rapporter:** knappen *Rapporter* på projektsidan öppnar projektets underlag med all öppen tid till och med i dag, och flikarna *Projektdagbok* och *Historik* gäller samma projekt. *Alla projekt* går till den vanliga vyn.

### Historik (0.22.0)

När ett underlag eller en projektdagbok markeras som hanterad, eller en faktura utfärdas, sparas rapporten under *Rapporter → Historik*: datum, projekt, period, timmar och belopp, med sökning och projektfilter. Därifrån går den att öppna, ladda ner som PDF (och CSV för underlag) och häva. Tidbokens panel visar för en låst ruta när den hanterades och i vilken rapport, och projektsidan listar rapporterna under *Hanterad tid*.

- **Sparas som ett recept, inte som PDF.** Tiden är låst, så rapporten ritas om ur boken och tar ett par kilobyte. Kundens och företagets uppgifter, projektets och uppgifternas namn, momssatsen, loggan och de egna raderna är frysta och ändras inte om du byter namn eller adress. Innehållet blir detsamma; PDF:ens utseende följer appens version.
- **Hävs hanteringen** sparas raderna i rapporten först. Den ligger kvar som den var, märkt *hävd* eller *delvis hävd*, även om tiden ändras efteråt.
- **Varje dag hör till en rapport** – en ny rapport låser bara de dagar som inte redan var hanterade.
- **Tid som hanterats före 0.22.0** har ingen sparad rapport. Den står som *ingen sparad rapport* och återskapas ur boken när man öppnar den. Egna rader från den tiden finns inte kvar.
- Bara administratören ser historiken; medarbetarnas enheter får den inte.

### Kostnader (0.20.0)

Annat än timmar – kartunderlag, plottning, en underkonsult – läggs på **en dag** i tidboken, så att det kommer med i underlaget av sig själv och inte behöver hållas i minnet till rapporten:

- **Lägg till kostnad …** i rutans smartmeny (veckovyn, dagvyn och månadsvyn), eller `kost strand kartunderlag 1500` i smartshell (`kost strand tor plottning 6 st à 85`, `kost strand underkonsult 12000 10 %`). Utan dag gäller den dagen du står i. Belopp med mellanslag går bra (`kost strand taxi 1 500`, `2 st à 1 200`) – förhandsraden skriver beloppet för sig: *Taxi – 1 500 kr*.
- **Beloppet** skrivs direkt, eller räknas fram ur **antal × à-pris** med en fri enhet (st, kg, m² …). **Påslag** i procent (förval 0 %). Beloppen är exkl. moms och räknas aldrig om.
- Rutan i veckan får ett litet **kr**; kostnaden står under anteckningen i smartmenyn och dagvyn – klicka för att ändra eller ta bort (*Ångra* finns).
- **Fakturaunderlaget** har en tabell *Kostnader* per projekt (datum, beskrivning, antal, à-pris och belopp med påslaget) och raden *Kostnader* i *Att fakturera* – moms på allt. CSV:en har en rad per kostnad (Roll = *Kostnad*). **Fakturautkastet** får en rad per kostnad. **Projektdagboken** har tabellen *Kostnader* och raden i summan.
- Låses som tiden: avcheckad eller signerad vecka och hanterad period. *Markera som hanterat* gäller också projektets kostnader i perioden; hanterade kostnader kommer inte med nästa gång.
- Räknas **inte mot budgeten** (kostnader brukar ligga utöver) och påverkar inte timmar, saldo eller debiteringsgrad.

### Hanterad tid

*Hanterad* betyder avstämd och fakturerad: projektets tid i perioden låses och kan inte ändras förrän markeringen hävs. Från 0.14.0 kan det vara **vilken period som helst** – en månad, två månader, halva oktober eller 28 september – 3 oktober:

- från månadsmenyn (en månad, eller *Hantera en annan period …*), projektdagboken (månad eller egen period), fakturaunderlaget och projektsidan (*Hanterad tid* listar perioderna med *Häv*),
- eller med smartshell: `hant 1/10-15/10 strand`, `hant v40-42 strand`, `hant öppet strand` (all öppen tid till och med förra månaden), `häv okt strand`.

Det som redan är hanterat rörs inte när en längre period markeras, och perioder som ligger kant i kant slås ihop. Att häva en del av en period delar den. Månadsöversikten visar en hel hanterad månad med ett lås och en delvis hanterad med ett ljusare lås.

## Fakturor

Från 0.15.0 kan Tidfull göra **riktiga fakturor** med löpnummer, OCR och betal-QR direkt ur fakturaunderlaget. Det är ett tillägg som är av tills det slås på – i guiden för ny bok (steget *Fakturor*) eller under *Inställningar → Fakturor*. Innan det går att slå på måste villkoren godkännas:

- Varje faktura du utfärdar blir **räkenskapsinformation**. Du ansvarar för att innehållet är rätt och för att fakturorna **sparas i sju år**. Ladda ner arkivet regelbundet – webbläsaren är ingen arkivplats.
- En utfärdad faktura kan **aldrig ändras eller tas bort**. Fel rättas med en kreditfaktura.
- Numren löper i en **obruten serie**. Utfärda bara från en enhet – eller med boken synkad på webben, då delas numret ut först när synken har gått igenom.
- Tidfull är fortfarande **inget bokföringsprogram**. Fakturorna förs in i ditt bokföringsprogram.
- Tidfull är en **alfaversion utan garanti** (GPL). Det här är inte juridisk rådgivning – fråga din redovisningskonsult om något är oklart.

**Uppgifter.** Momsregistreringsnummer (föreslås ur org.nr: SE + org.nr + 01), bankgiro, plusgiro och/eller IBAN med BIC, Swish, betalningsvillkor i dagar, text om dröjsmålsränta, *Godkänd för F-skatt*, text före numret och första nummer, OCR, betal-QR, öresavrundning och en fri text längst ner. Företagets namn, adress och org.nr hämtas från *Inställningar → Företaget*. På kunden anges var den finns (Sverige, ett annat EU-land eller utanför EU), momsnummer och egna betalningsvillkor.

**Så gör man.** *Rapporter → Fakturaunderlag*: välj kund eller projekt och tryck *Skapa faktura* – ett **utkast** med en rad per projekt, uppgift, roll och pris och kundens fakturaadress. Utkastet går att ändra: kund, datum, villkor, referenser, rader (även egna rader, t.ex. utlägg), momssats och meddelande. *Utfärda* ger nästa nummer, fryser fakturan, låser tiden i underlaget (markerar den som hanterad) och laddar ner PDF:en. *Rapporter → Fakturor* listar utkast och utfärdade fakturor, och där finns *Tom faktura* för en faktura utan tid (till exempel fast pris).

**Rättelser.** *Kreditera* utfärdar en kreditfaktura med samma rader och negativa belopp, som hänvisar till originalet – och kan låsa upp tiden så att den kan faktureras på nytt. Häver man hanteringen av tid som ingår i en faktura varnar Tidfull.

**Fakturan.** Innehåller det mervärdesskattelagen kräver av en fullständig faktura: fakturadatum, löpnummer, säljarens momsregistreringsnummer, namn och adress för säljare och köpare, vad som sålts och hur mycket, tidsperioden, belopp exkl. moms, momssats och momsbelopp – och därtill förfallodag, betalningsvillkor, dröjsmålsränta, bankgiro/plusgiro/IBAN, OCR och referenser. Med momssatsen 0 % står *Undantag från momsplikt* på fakturan. Allt som syns på en utfärdad faktura är kopierat in i den (även loggan), så **samma faktura ger alltid samma PDF** – utan utskriftsdatum, med en kontrollsumma (sha256) i sidfoten.

**OCR.** Välj det som står i ditt avtal med banken (Bankgiro Inbetalningar): ingen OCR (betalaren anger fakturanumret), OCR med kontrollsiffra eller OCR med längd- och kontrollsiffra. OCR-numret är fakturanumrets siffror, eventuellt en längdsiffra (antal siffror inklusive längd- och kontrollsiffra, modulo 10), och sist en kontrollsiffra enligt Luhn (modulus 10). Under *Inställningar → Fakturor* går det att kontrollera ett nummer. Bankens kontroll av OCR-nummer kräver ett avtal – utan det fungerar fakturanumret som referens.

**Betal-QR.** En QR-kod med betalningsuppgifterna i formatet för *QR-kod för betalning* (UsingQR: mottagare, org.nr, referens, datum, belopp, bankgiro/plusgiro/IBAN) som många bankappar kan läsa. Prova med din egen bankapp innan du litar på den.

**Numren och synken.** Nästa nummer är det högsta utfärdade plus ett (eller första numret). Med boken på webben synkas den före och efter utfärdandet, och utan nät går det inte att utfärda. Skulle två enheter ändå ge samma nummer samtidigt rättas det när böckerna slås ihop: den som utfärdades senare får nästa lediga nummer och fakturan visar det tidigare numret.

**Arkiv.** *Rapporter → Fakturor → Arkiv* laddar ner en zip per år med alla fakturor som PDF, en CSV-översikt och en JSON-fil med de frysta fakturorna. Spara den med din övriga bokföring. Panelen påminner om år vars arkiv inte är nedladdat.

**Betalningar** (0.15.1). Listan visar om en faktura är obetald, förfallen (och hur många dagar), betald eller krediterad, och filtren *Obetalda* och *Förfallna*. *Betald …* noterar datumet då pengarna kom – med Ångra, och det går att ändra eller ta bort. En kreditfaktura för en faktura som redan var betald visas som *att betala tillbaka* tills den är markerad som återbetald. Panelen visar obetalt och förfallet. Betalningarna ligger bredvid fakturorna (`register.payments`), så de frysta fakturorna och kontrollsummorna ändras inte.

**Kunder utomlands** (0.15.1). En kund i ett **annat EU-land** (ett företag med momsregistreringsnummer) får fakturor med **omvänd betalningsskyldighet**: ingen svensk moms, texten *Omvänd betalningsskyldighet (reverse charge)* och båda momsnumren. Försäljningen ska då också redovisas i en periodisk sammanställning till Skatteverket. En kund **utanför EU** får fakturor utan svensk moms med texten att tjänsten är omsatt utanför Sverige. Momsläget väljs av sig självt efter kunden och kan ändras i utkastet. Utländska kunder kan sällan betala till bankgiro – lägg in IBAN och BIC (Tidfull varnar annars), och betal-QR kommer bara med på fakturor med svensk moms. Reglerna för var en tjänst är omsatt har undantag (till exempel tjänster som rör fastigheter, som räknas dit fastigheten finns) – fråga din redovisningskonsult om det gäller dig.

**SIE** (0.15.1). *Rapporter → Fakturor → Exportera SIE …* ger en SIE-fil (typ 4I, teckenkodning PC8) med de utfärdade fakturorna – och betalningarna, om du vill – som verifikationer att läsa in i bokföringsprogrammet. En faktura bokförs med kundfordringar i debet och försäljning och utgående moms i kredit (en kreditfaktura tvärtom), en betalning med banken i debet och kundfordringar i kredit. Kontona följer BAS och går att ändra: 1510 kundfordringar, 1930 bank, 3001/3002/3003 försäljning med 25/12/6 % moms och 2611/2621/2631 utgående moms, 3004 momsfri försäljning, 3308 tjänster till annat EU-land, 3305 tjänster utanför EU och 3740 öresavrundning. Verifikationsserien kan anges (tomt = bokföringsprogrammet väljer). Nästa export föreslås börja dagen efter den förra, och Tidfull påminner om perioden överlappar – läs inte in samma verifikationer två gånger.

Kommer senare: påminnelsefaktura, flera momssatser på samma faktura, andra valutor, e-faktura (Peppol) och fakturakommandon i smartshell.

## Dagsanteckning och egna kommandon

- **Dagsanteckning** – en kort text för hela dagen (”studieresa Sthlm”, ”kurs”, ”mässa”) utöver anteckningarna per projekt. Skrivs i dagvyn, i panelen för en dag eller med `dag tor studieresa Sthlm`. Syns i veckans dagrubriker, i månadsvyn och i personsammanställningen. Låses med veckan.
- **Egna kommandon** i smartshell – ett eget ord som betyder ett kommando, med eller utan mer efter: `förk dbn = db ner` gör att `dbn okt strand` laddar ner dagboken. Listas och ändras under *Smartshell och förkortningar …* i Tidfull-menyn (eller `förk`). Följer med boken till dina andra enheter.
- **Utseende** (0.26.0): *Glas* (standard) eller *Klassisk*, under Inställningar → Utseende eller med `glas` och `klassisk` i smartshell. Glas har genomskinliga ytor och en bakgrund som tar färg av de projekt du har mest tid i. Styrkan går att låsa upp (testfunktion; bara 30 % testas). Rapporter, PDF och utskrift är desamma i båda.
- **Inställningar per enhet** – tema och utseende, panelens bredd, kompakt läge, utfällda rader, helgen och listornas filter sparas på varje enhet för sig och synkas inte. Telefonen kan alltså ha mörkt tema och datorn ljust.

Varför ingen riktig faktura? En faktura behöver löpnummer i obruten serie som aldrig återanvänds, kan inte ändras eller tas bort när den är utfärdad (bara krediteras) och ska arkiveras oförändrad. Det kräver ett eget, låst fakturaregister – det kan komma i en senare version.

## Var boken sparas

Sedan 0.21.0 finns två lägen, och statusraden uppe till höger säger vilket: **Sparad i kontot · 09:42** eller **Sparad bara på den här enheten**. Ett klick på den förklarar läget och visar vägen till kontot och säkerhetskopian. Bokmenyn har bara fyra poster för det här: *Konto …*, *Säkerhetskopia …*, *Exportera …* (fakturaunderlag, projektdagbok, SIE och hela boken som text) och *Importera bok …*; att boken sparas i kontot sker av sig självt. Under *Inställningar → Spara boken* kommer läget, *Konto* och *Säkerhetskopia* först – tidigare versioner i kontot, ögonblicksbilder, autospar till mapp, lagringen och krypteringen ligger under *Avancerat*.

- Boken sparas **på din enhet**, i webbläsarens databas (IndexedDB) med en spegel i localStorage. Ingenting skickas någonstans – om du inte skapar ett konto och sparar den krypterad på webben (se nedan).
- Tidfull ber webbläsaren om **beständig lagring**, så att boken inte rensas när utrymmet tryter.
- **Ögonblicksbilder** tas automatiskt före dagens första ändring (14 dagar bakåt) och före stora ändringar som import, ny bok och uppgradering. De kan återställas under *Inställningar → Spara boken → Avancerat*.
- **Säkerhetskopia** (0.21.0, förut *Spara kopia som fil* och *Spara krypterad kopia*): menyn *Tidfull → Säkerhetskopia …* laddar ner hela boken som en fil – vanlig JSON, eller med *Skydda med lösenord* en krypterad kopia (se *Kryptering*). Samma ruta har *Återställ från fil …*. Utan konto påminner Tidfull efter en vecka (kan ändras).
- **Autospar till mapp** (Chrome och Edge på dator): välj en mapp – gärna en som säkerhetskopieras eller ligger i en molnmapp – så skriver Tidfull boken dit vid varje ändring, plus en kopia per dag i undermappen *Säkerhetskopior*.
- Rensar du webbplatsdata för sidan försvinner boken ur webbläsaren. Då behövs en kopia.
- **Ny version** (0.21.3): Tidfull hämtar `sw.js` från samma server vid start, när fönstret får fokus och högst en gång i timmen, och visar en rad när en nyare version finns. *Ladda om* sparar och synkar boken först.

### Slå ihop två bokfiler (0.21.3)

Har du skrivit tid i två kopior av samma bok, till exempel på två datorer som inte synkat, kan de slås ihop: *Importera bok …* och välj filen. Tidfull känner igen att det är samma bok och visar vad som kommer att hända innan något ändras.

- **Tid i båda böckerna.** Rutor som fått olika innehåll listas, och du väljer *Behåll min*, *Behåll filens* eller *Lägg ihop*. Är timmar och anteckning lika föreslås att den ena behålls. Hanterad och signerad tid föreslås stå kvar som den låstes.
- **Allt annat** från båda kommer med. Skiljer sig ett projekt, en kund eller en inställning väljer du vilken bok som gäller.
- **Borttaget kan komma tillbaka.** Finns ingen gemensam synkad version att jämföra med går det inte att se skillnad på det som tagits bort i den ena boken och det som är nytt i den andra. Då behålls det.
- En ögonblicksbild tas före, och *Ångra* finns direkt efteråt. Med konto sparas resultatet i kontot som en vanlig ändring.
- *Ersätt min bok …* i samma ruta gör som före 0.21.3. En annan bok kan bara ersätta. I en organisation går det inte att slå ihop filer.

## Kryptering

Sedan 0.12.0 kan boken sparas som en **krypterad kopia** (`.sisyfos`). Slå på krypteringen med *Skydda med lösenord* under *Säkerhetskopia …* eller under *Inställningar → Spara boken → Avancerat → Kryptering*. Med konto är den alltid på.

- **Två sätt att låsa upp.** Boken krypteras med en slumpad boknyckel (AES-256-GCM i webbläsarens Web Crypto). Boknyckeln låses dels med ditt lösenord (PBKDF2-SHA-256, 600 000 varv, eget salt), dels med en **återställningsnyckel** – 32 tecken som visas en gång och laddas ner som en PDF med QR-kod att skriva ut.
- **Lösenordet sparas ingenstans.** Byter du lösenord eller skapar en ny återställningsnyckel låses bara boknyckeln om; boken krypteras inte om, och gamla kopior öppnas med det som gällde när de sparades.
- **Öppna** en krypterad kopia med *Importera bok* – med lösenordet eller återställningsnyckeln. Krypteringen följer med till den nya enheten. Slås kopian ihop med boken du har öppen (0.21.3) läses bara innehållet, och enhetens egna nycklar och konto står kvar.
- Filen innehåller bara krypterad data plus det som behövs för att låsa upp den (salt, antal varv, de låsta nycklarna). Innehållet packas med gzip före krypteringen.
- Glömmer du både lösenordet och återställningsnyckeln går kopian inte att öppna – inte heller för Agrell Arkitektur.
- Smartshell: `kopia krypt`.

Samma nyckel används när boken sparas krypterad på webben: då lämnar varken lösenordet, boknyckeln eller boken i klartext enheten.

### Boken i delar och en nyckel per person (0.16.0)

Som grund för flera personer i samma bok krypteras boken sedan 0.16.0 i **delar** med en skribent var, och varje person har en **personlig nyckel**. Ensam märks ingen skillnad.

| Del | Innehåll | Skriver | Läser |
|---|---|---|---|
| `reg` – registret | företaget och inställningarna, kunder, roller, projekt (budget och timpriser), personernas namn, roll och offentliga nycklar, hanterade perioder (utan timmar och belopp) | admin | alla |
| `adm` | fakturor, betalningar, timmar och belopp för hanterad tid | admin | admin |
| `card.<person>` – personkortet | anställning, kompsaldo, semester och signerade veckor | admin | personen och admin |
| `log.<person>` – tidloggen | tidposterna och dagsanteckningarna; för den egna personen också bokens inställningar | personen | personen och admin |

- **Personlig nyckel:** ett nyckelpar för kryptering (ECDH P-256) och ett för signering (ECDSA P-256), skapade första gången boken sparas krypterad. De offentliga nycklarna står i registret; de privata ligger i en nyckelring som är låst med boknyckeln och följer med varje krypterad fil – så når du dem från alla dina enheter. Fingeravtrycket visas under *Kryptering*.
- **En del** krypteras med en egen slumpad nyckel (AES-256-GCM, gzip först), som i sin tur låses till varje läsare med en tillfällig ECDH-nyckel och HKDF – ungefär som verktyget *age*. Skribenten signerar delen. När filen öppnas kontrolleras signaturen och att skribenten får skriva delen; en ändrad del upptäcks.
- **Två enheter** som skapar nycklar samtidigt kommer överens: den äldsta nyckeln gäller.
- Filen har version 2 av det krypterade omslaget. Version 1 (0.12.0–0.15.1) öppnas som förut. En äldre app säger att boken kommer från en nyare version.
- Med en organisation på webben (0.16.1, se *Organisationer* nedan) ligger delarna var för sig på servern, och var och en läses bara av dem som står i tabellen.

## Konto (Spara på webben)

Sedan 0.13.0 kan boken sparas **krypterad på servern** där Tidfull ligger, så att du når den från flera enheter – telefonen och datorn. Under *Inställningar → Spara boken → Konto* (före 0.21.0 *Spara på webben*):

- **Skapa konto** – en guide i tre steg (0.20.7): inbjudningskod, e-postadress och vilken bok kontot börjar med (tom, den på enheten eller en fil); lösenordet (låt gärna webbläsaren föreslå och spara det); återställningsnyckeln att spara som PDF, skriva ut eller ta en skärmbild av. Har enheten redan nycklar från en krypterad kopia används samma lösenord och nyckel.
- **Logga in** på en annan enhet med e-postadressen och lösenordet. Boken hämtas och låses upp där. Finns redan en annan bok i webbläsaren frågar Tidfull om den ska ersättas eller slås ihop med boken på webben. Har kontot ingen bok än frågar Tidfull innan enhetens bok läggs in där (0.21.2).
- **Importera bok, återställa en säkerhetskopia eller skapa en ny bok** när du är inloggad gäller också i kontot och på dina andra enheter. Är filen samma bok föreslår Tidfull att slå ihop dem (0.21.3, se *Slå ihop två bokfiler*). När boken ersätts gäller följande: Tidfull visar böckerna bredvid varandra och frågar först, och bytet går att ångra direkt efteråt (0.21.2).
- **Synk.** Varje ändring skickas krypterad några sekunder efter att den sparats, och boken hämtas vid start, när fönstret får fokus och när nätet kommer tillbaka. Utan nät fortsätter du som vanligt; ändringarna skickas när nätet finns. Statusraden uppe till höger visar läget (*Sparad i kontot · 10:42*, *Sparar i kontot …*, *Offline – sparas i kontot när nätet finns*, *Når inte servern* när det finns nät men servern inte svarar, till exempel för att ett webbfilter stoppar den; före 0.21.0 *Synkad 10:42*). Har ändringar inte nått kontot på tre dagar varnar Tidfull och föreslår en säkerhetskopia (0.21.3).
- **Två enheter samtidigt.** Har boken ändrats på båda sedan förra synken slås ändringarna ihop: tidposter, projekt, kunder och anteckningar från båda kommer med. Har samma sak ändrats olika på båda behålls den här enhetens version, och en dialog låter dig välja den andra enhetens i stället. En ögonblicksbild tas före sammanslagningen.
  - Har du skrivit tid i **samma ruta** på två enheter innan de synkat läggs timmarna ihop och anteckningarna efter varandra, som när tid dras till en dag som redan har tid (0.20.1). Summan räknas alltid fram ur posterna, så en senare ändring på en enhet backas inte av en annan (0.21.2).
  - **Tid går före borttagning** (0.20.1): tas ett projekt eller en uppgift bort på en enhet medan en annan har skrivit tid på det, läggs projektet tillbaka vid synken. Går det inte att hämta det ur någon version står tiden på *Återställt projekt* (eller *Borttaget projekt* för en medarbetare, tills admin har synkat) – flytta den därifrån.
  - En ruta som **tömts** på en enhet förblir tom, också om den ändrats på en annan enhet innan synken.
  - Ett timpris som väntar på svar i *Så påverkas summan* skickas inte förrän dialogen är stängd.
- **Tidigare versioner.** Servern sparar de tio senaste versionerna av boken. Under *Tidigare versioner …* kan en äldre version öppnas igen.
- **Gissningar.** Åtta misslyckade inloggningar till ett konto spärrar avsändaren en kvart. Den som gissar från en annan adress låser inte ute kontots ägare förrän ett högre gemensamt tak är nått, och enheter som redan är inloggade påverkas inte (0.21.2).
- **Byt lösenord** under Kryptering byter också inloggningen på webben – med möjlighet att logga ut dina andra enheter. Glömt lösenordet? Byt det med återställningsnyckeln – på en enhet där du är inloggad, eller sedan 0.20.6 direkt i inloggningsrutan (*Glömt lösenordet? Använd återställningsnyckeln*). Det senare kräver att kontot har loggat in någon gång sedan 0.20.1, då servern började spara beviset på boknyckeln, och loggar ut de andra enheterna. Servern kräver det nuvarande lösenordet eller ett bevis på att enheten har låst upp boken – inloggningen ensam räcker inte för att byta (0.20.1). Säger servern att den behöver lösenordet: logga ut och in på enheten och försök igen.
- **Logga ut** den här enheten (boken ligger kvar, eller tas bort tillsammans med ögonblicksbilderna och nycklarna – t.ex. på en lånad dator) och **radera kontot** med allt på servern.
- Smartshell: `synk` synkar nu, `? synk` visar läget, `webb` öppnar inställningarna.

### Organisationer (0.16.1)

En **organisation** är en bok som flera personer delar via servern – ett litet kontor där varje medarbetare rapporterar sin tid i samma bok. Den som gör boken till en organisation blir dess **admin**.

1. **Gör boken till en organisation.** Under *Konto → Organisation* med en kod från den som driver servern (under testet: en kod per organisation). Boken flyttar från ditt konto till organisationen; dina andra enheter följer med vid nästa synk.
2. **Bjud in en medarbetare.** *Bjud in en medarbetare …* lägger in personen i boken (namn, roll, anställningsform) och ger en kod som gäller en gång i 30 dagar. Skicka den själv – servern skickar ingen e-post. Upp till 10 personer, admin inräknad.
3. **Medarbetaren går med.** Med *Skapa konto* och koden – eller *Gå med i en organisation …* med ett konto som redan finns. Medarbetaren får en personlig nyckel och väntar tills admin har tagit in henne eller honom.
4. **Admin tar in personen.** När medarbetaren har gått med visar *Organisation* personen med *Ta in i boken …* och nyckelns fingeravtryck – jämför gärna med fingeravtrycket under *Kryptering* på personens enhet. Fingeravtrycket räknas fram ur nyckeln på admins enhet; stämmer det inte med det servern skickar tas personen inte in (0.20.1). Därefter krypteras registret, personens kort och tidlogg också till personen, och medarbetaren ser boken.

Vad var och en ser och gör:

- **Medarbetaren** ser projekten, kunderna och timpriserna (registret), sitt eget personkort och sin egen tid – inte kollegornas tid, budgetens förbrukning eller fakturorna. Medarbetaren skriver bara sin tidlogg och sina inställningar.
- **Admin** ser allt, skriver registret, fakturorna och personkorten (där signerade och öppnade veckor och godkända omräkningar ligger) och kan öppna, signera och låsa upp veckor – men inte ändra någon annans tid. Admin förvaltar en persons tidlogg bara tills personen själv har börjat rapportera.
- **Servern** sparar varje del för sig och kontrollerar att rätt person skriver den: registret, fakturorna och korten bara admin, en tidlogg bara personen själv. Den ser vem som skrev en del och till vilka den är krypterad, men inte innehållet.
- **Registrets nyckel fästs på enheten** första gången boken hämtas. Skulle registret plötsligt vara signerat med en annan nyckel stoppas synken.
- **Ta bort en medarbetare:** personen når inte boken längre, och admins enhet krypterar om delarna utan henne eller honom. Tiden ligger kvar i boken.
- **Radera kontot** som medarbetare = gå ur organisationen; som admin tas organisationen bort, också för medarbetarna (som behåller sina konton).
- Servern sparar inga tidigare versioner av en organisations bok än – ögonblicksbilderna på varje enhet finns kvar.
- **Medarbetarens gränssnitt** (0.18.0): det hon eller han inte skriver syns men går inte att ändra – nytt projekt, redigera projekt och kunder, budget, hantering, roller och timpriser, bokens inställningar. Budgetens förbrukning visas bara för admin.
- **Admin i en medarbetares tidbok** (0.18.0): se *Avcheckning och signering → Flera personer*.

**Vad servern ser.** E-postadressen, när kontot skapades, vilka enheter som är inloggade och när de senast användes, och den krypterade boken med storlek och tidpunkter. Lösenordet lämnar aldrig enheten: ur det räknas 512 bitar fram med PBKDF2 – de första 256 låser upp boknyckeln, de sista 256 blir inloggningen, och servern sparar bara ett hashvärde (`password_hash`) av dem. Appen räknar med minst 600 000 varv och vägrar logga in om servern begär färre (0.20.1); en krypterad fil öppnas med minst 100 000. Sedan 0.20.1 sparar servern också ett hashvärde av ett *bevis* som räknas ur boknyckeln med HKDF – det används bara för att byta lösenord med återställningsnyckeln och avslöjar inte nyckeln. Utan lösenordet eller återställningsnyckeln kan ingen läsa boken, inte heller den som driver servern.

**Ett ärligt förbehåll.** Krypteringen görs av appen, och appen hämtas från samma server. Den som kontrollerar servern skulle i teorin kunna byta ut appen. Tidfull är öppen källkod och läggs bara ut på agrellarkitektur.se från det här repot via GitHub Actions; en installerad app minskar risken ytterligare.

### Servern

`api.php` är hela servern: PHP 8 utan databas, med JSON-filer och fillås. Den lägger sina data i mappen som står under `data` i `api-config.php` (0.20.4), annars i mappen `sisyfos-data` två nivåer ovanför sig själv – utanför webbroten hos de flesta webbhotell – och sist i `data/` bredvid sig, spärrad med `.htaccess`. Det sista läget används bara när servern är Apache (eller LiteSpeed), eftersom andra servrar – till exempel Caddy – inte läser `.htaccess`. Kontots mapp får ett namn som inte går att gissa (HMAC av e-postadressen). Inga cookies, inga anrop från andra webbplatser (bara samma ursprung), och inget innehåll loggas. Gränser: 10 MB per bok, 20 MB per konto inklusive tidigare versioner, 10 personer och 50 MB per organisation, inloggningen gäller 90 dagar från senaste användning, och upprepade felaktiga inloggningar bromsas. Registreringen prövar inbjudningskoden innan den säger något om e-postadressen, så utan giltig kod går det inte att ta reda på om en adress har konto (0.20.1). En organisation ligger i `org/<id>/`: `org.json` (namn, medlemmarnas e-post, roller och offentliga nycklar, delarnas version, skribent och storlek), en fil per del (`p-reg.json` …) och ett omslag per konto (valvet och den låsta nyckelringen).

**Administratör.** Med adminnyckeln skapar du inbjudningskoder – för ett konto eller för en organisation – och ser konton och organisationer och tar bort konton – i appen via länken *Administrera servern …* eller `webb admin` i smartshell. Nyckeln sparas aldrig i appen; servern har bara dess sha256 i `api-config.php`.

### Egen server

Vill du ha boken på ditt eget webbhotell: lägg Tidfull med `api.php` i en mapp där (PHP 8.1 eller senare, https), och skapa `api-config.php` bredvid:

```php
<?php return ['admin' => '<sha256 av din adminnyckel>'];
```

På en egen server (inte ett webbhotell) anger du datamappen, utanför webbroten och skrivbar för PHP:

```php
<?php return ['admin' => '<sha256 av din adminnyckel>', 'data' => '/srv/apps/data/sisyfos'];
```

Synpunkterna går till adressen i `feedback-config.php` bredvid `feedback.php` (som i de andra apparna); saknas filen används adressen i skriptet. Öppna `feedback.php` i webbläsaren för att se vilken som gäller:

```php
<?php return ['to' => 'du@dindomän.se', 'from' => 'noreply@dindomän.se'];
```

Öppna Tidfull från den adressen – appen använder alltid `api.php` i samma mapp. Kontrollera med `api.php?a=status` att `storage` är `outside`; är den `inside`, se till att `data/` inte går att läsa från webben.

### Flytten till tidfull.se (0.20.5)

Sisyfos låg först på webbhotellet (agrellarkitektur.se/sisyfos/, Loopia) och ligger nu på en egen server hos one.com, **https://tidfull.se/**. Flytten var först planerad till sisyfos.danaid.cloud med en fil per bok (0.20.4), men blev i stället att hela serverns datamapp flyttades. Därför följde konton, böcker och organisationer med: logga in med samma e-post och lösenord som förut. Tema, panel och hemskärmsappen ställs in igen på den nya adressen.

## Data och integritet

Samma text finns i appen under *Tidfull-menyn → Data och integritet*.

**Vad boken innehåller.** Företagets uppgifter och logga. Kunder: namn, organisations- eller personnummer, referens, kontaktperson, e-post, telefon, adresser, timpriser och anteckningar. Projekt: namn, nummer, fastighetsbeteckning, budget eller fast pris, timpriser, uppgifter, ÄTA (med vem som godkänt dem och när) och anteckningar. Tid: datum, timmar, pris och anteckning för varje tidpost, dagsanteckningar, med historik över ändringar, avcheckning och signering (och vilka veckor och prisändringar administratören har öppnat respektive godkänt åt en medarbetare); varje ändring märks med ett slumpat id för enheten den gjordes på (inget om själva enheten). Inställningar för boken, till exempel egna kommandon – det som bara gäller skärmen (tema, panelbredd, kompakt läge, utfällda rader, listfilter) sparas på varje enhet för sig och följer inte med boken. Om dig: namn, initialer, roll och timpris – i fullständigt läge även anställningsform, normtid, kompsaldo och semester. Med fakturor påslagna: fakturorna (köparens namn, adress, org.nr och referens, rader och belopp) och när de betalades, dina betalningsuppgifter (bankgiro, plusgiro, IBAN, Swish) och momsregistreringsnummer, och när villkoren godkändes. Personnummer, kontaktpersoner och anteckningar om människor är personuppgifter.

**Var den sparas.** I webbläsaren på enheten, tillsammans med automatiska ögonblicksbilder (se ovan). **Med konto på webben** dessutom krypterad på servern där Tidfull ligger (tidfull.se, en egen server som Agrell Arkitektur hyr hos one.com, i ett datacenter i EU; tidigare agrellarkitektur.se, ett webbhotell hos Loopia i Sverige – appen säger vilken): e-postadressen, när kontot skapades, inloggade enheter och när de senast användes, och den krypterade boken med de tio senaste versionerna, deras storlek och tidpunkter. Lösenordet, boknyckeln och innehållet lämnar aldrig enheten okrypterade, och kontot med allt på servern kan raderas när du vill – på tidfull.se finns det raderade kvar i säkerhetskopiorna i högst 30 dagar och försvinner sedan helt. **Säkerhetskopia utanför servern** (tidfull.se, sedan 30 december 2026): varje natt sparas en krypterad säkerhetskopia hos Hetzner Online GmbH i Falkenstein, Tyskland, som också är vårt underbiträde. Den innehåller allt Tidfull sparar på servern: e-postadresser, hashvärden för inloggningen, enhetslistor, uppgifterna om organisationer och de krypterade böckerna. Kopian krypteras innan den lämnar servern, så Hetzner kan inte läsa den. Kopiorna raderas inom 30 dagar, och ett raderat konto försvinner ur dem inom samma tid. Krypteringen görs av appen, som hämtas från samma server – se förbehållet under *Spara på webben*. Filer du själv sparar – kopior, autospar till mapp, PDF och CSV – är vanliga, okrypterade filer. Krypterade kopior (`.sisyfos`) kan bara öppnas med ditt lösenord eller din utskrivna återställningsnyckel; glömmer du båda går de inte att öppna, inte heller för oss. Sedan 0.16.0 krypteras boken i delar och du har en personlig nyckel, vars privata del bara finns låst i dina krypterade filer. **I en organisation** (0.16.1) ligger delarna var för sig på servern, krypterade till dem som får läsa dem; servern ser organisationens namn, medlemmarnas e-postadresser, roller och offentliga nycklar, vem som skrev varje del och till vilka den är krypterad – inte innehållet. En medarbetares tid läses bara av personen och admin, fakturorna bara av admin. Ingen annan kan läsa boken, inte heller Agrell Arkitektur, och därför kan ingen heller återställa den åt dig.

**Vad som skickas över nätet.** Appen hämtas från adressen du öppnar den på, och servern för som alla webbservrar tekniska loggar över anrop (IP-adress, tidpunkt, vilken fil) – inget ur boken följer med. Synpunkter skickas bara när du trycker på Skicka: det du skrivit, din e-postadress om du anger den och, om du vill, version och skärmstorlek. `feedback.php` skickar det vidare som e-post och sparar ingenting. Med konto på webben: den krypterade boken när den ändras, e-postadressen, en inloggning som räknas fram ur lösenordet och ett bevis som räknas fram ur boknyckeln (servern sparar bara hashvärden av dem); serverns loggar visar då också IP-adress och tidpunkt för synken. På tidfull.se skickar servern dessutom den krypterade säkerhetskopian till Hetzner varje natt; inget skickas dit från din enhet. Inget annat: ingen statistik, spårning, reklam eller AI, appen hämtar inget från andra företag, och typsnitten är inbyggda.

**Ditt ansvar.** Du ansvarar för personuppgifterna du för in, som för ett eget kalkylark. Utan konto på webben når inget ur boken Agrell Arkitektur. Med konto sparar vi din e-postadress och den krypterade boken – som vi inte kan läsa – bara för att tjänsten ska fungera. Servern för tidfull.se hyrs hos one.com (ett datacenter i EU), som därmed är vårt underbiträde: de sköter hårdvaran och nätet men kan inte läsa boken. Säkerhetskopian lagras hos vårt andra underbiträde, Hetzner Online GmbH (Industriestr. 25, 91710 Gunzenhausen, Tyskland; tjänsten Storage Box), som inte har nyckeln till den. Bjuder du in medarbetare i en organisation för du in deras namn och e-postadresser; tala om för dem vad Tidfull sparar. Lagringen på webben är ett test utan garanti; ändras eller avvecklas den får du besked till e-postadressen, och boken finns kvar på dina enheter. Skriv inte mer om människor än uppdraget kräver. Tidfull är en alfaversion och fri programvara under GPL, utan garanti – kontrollera underlagen och spara kopior.

## Installera som app

Tidfull är en PWA och fungerar utan nät.

- **Chrome/Edge på dator:** installera-ikonen i adressfältet, eller *Installera som app* i Tidfull-menyn. Appen och webbläsaren delar samma bok.
- **iPhone/iPad:** *Dela → Lägg till på hemskärmen*. Obs! Hemskärmsappen får en **egen lagring**, skild från Safari/Chrome. Spara boken som fil i webbläsaren och importera den i appen.

## Filformat och bakåtkompatibilitet

Boken är en JSON-fil med versionsnummer (`format`). Varje ändring av formatet får en migrering, och **gamla böcker går alltid att öppna** i nyare versioner. En bok från en nyare version öppnas inte av en äldre – och skrivs aldrig över.

Format 15 (0.24.0) lade till betalplanen: `projects[].fix.plan = [{id, name, pct?|kr?, rest?, ready?}]` (utan andel, eller `rest` = tar resten, `ready` = dagen skedet blev klart). Rapporternas och fakturornas `parts` kan ha `planId`, `name` och `pct` i stället för `taskId`. Migreringen ändrar inget i boken – formatet höjs för att 0.23.0 annars tappar `planId` när ett utkast utfärdas, så att skedet kunde faktureras två gånger.

0.25.1 ändrar inte formatet. Rapporternas `opt` kan ha `hrs` (`share`, `none`; saknas = timmar) och `lv: 2` (tomma rader skrivs inte ut), `head.P[projekt].pt` är `del`, `slut` eller `hel`, och en faktura kan ha `perTxt`. Rapporter utan dem ritas som förut. En enhet med 0.24.0 eller 0.25.0 räknar likadant men ritar en sådan rapport med timmar.

Format 14 (0.23.0) lade till fast pris och ÄTA: `projects[].fix` (projektet har fast pris, beloppet står i `budgetKr`), `projects[].ataSeq` (högsta utdelade ÄTA-numret) och `tasks[].ata = {no, created, pay: 'hourly'|'fixed'|'incl', cap?, amount?, state: 'new'|'ok'|'no', okAt?, okBy?, okHow?}`. En hanterad period (`handled[projekt][]`), och perioderna i rapporter och fakturor, kan gälla en del av projektet: `skip` = alla uppgifter utom de här, `only` = bara de här. Rapporterna fick `parts` (fasta belopp som fakturerats) och `wait` (det som väntade på godkännande). Migreringen ändrar inget i boken – formatet höjs för att en äldre app inte ska räkna fastpristid som öppna kronor eller låsa ÄTA som inte är godkända.

Format 13 (0.22.0) lade till rapporthistoriken, `register.reports`: en lista med recept `{id, at, by, kind: 'invoice'|'diary', sel, from, to, spans, opt, head, vat, xr?, sum, chk, inv?, undone?, data?}`. `spans` är dagarna som rapporten låste, `head` de frysta uppgifterna, `chk` en kontrollsumma av raderna och `data` raderna själva när hanteringen hävts. Migreringen lägger in en tom lista – formatet höjs för att en äldre app inte ska tappa historiken när den sparar boken. En äldre flik i samma webbläsare laddas om när den nya versionen startar.

Format 12 (0.20.0) lade till kostnader på dagboken: händelsetypen `cost` i personens logg (`{entryId, data: {date, projectId, taskId, text, amount, markup, qty?, unit?, price?}}` – postens hela innehåll, det senaste gäller; `data: {deleted: true}` tar bort den). `amount` är beloppet före påslaget (= `qty × price` när antal och à-pris finns), `markup` påslaget i procent. Formatet höjs för att en äldre app inte ska tappa kostnaderna när den sparar boken.

Format 11 (0.17.0) lade till timpriser med datum: ett pris (`roles[].rate`, `projects[].roleRates`, `projects[].personRates`, och de nya `customers[].roleRates` och `tasks[].rate`) är ett tal som gäller alltid eller en prislista `[{from: 'ÅÅÅÅ-MM-DD', rate}]`, där `rate: null` betyder nästa nivå. Dessutom inställningen för signering (`book.signWeeks`). Inget räknas om i migreringen – formatet höjs för att en äldre app inte ska läsa en prislista som ett tal.

Format 10 (0.16.0) lade till organisationen (`register.org = {id, created}` – id:t räknas fram ur bokens skapad-datum, så samma bok får samma id på alla enheter) och personernas offentliga nycklar (`register.people[].keys`, när boken sparas krypterad). Den krypterade filen fick version 2 med delar – se *Kryptering*.

Format 9 (0.15.0) lade till fakturor (`register.invoices`, med de loggor fakturorna använde i `register.invoiceLogos`) och inställningarna för dem (`book.invoicing`). I 0.15.1 kom betalningarna (`register.payments`), kundens land (`zone`) och fakturans momsläge (`vatMode`) som valfria fält – formatet är fortfarande 9. Utfärdade fakturor är frysta och har en kontrollsumma som testet räknar om.

Format 8 (0.14.0) ändrade hanterad tid från hela månader till datumintervall per projekt (`register.handled[projekt] = [{from, to, …}]`), lade till dagsanteckningar (händelsetypen `daynote`), egna kommandon (`prefs.aliases`) och enhets-id på händelser (`dev`), och flyttade skärminställningarna ur boken till enheten.

`test/bocker/` innehåller en exempelbok per filformat. Arbetsflödet *Test – gamla böcker öppnas* kontrollerar vid varje push att alla fortfarande öppnas:

```sh
pip install playwright && python3 -m playwright install chromium
python3 -m http.server 8765 &
python3 test/oppna_gamla_bocker.py
```

## Filer

| Fil | Vad |
|---|---|
| `index.html` | Hela appen i en fil (typsnitten inbyggda, inga anrop till andra servrar) |
| `sw.js` | Service worker – gör att appen startar utan nät |
| `manifest.webmanifest`, `icon.svg`, `*.png` | Appikon och installation |
| `feedback.php` | Tar emot synpunktsformuläret och skickar det som e-post. Sparar ingenting |
| `api.php` | Servern för lagring på webben och organisationerna – tar bara emot krypterade böcker och delar |
| `test/` | Gamla böcker och kontrollen att de öppnas (`oppna_gamla_bocker.py`), test av fakturorna (`faktura_test.py` och `faktura2_test.py` – betalningar, kunder utomlands och SIE), test av boken i delar och nycklarna (`delar_test.py`), av arbetet med flera (`flera_test.py` – vems tidbok, åt andra, omräkning för medarbetare, medarbetarens gränssnitt), av flödet utan avcheckning och veckouppställningen i rapporterna (`enkel_test.py`), av rapporterna utan belopp, egna rader och att dra tid till en annan dag (`rapport2_test.py`), av kostnaderna på dagboken (`kostnad_test.py`), av rättningarna ur granskningen av 0.20.0 (`rattning_test.py`) av synken med ett projekt som tas bort mot osynkad tid (`synk_test.py`, mot `php -S`) av startrutan, exemplet och guiden för konto (`konto_test.py`), av namnbytet och sparandet – menyn, statusraden, säkerhetskopian och en bok sparad av 0.20.7 (`spara_test.py`), av att slå ihop två bokfiler, raden om ny version och varningen när boken inte når kontot (`slaihop_test.py`), av rapporthistoriken, hanterad tid och reglagen (`historik_test.py`), av uppgraderingen från äldre versioner med osynkad tid och av gamla enheter mot en bok i det nya formatet (`uppgradering_test.py`, hämtar de gamla versionerna ur git), test av servern (`api_test.py`, också organisationerna), av en organisation med admin på två enheter och en medarbetare (`org_test.py`) och av synken mellan två enheter (`webb_test.py`, körs för hand). För hand vid omskrivningar: `stor_bok.py` bygger en testbok på tio år, `prestanda.py` mäter vanliga åtgärder med den `jamfor_versioner.py` kontrollerar att texten på skärmarna är lika med en tidigare version och `tema_test.py` att utseendet är det |

## Publicera på ett webbhotell

Lägg alla filer i roten (utom `test/`, README och LICENSE) i samma mapp, till exempel `/sisyfos/`. Appen behöver https för att fungera offline. `feedback.php` kräver att PHP:s `mail()` fungerar. Appen skickar synpunkter till `feedback.php` i samma mapp på tidfull.se; från andra adresser till tidfull.se (`FEEDBACK_URL` i `index.html`). `api.php` kräver PHP 8.1 eller senare – se *Egen server*.

### Arbetsflöden

- **Release-zip** – när en release publiceras på GitHub (tagg `vX.Y.Z`) läggs `sisyfos-vX.Y.Z.zip` till, färdig att lägga på webbhotellet (appen, `feedback.php` och `api.php`). Taggen måste ligga på en commit där `APP_VERSION` i `index.html` är samma version – GitHub föreslår `main` som *Target*, så har `main` hunnit få en nyare version väljs rätt commit under *Target → Recent commits*. Blir det fel säger körningen vilken commit som har versionen. Arbetsflödet kan också köras för hand med taggen och en annan commit (`ref`).
- **Publicera på VPS:en** (`publicera-vps.yml`, 0.20.4) – laddar upp samma filer med rsync till tidfull.se vid varje push till `main`. Aktiveras när hemligheten `APPS_SSH_KEY` finns (`sudo apps-drift nyckel sisyfos www/sisyfos` på servern). `api-config.php` och `feedback-config.php` läggs på servern för hand och rörs aldrig. Kontrollerar efteråt `/`, versionen i `sw.js`, att konfigurationsfilerna inte går att hämta och – med en varning tills konfigurationen finns – att `api.php` lagrar utanför webbroten och att `feedback.php` hittar sin konfiguration.
- **Test – gamla böcker öppnas** – se ovan. Kör också `test/delar_test.py` (boken i delar och nycklarna), `test/priser_test.py` (timpriser med datum och signering), `test/api_test.py` (servern i alla lagringslägen, med organisationer) och `test/org_test.py` (en organisation i tre webbläsare).

## Licens

Fri programvara under [GNU GPL v3](LICENSE) eller senare. Typsnitten Archivo och IBM Plex Mono är inbyggda under SIL Open Font License 1.1.
