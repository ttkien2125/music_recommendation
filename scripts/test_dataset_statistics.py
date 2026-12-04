"""Run with: python scripts/test_dataset_statistics.py"""

import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from dataset_statistics import collect, describe, measure, retained, write_outputs
from audit_dataset import audit_rows


rows = [
    {"user_id": user, "artist_name": artist, "track_name": song, "track_index": "0"}
    for user, artist, song in [
        ("u1", "A", "x"), ("u1", " a ", " X "),
        ("u1", "A", "y"), ("u1", "B", "x"),
        ("u2", "A", "x"), ("u2", "A", "y"), ("u3", "C", "z"),
        ("", "A", "x"), ("u1", "", "x"), ("u1", "A", ""),
    ]
]
interactions, tracks, rejected = collect(rows)
result = measure(interactions)
assert result["events"] == 7
assert result["pairs"] == 6
assert result["users"] == 3 and result["items"] == 4
assert result["sparsity"] == 0.5
assert sum(rejected.values()) == 3
assert len(tracks) == 4  # Same title / padding index must not merge different songs.
assert describe([len(items) for items in interactions.values()])["median"] == 2
filtered = measure(retained(interactions, min_user_songs=2, min_item_users=2))
assert filtered["events"] == 5 and filtered["pairs"] == 4
assert filtered["users"] == 2 and filtered["items"] == 2
assert filtered["sparsity"] == 0
assert describe([1, 2, 3, 4])["p25"] == 1.75
assert describe([9])["p95"] == 9
assert measure({})["sparsity"] is None
assert measure(retained(interactions, 99, 99))["events"] == 0

event = {"user_id": "u1", "artist_name": "A", "track_name": "x", "track_id": "id1",
         "track_index": "0", "timestamp": "2005-01-01T00:00:00", "session_id": "s1"}
other = {**event, "user_id": "u2", "track_name": "y", "track_id": "id2", "track_index": ""}
audit = audit_rows([event, event, other], {("a", "x")}, 1)
assert audit["duplicate_user_timestamp_normalized_track_keys"] == 1
assert audit["events_missing_track_index"] == 1 and audit["events_track_index_zero"] == 2
assert audit["catalog_matched_events"] == 2 and audit["unique_nonempty_track_ids"] == 2
assert audit_rows([event, other, event], set(), 0)["duplicate_user_timestamp_normalized_track_keys"] is None

with TemporaryDirectory(prefix="music-statistics-check-") as directory:
    root = Path(directory)
    source, report = root / "source.csv", root / "report.md"
    with source.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    original = source.read_bytes()
    output = root / "artifacts"
    summary = write_outputs(source, interactions, tracks, rejected, output, report)
    assert source.read_bytes() == original
    assert summary["source_sha256"] == hashlib.sha256(original).hexdigest()
    assert "Trung vị" in report.read_text(encoding="utf-8")
    assert json.loads((output / "summary.json").read_text(encoding="utf-8"))["pairs"] == 6
    with (output / "users.csv").open(encoding="utf-8-sig", newline="") as handle:
        assert len(list(csv.DictReader(handle))) == 3
    with (output / "songs.csv").open(encoding="utf-8-sig", newline="") as handle:
        assert len(list(csv.DictReader(handle))) == 4
print("All checks passed: counts, identity, missing values, filters, quantiles, report, CSV, hash.")
