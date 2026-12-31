# Ändringar i Tidfull (hette Sisyfos till 0.21.0)

## 0.26.0

**Nytt utseende: Glas**, som blir standard. Vill du ha tillbaka det gamla väljer du **Klassisk** under *Inställningar → Utseende*, eller skriver `klassisk` i smartshell. Det ser ut som förut. Filformatet är oförändrat (15).

- Ytorna är genomskinliga över en mjuk bakgrund som tar färg av **dina projekt**: de aktiva projekt du har mest tid i de senaste fyra veckorna.
- **Toningens styrka** går att låsa upp och ändra i procent under *Utseende*. Det är en testfunktion: Tidfull testas bara med förvalet 30 %.
- Ljust och mörkt väljs som förut och är oberoende av utseendet.
- Valet gäller den här enheten. Det sparas inte i boken och synkas inte.
- **Rapporter, PDF och utskrift** ser likadana ut i båda utseendena.
- Har du bett enheten om mindre genomskinlighet blir ytorna nästan täta.

Test: `test/glas_test.py` (ny) kontrollerar valet, att boken inte ändras, utskriften och kontrasten för varje text i 13 vyer, också med svart, vit och gul projektfärg. `test/tema_test.py` visar att Klassisk är oförändrad från 0.25.1.

## 0.25.1

Synpunkter från en testare med fast pris. Filformatet är oförändrat (15).

**Underlaget**
- **Tomma rader skrivs inte ut.** Kunden när ingen är vald, timmar när det inte finns några, en tom kolumn *Roll* och *Kvar av fastpriset* när det är 0 kr. Gäller också projektdagboken.
- **Timmar** under *Innehåll* kan visas som timmar, som **andel av beloppet** eller inte alls. Andelen är radens del av just det här underlaget och blir alltid 100 % tillsammans, till exempel material 30 % och arbete 70 %. À-priset och dagboksradernas timmar döljs samtidigt. CSV-filen är oförändrad.
- **Avser period** under *Innehåll*: skriv en egen text i stället för datumen. Den följer med till fakturan och ändrar inte vilken tid som räknas eller låses.
- **Delbetalning, slutbetalning eller fast pris.** Hela fastpriset på en gång heter inte längre delbetalning, och det sista efter tidigare delar heter slutbetalning. Fakturans rad säger samma sak.
- Ett klart skede eller en godkänd ÄTA utanför perioden försvann ur underlaget utan besked. Nu står det ovanför papperet, med **Ta med**.

**Kund**
- Enkelt läge har ett frivilligt fält *Kund* på projektet, i fritext.
- **Koppla befintligt projekt** på kundsidan, och **Välj kund** på projektsidan och ovanför papperet när kund saknas. Fast pris, betalplan och tid följer med.

**Projektets rapporter**
- Knappen på projektsidan heter **Rapporter** i båda lägena och öppnar projektets underlag med all öppen tid till och med i dag. Projektdagbok och Historik är flikar för samma projekt.
- Rättat: från ett projekts dagbok till *Fakturaunderlag* visades den första kunden i stället för projektet.
- Fliken *Öppen tid* i enkelt läge heter *Fakturaunderlag*.

Rapporter som redan är sparade ser ut som de gjorde.

Test: `test/underlag_test.py` (ny) går testarens väg från början till slut, räknar andelarna mot en egen uträkning och jämför sparade rapporter från 0.24.0 och 0.25.0 på skärmen, i CSV och PDF.

## 0.25.0

**Inget ska se annorlunda ut.** Versionen förbereder för att kunna välja mellan två utseenden, *Klassisk* och *Glas*. Själva valet kommer i nästa version. Filformatet är oförändrat (15).

**Under huven**
- Ytor, kanter, linjer, rundningar, skuggor, hovring, markering och bakgrund styrs av gemensamma variabler (`--panel`, `--edge`, `--sep`, `--divider`, `--r`, `--r-ctl`, `--card-border`, `--panel-border`, `--shadow-card`, `--hover`, `--sel`, `--backdrop`) i stället för värden i varje regel. De äldre variablerna finns kvar.
- Rapporternas papper använder inte de nya variablerna och förblir klassiskt, oavsett tema.

Test: `test/tema_test.py` (ny, körs för hand) jämför 24 vyer med 0.24.0 i dator- och telefonbredd, ljust och mörkt: skärmbilderna och varje elements uträknade kant, rundning, skugga och färg.

## 0.24.0

**Filformat 15.** Ladda om Tidfull på alla dina enheter. En enhet med en äldre version kan inte läsa boken i kontot förrän den har laddats om; det du skrivit där ligger kvar och synkas efteråt. Projekt utan betalplan räknas som förut.

**Betalplan och delfakturering**
- Ett projekt med fast pris kan ha en **betalplan** på projektsidan: skeden med en andel i procent eller kronor. Ett skede med tom andel tar resten, så att summan alltid blir exakt fastpriset.
- **Klart** gör skedet till öppet belopp. Det kommer med i nästa underlag, faktura och CSV-fil, också när det inte finns någon öppen tid.
- **+ Delbetalning** i underlaget fakturerar en del av fastpriset direkt, utan att du lagt upp en plan först.
- Underlaget visar skedet, beloppet och *Kvar av fastpriset efter detta*.
- **Timmarna inom fastpriset visas inte för kunden.** Slå på dem under *Innehåll → Visa timmar inom fast pris*. De låses med underlaget som förut.
- Ändras fastpriset räknas bara det som inte är fakturerat om. Hävs rapporten eller krediteras fakturan blir skedet öppet igen.

**ÄTA-lista**
- *ÄTA-lista (PDF)* på projektsidan: nummer, beskrivning, ersättning, status och belopp, med summan av fastpriset och godkända ÄTA.

**Ändrat**
- *Skapa faktura* gör inte längre en tom rad för delbetalningen när inget skede är klart, utan frågar vad som ska faktureras av fastpriset.
- Byter ett projekt med betalplan prisform tas planen bort, och det går att ångra.
- Ett projekt med fakturerade delar kan inte tas bort, även om det saknar tid.

Test: `test/betalplan_test.py` (ny, körs i GitHub) jämför beloppen med en egen uträkning, prövar slumpade följder och kontrollerar att rapporter från 0.23.0 ser likadana ut.

## 0.23.0

**Filformat 14.** Ladda om Tidfull på alla dina enheter. En enhet med en äldre version kan inte läsa boken i kontot förrän den har laddats om; det du skrivit där ligger kvar och synkas efteråt. Befintliga projekt räknas som förut.

**Fast pris**
- Projektet har en **prisform**: *Löpande*, *Löpande mot budget* eller *Fast pris*. Väljs i Nytt projekt och Redigera projekt, i båda lägena.
- Projektsidan visar nedlagt mot fastpriset och det **faktiska timpriset**. *Öppet* räknar aldrig med tid inom fastpriset.
- I underlaget står tiden inom fastpriset som timmar utan belopp. Lägg till en delbetalning med *+ Egen rad*; betalplan och delfakturering kommer i 0.24.0.
- Byter ett projekt prisform ser rapporterna som redan finns i historiken ut som förut.

**ÄTA**
- **+ ÄTA** på projektsidan och i projektväljaren. Varje ÄTA är en egen uppgift med löpnummer: *löpande* (med eller utan tak), *fast belopp* (minus för avgående arbete) eller *ingår i fastpriset*. Fungerar också i löpande projekt.
- Status *ej godkänd*, *godkänd* eller *avböjd*, med datum, vem och hur.
- **En ÄTA som inte är godkänd hålls utanför summan** och står för sig i underlaget. Markeras perioden som hanterad låses allt utom den, och när den godkänts kommer tiden med i nästa underlag – en gång.
- Fasta belopp faktureras i sin helhet en gång. Hävs rapporten eller krediteras fakturan blir de öppna igen.
- Får två enheter utan nät samma ÄTA-nummer behåller den som redan ligger i kontot numret, och Tidfull säger vilken som bytt.
- Smartshell: `3 strand äta 2`.

**Rättat**
- Ett fakturautkast med kostnader varnade alltid för att tiden i underlaget hade ändrats när det skulle utfärdas.

Test: `test/fastpris_test.py` (ny, körs i GitHub) jämför beloppen med en egen uträkning och prövar slumpade följder av att hantera, godkänna, häva och ångra.

## 0.22.0

**Filformat 13.** Ladda om Tidfull på alla dina enheter. En enhet med en äldre version kan inte läsa boken i kontot förrän den har laddats om; det du skrivit där ligger kvar och synkas efteråt.

**Historik över hanterade rapporter**
- När du markerar ett underlag eller en projektdagbok som hanterad, eller utfärdar en faktura, sparas rapporten under *Rapporter → Historik*. Öppna den igen, ladda ner PDF eller CSV, eller häv den. Sökning och projektfilter.
- **Rapporten ser ut som när den gjordes:** kundens och företagets uppgifter, namnen, momssatsen, loggan och dina egna rader är sparade med den. De egna raderna följer med och tas bort från underlaget.
- **Häver du hanteringen** ligger rapporten kvar som den var, märkt *hävd* eller *delvis hävd*. Har tiden ändrats på något annat sätt säger rapporten till.
- Tidbokens panel och projektsidan visar när tiden hanterades och i vilken rapport.
- Tid som hanterats tidigare står som *ingen sparad rapport* och återskapas ur boken när du öppnar den.

**Se hanterad tid i underlaget**
- **Tid: Öppen · Hanterad · Båda** – hanterad tid visas rad för rad med anteckningar, grupperad per rapport. Bara öppen tid räknas i *Att fakturera*; PDF:en och CSV:en säger vad som redan är hanterat.
- Är allt i perioden hanterat finns knappen *Visa dem*.
- *Hanterat före och med detta underlag* heter nu *Summering av tidigare hanterat* och fungerar också utan öppen tid.

**Enklare panel**
- En rad: projekt, period och **Innehåll ▾** med alla val. *Fler val* är borta.
- *+ Egen rad*, *PDF*, *CSV*, *Skapa faktura* och *Markera som hanterat* ligger precis ovanför förhandsvisningen och står kvar när du rullar. På telefon ligger de nertill och Innehåll öppnas nedifrån.
- Snabbknapparna i fullt läge är en per projekt med öppen tid, som i enkelt läge. Hela kunden väljs i listan.

**Rättat**
- **En flik med en äldre version kan inte längre skriva över boken** när en ny version med nytt filformat har öppnats i en annan flik. Den gamla fliken laddas om.
- **Ögonblicksbilden före en uppgradering** togs aldrig. Nu sparas boken som den var före uppgraderingen under *Inställningar → Spara boken → Avancerat*.

Test: `test/historik_test.py` och `test/uppgradering_test.py` (nya, körs i GitHub). Uppgraderingen är provad direkt från 0.20.6, 0.21.2 och 0.21.3 med tre veckors osynkad tid. Beloppen i 5 360 rapporter är jämförda med 0.21.2 utan skillnad.

## 0.21.3

Filformat 12, oförändrat.

**Slå ihop två bokfiler**
- *Importera bok …* och *Återställ från fil …* känner igen när filen är **samma bok** som den öppna och föreslår att slå ihop dem i stället för att ersätta. Tid, projekt, kunder, kostnader, fakturor och dagsanteckningar från båda kommer med. En annan bok ersätter som förut.
- **Du ser först vad som händer:** nya, ändrade och tömda rutor, nya projekt och kunder, och tid som hamnar i en hanterad eller signerad period. Inget ändras förrän du väljer *Slå ihop*.
- **Rutor med tid i båda böckerna** listas med valen *Behåll min*, *Behåll filens* och *Lägg ihop*. Lika timmar och anteckning föreslås räknas en gång, och låst tid föreslås stå kvar.
- Skiljer sig samma projekt, kund eller inställning väljer du vilken bok som gäller. Samma kostnad i båda räknas en gång. Har två fakturor samma nummer behåller den i din bok numret.
- **Ögonblicksbild och *Ångra*.** Med konto synkas resultatet som en vanlig ändring, så det dina andra enheter har skrivit rörs inte.
- Fungerar också med krypterade kopior, även från ett tidigare konto, och med äldre filformat. Inte i en organisation.

**Ny version**
- Raden *Det finns en ny version av Tidfull – Ladda om* visas när en nyare version ligger ute. Tidfull frågar vid start, när fönstret får fokus och högst en gång i timmen. Boken sparas och synkas före omladdningen, och sidan laddas aldrig om av sig själv.

**När boken inte når kontot**
- *Offline* betyder nu att enheten saknar nät. Finns det nät men servern inte går att nå står det *Når inte servern*, med en förklaring: ett webbfilter eller en brandvägg kan stoppa sidan.
- Har ändringar inte nått kontot på tre dagar kommer en röd varning: *Inte sparad i kontot sedan 9 dec*, med knappen *Spara säkerhetskopia*. Den vilar ett dygn efter en sparad kopia och försvinner när boken har synkats.

Test: `test/slaihop_test.py` (nytt, körs i GitHub).

## 0.21.2

Filformat 12, oförändrat. Rättningar efter granskningen av 0.21.1. Ladda om Tidfull på alla dina enheter.

**Viktigast**
- **En bokfil kan inte längre köra kod i appen.** Bokens id:n, datum och tal kontrolleras när en bok läses in – från en fil, kontot eller en medarbetares tidlogg – och skyddas där de skrivs ut. En vanlig bok ändras inte.
- **Full disk på servern ger ett fel i stället för en halv bok.** Boken och kontofilen skrivs färdigt och kontrolleras innan de byts ut. Går det inte säger appen till, och förra versionen är hel.
- **Tid i samma ruta från två enheter backas eller tappas inte.** Hopslagna timmar räknas alltid fram ur posterna. En ändring på en enhet som inte sett allt läggs på rätt summa.

**Konto och sparande**
- **Importera bok, Återställ från fil och Ny bok på en inloggad enhet frågar först:** rutan säger att boken ersätts också i kontot och på andra enheter, jämför böckerna (namn, tidposter, senaste tid, projekt) och har *Ångra* efteråt.
- **Loggar du in på ett konto utan bok** frågar Tidfull innan boken på enheten läggs in där. Det går också att börja med en tom bok.
- **Skapa konto klarar ett tappat svar:** försvann svaret på vägen blir nästa försök klart i stället för att säga att koden inte gäller.
- **Bara ett riktigt kvitto räknas som sparat.** Svarar servern utan ny version skickas boken igen. Har servern återställts från en äldre kopia slås böckerna ihop utan att det som bara finns här tas bort.
- En **ögonblicksbild** tas också när en hämtning från kontot tar bort projekt, kunder eller tid.
- **Inställningar → Spara boken** visar samma läge som statusraden, även när sparandet i kontot inte går igenom.
- Statusraden säger *Öppnar boken …* tills boken är inläst, och klick innan dess gör ingenting.

**Fakturor**
- **Samma fakturanummer från två enheter:** fakturan som redan finns i kontot behåller numret, den andra får nästa lediga. Beskedet ligger kvar tills det kvitteras.
- **Öret:** 1,5 × 99,99 blir 149,99 kr. Utfärdade fakturor ändras inte.

**Servern**
- Misslyckade försök räknas per konto och avsändare, med ett högre gemensamt tak, så att ingen utomstående enkelt kan låsa ute någon. Samtidiga försök kan inte smita förbi gränsen. Inloggade enheter påverkas inte.
- Svaret för glömt lösenord avslöjar inte om en adress har konto.
- `feedback.php` lägger sin räknare i datamappen och skickar inget om den inte går att skriva. Öppna `feedback.php` i webbläsaren för att se läget (`rate`).

**Data och integritet** (appen och README): sedan den 30 december 2026 sparas varje natt en krypterad säkerhetskopia hos Hetzner Online GmbH i Falkenstein, Tyskland, som är nytt underbiträde bredvid one.com. I appen syns det bara på tidfull.se.

Test: `test/rattning2_test.py` (nytt, körs i GitHub), också en bok från 0.20.6 med tre veckors osynkad tid.

## 0.21.1

Filformat 12, oförändrat. Bara text.

- **Data och integritet** (appen och README): one.com står med som underbiträde för servern på tidfull.se, och det som raderas från servern finns kvar i dess säkerhetskopior i högst 30 dagar. I appen syns båda raderna bara på tidfull.se – en egen kopia på en annan server säger inget om one.com.

## 0.21.0

Filformat 12, oförändrat. **Sisyfos heter nu Tidfull** – bara det synliga namnet. Allt under huven har kvar sitt gamla namn, så böcker, konton, sparade lösenord, filer och installerade appar fungerar som förut.

- **Namnet Tidfull** i titeln, loggan, manifestet (`name`, `short_name` – `id` oförändrat, så en installerad hemskärmsapp följer med), Om-dialogen, dialoger och hjälptexter, PDF:erna (*Tidfull · …*, Producer), SIE-filens `#PROGRAM`, synpunkternas ämnesrad (*Tidfull – …*) och README. Startrutan säger *Använde du Sisyfos? Tidfull är samma app med nytt namn*.
- **Oförändrat med flit:** IndexedDB `sisyfos`, localStorage `sisyfos.*`, BroadcastChannel, filformaten (`sisyfos`, `sisyfos-krypterad`, `sisyfos-fakturor`), filändelserna `.sisyfos.json` och `.sisyfos`, krypteringens konstanter, serverns rubriker `X-Sisyfos-*` och HMAC-prefix, `window.SISYFOS` med `?test`, repot och servermappen. Återställningsnyckelns QR-kod börjar nu med `TIDFULL`; nyckeln läses med och utan `SISYFOS` eller `TIDFULL` framför.
- **Service workern** använder cachen `tidfull-<version>` och rensar gamla cacher med båda prefixen.
- **Enklare sparande.** Två lägen som syns likadant överallt: *Sparad i kontot* eller *Sparad bara på den här enheten*.
  - **Bokmenyn:** *Spara kopia som fil*, *Spara krypterad kopia*, *Spara på webben …*/*Synka med webben*, *Spara och återställ …* och *Exportera boken …* är ersatta av *Konto …*, *Säkerhetskopia …*, *Exportera …* och *Importera bok …*. Att boken sparas i kontot sker av sig självt – ingen menypost.
  - **Säkerhetskopia …:** hela boken som fil, med kryssrutan *Skydda med lösenord* (den krypterade kopian; utan nycklar väljer man först ett lösenord), och *Återställ från fil …*.
  - **Exportera …:** fakturaunderlaget och projektdagboken (öppnas i Rapporter), fakturorna som SIE (med utfärdade fakturor) och hela boken som text (JSON).
  - **Statusraden:** *Sparad i kontot · 09:42* (*Sparar i kontot …*, *Offline – sparas i kontot när nätet finns*, *Inloggningen har gått ut – logga in*) eller *Sparad bara på den här enheten · 09:42*. Ett klick förklarar läget och visar vägen till kontot och säkerhetskopian; vid problem med kontot går klicket till kontot som förut.
  - **Inställningar → Spara boken:** överst läget, sedan *Konto* (före 0.21.0 *Spara på webben*; med konto också *Byt lösenord …* och *Ny återställningsnyckel …*) och *Säkerhetskopia*. Under det hopfällda *Avancerat*: tidigare versioner i kontot, ögonblicksbilder, autospar till mapp, lagringen på enheten och krypteringen. *Ögonblicksbilder* i rutan om en bok som inte kunde öppnas fäller ut Avancerat.
  - **Påminnelsen** om kopia heter säkerhetskopia och har knappen *Konto …* i stället för *Autospara till mapp …* (finns under Avancerat).
- **Städning efter flytten:** arbetsflödet *Publicera på webbhotellet* (`deploy.yml`, FTP till Loopia), raden *Sisyfos flyttar* (`MOVE_ON`, `moveAlertHtml`, `?flytt`), texterna om agrellarkitektur.se som värd och `test/flytt_test.py` är borttagna. Adminrutan hänvisar till `api-config.php` i stället för hemligheten på GitHub.

Test: nya `spara_test.py` (en bok som 0.20.7 sparat i IndexedDB öppnas efter uppgraderingen, namnet, menyn, statusraden och rutan, säkerhetskopian med och utan lösenord, Exportera, Inställningar med Avancerat, nyckelns prefix, skärmbilder på dator, iPad och telefon i mörkt läge). `org_test.py`, `synk_test.py`, `webb_test.py` och `konto_test.py` väntar på *Sparad i kontot* i stället för *Synkad*; `webb_test.py` och `delar_test.py` fäller ut Avancerat; `faktura_test.py` och `faktura2_test.py` läser Tidfull.

## 0.20.7

Filformat 12, oförändrat. Inloggning, lösenord och nycklar fungerar som förut – det som ändras är vägen in för den som är ny.

- **Startrutan med tre val:** *Jag har ett konto* (logga in), *Jag har en inbjudningskod* (skapa konto) och *Prova utan konto* (boken sparas bara på den här enheten – guiden för ny bok). Under valen: *Har du en bok som fil? Importera den …*. Ordet kryptering är borta ur startrutan och de vanliga texterna om kontot; tekniken beskrivs som förut i *Data och integritet*.
- **Exemplet i ett eget fönster.** Exempelboken ligger inte längre bakom startrutan och laddas aldrig in som den egna boken. *Se hur det ser ut* (startrutan) och *Titta på exempelboken …* (menyn *Sisyfos* och Inställningar → Spara boken) öppnar den i ett fönster ovanpå, där man kan klicka runt fritt: ingenting sparas, inget skrivs till webbläsarens lagring, och inloggning, import och nycklar är spärrade. Bakom startrutan ligger i stället en tom platshållare (*Ingen bok än*) som inte sparas.
- **Skapa konto som guide i tre steg** i stället för tre dialoger efter varandra, med stegräknare:
  1. Inbjudningskod, e-postadress och vilken bok kontot börjar med – en tom bok, boken på enheten eller *Ta med en bok från fil* (.json, läggs in strax innan kontot skapas).
  2. Lösenordet i ett riktigt formulär med e-postadressen som användarnamn (`autocomplete="username"`/`"new-password"`), så att Chrome och Safari kan föreslå ett starkt lösenord och spara det under adressen – med ett tips om just det.
  3. Återställningsnyckeln: *Spara som PDF*, *Skriv ut …*, *Kopiera* och rådet att ta en skärmbild. ”Ingen – inte ens serverns ägare – kan återställa ditt lösenord. Nyckeln är din reserv.” Bekräftas med de fyra sista tecknen som förut; kontot skapas först då.
  Går registreringen fel (t.ex. inbjudningskoden) kommer man tillbaka till steg 1 med felet, och nycklarna finns kvar – man rättar och trycker *Skapa kontot*. Har enheten redan nycklar (från en krypterad kopia) blir det två steg med det befintliga lösenordet. PDF:en med nyckeln heter efter kontot.

Test: nya `konto_test.py` (startrutan, exemplet i eget fönster utan lagring, guiden med fil på dator och med tom bok och fel kod på iPad-storlek, inloggning från startrutan, ny bok utan konto, skärmbilder). `org_test.py`, `synk_test.py`, `webb_test.py`, `manad_test.py` och `faktura_test.py` följer de nya stegen; exempelboken som arbetsbok i testerna läggs in via provkroken (`?test`).

## 0.20.6

Filformat 12, oförändrat. Inloggningen med lösenord är som förut – ingenting ändras för den som minns sitt lösenord.

- **Glömt lösenordet? Använd återställningsnyckeln – direkt i inloggningsrutan.** Förut gick nyckeln bara att använda på en enhet som redan var inloggad, och efter flytten till tidfull.se är ingen enhet det. Nu: skriv e-postadressen, återställningsnyckeln och ett nytt lösenord. Nyckeln låser upp boknyckeln på enheten, ur den räknas beviset som servern har sparat sedan 0.20.1, och kontot får det nya lösenordet. Boken är kvar som den var; andra enheter loggas ut och loggar in med det nya lösenordet.
- **Servern lämnar bara ut nyckelns del av valvet** (`rkbox`) – inte lösenordsdelen, så ingen kan gissa lösenordet ostört. Nyckeln är 160 slumpade bitar. Okända adresser får en falsk men stabil låda, och `recover` svarar likadant för fel bevis, okänt konto och konto utan bevis – svaren avslöjar inte vilka adresser som har konto. Försöken räknas som misslyckade inloggningar.
- **Kräver att kontot har loggat in någon gång sedan 0.20.1** (då servern började spara beviset). Konton som bara loggat in tidigare får beskedet att be serverns ägare om hjälp.

Test: `api_test.py` (rkbox, recover, konto utan bevis) och `webb_test.py` (en ny enhet återställer med nyckeln, den gamla loggas ut och loggar in med det nya lösenordet).

## 0.20.5

Filformat 12, oförändrat. Sisyfos ligger nu på **tidfull.se** i stället för den planerade sisyfos.danaid.cloud.

- **Ny adress: https://tidfull.se/.** Texterna om servern (*Data och integritet*, *Spara på webben*, synpunktsformuläret) nämner tidfull.se och one.com där. Kopior på andra adresser skickar synpunkter till tidfull.se.
- **Kontona följde med.** Hela serverns datamapp flyttades från webbhotellet, så startrutan säger nu att den som använde agrellarkitektur.se/sisyfos loggar in med samma e-post och lösenord – ingen fil behöver flyttas.
- **Publiceringen:** `publicera-vps.yml` kontrollerar tidfull.se; FTP-publiceringen till webbhotellet körs bara för hand.

Test: `flytt_test.py` med de nya adresserna och texten i startrutan.

## 0.20.4

Filformat 12, oförändrat. Förberedelse för flytten till **sisyfos.danaid.cloud** – inget ändras i tidboken.

- **Samma app på två adresser.** Texterna om servern följer adressen man är på: *Data och integritet*, synpunktsformuläret och *Spara på webben* nämner Loopia och agrellarkitektur.se på den gamla adressen, one.com och sisyfos.danaid.cloud på den nya.
- **Raden *Sisyfos flyttar*** överst i tidboken på den gamla adressen, med stegen och knappen *Spara kopia som fil* (synkar först om boken ligger på webben). Olika för den som har en egen bok, ett konto, en organisation (admin) och en medarbetare. Visas när den nya adressen är provad; före det med `?flytt` i adressen.
- **Startrutan på den nya adressen** säger hur man tar med sig boken: spara som fil på den gamla, *Öppna en bok från fil* här.
- **Synpunkter till servern där appen ligger.** `feedback.php` i samma mapp i stället för alltid webbhotellet. Mottagaren kan stå i `feedback-config.php` bredvid skriptet (som i de andra apparna); öppnar man `feedback.php` i webbläsaren säger den vilken inställning som gäller.
- **Servern: datamappen kan ställas in.** `'data'` i `api-config.php` pekar ut mappen (på VPS:en `/srv/apps/data/sisyfos`). Läget med `data/` i webbroten används bara med Apache, som läser `.htaccess` – på andra servrar vägrar `api.php` hellre än att lägga böckerna där de kan hämtas.
- **Publicering till VPS:en** (`publicera-vps.yml`) med rsync parallellt med webbhotellet, när nyckeln finns.

Test: nya `test/flytt_test.py` (i GitHub); `api_test.py` provar den inställda datamappen och att `data/` vägras utan Apache.

## 0.20.3

Filformat 12, oförändrat. Synpunkter från en betatestare och inkorgen (23 november).

- **Inga tomma rader i projektdagboken.** Tömdes timmarna i en ruta men anteckningen stod kvar blev det en rad med *0,0 · –* i projektdagboken (skärm och PDF). Nu tar rapporten bara med tid med timmar. Anteckningen ligger kvar i boken – inget går förlorat – och syns i den utfällda dagboken där den kan tas bort eller flyttas.
- **Tydligare rutor.** Tid **utan anteckning** är uttonad: svagare fyllning, gråare siffror och streckad kant (den orange ringen finns kvar). **Hanterad tid** har ett grönt hänglås i rutans vänstra kant i stället för den lilla gröna pricken. Vecko- och dagvyn.
- **Utfälld dagbok utan hopp.** När man skriver i en utfälld dagbok i veckovyn har förslagen under anteckningen en fast höjd i projektet man skriver i (rullar vid behov), så att raden inte växer och krymper med varje bokstav.
- **Loggan med genomskinlighet.** En PNG med genomskinlig botten sparas också som PNG och visas utan vit ruta i rapporterna på skärmen. En svart eller grå logga inverteras i mörkt läge. PDF:erna och fakturorna använder som förut loggan på vit botten. Välj loggan igen (*Inställningar → Företaget*) för att få detta med en logga från tidigare.

Test: nya `test/ruta_test.py` (i GitHub).

## 0.20.2

Filformat 12, oförändrat. Synpunkter på rapporterna (23 november).

- **Rapportförslagen ger all öppen tid till och med i dag.** Knapparna under reglagen (*Alla projekt*, kunderna, projekten) påverkas inte längre av perioden ovanför: de tar med all öppen tid fram till och med dagens datum. Underlaget – på skärmen och i PDF:en – säger då dagen (*10 aug 2026 – 23 nov 2026*), inte *November 2026*. Samma sak för projektdagbokens förslag och *Dagbok för all öppen tid*.
- **Från och Till syns alltid.** *Egen period* är borta; pilarna på var sin sida går en hel månad i taget. Gäller fakturaunderlaget (*Öppen tid*) och projektdagboken.
- **Fler val.** Belopp, uppställning av dagboksraderna och *Visa veckor utan tid* (och i projektdagboken budgetläget) ligger i en utfällbar del under reglagen, stängd från början och med en kort sammanfattning av vad som är valt. Den minns om den är öppen.
- **Hanterat före och med detta underlag.** Nytt val under *Fler val* när belopp är på: en tabell per projekt med det som redan är hanterat (fakturerat) – tid och kostnader –, det här underlaget och totalt, och budget och andel när projektet har budget (inte för medarbetare). Egna rader på en egen rad, summa med flera rader. Skärm och PDF, exkl. moms.

Test: nya `test/rapport3_test.py` (i GitHub). `enkel_test.py` och `rapport2_test.py` öppnar *Fler val* först.

## 0.20.1

Filformat 12, oförändrat. Rättningar ur granskningen av 0.20.0 (två omgångar, 19 november) – inget nytt att lära sig. Användarens beslut: två poster i samma ruta slås ihop; ett borttaget projekt med tid läggs tillbaka; en tömd ruta förblir tömd.

**Fel belopp och tidbok som inte gick att öppna**
- **Två poster i samma ruta.** Skrevs tid i samma projekt, uppgift och dag på två enheter innan de synkat visade rutan den ena posten medan summorna räknade båda – och den andra gick inte att nå. Nu läggs timmarna ihop (anteckningarna efter varandra), som när tid dras till en dag som redan har tid; nästa ändring i rutan skriver ihopslagningen i loggen.
- **Borttaget projekt mot osynkad tid.** Togs ett projekt bort på en enhet medan en annan hade skrivit tid på det gick tidboken inte att öppna efter synken. Nu går tid före borttagning: projektet (eller uppgiften) läggs tillbaka vid synken, med ett besked. Går det inte att hämta ur någon version blir det *Återställt projekt*. Vyerna klarar också tid på ett projekt som saknas (raden *Borttaget projekt*), och en sådan uppgift faller inte längre tyst ur fakturaunderlaget.
- **`kost` med mellanslag i beloppet.** `kost strand taxi 1 500` bokförde 500 kr med texten *Taxi 1* (förhandsraden såg rätt ut). Nu blir det 1 500 kr, också `2 st à 1 200`, och förhandsraden skriver beloppet för sig: *Taxi – 1 500 kr*.

**Säkerhet**
- Egna kommandon vars betydelse innehöll HTML kunde köra kod när smartshellens förteckning ritades. Nu visas de som text, och boken tar bort egna kommandon som inte är text.
- Admins inställningar (egna kommandon, dolda rader) kunde blandas med en medarbetares vid synken. Nu läses de bara ur den egna tidloggen.
- *Ta in i boken* räknar fingeravtrycket ur medarbetarens nyckel i stället för att lita på det servern skickar, och vägrar om de skiljer sig.
- Appen vägrar logga in om servern begär färre än 600 000 PBKDF2-varv (en krypterad fil: färre än 100 000).
- En händelse i en persons tidlogg kan inte längre ändra någon annans post eller kostnad.
- **Servern:** byte av lösenord eller valv kräver det nuvarande lösenordet eller ett bevis på boknyckeln – inloggningen ensam räcker inte. Registreringen prövar inbjudningskoden innan den säger om en e-postadress har konto. Nytt anrop `proof` (beviset sparas vid registrering och inloggning). **Ladda upp den nya `api.php`** – det sker av sig självt vid publiceringen.

**Fakturor**
- Kreditfakturans moms kunde skilja ett öre från fakturans (avrundningen av −0,5 öre). Nu avrundas lika åt båda håll.
- I en bok utan avrundning av timmar ändrades beloppet när utkastet utfärdades (3 958,33 kr blev 3 961,50 kr). Nu behåller raden sitt belopp tills antal eller à-pris ändras.
- En faktura låser bara de dagar som inte redan var hanterade. Förut kunde tid förbli låst när en annan faktura krediterades; krediteringsdialogen säger nu också när tiden förblir låst och varför.
- Ett timpris som väntar på svar i *Så påverkas summan* synkas inte ut förrän dialogen är stängd.

**Smått**
- `3 strand igår`, `3 strand tor möte` och `2 lärkan 10/11` lägger tiden på den dagen – förut blev dagen en anteckning. Bara en enda dag räknas, så `fm` och `v43` efter projektet blir kvar i anteckningen.
- *Ta bort rad* och *lägg tillbaka* räknade upp timmarna varje varv. Nu läggs de borttagna timmarna på en gång.
- Projektdagbokens kostnadstabell summeras som *Summa kostnader* (stod *Summa beskrivning*).
- Test: `test/rattning_test.py` (ett prov per fynd) och `test/synk_test.py` (två enheter mot `php -S`: projekt borttaget mot osynkad tid, prisdialogen öppen under synk) – båda körs i GitHub; `api_test.py` prövar bytet av valv och registreringen.

## 0.20.0

**Filformat 12.** Ladda om på alla enheter – en äldre app öppnar inte boken (i stället för att tappa kostnaderna när den sparar). Gamla böcker öppnas som förut.

- **Kostnader på dagboken.** Annat än timmar – kartunderlag, plottning, en underkonsult – läggs på en dag i ett projekt: *Lägg till kostnad …* i rutans smartmeny, eller `kost strand kartunderlag 1500` i smartshell. Beloppet skrivs direkt eller räknas fram ur antal × à-pris med en fri enhet (`kost strand tor plottning 6 st à 85`), och ett påslag i procent kan läggas på (förval 0 %, `kost strand underkonsult 12000 10 %`). Rutan i veckan får ett litet *kr*, och kostnaden står i smartmenyn och dagvyn, där den ändras eller tas bort (med *Ångra*).
- **Med i rapporterna.** Fakturaunderlaget har en tabell *Kostnader* per projekt och raden *Kostnader* i *Att fakturera* (skärm, PDF och CSV; utan belopp: antalet kostnader). Fakturautkastet får en rad per kostnad. Projektdagboken har kostnaderna i en egen tabell och i summan. Ett underlag kan bestå av bara kostnader.
- Kostnaderna låses som tiden (avcheckad eller signerad vecka, hanterad period), och *Markera som hanterat* omfattar dem. De räknas **inte mot budgeten** och påverkar inte timmar eller saldo.
- Exempelboken har två kostnader i Villa Strand.
- Test: `test/kostnad_test.py` (ny, körs i GitHub), exempelbok `test/bocker/format-12.json`; `delar_test.py` och `priser_test.py` läser formatnumret ur appen.

## 0.19.1

Filformat 11, oförändrat. Synpunkterna från 9 november, efter test av rapporterna.

- **Dra tid till en annan dag.** I veckovyn dras en ruta med tid till en annan dag i samma rad (på telefon: långt tryck, sedan dra). Finns det redan tid i samma projekt och uppgift den dagen slås de ihop – timmarna läggs ihop och anteckningarna efter varandra. Nära veckans början eller slut byter veckan, så att tiden kan flyttas till föregående eller nästa vecka. Låsta dagar tar inte emot tid; *Ångra* i beskedet flyttar tillbaka. Priset följer den nya dagen.
- **Veckosumman tydligare.** I *Per dag och vecka* har veckans summarad ett svart streck ovanför och en tom rad efter – på skärmen och i PDF:en.
- **Luft mellan kolumnerna.** Timmar och Belopp (och à-pris i sammanställningen per uppgift och roll) står längre ifrån varandra, på skärmen och i PDF:en.
- **Fakturaunderlag utan belopp.** Valet *Belopp* under *Innehåll* (i enkelt läge *Öppen tid*): av ger ett underlag med bara timmar och rubriken *Öppen tid*.
- **Egna rader på rapporten.** *Egen rad* i projektdagboken och fakturaunderlaget lägger till t.ex. *Underkonsult, se separat dagbok* med självkostnad (timmar × timpris, eller ett belopp), påslag (0 % går bra) och totalt = belopp × (1 + påslag). Raderna ingår i summan och momsen, står i PDF:en och CSV:en, men sparas inte i boken och påverkar inte budget, hanterad tid eller fakturor.
- Test: `test/rapport2_test.py` (ny, körs i GitHub).

## 0.19.0

Filformat 11, oförändrat (ett nytt valfritt fält `book.checkWeeks`). Synpunkterna från 29 oktober: ett enklare flöde för den som är ensam i boken och veckor i rapporterna.

- **Avcheckning per vecka är ett val.** *Inställningar → Avcheckning och signering → Checka av veckorna* – av som standard när du är ensam i boken, på med flera personer. Avstängd finns ingen knapp för veckan och `ch` i smartshell säger ifrån; tiden låses i stället när den markeras som **hanterad** i rapportflödet, och en avslutad månad är redo att hanteras utan avcheckning. Passar den som inte arbetar en fast vecka – slå på den om du vill checka av veckan som helhet. Signering kräver avcheckning. Veckor som checkats av tidigare låser inte medan avcheckningen är av, men gäller igen om den slås på; signerade veckor förblir låsta.
- **Hanterad tid syns i tidboken.** En grön prick och grön kant på rutan i vecko- och dagvyn, och ett grönt streck under dagen i månadsvyn (ljusare när bara en del av dagens tid är hanterad). Gäller oavsett inställningen.
- **Per dag och vecka i rapporterna.** Projektdagboken (*Uppställning → Per dag och vecka*) och fakturaunderlagets dagboksrader (*Dagboksrader → Per dag och vecka*): en rad per dag med dagens uppgifter sammanställda, och en summarad per kalendervecka. Med **Visa veckor utan tid** står veckor utan rapporterad tid med som *ingen rapporterad tid*. På skärmen och i PDF:en; summorna och sammanställningen är desamma som förut.
- Test: `test/enkel_test.py` (ny, körs i GitHub); `test/priser_test.py` slår på avcheckningen i sin ensamma testbok.

## 0.18.0

Filformat 11, oförändrat (personkortet har två nya valfria fält). **Arbetet med flera** – steg 3 av etapp 4. Ladda om på alla enheter i organisationen: en enhet med 0.17.x ser inte veckor som admin har öppnat åt någon annan.

- **Vems tidbok.** Administratören väljer med knappen *Din tid* ovanför veckan vems tidbok som visas – veckan, månaden, dagen, saldot och semestern gäller då den personen. Menyn visar för varje person vilka veckor de senaste tolv veckorna som inte är avcheckade. En annans tid är **skrivskyddad**: admin skriver aldrig i någon annans tid (inte heller i smartshell), utan öppnar veckan så att personen rättar själv.
- **Öppna, signera och låsa upp åt andra.** I en medarbetares tidbok har raden överst *Öppna åt Anna* och *Signera* för en avcheckad vecka och *Lås upp …* för en signerad. Det sparas i personens kort (som admin skriver) – checkar personen av igen gäller det på nytt. I smartshell: `sign v43 Anna`, `öppna v40-42 Anna Berg` (förnamn, efternamn, hela namnet eller initialer).
- **Anställning, saldo och semester** för en medarbetare ändrar admin i personens tidbok (*Anna Bergs anställning, saldo och semester …* i menyn). Medarbetaren ser sina uppgifter men ändrar dem inte.
- **Så påverkas summan tar med medarbetarnas tid.** När admin ändrar ett pris visar dialogen också medarbetarnas rapporterade tid. Admin godkänner i dialogen – också om avcheckad tid ska få det nya priset – och godkännandet sparas i personens kort. Medarbetarens app räknar om hennes egen tid nästa gång hon synkar, med ett besked; signerad och hanterad tid rörs aldrig. När omräkningen är gjord tar admins app bort den.
- **Timpris för en person i smartshell:** `proj Tennishallen 100k Anna 850` skapar projektet med Annas pris, `proj strand Anna 1100` sätter Annas pris i ett befintligt projekt från i dag (via *Så påverkas summan* när rapporterad tid berörs). Namnet tolkas bara som en person om det är en befintlig persons.
- **Projektsidans Medarbetare** visar varje person med roll, pris i projektet, timmar, belopp, öppet och veckor som inte är avcheckade – och för admin en knapp till personens tidbok.
- **Personsammanställningen** har ett val av person för admin.
- **Medarbetarens gränssnitt.** Det medarbetaren inte skriver syns men går inte att ändra: inga knappar för nytt projekt, redigera projekt eller kund, budget, hantering, roller och timpriser; bokens inställningar är skrivskyddade (tema, visning och *Spara boken* går att använda); smartshell säger ifrån för `budget`, `hant`, `uppg`, `ant`, nya projekt och kunder. Budgetens förbrukning visas bara för admin.
- Test: `test/flera_test.py` (ny, körs i GitHub).

## 0.17.2

Filformat 11, oförändrat. Synpunkterna från 27 oktober.

- **Så påverkas summan.** En prisändring som rör rapporterad tid visas i en dialog *innan* den sparas – samma dialog oavsett om priset ändras i projektet, för kunden, på en uppgift eller centralt under Inställningar. Tabellen visar per projekt och uppgift timmarna, beloppet före och efter, skillnaden och budgetens nya procent. Tid i avcheckade veckor väljs i dialogen (*Använd det nya priset* är förvalt, eller *Behåll de gamla priserna*); signerad och hanterad tid behåller sitt pris och nämns under tabellen. *Avbryt* (eller Esc) lämnar både priset och tiden orörda. Rör ändringen ingen rapporterad tid sparas den direkt som förut. Dialogen ersätter frågan *Tid med ett annat timpris* från 0.17.1.
- **Månadsvyn i tidboken.** Hela projektraden under kalendern är klickbar: projektet markeras i kalendern och smartmenyn öppnas (dagbok, fakturaunderlag, hantering, *Sluta markera i kalendern*). Projektets uppgifter fälls ut under raden och kan markeras för sig. *+ Projekt eller uppgift* markerar ett projekt som inte har tid i månaden. Klicka sedan på en dag så öppnas samma smartmeny som i veckovyn – timmar, snabbval, anteckning och Rensa – med projektets uppgifter som knappar överst (den markerade, annars den senast använda).
- **Enter till smartshell.** Trycker du Enter när inget fält, ingen knapp, meny eller dialog har fokus hamnar markören i smartshell.
- **Startruta i stället för exempelboken.** Första gången (ingen egen bok på enheten och inte inloggad) väljer du *Logga in och synka*, *Öppna en bok från fil* eller *Starta en ny bok* – och den som har en inbjudningskod kan skapa ett konto. *Titta på exempelboken* finns som länk under valen och i Sisyfos-menyn.
- Test: `test/manad_test.py` (ny, körs i GitHub) – månadsvyn, Enter och startrutan; `test/priser_test.py` utökat med dialogen, Avbryt och Esc.

## 0.17.1

Filformat 11, oförändrat. Rättningar efter test av 0.17.0.

- **Timpriser bakåt i tiden.** Ett pris som först sattes *från i dag* gick inte att rätta till *från början* eller ett tidigare datum utan att ändra beloppet – Sisyfos såg ingen ändring, och tiden som redan var rapporterad behöll det gamla priset tills rutan rensades. Nu räknas det som en ändring när priset skrivs om eller datumet byts, och rapporterad tid från datumet med ett annat sparat pris får det nya priset.
- **Avcheckad tid frågas om.** Finns det tid i avcheckade veckor med ett annat pris visar Sisyfos en varning och låter dig välja: *Använd det nya priset* eller *Behåll de gamla priserna* (med Ångra). Signerad tid behåller sitt pris (lås upp veckan först), hanterad och fakturerad tid räknas aldrig om.
- **Rensa i egenskapspanelen** – samma som *Rensa rutan* i smartmenyn.
- **Snabbknappar för tiden i smartmenyn** (½, 1, 2, 4 och 8 timmar), som i egenskapspanelen.
- **Panelens rubrik leder till projektsidan** – klicka på projektnamnet, numret, uppgiften eller timpriset överst i egenskapspanelen.
- **Projekt › Månader:** hela raden öppnar menyn, inte bara månadens namn.
- **`db strand`** visar projektdagboken för all ohanterad tid i projektet, inte bara innevarande månad. En månad anges som förut (`db okt strand`).
- **Projektdagboken i ny uppställning:** tiden grupperas per medarbetare (när fler än en har tid i perioden) och per uppgift med à-pris, timmar och belopp, och under varje uppgift datum, anteckning, timmar och belopp. Sist en sammanställning per medarbetare (eller per uppgift för den som är ensam) och totalsumman. Samma på skärmen och i PDF:en.
- Arbetet med flera personer (välja vems tidbok, signera åt andra med mera) kommer i 0.18.0.

## 0.17.0

Filformat 11 – **timpriser med datum, på kund och uppgift, och signering efter behov**. Böcker i format 10 och äldre uppgraderas när de öppnas, och inga belopp ändras. Ladda om på alla enheter: en enhet med 0.16.x kan inte öppna boken efteråt och säger att den kommer från en nyare version.

- **Timpris på kunden och på uppgiften.** Ordningen är bok → kund → projekt → du i projektet → uppgift, och det mest specifika priset gäller. Kunden får pris per roll (*Redigera kund → Timpriser för kunden*), uppgiften ett pris för alla roller (rutan *kr/h* på uppgiftens rad i *Redigera projekt*).
- **Priset gäller från ett datum.** När ett pris ändras väljer du *från* ett datum (i dag som standard) eller *från början*. Ett pris med datum blir en prislista: tid som skrivs in i efterhand för en tidigare dag får priset som gällde då. Prislistan visas under priserna, i Inställningar och på projektsidan.
- **Olåst tid följer prislistan.** Förut behöll varje tidpost priset den fick när den skrevs in, även när priset varit fel från början. Nu får de egna tidposter som inte är avcheckade, signerade eller hanterade det nya priset från datumet – låst tid behåller sitt. Beskedet säger hur många poster som räknades om, och *Ångra* lägger tillbaka priset och posterna. En prisändring från en annan enhet (eller från organisationens admin) räknar om den här enhetens olåsta tid vid synken.
- **Centralt pris** under *Inställningar → Roller och timpriser* frågar från när det nya priset gäller.
- **Signering behövs inte för den som är ensam.** Inställningen *Avcheckning och signering* (ny i Inställningar) är av som standard när boken har en person: knapparna *Signera som administratör* syns inte och avcheckning räcker – som förut för att hantera och fakturera. Med flera personer är den på. Redan signerade veckor syns som förut.
- **En signerad vecka kan låsas upp.** Administratören kan låsa upp en signerad vecka (veckans status → *Lås upp veckan …*, eller `öppna v43` i smartshell) efter en bekräftelse – veckan blir öppen och tiden kan rättas. Hanterad och fakturerad tid förblir låst. Texterna säger inte längre att en signerad vecka är slutgiltig.
- README (*Timpriser*, *Avcheckning och signering*, *Filformat*) uppdaterad. Arbetet med flera personer (välja vems tidbok, signera åt andra med mera) kommer i 0.17.1.
- Test: `test/priser_test.py` (ny, körs i GitHub) och `test/bocker/format-11.json`.

## 0.16.1

Filformat 10, oförändrat. **Organisationer på servern** – etapp 4, andra steget: flera personer i samma bok. Är du ensam och vill fortsätta så märks ingen skillnad. Servern (`api.php`) är ny och måste ligga ute samtidigt som appen (publiceringen gör det).

- **Gör boken till en organisation** under *Inställningar → Spara boken → Spara på webben → Organisation*, med en kod från den som driver servern. Du blir organisationens admin och boken flyttar från ditt konto till organisationen; dina andra enheter följer med vid nästa synk (ändringar som inte var synkade slås ihop).
- **Bjud in en medarbetare.** Personen läggs in i boken (namn, initialer, roll, anställningsform) och får en kod som gäller en gång i 30 dagar. Upp till 10 personer per organisation, admin inräknad. En kod kan tas bort eller bytas mot en ny.
- **Medarbetaren går med** med *Skapa konto* och koden – eller *Gå med i en organisation …* med ett befintligt konto – och får en personlig nyckel. Sparindikatorn säger *Väntar på att admin tar in dig i boken*.
- **Admin tar in personen** med *Ta in i boken …*, som visar nyckelns fingeravtryck att jämföra med personens enhet. Därefter krypteras registret, personens kort och tidlogg också till personen.
- **Varje del för sig på servern.** Registret, fakturorna, personkorten och tidloggarna sparas var för sig, och servern kontrollerar skribenten: registret, fakturorna och korten bara admin, en tidlogg bara personen själv (admin förvaltar den tills personen har börjat rapportera). En enhet hämtar bara de delar som är krypterade till personen och skickar bara de delar personen skriver och som har ändrats. Krock bara när samma del har ändrats på två ställen.
- **Medarbetaren** ser projekt, kunder och timpriser, sitt kort och sin egen tid – inte kollegornas tid, budgetens förbrukning eller fakturorna (fliken *Fakturor* syns inte). En ändring i något annat än den egna tiden tas bort vid nästa synk, med ett besked.
- **Registrets nyckel fästs på enheten** första gången organisationens bok hämtas; byts den stoppas synken. Admins enhetsnyckel gäller i registret (också när boken en gång importerats med en äldre nyckel).
- **Ta bort en medarbetare.** Personen når inte boken längre och delarna krypteras om utan henne eller honom; tiden ligger kvar.
- **Inloggning med flera böcker.** Har kontot både en egen bok och organisationer får du välja vilken som öppnas.
- **Radera kontot**: en medarbetare går ur organisationen, en admin tar bort organisationen (medarbetarna behåller sina konton).
- **Serverns ägare** skapar koder för ett konto eller en organisation och ser organisationerna (namn, admin, antal personer, utrymme) under *Administrera servern*.
- Servern sparar inga tidigare versioner av en organisations bok än.
- README (*Organisationer*, *Servern*, *Data och integritet*) och Data och integritet i appen beskriver det nya. Kvar till 0.16.2: välja vems tidbok admin ser, vem som inte har checkat av, signera och öppna åt andra, smartshell åt andra och *Medarbetare* på projektsidan.
- Test: `test/api_test.py` provar organisationerna på servern (koder, taket på 10, vem som får skriva vilken del, krock per del, att en medarbetare bara får sina delar, borttagning, radering); `test/org_test.py` (ny, körs i GitHub) provar en organisation i tre webbläsare – admin på två enheter och en medarbetare.

## 0.16.0

Filformat 10 – **grunden för flera personer** (etapp 4, första steget). Är du ensam i boken märks ingen skillnad. Böcker i format 9 och äldre uppgraderas när de öppnas. Ladda om på alla enheter: en enhet med 0.15.x kan inte öppna boken efteråt och säger att den kommer från en nyare version.

- **Organisationen.** Boken får ett organisations-id (`register.org`), räknat ur bokens skapad-datum så att samma bok får samma id på alla enheter.
- **Boken i delar.** När boken krypteras delas den i delar med en skribent var: registret (admin skriver, alla läser), fakturorna och det som rör budgetens förbrukning (bara admin), ett personkort per person med anställning, saldo, semester och signerade veckor (admin skriver, personen och admin läser) och en tidlogg per person (personen skriver, personen och admin läser). Så blir det möjligt att en medarbetares tid bara syns för personen själv och admin, och att varje fil har en enda skribent.
- **En personlig nyckel.** Varje person får ett nyckelpar för kryptering (ECDH P-256) och ett för signering (ECDSA P-256), första gången boken sparas krypterad – som kopia eller på webben. De offentliga nycklarna står i registret, de privata i en nyckelring som låses med boknyckeln och följer med varje krypterad fil. *Inställningar → Spara boken → Kryptering* visar nyckelns fingeravtryck.
- **Krypterad fil version 2.** Varje del krypteras med en egen nyckel som låses till varje läsare (som *age*) och signeras av skribenten; en ändrad del eller en del från fel skribent upptäcks när filen öppnas. Gäller både kopior som fil och boken på webben. Krypterade kopior från 0.12.0–0.15.1 (version 1) öppnas som förut. Servern behöver inte ändras.
- **Två enheter samtidigt.** Uppgraderar telefonen och datorn samtidigt och skapar var sin nyckel kommer de överens om den äldsta.
- Synken jämför böckernas innehåll i stället för fältens ordning.
- README (*Kryptering*, *Filformat*) och Data och integritet beskriver det nya. Planen för resten av etapp 4: servern med organisationer och inbjudningar (0.16.1) och arbetet med flera – välja vems tidbok, signera åt andra, smartshell åt andra (0.16.2).
- Test: `test/delar_test.py` (delning fram och tillbaka, att registret saknar fakturor, personkort och budgetens förbrukning, kryptering till rätt läsare – en medarbetare ser inte fakturorna eller någon annans tid –, ändrad del, nyckelkrock, nyckelringen mellan enheter, import av version 2; körs i GitHub), `test/bocker/format-10.json` och `test/bocker/krypterad-2.sisyfos`. `webb_test.py` kontrollerar att filen på servern är version 2 och att båda enheterna har samma nyckel.

## 0.15.1

Filformat 9, oförändrat – betalningarna, kundens land och fakturans momsläge är nya valfria fält. Fakturor utfärdade i 0.15.0 och deras kontrollsummor ändras inte. Ladda om på alla enheter: en enhet med 0.15.0 behåller de nya uppgifterna vid synken men visar dem inte.

- **Betalstatus.** *Rapporter → Fakturor* visar om en faktura är obetald, förfallen (med antal dagar), betald eller krediterad, och filtren *Alla*, *Obetalda* och *Förfallna*. *Betald …* noterar datumet då pengarna kom (inte i framtiden, inte före fakturadatumet), med Ångra; datumet går att ändra eller ta bort. En kreditfaktura för en redan betald faktura visas som *att betala tillbaka* tills den markeras som återbetald; annars är den kvittad mot originalet. Panelen visar obetalt, förfallet och att betala tillbaka. Arkivets CSV har kolumnerna *Moms*, *Status* och *Betald*, och JSON-filen betalningarna. Betalningarna sparas i `register.payments`, utanför de frysta fakturorna.
- **Kunder i andra EU-länder.** Kunden får fältet *Kunden finns i* (Sverige, ett annat EU-land, utanför EU). Ett EU-företag kräver momsregistreringsnummer med utländsk landskod. Fakturan får **omvänd betalningsskyldighet**: 0 % moms, texten *Omvänd betalningsskyldighet (reverse charge)* och båda momsnumren; utkastet påminner om periodisk sammanställning och om att tjänster som rör en fastighet i Sverige ändå har svensk moms.
- **Kunder utanför EU.** Fakturan får 0 % moms och texten att tjänsten är omsatt utanför Sverige.
- **Momsläget** väljs efter kunden och kan ändras i utkastet (*Svensk moms*, *Omvänd betalningsskyldighet*, *Ingen svensk moms*); det fryses på fakturan och följer med en kreditfaktura. Betal-QR kommer bara med på fakturor med svensk moms, och utfärdandet varnar när en utländsk kund inte kan betala till IBAN.
- **SIE-export.** *Exportera SIE …* ger en SIE 4I-fil (PC8) med fakturorna och – valfritt – betalningarna som verifikationer: kundfordringar mot försäljning och utgående moms per momssats, försäljning till EU och utanför EU på egna konton, öresavrundning, och bank mot kundfordringar för betalningarna. Kontona följer BAS och kan ändras, liksom verifikationsserien. Nästa export föreslås börja dagen efter den förra, och dialogen varnar när perioden överlappar.
- **Kreditering och överlappande perioder.** *Lås upp tiden* låser nu bara upp den tid som ingen annan okrediterad faktura omfattar.
- På telefon staplas raderna i fakturalistan, så att knapparna får plats.
- Momsregistreringsnummer för kunder får nu vara 4–15 tecken med landskod (t.ex. ATU12345678, DE123456789).
- README (*Fakturor*) och Data och integritet beskriver det nya.
- Test: `test/faktura2_test.py` (betalstatus, filter, Betald … med Ångra, EU-kund och kund utanför EU med PDF:ernas texter, SIE-filen – kodning, att varje verifikation går jämnt ut, konton, period – och att fakturorna från 0.15.0 är oförändrade; körs i GitHub).

## 0.15.0

Filformat 9 – **riktiga fakturor** som tillägg. Böcker i format 8 och äldre uppgraderas när de öppnas; inget annat ändras. En enhet med en äldre version av appen kan inte öppna boken efteråt (ladda om sidan så hämtas den nya).

- **Fakturor är av tills de slås på** – i guiden för ny bok (nytt steg *Fakturor* före *Klart*) eller under *Inställningar → Fakturor*. Villkoren måste godkännas först: en utfärdad faktura är räkenskapsinformation som ska sparas i sju år, kan inte ändras eller tas bort, numren löper i en obruten serie, och Sisyfos är fortfarande inget bokföringsprogram. Godkännandet sparas med datum och vem.
- **Uppgifter:** momsregistreringsnummer (föreslås ur org.nr), bankgiro, plusgiro, IBAN och BIC, Swish, betalningsvillkor, dröjsmålsränta, *Godkänd för F-skatt*, text före numret och första nummer, OCR, betal-QR, öresavrundning och en text längst ner. Kunden kan ha eget momsnummer och egna betalningsvillkor.
- **Skapa faktura** i fakturaunderlaget gör ett utkast av kundens eller projektets öppna tid. Utkastet går att ändra – kund (även hämtad från en annan kund), datum, villkor, referenser, rader och egna rader, momssats och meddelande – och förhandsgranska som PDF. *Tom faktura* för en faktura utan tid.
- **Utfärda** ger nästa nummer, fryser fakturan (säljarens och köparens uppgifter, rader, belopp, OCR och loggan kopieras in), låser tiden i underlaget och laddar ner PDF:en. Varnar om tiden har ändrats sedan utkastet skapades.
- **Kreditera** utfärdar en kreditfaktura med negativa belopp som hänvisar till originalet, och kan låsa upp tiden igen. Att häva hanterad tid som ingår i en faktura ger en varning.
- **Fakturans PDF** har det en fullständig faktura ska innehålla, betalningsruta med bankgiro/plusgiro/IBAN, OCR och betal-QR, och säljarens uppgifter i sidfoten. Samma faktura ger alltid samma PDF – utan utskriftsdatum, med en kontrollsumma (sha256). Momssatsen 0 % ger texten *Undantag från momsplikt*.
- **OCR** med kontrollsiffra eller med längd- och kontrollsiffra (Luhn, modulus 10), efter avtalet med banken, och en ruta som kontrollerar ett nummer.
- **Numren och synken:** med boken på webben synkas den före och efter utfärdandet. Två enheter som ändå ger samma nummer samtidigt rättas när böckerna slås ihop – den som utfärdades senare får nästa lediga nummer, likadant på båda.
- **Rapporter → Fakturor:** utkast och utfärdade fakturor, PDF igen, kreditera, och **arkiv** – en zip per år med alla PDF:er, en CSV och en JSON-fil. Panelen visar årets summor, nästa nummer och påminner om år vars arkiv inte är nedladdat.
- QR-koderna kan nu vara större (version 1–10), så att betalningsuppgifterna ryms.
- Data och integritet och README (*Fakturor*) beskriver tillägget.
- Test: exempelbok `test/bocker/format-9.json` (fakturorna ska vara oförändrade och kontrollsummorna stämma), `test/faktura_test.py` (påslag, utkast, utfärdande, PDF, kreditering, arkiv, varning, telefon, guiden – körs i GitHub), `webb_test.py` (en faktura på varje enhet ger nummer i följd).

## 0.14.0

Filformat 8 – en migrering för allt som väntat på ett nytt format. Böcker i format 7 och äldre uppgraderas när de öppnas; en enhet med en äldre version av appen kan inte öppna boken efteråt (ladda om sidan så hämtas den nya). Samma bok uppgraderad på två enheter slås ihop utan dubbletter.

- **Hantera valfri period.** Hanterad tid kan nu vara vilken period som helst – mitt i en månad, två månader eller 28 september – 3 oktober – i stället för bara hela månader. Från månadsmenyn (*Hantera en annan period …*), projektdagboken med *Egen period*, fakturaunderlaget och projektsidan, eller med smartshell: `hant 1/10-15/10 strand`, `hant v40-42 strand`, `häv 5/10-10/10 strand`. Det som redan är hanterat rörs inte, perioder kant i kant slås ihop och att häva en del delar perioden. Befintliga hanterade månader följer med oförändrade.
- **Fakturaunderlaget markerar hela underlaget som hanterat** – från den äldsta öppna tiden som ingår till periodens slut, per projekt. Förut bara månader som helt ingick.
- **Projektsidan: Hanterad tid** listar de senaste hanterade perioderna med timmar, belopp och *Häv*, och knappen *Hantera en period …*. Månadsöversikten och projektets månader visar en delvis hanterad månad med ett ljusare lås och perioden (t.ex. *1–15 okt*).
- **Dagsanteckning** – en kort text för hela dagen, t.ex. *studieresa Sthlm*. Skrivs i dagvyn, i panelen för en dag eller med `dag tor studieresa Sthlm` (`dag mån-fre …` för flera dagar, `dag bort tor` tar bort). Syns i veckans dagrubriker, i månadsvyns dagrutor och i personsammanställningen (skärm och PDF). Sparas som händelse i din tidlogg och låses med veckan.
- **Egna kommandon i smartshell.** `förk dbn = db ner` gör att `dbn okt strand` laddar ner dagboken; `förk bort dbn` tar bort det. Listas och ändras i dialogen *Smartshell och förkortningar* och i förteckningen. De tidigare inbyggda `db-rapp`, `db-rp` och `dbrapp` blir egna kommandon i befintliga böcker (och kan tas bort).
- **Inställningar per enhet.** Tema, panelens bredd, kompakt läge, utfällda rader, helgen och listornas filter sparas på varje enhet och synkas inte längre med boken – telefonen kan ha mörkt tema och datorn ljust. Första gången tas värdena från boken, så inget ändras vid uppgraderingen.
- **Enhets-id på händelser.** Varje ändring i tidloggen märks med ett slumpat id för enheten (`dev`) – grunden för synk per enhet när fler personer kommer.
- Data och integritet och README beskriver dagsanteckningar, enhets-id och inställningarna per enhet.
- Test: exempelbok `test/bocker/format-8.json`; `webb_test.py` kontrollerar att dagsanteckningar och hanterade perioder synkas men inte temat.

## 0.13.2

Småjusteringar efter test och snabbare med stora böcker. Filformatet är oförändrat (7) – det som sparas om löpande-tipset ligger i projektets befintliga fält `notices`.

- **Menyknappen ligger till höger på telefon**, efter knappen *Alfa · Skicka synpunkter*. Stängknappen i menyn som öppnas sitter på samma ställe.
- **Löpande räkning – påminn senare eller visa inte.** Tipset om att skicka en budget (panelen och projektsidan) har knapparna *Påminn senare* (om en vecka, en månad eller tre månader) och *Visa inte i projektet*, båda med Ångra. Medan tipset vilar visas bara en diskret rad med upparbetat belopp och *Visa tipset nu*/*Visa tipset igen*. När påminnelsen kommer visas den överst i tidboken med *Ange budget*, *Påminn senare* och *Visa inte igen*.
- **Snabbare med många års tid.** Summorna per projekt och per dag räknas nu i ett svep över boken och sparas tills något ändras, i stället för ett svep per projekt och dag. Med en testbok på tio år (11 500 tidposter, 250 projekt) gick Projekt-sidan från cirka 210 till 60 ms, Kunder från 150 till 40 ms och ett tangenttryck i en anteckning från 50 till 16 ms. Uppslag av projekt, kunder och roller på id går också snabbare. Allt som visas är oförändrat – kontrollerat genom att jämföra skärmarna i 0.13.1 och 0.13.2 med samma böcker.
- **Release-zip:** zippen innehåller nu också `api.php`. Ligger taggen på fel commit (GitHub föreslår main, som kan ha hunnit få en nyare version) säger körningen vilken commit som har versionen och hur releasen rättas. Kan köras för hand med en annan commit.
- **Arbetsflödena** använder versioner av GitHubs actions som kör på Node 24, och testerna körs på Ubuntu 24.04. Publiceringen visar om webbhotellet skickar `index.html` komprimerad.

## 0.13.1

- **Adminnyckeln får innehålla å, ä, ö och andra tecken.** Nyckeln skickas nu URL-kodad till servern. Förut gav å, ä och ö *Fel adminnyckel*, och tecken som € eller typografiska citattecken gav *Ingen kontakt med servern*. Mellanslag och radbrytningar före och efter nyckeln (t.ex. när den klistrats in i GitHub) räknas inte.

## 0.13.0

Spara på webben – krypterad synk för en person på flera enheter. Filformatet för boken är oförändrat (7), och den krypterade filen är samma omslag som i 0.12.0.

- **Spara på webben** under *Inställningar → Spara boken*: skapa konto med inbjudningskod, e-postadress och lösenord, eller logga in på en ny enhet. Boken krypteras på enheten innan den skickas – servern ser e-postadressen och en krypterad fil, aldrig innehållet eller lösenordet.
- **Synk** några sekunder efter varje ändring, vid start, när fönstret får fokus och när nätet kommer tillbaka. Fungerar utan nät; ändringarna skickas sedan. Sparindikatorn uppe till höger visar *Synkad 10:42*, *Synkar …*, *Offline – synkas när nätet finns* eller *Inloggningen har gått ut*.
- **Ändringar på två enheter slås ihop.** Tidposter, projekt, kunder och anteckningar från båda kommer med. Har samma sak ändrats olika behålls den här enhetens version, och en dialog låter dig välja den andra enhetens. En ögonblicksbild tas före sammanslagningen.
- **Inloggning på en enhet som redan har en bok:** välj att öppna boken från webben (en ögonblicksbild tas först) eller slå ihop dem.
- **Tidigare versioner:** servern sparar de tio senaste; en äldre version kan öppnas igen.
- **Byt lösenord** byter också inloggningen på webben, med möjlighet att logga ut dina andra enheter. Ny återställningsnyckel och nytt lösenord följer med till de andra enheterna vid nästa synk.
- **Logga ut** (boken ligger kvar – eller tas bort med ögonblicksbilder och nycklar) och **radera kontot** med allt på servern.
- **Administrera servern** (med adminnyckeln, sparas inte): skapa och ta bort inbjudningskoder, se och ta bort konton. Länk i avsnittet och `webb admin` i smartshell.
- **Smartshell:** `synk` synkar nu, `? synk` visar läget, `webb` öppnar inställningarna.
- **Servern** `api.php` (publicerad redan före versionen): PHP 8 utan databas, data utanför webbroten, inbjudningskoder, versioner med krockkontroll, kvot 20 MB per konto, broms för felaktiga inloggningar. Se README, *Spara på webben* och *Egen server*.
- **Data och integritet** och README beskriver vad servern sparar och ser, med ett ärligt förbehåll om att appen hämtas från samma server.
- Påminnelsen om att spara kopia som fil visas inte när boken synkas med webben.
- Test: `test/webb_test.py` kör två webbläsare mot `api.php` på en lokal PHP-server – konto, inloggning, sammanslagning, krock, lösenordsbyte, admin, utloggning och radering.

## 0.12.1

Rättningar efter test. Filformatet är oförändrat (7).

- **Återställningsnyckeln ryms på telefon.** På smala skärmar ligger QR-koden överst, nyckeln centrerad under och knapparna i full bredd – inget sticker ut ur rutan längre.
- **Filväljaren i Importera bok följer temat.** Webbläsarens egen knapp är ersatt av en knapp i appens stil (*Välj fil …*) med filnamnet bredvid, rätt placerad i fältet och läsbar även i mörkt tema.

## 0.12.0

Krypterad kopia – första steget mot lagring på webben. Filformatet för boken är oförändrat (7); den krypterade filen är ett eget, versionerat omslag (`sisyfos-krypterad`, version 1).

- **Kryptering** under *Inställningar → Spara boken*: välj ett lösenord, få en **återställningsnyckel** (visas en gång, PDF med QR-kod att skriva ut) och bekräfta med de fyra sista tecknen.
- **Spara krypterad kopia** (`.sisyfos`) i avsnittet, i Sisyfos-menyn och med `kopia krypt` i smartshell. AES-256-GCM, lösenordet sträcks med PBKDF2-SHA-256 (600 000 varv), innehållet packas med gzip.
- **Importera bok** öppnar krypterade kopior med lösenordet eller återställningsnyckeln. Med återställningsnyckeln får du välja ett nytt lösenord direkt. Krypteringen följer med till den nya enheten.
- **Byt lösenord** (med det gamla eller med återställningsnyckeln), **ny återställningsnyckel** och **stäng av** – utan att boken krypteras om.
- **Data och integritet** och README beskriver krypteringen.

## 0.11.2

Rättning efter test. Filformatet är oförändrat (7).

- **Rapportförslagen ligger under val och knappar** i Projektdagbok och Fakturaunderlag (och Öppen tid i enkelt läge), med rubriken *Rapportförslag* ovanför knapparna. Förut låg de över projekt- och datumväljaren och syntes dåligt.

## 0.11.1

Småjusteringar. Filformatet är oförändrat (7) – standarduppgiften sparas som ett nytt, valfritt fält (`book.defaultTasks`).

- **Nya projekt får en uppgift, Utredning**, i stället för Skiss och Bygglov. Vilka uppgifter nya projekt ska få anges i guiden för ny bok och under *Inställningar → Nya projekt*.
- **Lägesknapp** bredvid temaknappen: *Enkelt | Fullt* byter läge direkt, med Ångra.
- **Rubriken blir "Fakturaunderlag och dagbok"** när dagboksrader är ikryssade, på skärmen, i PDF:en och i filnamnet.
- **Månadsöversikten:** projektets namn eller nummer går till projektsidan, kundnamnet till kunden, och ett klick någon annanstans på raden öppnar en meny (projektet, kunden, tidboken, dagboken, all öppen tid, fakturaunderlag). Månadsmenyn har också *Gå till projektet*.
- **Förslag på rapporter:** överst i Projektdagbok och Fakturaunderlag (och Öppen tid i enkelt läge) visas det som har öppen tid, äldst först – ett klick tar fram rapporten.
- **Smartshell – timpris i `proj`:** `proj Tennis 100k 850` eller `proj Golf 850/h` (även `850 kr/h`). Ett tal direkt efter budgeten är timpriset; med `/h` kan det stå var som helst.
- **Signera från tangentbordet:** bekräftelsen har en ruta där `sign` eller `ok` + Enter signerar och Esc avbryter. Fokus går tillbaka till smartshell.
- **Data och integritet:** ny ruta (Sisyfos-menyn, Om Sisyfos, Synpunkter och *Spara boken*) som beskriver vilken data boken innehåller, var den sparas, vad som skickas och vem som ansvarar för vad. Samma text står i README.

## 0.11.0

Enkelt läge. Filformatet är oförändrat (7) – läget sparas som ett nytt, valfritt fält i boken (`book.mode`) som äldre versioner bortser från.

- **Enkelt läge** för den som fakturerar sin egen tid: bara projekt med timpris och budget, intern tid och en rapport över öppen tid. Kunder, roller, normtid, kompsaldo, semester och frånvaro döljs. Väljs i guiden för ny bok eller under *Inställningar → Läge* och kan bytas fram och tillbaka utan att något försvinner.
- **Timpris direkt på projektet** i enkelt läge, i Nytt projekt och Redigera projekt. Priset syns på projektkortet, projektsidan och raden i veckan.
- **Rapporten Öppen tid**: alla projekt eller ett projekt, till och med vald månad, med summa per projekt, moms och summa inkl. moms – PDF, CSV och *Markera som hanterat*.
- **Fakturaunderlaget** (även i fullständigt läge) kan nu gälla *Alla projekt* och visa **dagboksrader** med datum och anteckning för varje projekt.
- Smartshell: `kund`, `pers` och `översikt` säger vänligt att de finns i fullständigt läge; förteckningen visar bara det som går att använda.

## 0.10.0

Fakturaunderlag. Filformatet är oförändrat (7).

- **Ny rapport: Fakturaunderlag.** Öppen debiterbar tid för en kund (alla projekt) eller ett projekt, summerad per uppgift, roll och timpris, med moms och summa inkl. moms och kundens fakturaadress, org.nr och referens. Som standard tas all äldre öppen tid med.
- **PDF och CSV.** CSV-filen har semikolon och decimalkomma och öppnas rätt i Excel – en rad per projekt, uppgift och pris, färdig att föra in i bokföringsprogrammet.
- **Markera som hanterat** direkt från underlaget låser alla månader som helt ingår i det, med en Ångra. Månader där projektet har tid utanför underlaget hanteras inte och visas för sig.
- Genvägar: knappen *Fakturaunderlag* på kund- och projektsidan och i månadsmenyn. Panelen visar vad underlaget innehåller och vilka kunder som har öppen tid.
- **Smartshell:** `fakt strand`, `fakt kund smeden`, `fakt ner fm strand` (PDF), `fakt csv öppet strand`. Även `fu`.

## 0.9.1

Småjusteringar. Filformatet är oförändrat (7).

- **Inställningar är lika breda som övriga sidor**, så att innehållet inte hoppar när man byter sida.
- **Asterisk för det som krävs** i guiden för ny bok, Ny kund, Nytt projekt, Redigera projekt och Inställningar, med en förklarande rad i varje formulär.
- **"Spara" i stället för "säkerhetskopia"**: menyn har *Spara kopia som fil* (direkt) och *Spara och återställ …*, avsnittet i Inställningar heter *Spara boken*, och knapparna har en diskett i stället för hänglås.

## 0.9.0

Smartshell. Filformatet är oförändrat (7).

- **Smartanteckningen heter nu smartshell** och står överst på alla sidor – på dator fäst när man rullar. Tid skrivs som förut, med timmarna först.
- **Kommandon med verbet först**, sedan period och projekt: `ch v43` checkar av, `öppna v43`, `sign v43` (med bekräftelse), `db okt strand` visar projektdagboken och `db ner okt strand` laddar ner den, `db ner öppet strand` tar all öppen tid, `pers fv`, `översikt 2025`, `hant fm strand` och `häv okt strand`.
- **Skapa och ändra**: `proj …` öppnar ett projekt eller skapar det med budget och kund (`proj Kv. Lärkan 2 100000 Diamanten`), `kund …` öppnar eller skapar en kund, `uppg`, `ant`, `budget`, `aktiv`/`inaktiv`/`avsluta`.
- **Frågor** med `?`: `? strand`, `? öppet`, `? saldo`, `? v43`, `? okt` – svaret visas i egenskapspanelen.
- **Perioder** överallt: `idag`, `tor`, `15/10-22/10`, `v40-43`, `fv`, `okt`, `sept-okt`, `fm`, `sept-`, `2026`, `öppet`. Bara en period hoppar dit i tidboken.
- Namn med siffror fungerar: en budget är minst fyra siffror, `100 000`, `100k` eller `löp`; annars skrivs namnet inom citattecken.
- Raden under fältet säger alltid vad Enter gör. Nästan allt kan ångras direkt. **Tab** fyller i kommandon, projekt och kunder; **pil upp** hämtar tidigare rader (sparas bara i webbläsaren).
- **Förteckningen över kommandon** visas i egenskapspanelen när man klickar i fältet, med det kommando man skriver överst. Klick på ett exempel lägger in det. På telefon öppnas den med `?`.
- Egna förkortningar för kommandon kommer med nästa filformat; förkortningar för projekt och uppgifter finns som förut.

## 0.8.1

Egenskapspanelen på alla sidor. Filformatet är oförändrat (7).

- **Panelen finns på alla sidor**, så att innehållet inte hoppar när man byter sida. Utfällt eller infällt läge sparas och är detsamma överallt.
- Utanför tidboken visar panelen läget på sidan och kort hjälp: projekt och kunder att fakturera (äldst först) och budgetar som snart tar slut i listorna, öppna månader med "redo"-status på projektsidan, innehållsförteckning i Inställningar.
- **Projektdagboken**: panelen visar äldsta ohanterade tid och hur mycket öppen tid som ligger före, i och efter den valda perioden, med knappar för att börja perioden vid den äldsta öppna tiden eller ta med all öppen tid. Projektsidan har knappen *Dagbok för all öppen tid*.
- **Redan hanterad tid i dagboken**: rader som ingår i en hanterad månad är gråa, på skärmen och i PDF:en, och sammanställningen visar "varav redan hanterat".

## 0.8.0

Sparad semester per år. **Nytt filformat 7** – böcker från tidigare versioner uppgraderas när de öppnas (en ögonblicksbild tas först). En bok som sparats i 0.8 kan inte öppnas i 0.7.

- Semesterkontot räknar själv vid varje årsskifte: årets dagar tas ut först, därefter sparade dagar, äldsta först. Outtagna dagar sparas – högst dagarna utöver de 20 som ska tas ut och högst 5 per år – och resten betalas ut som semesterlön. Sparade dagar som är äldre än 5 år betalas ut.
- Reglerna (dagar som ska tas ut, högst sparade per år, antal år) går att ändra efter kollektivavtal och gäller hela boken.
- Semestern kan visas som en pott eller som årets dagar och sparade för sig, med sparade dagar per år (år 1–5) och sista dag att ta ut dem.
- Sparade dagar anges per år, både i *Anställning, saldo och semester* och i guiden för ny bok ("Har du sparad semester från tidigare år?").
- Uppgradering: den tidigare "Sparade dagar in i året" blir sparade dagar från förra semesteråret.

## 0.7.1

Små justeringar. Filformatet är oförändrat (6).

- Vyerna ligger i ordningen **Månad – Vecka – Dag**.
- Avcheckade och signerade veckor markeras med fasta färger i stället för streck: grönt för avcheckad, blått för signerad (veckonummer och dagrutor i månadsvyn, veckans statusknapp och ruta).
- **Redo att hanteras**: projektsidans månader och månadsvyns projekttabell visar för avslutade månader om alla timmar ligger i avcheckade veckor ("redo") eller vilka veckor som inte är avcheckade. Månadsmenyn säger detsamma, och den som markerar en månad som hanterad varnas om veckor inte är avcheckade.

## 0.7.0

Trygg lagring och månadsvy. Filformatet är oförändrat (6) – böcker från 0.6 öppnas direkt och kan fortfarande öppnas i 0.6.

**Lagring och säkerhetskopior**
- Boken sparas i webbläsarens databas (IndexedDB) med en spegel i localStorage. Vid start väljs det senast sparade, så boken finns kvar även om det ena lagret rensas.
- Sisyfos ber om beständig lagring.
- Ögonblicksbilder före dagens första ändring (14 dagar) och före import, ny bok, exempelboken, återställning och uppgradering (12 st). Kan återställas och laddas ner under *Inställningar → Säkerhetskopior*.
- Påminnelse om säkerhetskopia (standard efter en vecka, kan ändras eller stängas av).
- Autospar till en vald mapp i Chrome och Edge på dator, med en kopia per dag.
- En bok som inte kan öppnas – eller som kommer från en nyare version – skrivs aldrig över. Den kan sparas som fil direkt från felmeddelandet.
- Två flikar med Sisyfos skriver inte över varandra: den andra fliken läser in det senaste.

**App och offline**
- Installeras som app (PWA) och startar utan nät. Favicon och appikoner.

**Tid**
- Ny **månadsvy**: kalender med tid per dag i projektfärger, veckornas status (avcheckad, signerad, inte avcheckad), månadens nyckeltal och tid per projekt. Klicka på en dag, ett veckonummer eller ett projekt.
- Projektsidan: klick på en månad → **Gå till tidboken**, som öppnar månadsvyn med projektet markerat.

**Övrigt**
- *Öppet* är orange så länge de öppna timmarna bara finns i innevarande månad, och en mindre mättad röd när äldre månader väntar på att faktureras.
- Färgval direkt i *Nytt projekt*.
- "Alfa" med versionsnummer i knappen uppe till höger.
- Synpunktsformuläret (`feedback.php`): kuvertavsändare, Message-ID och Date sätts så att Gmail tar emot vidarebefordrade brev.
- Rättat: den orange ringen för tider utan anteckning hamnade längst upp till höger på sidan i tabeller.

## 0.6

Kund- och projektsidor, öppet/hanterat, guide för ny bok, inbyggda typsnitt, filformat 6.
