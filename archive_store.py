"""Oppdater det historiske kildearkivet uavhengig av situasjonssiden."""

import json
import tempfile
from pathlib import Path


SOURCE_FIELDS = {"media": "articles", "regobs": "regobs", "traffic": "traffic"}


def update_archive(path, previous, snapshot, now, media_key):
    archive = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if archive is not None and (not isinstance(archive, dict) or archive.get("version") != 1
                                or not isinstance(archive.get("records"), list) or not archive.get("started")):
        raise ValueError("Ukjent arkivversjon")

    entries = {entry["key"]: entry for entry in archive["records"]} if archive else {}
    for source_snapshot in ((previous, snapshot) if archive is None else (snapshot,)):
        for category, field in SOURCE_FIELDS.items():
            for record in source_snapshot.get(field, []):
                identity = media_key(record["url"]) if category == "media" else record["id"]
                key = f"{category}:{identity}"
                entry = {"key": key, "category": category, "record": record}
                indirect = source_snapshot.get("indirect_positions", {}).get(record["id"])
                if category == "media" and indirect:
                    entry["indirect"] = indirect
                entries[key] = entry

    result = {
        "version": 1,
        "started": archive["started"] if archive else now,
        "records": sorted(entries.values(), key=lambda entry: entry["key"]),
    }
    if result == archive:
        return False

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump(result, file, ensure_ascii=False, separators=(",", ":"))
            file.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return True
