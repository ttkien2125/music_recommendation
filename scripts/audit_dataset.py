"""Audit the downloaded MMMR log/catalog. Run before dataset_statistics.py."""

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


def audit_rows(rows, catalog_keys, catalog_rows):
    ids, raw_keys, normalized_keys, sessions = set(), set(), set(), Counter()
    missing_ids = missing_indices = zero_indices = out_of_catalog = duplicates = total = 0
    index_min = index_max = first = last = last_user = None
    visited_users, event_keys = set(), set()
    grouped, catalog_events = True, 0
    # ponytail: duplicate audit uses one user block in RAM; returns None if users recur in later blocks.
    for row in rows:
        total += 1
        user = row["user_id"].strip()
        raw_key = (row["artist_name"], row["track_name"])
        key = tuple(value.strip().lower() for value in raw_key)
        raw_keys.add(raw_key)
        normalized_keys.add(key)
        track_id = row["track_id"].strip()
        if track_id:
            ids.add(track_id)
        else:
            missing_ids += 1
        index = row["track_index"].strip()
        if index:
            value = int(index)
            index_min = value if index_min is None else min(index_min, value)
            index_max = value if index_max is None else max(index_max, value)
            zero_indices += value == 0
            out_of_catalog += value >= catalog_rows
        else:
            missing_indices += 1
        if user != last_user:
            grouped &= user not in visited_users
            visited_users.add(user)
            event_keys.clear()
            last_user = user
        event_key = (row["timestamp"], key)
        duplicates += event_key in event_keys
        event_keys.add(event_key)
        sessions[(user, row["session_id"])] += 1
        moment = datetime.fromisoformat(row["timestamp"])
        first = moment if first is None else min(first, moment)
        last = moment if last is None else max(last, moment)
        catalog_events += key in catalog_keys
    return dict(rows=total, unique_raw_artist_track=len(raw_keys),
                unique_normalized_artist_track=len(normalized_keys), unique_nonempty_track_ids=len(ids),
                events_missing_track_id=missing_ids, events_missing_track_index=missing_indices,
                events_track_index_zero=zero_indices, track_index_min=index_min, track_index_max=index_max,
                events_index_ge_catalog_rows=out_of_catalog, users_grouped=grouped,
                duplicate_user_timestamp_normalized_track_keys=duplicates if grouped else None,
                unique_user_session_pairs=len(sessions),
                session_size_counts=dict(sorted(Counter(sessions.values()).items())),
                first_timestamp=first.isoformat() if first else None,
                last_timestamp=last.isoformat() if last else None,
                catalog_rows=catalog_rows, catalog_unique_artist_track=len(catalog_keys),
                catalog_keys_observed=len(catalog_keys & normalized_keys),
                catalog_matched_events=catalog_events)


def main():
    root = Path(__file__).resolve().parents[1]
    data = root / "dataset" / "MMMR-Data-LLM" / "MMMR-Data-LLM"
    source = data / "Completion Ratio" / "user_sessions_with_completion.csv"
    with (data / "Metadata" / "top_50k_full_augmented_v2.csv").open(
            encoding="utf-8-sig", newline="") as handle:
        catalog = list(csv.DictReader(handle))
    keys = {(row["artist_name"].strip().lower(), row["track_name"].strip().lower()) for row in catalog}
    with source.open(encoding="utf-8-sig", newline="") as handle:
        result = audit_rows(csv.DictReader(handle), keys, len(catalog))
    result["source"] = str(source)
    for path, algorithm, label in ((source, "sha256", "source_sha256"),
                                    (root / "dataset" / "MMMR-Data-LLM.zip", "md5", "archive_md5")):
        digest = hashlib.new(algorithm)
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
                digest.update(block)
        result[label] = digest.hexdigest()
    result["archive_bytes"] = (root / "dataset" / "MMMR-Data-LLM.zip").stat().st_size
    result["zenodo_expected_md5"] = "69f98a0ebf0a11eaeadd4a6c08592c5f"
    result["archive_md5_matches_zenodo"] = result["archive_md5"] == result["zenodo_expected_md5"]
    output = root / "md" / "statistics" / "source_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
