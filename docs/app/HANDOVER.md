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
- **Từ thứ 2, 07/12:** có API thật, cùng địa chỉ và định dạng. Bạn chỉ cần tắt server giả, bật API thật.

### Chạy server giả

Chỉ cần Python 3.9 trở lên, không cài thêm gì. Từ thư mục gốc của repo:

```
python scripts/app/mock_server.py
```

Mở `http://localhost:8000/api/health`, thấy `{"status": "ok", "backend": "mock"}` là chạy được.
Cổng 8000 bị chiếm thì thêm `--port 8001`.

Nếu bạn không có repo, chỉ cần 2 thứ: file `scripts/app/mock_server.py` và thư mục `docs/app/mock/`, giữ đúng
cấu trúc thư mục.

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
- Phiên tối đa 9 bài.

**Màn 2. User mới**
- Form chọn nghệ sĩ: ô tìm (`GET /api/artists?q=`), mặc định hiện lưới các nghệ sĩ phổ biến; có thể chọn thêm bài.
- Khuyến khích chọn ít nhất 3. Gọi `/api/recommend` với `seeds`.
- Sau đó dùng y như Màn 1: có nút "Nghe" và phiên đang nghe (gửi `seeds` kèm `session`).

### Mức 2 — nên có

- **Công tắc "Chính xác / Khám phá"** ở cả hai màn, đổi `mode` giữa `accurate` và `explore`.
- Gắn nhãn **"Nghệ sĩ mới"** cho bài có `known_artist = false`.
- Mục đích: cho thấy hệ thống có thể giảm việc chỉ gợi ý nghệ sĩ quen. Nhóm dùng phần này để trả lời câu hỏi
  về bias dữ liệu.

### Mức 3 — làm nếu còn thời gian

- Nút 👍 / 👎 trên mỗi bài, gọi `POST /api/feedback`. Phần trộn hai danh sách để so sánh sẽ bàn sau, đừng làm trước.

### Không cần

Ảnh bìa, link nghe nhạc (dữ liệu không có), đăng nhập, lưu tài khoản, giao diện điện thoại.

## 4. Kịch bản demo (khoảng 3 phút), app cần làm được đúng các bước này

1. Mở Màn 1, chọn một user. Nói nhanh lịch sử nghe: họ hay nghe nghệ sĩ nào.
2. Xem gợi ý đầu phiên kèm lý do.
3. Bấm "Nghe" 1 bài, rồi bài thứ 2, thứ 3. Danh sách đổi sau mỗi bài, lý do chuyển sang dạng "vừa nghe ... trong phiên".
4. Bật "Khám phá": danh sách chuyển sang nghệ sĩ mới.
5. Sang Màn 2: chọn 3 nghệ sĩ, nhận gợi ý, "nghe" 1 bài, gợi ý đổi.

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
| Thứ 2, 7/12 | Nhận API thật và hướng dẫn chạy; đổi sang API thật; làm Mức 2 |
| **Tối thứ 3, 8/12** | **Chốt code**: sau mốc này chỉ sửa lỗi |
| Thứ 4, 9/12 | Tổng duyệt trên laptop trình bày; chụp ảnh màn hình cho báo cáo |

## 7. Khi xong, gửi lại

- Mã nguồn app và lệnh chạy (ví dụ `npm install && npm run dev`).
- 4–5 ảnh chụp màn hình: Màn 1 đầu phiên, Màn 1 sau 3 bài, chế độ Khám phá, Màn 2.
- Danh sách thư viện đã dùng. Báo cáo bắt buộc phải liệt kê phần dùng lại của người khác.

Có thắc mắc về API hoặc dữ liệu: hỏi Thành.
