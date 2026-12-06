import unittest

import linkage

MEDIA = {
    "id":"media-1", "title":"Steinsprang traff vegen på Fv. 53 i Sunnfjord",
    "published":"2026-12-06T12:00:00+01:00", "places":["Sunnfjord"], "road_hit":True,
}
REGOBS = {
    "id":"regobs-1", "title":"Steinsprang", "slide_type":"Steinsprang",
    "event_time":"2026-12-06T09:00:00+01:00", "municipality":"Sunnfjord",
    "municipality_id":"4647", "road_numbers":["FV53"], "road_hit":True,
    "stop":[61.45,5.86], "observation_position":[61.49,5.91],
}
DATEX = {
    "id":"datex-1", "title":"Steinsprang traff Fv53", "slide_type":"Steinsprang",
    "created":"2026-12-06T10:00:00+01:00", "municipality":"Sunnfjord",
    "municipality_id":"4647", "road_numbers":["FV53"], "road_hit":True,
    "road_name":"Førde – Vassenden", "lines":[[[61.44,5.85],[61.46,5.87]]],
}


class LinkageTests(unittest.TestCase):
    def test_tre_kilder_bevares_og_faar_begrunnede_parvise_forslag(self):
        links, positions = linkage.make_proposals([MEDIA],[REGOBS],[DATEX])
        self.assertEqual(len(links),3)
        self.assertTrue(all(link["status"] == "proposed" and link["rule_version"] == "1" for link in links))
        geo = next(link for link in links if link["sources"] == ["regobs","datex"])
        reason = next(reason for reason in geo["reasons"] if reason["rule"] == "distance")
        self.assertLess(reason["value"],0.1)
        self.assertEqual(geo["time_fields"],["event_time","created"])
        self.assertEqual(positions["media-1"]["source_record_id"],"regobs-1")
        self.assertEqual(positions["media-1"]["coordinates"],REGOBS["stop"])
        self.assertNotIn("position",MEDIA)
        self.assertEqual((links,positions),linkage.make_proposals([MEDIA],[REGOBS],[DATEX]))

    def test_ingen_kobling_hvis_veg_type_tid_eller_vegtreff_strider(self):
        variants = [
            {"road_numbers":["FV50"]}, {"slide_type":"Snøskred"}, {"road_hit":False},
            {"event_time":"2026-12-03T09:00:00+01:00"}, {"event_time":"2026-12-07T09:00:00+01:00"},
        ]
        for changes in variants:
            with self.subTest(changes=changes):
                self.assertEqual(linkage.make_proposals([MEDIA],[{**REGOBS,**changes}],[]),([],{}))

    def test_vegnummer_aliaser_og_generisk_tittel(self):
        self.assertEqual(linkage.road_numbers("Fylkesvei 53, Fv. 53, Europaveg 16 og Riksveg 7"), ["E16","FV53","RV7"])
        media = {**MEDIA,"title":"Steinsprang ved Sunnfjord"}
        registration = {**REGOBS,"title":"Steinsprang ved Sunnfjord","road_numbers":[]}
        self.assertEqual(linkage.make_proposals([media],[registration],[]),([],{}))

    def test_tvetydige_kandidater_uten_poengmargin_gir_ingen_kobling(self):
        other = {**REGOBS,"id":"regobs-2","stop":[61.47,5.90]}
        self.assertEqual(linkage.make_proposals([MEDIA],[REGOBS,other],[]),([],{}))

    def test_vegnummer_alene_eller_ukjent_publiseringstid_er_utilstrekkelig(self):
        self.assertEqual(linkage.make_proposals([{**MEDIA,"places":[]}],[REGOBS],[]),([],{}))
        self.assertEqual(linkage.make_proposals([{**MEDIA,"publication_estimated":True}],[REGOBS],[]),([],{}))

    def test_observatorposisjon_og_vegstrekning_brukes_ikke_som_indirekte_punkt(self):
        links, positions = linkage.make_proposals([MEDIA],[{**REGOBS,"stop":None}],[DATEX])
        self.assertTrue(links)
        self.assertEqual(positions,{})

    def test_motstridende_kartgrunnlag_gir_ingen_indirekte_posisjon(self):
        far = {**DATEX,"lines":[[[61.60,6.2],[61.62,6.22]]]}
        links, positions = linkage.make_proposals([MEDIA],[REGOBS],[far])
        self.assertEqual(len(links),2)
        self.assertEqual(positions,{})
