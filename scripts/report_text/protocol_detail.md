## Định danh, truy vấn và đáp án ở kịch bản A và B

- **Định danh.** Bài = `lower(strip(artist_name)) || lower(strip(track_name))`, tổng cộng 382.727 bài; nghệ sĩ
  = `lower(strip(artist_name))`, tổng cộng 43.405 nghệ sĩ. Không dùng `track_id`, `track_index`,
  `completion_ratio` và các cột thời lượng.
- **Người dùng đủ điều kiện** có ít nhất một lượt nghe trong dữ liệu học của chế độ tương ứng; người dùng khác
  nằm ngoài phạm vi A và B.
- **Kịch bản A.** Phiên truy vấn là phiên đầu tiên của người dùng trong đoạn đánh giá có ít nhất một bài mới.
  Thời điểm gợi ý t là lúc bắt đầu phiên. Đáp án là các bài khác nhau trong phiên mà người dùng chưa nghe
  trước t.
- **Kịch bản B.** Phiên truy vấn được chọn độc lập với A: phiên đầu tiên có ít nhất một đáp án theo định nghĩa
  của B. Phần đầu phiên là 3 lượt đầu theo thứ tự lượt nghe, không theo timestamp; t là thời điểm của lượt
  thứ 4. Đáp án là các bài khác nhau ở lượt 4–10 chưa nghe trước t; bài nghe lần đầu ở lượt 1–3 rồi nghe lại
  không phải đáp án.
- **Lịch sử của truy vấn** gồm mọi lượt nghe của người dùng trước t, kể cả đoạn validation khi chấm tập kiểm
  tra, và ở B thêm 3 lượt đầu phiên. Lịch sử dùng để loại bài đã nghe, tính vector phiên gần nhất và vector
  khung giờ bằng fold-in, và lấy bài của phiên gần nhất cho ItemKNN theo phiên. Fold-in không cập nhật vector
  bài nên không làm lộ đáp án. Khung giờ địa phương và ngày thường/cuối tuần được tính tại t.
- **Chấm điểm ứng viên.** Bài không có trong dữ liệu học nhận điểm −∞ ở mô hình không chấm được nó; Implicit
  ALS kết hợp nghệ sĩ vẫn chấm được bài này nếu nghệ sĩ có trong dữ liệu học. Bộ lọc bài đã nghe có sẵn của thư
  viện `implicit` được tắt để mọi mô hình loại bài theo cùng một cách.
- **Độ đo theo long tail.** Recall@10 theo nhóm chỉ tính trên các đáp án có số người nghe trong dữ liệu học
  thuộc nhóm 0, 1, 2–4, 5–9 hoặc ≥ 10. Catalog coverage là số bài khác nhau xuất hiện trong mọi danh sách gợi ý
  chia cho kích thước kho.
- **Chọn tham số.** Khi hai giá trị bằng điểm, giữ giá trị đứng trước trong lưới. Với B, lưới λ có thêm giá trị
  0,7 và lưới N có thêm giá trị 0, tức chỉ dùng 3 lượt đầu phiên. Mọi mô hình ngẫu nhiên dùng seed 42.

## Quy tắc chống rò rỉ dữ liệu

Các quy tắc sau được kiểm tra bằng kiểm thử tự động:

1. Đáp án không chứa bài người dùng đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm trước t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ, T1 hoặc T2.
4. Độ phổ biến, ma trận đồng xuất hiện và giờ địa phương chỉ tính từ dữ liệu học.
5. Tập kiểm tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.
6. Tổng số lượt của train, validation, tập kiểm tra và phần bị loại bằng 4.213.960.
7. Ở B, đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không thấy lượt 4–10 của phiên
   truy vấn.

## Protocol của kịch bản C

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125, mục 3.1, 4,
5.1 và Bảng 5. Cách chia của C độc lập với T1 và T2 của A và B.

| Hạng mục | Luật lấy từ bài báo |
| --- | --- |
| Bài toán | Biết lịch sử trước phiên và các lượt trước trong phiên, đoán bài kế tiếp |
| Đáp án | 1 bài ở lượt cần đoán, được phép là bài đã nghe; bài đã nghe không bị loại khỏi danh sách |
| Mốc kiểm tra | T_C = phân vị 90% thời điểm các lượt nghe; phiên bắt đầu từ T_C thuộc tập kiểm tra |
| Validation | 81 người dùng chọn ngẫu nhiên với seed 42; với mỗi người, cắt tại phân vị 90% thời điểm các lượt trước T_C của người đó; phiên sau mốc cá nhân và kết thúc trước T_C là validation |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm tập kiểm tra: học lại trên mọi lượt trước T_C |
| Độ đo | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K và NDCG@K = 1/log₂(hạng + 1) nếu trúng |

| Điểm bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | Lượt cuối: biết lượt 1–9, đoán lượt 10 | Mọi vị trí 2–10, mỗi phiên cho 9 lần đoán |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng được tính là trượt. Phiên vắt qua mốc bị loại và không dùng để học.
- Không lọc thêm người dùng hay bài; bộ dữ liệu đã được tác giả lọc với người dùng có ít nhất 1.000 lượt và bài
  có ít nhất 7 lượt.
- Mô hình chỉ thấy lịch sử và các lượt trước lượt cần đoán. Ma trận ALS, đồng xuất hiện, chuyển tiếp Markov, độ
  phổ biến và Top-50K chỉ tính từ dữ liệu học của chế độ tương ứng.
- Tham số được chọn theo NDCG@10 trên validation C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
- Khác biệt còn lại so với bài báo: tập kiểm tra có 665 người dùng so với 638 và tập validation khác rỗng có 78
  người dùng so với 60; Top-50K của bài báo được chọn trên toàn bộ nhật ký.
