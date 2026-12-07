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

GitHub Pages trenger en separat HTTPS-tjeneste for skriving. Kjør posisjonstjenesten bak en HTTPS-proxy, med databasefil på et varig volum utenfor den statiske katalogen. Begrens skrivehastigheten i proxyen ved behov, og ta sikkerhetskopi av SQLite-databasen.

```sh
python -B position_server.py --db /var/lib/skredmonitor/positions.sqlite3 \
  --origin https://torehm.github.io
```

Sett `positionsUrl` i `docs/positions-config.mjs` til tjenestens HTTPS-adresse med endepunktet `/api/positions` etter at tjenesten er tilgjengelig. Standardverdien `null` gir lokal lagring. Med tjenesten aktiv er både koordinater og begrunnelser offentlige, og besøkende kan skrive uten innlogging. Flagget `--read-only` stenger skriving og lar alle lese tidligere korrigeringer. Nettleseren lar skjemaet stå åpent ved mislykket lagring.

Tjenesten lagrer korrigeringer og tilbakestillinger i en felles SQLite-logg med serverens tidsstempel. Klienten bruker den sist lagrede vurderingen for gjeldende kartgrunnlag. Tidligere lokale kartvurderinger kan deles ved å legge inn vurderingen igjen. Vurderinger av koblinger lagres i nettleseren også når posisjonstjenesten er aktiv.
