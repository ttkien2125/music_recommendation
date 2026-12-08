**Chia dữ liệu.** Các phiên được xếp theo thời điểm bắt đầu và gán trọn vào một phần theo hai mốc chung
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train gồm 294.971 phiên kết thúc trước T1, validation
63.194 phiên giữa hai mốc, tập kiểm tra 63.210 phiên bắt đầu từ T2; 21 phiên vắt qua mốc bị loại. Tham số
được chọn riêng cho từng kịch bản theo NDCG@10 trên validation, với mô hình học trên train (Phụ lục A). Sau khi
cố định tham số, mô hình học lại trên train + validation và chấm tập kiểm tra đúng một lần.

**Truy vấn và ứng viên.** Mỗi người dùng có lịch sử cho một truy vấn ở A và một ở B: phiên đầu tiên của họ
trong đoạn đánh giá có ít nhất một đáp án (Phụ lục D.1). Mọi mô hình xếp hạng toàn bộ 382.727 bài của kho trừ
các bài người dùng đã nghe. Mỗi truy vấn chỉ có vài đáp án giữa hàng trăm nghìn ứng viên nên NDCG@10 có giá
trị tuyệt đối nhỏ; các con số chỉ nên so sánh giữa các mô hình trong cùng kịch bản.

**Độ đo.** Recall@10 và NDCG@10 tính trên từng truy vấn rồi lấy trung bình, IDCG tính trên toàn bộ đáp án;
HitRate@10, MRR@10 và catalog coverage là độ đo phụ. KTC 95% được ước lượng bằng bootstrap theo người dùng.

**Chống rò rỉ dữ liệu.** Ma trận ALS, độ phổ biến, đồng xuất hiện, chuyển tiếp Markov và giờ địa phương chỉ
tính từ dữ liệu học trước mốc của chế độ tương ứng, còn lịch sử của truy vấn chỉ gồm lượt nghe trước thời điểm
gợi ý. Các quy tắc này được kiểm tra bằng kiểm thử tự động (Phụ lục B, D.2).

**Kịch bản C** tái hiện protocol của Kandagatla et al. (arXiv:2606.00125) để so sánh với Bảng 5 của bài báo
trên cùng dữ liệu và cùng độ đo: mốc kiểm tra là phân vị 90% thời điểm lượt nghe (26/01/2009), validation gồm
81 người dùng chọn ngẫu nhiên. Bài báo không nêu vị trí cần đoán và tập ứng viên, nên phương án chính là đoán
lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất, kèm phương án toàn kho và đoán mọi vị trí (Phụ lục D.3).
Top-50K được tính từ dữ liệu học thay vì toàn bộ nhật ký để tránh rò rỉ; cùng với khác biệt nhỏ về số người
dùng, so sánh với Bảng 5 vì vậy là gần đúng chứ không phải tái hiện chính xác.
