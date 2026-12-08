## Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

- Hệ thống chạy trên một máy (máy tính dùng khi trình bày), không triển khai lên máy chủ.
- Giao diện lập trình (API) được đặc tả cố định từ đầu. Một máy chủ giả (chỉ cần Python, dùng dữ liệu thật
  nhưng gợi ý bằng luật đơn giản) cho phép phát triển giao diện song song với mô hình.

## Chức năng

| Chức năng | Cách dùng | API |
| --- | --- | --- |
| Chọn người dùng mẫu | Chọn 1 trong 8 người dùng (từ nghe ít đến nghe nhiều), xem số lượt nghe, nghệ sĩ hay nghe, lịch sử gần đây | `GET /users`, `GET /users/{id}/history` |
| Gợi ý đầu phiên | Mở trang người dùng: 10 bài mới kèm lý do | `POST /recommend` với `session: []` |
| Gợi ý theo phiên | Bấm "Nghe" một bài gợi ý hoặc tìm bài bất kỳ; danh sách đổi ngay sau mỗi bài (tối đa 9 bài); "Bắt đầu phiên mới" để xoá phiên | `POST /recommend` với `session` = các bài đã nghe; `GET /songs?q=` |
| Người dùng mới | Chọn nghệ sĩ (tìm hoặc chọn từ lưới nghệ sĩ phổ biến) và bài yêu thích, nhận gợi ý, rồi nghe tiếp như trên | `GET /artists?q=`, `POST /recommend` với `seeds` |
| Chính xác / Cân bằng / Khám phá | Công tắc ba nấc: 10 bài của mô hình chính, 7 + 3 hoặc 2 + 8 (chỗ cuối cho nghệ sĩ chưa biết, chọn theo nghệ sĩ tương tự) | `mode = accurate / balanced / explore` |
| Thử nghiệm online | Đường dẫn có tham số `?test=1`: người thử mở đường dẫn chung, bấm "Bắt đầu" thì máy chủ cấp mã ẩn danh (tester_01, …) chỉ để phân biệt người thử; mỗi danh sách 10 bài gồm 5 bài mô hình chính + 2 bài nghệ sĩ mới + 3 bài kho mới, xáo thứ tự, ẩn nguồn bài và lý do; người thử chấm ♥/⊘ đủ 10 bài rồi bấm + để sang vòng mới (5–10 vòng) | `POST /register`, `mode = pilot`, `POST /feedback`, `POST /listen` |
| Danh sách "Bài mới phát hành" | 5 bài phát hành gần đây từ kho mới, hiển thị dưới 10 gợi ý chính, cập nhật sau mỗi bài; trộn ẩn giữa xếp hạng theo sở thích và theo độ phổ biến. Chỉ có khi dùng bình thường (trong thử nghiệm với người dùng, mỗi danh sách đã có 3 bài kho mới) | trường `shelf` của `POST /recommend` |
| Nghe thử | Nút ▶ trên mọi bài: đoạn 30 giây của Deezer, nếu không có thì mở đường dẫn YouTube | `GET /preview/{song_id}` |
| Tìm cả hai kho | Ô tìm bài/nghệ sĩ tìm trong kho 2005–2009 và kho mới, không cần gõ dấu | `GET /songs?q=`, `GET /artists?q=` |

Phản hồi ♥/⊘, sự kiện nghe và mọi danh sách đã hiển thị được ghi vào nhật ký phản hồi, nhật ký nghe và nhật
ký hiển thị, rồi được phân tích như mô tả ở mục 5.13. Ứng dụng không tải hay lưu tệp nhạc: nhạc được phát
trực tiếp từ máy chủ Deezer.

## Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm benchmark
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
```

Lệnh chạy giao diện web được mô tả trong `frontend/README`.

## Minh họa

Ví dụ thực tế từ API: người dùng nghe *Karma Police* (Radiohead) trong phiên, gợi ý đứng đầu là *Fitter
Happier*, kèm lý do "Thường được nghe ngay sau “Karma Police” (173 lần)". Đây đúng là bài kế tiếp trong album
*OK Computer*, cho thấy hệ thống học được thói quen nghe theo album (mục 2.4).
