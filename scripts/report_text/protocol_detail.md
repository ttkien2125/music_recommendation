## Định danh, truy vấn và đáp án ở kịch bản A và B

- **Định danh.** Bài = `lower(strip(artist_name)) || lower(strip(track_name))`; nghệ sĩ = `lower(strip(artist_name))`.
- **Kịch bản A.** Phiên truy vấn là phiên đầu tiên trong đoạn đánh giá có ít nhất một bài mới; thời điểm gợi ý t
  là lúc bắt đầu phiên; đáp án là các bài trong phiên chưa nghe trước t.
- **Kịch bản B.** Phiên truy vấn là phiên đầu tiên có ít nhất một đáp án của B, chọn độc lập với A; t là thời điểm
  lượt thứ 4 theo thứ tự lượt nghe; đáp án là các bài ở lượt 4–10 chưa nghe trước t và không có ở lượt 1–3.
- **Lịch sử của truy vấn** gồm mọi lượt nghe trước t, kể cả đoạn validation khi chấm tập kiểm tra, ở B thêm 3 lượt
  đầu phiên. Fold-in từ lịch sử không cập nhật vector bài nên không làm lộ đáp án.
- **Ứng viên.** Bài không có trong dữ liệu học nhận điểm −∞ ở mô hình không chấm được nó; bộ lọc bài đã nghe của
  `implicit` được tắt để mọi mô hình loại bài như nhau.
- **Long tail.** Recall@10 theo nhóm số người nghe trong dữ liệu học: 0, 1, 2–4, 5–9, ≥ 10; catalog coverage là
  số bài khác nhau được gợi ý chia cho kích thước kho.
- **Chọn tham số.** Khi bằng điểm, giữ giá trị đứng trước trong lưới; seed 42.

## Quy tắc chống rò rỉ dữ liệu

Kiểm thử tự động xác nhận: đáp án không chứa bài đã nghe trước t; lịch sử truy vấn chỉ có lượt trước t; dữ liệu
học không chứa lượt sau mốc của chế độ; độ phổ biến, đồng xuất hiện và giờ địa phương chỉ tính từ dữ liệu học; ở
B mô hình không thấy lượt 4–10 của phiên truy vấn; các phần cộng lại đủ 4.213.960 lượt; tập kiểm tra không được
chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.

## Protocol của kịch bản C

Theo Kandagatla et al., arXiv:2606.00125, mục 3.1, 4, 5.1 và Bảng 5; cách chia độc lập với T1 và T2.

- **Chia dữ liệu:** phiên bắt đầu từ T_C, phân vị 90% thời điểm các lượt nghe, thuộc tập kiểm tra; validation là
  các phiên sau phân vị 90% riêng của 81 người dùng ngẫu nhiên, seed 42, và kết thúc trước T_C; phiên vắt qua mốc
  bị loại. Mô hình học trên mọi lượt trước T_C, trừ phiên validation khi chọn tham số.
- **Độ đo:** Recall@K và NDCG@K, K ∈ {5, 10, 20}; đáp án ngoài danh sách xếp hạng tính là trượt.

| Điểm bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | Lượt cuối: biết lượt 1–9, đoán lượt 10 | Mọi vị trí 2–10 |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

Tham số được chọn theo NDCG@10 trên validation C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
Khác biệt với bài báo: tập kiểm tra có 665 người dùng so với 638, validation khác rỗng 78 so với 60, và Top-50K của bài báo được chọn trên toàn bộ nhật ký.
