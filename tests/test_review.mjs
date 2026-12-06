import assert from "node:assert/strict";
import test from "node:test";
import {readReviewLog,writeReview,latestReviews,reviewBasis,positionBasis,parsePosition} from "../docs/review.mjs";

test("lokale vurderinger beholder historikk og siste avgjørelse", () => {
  const map = new Map();
  const storage = {
    get length(){ return map.size; },
    key(index){ return [...map.keys()][index]; },
    getItem:key => map.get(key),
    setItem:(key,value) => map.set(key,value)
  };
  const first = {id:"1",at:"2026-12-05T10:00:00Z",target:"link-a",kind:"link",decision:"approved"};
  const last = {...first,id:"2",at:"2026-12-05T11:00:00Z",decision:"rejected"};
  writeReview(storage,last);
  writeReview(storage,first);
  storage.setItem("skredmonitor.review.v1.invalid","broken-json");
  assert.deepEqual(readReviewLog(storage),[first,last]);
  assert.deepEqual(latestReviews(readReviewLog(storage),"link").get("link-a"),last);
  assert.equal(latestReviews(readReviewLog(storage),"position").size,0);
});

test("endret kilde eller regel gir nytt vurderingsgrunnlag", () => {
  const proposal = {rule_version:"1",reasons:[{rule:"road",value:["FV53"],points:4}],time_fields:["published","event_time"]};
  const one = {id:"media-1",title:"Skred på FV53"};
  const two = {id:"regobs-1",title:"Steinsprang",stop:[61.45,5.86]};
  const basis = reviewBasis(proposal,[one,two]);
  assert.equal(reviewBasis(proposal,[one,{...two}]),basis);
  assert.notEqual(reviewBasis(proposal,[one,{...two,stop:[61.45,5.87]}]),basis);
  assert.notEqual(reviewBasis({...proposal,rule_version:"2"},[one,two]),basis);
});

test("kartpunkt godtar desimalkomma og avviser verdier utenfor kartområdet", () => {
  assert.deepEqual(parsePosition(" 61,45 ","5.86"),[61.45,5.86]);
  for (const input of [["","5.86"],["59.3","5.86"],["61.45","9.0"],["61.45abc","5.86"]]){
    assert.equal(parsePosition(...input),null);
  }
});

test("endret originalposisjon gjør tidligere punktvurdering utdatert", () => {
  const record = {id:"regobs-1",title:"Steinsprang",stop:[61.45,5.86]};
  const original = {coords:[61.45,5.86],label:"Registrert stoppunkt"};
  assert.equal(positionBasis(record,original),positionBasis({...record}, {...original}));
  assert.notEqual(positionBasis(record,original),positionBasis({...record,stop:[61.45,5.87]},original));
});
