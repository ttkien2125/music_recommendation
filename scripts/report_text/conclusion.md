## Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Khi giữ Implicit ALS làm nền và bổ sung
   dữ liệu nghệ sĩ, phiên, độ mới và giờ nghe, NDCG@10 trên tập kiểm tra tăng khoảng 6 lần ở đầu phiên (A) và
   khoảng 120 lần ở giữa phiên (B) so với ALS gốc. Theo protocol của bài báo gốc (C), mô hình đếm đơn giản vượt
   mô hình LLM đa phương thức về NDCG@10 (cả Top-50K lẫn toàn kho); về Recall@10, mô hình chỉ vượt khi xếp hạng
   trên toàn kho.
2. **Phiên là tín hiệu mạnh nhất và có tác dụng ngay từ bài đầu tiên.** Cập nhật gợi ý sau từng bài làm NDCG
   tăng khoảng 8 lần ngay sau bài đầu tiên và xoá khoảng cách giữa người dùng nghe ít với người dùng nghe nhiều.
3. **Kết luận không đổi khi đánh giá rộng hơn theo bài giảng L8.** Mô hình của nhóm đứng đầu ở mọi metric độ
   chính xác và vẫn đứng đầu sau khi hiệu chỉnh popularity bias (IPS). Ở C, khi chỉ tính các bài mới với người
   dùng, mô hình vẫn vượt bài báo.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album (một ưu điểm thực sự), nhưng việc tối
   ưu offline đẩy mô hình vào bong bóng nghệ sĩ quen. Nhóm đo hiện tượng này, đưa ra chế độ khám phá với mức
   đánh đổi đo được, và thiết kế đánh giá online cho phần mà đánh giá offline không đo được.
5. **Tri thức nội dung giúp đúng ở nơi thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại (v2) không giúp người dùng
   có lịch sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Thử nghiệm với người dùng thật xác nhận giới hạn về độ cũ của dữ liệu, nhưng chưa đủ để phân định giữa mô
   hình chính và nghệ sĩ mới.** Trong thử nghiệm online (43 người, mục 5.13), ở 18 người có sở thích nằm trong
   kho cũ, bài của mô hình chính được ♥ 61%, bài nghệ sĩ mới 54%, nhưng chênh lệch chưa đủ bằng chứng (H1, quy
   tắc đánh giá chốt trước khi thu dữ liệu). Bài hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở
   người không có nghệ sĩ nào trong kho, và chỉ khoảng 9 điểm (không có ý nghĩa thống kê) ở người có. Lượt ♥
   trong một lần thử thiên về bài quen (người thử nghe vài giây rồi chấm), nên giá trị của khám phá cần được đo
   trong thời gian dài hơn.

## Giới hạn

- Mỗi người dùng chỉ có một truy vấn ở A/B (khoảng 650 truy vấn), nên khoảng tin cậy rộng; gợi ý đầu phiên vẫn
  khó (HitRate khoảng 4%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (số người dùng, Top-50K tính từ dữ liệu học).
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có nhật ký hiển thị.
- Đánh giá offline không đo được giá trị của khám phá; thử nghiệm online quy mô nhỏ chỉ cho tín hiệu sơ bộ
  (43 người, trong đó 18 người dùng cho H1; không có nhóm đối chứng dùng riêng từng chế độ; tín hiệu chỉ thu
  trong một lần thử).
- Chỗ dành cho nghệ sĩ mới được chọn theo nghệ sĩ tương tự và thể loại (Deezer); offline các bài này gần như
  không trúng đáp án (mục 6.11), nên giá trị thật của chúng chỉ đo được online.
- v2 được thực hiện sau khi v1 đã được chấm trên tập kiểm tra; tham số v2 chỉ được chọn trên validation và chỉ
  chấm trên tập kiểm tra một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009 (rò rỉ nhỏ;
  không chứa lượt nghe của 1.000 người dùng Last.fm).
- Người dùng mới chỉ là mô phỏng (seed lấy từ lịch sử bị giấu); người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp và ít V-pop; chỉ đánh giá được online.

## Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** v2 đã thêm nghệ sĩ tương tự của Deezer; bước tiếp theo là hiệu chỉnh
   danh sách để tỷ lệ nghệ sĩ mới gần với thói quen của người dùng (calibrated recommendation), và học dần vector
   của bài mới từ lượt nghe online (fold-in phía bài).
2. **Mô hình chuỗi** (SASRec, GRU4Rec; bài giảng L6, L10) làm **thêm một thành phần điểm** cho giữa phiên:
   trọng số chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** (audio, lời bài hát) cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật thì dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Khắc phục các vấn đề người thử nêu trong phiếu khảo sát cuối thử nghiệm:**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc chống lặp hiện so theo mã bài, nên cùng một bài
     mang mã khác (bản phát hành khác, hoặc có ở cả kho cũ lẫn kho mới) có thể lọt lại. Hướng khắc phục: so thêm
     theo nghệ sĩ và tên bài đã chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiển thị.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ hiện chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ, nên nghệ sĩ vẫn quay lại qua các bài khác của họ. Hướng khắc phục: dùng ⊘ làm
     phản hồi âm ở mức nghệ sĩ (giảm điểm nghệ sĩ sau một hoặc hai lần ⊘), và giới hạn số lần một nghệ sĩ xuất hiện
     qua các vòng để danh sách đa dạng hơn.
