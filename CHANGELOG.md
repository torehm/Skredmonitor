# Endringslogg

## Upublisert
- Gir felles lagring av kartkorrigeringer og tilbakestillinger når posisjonstjenesten er aktivert med knappen «Lagre endring».

- Bruker Kartverkets topografiske Norgeskart som grunnkart i hovedkartet og kartvelgeren.

- Kartpunkt kan korrigeres ved å klikke eller trykke i kartet i vurderingsdialogen.

## v1.0.0 – 6. desember 2026

- Prioriterer registrert skredpunkt fra Regobs foran omtrentlige mediepunkt ved entydige koblingsforslag.

- Legger til en reproduserbar test av hele innhentingen med lokale kildesvar.
- Holder NVE, Regobs og vegmeldinger i gang ved fullstendig medieutfall, med tydelig status for sist kjente mediesaker.
- Isolerer kartfeil slik at liste og arkiv fortsatt kan brukes.
- Dokumenterer verifisering, godkjenning og tilbakeføring av utgivelsen.

## v0.9.0 – til gjennomgang

- Legger til varig arkivering av medieoppslag, Regobs-registreringer og vegmeldinger.
- Legger til historiske filtre og statistikk per måned, kildetype, skredtype og vegtreff.
- Eksporterer utvalget som CSV og GeoJSON med separate filer for punkt og vegstrekninger.

## v0.8.0 – til gjennomgang

- Legger til lokal godkjenning, avvisning og korrigering av koblingsforslag med begrunnelse.
- Lar brukeren korrigere eller tilbakestille kartpunkt uten å endre originalreferansen.
- Bevarer vurderingshistorikk og markerer vurderinger som utdaterte når grunnlaget endres.

## v0.7.0 – til gjennomgang

- Foreslår etterprøvbare koblinger mellom mediesaker, Regobs-registreringer og vegmeldinger.
- Viser grunnlaget i liste og kartpopup, med poeng, regelversjon og lenker til kildene.
- Kan vise et indirekte kartpunkt for en mediesak uten brukbar stedsreferanse når en annen kilde har en egnet posisjon.

## v0.6.0 – til gjennomgang

- Legger til skredrelaterte vegmeldinger fra Statens vegvesens DATEX II-tjeneste, med eget kartlag og kilde i listen.
- Bevarer vegnummer, strekning, geometri og gyldighet når kilden oppgir dem.
- Viser tydelig når DATEX-tilgang mangler eller kilden er utilgjengelig.

## v0.5.0 – til gjennomgang

- Legger til Regobs-registreringer for Vestland med originalkilde, kreditering og eget kartlag.
- Legger til flervalg av skredtyper og vegtreffilter for mediesaker og Regobs i kart og liste.
- Skiller registrerte løsne- og stoppunkt fra observasjonsposisjoner og bekreftet vegtreff fra ukjent vegtreff.

## v0.4.0 – til gjennomgang

- Lagt til separate kartlag for mediesaker og aktive NVE-varsler, grupperte mediepunkt og fullskjermvisning.
- Fjernet den kunstige forskyvningen av mediepunkt og gjort usikre steder synlige som sådan i listen. Områdenavn og tvetydige stedsreferanser får ikke markør.
- Viser NVE-varsler ved Kartverkets referansepunkt i den aktuelle kommunen når kommunen er kjent.

## v0.3.0 – til gjennomgang

- Lagt til tidsfilter for mediesaker i kart og liste. Valget lagres i nettleseren og gjelder også områdetellerne.
- Innført datakontrakt 2 med kildeobservasjoner og eksplisitt merking av ukjent publiseringstid.
- Slår sammen oppslag med samme lenke selv når overskriften endres. Bevarer tidligere ID-er og hvilke lenker som allerede er sett.

## v0.2.0 – til gjennomgang

- Lagt til et responsivt dashbord med kombinert kart og liste på store skjermer og egne visninger for kart og liste.
- Gjort NVE-status synlig over kart og liste. Varseldetaljene viser gyldighet og skiller aktive, kommende og utløpte varsler fra ukjent status.
- Lagt til kompakte mediekort, tydeligere oppdateringsstatus, temavalg og en tilgjengelig endringslogg i grensesnittet.

## v0.1.0 – til gjennomgang

- Kartlagt innhenting, datakontrakt, frontend, kart, varslinger, GitHub Actions og Pages.
- Dokumentert utviklingsregler, veikart, design, datamodell, testløp og teknisk status.
- Lagt til lokale RSS-, NVE- og frontend-fixturer, automatiserte Python-tester og en testjobb for pull requests.
- Dokumentert identiske lenker med endrede overskrifter og bekreftet ødelagt tegnkoding i det gjennomgåtte datasnapshotet.
- Verifisert eksisterende grensesnitt i et isolert miljø med syntetiske data.
