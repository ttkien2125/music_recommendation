## Đối chiếu với bài giảng

| Bài giảng | Kỹ thuật | Trong hệ thống của nhóm |
| --- | --- | --- |
| L2–L3 Lọc cộng tác | Phân tích ma trận cho phản hồi ngầm (Weighted ALS); fold-in người dùng mới | **Implicit ALS** (Hu, Koren & Volinsky 2008) làm nền; fold-in để cập nhật vector người dùng theo phiên gần nhất, khung giờ, và cho người dùng mới |
| L4 Gợi ý dựa trên nội dung | Hồ sơ người dùng theo thuộc tính của bài | **Ưa thích nghệ sĩ**: hồ sơ người dùng là phân bố nghệ sĩ trong lịch sử, phiên gần nhất và phiên hiện tại. Nội dung audio, lời bài hát (D6) chỉ được thống kê (chương 3): phủ 13% số bài và có dấu hiệu rò rỉ, nên không dùng |
| L5 Gợi ý dựa trên tri thức | Hỏi trực tiếp nhu cầu, sở thích | Biểu mẫu cho người dùng mới: chọn nghệ sĩ/bài yêu thích, chuyển thành lịch sử giả rồi fold-in (4.4) |
| L6 Gợi ý dựa trên phiên | Item-to-item similarity trên phiên; xác suất có điều kiện theo thứ tự | **ItemKNN-phiên** (cosine đồng xuất hiện trong phiên, 100 láng giềng mỗi bài); **Markov chuyển tiếp** (đếm bài *i* nghe ngay sau bài *j*) |
| L7 Kết hợp các kỹ thuật | Lai song song có trọng số; lai chuyển dịch; lai kết hợp ở giao diện | Tổng có trọng số các thành phần trên (4.2); đổi bộ trọng số theo số bài trong phiên (4.3); trộn danh sách chính xác/khám phá trên giao diện (4.3) |
| L8 Đánh giá | Offline, online, bias | Chương 5 và 6 |
| L6, L9–L10 Học sâu (RNN, SASRec, học tương phản) | Mô hình chuỗi nơ-ron | Chưa dùng; lý do và hướng tiếp ở chương 10 |

Nguyên tắc lựa chọn: một thành phần chỉ được thêm khi số đo trên dữ liệu (chương 3) cho thấy có tín hiệu,
và chỉ được giữ khi làm tăng NDCG@10 trên validation (Phụ lục A). Nhờ vậy, mô hình gồm các thành phần đơn
giản, mỗi thành phần đều giải thích được và có thể dùng làm lý do gợi ý.

Nhóm chưa dùng học sâu vì ở giữa phiên, các thành phần đếm (ItemKNN, Markov) đã nắm được quy luật mạnh nhất
là thứ tự album; các nghiên cứu so sánh cho thấy baseline đơn giản được tinh chỉnh tốt thường ngang bằng
hoặc tốt hơn mạng nơ-ron trong gợi ý theo phiên (mục 6.9). Nhóm ưu tiên đánh giá kỹ mô hình hiện có thay vì
thêm mô hình khi chưa chỉ ra được lỗ hổng cụ thể mà mô hình mới sẽ lấp.
