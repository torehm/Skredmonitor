export const REVIEW_PREFIX = "skredmonitor.review.v1.";

export function readReviewLog(storage){
  const entries = [];
  for (let index = 0; index < storage.length; index++){
    const key = storage.key(index);
    if (!key?.startsWith(REVIEW_PREFIX)) continue;
    try {
      const entry = JSON.parse(storage.getItem(key));
      if (entry?.id && entry?.at && entry?.target && entry?.kind) entries.push(entry);
    } catch {}
  }
  return entries.sort((a,b) => a.at.localeCompare(b.at) || a.id.localeCompare(b.id));
}

export function writeReview(storage, entry){
  storage.setItem(REVIEW_PREFIX + entry.id, JSON.stringify(entry));
}

export function latestReviews(entries, kind){
  return new Map(entries.filter(entry => entry.kind === kind).map(entry => [entry.target,entry]));
}

export function reviewBasis(proposal, records){
  return JSON.stringify([
    proposal.rule_version, proposal.reasons, proposal.time_fields,
    ...records.map(record => [
      record.id, record.title, record.url, record.event_time, record.observed, record.published,
      record.created, record.version, record.road_hit, record.regions, record.places,
      record.stop, record.start, record.position, record.lines
    ])
  ]);
}

export function positionBasis(record, original){
  return JSON.stringify([record.id, record.title, record.url, record.stop, record.start,
    record.position, record.lines, original]);
}

export function parsePosition(latitude, longitude){
  const values = [latitude,longitude].map(value => value.trim().replace(",","."));
  if (!values.every(value => /^\d+(?:\.\d+)?$/.test(value))) return null;
  const [lat,lon] = values.map(Number);
  if (lat < 59.4 || lat > 62.5 || lon < 4 || lon > 8.5) return null;
  return [lat,lon];
}
