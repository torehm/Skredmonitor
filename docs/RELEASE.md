# Utgivelse v1.0.0

Første produksjonsversjon planlegges med mediesaker, NVE-varsler og Regobs, samt koblingsforslag, lokal kvalitetssikring og historisk eksport. Vegmeldinger fra Statens vegvesen utsettes. Innhentingsjobben har DATEX eksplisitt deaktivert.

## Verifisering før godkjenning

- Kjør Python- og Node-testene og bygg det isolerte syntetiske testmiljøet fra README. Prøv kart, område- og kildefiltre, koblingsforslag, lokal vurderingslogg og GIS-eksport.
- Verifiser at DATEX er deaktivert, og gjennomfør kilde- og koblingskontrollen med mediesaker, NVE og Regobs.

- Gjennomgå et utvalg reelle koblingsforslag mot originalkildene. Første arkivkjøring tar utgangspunkt i tilgjengelige snapshots. Avklar om dette dekker ønsket historikk.
- Hvis ArcGIS Pro er del av mottakerens arbeidsflyt, importer begge GeoJSON-filene og kontroller plassering i WGS 84. Eksportene er verifisert med GDAL.

## Godkjent publisering

1. Behold `main:/docs` som Pages-kilde. Få eksplisitt godkjenning før merge eller produksjonssetting.
2. Bruk én samlet utgivelsesgren mot main. Kontroller at siste produksjonsdata ligger til grunn for første datakjøring. Merge til en gren som Pages leser kan publisere innholdet.
3. Kontroller at HTML, JavaScript-modulene, `data.json` og deretter `archive.json` lastes fra den publiserte siden. Første vellykkede datakjøring oppretter arkivet. Kontroller kilde- og feilatferd i Actions-loggen og på siden.
4. Bekreft NTFY-oppsettet med prosjekteier. Bruk kun en separat testkanal ved særskilt godkjent test av push. Kildeparserne og replay-testen har lokale data.

## Tilbakeføring

Ved feil kan ansvarlig maintainer opprette en revert av godkjente kodeendringer i samme gjennomgangsløp. Behold datakommitter og generert arkiv ved tilbakeføring av grensesnitt eller kode. Sammenlign publisert versjon og datakjøring etter revert. Kontroller datakontrakten både før og etter tilbakeføring.

## Senere aktivering av vegmeldinger

Når DATEX-tilgang er godkjent, verifiser autentisert innhenting i et isolert miljø. Bind `DATEX_USERNAME` og `DATEX_PASSWORD` fra hemmelighetslageret i arbeidsflyten ved en separat, godkjent aktivering. Kontroller meldinger, gyldighet og geometri mot Vegvesenets trafikkoversikt før en eventuell aktivering.

## Felles kartkorrigeringer

GitHub Pages viser nettsiden. Posisjons-API-et i `hosting/vercel` kjører på Vercel og lagrer hver vurdering i et privat Blob-lager. Frontend bruker URL-en i `docs/positions-config.mjs`. Vercel-prosjektet trenger det tilkoblede Blob-lageret for produksjon. Sett `POSITIONS_READ_ONLY=true` i Vercel og distribuer API-et på nytt for å stenge skriving mens lesing forblir åpen. Besøkende kan ellers lagre uten innlogging, og posisjon og begrunnelse vises offentlig.

API-et registrerer korrigeringer og tilbakestillinger med serverens tidsstempel. Nettleseren bruker den sist lagrede vurderingen for gjeldende kartgrunnlag. Lokale kartvurderinger kan deles ved å legge dem inn på nytt. Koblingsvurderinger lagres i nettleseren.

Lokale testvisninger bruker syntetiske saker og lokal lagring som standard. For å teste felles lagring lokalt, sett `positionsUrl` i testvisningen til `/api/positions` og kjør Python-tjenesten med en egen testdatabase utenfor den statiske katalogen.

```sh
python -B position_server.py --db /tmp/skredmonitor-test.sqlite3 --directory /sti/til/testvisning
```
