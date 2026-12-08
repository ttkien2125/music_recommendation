## Bối cảnh

Các dịch vụ nghe nhạc trực tuyến có kho hàng trăm nghìn đến hàng chục triệu bài, nhưng mỗi người dùng chỉ nghe
một phần rất nhỏ và phần lớn thời gian là nghe lại bài quen: trong bộ dữ liệu của nhóm, 59,56% lượt nghe là nghe
lại. Giá trị chính của hệ gợi ý vì vậy nằm ở việc giúp người dùng tìm được **bài chưa từng nghe** mà vẫn phù hợp
với sở thích. Bài toán này khó vì ba lý do. Thứ nhất, dữ liệu chỉ có phản hồi ngầm là lượt nghe, không có đánh
giá sao hay phản hồi âm. Thứ hai, lượt nghe tập trung vào số ít bài phổ biến trong khi phần lớn kho nằm ở đuôi
dài, nên lọc cộng tác thiếu dữ liệu cho chính những bài người dùng chưa biết. Thứ ba, sở thích thay đổi theo
thời gian và theo từng phiên nghe, nên gợi ý cần phản ánh cả lịch sử dài hạn lẫn ngữ cảnh hiện tại.

Nhóm sử dụng bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM, gồm lịch sử nghe của 814 người dùng trong giai đoạn
2005–2009. Trên bộ dữ liệu này, một nghiên cứu gần đây dùng mô hình ngôn ngữ lớn đa phương thức để dự đoán bài
nghe tiếp theo trong phiên (arXiv:2606.00125); kết quả của nghiên cứu đó được dùng làm một mốc so sánh.

## Bài toán

Cho một người dùng tại thời điểm bắt đầu hoặc giữa một phiên nghe, hệ thống trả về danh sách 10 bài người dùng
chưa từng nghe, xếp theo khả năng người dùng sẽ nghe trong phiên đó. Danh sách được cập nhật sau mỗi bài người
dùng nghe. Người dùng mới chưa có lịch sử được gợi ý từ vài nghệ sĩ hoặc bài họ tự chọn.

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng gồm bài, nghệ sĩ, thời điểm; các bài đã nghe trong phiên hiện tại; hoặc các nghệ sĩ, bài do người dùng mới chọn |
| Đầu ra | 10 bài người dùng chưa nghe, đã xếp hạng, mỗi bài kèm lý do gợi ý |

**Ràng buộc.**

- Chỉ dùng phản hồi ngầm.
- Chỉ dùng dữ liệu quá khứ để dự đoán tương lai; dữ liệu được chia theo thời gian.
- Ứng viên là toàn bộ kho 382.727 bài, trừ các bài người dùng đã nghe; không loại bài ít người nghe.
- Mỗi yêu cầu gợi ý được trả lời dưới 0,1 giây để có thể cập nhật sau từng bài.

## Phạm vi và đóng góp

- Phân tích dữ liệu, các hạn chế và bias của dữ liệu, và các nguồn tín hiệu có thể khai thác cho lọc cộng tác:
  dữ liệu mới, nghệ sĩ, phiên, thứ tự nghe, độ mới, giờ nghe, nội dung, thể loại (chương 2).
- Một mô hình lai có trọng số gồm Implicit ALS, ưa thích nghệ sĩ theo ngữ cảnh, ItemKNN theo phiên, xích Markov
  bậc 1 và huấn luyện lại với dữ liệu mới; phiên bản v2 bổ sung nghệ sĩ tương tự và thể loại từ Deezer
  (chương 3).
- Đánh giá offline theo ba kịch bản, so sánh với các baseline và với kết quả của nghiên cứu nêu trên; đánh giá
  online với người dùng thực (chương 4).
- Một ứng dụng web gợi ý theo thời gian thực với ba chế độ chính xác, cân bằng và khám phá (chương 5).
