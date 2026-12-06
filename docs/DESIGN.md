# Design for Skredmonitor

## Dagens grensesnitt

Én statisk HTML-side laster `data.json` ved sideåpning. Den viser dagsgrupperte medieoppslag, oppdateringstid, regionfaner, kildefilter, NVE-sammendrag og separate liste- og kartvisninger. «Alle» inkluderer også artikler med region `annet`. Region, visning, skjulte kilder og siste besøk lagres i nettleseren. Mørkt tema følger systemvalg. NVE-detaljer kan åpnes fra statusknappen.

Leaflet 1.9.4 og OpenStreetMap gir et grunnkart, tegnforklaring, varselmarkører ved kommunesentre og artikkelmarkører ved første kjente stedsnavn. Markører for artikler har en deterministisk forskyvning for å redusere overlapping. Kart og avstand kan derfor bare tolkes omtrentlig. Kilder med skjulte hovedoppslag kan også påvirke synligheten til eventuelle alternative kilder.

## v0.2.0

- Behold Sogn og Fjordane, Hordaland og hele Vestland som geografiske valg, samt separat liste og kart.
- Tilrettelegg for kart og liste samtidig på store skjermer. Verifiser PC, nettbrett og mobil samt lyst og mørkt tema.
- Gi aktive NVE-varsler en tydelig plass. Vis gyldighet og datastatus slik at kildefeil og gamle data kan skilles fra bekreftet fravær av varsler.
- Bruk kompakte kort for sted, skredtype, tidspunkt og kilde. Vis tidspunktet som publiseringstid for medieoppslag. Ukjente felt må komme tydelig frem.
- Gjør oppdateringsstatus, versjonsnummer og endringslogg lett tilgjengelig. Presenter Regobs og vegmeldinger som planlagte kilder inntil de er integrert.
- Behold lenker til originalkildene, kartets tegnforklaring og kartets kreditering. Behold tastaturnavigasjon og tydelig fokus.

Tidsfilter og datamodell hører til v0.3.0. Kartlag, gruppering av overlappende punkter, fullskjerm og bedre geografisk nøyaktighet hører til v0.4.0. Angi posisjonens kvalitet når denne vises, særlig for indirekte eller omtrentlige treff.
