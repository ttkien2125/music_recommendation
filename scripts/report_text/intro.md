## Bối cảnh

Người dùng dịch vụ nghe nhạc trực tuyến thường chỉ nghe một phần rất nhỏ của kho bài hát, và phần lớn là nghe lại
các bài quen thuộc: trong bộ dữ liệu của nhóm, 59,56% lượt nghe là nghe lại. Vì vậy, giá trị chính của hệ gợi ý là
giúp người dùng tìm được những **bài chưa từng nghe** nhưng vẫn phù hợp với sở thích. Bài toán này khó vì ba lý do.
Thứ nhất, dữ liệu chỉ có phản hồi ngầm dưới dạng lượt nghe. Thứ hai, lượt nghe tập trung vào số ít bài phổ biến,
trong khi phần lớn kho bài nằm ở long tail, nơi lọc cộng tác thiếu dữ liệu. Thứ ba, sở thích thay đổi theo thời gian
và theo từng phiên nghe.

Nhóm sử dụng bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM, gồm lịch sử nghe của 814 người dùng trong giai đoạn
2005–2009. Kết quả của một nghiên cứu gần đây [1], sử dụng mô hình ngôn ngữ lớn đa phương thức để dự
đoán bài nghe tiếp theo trên cùng bộ dữ liệu, được dùng làm một mốc so sánh.

## Bài toán

Với một người dùng ở đầu hoặc giữa một phiên nghe, hệ thống trả về 10 bài người dùng chưa từng nghe, xếp hạng theo
khả năng được nghe trong phiên đó, và cập nhật danh sách sau mỗi bài người dùng nghe. Với người dùng mới chưa có lịch
sử, hệ thống gợi ý dựa trên một vài nghệ sĩ hoặc bài hát do họ tự chọn.

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng gồm bài, nghệ sĩ, thời điểm và các bài đã nghe trong phiên hiện tại; hoặc các nghệ sĩ, bài hát do người dùng mới chọn |
| Đầu ra | 10 bài người dùng chưa nghe, đã được xếp hạng, mỗi bài kèm lý do gợi ý |

**Ràng buộc.**

- Chỉ dùng phản hồi ngầm. Dữ liệu được chia theo thời gian, chỉ dùng dữ liệu quá khứ để dự đoán tương lai.
- Tập ứng viên là toàn bộ kho 382.727 bài, trừ các bài người dùng đã nghe.
- Mỗi yêu cầu gợi ý được trả lời trong vòng dưới 0,1 giây.

## Phạm vi và đóng góp

- Phân tích dữ liệu, bias của dữ liệu và các nguồn tín hiệu cho lọc cộng tác: dữ liệu mới, nghệ sĩ, phiên, thứ
  tự nghe, độ mới, giờ nghe, nội dung, thể loại (chương 2).
- Xây dựng mô hình lai có trọng số gồm Implicit ALS với time-decay và ngữ cảnh khung giờ, ưa thích nghệ sĩ,
  ItemKNN theo phiên, xích Markov bậc 1, nghệ sĩ tương tự và thể loại từ Deezer, kết hợp huấn luyện lại với dữ liệu
  mới (chương 3).
- Đánh giá offline theo ba kịch bản, so sánh với các baseline và với nghiên cứu nêu trên; thử nghiệm với người dùng
  thực (chương 4).
- Xây dựng ứng dụng web gợi ý theo thời gian thực với ba chế độ: chính xác, cân bằng và khám phá (chương 5).
