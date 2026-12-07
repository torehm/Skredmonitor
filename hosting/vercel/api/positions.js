import { get, list, put } from "@vercel/blob";

const origin = "https://torehm.github.io";
const prefix = "positions/";
const maxSize = 16_384;

function entryFrom(body) {
  const limits = { id: 36, target: 512, title: 1024, basis: 8192, reason: 600 };
  if (!body || Array.isArray(body) || typeof body !== "object" ||
      Buffer.byteLength(JSON.stringify(body)) > maxSize) return null;
  for (const [key, limit] of Object.entries(limits)) {
    if (typeof body[key] !== "string" || !body[key].trim() || body[key].length > limit) return null;
  }
  const { id, target, title, basis, reason, decision, coordinates } = body;
  if (!/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(id)) return null;
  let source;
  try {
    source = JSON.parse(basis);
  } catch {
    return null;
  }
  if (!Array.isArray(source) || source.length !== 8 || source[0] !== target) return null;
  const entry = { id, target, title, basis, reason, decision, at: new Date().toISOString(), kind: "position", shared: true };
  if (decision === "reset") return entry;
  if (decision !== "corrected" || !Array.isArray(coordinates) ||
      coordinates.length !== 2 || !coordinates.every(Number.isFinite)) return null;
  const [lat, lon] = coordinates;
  if (!(lat >= 59.4 && lat <= 62.5 && lon >= 4 && lon <= 8.5)) return null;
  return { ...entry, coordinates };
}

async function readEntries() {
  const entries = [];
  let cursor;
  do {
    const page = await list({ prefix, cursor, limit: 100 });
    const results = await Promise.all(page.blobs.map(async ({ pathname }) => {
      const blob = await get(pathname, { access: "private" });
      if (blob?.statusCode !== 200 || !blob.stream) throw new Error("Ufullstendig logg");
      return new Response(blob.stream).json();
    }));
    entries.push(...results);
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return entries.sort((a, b) => a.at.localeCompare(b.at) || a.id.localeCompare(b.id));
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("Vary", "Origin");
  res.setHeader("Access-Control-Allow-Origin", origin);
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  if (req.method === "OPTIONS") return res.status(204).end();
  const writable = process.env.POSITIONS_READ_ONLY !== "true";
  try {
    if (req.method === "GET") return res.status(200).json({ entries: await readEntries(), writable });
    if (req.method !== "POST") return res.status(405).end();
    if (!writable || (req.headers.origin && req.headers.origin !== origin)) return res.status(403).end();
    if (req.headers["content-type"]?.split(";")[0] !== "application/json") return res.status(415).end();
    const entry = entryFrom(req.body);
    if (!entry) return res.status(400).json({ error: "Ugyldig kartkorrigering." });

    const pathname = `${prefix}${entry.id}.json`;
    try {
      await put(pathname, JSON.stringify(entry), {
        access: "private", contentType: "application/json", addRandomSuffix: false, allowOverwrite: false
      });
    } catch (error) {
      // En nettverksfeil etter vellykket lagring kan medføre et gjentatt kall.
      const existing = await get(pathname, { access: "private" });
      if (existing?.statusCode !== 200) throw error;
    }
    return res.status(200).json({ saved: true });
  } catch {
    return res.status(503).json({ error: "Felles vurderingslogg er utilgjengelig." });
  }
}
