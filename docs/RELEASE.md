# Utgivelseskandidat v1.0.0-rc.1

Første produksjonsversjon planlegges med mediesaker, NVE-varsler og Regobs, samt koblingsforslag, lokal kvalitetssikring og historisk eksport. Vegmeldinger fra Statens vegvesen utsettes. La DATEX-hemmelighetene være ukonfigurert, slik at kilden er deaktivert.

## Verifisering før godkjenning

- Kjør Python- og Node-testene og bygg det isolerte syntetiske testmiljøet fra README. Prøv kart, område- og kildefiltre, koblingsforslag, lokal vurderingslogg og GIS-eksport.
- Verifiser at DATEX er deaktivert, og gjennomfør kilde- og koblingskontrollen med mediesaker, NVE og Regobs.

- Gjennomgå et utvalg reelle koblingsforslag mot originalkildene. Første arkivkjøring tar utgangspunkt i tilgjengelige snapshots. Avklar om dette dekker ønsket historikk.
- Hvis ArcGIS Pro er del av mottakerens arbeidsflyt, importer begge GeoJSON-filene og kontroller plassering i WGS 84. Eksportene er verifisert med GDAL.

## Godkjent publisering

1. Behold `main:/docs` som Pages-kilde. Få eksplisitt godkjenning før merge eller produksjonssetting.
2. Gjennomgå de åpne pull requestene i avhengighetsrekkefølge, fra v0.1.0 til utgivelseskandidaten. Kontroller målgren og diff etter hver merge. Merge til en gren som Pages leser kan publisere innholdet.
3. Kontroller at HTML, JavaScript-modulene, `data.json` og deretter `archive.json` lastes fra den publiserte siden. Første vellykkede datakjøring oppretter arkivet. Kontroller kilde- og feilatferd i Actions-loggen og på siden.
4. Bekreft NTFY-oppsettet med prosjekteier. Bruk kun en separat testkanal ved særskilt godkjent test av push. Kildeparserne og replay-testen har lokale data.

## Tilbakeføring

Ved feil kan ansvarlig maintainer opprette en revert av godkjente kodeendringer i samme gjennomgangsløp. Behold datakommitter og generert arkiv ved tilbakeføring av grensesnitt eller kode. Sammenlign publisert versjon og datakjøring etter revert. Kontroller datakontrakten både før og etter tilbakeføring.

## Senere aktivering av vegmeldinger

Når DATEX-tilgang er godkjent, verifiser autentisert innhenting i et isolert miljø. Bruk `DATEX_USERNAME` og `DATEX_PASSWORD` i hemmelighetslageret. Kontroller meldinger, gyldighet og geometri mot Vegvesenets trafikkoversikt før en eventuell aktivering.
