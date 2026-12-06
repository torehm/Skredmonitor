# Datamodell

## Dagens kontrakt

`fetch.py` leser og skriver `docs/data.json` i UTF-8. Nettleseren leser samme fil.

| Felt | Betydning |
| --- | --- |
| `articles` | Medieoppslag sortert synkende etter publiseringstid |
| `warnings` | NVE-jordskredvarsler for Vestland fra nivå 2, sortert etter farenivå og starttid |
| `warnings_error` | Feilmelding eller `null`. Ved NVE-feil beholdes tidligere varsler |
| `updated` | Sist innholdet endret seg. Uendret innhold gir ingen ny tidsstempelverdi |

| Artikkelfelt | Betydning |
| --- | --- |
| `id` | Første 12 heksadesimale tegn i SHA-1 av normalisert overskrift. Normaliseringen fjerner tegn utenfor `0–9`, `a–z`, `æøå` og avkorter til 70 tegn |
| `title`, `url`, `source` | Hovedoppslagets overskrift, kildeadresse og kildenavn. Nettadressen er ofte en Google Nyheter-videresending |
| `published`, `first_seen` | Publiseringstid og først sett, ISO 8601 i UTC. Ved ugyldig RSS-dato brukes tidspunktet for innhenting som publiseringstid |
| `regions` | Liste med `sf`, `ho` og/eller `annet`. Stedsnavn i overskrift har forrang over søkets standardregion |
| `places` | Sorterte stedsnavn funnet i overskriften. Nettleseren slår opp første stedsnavn i en fast koordinattabell |
| `also` | Alternative lenker som `{source, url}` når normalisert tittel er lik og kilden er forskjellig |
| `trusted` | Marker at oppslaget kom via en regional kildeoppgave. Dette påvirker om saker i `annet` beholdes mellom kjøringer |

NVE-poster inneholder `id`, `level`, `text`, `areas`, `regions`, `valid_from` og `valid_to`. Kommunenummer fra Vestland fordeles med en fast regel. Uten funn av kommunenummer vises varselet i begge regioner. Varslene har egne gyldighetsdatoer. Artikkeldata har ingen egne felt for hendelsestid, skredtype eller koordinater.

## Videre modell

Skill en fysisk hendelse fra kildeposter. Behold hver medieartikkel, Regobs-registrering og vegmelding med kildeidentitet, originaladresse, opprinnelig tidsinformasjon og eventuelle originalkoordinater. Skill publiserings-, observasjons- og hendelsestid, og bevar tidsoppløsning når tidspunktet er omtrentlig. Bevar eventuell vegstrekning som strekning.

Registrer hver foreslått kobling med status, begrunnelse og regelversjon. Bruk vegnummer og strekning, stedsnavn og kommune, tidsvinduer, geografisk avstand, skredtype og tekstlikhet som etterprøvbare kriterier. Bruk manuell godkjenning der grunnlaget krever det, og vis foreslåtte koblinger som usikre. Duplikater av én medieartikkel og ulike oppslag om samme skred er to forskjellige beslutninger.

| Posisjonstype | Betydning |
| --- | --- |
| Direkte registrert | Kilden oppgir uttrykkelig skredpunktet |
| Indirekte lokalisert | Posisjon utledet fra en koblet post, med begrunnelse og usikkerhet |
| Omtrentlig | Eksempelvis tettsted, kommunesenter, usikker observasjon eller vegstrekning |
| Ukjent | Ingen brukbar posisjon for hendelsen |

Hold utledede koordinater og geometrityper adskilt fra originalgrunnlaget. Observatørposisjon, varselområde og vegstrekning kan ha betydelig avstand til skredpunktet. En sannsynlig kobling kan gi en mediesak uten posisjon en indirekte lokalisering. Lagre opphavet og statusen også når den utledede posisjonen vises på kartet.
