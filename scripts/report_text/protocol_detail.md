## Định danh, truy vấn và đáp án ở kịch bản A và B

- **Định danh.** Khóa của bài là `lower(strip(artist_name)) || lower(strip(track_name))`; khóa của nghệ sĩ là
  `lower(strip(artist_name))`.
- **Kịch bản A.** Phiên truy vấn là phiên đầu tiên trong đoạn đánh giá có ít nhất một bài mới. Thời điểm gợi ý t
  là lúc bắt đầu phiên, và đáp án là các bài trong phiên mà người dùng chưa nghe trước t.
- **Kịch bản B.** Phiên truy vấn là phiên đầu tiên có ít nhất một đáp án theo định nghĩa của B, được chọn độc lập
  với A. Thời điểm t là thời điểm của lượt nghe thứ 4 trong phiên; đáp án là các bài ở lượt 4–10 mà người dùng chưa
  nghe trước t và không xuất hiện ở lượt 1–3.
- **Lịch sử của truy vấn** gồm mọi lượt nghe trước t, kể cả đoạn validation khi chấm tập kiểm tra; ở B, lịch sử có
  thêm 3 lượt đầu phiên. Fold-in từ lịch sử không cập nhật vector bài nên không làm lộ đáp án.
- **Ứng viên.** Bài không có trong dữ liệu học nhận điểm −∞ ở các mô hình không chấm điểm được bài đó; bộ lọc bài đã
  nghe của thư viện `implicit` được tắt để mọi mô hình loại bài đã nghe theo cùng một cách.
- **Long tail.** Recall@10 được tính theo nhóm số người nghe trong dữ liệu học: 0, 1, 2–4, 5–9, ≥ 10. Catalog
  coverage là số bài khác nhau được gợi ý chia cho kích thước kho.
- **Chọn tham số.** Khi hai cấu hình bằng điểm, giá trị đứng trước trong lưới được giữ lại; seed ngẫu nhiên là 42.

## Quy tắc chống rò rỉ dữ liệu

Các kiểm thử tự động xác nhận rằng: đáp án không chứa bài đã nghe trước t; lịch sử truy vấn chỉ gồm các lượt trước
t; dữ liệu học không chứa lượt nghe sau mốc tương ứng; độ phổ biến, đồng xuất hiện và giờ địa phương chỉ được tính từ
dữ liệu học; ở B, mô hình không thấy lượt 4–10 của phiên truy vấn; tổng các phần bằng đúng 4.213.960 lượt; tập kiểm
tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.

## Protocol của kịch bản C

Protocol được xây dựng theo Kandagatla và cộng sự [1], mục 3.1, 4, 5.1 và Bảng 5; cách chia dữ liệu độc
lập với T1 và T2.

- **Chia dữ liệu:** các phiên bắt đầu từ T_C, tức phân vị 90% thời điểm các lượt nghe, thuộc tập kiểm tra.
  Validation gồm các phiên của 81 người dùng chọn ngẫu nhiên với seed 42, nằm sau phân vị 90% thời điểm nghe của
  chính người dùng đó và kết thúc trước T_C. Phiên cắt ngang mốc bị loại. Mô hình được huấn luyện trên mọi lượt
  trước T_C, trừ các phiên validation trong giai đoạn chọn tham số.
- **Độ đo:** Recall@K và NDCG@K với K ∈ {5, 10, 20}; đáp án nằm ngoài danh sách xếp hạng được tính là dự đoán sai.

| Chi tiết bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần dự đoán | Lượt cuối: biết lượt 1–9, dự đoán lượt 10 | Mọi vị trí 2–10 |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

Tham số được chọn theo NDCG@10 trên validation của C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
Các khác biệt so với bài báo: tập kiểm tra có 665 người dùng so với 638; validation có 78 người dùng có dữ liệu so
với 60; Top-50K của bài báo được chọn trên toàn bộ nhật ký.
