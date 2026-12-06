# Utvikling av Skredmonitor

- Bruk norsk i grensesnitt, dokumentasjon og statusrapporter.
- Arbeid på separate utviklingsgrener og lever pull requests til prosjekteier. Produksjonssetting, merge, direkte push til `main` og endringer i produksjonsoppsettet krever eksplisitt godkjenning.
- Bruk lokale testdata. Hold produksjonens NTFY-innstillinger og hemmeligheter utenfor testmiljøet. Unngå logging av tokens og andre hemmeligheter.
- Bevar funksjonalitet og kompatibilitet med eksisterende `docs/data.json`. Foretrekk standardbiblioteket og eksisterende frontend før nye avhengigheter.
- Følg godkjent versjonsomfang i [ROADMAP.md](ROADMAP.md). Start visuell modernisering etter gjennomgang av v0.1.0.
- Kjør `python -B -m unittest discover -s tests -v`. Prøv berørte frontend-flyter med lokale data ved endringer i grensesnitt eller datakontrakt.
- Oppdater [CHANGELOG.md](CHANGELOG.md) og [docs/STATUS.md](docs/STATUS.md) etter hver utviklingsrunde. Dokumenter design- og datamodellendringer der de hører hjemme.
