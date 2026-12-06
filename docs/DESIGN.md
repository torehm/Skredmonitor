# Design for Skredmonitor

## Dagens grensesnitt

Dashbordet er en statisk HTML-side som leser `data.json` ved innlasting. Områdevalget styrer mediesaker og NVE-varsler. «Hele Vestland» inkluderer også mediesaker merket `annet`. Kildevalget gjelder mediesaker, og utelater skjulte saker fra både kart og liste.

Fra 1050 piksler bredde vises kart og liste sammen som standard. Brukeren kan også velge separate visninger. Under denne bredden vises liste som standard. Region, visning, tema, skjulte kilder og siste besøk lagres i nettleseren. Tema følger systemet frem til brukeren velger lyst eller mørkt.

## v0.2.0

- NVE/Varsom har en fast plass over kart og liste. Sammendraget viser høyeste aktive nivå for valgt område, og detaljene viser gyldighet for aktive, kommende og utløpte varsler samt varsler med ukjent gyldighet. Kilde- og datafeil får en egen status.
- Mediekort viser stedsnavn fra overskriften når de finnes, medieomtalt skredtype når tittelen gir grunnlag for den, kilde og publiseringstid. Når flere skredtyper nevnes, vises «Flere skredtyper». Tider vises i tidssonen Europe/Oslo.
- Leaflet og OpenStreetMap viser eksisterende artikkelmarkører og aktive varselmarkører med tegnforklaring og kartkreditering. Punktplassering for mediesaker er omtrentlig, og varselmarkørene viser kommunesentre. Mediesaker og varseldetaljer er tilgjengelige når Leaflet ikke kan lastes.
- Siste endring av data vises i toppfeltet. Bunnfeltet har versjon og en endringslogg som kan åpnes på siden. Regobs og vegmeldinger står som senere leveranser i veikartet.

## v0.3.0

Publiseringstidsfilteret har valgene siste 24 timer, 7 døgn, 21 døgn og hele historikken. Det gjelder mediesaker, områdeantall og artikkelmarkører. NVE-status følger varselets egen gyldighet. Filteret tar med begge tidsgrensene i valgte perioder helt frem til nå. Oppslag med ukjent publiseringstid er tilgjengelige under hele historikken og merkes i listen. Valget lagres lokalt i nettleseren.

Kartlag, gruppering av overlappende punkter, fullskjerm og bedre geografisk nøyaktighet hører til v0.4.0. Angi posisjonens kvalitet når denne vises, særlig for indirekte eller omtrentlige treff.
