## Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Ở giữa phiên (B), NDCG@10 của mô hình lai
   gấp 2,4 lần baseline mạnh nhất với KTC 95% tách rời; ở đầu phiên (A), mức tăng so với ItemKNN theo phiên chưa
   được khẳng định vì hai KTC chồng nhau và không có kiểm định cặp.
2. **Theo protocol của bài báo (C), mô hình đếm đơn giản vượt mô hình LLM đa phương thức** về NDCG@10 ở cả Top-50K
   lẫn toàn kho, về Recall@10 chỉ trên toàn kho. Riêng xích Markov bậc 1 đã vượt 0,158 của bài báo, nên lợi thế
   chủ yếu đến từ tín hiệu tuần tự của dữ liệu.
3. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG@10 tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít với người dùng nghe nhiều biến mất.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album và vẫn dẫn đầu sau hiệu chỉnh popularity
   bias bằng IPS, nhưng tối ưu offline đẩy mô hình vào bong bóng nghệ sĩ quen, nên nhóm thêm chế độ khám phá và
   thử nghiệm với người dùng.
5. **Tri thức nội dung giúp người dùng mới, còn giới hạn lớn nhất là độ cũ của dữ liệu.** Trong 43 người thử, bài
   hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở người không có nghệ sĩ nào trong kho, còn H1 so
   mô hình chính với nghệ sĩ mới chưa đủ bằng chứng: KTC 95% −18,8 … 5,8 điểm %, p = 0,320.

## Giới hạn

- A và B chỉ có một truy vấn mỗi người dùng, khoảng 650 truy vấn, nên KTC rộng; đầu phiên vẫn khó với HitRate khoảng 4%.
- Giờ địa phương là ước lượng; bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt về số người dùng và cách chọn Top-50K; IPS xấp xỉ xác suất được thấy
  bằng độ phổ biến.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình trước đó đã được chấm trên tập kiểm tra; tham số chỉ chọn
  trên validation và chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Quan hệ nghệ sĩ và thể loại của Deezer là dữ liệu hiện nay, có thể hình thành sau 2009.
- Người dùng mới offline chỉ là mô phỏng với lựa chọn lấy từ lịch sử bị giấu.
- Thử nghiệm với người dùng chỉ là tín hiệu sơ bộ: 43 người, 18 người cho H1, một lần thử; kho bài mới lệch về
  nhạc Pháp.

## Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen người dùng và học dần vector
   bài mới bằng fold-in phía bài.
2. **Mô hình chuỗi** SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; audio và lời
   bài hát cho bài ít hoặc chưa có người nghe.
3. **Đánh giá online dài hạn hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; multi-armed bandit
   điều chỉnh mức khám phá theo từng người.
4. **Bài đã chọn vẫn được gợi ý lại**, theo phiếu khảo sát: loại bài theo cả nghệ sĩ và tên bài đã chuẩn hóa, không
   chỉ theo mã bài.
5. **Gợi ý chỉ quanh 2–3 nghệ sĩ dù đã ⊘**, theo phiếu khảo sát: dùng ⊘ làm phản hồi âm ở mức nghệ sĩ và giới hạn
   số lần một nghệ sĩ xuất hiện qua các vòng.
