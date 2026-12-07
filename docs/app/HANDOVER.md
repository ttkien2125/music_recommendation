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

**Màn 1. User mẫu**
- Chọn một user từ `GET /api/users`. Hiện số lượt nghe và 5 nghệ sĩ hay nghe.
- Hiện lịch sử nghe gần đây (`GET /api/users/{id}/history`), có thể nhóm theo `session_id`.
- Khối **"Gợi ý cho bạn"**: gọi `POST /api/recommend` với `user_id` và `session: []`.
- Mỗi bài gợi ý: tên bài, nghệ sĩ, **lý do** (`reasons[0].text`), và nút **"Nghe"**.

**Gợi ý thay đổi theo phiên** (trọng tâm, cô đã góp ý):
- Bấm "Nghe" ở một bài thì bài đó vào khối **"Phiên đang nghe"**, rồi gọi lại `/api/recommend` với
  `session` = danh sách `song_id` đã nghe trong phiên, theo thứ tự.
- Danh sách gợi ý cập nhật ngay sau mỗi bài: sau 1 bài, 2 bài, 3 bài... Không phải đợi đủ 3 bài.
- Có ô tìm bài (`GET /api/songs?q=`) để "nghe" một bài bất kỳ, và nút **"Bắt đầu phiên mới"** để xoá phiên.
- Phiên không giới hạn số bài (từ 08/12; mô hình dùng 9 bài gần nhất). Bấm 👍 thì thêm bài vào phiên, bấm 👎 thì gửi trong `disliked`.

**Màn 2. User mới**
- Form chọn nghệ sĩ: ô tìm (`GET /api/artists?q=`), mặc định hiện lưới các nghệ sĩ phổ biến; có thể chọn thêm bài.
- Khuyến khích chọn ít nhất 3. Gọi `/api/recommend` với `seeds`.
- Sau đó dùng y như Màn 1: có nút "Nghe" và phiên đang nghe (gửi `seeds` kèm `session`).

### Mức 2 — nên có

- **Công tắc "Chính xác / Khám phá"** ở cả hai màn, đổi `mode` giữa `accurate` và `explore`.
- Gắn nhãn **"Nghệ sĩ mới"** cho bài có `known_artist = false`.
- Mục đích: cho thấy hệ thống có thể giảm việc chỉ gợi ý nghệ sĩ quen. Nhóm dùng phần này để trả lời câu hỏi
  về bias dữ liệu.

### Mức 3 — thử nghiệm online (nên làm ngay sau Mức 1, trước thứ 3)

Nhóm dùng phần này để cho 10–20 bạn thử thật, so sánh chế độ Chính xác và Khám phá (slide L8: đánh giá online).
Chi tiết kỹ thuật ở cuối [API.md](API.md).

- **Nút 👍 / 👎** trên mỗi bài gợi ý. Bấm thì gọi `POST /api/feedback` với `request_id`, `song_id`,
  `action` (`like` / `dislike`), và `list` nếu có. Bấm rồi thì làm mờ nút để không bấm lại.
- **Chế độ thử nghiệm:** một công tắc ẩn hoặc một đường dẫn riêng, ví dụ `?test=1`. Khi bật:
  - đầu buổi hỏi **mã người thử** (ví dụ `nguoi-thu-03`), gửi kèm mọi `feedback` trong trường `tester`;
  - gọi `/api/recommend` với `mode = "interleave"`. Server tự trộn hai danh sách, app **không** cần tự trộn;
  - hiển thị danh sách như bình thường. **Không** hiện trường `list`, **không** hiện nhãn "Nghệ sĩ mới",
    và ẩn công tắc Chính xác / Khám phá, để người thử không biết bài nào từ chế độ nào.
- Người thử chọn một user mẫu hoặc điền form user mới, nghe vài bài, rồi bấm 👍 / 👎 cho các bài gợi ý.

### Không cần

Ảnh bìa, link nghe nhạc (dữ liệu không có), đăng nhập, lưu tài khoản, giao diện điện thoại.

## 4. Kịch bản demo (khoảng 3 phút), app cần làm được đúng các bước này

1. Mở Màn 1, chọn một user. Nói nhanh lịch sử nghe: họ hay nghe nghệ sĩ nào.
2. Xem gợi ý đầu phiên kèm lý do.
3. Bấm "Nghe" 1 bài, rồi bài thứ 2, thứ 3. Danh sách đổi sau mỗi bài, lý do chuyển sang dạng "vừa nghe ... trong phiên".
4. Bật "Khám phá": danh sách chuyển sang nghệ sĩ mới.
5. Sang Màn 2: chọn 3 nghệ sĩ, nhận gợi ý, "nghe" 1 bài, gợi ý đổi.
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
| **Tối thứ 3, 8/12** | **Chốt code**: sau mốc này chỉ sửa lỗi |
| Thứ 4, 9/12 | Tổng duyệt trên laptop trình bày; chụp ảnh màn hình cho báo cáo |

## 7. Khi xong, gửi lại

- Mã nguồn app và lệnh chạy (ví dụ `npm install && npm run dev`).
- 4–5 ảnh chụp màn hình: Màn 1 đầu phiên, Màn 1 sau 3 bài, chế độ Khám phá, Màn 2, chế độ thử nghiệm.
- Danh sách thư viện đã dùng. Báo cáo bắt buộc phải liệt kê phần dùng lại của người khác.

Có thắc mắc về API hoặc dữ liệu: hỏi Thành.
