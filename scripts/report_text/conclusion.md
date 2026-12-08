## Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Mô hình lai kết hợp ưa thích nghệ sĩ,
   phiên, độ mới và giờ nghe đạt NDCG@10 trên tập kiểm tra gấp khoảng 6 lần ALS gốc ở đầu phiên (A) và khoảng
   120 lần ở giữa phiên (B). So với baseline mạnh nhất, mô hình lai vượt rõ ở B, gấp 2,4 lần, còn ở A mức tăng
   so với ItemKNN theo phiên chưa được khẳng định. Theo protocol của bài báo (C), mô hình đếm đơn giản vượt mô
   hình LLM đa phương thức về NDCG@10 ở cả Top-50K lẫn toàn kho, và về Recall@10 chỉ khi xếp hạng trên toàn kho;
   riêng xích Markov đã vượt bài báo, nên lợi thế này chủ yếu đến từ tín hiệu tuần tự của dữ liệu.
2. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít với người dùng nghe nhiều biến mất.
3. **Kết luận không đổi khi đánh giá rộng hơn theo bài giảng L8.** Mô hình đứng đầu ở mọi metric độ chính xác,
   kể cả sau hiệu chỉnh popularity bias bằng IPS; ở C, khi chỉ tính bài mới với người dùng, mô hình vẫn vượt
   bài báo.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album, một ưu điểm thực sự, nhưng tối ưu
   offline đẩy mô hình vào bong bóng nghệ sĩ quen. Nhóm đo hiện tượng này, đưa ra chế độ khám phá với mức đánh
   đổi đo được và thiết kế đánh giá online cho phần offline không đo được.
5. **Tri thức nội dung giúp ở nơi thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại không giúp người dùng có
   lịch sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Thử nghiệm với người dùng xác nhận giới hạn về độ cũ của dữ liệu, nhưng chưa phân định được mô hình chính
   và nghệ sĩ mới.** Trong 43 người thử (mục 4.7), ở 18 người có sở thích nằm trong kho cũ, bài của mô hình
   chính được ♥ 61%, bài nghệ sĩ mới 54%, chênh lệch chưa đủ bằng chứng theo quy tắc H1 chốt trước. Bài hiện
   nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở người không có nghệ sĩ nào trong kho, và khoảng
   9 điểm, không có ý nghĩa thống kê, ở người có. Người thử nghe vài giây rồi chấm nên lượt ♥ thiên về bài
   quen; giá trị của khám phá cần được đo trong thời gian dài hơn.

## Giới hạn

- A/B chỉ có một truy vấn mỗi người dùng, khoảng 650 truy vấn, nên khoảng tin cậy rộng; gợi ý đầu phiên vẫn
  khó với HitRate khoảng 4%.
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt về số người dùng và Top-50K tính từ dữ liệu học.
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có nhật ký hiển thị.
- Đánh giá offline không đo được giá trị của khám phá; thử nghiệm online chỉ cho tín hiệu sơ bộ: 43 người,
  18 người cho H1, không có nhóm đối chứng dùng riêng từng chế độ, chỉ một lần thử.
- Bài nghệ sĩ mới chọn theo nghệ sĩ tương tự và thể loại Deezer gần như không trúng đáp án offline (mục 4.6);
  giá trị thật của chúng chỉ đo được online.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình chưa có hai thành phần này đã được chấm trên tập kiểm
  tra; tham số cuối chỉ chọn trên validation và chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập
  kiểm tra.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009; rò rỉ này
  nhỏ vì không chứa lượt nghe của 1.000 người dùng Last.fm.
- Người dùng mới chỉ là mô phỏng với seed lấy từ lịch sử bị giấu; người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp, ít V-pop và chỉ đánh giá được online.

## Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen của người dùng
   (calibrated recommendation) và học dần vector bài mới từ lượt nghe online bằng fold-in phía bài.
2. **Mô hình chuỗi** SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; trọng số
   chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** gồm audio và lời bài hát cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật, dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Khắc phục các vấn đề người thử nêu trong phiếu khảo sát:**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc chống lặp so theo mã bài, nên cùng một bài
     mang mã khác ở bản phát hành khác hoặc ở kho kia có thể lọt lại. Cần so thêm theo nghệ sĩ và tên bài đã
     chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiển thị.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ. Cần dùng ⊘ làm phản hồi âm ở mức nghệ sĩ, giảm điểm sau một hoặc hai
     lần ⊘, và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.
