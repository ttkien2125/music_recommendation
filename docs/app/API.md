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

**Lỗi:** mã HTTP 400 (đầu vào sai), 404 (không tìm thấy), 409 (tên trùng) hoặc 500 (lỗi server), body luôn có dạng:

```json
{ "error": { "code": "USER_NOT_FOUND", "message": "Không có user 'abc'" } }
```

Các `code`: `INVALID_INPUT`, `INVALID_JSON` (cả khi body không phải object JSON), `USER_NOT_FOUND`, `NOT_FOUND`, `TESTER_NOT_FOUND`, `NAME_TAKEN`, `INTERNAL` (lỗi không lường trước; server vẫn trả lời, không cắt kết nối). Hiển thị `message` cho người dùng là được.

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
| `mode` | string | không | `"accurate"` (mặc định, mô hình chính: 10 bài theo điểm), `"balanced"` (7 + 3: 7 bài của mô hình chính rồi 3 bài nghệ sĩ người dùng chưa biết), `"explore"` (2 + 8), `"pilot"` (buổi thử: danh sách 5 + 2 + 3 trộn lẫn, cần `tester`, xem mục "Thử nghiệm online") hoặc `"interleave"` (trộn cả ba; thiết kế cũ, không dùng) |
| `discover` | int | không | Ghi đè số chỗ cuối danh sách dành cho nghệ sĩ chưa biết (0 đến `k`). Chỉ dùng khi thử; app không cần gửi |
| `k` | int | không | Số bài trả về, 1–50, mặc định 10 |

**`session` là cách gợi ý thay đổi theo phiên:** mỗi lần người dùng "nghe" thêm một bài, app thêm `song_id`
vào cuối `session` rồi gọi lại endpoint này. `session` rỗng nghĩa là đầu phiên.

**👍 / 👎 và nút + (chốt 08/12):** 👍/👎 **chỉ chấm** (gọi `/api/feedback`), danh sách không đổi ngay. Bài bị 👎
được thêm vào `disliked` ở lần gọi sau, nên không bị gợi ý lại. Chỉ nút **+** đưa bài vào `session` và gọi lại
endpoint này (app gửi kèm `like` cho bài đó nếu chưa 👍). Kịch bản buổi thử: HANDOVER, Mức 4.

Ở API thật: phiên rỗng thì gợi ý theo toàn bộ lịch sử (lượt cũ có trọng số giảm dần) và phiên gần nhất (10 bài);
phiên có từ 1 bài thì các bài trong phiên được ưu tiên (cùng nghệ sĩ, hay nghe cùng phiên, hay nghe ngay sau).
**Ba chế độ (từ 07/12, API thật).** `accurate` = 10 bài của mô hình chính (bộ tham số v2 đã khóa). `balanced` = 7 bài
đầu của mô hình chính, **3 chỗ cuối** cho nghệ sĩ người dùng chưa biết (không có trong lịch sử, lựa chọn hay phiên),
mỗi nghệ sĩ 1 bài, chọn theo nghệ sĩ tương tự (Deezer) và thể loại. `explore` = 2 + 8 theo cùng cách. Bài khám phá
luôn đứng cuối và có `items[].discover = true`; **không cần nhãn riêng**, app có thể dùng `known_artist` như cũ.
Trên validation, 7 + 3 giảm NDCG@10 khoảng 6–7% và đưa tỉ lệ nghệ sĩ mới từ 0 lên 30% (báo cáo, mục 6.11).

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
| `items[].discover` | `true` nếu bài nằm ở chỗ dành cho nghệ sĩ chưa biết (chế độ `balanced`, `explore`) |
| `items[].list` | Chỉ có khi `mode = "interleave"` (thiết kế cũ): danh sách góp bài. **Không hiển thị**; gửi lại trong `/api/feedback`. Ở `mode = "pilot"` server bỏ trường này để không lộ bài đến từ đâu |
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
| `list` | với bài trên kệ | Giá trị `shelf[].list` của bài (`model` / `popular`). Buổi thử không có kệ và danh sách không có `list`: không gửi |
| `tester` | không | Tên người thử, lấy từ `/api/register` hoặc `/api/login` (giá trị `tester` trong phản hồi). Dùng để đếm theo từng người |

Phản hồi: `{ "ok": true }`. Server ghi mỗi lần bấm thành một dòng JSON vào file log để nhóm phân tích sau
(API thật: `md/results/online_feedback.jsonl`).

## `POST /api/listen` (từ 08/12)
Ghi sự kiện nghe, để nhóm biết bài nào được nghe bao lâu (lượt nghe tích cực: ≥ 20 giây hoặc 👍) và để hệ thống học
dần giữa các người thử.

```json
{ "song_id": 257808, "event": "end", "seconds": 24.5, "tester": "nguoi-thu-03", "request_id": "772ae373679a" }
```

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `song_id` | có | Bài đang phát |
| `event` | có | `"play"` (bấm ▶), `"progress"` (tùy chọn, mỗi 5 giây), `"end"` (dừng, hết đoạn hoặc chuyển bài) |
| `seconds` | với `end` | Số giây đã nghe |
| `tester` | nên có | Tên người thử (như ở `/api/feedback`) |
| `request_id` | không | Nếu bài được bấm từ một danh sách gợi ý |

Phản hồi: `{ "ok": true }`. API thật ghi vào `md/results/online_listen.jsonl`.

## `POST /api/register` và `POST /api/login` — tên người thử (từ 08/12)

**Mọi người thử mở cùng một link.** Mã người thử **chỉ để phân biệt người thử** trong log (ẩn danh); server không lưu
gì khác, không mật khẩu, không giới hạn số người.

**Cách dùng chính — mã ẩn danh tự cấp, người thử không phải gõ gì:**
1. Mở app ở chế độ thử nghiệm: đọc `localStorage`; đã có `tester` thì dùng luôn.
2. Chưa có: khi người thử bấm "Bắt đầu" (không gọi lúc vừa mở link, để người mở rồi bỏ đi không thành người thử rỗng trong log) mới gọi `POST /api/register` với body `{}` → `201 { "tester": "tester_07", "created": true }`. Lưu vào
   `localStorage`. Server cấp số tăng dần `tester_01`, `tester_02`, … và nhớ cả khi khởi động lại.
3. Có thể hiện nhỏ ở góc "Mã của bạn: tester_07" để người thử nhắc lại nếu cần.

Mỗi trình duyệt là một người thử: mở bằng trình duyệt khác hoặc tab ẩn danh sẽ nhận mã mới.

**Tùy chọn — người thử tự đặt tên** (nếu nhóm muốn cho đăng nhập lại trên máy khác): gửi `{ "name": "Minh Anh" }`.

| Endpoint | Thành công | Lỗi |
|---|---|---|
| `register` `{}` | `201 { "tester": "tester_07", "created": true }` | — |
| `register` `{"name"}` | `201 { "tester": "Minh Anh", "created": true }` | `400 INVALID_INPUT` (tên sai quy tắc hoặc dạng `tester_số`), `409 NAME_TAKEN` |
| `login` `{"name"}` | `200 { "tester": "Minh Anh", "created": false }` | `404 TESTER_NOT_FOUND` |

- Tên dài 2–30 ký tự: chữ (có dấu cũng được), số, dấu cách, `.`, `_`, `-`; phải có ít nhất một chữ hoặc số.
- Hai tên trùng nhau nếu giống nhau khi bỏ dấu, chữ hoa và dấu cách thừa: `Minh Anh` = `minh  ánh`. Gõ khác kiểu
  vẫn đăng nhập được, và `tester` trả về luôn là tên lúc đăng ký.
- App gửi `tester` trong mọi `/api/recommend`, `/api/feedback`, `/api/listen`.
  (Nếu dùng tên tự đặt: gặp `409` thì hỏi "Tên này đã có. Bạn là người này? → Đăng nhập".)
- Không có mật khẩu: ai biết tên cũng đăng nhập được. Đủ cho pilot; nhắc người thử dùng biệt danh, không cần tên thật.
- API thật ghi tên vào `md/results/online_testers.jsonl` (giữ được khi khởi động lại); server giả giữ trong bộ nhớ.
  `GET /api/health` có thêm `testers` = số người đã đăng ký.

## `POST /api/survey` — phiếu hài lòng cuối buổi thử (từ 08/12)

App hiện phiếu một lần khi người thử bấm "Kết thúc" hoặc xong 10 vòng, trước màn cảm ơn. 4 câu thang đồng ý 1–5
(rút gọn ResQue, Pu, Chen & Hu 2011), góp ý tuỳ chọn:

```json
{ "tester": "tester_07",
  "answers": { "satisfaction": 4, "accuracy": 4, "discovery": 3, "intention": 5 },
  "comment": "Gợi ý hay nhưng nhiều nhạc cũ" }
```

| Khóa | Câu hỏi |
| --- | --- |
| `satisfaction` | Nhìn chung, tôi hài lòng với các bài được gợi ý. |
| `accuracy` | Các bài được gợi ý hợp với gu nhạc của tôi. |
| `discovery` | Tôi tìm được bài hát hoặc nghệ sĩ mới mà tôi thích. |
| `intention` | Tôi muốn dùng một ứng dụng gợi ý như thế này để tìm nhạc. |

- Bỏ qua: `{"tester": "tester_07", "skipped": true}` (vẫn ghi lại).
- Thiếu câu hoặc giá trị ngoài 1–5: `400 INVALID_INPUT`; mã chưa đăng ký: `400 TESTER_NOT_FOUND`. Trả `{"ok": true}`.
- API thật ghi vào `md/results/online_survey.jsonl` (dòng cuối của mỗi người được tính); server giả chỉ kiểm tra,
  không ghi. Phân tích: phần `survey` của `online_interleave.json` (M7, báo cáo 5.13).

---

## Thử nghiệm online: một danh sách 5 + 2 + 3 (chốt 08/12, thay A/B)

Mục đích: đánh giá **một** thiết kế xem có hiệu quả không, qua tương tác thật (♥, ⊘, nghe ≥ 20 giây, bấm +, số
vòng làm), và so các phần trong cùng danh sách với nhau. Mọi người thử thấy cùng một thiết kế (không chia nhóm).
Dùng bình thường app vẫn có đủ ba chế độ và kệ 5 bài mới.

**Mỗi danh sách 10 bài gồm** (server trộn ngẫu nhiên thứ tự, app hiển thị đúng `rank`):

| Chỗ | Số bài | Nguồn |
|---|---|---|
| `main` | 5 | Mô hình chính (kho cũ), như 5 bài đầu của `balanced` nhưng **tối đa 2 bài một nghệ sĩ** (không giới hạn thì mô hình hay cho cả 5 bài cùng nghệ sĩ). Cả danh sách 10 bài cũng không có nghệ sĩ nào quá 2 bài: bài kho mới của nghệ sĩ đã đủ 2 bài bị bỏ qua |
| `discover` | 2 | Nghệ sĩ người thử chưa biết (kho cũ), chọn theo nghệ sĩ tương tự và thể loại |
| `new` | 3 | Kho mới, cả 3 **theo gu** (`model`, như danh sách theo gu của kệ). Không lấy bài phổ biến: giống nhau cho mọi người nên lặp ở mọi vòng |

**Vì sao không A/B nữa:** 30 người chia hai nhóm thì mỗi nhóm khoảng 15, chỉ thấy được chênh lệch rất lớn. So
**trong từng người** (cùng người chấm cả ba loại bài trong cùng danh sách) loại được khác biệt giữa người với
người. Kho mới vào thẳng danh sách để bù chuyện kho chính là nhạc 2005–2009.

1. App gọi `/api/recommend` với `mode = "pilot"` và `tester`. Phản hồi ghi `"mode": "pilot"`. Thiếu `tester` hoặc
   `tester` chưa đăng ký: `400 TESTER_NOT_FOUND`. Ở buổi thử **không có `shelf`** trong phản hồi.
2. Để người thử không nhận ra bài đến từ đâu, mỗi bài chỉ có `rank`, `song_id`, `track`, `artist`. Server **không
   trả** `reasons`, `known_artist`, `discover`, `score`, `list`, `slot`, `catalog`, `cover`, `release_date`,
   `region`, `cold`, `artist_id` (ảnh bìa trong kho chỉ bài kho mới có, nên ẩn; app lấy ảnh của cả 10 bài từ `GET /api/preview` theo cùng một cách; bài kho cũ tìm theo tên nên đôi khi không có
   nghe thử hay ảnh, server ghi lại vào `online_preview.jsonl`). Server vẫn ghi đủ vào log hiển thị
   (`online_impressions.jsonl`, mỗi bài có `slot`, `list`, `catalog`, `known_artist`).
3. App gửi `/api/feedback` **không kèm `list`**; phân tích lấy nguồn bài từ log hiển thị theo `request_id`.
   Ở buổi thử `k` bị bỏ qua (luôn 10 bài). Danh sách `session` trả về cũng bị bỏ các trường lộ nguồn bài như trên.
   **Không lặp bài:** server loại mọi bài đã hiện cho người thử ở các vòng trước (đọc từ log hiển thị theo
   `tester`, giữ được khi khởi động lại API), nên app không cần gửi gì thêm. Server giả không làm việc này.
4. Mọi người thử đều nhận 5 + 2 + 3, kể cả mã đăng ký từ thời A/B (server bỏ qua nhóm cũ đã lưu). Ở buổi thử app
   không hiện dòng `translated_seeds` (lộ cách gợi ý).
   **Bấm + bài kho mới** (mọi chế độ, không riêng buổi thử). Bài kho mới không có lượt nghe nào nên mô hình chính chỉ
   đọc được nghệ sĩ của nó; bài vẫn tính là phiên đã bắt đầu, nên mô hình dùng bộ tham số "giữa phiên" (B / Bcold)
   thay vì "đầu phiên":
   - **Nghệ sĩ có trong kho cũ:** chính nghệ sĩ đó vào hồ sơ nghệ sĩ của phiên.
   - **Nghệ sĩ chỉ có ở kho mới:** chỉ khi lựa chọn ở form (nghệ sĩ và nghệ sĩ của bài) **không có nghệ sĩ nào trong
     kho cũ**, 3 nghệ sĩ kho cũ gần nhất (cùng cách dịch như ở form) vào hồ sơ phiên. Người có ít nhất 1 nghệ sĩ kho cũ
     thì không: bản dịch gần như luôn theo thể loại (V-pop thành Nelly Furtado / Maroon 5…) và sẽ lấn át nghệ sĩ thật
     (nhóm chốt 08/12).
   - **Nghệ sĩ K-pop chỉ có ở kho mới** (ở form và ở phiên) dịch sang K-pop thập niên 2000 của kho cũ: BoA, Lee Hyori,
     Se7en (`KPOP_OLD`, so khớp đúng tên: "Bôa" là ban nhạc Anh, "Bigbang" là ban nhạc Na Uy). Thể loại "Asian Music"
     của Deezer gộp J-pop với K-pop và nghệ sĩ K-pop kho cũ đều dưới 30 người nghe, nên trước 08/12 mọi nghệ sĩ K-pop
     thành cùng 浜崎あゆみ / Pizzicato Five.
   **3 bài kho mới:** 1 chỗ dành cho bài mới của một nghệ sĩ người thử đã chọn ở form, nếu còn bài chưa hiện và nghệ sĩ
   đó chưa đủ 2 bài trong danh sách. Nghệ sĩ đã chọn có 5 bài ứng viên (phổ biến nhất trên Deezer) thay vì 2; không
   có chỗ này thì nghệ sĩ tương tự (β = 4) luôn xếp trên chính nghệ sĩ đó.
   Log hiển thị ghi thêm `translated_session` (bản dịch đã dùng) và `old_seed_artists` (số nghệ sĩ kho cũ trong lựa
   chọn ở form; không trả cho app).
5. Phân tích: `.venv\Scripts\python -m scripts.app.interleave_report --until 2026-12-08T21:20:05` →
   `md/results/online_interleave.json` (`--until`: giờ chốt dữ liệu; mọi dòng log có `received_at` / `at` /
   `created_at` sau mốc này bị bỏ, nên app mở tiếp để demo cũng không làm đổi kết quả; ghi lại ở khoá `cutoff`;
   buổi thử 08/12 chốt lúc 21:20:05). Khoá `exploratory` (đặt ra sau khi xem dữ liệu): `listening` (có bấm nghe,
   ♥ không bấm nghe, giây nghe) và `first_interaction` (bài được bấm nghe / ♥ / ⊘ đầu tiên của mỗi danh sách so với
   tỷ lệ chỗ). Phần `mix`:
   - `totals`: theo loại bài (`main`, `discover`, `new`, `new_model`, `new_popular`) số bài hiển thị, ♥, ⊘, nghe
     ≥ 20 giây, được chọn bằng + (bài cuối của `session` ở danh sách kế tiếp), và các tỷ lệ;
   - `comparisons`: với `like_rate`, `listened_rate`, `dislike_rate`, so từng cặp `main_vs_discover`, `main_vs_new`,
     `new_model_vs_new_popular` **trong từng người thử**: trung bình hiệu, kiểm định hoán vị dấu, khoảng tin cậy
     bootstrap theo người thử, số người cao hơn / thấp hơn / bằng;
   - `rounds_completed`: số vòng mỗi người làm, trung bình, số người đủ 5 và đủ 10 vòng.
   Phần `metrics`, `by_round` như trước (theo vòng). `groups` chia người thử theo `old_seed_artists`:
   `old_artists_0`, `old_artists_1`, `old_artists_2_plus`, và `old_artists_1_plus` (từ 1 nghệ sĩ: nhóm dùng để đánh
   giá mô hình chính); `unknown` = danh sách ghi trước khi có trường này.
   **Phân tích định trước** (chốt 08/12 trước khi có dữ liệu, báo cáo 5.13):
   - `primary`: H1, `main_vs_discover` theo tỷ lệ ♥ ở nhóm `old_artists_1_plus`, hai phía, α = 0,05, kèm `reading`
     (`a_higher` = mô hình chính cao hơn, `b_higher`, `small` = cả KTC 95% trong ±10 điểm % từ 8 người,
     `inconclusive`, `no_data`) và `disagreeing_subsets` (tập con không cùng chiều; `null` khi H1 chưa có kết luận);
   - `robustness`: H1 và `main_vs_new` trên `first_list` (chỉ danh sách đầu), `preview_ok` (chỉ bài nghe thử được,
     từ `online_preview.jsonl`), `all_testers`;
   - `descriptive`: `main_vs_new` (M1), `known_vs_unknown_new` (M2), `first_vs_later` theo nguồn (M3).
   `totals` có thêm `liked_unheard_share` (M5: phần ♥ không nghe đủ 20 giây).
   **Loại mã của nhóm:** ghi mã (`tester_07  # lý do`) vào `md/results/online_exclude.txt` **trước khi** chạy phân
   tích; mọi phần bỏ các mã này, `excluded_testers` liệt kê lại.

`mode = "interleave"` (trộn ba chế độ, thiết kế cũ 07/12) vẫn chạy được nhưng **không dùng** trong buổi thử.

---

## Kho mới, kệ "Bài mới" và nghe thử (từ 08/12, chỉ API thật)

Người thử 18–30 tuổi ít nghe nhạc 2005–2009 của kho chính, nên API thật có thêm **kho mới**: 127.694 bài phát hành
gần đây (Âu Mỹ, V-pop, K-pop, quốc tế, và bài mới của nghệ sĩ kho cũ), thu từ Deezer. Server giả không có phần này.

### Mã bài và mã nghệ sĩ
- Hai kho dùng **chung một dãy số**. `song_id` < 382.727 là kho cũ, từ 382.727 trở lên là kho mới.
  `artist_id` < 43.405 là nghệ sĩ kho cũ, lớn hơn là nghệ sĩ chỉ có trong kho mới.
- Mọi object bài có thêm `catalog`: `"old"` hoặc `"new"`. Bài kho mới có thêm `cover` (ảnh bìa 250×250),
  `release_date`, `region` (`Âu Mỹ`, `V-pop`, `K-pop`, `Quốc tế`, `Nghệ sĩ trong kho cũ`) và `artist_id`.
- App **không cần phân biệt** hai kho khi gửi: `session`, `disliked`, `seeds.song_ids`, `seeds.artist_ids`,
  `/api/feedback`, `/api/listen` đều nhận mã của cả hai kho.

### Tìm kiếm
`GET /api/songs?q=` và `GET /api/artists?q=` trả kết quả **xen kẽ hai kho** (cũ, mới, cũ, mới...), mỗi kết quả có
`catalog`. Tìm **không phân biệt dấu**: gõ "son tung" hay "sơn tùng" đều ra. Gợi ý: gắn nhãn nhỏ "mới" cho
`catalog = "new"`. Nghệ sĩ kho mới có `fans` (số fan Deezer) thay cho `listeners`.

### `POST /api/recommend`: thêm kệ và seed được dịch
Body thêm hai trường tùy chọn:

| Trường | Ý nghĩa |
|---|---|
| `tester` | Mã người thử. **Nên gửi** ở chế độ thử nghiệm: server ghi mọi danh sách đã hiển thị kèm mã này |
| `shelf` | `false` để không tính kệ. Mặc định `true` |

Phản hồi thêm:

```json
{
  "items": [ ... 10 gợi ý chính từ kho cũ, như trước, mỗi bài có "catalog": "old" ... ],
  "shelf": [
    { "rank": 1, "song_id": 401234, "track": "like JENNIE", "artist": "JENNIE", "artist_id": 44120,
      "catalog": "new", "cover": "https://cdn-images.dzcdn.net/...jpg", "release_date": "2025-03-07",
      "region": "K-pop", "list": "model", "cold": true, "score": -3.1,
      "reasons": [ { "type": "similar_artist", "text": "JENNIE giống BLACKPINK, nghệ sĩ bạn đang nghe" } ] }
  ],
  "translated_seeds": { "BLACKPINK": ["Boa", "이효리", "Se7En"] }
}
```

| Trường | Ý nghĩa |
|---|---|
| `shelf` | **Kệ "Bài mới phát hành", 5 bài** từ kho mới. Hiện dưới 10 gợi ý chính, có ảnh bìa, ▶, 👍/👎, lý do |
| `shelf[].list` | `"model"` (theo gu) hoặc `"popular"` (bài mới phổ biến, giống nhau cho mọi người). **Không hiển thị**; gửi lại trong `/api/feedback` |
| `shelf[].known_artist` | `true` nếu nghệ sĩ có trong lựa chọn hoặc phiên của người thử (như `items[].known_artist`) |
| `translated_seeds` | Chỉ có khi người thử chọn nghệ sĩ/bài **chỉ có ở kho mới**: 10 gợi ý chính (kho cũ) dùng các nghệ sĩ kho cũ gần nhất thay thế. Nên hiện một dòng nhỏ: "Kho nhạc 2005–2009 chưa có BLACKPINK, gợi ý dựa trên: …" |

**Kệ là thử nghiệm trộn** (không phụ thuộc `mode`): server trộn team-draft danh sách theo gu với danh sách
phổ biến. Ở `mode = "pilot"` **không có kệ**: 3 bài kho mới chọn theo cùng cách nằm ngay trong 10 bài (mục
"Thử nghiệm online").

**Bài trên kệ cũng đưa vào phiên được:** bấm **+** một bài kệ thì thêm `song_id` của nó vào `session` như bài kho cũ
(▶ và 👍/👎 không đổi danh sách). Kệ và 10 gợi ý chính đều cập nhật theo phiên.

### `GET /api/preview/{song_id}` — nghe thử 30 giây
App gọi cho cả danh sách ngay khi danh sách hiện ra (để có ảnh bìa) và dùng lại kết quả khi bấm ▶; link Deezer hết
hạn sau khoảng 15 phút nên app và server chỉ giữ 10 phút.

```json
{ "song_id": 401234, "track": "like JENNIE", "artist": "JENNIE",
  "preview_url": "https://cdnt-preview.dzcdn.net/...mp3?hdnea=...", "cover": "https://...jpg",
  "deezer_url": "https://www.deezer.com/track/...", "source": "deezer",
  "youtube_url": "https://www.youtube.com/results?search_query=JENNIE%20like%20JENNIE",
  "attribution": "Nghe thử: Deezer" }
```

- Phát bằng `<audio src="{preview_url}" autoplay>`. Đoạn 30 giây do Deezer chọn, không phải luôn là đầu bài.
- `preview_url = null` (bài không có trên Deezer hoặc mất mạng): hiện nút "Mở YouTube" với `youtube_url`.
- Dùng được cho **cả hai kho** (bài kho cũ được tìm trên Deezer theo tên). Mỗi lần gọi mất khoảng 0,3–1 giây;
  server giữ link 10 phút.
- Nếu `<audio>` báo lỗi khi phát (link vừa hết hạn), gọi lại endpoint này một lần.
- `retry: true`: Deezer lỗi hoặc quá tải lúc tìm (Deezer báo lỗi trong thân HTTP 200, giới hạn khoảng 50 yêu cầu /
  5 giây mỗi IP). Kết quả chưa chắc: server không nhớ, app không nhớ và hỏi lại ở lần bấm ▶ sau. Server gọi Deezer
  tối đa 4 yêu cầu cùng lúc và chờ 1 giây rồi thử lại một lần khi bị báo quá tải.
- Mỗi lần tìm mới (không tính lần dùng lại) ghi một dòng vào `md/results/online_preview.jsonl`: `song_id`, `catalog`,
  có `preview`, có `cover`, `error`.
- Giao diện cần ghi nguồn: **"Nghe thử: Deezer"**.

### Ghi log khi thử nghiệm
- `/api/listen`: gửi `play` khi bắt đầu phát, `end` kèm `seconds` khi dừng/hết/chuyển bài, và **`request_id`**
  của danh sách chứa bài đó. Nghe ≥ 20 giây được tính là lượt nghe tích cực của bài trên kệ.
- `/api/feedback` trên kệ: như danh sách chính, gửi `list` = `shelf[].list`.
- Server tự ghi mọi danh sách đã hiển thị vào `md/results/online_impressions.jsonl` (cần `tester` trong body
  `/api/recommend`).
