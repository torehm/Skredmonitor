# Prosjektstatus

## Felles kartkorrigeringer – produksjonssetting

Med posisjonstjenesten aktiv kan alle besøkende lagre et kartpunkt med begrunnelse via «Lagre endring» eller tilbakestille et punkt. Åpne visninger oppdaterer felles kartpunkter innen 30 sekunder. Koblingsvurderinger lagres fortsatt i nettleseren. Tidligere lokale kartvurderinger ligger i vurderingsloggen og kan lagres på nytt som felles vurderinger.

Se [utgivelsesplanen](RELEASE.md#felles-kartkorrigeringer) for oppsett og skrivebeskyttelse.

## Kartverkets topografiske Norgeskart – til gjennomgang

Hovedkartet og kartvelgeren bruker Kartverkets offisielle topografiske fargekart, med kreditering i begge visninger. Kartfliser ble kontrollert ved zoomnivå 7, 13 og 18. Chromium lastet Kartverkets fliser i begge kart på PC og mobil og lot brukeren velge et korrigert kartpunkt. [Kartverkets tjeneste](https://cache.kartverket.no/)

## Kartvalg for manuell posisjonskorrigering – til gjennomgang

«Vurder kartpunkt» inneholder et kart der klikk og trykk fyller inn koordinatene. Vurderingen lagres med eksisterende begrunnelse og historikk. Koordinatfeltene er fortsatt tilgjengelige når kartet feiler. Chromium bestod ved 320, 390, 768 og 1440 piksler med klikk eller trykk, lagring, avbryt og gjenåpning. Manuell reserve ble kontrollert med Leaflet sperret.

## v1.0.0 – produksjonsutgivelse, 6. desember 2026

Prosjekteier godkjente produksjonssetting med mediesaker, NVE og Regobs. DATEX er deaktivert i produksjonens innhentingsjobb.

## v1.0.0-rc.1 – samlet verifisering, 6. desember 2026

Utviklingsgren `dev/v1.0.0` bygger på [v0.9.0](https://github.com/torehm/Skredmonitor/pull/9). Se [utgivelsesplanen](RELEASE.md) for gjenstående verifisering og godkjenningsløp.

- Den ordinære innhentingen er testet samlet med RSS, NVE, Regobs og DATEX fra lokale fixtures. Den bygger situasjonsdata, begrunnede koblingsforslag, indirekte posisjon og arkiv uten nettverk eller utsending av push.
- Fullstendig medieutfall blokkerer ikke lenger NVE, Regobs eller DATEX. Mediene beholdes med feilmelding, og det går ingen nye medievarsler for den mislykkede innhentingen. Kartfeil får egen status.
- 31 Python-tester og sju Node-tester bestod lokalt. Chromium bestod ved 320, 390, 768 og 1440 piksler med kildeposter, filtre, lokal vurdering, kart og tre nedlastinger. Feil i Leaflet, manglende mediekilde, ugyldig koblingspost og eldre datasnapshot ble også kontrollert.
- GDAL åpnet 15 CSV-poster, ni punkt og én multilinje i de eksporterte filene. ArcGIS Pro ble ikke kjørt i testmiljøet.
- Offentlige lesesøk ga to RSS-treff hos Google Nyheter, 73 Regobs-registreringer for 21 døgn og et gyldig NVE-svar med null varsler på nivå 2 eller høyere. DATEX svarte HTTP 401 uten konto. DATEX utsettes til en senere utgivelse. En kontroll med 39 mediesaker og 73 Regobs-registreringer ga ett bekreftet forslag for Vindfylletunnelen. Retest i nettleseren bekreftet at Regobs-punktet prioriteres foran omtrentlig stedsreferanse for Stad, og at lokal avvisning gjenoppretter denne referansen. Utvalget gir begrenset grunnlag for å vurdere samlet treffsikkerhet.
- Privat forhåndsvisning på `/v1.0.0/` er bygget fra lokale fixture-svar. Produksjonen krever egen godkjenning.


## v0.9.0 – historisk arkiv, statistikk og eksport, 6. desember 2026

Utviklingsgren `dev/v0.9.0` bygger på [v0.8.0](https://github.com/torehm/Skredmonitor/pull/8).

- Innhentingen oppdaterer en separat arkivfil som beholder poster etter at de faller ut av den løpende historikken. Arkivet starter med tilgjengelige snapshots, uten tilbakefylling av eldre kilder.
- Arkivvisningen gir filtrert liste, statistikk og CSV- og GeoJSON-eksport. GeoJSON skiller punkter fra vegstrekninger. Lokale vurderinger og NVE-varsler inngår ikke i kildearkivet.
- 30 Python-tester og sju Node-tester bestod lokalt. Det private testmiljøet på `/v0.9.0/` inneholder syntetiske poster fra flere måneder. Chromium bestod på 320, 390, 768 og 1440 piksler. GDAL åpnet CSV samt de separate GeoJSON-filene og identifiserte punkt og vegstrekninger i WGS 84.
- Arkivet er én statisk JSON-fil som lastes ved åpning. Filstørrelse og lagring må vurderes dersom datamengden blir stor.

Neste steg er v1.0.0 med samlet testing og klargjøring for godkjenning.

## v0.8.0 – manuell kvalitetssikring, 6. desember 2026

Utviklingsgren `dev/v0.8.0` bygger på [v0.7.0](https://github.com/torehm/Skredmonitor/pull/7).

- Lokale avgjørelser kan godkjenne, avvise, gjenåpne og korrigere en kobling. Korrigering kan velge en annen kildepost. Et kartpunkt kan justeres eller tilbakestilles, og vurderinger med endret kildegrunnlag markeres som utdaterte.
- Begrunnelse, tidspunkt, kildesnapshot og avgjørelse bevares i en lokal vurderingslogg. Kildedata og varsling endres ikke. Denne versjonen har ingen delt lagring av vurderinger.
- 28 Python-tester og fire Node-tester bestod lokalt. Chromium ble kjørt fra 320 til 1440 piksler med vurdering, kildebytte, korrigering og tilbakestilling av punkt, oppdatering av siden og vurderingslogg.
- Testmiljøet på `/v0.8.0/` viser syntetiske kilder. Produksjon og DATEX-tilgang inngår ikke i testløpet.

Neste steg er v0.9.0 med historisk arkiv, statistikk og eksport.

## v0.7.0 – hendelseskobling, 6. desember 2026

Utviklingsgren `dev/v0.7.0` bygger på [v0.6.0](https://github.com/torehm/Skredmonitor/pull/6).

- Koblingsforslag beregnes mellom to kildetyper av gangen. Regler, terskler og poeng er dokumentert i [datamodellen](DATA_MODEL.md). Forslagene endrer ikke kildedata eller grunnlaget for NTFY-varsling.
- Syntetisk testmiljø på `/v0.7.0/` viser Fv 53 i tre kilder og en separat mediesak på Fv 50. Fv 53 gir begrunnede forslag og et indirekte mediepunkt. Motstridende vegnummer på Fv 50 gir ingen kobling.
- 28 Python-tester bestod lokalt. Nye kontroller omfatter lik veg med ulik skrivemåte, motstridende data, tvetydige kandidater, geometrisk avstand, ukjent publiseringstid og vern mot bruk av observatørposisjon som skredpunkt. Chromium bestod ved 320, 390, 768 og 1440 piksler med begrunnelse, indirekte markør og lagvalg.
- Autentisert DATEX er fortsatt uverifisert. Kvaliteten på koblingsforslagene må vurderes med levende data før bruk i produksjon.

Neste steg i veikartet er v0.8.0 med manuell kvalitetssikring av forslag og posisjoner.

## v0.6.0 – vegmeldinger, 6. desember 2026

Utviklingsgren `dev/v0.6.0` bygger på [v0.5.0](https://github.com/torehm/Skredmonitor/pull/5).

- Integrasjonen leser situasjonssnapshot fra Statens vegvesen via DATEX II v3.1. Endepunktet svarte HTTP 401 uten konto. Det krever registrert konto og Basic Authentication over HTTPS. Skjemaet ble kontrollert mot den offentlige WSDL-utgaven og med lokale XML-fixturer. Reelle snapshot og feltvariasjoner må verifiseres med godkjent konto. [Dataportalen og NLOD](https://dataut.vegvesen.no/nb/dataservice/trafikkmeldinger-api)
- Bruk GitHub Secrets `DATEX_USERNAME` og `DATEX_PASSWORD` når prosjekteier har opprettet en DATEX-konto og godkjent aktivering. Arbeidsflytendringen på utviklingsgrenen binder disse til innhentingen. Uten begge verdier er DATEX deaktivert. Ingen DATEX-legitimasjon ble brukt i denne runden.
- Testmiljøet på `/v0.6.0/` viser syntetiske vegmeldinger med oppgitt punkt og strekning, skredtypefilter, vegtreffilter og eget kartlag. Vegmeldinger inngår ikke i medienes pushvarsler.
- Tjueén Python-tester bestod. Chromium bestod ved 320, 390, 768 og 1440 piksler med vegstrekning, kartlag, filtre, utløp og kildeutfall. De dekker blant annet snapshot, nyeste meldingsversjon, utløp, versjoner, posisjon, geografisk filtrering, deaktivert kilde og kildefeil.

Neste steg i veikartet er v0.7.0 med etterprøvbar hendelseskobling.

## v0.5.0 – Regobs, skredtyper og vegtreff, 6. desember 2026

Utviklingsgren `dev/v0.5.0` bygger på [v0.4.0](https://github.com/torehm/Skredmonitor/pull/4). Filtrene for skredtyper og vegtreff gjelder mediesaker og Regobs i kart og liste. NVE-varslene følger fortsatt område og egen gyldighet.

- Regobs v5 `POST /Search` er et åpent lesesøk. Skredhendelser for snø og jord søkes separat med skjema 26 og 71 og fylkeskode 46. Søkene dekker samme observasjonsperiode som historikkinnstillingen, pagineres med 100 per side og har en grense på ti sider per søk. Ingen konto eller nøkkel trengs for lesing. Registrering av egne observasjoner krever OAuth2 og inngår ikke. [NVE-dokumentasjon](https://api.nve.no/doc/regobs/) · [Swagger](https://api.regobs.no/v5/swagger/ui/index)
- Data er brukerrapporterte, kan mangle treffstatus og kan ha upresise posisjoner. Dashbordet krediterer Regobs.no og offentlig observatør, viser kildelenken og skiller løsne- og stoppunkt fra observasjonsposisjon. Foto og kommentartekst kopieres ikke. [Bruksvilkår](https://www.varsom.no/en/about/regobs/regobs-about-data-terms-of-service-and-privacy-policy/)
- Et offentlig lesesøk returnerte 74 registreringer med de valgte parameterne. Seksten Python-tester bestod, inkludert paginering, bevart historikk ved kildefeil, posisjon, anonymitet og alle tre vegtreffverdiene. Chromium kontrollerte flervalg, vegtreff, kartlag, kartposisjon, NVE-status og lagrede filtre ved 320, 390, 768 og 1440 piksler.
- Testmiljøet på `/v0.5.0/` bruker syntetiske data. Regobs-registreringer inngår ikke i medienes NTFY-varslingskjede.

Neste steg i veikartet er v0.6.0 med vegmeldinger fra Statens vegvesen.

## v0.4.0 – kart og geografisk nøyaktighet, 6. desember 2026

Utviklingsgren `dev/v0.4.0` bygger på `dev/v0.3.0` mens [v0.3.0 er til gjennomgang](https://github.com/torehm/Skredmonitor/pull/3).

- Kartet har lagvalg for mediesaker og aktive NVE-varsler, gruppering ved overlapp og fullskjerm med alternativ dialogvisning. Kartlag lagres i nettleseren.
- Mediepunkt bruker uforflyttede referanser. Brede områdenavn og tvetydige eller ukjente posisjoner blir stående i listen. I det eldre datasnapshotet ble 14 av 45 artikler vist på kartet. Alle 45 var tilgjengelige i listen.
- NVE-markørene bruker kommunereferanser fra Kartverket. Uttrekket dekker 43 kommuner. Varseldetaljene dekker også varsler uten punkt. [Datamodellen](DATA_MODEL.md) beskriver uttrekket og posisjonskvaliteten.
- Tretten Python-tester bestod. Chromium med Playwright kontrollerte overlapp og zoom, lagvalg, tastatur, varseldetaljer, filtre og fullskjerm ved 320, 390, 768 og 1440 piksler. Testene kontrollerte både nettleserens fullskjermmodus og dialogvarianten. Hodeløs Chromium ignorerte sertifikatfeil fra testmiljøets proxy.
- Testmiljøet på `/v0.4.0/` bruker syntetiske data. Neste steg i veikartet er v0.5.0 med Regobs.

## v0.3.0 – tidsfilter, datamodell og medieduplikater, 6. desember 2026

Utviklingsgren `dev/v0.3.0` bygger på `dev/v0.2.0` mens [v0.2.0 er til gjennomgang](https://github.com/torehm/Skredmonitor/pull/2).

- Tidsfilteret bruker publiseringstid og virker sammen med kilde- og områdefiltrene i liste og kart. NVE-varsler følger egne gyldighetsperioder.
- Datakontrakt 2 bevarer kjente RSS-observasjoner, merker ukjent publiseringstid og grupperer sikre lenketreff. Gjenkjente lenker fra tidligere snapshots unngår nytt pushvarsel ved migrering.
- Det lokale snapshotet med 45 rader ga 40 mediesaker og 45 bevarte kildeobservasjoner ved fast testtid. Migreringen ga ingen nye varsler og en ny kjøring ga identisk resultat. Kilder med forskjellige Google-ID-er må fortsatt verifiseres separat, og den tidligere observerte tegnkodingsfeilen er ikke rettet.
- Tretten Python-tester bestod, inkludert den tidligere forventede duplikatfeilen. Chromium med Playwright dekket tidsgrenser, region- og kildevalg, kart, NVE-status, lagret valg og eldre datakontrakt ved 320–1440 piksler. Hodeløs Chromium ignorerte sertifikatfeil fra testmiljøets proxy.
- Testmiljøet på `/v0.3.0/` bruker syntetiske data. Publisering til GitHub Pages og produksjonsvarsler inngår ikke i testløpet.

Neste steg i veikartet er v0.4.0 med kartforbedringer og geografisk nøyaktighet.

## v0.2.0 – visuell modernisering, 6. desember 2026

Utviklingsgren `dev/v0.2.0` bygger på `dev/v0.1.0` mens [v0.1.0 er til gjennomgang](https://github.com/torehm/Skredmonitor/pull/1).

- Dashbordet gir kart og liste samtidig på brede skjermer, egne visninger, kompakte mediekort, temavalg og en endringslogg. Region- og kildefiltre virker i alle visninger.
- NVE-sammendraget skiller mellom aktive og kommende varsler, ukjent gyldighet og kildefeil. Utløpte varsler kan leses under varseldetaljer. Kartet viser bare aktive NVE-markører. Gyldighet vurderes mot nettleserens klokke når visningen oppdateres.
- Skredtype er avledet fra medietittelen. Kartposisjoner og stedsnavn er omtrentlige. Publiseringstid for oppslag kan avvike fra skredtidspunktet.
- Testmiljøet på `/v0.2.0/` serverer syntetiske artikler og varsler. Produksjonens data, innhentingsjobb og Pages-konfigurasjon inngår ikke i utviklingsmiljøet.
- Python 3.12 ga åtte beståtte tester og én forventet feil som gjenskaper duplikater. Chromium med Playwright bestod ved 1440, 768, 390 og 320 piksler bredde. Kontrollene omfattet kartfliser og markører, region- og kildefilter, visningsvalg, lyst og mørkt tema, lagrede valg, endringslogg og NVE-status. Simulerte tilfeller dekket kommende, utløpte og manglende varsler, ukjent gyldighet, kildefeil, utilgjengelig datafil og manglende Leaflet. Hodeløs Chromium ignorerte sertifikatfeil fra testmiljøets proxy.

Neste steg i veikartet er v0.3.0 med tidsfilter, datamodell og duplikathåndtering.

## v0.1.0 – teknisk gjennomgang, 6. desember 2026

Gjennomgått alle seks versjonerte kildefiler ved startpunkt `309389a` i `torehm/Skredmonitor`. Utviklingsgren er `dev/v0.1.0`. Produksjon er [Skredmonitor på GitHub Pages](https://torehm.github.io/Skredmonitor/).

### Arkitektur og drift

- `fetch.py` bruker Python-standardbiblioteket. `config.json` styrer 69 medieoppgaver, hvorav 68 går til Google Nyheter og én til den direkte NRK-strømmen. Innhentingen går serielt med pauser, opptil to forsøk, 25 sekunders tidsavbrudd per forsøk og filtrering på tittel, kilde og region. Mediehistorikken er satt til 21 dager.
- NVE/Varsom hentes via jordskred-API-et for Vestland, for inneværende dato og to dager frem. Varsler fra nivå 2 tas med. Tidligere varsler beholdes ved feil. Hvis alle mediekildene feiler, stopper kjøringen før NVE og før data skrives.
- `docs/index.html` leser `docs/data.json` og viser separat liste og Leaflet-kart. Les [design](DESIGN.md) og [datamodell](DATA_MODEL.md).
- NTFY sender nye mediesaker publisert siste døgn når `NTFY_TOPIC` er satt. Sogn og Fjordane inngår alltid i regionfilteret, mens den konfigurerte perioden for Hordaland utløp 12. november 2026 kl. 16.00. Over fem nye saker gir ett samlevarsel. NVE-varsler sendes ikke som push.
- Produksjonsjobben `oppdater.yml` har cron hvert 15. minutt, manuell start, global samtidighetsgruppe, åtte minutters grense og `contents: write`. Den sender eventuell push før datacommit og presser data tilbake til grenen jobben kjører på. Pages er konfigurert med `main:/docs`. De fem siste observerte produksjonskjøringene hadde status «success», som bare bekrefter at jobben fullførte.

### Bekreftede funn

| Funn | Observasjon og konsekvens |
| --- | --- |
| Duplikater | Snapshotet inneholder 45 artikler og 45 unike ID-er. Fem eksakte hovedlenker forekommer to ganger. For eksempel har NRK-oppslagene `9ddb2c4f2cd0` og `52cc7e26dab7` samme lenke med ulike titler. Sogn Avis har i tillegg to sannsynlige varianter av «Ras stengjer Undredalsvegen» med ulike Google-lenker. Sistnevnte krever originalkilde for sikker verifisering. |
| Feilkoding | Firda-oppslaget `8c602873f9aa` inneholder «Meldt om steinsprang pÃ¥ E39: â€“â Â KÃ¸yr forsiktig - Firda». Feilen ligger allerede i JSON fra `054bcd8`. HTML, konfigurasjon og JSON er gyldig UTF-8. RSS-parseren bevarer både korrekte norske tegn og allerede ødelagt tekst når XML-kodingen er gyldig. Nøyaktig ledd der Firda-teksten ble ødelagt, er ukjent. |
| Kart | 23 av 45 oppslag mangler stedsnavn og vises bare i listen. Regionfallback fra søk kan gi misvisende region. Stedsnavn kan være del av et kildenavn, og kartets forskyvning flytter artikkelpunktet ytterligere fra det faktiske skredpunktet. |
| NVE-status | Frontend viser «aktive» basert på region, uten å sammenligne gyldighet med nåtid. Fremtidige varsler og gamle varsler beholdt ved kildefeil kan dermed se aktive ut. Ved tom liste og kildefeil vil statusknappen fortsatt si «Ingen aktive varsel». Feilmeldingen finnes i detaljene. |
| Oppdateringsstatus | Tidsstempelet angir siste endring av data. Delvis mediesvikt og kjøringer uten endringer kan ikke leses ut fra tidsstempelet. Frontend laster data én gang ved sideåpning. |
| Kildetilgang | Ett målrettet Google Nyheter-søk og NVE for 6.–8. desember svarte med HTTP 200. NVE-svaret inneholdt 129 poster på nivå 1. Direkte NRK RSS svarte HTTP 403 fra testmiljøet med samme klient som innhentingen. Begrensningen er bekreftet fra denne kjøremaskinen. |

### Teknisk gjeld og sikkerhetsrisikoer

- Tittelbasert deduplisering overser endrede overskrifter og kan slå sammen separate artikler som har samme normaliserte tittel eller samme innledning på 70 tegn. Kildealiaser og Google-videresendinger gjør kildeidentitet usikker. Ved migrering av ID-er må tidligere observasjoner bevares slik at de ikke utløser nye varsler.
- Feil tegnkoding kan påvirke regiontreff, stedsnavn og deduplisering. Undersøk rå RSS-bytes, XML-deklarasjon og kildeoverskrift før en eventuell målrettet reparasjon.
- Serielle kildetidsavbrudd kan overskride grensen i Actions. En helt mislykket medieinnhenting stopper også varseloppdatering fra NVE. En manglende eller ugyldig publiseringsdato kan få en gammel sak til å fremstå som ny.
- Tekst interpolert i HTML blir escaped. Artikkel- og alternativlenker fra eksterne kilder mangler en eksplisitt HTTP(S)-kontroll før de brukes i liste og kart. Kontroller URL-skjema ved neste endring som berører datavalidering.
- Automatisk commit og push med skrivetilgang bør vurderes sammen med produksjonens grenregler. Manuell kjøring av produksjonsjobben kan velge gren og bruke produksjonens emne. Testjobben har separat trigger, lesetilgang og lokale data. Push før vellykket datacommit kan gi duplikat ved ny kjøring.
- NTFY bruker et emne fra GitHub Secrets og sender artikkeltittel og lenke til konfigurert server. Eksisterende tilgangsregler på serveren ble ikke inspisert. Tilgang til abonnement og publisering bør inngå i gjennomgang av varslingsoppsettet.
- Leaflet bruker integritetssjekk. Kart og skrifter avhenger av eksterne tjenester. Manglende Leaflet kan gi kartfeil og misvisende melding om manglende data. Kombinert visning, tidsfilter, kartlag, gruppering og fullskjerm ligger i veikartet.

### Verifisering

- Python 3.12 ga åtte beståtte tester og én forventet feil. Kjøringen bruker lokale RSS- og NVE-svar, fast testtid og midlertidige datafiler. Testene dekker blant annet normalisering av tid, tegnkoding, regioner, filtrering, duplikatsymptom, NVE-fallback, varselutvalg og sperret nettverk. Duplikatkontrollen er markert som forventet feil fram til retting.
- Chromium med Playwright bestod ved 1440 × 900, 768 × 1024 og 390 × 844. Kontrollene dekket regionbytte, kildefilter, liste, kartmarkører og kartfliser, varselvisning, tegn, oppdateringstid, lagrede valg og systemtema. Hodeløs Chromium krevde at sertifikatfeil fra miljøets proxy ble ignorert i den lokale testkjøringen.
- Testmiljøet bruker en separat dokumentrot med uendret HTML og syntetisk `data.json`. Ingen innhentingsjobb eller NTFY-innstillinger inngår.
- Publisert HTML og JSON samsvarte byte for byte med snapshotet etter arbeidet. GitHub viste fortsatt `main:/docs` som Pages-kilde og `309389a` som spiss for `main`.

Utviklingsgrenen er publisert på GitHub for gjennomgang. Testjobben «Lokale tester» kjører ved pull request.

Neste godkjente steg etter gjennomgang av v0.1.0 er den responsive dashbordstrukturen i v0.2.0, med tydelig NVE-status og bevarte region-, kilde- og visningsvalg.
