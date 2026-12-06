import assert from "node:assert/strict";
import test from "node:test";
import {archiveRows,selectRows,counts,toCsv,toGeoJson} from "../docs/archive.mjs";

const entries = [
  {category:"media",record:{id:"m",title:'=FORMEL("æ")',source:"Førde",regions:["sf"],published:"2026-12-06T01:00:00Z"},
    indirect:{coordinates:[61,6],source_record_id:"regobs-1"}},
  {category:"media",record:{id:"unknown",title:"Ukjent",publication_estimated:true,published:"2026-12-05T01:00:00Z"}},
  {category:"traffic",record:{id:"v",title:"Vegmelding",source:"Statens vegvesen",created:"2026-11-01T10:00:00Z",
    road_hit:false,lines:[[[61,6],[61.1,6.2]]],position:[60.5,5.5]}},
  {category:"regobs",record:{id:"r",title:"Regobs",source:"Regobs",observed:"2026-11-01T10:00:00Z",
    observation_position:[60.5,5.5]}},
];
const rows = archiveRows(entries, () => ({label:"Ukjent"}), () => ["Steinsprang"], value => value.slice(0,10));

test("datointervall er inkluderende og utelater ukjent dato ved avgrensning", () => {
  const selection = selectRows(rows,{from:"2026-12-06",to:"2026-12-06",category:"media",region:"sf"});
  assert.deepEqual(selection.map(row => row.id),["m"]);
  assert.equal(selectRows(rows,{road:"Nei"}).length,1);
  assert.deepEqual(counts(rows,row => [...row.types,...row.types]),[["Steinsprang",4]]);
});

test("CSV beholder poster uten punkt og gjør formeltekst ufarlig", () => {
  const csv = toCsv(rows);
  assert.ok(csv.startsWith("\uFEFF"));
  assert.match(csv, /"'=FORMEL\(""æ""\)"/);
  assert.match(csv, /"unknown"/);
  assert.match(csv, /"indirekte forslag","regobs-1","61","6"/);
});

test("GeoJSON skiller vegstrekning fra punkt og bruker lengdegrad først", () => {
  const points = toGeoJson(rows,"points");
  assert.deepEqual(points.features.map(feature => feature.id),["m"]);
  assert.deepEqual(points.features[0].geometry.coordinates,[6,61]);
  assert.equal(points.features[0].properties.posisjonskvalitet,"indirekte forslag");
  const lines = toGeoJson(rows,"lines");
  assert.deepEqual(lines.features.map(feature => feature.id),["v"]);
  assert.deepEqual(lines.features[0].geometry,{type:"MultiLineString",coordinates:[[[6,61],[6.2,61.1]]]});
});

test("Regobs kan erstatte omtrentlig mediepunkt, mens vegmeldinger ikke gjør det", () => {
  const indirect = {coordinates:[61.9264519976,5.543330052],source_record_id:"regobs-471412"};
  const original = {coords:[61.9087,6],label:"Omtrentlig · Stad"};
  const article = {id:"stad",title:"Ras i tunnel på riksvei 15 i Stad kommune"};
  const [regobs,traffic] = archiveRows([
    {category:"media",record:article,indirect},
    {category:"media",record:{...article,id:"veg"},indirect:{...indirect,source_record_id:"datex-15"}}
  ], () => original, () => ["Ukjent skredtype"], () => "");
  assert.deepEqual(regobs.point,indirect.coordinates);
  assert.equal(regobs.quality,"indirekte forslag");
  assert.deepEqual(traffic.point,original.coords);
  assert.deepEqual(original.coords,[61.9087,6]);
});
