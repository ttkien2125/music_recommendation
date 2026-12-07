# Hợp đồng API — app demo gợi ý bài hát

Server giả (`scripts/app/mock_server.py`) và API thật (`scripts/app/api_server.py`) dùng **cùng** hợp đồng này.
Khi chuyển sang API thật, app không phải sửa code: tắt server giả, bật API thật ở cùng cổng.

API thật chạy trên máy có repo, bộ dữ liệu và `.venv` (máy demo):

```
.venv\Scripts\python -m scripts.app.recommender     # học mô hình một lần (~30 giây) → cache/app_model.pkl
.venv\Scripts\python -m scripts.app.api_server      # http://localhost:8000/api/health → "backend": "model"
```

## Quy ước chung

| | |
|---|---|
| Địa chỉ | `http://localhost:8000/api` (đổi cổng: `--port`) |
| Định dạng | JSON, UTF-8. `POST` gửi header `Content-Type: application/json` |
| CORS | Cho phép mọi nguồn (`*`), nên app chạy ở cổng khác vẫn gọi được |
| Thời gian phản hồi | Dưới 1 giây mỗi yêu cầu |
| `song_id`, `artist_id` | Số nguyên, cố định giữa server giả và API thật |
| Thời gian (`played_at`) | Giờ UTC, dạng ISO `2009-03-02T18:53:50`, không có hậu tố múi giờ |

**Lỗi:** mã HTTP 400 (đầu vào sai) hoặc 404 (không tìm thấy), body luôn có dạng:

```json
{ "error": { "code": "USER_NOT_FOUND", "message": "Không có user 'abc'" } }
```

Các `code`: `INVALID_INPUT`, `INVALID_JSON`, `USER_NOT_FOUND`, `NOT_FOUND`. Hiển thị `message` cho người dùng là được.

---

## `GET /api/health`
Kiểm tra server đang chạy.

```json
{ "status": "ok", "backend": "mock" }
```
`backend` là `"mock"` hoặc `"model"`. App có thể hiện một nhãn nhỏ "dữ liệu giả" khi đang dùng mock.

## `GET /api/users`
Danh sách user mẫu để chọn (khoảng 8 user, từ nghe ít tới nghe nhiều).

```json
{ "users": [
  { "user_id": "user_000325", "listening_events": 3500, "distinct_songs": 1803,
    "first_played_at": "2006-07-24T21:07:07", "last_played_at": "2009-03-02T18:53:50",
    "top_artists": ["Kent", "Pantera", "Vreid", "Death", "Katatonia"] }
] }
```

## `GET /api/users/{user_id}/history?limit=50`
Các lượt nghe gần nhất, **mới nhất đứng đầu**. `limit` từ 1 đến 200, mặc định 50.

```json
{ "user_id": "user_000325", "events": [
  { "song_id": 26520, "track": "Unto Others", "artist": "At The Gates",
    "played_at": "2009-03-02T18:53:50", "session_id": 1309 }
] }
```
Các lượt có cùng `session_id` thuộc cùng một phiên nghe. Có thể dùng để nhóm lịch sử theo phiên.

## `GET /api/artists?q=radio&limit=20`
Tìm nghệ sĩ cho form user mới. `q` rỗng thì trả các nghệ sĩ có nhiều người nghe nhất (khoảng 300 nghệ sĩ).
Kết quả bắt đầu bằng `q` được xếp trước.

```json
{ "artists": [
  { "artist_id": 29553, "artist": "Radiohead", "listeners": 545,
    "top_tracks": [ { "song_id": 257753, "track": "Karma Police", "artist": "Radiohead", "listeners": 214 } ] }
] }
```

## `GET /api/songs?q=karma&limit=20`
Tìm bài theo tên bài hoặc tên nghệ sĩ. Dùng khi người dùng muốn "nghe" một bài cụ thể, hoặc chọn bài trong form.

```json
{ "songs": [ { "song_id": 257753, "track": "Karma Police", "artist": "Radiohead", "listeners": 214 } ] }
```
Server giả chỉ tìm trong khoảng 4.300 bài (bài nổi bật của các nghệ sĩ trong form và các bài trong lịch sử user mẫu).
API thật tìm trong toàn bộ kho.

## `POST /api/recommend`
Endpoint chính. Gửi **đúng một** trong hai: `user_id` (user mẫu) hoặc `seeds` (user mới từ form).

**Body**

| Trường | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `user_id` | string | một trong hai | User mẫu, lấy từ `/api/users` |
| `seeds` | object | một trong hai | `{ "artist_ids": [int], "song_ids": [int] }`, ít nhất 1 phần tử. Khuyến nghị 3 trở lên |
| `session` | int[] | không | Các `song_id` đã nghe **trong phiên hiện tại**, theo thứ tự nghe, **bao nhiêu bài cũng được** (từ 08/12). Mô hình dùng 9 bài gần nhất làm phiên; bài cũ hơn vẫn tính vào độ thích nghệ sĩ và thể loại. Mặc định `[]` |
| `disliked` | int[] | không | Các `song_id` người dùng đã bấm 👎 trong phiên. Không gợi ý lại các bài này. Mặc định `[]` |
| `mode` | string | không | `"accurate"` (mặc định), `"explore"` (ưu tiên nghệ sĩ mới) hoặc `"interleave"` (trộn hai danh sách, dùng cho thử nghiệm online, xem cuối tài liệu) |
| `k` | int | không | Số bài trả về, 1–50, mặc định 10 |

**`session` là cách gợi ý thay đổi theo phiên:** mỗi lần người dùng "nghe" thêm một bài, app thêm `song_id`
vào cuối `session` rồi gọi lại endpoint này. `session` rỗng nghĩa là đầu phiên.

**👍 / 👎 trong phiên (từ 08/12):** bấm 👍 một bài chưa nghe thì app thêm bài đó vào `session` như đã nghe; bấm 👎
thì thêm vào `disliked`. Cả hai vẫn gọi `/api/feedback` để ghi log như trước.

Ở API thật: phiên rỗng thì gợi ý theo toàn bộ lịch sử (lượt cũ có trọng số giảm dần) và phiên gần nhất (10 bài);
phiên có từ 1 bài thì các bài trong phiên được ưu tiên (cùng nghệ sĩ, hay nghe cùng phiên, hay nghe ngay sau).
Chế độ `explore`: tối đa 2 bài của nghệ sĩ quen, mỗi nghệ sĩ mới tối đa 1 bài.

```json
{ "user_id": "user_000325", "session": [257753], "mode": "accurate", "k": 10 }
```

```json
{ "seeds": { "artist_ids": [29553, 7765], "song_ids": [] }, "session": [], "mode": "explore" }
```

**Phản hồi**

```json
{
  "request_id": "a1b2c3d4e5f6",
  "source": "user",
  "user_id": "user_000325",
  "mode": "accurate",
  "session": [ { "song_id": 257753, "track": "Karma Police", "artist": "Radiohead" } ],
  "mock": true,
  "items": [
    { "rank": 1, "song_id": 257808, "track": "Nude", "artist": "Radiohead", "score": 0.95,
      "known_artist": true,
      "reasons": [ { "type": "artist", "text": "Cùng nghệ sĩ với bài bạn vừa nghe trong phiên: Radiohead" } ] }
  ]
}
```

| Trường | Ý nghĩa |
|---|---|
| `source` | `"user"` hoặc `"cold_start"` |
| `items[].known_artist` | `true` nếu nghệ sĩ đã có trong lịch sử hoặc lựa chọn của người dùng. Dùng để tô màu hoặc gắn nhãn "Nghệ sĩ mới" |
| `items[].reasons` | 1–3 lý do, cái quan trọng nhất đứng đầu. Hiện `text`; `type` ∈ `artist`, `session`, `next`, `similar_users`, `similar_artist`, `genre`, `time`, `popular`, dùng để chọn icon |
| `items[].score` | Chỉ để tham khảo, **không** cần hiển thị |
| `request_id` | Gửi kèm khi gọi `/api/feedback` |
| `items[].list` | Chỉ có khi `mode = "interleave"`: `"accurate"` hoặc `"explore"`, danh sách đã đóng góp bài này. **Không hiển thị** cho người thử; chỉ gửi lại trong `/api/feedback` |
| `mock` | Chỉ có ở server giả |

Gợi ý không bao giờ chứa bài đã có trong `session` hoặc `seeds.song_ids`. Với user mẫu, API thật còn loại mọi bài
user đã từng nghe; server giả chưa loại đủ.

## `POST /api/feedback`
Ghi một lần bấm 👍 / 👎 của người dùng trên một bài gợi ý.

```json
{ "request_id": "772ae373679a", "song_id": 257808, "action": "like", "list": "accurate", "tester": "nguoi-thu-03" }
```

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `request_id` | có | Lấy từ phản hồi `/api/recommend` chứa bài đó |
| `song_id` | có | Bài được bấm |
| `action` | có | `"like"` hoặc `"dislike"` |
| `list` | khi trộn | Giá trị `items[].list` của bài (chỉ có ở `mode = "interleave"`) |
| `tester` | không | Mã người thử, ví dụ nhập một lần ở đầu buổi thử. Dùng để đếm theo từng người |

Phản hồi: `{ "ok": true }`. Server ghi mỗi lần bấm thành một dòng JSON vào file log để nhóm phân tích sau
(API thật: `md/results/online_feedback.jsonl`).

## `POST /api/listen` (từ 08/12)
Ghi sự kiện nghe, để nhóm biết bài nào được nghe bao lâu (lượt nghe tích cực: ≥15 giây hoặc 👍) và để hệ thống học
dần giữa các người thử.

```json
{ "song_id": 257808, "event": "end", "seconds": 24.5, "tester": "nguoi-thu-03", "request_id": "772ae373679a" }
```

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `song_id` | có | Bài đang phát |
| `event` | có | `"play"` (bấm ▶), `"progress"` (tùy chọn, mỗi 5 giây), `"end"` (dừng, hết đoạn hoặc chuyển bài) |
| `seconds` | với `end` | Số giây đã nghe |
| `tester` | nên có | Mã người thử |
| `request_id` | không | Nếu bài được bấm từ một danh sách gợi ý |

Phản hồi: `{ "ok": true }`. API thật ghi vào `md/results/online_listen.jsonl`.

## Thử nghiệm online: trộn danh sách (interleaving)

Mục đích (slide L8, tr.15): so sánh chế độ Chính xác và Khám phá trên **cùng một người, cùng một lúc**.

1. App gọi `/api/recommend` với `mode = "interleave"`. **Server tự trộn** hai danh sách theo cách team-draft:
   mỗi lượt tung đồng xu xem danh sách nào chọn trước, mỗi danh sách thêm bài tốt nhất của nó chưa có trong
   danh sách chung. App **không** cần tự trộn.
2. App hiển thị danh sách trộn **như một danh sách bình thường**, không cho người thử biết bài nào từ đâu.
3. Mỗi lần người thử bấm 👍 hoặc 👎, app gọi `/api/feedback` kèm `list` của bài đó.
4. Nhóm đếm: trong mỗi lượt gợi ý, danh sách nào nhận nhiều 👍 hơn thì thắng lượt đó.
