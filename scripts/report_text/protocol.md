**Chia dữ liệu.** Các phiên được xếp theo thời điểm bắt đầu và gán trọn vào một phần theo hai mốc
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train 294.971 phiên, validation 63.194, tập kiểm tra
63.210, bỏ 21 phiên vắt qua mốc. Tham số mỗi kịch bản được chọn theo NDCG@10 trên validation (Phụ lục
A); sau đó mô hình học lại trên train + validation và chấm tập kiểm tra đúng một lần. Mọi thống kê chỉ tính từ
dữ liệu học trước mốc; các quy tắc chống rò rỉ được kiểm thử tự động (Phụ lục D.2).

**Truy vấn và độ đo.** Mỗi người dùng có một truy vấn ở A và một ở B: phiên đầu tiên trong đoạn đánh giá có ít
nhất một đáp án (Phụ lục D.1). Recall@10 và NDCG@10 lấy trung bình theo truy vấn, IDCG trên toàn bộ đáp án;
HitRate@10, MRR@10 và catalog coverage là độ đo phụ; KTC 95% bootstrap theo người dùng. Mỗi truy vấn chỉ có vài
đáp án giữa hàng trăm nghìn ứng viên nên NDCG@10 nhỏ và chỉ nên so trong cùng kịch bản.

**Kịch bản C** tái hiện protocol của Kandagatla et al. (arXiv:2606.00125): mốc kiểm tra là phân vị 90% thời điểm
lượt nghe (26/01/2009), validation 81 người dùng ngẫu nhiên. Bài báo không nêu vị trí cần đoán và tập ứng
viên; phương án chính đoán lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất trong dữ liệu học (Phụ lục D.3),
nên so sánh với Bảng 5 là gần đúng.
