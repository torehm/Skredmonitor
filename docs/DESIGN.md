# Design for Skredmonitor

## Dagens grensesnitt

Dashbordet er en statisk HTML-side som leser `data.json` ved innlasting. Områdevalget styrer mediesaker og NVE-varsler. «Hele Vestland» inkluderer også mediesaker merket `annet`. Kildevalget gjelder mediesaker, og utelater skjulte saker fra både kart og liste.

Fra 1050 piksler bredde vises kart og liste sammen som standard. Brukeren kan også velge separate visninger. Under denne bredden vises liste som standard. Region, visning, tema, skjulte kilder og siste besøk lagres i nettleseren. Tema følger systemet frem til brukeren velger lyst eller mørkt.

## v0.2.0

- NVE/Varsom har en fast plass over kart og liste. Sammendraget viser høyeste aktive nivå for valgt område, og detaljene viser gyldighet for aktive, kommende og utløpte varsler samt varsler med ukjent gyldighet. Kilde- og datafeil får en egen status.
- Mediekort viser stedsnavn fra overskriften når de finnes, medieomtalt skredtype når tittelen gir grunnlag for den, kilde og publiseringstid. Når flere skredtyper nevnes, vises «Flere skredtyper». Tider vises i tidssonen Europe/Oslo.
- Leaflet viser eksisterende artikkelmarkører og aktive varselmarkører med tegnforklaring og kartkreditering. Punktplassering for mediesaker er omtrentlig, og varselmarkørene viser kommunesentre. Mediesaker og varseldetaljer er tilgjengelige når Leaflet ikke kan lastes.
- Siste endring av data vises i toppfeltet. Bunnfeltet har versjon og en endringslogg som kan åpnes på siden. Regobs og vegmeldinger står som senere leveranser i veikartet.

## v0.3.0

Publiseringstidsfilteret har valgene siste 24 timer, 7 døgn, 21 døgn og hele historikken. Det gjelder mediesaker, områdeantall og artikkelmarkører. NVE-status følger varselets egen gyldighet. Filteret tar med begge tidsgrensene i valgte perioder helt frem til nå. Oppslag med ukjent publiseringstid er tilgjengelige under hele historikken og merkes i listen. Valget lagres lokalt i nettleseren.

## v0.4.0

- Kartet har separate av/på-valg for mediesaker og aktive NVE-varsler. Valgene lagres lokalt. Område-, kilde- og tidsfilteret virker videre som før.
- Mediepunkt innen 34 skjermpiksler fra gruppens første punkt samles ved gjeldende zoom. Antallet vises på kartet, og gruppen kan åpnes for å se alle oppslagene. Ved innzooming skilles punkter som da har tilstrekkelig avstand. Samme koordinat forblir samlet også ved høy zoom.
- Fullskjerm bruker nettleserens fullskjermfunksjon når den er tilgjengelig. Ellers åpnes kartet i en dialog som dekker nettleservinduet. Kartlag, tegnforklaring og avslutningsknapp følger med.
- Mediesaker får et omtrentlig punkt når konkrete navn fra tittelen kan knyttes entydig til samme punkt i tabellen. Brede områdenavn alene, flere mulige punkter og ukjente steder blir stående i listen. Ingen punkter forskyves for å skille treff.
- Varselfeltet følger den valgte regionen og tidsperioden til varslene. Markørens nivå og plassering angir et referansepunkt i kommunen. Popupen lenker til Varsom for gjeldende varselområde.

## v0.5.0

Skredtypevelgeren støtter flere samtidige valg, med handlingene «Velg alle» og «Fjern alle». Vegtreff kan vises samlet eller begrenses til «Traff veg», «Traff ikke veg» eller «Ukjent vegtreff». Begge valg lagres lokalt og virker sammen med område-, kilde- og tidsfilteret på listen og sakspunktene. NVE-varsler følger sin egen status og det valgte området.

Regobs har egen kilde og eget kartlag. Listekort og kartdetaljer lenker til registreringen og viser det offentlige observatørnavnet når API-et oppgir det. Tidsfilteret bruker hendelsestid når den finnes, ellers observasjonstid. Mediesaker bruker publiseringstid.

## v0.6.0

Vegmeldinger har eget kartlag og kildevalg. Oppgitt strekning vises som blå linje med klikkbar melding. Punktmeldinger vises på oppgitte punkt. Kortet viser vegnummer, strekning, gyldighet og eventuell stengingsstatus. Tidsfilteret bruker meldingstid, med oppdateringstid og gyldighetsstart som reserver. Aktive NVE-varsler følger fortsatt sin egen gyldighet.

Kildestatus vises ved manglende tilgang og ved innhentingsfeil. Ved feil kan sist kjente, fortsatt gyldige vegmeldinger vises. Trafikkoversikten hos Statens vegvesen er kilden for gjeldende trafikkstatus.

## v0.7.0

«Koblingsforslag» på listekort og i kartpopup åpner begrunnelsen for et mulig kildepar. Begge kildepostene beholder egne lenker, tid og posisjonsopplysninger. Regelversjon og poeng vises for gjennomgang. Indirekte posisjoner har egen markør og tegnforklaring. Skjules kildelaget, skjules også kartpunkt som bygger på den kilden.

## v0.8.0

Åpne «Koblingsforslag» på et listekort og velg «Vurder kobling». Der kan du godkjenne, avvise, sette forslaget tilbake til vurdering eller bytte til en annen tilgjengelig kildepost. «Vurder kartpunkt» åpner et skjema med originalreferansen og et kart. Trykk på ønsket sted for å fylle inn bredde- og lengdegrad. Du kan justere feltene med desimalpunktum eller desimalkomma. Ved kartfeil kan du fortsatt angi koordinatene i feltene. Brukeren må skrive en begrunnelse for hver handling.

«Lokal vurderingslogg» viser avgjørelser, tidspunkt, begrunnelse og kildesnapshot. Vurderingene gjelder nettleseren der de registreres. De deles ikke med andre brukere, og nettleserens sletting av nettsteddata fjerner dem.

## v0.9.0

«Arkiv og eksport» åpner et historisk utvalg med dato, kildetype, område, skredtype og vegtreff. Filtrene her velges separat fra situasjonskartet. Datoene er inklusive i norsk tid. Poster med ukjent tidspunkt blir med når datofeltene er tomme.

Statistikk, liste og eksport bruker samme utvalg. Statistikken teller kildeposter, og en post kan inngå under flere skredtyper. Listen viser 25 rader per side. Eksportknappene laster ned hele utvalget for valgt format og geometritype.

Hovedkartet og kartvelgeren bruker Kartverkets topografiske fargekart gjennom det offisielle WMTS-laget `topo` i Web Mercator. Kartflisene vises med kreditering i begge kart. [Kartverkets WMTS-tjeneste](https://cache.kartverket.no/) · [Bruksvilkår](https://www.kartverket.no/api-og-data/vilkar-for-bruk)
