## Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn việc dùng mô hình phức tạp.** Ở giữa phiên (B), NDCG@10 của mô hình
   lai của nhóm gấp 2,4 lần baseline mạnh nhất với KTC 95% tách rời. Ở đầu phiên (A), chưa thể khẳng định mức cải
   thiện so với ItemKNN theo phiên vì hai KTC chồng lấn và chưa có kiểm định cặp.
2. **Theo protocol của bài báo (C), mô hình dựa trên phép đếm đơn giản vượt mô hình LLM đa phương thức** về
   NDCG@10 ở cả Top-50K lẫn toàn kho, còn về Recall@10 thì chỉ vượt trên toàn kho. Riêng xích Markov bậc 1 đã vượt
   mức 0,158 của bài báo, cho thấy lợi thế chủ yếu đến từ tín hiệu tuần tự trong dữ liệu.
3. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG@10 tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít và người dùng nghe nhiều không còn.
4. **Bias trong dữ liệu có tác động hai mặt.** Mô hình học được quy luật nghe theo album và vẫn dẫn đầu sau khi
   hiệu chỉnh popularity bias bằng IPS. Tuy nhiên, việc tối ưu offline khiến gợi ý bó hẹp trong các nghệ sĩ người
   dùng đã quen, vì vậy nhóm bổ sung chế độ khám phá và tiến hành thử nghiệm với người dùng.
5. **Tri thức nội dung hỗ trợ người dùng mới, còn giới hạn lớn nhất là dữ liệu đã cũ.** Trong 43 người thử, ở
   những người không có nghệ sĩ nào trong kho, bài hát hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần
   trăm. Giả thuyết H1, so sánh mô hình chính với nghệ sĩ mới, chưa đủ bằng chứng: KTC 95% −18,8 … 5,8 điểm %,
   p = 0,320.

## Giới hạn

- Kịch bản A và B chỉ có một truy vấn cho mỗi người dùng, tổng cộng khoảng 650 truy vấn, nên KTC còn rộng; gợi ý
  đầu phiên vẫn khó, HitRate chỉ khoảng 4%.
- Giờ địa phương chỉ là ước lượng. Những bài thuộc nghệ sĩ chưa có ai nghe gần như không thể được gợi ý.
- Bản tái hiện protocol của bài báo chưa trùng khớp hoàn toàn về số người dùng và cách chọn Top-50K. IPS xấp xỉ
  xác suất bài được nhìn thấy bằng độ phổ biến.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình trước đó đã được chấm trên tập kiểm tra. Tham số chỉ được
  chọn trên validation và chỉ chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Quan hệ nghệ sĩ và thể loại của Deezer là dữ liệu hiện nay, có thể đã hình thành sau năm 2009.
- Đánh giá người dùng mới offline chỉ là mô phỏng, với lựa chọn ban đầu lấy từ phần lịch sử bị ẩn.
- Thử nghiệm với người dùng chỉ cho tín hiệu sơ bộ: 43 người thử, trong đó 18 người được dùng cho H1, mỗi người
  thử một lần; kho bài mới còn lệch về nhạc Pháp.

## Hướng phát triển

1. **Cải thiện xếp hạng cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen của người dùng và học dần
   vector bài mới bằng fold-in phía bài.
2. **Mô hình chuỗi** như SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; dùng đặc
   trưng audio và lời bài hát cho các bài ít hoặc chưa có người nghe.
3. **Đánh giá online dài hạn hơn:** mở rộng số người thử, đo thời gian nghe và việc quay lại; dùng multi-armed
   bandit để điều chỉnh mức khám phá cho từng người.
4. **Tránh gợi ý lại bài đã chọn**, vấn đề được nêu trong phiếu khảo sát: loại trừ bài theo cả nghệ sĩ và tên bài
   đã chuẩn hóa, không chỉ theo mã bài.
5. **Đa dạng hóa nghệ sĩ trong gợi ý**, vì phiếu khảo sát cho thấy gợi ý chỉ xoay quanh 2–3 nghệ sĩ dù người dùng
   đã bấm ⊘: dùng ⊘ làm phản hồi âm ở mức nghệ sĩ và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.
