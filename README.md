# Skredmonitor for Vestland

Samler skredsaker fra lokale og nasjonale medier, pluss jordskredvarsler fra NVE/Varsom, på én nettside.
Inndelt i Sogn og Fjordane, Hordaland og Alle. Oppdateres automatisk hvert 15. minutt, gratis.

## Slik setter du opp en egen produksjonsinstans

Denne oppskriften gjelder et nytt repository. Skredmonitor bruker allerede GitHub Pages fra `main:/docs`. Produksjonsendringer i Skredmonitor krever godkjenning fra prosjekteier.

1. Lag en konto på github.com hvis du ikke har en.
2. Opprett et nytt **offentlig** repository (f.eks. `skredmonitor`). Standard GitHub-hostede kjørere er gratis for offentlige repositories.
3. Last opp alle filene i denne mappen, inkludert mappene `docs` og `.github`.
   - Enklest: «Add file → Upload files» på repo-siden. Mappen `.github` er skjult på noen systemer,
     så sjekk at `.github/workflows/oppdater.yml` faktisk ligger i repoet.
4. Gå til **Settings → Actions → General → Workflow permissions** og velg **Read and write permissions**.
5. Gå til **Actions**-fanen, velg «Oppdater skredsaker» og trykk **Run workflow**. Sjekk at kjøringen blir grønn.
6. Gå til **Settings → Pages**. Velg «Deploy from a branch», branch `main`, mappe `/docs`. Lagre.
7. Etter et par minutter ligger siden på `https://<brukernavn>.github.io/skredmonitor/`.
8. Åpne adressen i Chrome på Android og velg **⋮ → Legg til på startskjermen** for å få en app-lignende snarvei.

## Tilpasning

Alt ligger i `config.json`:
- `local_sources`: lokalaviser. Fjern eller legg til linjer. Domenene er skrevet fra hukommelsen og
  noen kan være feil, så sjekk i Actions-loggen om en kilde aldri gir treff.
- `sf_queries` / `ho_queries`: kommunenavn det søkes på.
- `keep_days`: hvor lenge saker beholdes (standard 21 dager).

Du kan også skjule enkeltkilder direkte på nettsiden (åpne «Kilder»). Valget lagres i nettleseren.

## Utvikling og lokal testing

Bruk en egen utviklingsgren. Python 3.12 samsvarer med GitHub Actions. Innhentingen bruker standardbiblioteket.

Kjør automatiserte tester med lokale data:

```sh
python -B -m unittest discover -s tests -v
node --test tests/test_review.mjs tests/test_archive.mjs
```

Prøv grensesnittet med syntetiske data fra repo-roten i et separat, midlertidig dokumentområde:

```sh
testmappe=$(mktemp -d)
PYTHONPATH=. python -B tests/release_preview.py "$testmappe"
python -m http.server 8765 --bind 127.0.0.1 --directory "$testmappe"
```

Åpne `http://127.0.0.1:8765/`. Kart og skrifter bruker eksterne ressurser. Testverktøyet kjører den ordinære innhentingen med lokale kildesvar, fast testtid og nettverk sperret. Det lager både situasjonsdata og historisk arkiv. For å se det innsjekkede datasnapshotet kan du i stedet kjøre `python -m http.server 8765 --bind 127.0.0.1 --directory docs`.

`python fetch.py` er ordinær innhenting. Den kontakter eksterne kilder, skriver `docs/data.json` ved endringer og kan sende push hvis `NTFY_TOPIC` er satt. Bruk de lokale testene til normal utvikling. Ved særskilt behov for en levende innhenting, bruk en separat arbeidskopi uten `NTFY_TOPIC` og uten push fra testkjøringen.

## Gjennomgang og senere publisering

1. Kjør testene og prøv relevante endringer i et isolert miljø. Oppdater status og endringslogg.
2. Push utviklingsgrenen og opprett en pull request mot `main`. Jobben «Lokale tester» har lesetilgang og bruker lokale testdata. Bruk den jobben ved gjennomgang av utviklingsgrener.
3. Etter eksplisitt godkjenning fra prosjekteier kan ansvarlig maintainer merge. Eksisterende Pages-kilde er `main:/docs`. Kontroller publiseringsstatus og den publiserte siden, og verifiser neste ordinære datakjøring.
4. Ved tilbakeføring av en godkjent lansering, opprett en revert som går gjennom samme godkjenningsløp. Ved dataproblemer bør ansvarlig maintainer vurdere jobblogg og kildehelse før en ny produksjonskjøring.

Se [utgivelsesplanen](docs/RELEASE.md), [utviklingsreglene](AGENTS.md), [veikartet](ROADMAP.md), [endringsloggen](CHANGELOG.md) og [teknisk status](docs/STATUS.md).

## Historisk arkiv og GIS-eksport

Velg «Arkiv og eksport» og avgrens utvalget. Første vellykkede datakjøring lager arkivfilen. Arkivet vokser fra snapshotet som da er tilgjengelig. Ordinær lokal innhenting skriver både `docs/data.json` og `docs/archive.json`.

- I ArcGIS Pro kan du importere GeoJSON via «JSON To Features». Velg punktfilen for skredsaker med punktgeometri, eller vegstrekningsfilen for linjegeometri.
- For koordinatfestede CSV-poster kan du bruke «XY Table To Point» med `lengdegrad` som X, `breddegrad` som Y og WGS 1984. Hele CSV-tabellen inkluderer også poster uten punktgeometri.
- Bruk `posisjonskvalitet` og `posisjonsgrunnlag` ved videre kartarbeid. En post merket «indirekte forslag» er en utledet stedsreferanse.

## Kjente begrensninger

- Mediesakene hentes via Google Nyheter. Lenkene går via Google og videresender til artikkelen.
  Betalingsmurer i lokalavisene gjelder som vanlig.
- Filteret ser bare på tittelen. Noen saker uten ordet skred/ras i tittelen fanges ikke.
- GitHub kjører timeplanlagte jobber med noen minutters forsinkelse, og kan hoppe over enkelte kjøringer.
- GitHub slår av planlagte kjøringer hvis repoet er helt uten aktivitet i 60 dager.
  Kontroller planlagt kjøring i Actions ved vedvarende uteblitte oppdateringer.
- NVE-delen dekker jordskred (og flom-relatert skredfare). Snøskredvarsler er ikke med ennå.
