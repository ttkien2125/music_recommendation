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

1. **Khai báo sở thích:** người dùng chọn nghệ sĩ yêu thích qua ô tìm kiếm hỗ trợ gõ không dấu hoặc từ lưới nghệ
   sĩ phổ biến, sau đó chọn bài hát yêu thích.
2. **Gợi ý đầu phiên:** hệ thống đề xuất 10 bài người dùng chưa nghe, kèm lý do gợi ý. Bài của nghệ sĩ người dùng
   chưa biết được gắn nhãn "Nghệ sĩ mới".
3. **Phản hồi:** nút ▶ phát đoạn nghe thử 30 giây, hoặc mở YouTube khi Deezer không có đoạn nghe thử. Nút ♥ / ⊘
   dùng để đánh giá bài, và bài bị ⊘ không được gợi ý lại. Nút **+** đưa bài vào "Phiên đang nghe".
4. **Cập nhật theo phiên:** sau mỗi bài được đưa vào phiên, danh sách gợi ý và lý do được tính lại ngay. Nút "Bắt
   đầu phiên mới" xoá phiên hiện tại.
5. **Đổi chế độ:** ba chế độ Chính xác, Cân bằng và Khám phá lần lượt dành 0, 3 và 8 vị trí cuối danh sách cho
   nghệ sĩ người dùng chưa biết; chế độ mặc định là Cân bằng (mục 5.4).
6. **Bài mới phát hành:** 5 bài phát hành gần đây lấy từ kho mới, hiển thị dưới danh sách chính và được cập nhật sau
   mỗi bài (mục 5.5).

![Bước chọn bài yêu thích sau khi chọn nghệ sĩ](app_screens/chon_bai.png)

Phản hồi, sự kiện nghe và các danh sách đã hiển thị được ghi vào nhật ký (mục 4.7).

**Gợi ý trực tuyến.**

- Ứng dụng dùng cùng công thức chấm điểm ở mục 3.6. Mô hình được học một lần trên toàn bộ nhật ký, sau đó chỉ
  fold-in vector người dùng; thời gian phản hồi là 0,03–0,08 giây.
- Trên 40 truy vấn validation của mỗi tình huống, Top-10 trùng hoàn toàn với bộ đánh giá offline và độ lệch điểm
  ≤ 7,6·10⁻⁶.
- Ứng dụng dùng bộ tham số A khi phiên còn trống, bộ B từ bài đầu tiên của phiên và Acold / Bcold cho người dùng
  mới; phiên gồm 9 bài gần nhất.
- Với người dùng mới, các bài đã chọn cùng 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch sử giả để fold-in.
- Lý do gợi ý được lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ "thường được nghe ngay sau *X*".

## Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra điểm trùng với bộ đánh giá offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```
