const sourceLabels = {media:"Medier", regobs:"Regobs", traffic:"Vegmeldinger"};

export function useIndirectMediaPoint(original, indirect){
  return validPoint(indirect?.coordinates)
    && (!validPoint(original.coords) || indirect.source_record_id?.startsWith("regobs-"));
}

export function archiveRows(entries, originalReference, slideTypes, dayKey){
  return entries.map(entry => {
    const category = entry.category;
    const article = {...entry.record, regobs:category === "regobs", traffic:category === "traffic"};
    const date = article.regobs ? article.event_time || article.observed
      : article.traffic ? article.created || article.version_time || article.valid_from : article.published;
    const knownDate = !article.publication_estimated && Number.isFinite(Date.parse(date));
    const reference = originalReference(article);
    const lines = article.traffic ? (article.lines || []).filter(line => line.length >= 2 && line.every(validPoint)) : [];
    let point = null;
    let quality = "ukjent";
    let basis = "";
    if (lines.length){
      quality = "vegstrekning";
      basis = article.source;
    } else if (category === "media" && useIndirectMediaPoint(reference,entry.indirect)){
      point = entry.indirect.coordinates;
      quality = "indirekte forslag";
      basis = entry.indirect.source_record_id;
    } else if (validPoint(article.traffic ? article.position : reference.coords)){
      point = article.traffic ? article.position : reference.coords;
      quality = article.traffic ? "meldingspunkt" : article.regobs ? "registrert" : "omtrentlig";
      basis = article.traffic ? "Punkt for vegmelding" : reference.label;
    }
    return {
      id:article.id, category, kind:sourceLabels[category] || category,
      title:article.title, source:article.source, url:article.url,
      date:knownDate ? date : "", day:knownDate ? dayKey(date) : "",
      date_kind:article.regobs ? (article.event_time ? "hendelse" : "observasjon")
        : article.traffic ? (article.created ? "melding" : article.version_time ? "oppdatert" : "gyldig fra") : "publisering",
      types:slideTypes(article), regions:article.regions || [],
      place:article.municipality || (article.places || []).join(", "),
      road_hit:article.road_hit === true ? "Ja" : article.road_hit === false ? "Nei" : "Ukjent",
      roads:(article.road_numbers || []).join(", "), road_name:article.road_name || "",
      valid_from:article.valid_from || "", valid_to:article.valid_to || "",
      quality,basis,point,lines
    };
  }).sort((a,b) => (Date.parse(b.date) || 0) - (Date.parse(a.date) || 0) || a.id.localeCompare(b.id));
}

function validPoint(point){
  return Array.isArray(point) && point.length === 2 && point.every(Number.isFinite)
    && Math.abs(point[0]) <= 90 && Math.abs(point[1]) <= 180;
}

export function selectRows(rows, filters){
  return rows.filter(row => {
    if ((filters.from || filters.to) && !row.day) return false;
    return (!filters.from || row.day >= filters.from) && (!filters.to || row.day <= filters.to)
      && (!filters.category || row.category === filters.category)
      && (!filters.region || row.regions.includes(filters.region))
      && (!filters.type || row.types.includes(filters.type))
      && (!filters.road || row.road_hit === filters.road);
  });
}

export function counts(rows, values){
  const totals = new Map();
  for (const row of rows){
    for (const value of new Set(values(row))) totals.set(value,(totals.get(value) || 0) + 1);
  }
  return [...totals];
}

function attributes(row){
  return {
    id:row.id, tittel:row.title, kilde:row.source, kildetype:row.kind, kilde_url:row.url,
    tidspunkt:row.date, tidspunktstype:row.date ? row.date_kind : "", skredtype:row.types.join(" | "),
    omrade:row.regions.join(" | "), sted:row.place, vegtreff:row.road_hit, vegnummer:row.roads,
    vegstrekning:row.road_name, gyldig_fra:row.valid_from, gyldig_til:row.valid_to,
    posisjonskvalitet:row.quality, posisjonsgrunnlag:row.basis
  };
}

export function toCsv(rows){
  const columns = [...Object.keys(attributes({types:[],regions:[]})), "breddegrad", "lengdegrad"];
  function cell(value){
    let text = String(value ?? "");
    if (typeof value === "string" && /^(?:[\t\r\n]|[\s\uFEFF]*[=+@-])/.test(text)) text = "'" + text;
    return '"' + text.replaceAll('"','""') + '"';
  }
  const lines = rows.map(row => {
    const values = attributes(row);
    return [...Object.values(values), ...(row.point || ["",""])].map(cell).join(",");
  });
  return "\uFEFF" + [columns.map(cell).join(","), ...lines].join("\r\n") + "\r\n";
}

export function toGeoJson(rows, geometry){
  const xy = ([lat,lon]) => [lon,lat];
  const features = rows.flatMap(row => {
    let shape;
    if (geometry === "points" && row.point){
      shape = {type:"Point",coordinates:xy(row.point)};
    } else if (geometry === "lines" && row.lines.length){
      // Én ensartet geometritype i eksporten for GIS-verktøy.
      shape = {type:"MultiLineString",coordinates:row.lines.map(line => line.map(xy))};
    }
    return shape ? [{type:"Feature",id:row.id,geometry:shape,properties:attributes(row)}] : [];
  });
  return {type:"FeatureCollection",features};
}
