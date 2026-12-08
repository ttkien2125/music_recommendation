# Bàn giao: app demo gợi ý bài hát (IT4613, nhóm 3)

Tài liệu này đủ để bạn tự dựng app demo mà không cần biết mô hình bên trong.
Hợp đồng API chi tiết: [API.md](API.md).

## 1. App để làm gì

Buổi báo cáo **thứ 5, 10/12/2026** cần một hệ thống thử nghiệm chạy được. Đây là tiêu chí chấm riêng của môn.
App cho người xem thấy hệ thống gợi ý **bài hát mới** cho người nghe, mỗi bài kèm **lý do**, và gợi ý
**thay đổi sau từng bài** người dùng nghe trong phiên.

Dữ liệu là log nghe nhạc LastFM của 814 người, giai đoạn 2005–2009, nên tên bài và nghệ sĩ là nhạc quốc tế thời đó.

## 2. Cách các phần ghép với nhau

```
[App của bạn]  --HTTP/JSON-->  [API Python, chạy trên cùng laptop: http://localhost:8000/api]
```

- **Không deploy.** Hôm demo, cả app và API chạy trên laptop trình bày.
- **Từ bây giờ đến thứ 2, 07/12:** bạn dùng **server giả**. Tên bài, nghệ sĩ, lịch sử nghe là dữ liệu thật;
  riêng danh sách gợi ý là giả, chỉ để dựng giao diện.
- **API thật đã xong** (cùng địa chỉ và định dạng), nhưng cần bộ dữ liệu và mô hình vài trăm MB nên chỉ chạy trên
  máy demo. Bạn cứ làm với server giả đến hết; nhóm sẽ chạy app của bạn với API thật trên máy demo và báo lại nếu lệch.

### Chạy server giả

Chỉ cần Python 3.9 trở lên, không cài thêm gì. Từ thư mục gốc của repo:

```
python scripts/app/mock_server.py
```

Mở `http://localhost:8000/api/health`, thấy `{"status": "ok", "backend": "mock"}` là chạy được.
Cổng 8000 bị chiếm thì thêm `--port 8001`.

Nếu bạn không có repo, chỉ cần 2 thứ: file `scripts/app/mock_server.py` và thư mục `docs/app/mock/`, giữ đúng
cấu trúc thư mục.

### Dữ liệu mẫu có gì

| File trong `docs/app/mock/` | Nội dung |
|---|---|
| `users.json` | 8 user mẫu, trải từ nghe ít (khoảng 900 lượt) đến nghe nhiều (khoảng 20.000 lượt) |
| `histories.json` | 50 lượt nghe gần nhất của từng user mẫu (dữ liệu thật) |
| `artists.json` | 300 nghệ sĩ có nhiều người nghe nhất, mỗi nghệ sĩ 10 bài nổi bật, dùng cho form user mới |
| `songs.json` | Khoảng 4.300 bài để thử ô tìm kiếm |
| `recommendations.json` | Danh sách gợi ý dựng sẵn bằng luật đơn giản (không phải mô hình) |

Bạn không cần đọc các file này trực tiếp: hãy gọi qua server giả, vì API thật cũng trả đúng định dạng đó.

## 3. Màn hình cần làm

Công nghệ tùy bạn (React, Vue, ...). Không cần đăng nhập, không cần phát nhạc thật.

### Mức 1 — bắt buộc cho demo

> **08/12: nhóm bỏ Màn 1 (User mẫu)** — app chỉ còn màn "Gợi ý theo gu của bạn" (Màn 2). Phần dưới giữ để tham khảo
> cách dùng `user_id`; API vẫn hỗ trợ.

**Màn 1. User mẫu** *(đã bỏ)*
- Chọn một user từ `GET /api/users`. Hiện số lượt nghe và 5 nghệ sĩ hay nghe.
- Hiện lịch sử nghe gần đây (`GET /api/users/{id}/history`), có thể nhóm theo `session_id`.
- Khối **"Gợi ý cho bạn"**: gọi `POST /api/recommend` với `user_id` và `session: []`.
- Mỗi bài gợi ý: tên bài, nghệ sĩ, **lý do** (`reasons[0].text`), và nút **"Nghe"**.

**Gợi ý thay đổi theo phiên** (trọng tâm, cô đã góp ý):
- Bấm "Nghe" ở một bài thì bài đó vào khối **"Phiên đang nghe"**, rồi gọi lại `/api/recommend` với
  `session` = danh sách `song_id` đã nghe trong phiên, theo thứ tự.
- Danh sách gợi ý cập nhật ngay sau mỗi bài: sau 1 bài, 2 bài, 3 bài... Không phải đợi đủ 3 bài.
- Có ô tìm bài (`GET /api/songs?q=`) để "nghe" một bài bất kỳ, và nút **"Bắt đầu phiên mới"** để xoá phiên.
- Phiên không giới hạn số bài (từ 08/12; mô hình dùng 9 bài gần nhất). 👍/👎 chỉ chấm; nút **+** mới đưa bài vào phiên;
  bài bị 👎 gửi trong `disliked` ở lần gọi sau (chốt 08/12, xem Mức 4).

**Màn 2. User mới**
- Form chọn nghệ sĩ: ô tìm (`GET /api/artists?q=`), mặc định hiện lưới các nghệ sĩ phổ biến; có thể chọn thêm bài.
- Khuyến khích chọn ít nhất 3. Gọi `/api/recommend` với `seeds`.
- Sau đó dùng y như Màn 1: có nút "Nghe" và phiên đang nghe (gửi `seeds` kèm `session`).

### Mức 2 — nên có

- **Công tắc ba nấc "Chính xác / Cân bằng / Khám phá"** ở cả hai màn, đổi `mode` giữa `accurate` (10 bài của mô hình
  chính), `balanced` (7 + 3: 3 chỗ cuối cho nghệ sĩ chưa biết) và `explore` (2 + 8). Nên để mặc định `balanced`.
- Gắn nhãn **"Nghệ sĩ mới"** cho bài có `known_artist = false`.
- Mục đích: cho thấy hệ thống có thể giảm việc chỉ gợi ý nghệ sĩ quen. Nhóm dùng phần này để trả lời câu hỏi
  về bias dữ liệu.

### Mức 3 — thử nghiệm online (nên làm ngay sau Mức 1, trước thứ 3)

Nhóm dùng phần này để cho khoảng 30 bạn thử thật. Thiết kế chốt 08/12 (thay A/B hai chế độ): mọi người thử thấy
cùng một kiểu danh sách 10 bài = **5 bài mô hình chính + 2 bài nghệ sĩ chưa biết + 3 bài kho mới theo gu**, server trộn
thứ tự. Nhóm đánh giá thiết kế này qua ♥ / ⊘, thời gian nghe, bài được chọn bằng +, số vòng, và so ba loại bài
**trong từng người thử**. Dùng bình thường app vẫn có đủ ba chế độ và kệ.
Chi tiết kỹ thuật ở cuối [API.md](API.md).

- **Nút 👍 / 👎** trên mỗi bài gợi ý. Bấm thì gọi `POST /api/feedback` với `request_id`, `song_id`,
  `action` (`like` / `dislike`), và `list` nếu có. Bấm rồi thì làm mờ nút để không bấm lại.
- **Chế độ thử nghiệm:** một công tắc ẩn hoặc một đường dẫn riêng, ví dụ `?test=1`. Khi bật:
  - **không hỏi mã người thử nữa**: mọi người mở cùng một link; lần đầu bấm "Bắt đầu" (không phải lúc mở link) app gọi `POST /api/register` với `{}`,
    nhận mã ẩn danh (`tester_07`), lưu vào `localStorage` (thay cho `sessionStorage`), lần sau mở không gọi lại.
    Gửi `tester` kèm mọi `feedback` (xem [API.md](API.md));
  - gọi `/api/recommend` với `mode = "pilot"` và `tester`. **Server tự ghép 5 + 2 + 3** và **tự xáo thứ tự**
    10 bài; app hiển thị đúng thứ tự server trả. Thiếu `tester` hoặc `tester` chưa đăng ký: `400 TESTER_NOT_FOUND`
    (khi đó gọi lại `register`);
  - hiển thị danh sách như bình thường. **Không** hiện trường `list`, **không** hiện nhãn "Nghệ sĩ mới",
    **không** hiện lý do, và ẩn công tắc chế độ, để người thử không biết bài nào đến từ đâu. Ở chế độ này
    mỗi bài chỉ có `rank`, `song_id`, `track`, `artist` (không lý do, không `list`, không `cover`: app lấy ảnh bìa của cả 10 bài từ `GET /api/preview` như nhau; phản hồi ghi
    `"mode": "pilot"` và **không có kệ**), nên app chỉ cần chịu được các trường bị thiếu. `feedback` không kèm
    `list` (server biết nguồn bài từ log);
- Kịch bản và các nút cụ thể của buổi thử: Mức 4.

### Mức 4 — buổi thử (8/12; chi tiết cuối [API.md](API.md), mục "Kho mới")

Chỉ làm với **API thật** (server giả không có kho mới, kệ, nghe thử). Làm theo thứ tự ưu tiên; mục 6–7 làm sau
cùng, không kịp thì bỏ.

1. **Mã người thử tự cấp** (đã tả ở Mức 3): `POST /api/register` với `{}`, lưu `tester` vào `localStorage`.
   Mọi `/api/recommend` của buổi thử dùng `mode = "pilot"` kèm `tester`.
2. **Form người mới:** người thử chọn **3 nghệ sĩ và 3 bài** (đủ mới bấm "Bắt đầu"). Ô tìm tìm được cả hai kho,
   không cần gõ dấu; **không** gắn nhãn kho cũ / kho mới, không hiện số fan hay số người nghe, chỉ tên nghệ sĩ (nhóm chốt 08/12). Nếu phản hồi có `translated_seeds`, hiện một dòng
   "Kho 2005–2009 chưa có X, gợi ý dựa trên: …". Pilot **chỉ dùng màn User mới** (lịch sử user mẫu không phải gu
   của người thử). Lời chào và bước chọn nghệ sĩ nhắc: nếu có, nên chọn ít nhất 1 nghệ sĩ đã nổi tiếng trước 2010
   mà mình thật sự thích (kho cũ gần như không có V-pop và rất ít K-pop hiện nay; phân tích tách người thử theo số
   nghệ sĩ kho cũ đã chọn).
3. **Ba nút trên mỗi bài gợi ý:**

   | Nút | Làm gì | API |
   |---|---|---|
   | ▶ | Nghe thử 30 giây; **không** đổi danh sách | `GET /api/preview/{song_id}`; `POST /api/listen` (`play`, rồi `end` + `seconds`) |
   | 👍 / 👎 | Chấm bài; **không** đổi danh sách. Bấm lại để đổi ý | `POST /api/feedback` (`like` / `dislike`; `list` chỉ với bài trên kệ) |
   | **+** | Đưa bài vào phiên: thêm `song_id` vào `session`, gọi lại `/api/recommend` → danh sách mới | Trước đó gửi `like` cho bài này nếu chưa 👍 |

   `preview_url = null` thì hiện link YouTube; người thử chấm theo tên bài và nghệ sĩ như app thật. Ghi nguồn
   "Nghe thử: Deezer".
4. **Chấm đủ 10/10:** nút **+** của danh sách chính chỉ bấm được khi cả 10 bài đã có 👍 hoặc 👎. Không có nút
   "bỏ qua". Hiện tiến độ: "Đã chấm 7/10".
5. **Đếm vòng:** "Vòng 3/10". Sau vòng 5 hiện nút "Kết thúc" (được dừng); khi bấm "Kết thúc" hoặc xong vòng 10,
   app hiện **phiếu hài lòng 4 câu** (thang 1–5, góp ý tuỳ chọn, có nút "Bỏ qua"; `POST /api/survey`), rồi lời cảm ơn. Tải lại trang giữa buổi vẫn giữ lựa chọn, các bài đã chọn bằng + và bài ⊘ (lưu trong trình duyệt); danh sách đang chấm dở được thay bằng danh sách mới (server không lặp bài đã hiện). Tải danh sách lỗi thì có nút "Thử lại" và + bị khóa đến khi tải được.
6. **Kệ "Bài mới phát hành"** (chỉ khi dùng bình thường): 5 bài từ `shelf` dưới danh sách chính, thẻ nhỏ hơn
   (ảnh bìa `cover`, tên, nghệ sĩ, ▶, ♥/⊘, +). Buổi thử **không có kệ** (3 bài kho mới đã nằm trong 10 bài), app
   chỉ hiện kệ khi phản hồi có `shelf`.
7. **Gửi `tester`** trong mọi `/api/recommend`, `/api/feedback`, `/api/listen`.

**Kịch bản mỗi người thử** (mục tiêu 10 vòng, ít nhất 5; khoảng 2 phút mỗi vòng):

```
Mở link chung, bấm "Bắt đầu" (app tự cấp mã) → chọn 3 nghệ sĩ + 3 bài
┌─► 10 gợi ý (5 mô hình + 2 nghệ sĩ mới + 3 kho mới, trộn thứ tự)
│   ▶ nghe thử bài chưa biết (hoặc chấm theo tên) → ♥/⊘ đủ 10 bài
│   bấm + một bài muốn nghe tiếp → bài vào phiên → danh sách mới
└── vòng sau (10 vòng; mệt thì dừng sau vòng 5)
```

**Lời dặn gửi kèm link:** mở trên **một** máy, không dùng tab ẩn danh (trình duyệt khác là mã mới, thành
người thử khác); chấm đủ 10 bài mỗi vòng (bài chưa biết
thì bấm ▶ nghe thử); cố gắng 10 vòng, ít nhất 5. App không thu thông tin cá nhân.
**Thành viên nhóm không làm người thử.**

**Chạy buổi thử** (một laptop, 3 cửa sổ cmd; trước đó thêm `allowedHosts: ['.trycloudflare.com']` vào mục
`server` của `frontend/vite.config.ts`):

```
:: 1 — API (log vào md\results)
cd /d D:\Project\music_recommendation
.venv\Scripts\python -m scripts.app.api_server

:: 2 — app (chuyển /api sang cổng 8000)
cd /d D:\Project\music_recommendation\frontend
npm install
npm run build
npm run preview

:: 3 — mở ra Internet; gửi thẳng người thử https://<địa chỉ in ra>/?test=1 (dịch vụ rút gọn link chặn trycloudflare)
cloudflared tunnel --url http://localhost:4173
```

Laptop cắm sạc, không cho ngủ (`powercfg /change standby-timeout-ac 0`); không tắt cửa sổ 3 (tắt rồi mở lại thì
link đổi). Thử trước bằng điện thoại dùng 4G. Khi nhóm tự thử, chạy cửa sổ 1 với `--logs cache\logs\thu` để không
lẫn vào log thật. Sau buổi thử: sao lưu `md\results\online_*.jsonl`, chạy
`.venv\Scripts\python -m scripts.app.interleave_report --until <giờ chốt, ví dụ 2026-12-08T21:20:05>` (log ghi
sau giờ chốt không được tính, nên app có thể mở tiếp để demo).

### Không cần

Đăng nhập, lưu tài khoản, giao diện điện thoại.

## 4. Kịch bản demo (khoảng 3 phút), app cần làm được đúng các bước này

1. Chọn 3 nghệ sĩ và 3 bài, nhận gợi ý đầu phiên kèm lý do (chế độ mặc định Cân bằng 7 + 3).
2. Bấm **+** 1 bài, rồi bài thứ 2, thứ 3. Danh sách đổi sau mỗi bài, lý do chuyển sang dạng "vừa nghe ... trong phiên".
3. Đổi Chính xác / Cân bằng / Khám phá: số bài của nghệ sĩ mới đổi theo (0 / 3 / 8).
4. Bấm ▶ nghe thử một bài; kệ "Bài mới phát hành" bên dưới.
5. (Đã bỏ Màn 1 User mẫu, 08/12.)
6. (Nếu có Mức 3) Bật chế độ thử nghiệm, bấm 👍 / 👎 vài bài để minh họa cách nhóm thu đánh giá online.

## 5. Lưu ý về dữ liệu

- Ở server giả, danh sách gợi ý là **luật đơn giản**, không phải mô hình. Thứ tự hay lý do trông chưa hợp lý thì
  bình thường; API thật sẽ thay. Server giả cũng chưa biết toàn bộ lịch sử user, nên có thể gắn nhầm "Nghệ sĩ mới".
- Tên bài và nghệ sĩ có thể có ký tự đặc biệt hoặc rất dài. Nhớ cắt bớt khi hiển thị.
- `score` không cần hiển thị.
- Mọi lỗi trả về dạng `{"error": {"code", "message"}}`. Hiện `message` là đủ.

## 6. Mốc thời gian

| Ngày | Việc |
|---|---|
| Thứ 7–CN, 5–6/12 | Dựng Màn 1 và Màn 2 với server giả |
| Thứ 2, 7/12 | Gửi code app lần đầu (đẩy vào thư mục `frontend/` trên GitHub) để ghép thử với API thật; làm Mức 2 và Mức 3 |
| Sáng–chiều thứ 3, 8/12 | Mức 4 (kệ, nghe thử, kho mới) với API thật; chạy thử end-to-end |
| **Tối thứ 3, 8/12** | **Chốt code**, buổi thử khoảng 30 người |
| Thứ 4, 9/12 | Tổng duyệt trên laptop trình bày; chụp ảnh màn hình cho báo cáo |

## 7. Khi xong, gửi lại

- Mã nguồn app và lệnh chạy (ví dụ `npm install && npm run dev`).
- 4–5 ảnh chụp màn hình: Màn 1 đầu phiên, Màn 1 sau 3 bài, chế độ Khám phá, Màn 2, chế độ thử nghiệm.
- Danh sách thư viện đã dùng. Báo cáo bắt buộc phải liệt kê phần dùng lại của người khác.

Có thắc mắc về API hoặc dữ liệu: hỏi Thành.
