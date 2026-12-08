## Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

Hệ thống chạy trên một máy tính. Ứng dụng không lưu tệp nhạc; đoạn nghe thử được phát trực tiếp từ Deezer.

## Chức năng và cách sử dụng

1. **Chọn gu:** chọn nghệ sĩ yêu thích bằng ô tìm không cần gõ dấu hoặc từ lưới nghệ sĩ phổ biến, rồi chọn bài.
2. **Gợi ý đầu phiên:** 10 bài chưa nghe kèm lý do; bài của nghệ sĩ chưa biết có nhãn "Nghệ sĩ mới".
3. **Phản hồi:** ▶ nghe thử 30 giây hoặc mở YouTube khi Deezer không có đoạn nghe thử; ♥ / ⊘ chấm bài, bài bị ⊘
   không được gợi ý lại; **+** đưa bài vào "Phiên đang nghe".
4. **Cập nhật theo phiên:** sau mỗi bài đưa vào phiên, danh sách và lý do được tính lại ngay; "Bắt đầu phiên mới"
   xoá phiên.
5. **Đổi chế độ:** Chính xác / Cân bằng / Khám phá dành 0, 3 và 8 chỗ cuối danh sách cho nghệ sĩ chưa biết; mặc
   định là Cân bằng (mục 5.4).
6. **Bài mới phát hành:** 5 bài phát hành gần đây từ kho mới, dưới danh sách chính, cập nhật sau mỗi bài (mục 5.5).

![Bước chọn bài yêu thích sau khi chọn nghệ sĩ](app_screens/chon_bai.png)

Phản hồi, sự kiện nghe và các danh sách đã hiển thị được ghi vào nhật ký (mục 4.7).

**Gợi ý trực tuyến.**

- Cùng công thức của mục 3.6; mô hình học một lần trên toàn bộ nhật ký, sau đó chỉ fold-in vector người dùng; trả
  lời trong 0,03–0,08 giây.
- Top-10 trùng hoàn toàn với bộ đánh giá offline trên 40 truy vấn validation mỗi tình huống; điểm lệch ≤ 7,6·10⁻⁶.
- Bộ tham số A khi phiên rỗng, B từ bài đầu tiên, Acold / Bcold cho người dùng mới; phiên là 9 bài gần nhất.
- Người dùng mới: bài đã chọn và 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch sử giả để fold-in.
- Lý do gợi ý lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ "thường được nghe ngay sau *X*".

## Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```
