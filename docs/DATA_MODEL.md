# Datamodell

## Datakontrakt 5

`fetch.py` leser og skriver `docs/data.json` i UTF-8. Nettleseren leser samme fil. Eldre snapshots uten versjonsfelt og kildeobservasjoner kan fortsatt leses. Innhentingen fyller inn de nye feltene ved neste vellykkede kjøring.

| Felt | Betydning |
| --- | --- |
| `schema_version` | Versjon av kontrakten, `5` fra v0.7.0 |
| `articles` | Medieoppslag sortert synkende etter publiseringstid |
| `media_error` | Feilstatus ved fullstendig medieutfall. Sist kjente medieposter beholdes. |
| `warnings` | NVE-jordskredvarsler for Vestland fra nivå 2, sortert etter farenivå og starttid |
| `warnings_error` | Feilmelding eller `null`. Ved NVE-feil beholdes tidligere varsler |
| `regobs`, `regobs_error` | Regobs-hendelser og kildefeil. Siste kjente data beholdes ved feil. |
| `traffic`, `traffic_source_status` | Vegmeldinger fra DATEX II og kildestatus (`ready`, `disabled` eller `error`). |
| `incident_proposals`, `indirect_positions` | Parvise koblingsforslag og separate, utledede kartposisjoner. |
| `updated` | Sist innholdet endret seg. Uendret innhold gir ingen ny tidsstempelverdi |

| Artikkelfelt | Betydning |
| --- | --- |
| `id` | Stabil mediesak-ID. Eksisterende ID beholdes. Nye ID-er bruker prefikset `url-` og de første 20 heksadesimale tegnene fra SHA-256 av lenkenøkkelen. |
| `title`, `url`, `source` | Hovedoppslagets overskrift, original lenke fra strømmen og kildenavn. Lenken kan være en Google Nyheter-videresending. |
| `published`, `first_seen` | Tidligste kjente publisering og tidligste «først sett». Ved ukjent publisering brukes `first_seen` som sorterings- og historikktid. |
| `publication_estimated` | `true` når publiseringstid mangler. Frontend viser «Publiseringstid ukjent» og tar bare med slike saker i hele historikken. Manglende felt i eldre data behandles som kjent tid fordi den tidligere RSS-reserven ikke var merket. |
| `regions` | Sammenslått liste med `sf`, `ho` og/eller `annet`. Stedsnavn i overskrift har forrang over søkets standardregion. |
| `places` | Sammenslåtte stedsnavn fra overskrifter. Nettleseren sammenligner konkrete navn mot en tabell med omtrentlige stedsreferanser. |
| `also` | Eldre alternative lenker som `{source, url}`. De kan stamme fra tittelbasert gruppering. |
| `observations` | Unike kombinasjoner av `{title, url, source, published}` observert for samme lenkenøkkel. Første migrering kan bare bevare variantene det eldre snapshotet faktisk inneholder. |
| `road_hit` | `true`, `false` eller `null` for eksplisitt omtale av vegtreff i medietittelen. Eldre data uten feltet behandles som ukjent. |
| `trusted` | Markerer at oppslaget kom via en regional kildeoppgave. Dette påvirker om saker i `annet` beholdes mellom kjøringer. |

Tidsstempler for nye RSS-observasjoner lagres i UTC med ISO 8601. Hvis strømmen mangler en gyldig dato med tidssone, lagres `null` i observasjonen.

### Medieduplikater og migrering

Gruppering bruker identisk lenke. For en Google Nyheter RSS-artikkellenke med bare `oc` som visningsparameter brukes dens ugjennomsiktige artikkel-ID, også når parameteren mangler. Andre lenker og deres parametre sammenlignes som de er. Oppslag med ulike lenkenøkler forblir separate selv om titlene er like. Hovedoppslaget og ID-en fra den tidligste kjente posten beholdes ved migrering.

Gamle `also`-lenker beholdes som kildereferanser. De brukes sammen med tidligere hovedlenker og ID-er for å unngå at allerede observerte lenker gir nytt pushvarsel ved migrering. De brukes ikke til å gruppere nye artikler. To forskjellige Google-ID-er med samme opprinnelige artikkel kan derfor fortsatt gi duplikater. Innhentingen løser ikke opp Google-videresendinger.

NVE-poster inneholder `id`, `level`, `text`, `areas`, `regions`, `valid_from` og `valid_to`. Kommunenummer fra Vestland fordeles med en fast regel. Uten funn av kommunenummer vises varselet i begge regioner. Varslene har egne gyldighetsdatoer. Artikkeldata har ingen egne felt for hendelsestid, skredtype eller koordinater.

## Kartreferanser fra v0.4.0

Kartklassifiseringen beregnes i nettleseren fra `places` og to statiske tabeller i `docs/index.html`. Mediepunkt bruker den eksisterende tabellen med omtrentlige stedsreferanser. Saker med kun områdenavn, flere mulige steder eller uten brukbar posisjon vises i listen. Kartpunkter er stedsreferanser fra overskriften. Kildegrunnlaget oppgir sjelden selve skredpunktet.

NVE bruker Kartverkets felt `punktIOmrade` for alle de 43 Vestland-kommunene. Oppslaget bruker kommunenavnet i `areas`. Punktet representerer kommunen og kan ligge langt fra området varselet gjelder. Varsler uten kjent kommune eller kartreferanse vises i varseldetaljene. Kilden er et statisk uttrekk 6. desember 2026. Ved oppdatering listes kommunenummer fra [Vestland i Kommuneinfo](https://ws.geonorge.no/kommuneinfo/v1/fylker/46) og hvert punkt hentes fra `/kommuner/{kommunenummer}`. Geonorge oppgir koordinater som lengdegrad og breddegrad. Tabellen bruker Leaflets rekkefølge, breddegrad og lengdegrad, avrundet til fem desimaler. © Kartverket, [CC BY 4.0](https://www.kartverket.no/api-og-data/vilkar-for-bruk).

## Regobs og vegtreff fra v0.5.0

Registreringer forblir separate fra mediesaker med ID `regobs-<RegId>`, originaladresse, kilde, eventuelt offentlig observatørnavn og skredtype. `observed` er observasjonstid, mens `event_time`, `earliest_event_time` og `event_end` er tider fra selve hendelsesskjemaet når de finnes. `municipality` og `municipality_id` gjelder registreringens oppgitte kommune. `start`, `stop` og `observation_position` lagrer egne koordinatpar som breddegrad og lengdegrad. Kartet bruker et registrert stoppunkt, eventuelt et registrert løsnepunkt. Observasjonsposisjonen brukes aldri som skredpunkt. Kartpunkt utenfor en grov Vestland-ramme vises ikke.

`road_hit` har verdiene `true` for eksplisitt treff, `false` for eksplisitt avkreftelse og `null` når grunnlaget er uavklart. Regelen undersøker medietittelen eller Regobs-hendelsens kommentar. En stengt veg eller Regobs-kode 120/220 betyr ikke i seg selv at skredmassene traff vegen. Koden angis separat som `road_affected`. Motstridende, hypotetisk eller utydelig omtale kan gi ukjent treff. Bruk originalkilden ved behov for verifisering.

## Vegmeldinger fra v0.6.0

Listen `traffic` inneholder egne kildeposter med `id` (prefiks `datex-`), `situation_id`, `record_id`, `version` og `version_time`. Den nyeste versjonen per meldings-ID brukes. `created`, `valid_from` og `valid_to` bevares separat. Kilden er et snapshot. Meldinger som forsvinner fra et nytt snapshot forsvinner også fra modellen. Utløpte og suspenderte meldinger tas ikke med, og frontend utelater utløpte meldinger også ved kildefeil.

Vegnummer og stedsbeskrivelse lagres i `road_numbers` og `road_name`. `position` er oppgitt meldingspunkt. `lines` er oppgitte vegstrekninger i breddegrad/lengdegrad. DATEX der bare en stedreferanse (for eksempel OpenLR) er tilgjengelig, tegnes ikke som en gjettet strekning. En registrering kan vises uten markør hvis den oppgir Vestland på annen måte. Ved tilgjengelige koordinater brukes [Kartverkets Kommuneinfo](https://ws.geonorge.no/kommuneinfo/v1/) til å bekrefte kommunen for minst ett referansepunkt. Strekningen lagres i sin helhet, også der den krysser en fylkesgrense. Hvis bare fylket er kjent, vises meldingen under Hele Vestland. © Kartverket.

Skredrelevans kommer fra DATEX-kode eller tydelig offentlig meldingstekst. `road_hit` beregnes med samme konservative tekstregel som for Regobs. Vegstenging og varslet skredfare gir ukjent vegtreff uten tekst om fysisk treff. `traffic_status` bevarer kildens eventuelle stengings- eller trafikkode. Originalkilden er en Vegvesen-lenke når den finnes i meldingen, ellers Vegvesenets trafikkoversikt.

## Automatiske koblingsforslag fra v0.7.0

`incident_proposals` inneholder forslag med stabil `id`, to kilde-ID-er i `records`, status `proposed`, kildekategorier, `rule_version`, `time_fields`, `score` og `reasons`. Hver begrunnelse har regelnavn, observert verdi og poengbidrag. Kildepostene beholdes separat. Tre kildepar kan peke mot samme mulige hendelse, men forslaget i ett par overføres ikke automatisk til andre par. Ved kildefeil utelates den berørte kilden fra beregningen av nye forslag.

Regel 1 vurderer bare poster fra ulike kildetyper. Kjente, motstridende vegnumre, kommunekoder, skredtyper eller vegtreff avviser en kandidat. Beregnet geografisk avstand over 12 km og tidsforskjell over 36 timer avviser også. Medietid mer enn to timer før uttrykkelig hendelsestid i Regobs avvises. Ukjent publiseringstid og rene farevarsler gir ikke kandidater.

| Grunnlag | Poeng |
| --- | --- |
| Tidsforskjell | 2 til og med 12 timer, ellers 1 innenfor 36 timer |
| Samme normaliserte vegnummer | 4 |
| Samme beskrevne vegstrekning | 3 |
| Felles konkret stedsreferanse eller lik kommunekode | 3 |
| Sammenfallende skredtype | 2 |
| Avstand til registrert skredpunkt eller oppgitt vegstrekning | 4 til og med 2 km, 2 til og med 5 km |
| Tekstlikhet | 1 ved minst to felles innholdsord og minst 35 prosent Jaccard-likhet, etter at kjente steds- og typeord er fjernet |

Et forslag krever en lokal forankring, minst åtte poeng og at begge poster er hverandres beste kandidat for det aktuelle kildeparet. Forskjellen til nest beste kandidat må være minst to poeng. Poengsummen er et regelresultat uten statistisk tolkning.

`indirect_positions` kan inneholde et forslag per mediesak med `kind`, `coordinates`, `source_record_id` og `proposal_id`. Ved flere egnede punktkilder foretrekkes Regobs. Avvik over to kilometer mellom to kildepunkter, eller over fem kilometer fra punkt til tilknyttet vegstrekning, stanser utledning. Observatørposisjoner og midtpunkt på vegstrekningen kan ikke gi et indirekte skredpunkt. Et registrert løsne- eller stoppunkt fra Regobs prioriteres foran en omtrentlig mediereferanse i kart og eksport når koblingsreglene har gitt et entydig forslag. Andre utledede punkt brukes når mediet mangler kartreferanse. Mediepunktet merkes som indirekte, mens den opprinnelige stedsreferansen beholdes. Lokalt avviste koblinger brukes ikke på situasjonskartet.

## Lokal vurderingslogg fra v0.8.0

Manuelle vurderinger lagres separat i nettleseren under `skredmonitor.review.v1.`, én oppføring per handling. Hver oppføring har unik ID, tidsstempel, begrunnelse, type, mål, avgjørelse og kildesnapshot. Det lagres ingen vurderinger i `data.json`. Siste oppføring per mål styrer visningen, mens eldre oppføringer beholdes i loggen.

Koblingsvurderinger lagrer forslag, regelgrunnlag og evt. erstatningspost. Nytt kildegrunnlag eller endret regel gjør den lokale avgjørelsen utdatert. Avvisning eller bytte til en annen kildepost skjuler indirekte punkt som var avledet fra det aktuelle forslaget. En manuelt korrigert kobling gir ikke automatisk ny kartposisjon.

Punktvurderinger lagrer originalreferansen, forrige viste posisjon og eventuelt et manuelt punkt. Ved endret originalgrunnlag vises kildepunktet igjen, og den lokale korrigeringen ligger fortsatt i loggen. En DATEX-linje kan følges opp gjennom koblinger, mens punktkorrigering er tilgjengelig for saker som kan vises som punkt. Rå kildedata, varsler og innhentingsregler påvirkes ikke.

## Historisk kildearkiv fra v0.9.0

`docs/archive.json` har kontrakt `version: 1`, oppstartstid `started` og `records`. Hver arkivpost har `category`, stabil `key` og siste tilgjengelige kildepost i `record`. Medier bruker samme lenkenøkkel som ved deduplisering. Regobs og DATEX bruker kilde-ID. Et indirekte posisjonsforslag fra datakjøringen ligger separat i `indirect` med kildereferanse.

Arkiveringen starter med forrige og nytt situasjonssnapshot ved første vellykkede kjøring. Kildeposter beholdes når de faller ut av de løpende datasettene. Historiske revisjoner av samme post lagres ikke som egne rader. Eldre data utover startgrunnlaget blir ikke tilbakefylt. Arkivet inneholder kildeposter, så kilder om samme skred kan gi flere rader. NVE-varsler og lokale vurderinger ligger utenfor kildearkivet. Arkivfilen oppdateres bare ved endret innhold. Ved en arkivfeil bevares forrige fil, og situasjonssiden kan fortsatt oppdateres.

CSV bruker UTF-8 med BOM. Den inkluderer også poster uten kartgeometri og har egne felt for breddegrad, lengdegrad, posisjonskvalitet og posisjonsgrunnlag. Vegstrekninger har tomme koordinatfelt i CSV. GeoJSON har separate FeatureCollections for Point og MultiLineString i WGS 84 med lengdegrad først. En vegstrekning beholdes som linje. Utledede mediepunkt er merket «indirekte forslag» og har kilde-ID som grunnlag.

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
