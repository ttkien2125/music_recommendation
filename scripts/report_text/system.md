## Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

Hệ thống chạy trên một máy tính. Ứng dụng web gửi các bài người dùng đã chọn và đã nghe, API trả về 10 bài kèm
lý do. Ứng dụng không lưu tệp nhạc; đoạn nghe thử được phát trực tiếp từ máy chủ Deezer.

## Chức năng và cách sử dụng

**Cách sử dụng từ phía người dùng.**

1. **Mở ứng dụng và chọn gu:** chọn nghệ sĩ yêu thích bằng ô tìm, không cần gõ dấu, hoặc từ lưới nghệ sĩ phổ
   biến; sau đó chọn bài yêu thích trong các bài nổi bật của nghệ sĩ đã chọn hoặc tìm bài bất kỳ.
2. **Nhận gợi ý đầu phiên:** 10 bài người dùng chưa nghe, mỗi bài kèm lý do; bài của nghệ sĩ người dùng chưa
   biết có nhãn "Nghệ sĩ mới".
3. **Phản hồi trên từng bài:** ▶ nghe thử 30 giây, hoặc mở đường dẫn YouTube khi Deezer không có đoạn nghe thử;
   ♥ / ⊘ để chấm bài, bài bị ⊘ không được gợi ý lại; **+** để đưa bài vào "Phiên đang nghe".
4. **Gợi ý cập nhật theo phiên:** sau mỗi bài được đưa vào phiên, danh sách 10 bài được tính lại ngay và lý do
   chuyển sang các bài vừa nghe trong phiên. Ô tìm bài đưa được bài bất kỳ vào phiên; nút "Bắt đầu phiên mới"
   xoá phiên.
5. **Đổi chế độ:** công tắc Chính xác / Cân bằng / Khám phá dành lần lượt 0, 3 và 8 chỗ cuối danh sách cho
   nghệ sĩ người dùng chưa biết; mặc định là Cân bằng (mục 5.4).
6. **Khối "Bài mới phát hành":** 5 bài phát hành gần đây từ kho mới, nằm dưới danh sách chính, cập nhật sau mỗi
   bài, có cùng các nút ▶, ♥ / ⊘, + (mục 5.5).

Phản hồi ♥ / ⊘, sự kiện nghe và mọi danh sách đã hiển thị được ghi vào nhật ký; chế độ thử nghiệm với người
dùng được mô tả ở mục 4.7.

**Gợi ý trực tuyến.** API dùng đúng công thức chấm điểm của mục 3.6.

- **Không huấn luyện lại:** mô hình được học một lần trên toàn bộ nhật ký, khoảng 30 giây; khi người dùng nghe
  thêm bài, chỉ vector người dùng được cập nhật bằng fold-in. Thời gian trả lời 0,03–0,08 giây.
- **Kiểm tra tương đương:** trên 40 truy vấn validation cho mỗi trường hợp A, B, Acold, Bcold, có và không có nghệ sĩ tương tự và thể loại,
  top-10 của API trùng hoàn toàn với bộ đánh giá offline; chênh lệch điểm ≤ 7,6·10⁻⁶.
- **Tham số:** bộ A khi phiên rỗng, bộ B từ bài đầu tiên, Acold / Bcold cho người dùng mới; phiên là 9 bài gần
  nhất.
- **Người dùng mới:** bài đã chọn lặp `w_song` lần cùng 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch
  sử giả, được fold-in vào ALS.
- **Lý do gợi ý** lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ Markov: "thường được nghe ngay sau *X*, n
  lần"; nghệ sĩ: "bạn đã nghe n lượt của *X*"; ALS: "người có gu giống bạn hay nghe bài này".

## Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```
