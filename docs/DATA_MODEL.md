# Datamodell

## Datakontrakt 2

`fetch.py` leser og skriver `docs/data.json` i UTF-8. Nettleseren leser samme fil. Eldre snapshots uten versjonsfelt og kildeobservasjoner kan fortsatt leses. Innhentingen fyller inn de nye feltene ved neste vellykkede kjøring.

| Felt | Betydning |
| --- | --- |
| `schema_version` | Versjon av kontrakten, `2` fra v0.3.0 |
| `articles` | Medieoppslag sortert synkende etter publiseringstid |
| `warnings` | NVE-jordskredvarsler for Vestland fra nivå 2, sortert etter farenivå og starttid |
| `warnings_error` | Feilmelding eller `null`. Ved NVE-feil beholdes tidligere varsler |
| `updated` | Sist innholdet endret seg. Uendret innhold gir ingen ny tidsstempelverdi |

| Artikkelfelt | Betydning |
| --- | --- |
| `id` | Stabil mediesak-ID. Eksisterende ID beholdes. Nye ID-er bruker prefikset `url-` og de første 20 heksadesimale tegnene fra SHA-256 av lenkenøkkelen. |
| `title`, `url`, `source` | Hovedoppslagets overskrift, original lenke fra strømmen og kildenavn. Lenken kan være en Google Nyheter-videresending. |
| `published`, `first_seen` | Tidligste kjente publisering og tidligste «først sett». Ved ukjent publisering brukes `first_seen` som sorterings- og historikktid. |
| `publication_estimated` | `true` når publiseringstid mangler. Frontend viser «Publiseringstid ukjent» og tar bare med slike saker i hele historikken. Manglende felt i eldre data behandles som kjent tid fordi den tidligere RSS-reserven ikke var merket. |
| `regions` | Sammenslått liste med `sf`, `ho` og/eller `annet`. Stedsnavn i overskrift har forrang over søkets standardregion. |
| `places` | Sammenslåtte stedsnavn fra overskrifter. Nettleseren slår opp første navn i en fast koordinattabell. |
| `also` | Eldre alternative lenker som `{source, url}`. De kan stamme fra tittelbasert gruppering. |
| `observations` | Unike kombinasjoner av `{title, url, source, published}` observert for samme lenkenøkkel. Første migrering kan bare bevare variantene det eldre snapshotet faktisk inneholder. |
| `trusted` | Markerer at oppslaget kom via en regional kildeoppgave. Dette påvirker om saker i `annet` beholdes mellom kjøringer. |

Tidsstempler for nye RSS-observasjoner lagres i UTC med ISO 8601. Hvis strømmen mangler en gyldig dato med tidssone, lagres `null` i observasjonen.

### Medieduplikater og migrering

Gruppering bruker identisk lenke. For en Google Nyheter RSS-artikkellenke med bare `oc` som visningsparameter brukes dens ugjennomsiktige artikkel-ID, også når parameteren mangler. Andre lenker og deres parametre sammenlignes som de er. Oppslag med ulike lenkenøkler forblir separate selv om titlene er like. Hovedoppslaget og ID-en fra den tidligste kjente posten beholdes ved migrering.

Gamle `also`-lenker beholdes som kildereferanser. De brukes sammen med tidligere hovedlenker og ID-er for å unngå at allerede observerte lenker gir nytt pushvarsel ved migrering. De brukes ikke til å gruppere nye artikler. To forskjellige Google-ID-er med samme opprinnelige artikkel kan derfor fortsatt gi duplikater. Innhentingen løser ikke opp Google-videresendinger.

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
