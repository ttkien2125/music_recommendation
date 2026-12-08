*Chia dữ liệu.* Các phiên được sắp theo thời điểm bắt đầu và được gán trọn vẹn vào một phần theo hai mốc
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train gồm 294.971 phiên, validation 63.194 phiên, tập
kiểm tra 63.210 phiên; 21 phiên cắt ngang mốc bị loại. Tham số của mỗi kịch bản được chọn theo NDCG@10 trên
validation (Phụ lục A); sau đó mô hình được huấn luyện lại trên train + validation và chấm trên tập kiểm tra đúng
một lần. Mọi thống kê chỉ được tính từ dữ liệu học trước mốc, và các quy tắc chống rò rỉ dữ liệu được kiểm thử tự
động (Phụ lục D.2).

![Chia dữ liệu theo thời gian và quy trình đánh giá](results/figures/flow_split.png)

*Truy vấn và độ đo.* Mỗi người dùng có một truy vấn ở kịch bản A và một truy vấn ở kịch bản B, ứng với phiên đầu
tiên trong đoạn đánh giá có ít nhất một đáp án (Phụ lục D.1). Độ đo chính là Recall@10 và NDCG@10, lấy trung bình
theo truy vấn, với IDCG tính trên toàn bộ đáp án; HitRate@10, MRR@10 và catalog coverage là độ đo phụ. KTC 95% được
ước lượng bằng bootstrap theo người dùng. Do mỗi truy vấn chỉ có vài đáp án giữa hàng trăm nghìn ứng viên, NDCG@10
có giá trị nhỏ và chỉ nên so sánh trong cùng một kịch bản.

*Kịch bản C* tái hiện protocol của Kandagatla và cộng sự [1]: mốc kiểm tra là phân vị 90% thời điểm
các lượt nghe (26/01/2009), validation gồm 81 người dùng chọn ngẫu nhiên. Bài báo không nêu rõ vị trí cần dự đoán
và tập ứng viên; phương án chính của nhóm dự đoán lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất trong dữ
liệu học (Phụ lục D.3), nên phép so sánh với Bảng 5 của bài báo chỉ mang tính gần đúng.
