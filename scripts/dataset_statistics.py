"""Interaction statistics for MMMR CSV files; Python standard library only.

Run: python scripts/dataset_statistics.py PATH_TO_CSV
Charts use matplotlib if it is already installed. Input files are never modified.
"""

import argparse
import base64
import csv
import hashlib
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path


def collect(rows):
    # ponytail: O(distinct user-song pairs) RAM; use SQLite aggregation if it outgrows RAM.
    interactions, tracks, rejected = defaultdict(Counter), {}, Counter()
    for number, row in enumerate(rows, 1):
        values = [(row.get(column) or "").strip()
                  for column in ("user_id", "artist_name", "track_name")]
        missing = next((column for column, value in zip(
            ("user_id", "artist_name", "track_name"), values) if not value), None)
        if missing:
            rejected[f"missing_{missing}"] += 1
            continue
        user, artist, song = values
        key = (artist.lower(), song.lower())
        item = tracks.setdefault(key, len(tracks))
        interactions[user][item] += 1
        if number % 1_000_000 == 0:
            print(f"Read {number:,} rows", file=sys.stderr, flush=True)
    return dict(interactions), tracks, rejected


def describe(values):
    values = sorted(values)
    if not values:
        return {}

    def percentile(p):
        position = (len(values) - 1) * p
        lo, hi = math.floor(position), math.ceil(position)
        return values[lo] + (values[hi] - values[lo]) * (position - lo)

    return {"min": values[0], "max": values[-1], "mean": statistics.mean(values),
            "median": statistics.median(values),
            **{f"p{p}": percentile(p / 100) for p in (25, 75, 90, 95, 99)}}


def measure(interactions):
    user_events, user_songs, item_events, item_users = {}, {}, Counter(), Counter()
    for user, items in interactions.items():
        if items:
            user_events[user], user_songs[user] = sum(items.values()), len(items)
            item_events.update(items)
            item_users.update(items.keys())
    events, pairs = sum(user_events.values()), sum(user_songs.values())
    cells = len(user_events) * len(item_events)
    assert pairs <= events and pairs <= cells
    density = pairs / cells if cells else None
    return {"users": len(user_events), "items": len(item_events), "events": events,
            "pairs": pairs, "cells": cells, "density": density,
            "sparsity": 1 - density if density is not None else None,
            "user_events": user_events, "user_songs": user_songs,
            "item_events": item_events, "item_users": item_users}


def retained(interactions, min_user_songs=1, min_item_users=1):
    listeners = Counter(item for items in interactions.values() for item in items)
    return {user: Counter({item: count for item, count in items.items()
                           if listeners[item] >= min_item_users})
            for user, items in interactions.items() if len(items) >= min_user_songs}


def number(value):
    if value is None:
        return "Không xác định"
    return f"{value:,.2f}".rstrip("0").rstrip(".").replace(
        ",", "_").replace(".", ",").replace("_", ".")


def percent(part, total):
    return f"{number(100 * part / total)}%" if total else "Không xác định"


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |",
                      "| " + " | ".join(["---"] * len(headers)) + " |",
                      *("| " + " | ".join(map(str, row)) + " |" for row in rows)])


def chart(result, destination):
    try:
        import matplotlib
    except ImportError:
        return False
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for axis, key, title, label in zip(
        axes, ("user_songs", "item_users"),
        ("User activity", "Song audience"),
        ("Distinct songs per user", "Distinct listeners per song"),
    ):
        values = list(result[key].values())
        axis.hist(values, bins=np.geomspace(1, max(values) + 1, 35), color="#2563eb")
        axis.axvline(statistics.median(values), color="#dc2626", label="Median")
        axis.set(xscale="log", yscale="log", title=title, xlabel=label,
                 ylabel="Number of users" if key == "user_songs" else "Number of songs")
        axis.legend()
        axis.grid(alpha=0.2)
    figure.tight_layout()
    figure.savefig(destination, dpi=180)
    plt.close(figure)
    return True


def export_html(report):
    """Optional, self-contained reading copy; Markdown remains the primary report."""
    try:
        from markdown_it import MarkdownIt
    except ImportError:
        return False
    content = MarkdownIt("commonmark", {"html": False}).enable("table").render(
        report.read_text(encoding="utf-8"))
    image = report.parent / "statistics" / "distributions.png"
    if image.exists():
        encoded = base64.b64encode(image.read_bytes()).decode("ascii")
        content = content.replace('src="statistics/distributions.png"',
                                  f'src="data:image/png;base64,{encoded}"')
    report.with_suffix(".html").write_text("""<!DOCTYPE html>
<html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thống kê tương tác người dùng–bài hát</title><style>
body{font-family:system-ui,sans-serif;max-width:1120px;margin:32px auto;padding:0 20px;color:#172033;background:white;line-height:1.65}
h1,h2,h3{line-height:1.3}h2{margin-top:2em;border-bottom:1px solid #dbe3ef;padding-bottom:.4em}
table{display:block;overflow-x:auto;border-collapse:collapse;margin:20px 0;font-size:.92rem}
th,td{border:1px solid #dbe3ef;padding:8px 12px;white-space:nowrap}th{background:#eef3fb;text-align:left}
tr:nth-child(even){background:#f8fafc}a{color:#1d4ed8}code{overflow-wrap:anywhere;background:#f1f5f9;padding:2px 4px}
pre{overflow-x:auto;padding:16px;background:#f1f5f9}pre code{white-space:pre}img{max-width:100%;height:auto}
@media print{body{max-width:none;margin:0;font-size:10pt}table{font-size:8pt;display:table}th,td{padding:4px;white-space:normal}h2,h3{break-after:avoid}img{break-inside:avoid}}
</style></head><body>""" + content + "</body></html>", encoding="utf-8")
    return True


def write_outputs(source, interactions, tracks, rejected, output, report):
    result = measure(interactions)
    stats = {key: describe(result[key].values()) for key in
             ("user_events", "user_songs", "item_events", "item_users")}
    scenarios = []
    for user_limit, item_limit in ((1, 1), (100, 1), (500, 1), (1000, 1),
                                   (1, 2), (1, 5), (1, 10), (500, 5), (1000, 5), (1000, 10)):
        filtered = measure(retained(interactions, user_limit, item_limit))
        scenarios.append({"min_user_songs": user_limit, "min_item_users": item_limit,
                          **{key: filtered[key] for key in
                             ("users", "items", "events", "pairs", "density", "sparsity")}})
    output.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    with (output / "users.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(("user_id", "listening_events", "distinct_songs"))
        writer.writerows((user, result["user_events"][user], count)
                         for user, count in sorted(result["user_songs"].items(),
                                                   key=lambda pair: (-pair[1], pair[0])))
    with (output / "songs.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(("artist_name_normalized", "track_name_normalized",
                         "listening_events", "distinct_users"))
        writer.writerows((*key, result["item_events"][item], result["item_users"][item])
                         for key, item in tracks.items())
    with (output / "filter_scenarios.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(scenarios[0]))
        writer.writeheader()
        writer.writerows(scenarios)
    digest = hashlib.sha256()
    with source.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    created = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")
    audit_path = output / "source_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    if audit.get("source_sha256") != digest.hexdigest():
        audit = {}
    summary = {"source": str(source), "source_sha256": digest.hexdigest(),
               "created_at": created, "identity": "lower(strip(artist)), lower(strip(track))",
               "rejected_rows": dict(rejected), "statistics": stats, "filters": scenarios,
               "source_audit": audit,
               **{key: result[key] for key in
                  ("users", "items", "events", "pairs", "cells", "density", "sparsity")}}
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    has_chart = chart(result, output / "distributions.png")
    metrics = (("User: lượt nghe", "user_events"), ("User: bài khác nhau", "user_songs"),
               ("Bài: lượt nghe", "item_events"), ("Bài: người nghe khác nhau", "item_users"))
    distribution = table(["Đại lượng", "Min", "P25", "Trung vị", "Trung bình", "P75", "P95", "P99", "Max"],
                         [[label, *(number(stats[key][stat]) for stat in
                           ("min", "p25", "median", "mean", "p75", "p95", "p99", "max"))]
                          for label, key in metrics])
    filter_table = table(["User ≥ bài", "Bài ≥ user", "User còn", "Bài còn", "Lượt còn",
                          "% lượt giữ", "% user giữ", "% bài giữ", "Độ thưa"],
                         [[row["min_user_songs"], row["min_item_users"], number(row["users"]),
                           number(row["items"]), number(row["events"]),
                           percent(row["events"], result["events"]),
                           percent(row["users"], result["users"]),
                           percent(row["items"], result["items"]),
                           percent(row["sparsity"], 1) if row["sparsity"] is not None else "Không xác định"]
                          for row in scenarios])
    groups = []
    for low, high, label in ((1, 1, "1 user"), (2, 4, "2–4 user"), (5, 9, "5–9 user"),
                              (10, 49, "10–49 user"), (50, math.inf, "≥50 user")):
        items = [item for item, count in result["item_users"].items() if low <= count <= high]
        events = sum(result["item_events"][item] for item in items)
        groups.append([label, number(len(items)), percent(len(items), result["items"]),
                       number(events), percent(events, result["events"])])
    concentration = []
    for label, key in (("user", "user_events"), ("bài", "item_events")):
        values = sorted(result[key].values(), reverse=True)
        top = math.ceil(len(values) / 100)
        concentration.append(f"- Top {number(top)} {label} (làm tròn lên 1% số {label}) "
                             f"đóng góp **{percent(sum(values[:top]), result['events'])}** lượt nghe.")
    figure_link = Path(os.path.relpath(output / "distributions.png", report.parent)).as_posix() if has_chart else ""
    audit_text = ""
    if audit:
        audit_text = f"""### Kiểm chứng nguồn và định danh

- File ZIP có {number(audit['archive_bytes'])} byte, MD5 `{audit['archive_md5']}`;
  đối chiếu checksum Zenodo: **{'khớp' if audit['archive_md5_matches_zenodo'] else 'không khớp'}**.
- Có {number(audit['unique_raw_artist_track'])} cặp nghệ sĩ/tên bài trước chuẩn hóa,
  {number(audit['unique_normalized_artist_track'])} cặp sau chuẩn hóa và
  {number(audit['unique_nonempty_track_ids'])} `track_id` khác nhau.
  Đây là các định nghĩa item khác nhau; mọi thống kê và ngưỡng lọc trong báo cáo này
  nhất quán dùng **cặp nghệ sĩ/tên đã chuẩn hóa**. Không thay số item từ một định nghĩa
  khác vào mẫu số tính độ thưa. Con số 295.957 bài trong mô tả cũ không được tái hiện
  bởi các cách đếm trên file tải về này; chưa đủ bằng chứng để giải thích nguồn chênh lệch.
- Không có `track_id` trống: {number(audit['events_missing_track_id'])} dòng thiếu.
- Kiểm tra khóa `(user_id, timestamp, nghệ sĩ/tên đã chuẩn hóa)`:
  **{number(audit['duplicate_user_timestamp_normalized_track_keys'])} dòng trùng vượt lần đầu**.
  Phép kiểm tra hoàn chỉnh cho file này vì các dòng được nhóm liên tục theo user;
  kiểm tra này không chứng minh mọi loại sai sót dữ liệu đều đã được phát hiện.
- Timestamp trong file: **{audit['first_timestamp']} đến {audit['last_timestamp']}**.
- Có {number(audit['unique_user_session_pairs'])} cặp `(user_id, session_id)`;
  phân bố số dòng/phiên: `{audit['session_size_counts']}`.
  Trong bản tải về, mỗi phiên có đúng 10 dòng; không dùng bản này để suy ra phân bố
  độ dài phiên tự nhiên trước khi tác giả xử lý dữ liệu.
- `track_index` của log nằm trong khoảng {number(audit['track_index_min'])}–{number(audit['track_index_max'])},
  có {number(audit['events_missing_track_index'])} dòng trống
  ({percent(audit['events_missing_track_index'], audit['rows'])}) và
  {number(audit['events_track_index_zero'])} dòng mang index 0.
  Index 0 cũng xuất hiện ở một bài có tên thật trong catalog tải về; không tự động
  coi index 0 là padding hoặc coi index trong log là vị trí của một dòng catalog.
- Catalog metadata có {number(audit['catalog_rows'])} dòng nhưng chỉ
  {number(audit['catalog_unique_artist_track'])} khóa nghệ sĩ/tên khác nhau.
  Có {number(audit['catalog_keys_observed'])} khóa catalog xuất hiện trong log;
  ghép bằng tên chỉ giữ được {number(audit['catalog_matched_events'])} lượt nghe
  ({percent(audit['catalog_matched_events'], audit['rows'])}).
  Vì vậy, giới hạn nghiên cứu vào Top-50K sẽ làm thay đổi tập đánh giá và cần tính lại
  thống kê. Ma trận toàn log dưới đây không phải ma trận chỉ gồm các bài có metadata.

Chi tiết kiểm chứng: `statistics/source_audit.json`. Các cảnh báo định danh không
phải lý do để xóa hàng loạt lượt nghe hợp lệ.
"""
    recommendations = table(
        ["Ngưỡng số người nghe/bài", "% bài loại", "% lượt nghe mất", "Số bài giữ"],
        [[row["min_item_users"], percent(result["items"] - row["items"], result["items"]),
          percent(result["events"] - row["events"], result["events"]), number(row["items"])]
         for row in scenarios if row["min_user_songs"] == 1 and row["min_item_users"] > 1])
    content = f"""# Thống kê tương tác người dùng–bài hát

## 1. Nguồn và phạm vi

**Trạng thái: đã tính trực tiếp từ file dữ liệu**, không sao chép số thống kê trong paper.

- File: `{source}`.
- SHA-256: `{digest.hexdigest()}`.
- Thời điểm chạy (UTC+07:00): `{created}`.
- Đọc {number(result['events'] + sum(rejected.values()))} dòng dữ liệu; giữ
  {number(result['events'])} dòng có user, nghệ sĩ và tên bài; loại
  {number(sum(rejected.values()))} dòng thiếu một trong ba trường này.
- Chi tiết dòng thiếu (mỗi dòng tính một lý do đầu tiên): `{dict(rejected)}`.
- Khóa bài là cặp tên nghệ sĩ/tên bài sau bỏ khoảng trắng hai đầu và chuyển chữ thường,
  cùng quy ước ghép trong báo cáo dataset. Không dùng `track_index=0` làm mã bài.
  Quy ước theo tên có thể gộp các phiên bản cùng tên hoặc tách tên viết khác nhau;
  số bài ở đây là số khóa phân biệt theo quy ước đó, chưa phải kiểm chứng MusicBrainz ID.
- Giữ mọi dòng hợp lệ khi đếm lượt nghe; kiểm chứng khóa sự kiện được ghi bên dưới nếu có audit cùng SHA-256.
  Nghe cùng một bài nhiều lần là tương tác lặp, không tự động là lỗi dữ liệu.
- Phạm vi ma trận là user/bài xuất hiện trong các dòng hợp lệ của file này;
  không phải toàn bộ catalog và không gọi đây là dữ liệu chưa lọc nếu nguồn đã qua xử lý.

{audit_text}

## 2. Tổng quan

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng | {number(result['users'])} |
| Bài phân biệt theo khóa nghệ sĩ/tên | {number(result['items'])} |
| Lượt nghe hợp lệ | {number(result['events'])} |
| Cặp user–bài khác nhau | {number(result['pairs'])} |
| Ô trong ma trận U × I | {number(result['cells'])} |
| Mật độ | {percent(result['density'], 1)} |
| Độ thưa / Complement Ratio | {percent(result['sparsity'], 1)} |
| Lượt nghe vượt quá lần đầu trên mỗi cặp | {percent(result['events'] - result['pairs'], result['events'])} |

Một user nghe một bài 100 lần tạo 100 lượt, nhưng chỉ một cặp user–bài có tương tác.
Mật độ = số cặp khác nhau / (U × I); độ thưa = 1 − mật độ.
Trong phạm vi trên, **{percent(result['sparsity'], 1)} ô chưa có tương tác quan sát được**.
Ô trống không chứng minh user không thích bài. Completion Ratio (tỷ lệ thời lượng nghe)
là đại lượng khác, không dùng để tính độ thưa.

Tỷ lệ lượt vượt lần đầu chỉ mô tả mức lặp trong file; không phải phép đo bản ghi trùng
hoặc tỷ lệ nghe lại được dự đoán trên test. Nhiều lượt nghe cũng không đồng nghĩa
với ma trận dày nếu chúng lặp trên các cặp user–bài đã biết.

## 3. Phân bố hoạt động và người nghe

{distribution}

**Cách đọc:** Min/Max là hai đầu phân bố; trung vị là mức ở giữa; P25/P75/P95/P99
là các phân vị 25/75/95/99%, dùng nội suy tuyến tính trên dãy đã sắp xếp.
Với dữ liệu nguyên, phân vị có thể là số thập phân; các điểm bằng nhau làm tỷ lệ
phần tử ≤ phân vị khác đúng mức phần trăm danh nghĩa. Trung bình là tổng chia số
user/bài, dễ bị các giá trị lớn kéo lên.

- Một user có trung vị **{number(stats['user_songs']['median'])} bài khác nhau**;
  trung bình là **{number(stats['user_songs']['mean'])}**; ít nhất
  **{number(stats['user_songs']['min'])}**, nhiều nhất **{number(stats['user_songs']['max'])}**.
- Số lượt nghe/user có trung vị **{number(stats['user_events']['median'])}**,
  trung bình **{number(stats['user_events']['mean'])}**. Đây là số lần nghe, không phải số bài.
- Một bài có trung vị **{number(stats['item_users']['median'])} user khác nhau**;
  trung bình **{number(stats['item_users']['mean'])}**; ít nhất
  **{number(stats['item_users']['min'])}**, nhiều nhất **{number(stats['item_users']['max'])}**.

**Diễn giải kết quả:** Trung bình số bài/user lớn hơn trung vị khoảng
{number(stats['user_songs']['mean'] / stats['user_songs']['median'])} lần; nhóm user nghe
nhiều kéo trung bình lên, nên không xem trung bình là mức hoạt động của mọi người.
Trung vị số bài/user có phần thập phân là do nội suy/lấy giữa hai giá trị trung tâm,
không có nghĩa một user nghe một phần của một bài trong cách đếm này.
Ở phía bài hát, trung bình số người nghe lớn hơn trung vị khoảng
{number(stats['item_users']['mean'] / stats['item_users']['median'])} lần, cho thấy bài có
nhiều người nghe kéo trung bình lên. Hai phía user/item cần được đọc riêng:
user có thể nghe nhiều bài, trong khi từng bài vẫn được rất ít user nghe chung.

Mức tập trung lượt nghe:

{chr(10).join(concentration)}

So sánh trung bình với trung vị và tỷ trọng top 1% để xem phần lớn hoạt động có
tập trung vào một nhóm nhỏ không. Một con số độ thưa không thể mô tả sự tập trung này.

{f'![Phân bố số bài/user và số user/bài]({figure_link})' if has_chart else 'Biểu đồ chưa được tạo vì môi trường không có matplotlib.'}

Biểu đồ dùng thang log trên cả hai trục để thể hiện cả nhóm nhỏ lẫn đuôi phân bố.
Đường đỏ là trung vị. Chiều cao cột là số user/bài trong khoảng giá trị, không phải
số lượt nghe; các khoảng trên trục X có độ rộng tăng theo cấp số nhân.

## 4. Các bài có ít người nghe

{table(['Số người nghe/bài', 'Số bài', '% bài', 'Lượt nghe', '% lượt'], groups)}

Bảng này cho biết nhóm bài ít người nghe chiếm bao nhiêu catalog quan sát và bao
nhiêu lượt nghe. Nếu một ngưỡng loại nhiều bài nhưng ít lượt, nó làm tập dễ học hơn
về độ hỗ trợ, đồng thời thu hẹp đáng kể phạm vi bài được phục vụ. Ít user không
đồng nghĩa với noise: có thể là bài ít phổ biến hoặc chỉ xuất hiện gần cuối thời gian ghi log.

## 5. Mô phỏng tác động của ngưỡng lọc

{filter_table}

Ngưỡng user là **số bài khác nhau**, ngưỡng bài là **số user khác nhau**, tính trên
toàn bộ file để phân tích mô tả. Mỗi kịch bản lọc một lần dựa trên độ hỗ trợ ban đầu;
không phải k-core lặp đến hội tụ. Sau lọc, chỉ đếm user/bài vẫn có tương tác.
Khi lọc đồng thời, độ hỗ trợ cuối cùng có thể thấp hơn ngưỡng do đầu còn lại bị loại.

Các kịch bản không sửa hoặc xuất một dataset đã lọc; chúng chỉ đo tác động.
Độ thưa giảm không chứng minh mô hình tốt hơn: tập user/bài và số ô đã thay đổi.
Nếu dùng ngưỡng cho huấn luyện, phải tính lại bằng **train**, không dùng hỗ trợ từ
validation/test; báo cáo riêng user/bài ngoài phạm vi để tránh che mất cold-start.

**Kết luận sử dụng:** Chưa tự động loại user/bài ít tương tác. Trước hết chọn mức
giữ lượt nghe và độ phủ user/bài có thể chấp nhận, rồi kiểm tra baseline trên cùng
protocol. Có thể báo cáo song song toàn tập và tập đủ hỗ trợ. Các thống kê trên
không đủ để kết luận user ít tương tác hay bài hiếm là lỗi.

### Đề xuất dựa trên kết quả thực tế

- User ít bài nhất vẫn có **{number(stats['user_songs']['min'])} bài khác nhau** và
  user ít lượt nhất có **{number(stats['user_events']['min'])} lượt**. Không có cơ sở
  cần lọc thêm user chỉ vì ngưỡng nhỏ như 5, 10 hay 20 bài.
- Mức độ đánh đổi khi chỉ lọc bài:

{recommendations}

**Cách bắt đầu:** Giữ toàn bộ log cho EDA và đánh giá độ phủ. Nếu cần một tập đủ
hỗ trợ để thử baseline, ngưỡng bài có ≥2 user là một phương án nhẹ hơn ≥5 hoặc ≥10;
vẫn phải chấp nhận lượng bài/lượt mất ở bảng trên và tính ngưỡng lại trên train.
Đây là đề xuất phạm vi thử nghiệm, chưa phải kết luận mô hình sẽ tốt hơn.
Giữ nhóm bài hiếm để báo cáo riêng; chưa tạo dataset lọc hoặc thay đổi file gốc.

## 6. Cần làm gì từ kết quả thống kê?

**Quyết định đề xuất:** Giữ log gốc và toàn bộ user hiện tại; chốt một benchmark theo
thời gian cho gợi ý phiên tiếp theo; chạy baseline đơn giản; sau đó mới kiểm tra
lọc bài hiếm, sở thích gần đây và nội dung. Các việc dưới đây là kế hoạch thực nghiệm,
chưa phải kết quả mô hình và chưa được thực hiện trong đợt thống kê này.

### 6.1. Chuyển từng kết quả thành quyết định

| Kết quả quan sát | Ý nghĩa | Việc cần làm | Điều chưa được kết luận |
| --- | --- | --- | --- |
| User ít bài nhất có {number(stats['user_songs']['min'])} bài khác nhau; toàn bộ file có {number(result['users'])} user | Không có user chỉ nghe vài bài trong bản này; nhiều lượt không đồng nghĩa nhiều người dùng độc lập | Giữ user ở bước đầu; tính lại độ hỗ trợ trên train; báo cáo metric trung bình theo user | Chưa chứng minh mọi user đều có đủ lịch sử trước mốc train hoặc mô hình tổng quát cho user mới |
| Trung bình số bài/user {number(stats['user_songs']['mean'])} cao hơn trung vị {number(stats['user_songs']['median'])} | Một nhóm user hoạt động nhiều kéo trung bình lên | Khi phân tích kết quả, chia nhóm theo độ hỗ trợ train và dùng trung vị/phân vị; tránh để user nhiều lượt chi phối điểm chung | Chưa có bằng chứng để xóa user hoạt động nhiều như bot/noise |
| Độ thưa {percent(result['sparsity'], 1)}; chỉ {number(result['pairs'])} cặp có tương tác | Phần lớn user chưa được quan sát nghe phần lớn bài | Lưu tương tác bằng ma trận thưa; thử baseline cho implicit feedback; phân biệt chưa nghe với không thích | Độ thưa không xác định mô hình tốt nhất và không phải nhãn cảm xúc |
| Một bài có trung vị {number(stats['item_users']['median'])} người nghe | Nhiều bài có ít tín hiệu chia sẻ giữa user | Giữ nhóm bài hiếm để đo độ phủ; thử lọc nhẹ trên train nếu cần tập đủ hỗ trợ | Bài ít người nghe chưa chắc sai dữ liệu hoặc không đáng gợi ý |
| {percent(result['events'] - result['pairs'], result['events'])} lượt vượt lần đầu trên mỗi cặp | Có nhiều tương tác lặp trong toàn bộ file | Cho phép gợi ý bài đã nghe trong benchmark chính; thêm baseline bài user thường nghe; tách kết quả nghe lại/khám phá | Tỷ lệ này chưa phải tỷ lệ nghe lại trong test, chưa chứng minh sở thích gần đây đã thay đổi |
| Các phạm vi toàn log và catalog khác nhau; index cần kiểm tra | Giới hạn vào các bài có nội dung có thể làm mất nhiều lượt và đổi bài toán | Dùng khóa nghệ sĩ/tên đã chuẩn hóa để ghép; ghi lại độ phủ; giữ cùng phạm vi khi so sánh thêm nội dung | Chưa thể gọi mọi bài thiếu embedding là noise hoặc so trực tiếp điểm giữa hai catalog khác nhau |

### 6.2. Việc đầu tiên: viết quy định đánh giá trước khi huấn luyện

Tạo một bản quy định benchmark, dự kiến ở `md/BENCHMARK_PROTOCOL.md`, với các nội dung:

1. **Mục tiêu:** Từ lịch sử trước một phiên, xếp hạng 10 bài cho phiên nghe tiếp theo.
   Nhãn mục tiêu là tập bài khác nhau trong phiên mục tiêu. Phiên có 10 lượt vẫn có
   thể có dưới 10 bài khác nhau nếu có nghe lặp; không ép số bài mục tiêu thành 10.
2. **Định nghĩa item:** Dùng nhất quán khóa nghệ sĩ/tên đã chuẩn hóa như EDA.
   Không thay `track_id` hoặc `track_index` vào giữa các thí nghiệm mà không xây dựng
   lại mapping và thống kê. Các phiên bản cùng tên có thể bị gộp theo quy ước này;
   ghi rõ giới hạn đó thay vì coi đây là định danh bản thu đã được xác minh.
3. **Chia thời gian:** Chọn hai mốc T1/T2 sau khi xem mức hoạt động theo thời gian.
   Train ở trước T1, validation giữa T1/T2, test sau T2. Giữ nguyên phiên khi chia;
   quy định và ghi số phiên bị loại nếu một phiên cắt qua mốc. Chưa chọn ngày cụ thể
   vì phân bố hoạt động theo thời gian chưa được phân tích trong đợt thống kê này.
4. **Không nhìn tương lai:** Tính popularity, tần suất user, ngưỡng lọc và tham số
   học chỉ từ train; chọn tham số trên validation. Nếu cập nhật lịch sử ở từng lần
   dự đoán, chỉ dùng lượt đã xảy ra trước phiên mục tiêu, theo cùng quy định cho mọi mô hình.
5. **Tập ứng viên:** Benchmark đầu tiên dùng các bài có tương tác trong train,
   với cùng tập ứng viên giữa các baseline. Đếm riêng bài mục tiêu ngoài tập này
   và tỷ lệ mục tiêu được hỗ trợ; không âm thầm bỏ chúng khỏi báo cáo. Đây là phạm vi
   item đã có tương tác, chưa phải benchmark cold-start.
6. **Metric:** Recall@10 đo tìm lại được bao nhiêu bài mục tiêu; NDCG@10 đánh giá
   việc đưa các bài mục tiêu lên đầu danh sách. Tính điểm theo phiên, lấy trung bình
   trong từng user rồi trung bình giữa các user đủ điều kiện để tránh user nhiều
   phiên chi phối. Ghi cả số user/phiên đánh giá và tỷ lệ mục tiêu được hỗ trợ.
7. **Nghe lại và khám phá:** Cho phép ứng viên user từng nghe trong benchmark chính.
   Tách bài mục tiêu thành đã nghe và chưa nghe dựa trên lịch sử trước phiên mục tiêu.
   Báo cáo metric/tỷ lệ mục tiêu cho từng nhóm; nhóm không có mục tiêu tương ứng
   cần được ghi nhận, không chia Recall cho 0.

**Đầu ra cần có:** Một quy định benchmark cố định và bảng thống kê train/validation/test
gồm user, bài, lượt, cặp khác nhau, độ thưa và độ phủ. Chỉ sau bước này mới có cơ sở
so sánh mô hình. Tách dữ liệu theo thời gian giúp hạn chế rò rỉ thông tin tương lai;
xem [nghiên cứu về data leakage](https://arxiv.org/abs/2010.11060).

### 6.3. Xử lý lọc dữ liệu như một thí nghiệm

**Giữ log gốc làm nguồn đối chiếu.** Chưa có dòng thiếu user/nghệ sĩ/tên bài hoặc
trùng khóa sự kiện được xác nhận trong file hiện tại, nên không có cơ sở cần xóa
thêm những dòng đó. Những kiểm tra này chưa loại trừ mọi sai sót ở nguồn dữ liệu.

Sau khi chia thời gian, tạo hai phạm vi thử nghiệm:

- **A — Toàn bộ tương tác train hợp lệ:** Giữ cả bài có một user nghe để xem baseline
  hoạt động và phục vụ được phạm vi nào. Vẫn cần đếm mục tiêu test ngoài catalog train.
- **B — Train chỉ giữ bài có ít nhất hai user khác nhau:** Một phép thử độ hỗ trợ
  nhẹ hơn ngưỡng năm hoặc mười user. Ngưỡng này tính trên train; không dùng số người
  nghe toàn file để quyết định một bài được vào train.

Với toàn file hiện tại, ngưỡng hai user loại 39,68% bài và 12,58% lượt; ngưỡng năm
user loại 77,50% bài và 32,92% lượt. Những tỷ lệ này chỉ minh họa mức đánh đổi đã đo,
**không phải tỷ lệ giữ lại đã biết trên train**. B cần được thống kê lại sau khi chia.

Để đánh giá tác động của lọc, so sánh A/B trên cùng nhóm truy vấn và tập ứng viên
chung khi đo chất lượng xếp hạng; đồng thời báo cáo riêng số mục tiêu, user và bài
mỗi phạm vi phục vụ được. Nếu B được điểm cao hơn trên một tập ứng viên nhỏ hơn,
chưa thể nói lọc làm mô hình tốt hơn trên toàn bộ bài toán.

**Quyết định lọc chỉ được đưa ra sau khi có cả metric và độ phủ.** Chưa chọn ngưỡng
năm/mười user chỉ để làm độ thưa thấp hơn. User ít tương tác trước mốc train hoặc
không còn tương tác sau lọc phải được báo cáo riêng, dù mọi user trên toàn file có
nhiều lượt nghe.

### 6.4. Dựng ba baseline theo thứ tự

| Thứ tự | Baseline | Dữ liệu sử dụng | Câu hỏi cần trả lời |
| --- | --- | --- | --- |
| 1 | MostPopular | Số lượt nghe từng bài trong train | Chỉ gợi ý bài phổ biến đã đạt mức nào? |
| 2 | Bài user thường nghe | Tần suất nghe từng bài của user trong lịch sử được phép dùng; fallback MostPopular nếu thiếu ứng viên | Hành vi nghe lại giải thích được bao nhiêu kết quả? |
| 3 | Implicit ALS | Ma trận user–bài từ tương tác train | Học quan hệ cộng tác có bổ sung giá trị ngoài hai cách đơn giản không? |

Dùng cùng benchmark, tập ứng viên và chính sách nghe lại cho cả ba. Lượt nghe là
phản hồi ẩn; tần suất có thể cung cấp độ tin cậy cho tín hiệu quan tâm, không tự
động trở thành điểm yêu thích 1–5 sao. ALS là baseline đáng thử, không phải mô hình
đã được chứng minh tốt nhất bởi EDA. Xem [bài báo về implicit feedback](https://yifanhu.net/PUB/cf.pdf).

**Bảng kết quả tối thiểu:** Tên baseline, Recall@10, NDCG@10, số user/phiên đánh giá,
độ phủ mục tiêu và điểm nghe lại/khám phá. Nếu ALS không thắng, giữ kết quả đó và
kiểm tra protocol, mapping, độ hỗ trợ; chưa tự động chuyển sang mô hình lớn hơn.
Việc mô hình hóa nghe lại cũng có cơ sở trong [nghiên cứu PISA](https://arxiv.org/abs/2408.16578).

### 6.5. Chỉ chọn một hướng cải thiện sau baseline

- Nếu baseline tần suất user tốt ở nghe lại nhưng yếu ở khám phá: ưu tiên thử **một
  nguồn nội dung có sẵn** và đánh giá riêng các bài user chưa nghe. Mô hình tìm bài
  tương tự trong cùng catalog chưa tự động chứng minh khả năng xử lý item cold-start.
- Nếu muốn kiểm tra sở thích gần đây: so hồ sơ/tần suất từ toàn lịch sử với lịch sử
  gần đây trên cùng benchmark. Chọn cửa sổ bằng validation. EDA tổng hợp hiện tại
  chưa cung cấp bằng chứng người dùng đổi sở thích theo thời gian.
- Khi thêm lyrics/audio: báo cáo lại số bài và lượt còn được hỗ trợ; so baseline
  tương tác và biến thể có nội dung trên cùng tập bài. Chưa ghép lyrics + audio +
  metadata + sentiment cùng lúc vì sẽ khó xác định thành phần nào tạo thay đổi.

### 6.6. Việc bạn nên bắt đầu ngay

1. **Chốt bản quy định benchmark** ở mục 6.2, đặc biệt mục tiêu, thời gian và tập ứng viên.
2. **Chia dữ liệu và thống kê lại từng phần**, kiểm tra độ hỗ trợ user/item chỉ trên train.
3. **Chạy MostPopular và bài user thường nghe**, lập bảng metric kèm độ phủ.
4. **Chạy Implicit ALS** trên cùng điều kiện, rồi mới quyết định thử lọc hoặc một hướng cải thiện.

Mốc hoàn thành tiếp theo là **một benchmark cố định và bảng kết quả baseline**, chưa
phải một mô hình đa phương thức hoàn chỉnh. Không cần thu thập thêm dữ liệu hoặc
huấn luyện sentiment để bắt đầu các bước này.

## 7. Chạy lại và dữ liệu chi tiết

```powershell
python scripts/audit_dataset.py
python scripts/dataset_statistics.py "{source}"
python scripts/test_dataset_statistics.py
```

Trong `{output}` có `users.csv`, `songs.csv`, `filter_scenarios.csv`, `summary.json`
và biểu đồ nếu matplotlib có sẵn. Bộ kiểm tra dùng dữ liệu giả để kiểm chứng đếm
lặp, khóa bài, độ thưa, lọc và phân vị; các số liệu trong báo cáo này đến từ file nguồn.
"""
    report.write_text(content, encoding="utf-8")
    export_html(report)
    return summary


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="CSV with user_id, artist_name, track_name")
    parser.add_argument("--output", type=Path, default=root / "md" / "statistics")
    parser.add_argument("--report", type=Path, default=root / "md" / "archive" / "INTERACTION_STATISTICS.md")
    args = parser.parse_args()
    source, output, report = args.source.resolve(), args.output.resolve(), args.report.resolve()
    if not source.is_file():
        parser.error(f"Source file does not exist: {source}")
    targets = [report, report.with_suffix(".html"), *(output / name for name in
               ("users.csv", "songs.csv", "filter_scenarios.csv", "summary.json", "distributions.png"))]
    if source in targets:
        parser.error("Output would overwrite the source file; choose another output directory.")
    before = source.stat()
    with source.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        missing = {"user_id", "artist_name", "track_name"} - set(rows.fieldnames or [])
        if missing:
            parser.error(f"Missing required columns: {', '.join(sorted(missing))}")
        interactions, tracks, rejected = collect(rows)
    if not interactions:
        parser.error("No valid interactions; report was not changed.")
    after = source.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        parser.error("Source changed during analysis; report was not changed. Run again.")
    summary = write_outputs(source, interactions, tracks, rejected, output, report)
    print(json.dumps({key: summary[key] for key in
                      ("users", "items", "events", "pairs", "density", "sparsity")}, indent=2))
    print(f"Report: {report}")


if __name__ == "__main__":
    main()
