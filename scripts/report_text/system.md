## Kiến trúc

```
[App web (thành viên nhóm)]  --HTTP/JSON-->  [API Python: http://localhost:8000/api]
                                               ├─ scripts/app/api_server.py   (máy chủ HTTP, thư viện chuẩn)
                                               ├─ scripts/app/recommender.py  (bộ gợi ý, cache/app_model.pkl)
                                               └─ scripts/app/new_catalog.py  (kho bài mới + kệ)
                                                    └── Deezer API: link nghe thử 30 giây khi bấm ▶
```

- Chạy trên một máy (laptop trình bày), không triển khai lên máy chủ.
- Hợp đồng API cố định trong `docs/app/API.md`. Có máy chủ giả `scripts/app/mock_server.py` (chỉ cần Python,
  dữ liệu thật nhưng gợi ý bằng luật đơn giản) để phần giao diện làm song song với phần mô hình.

## Chức năng

| Chức năng | Cách dùng | API |
| --- | --- | --- |
| Chọn user mẫu | Chọn 1 trong 8 user (từ nghe ít đến nghe nhiều), xem số lượt nghe, nghệ sĩ hay nghe, lịch sử gần đây | `GET /users`, `GET /users/{id}/history` |
| Gợi ý đầu phiên | Mở trang user: 10 bài mới kèm lý do | `POST /recommend` với `session: []` |
| Gợi ý theo phiên | Bấm "Nghe" một bài gợi ý hoặc tìm bài bất kỳ; danh sách đổi ngay sau mỗi bài (tối đa 9 bài); "Bắt đầu phiên mới" để xoá phiên | `POST /recommend` với `session` = các bài đã nghe; `GET /songs?q=` |
| User mới | Chọn nghệ sĩ (tìm hoặc chọn từ lưới nghệ sĩ phổ biến) và bài yêu thích, nhận gợi ý, rồi nghe tiếp như trên | `GET /artists?q=`, `POST /recommend` với `seeds` |
| Chính xác / Cân bằng / Khám phá | Công tắc ba nấc: 10 bài của mô hình chính, 7 + 3 hoặc 2 + 8 (chỗ cuối cho nghệ sĩ chưa biết, chọn theo nghệ sĩ tương tự) | `mode = accurate / balanced / explore` |
| Thử nghiệm online | Đường dẫn `?test=1`: mở link chung, bấm "Bắt đầu" thì server cấp mã ẩn danh (tester_01, …) chỉ để phân biệt người thử; mỗi danh sách 10 bài = 5 mô hình chính + 2 nghệ sĩ mới + 3 kho mới, xáo thứ tự, ẩn nguồn bài và lý do; chấm ♥/⊘ đủ 10 bài rồi bấm + sang vòng mới (5–10 vòng) | `POST /register`, `mode = pilot`, `POST /feedback`, `POST /listen` |
| Kệ "Bài mới phát hành" | 5 bài gần đây từ kho mới dưới 10 gợi ý chính, cập nhật sau mỗi bài; trộn ẩn theo gu / phổ biến. Chỉ khi dùng bình thường (buổi thử đã có 3 bài kho mới trong danh sách) | trường `shelf` của `POST /recommend` |
| Nghe thử | Nút ▶ trên mọi bài: đoạn 30 giây của Deezer, không có thì link YouTube | `GET /preview/{song_id}` |
| Tìm cả hai kho | Ô tìm bài/nghệ sĩ tìm trong kho 2005–2009 và kho mới, không cần gõ dấu | `GET /songs?q=`, `GET /artists?q=` |

Phản hồi ♥/⊘, sự kiện nghe và mọi danh sách đã hiển thị được ghi vào `md/results/online_feedback.jsonl`,
`online_listen.jsonl`, `online_impressions.jsonl` và phân tích bằng `scripts/app/interleave_report.py`
(mục 5.13). App không tải hay lưu file nhạc: nhạc phát trực tiếp từ máy chủ Deezer.

## Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho app một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm benchmark
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
```

Giao diện: xem `frontend/README` (lệnh chạy do thành viên làm giao diện cung cấp).

## Minh họa

*(Ảnh chụp màn hình: đầu phiên, sau 3 bài, chế độ khám phá, user mới, chế độ thử nghiệm — bổ sung khi
ghép giao diện với API thật.)*

Ví dụ thật từ API: user nghe *Karma Police* (Radiohead) trong phiên, gợi ý đứng đầu là *Fitter Happier*, kèm
lý do "Thường được nghe ngay sau “Karma Police” (173 lần)". Đây đúng là bài kế tiếp trong album *OK
Computer*: hệ thống học được thói quen nghe theo album (mục 2.4).
