## Kết luận

1. **Khai thác đủ dữ liệu quan trọng hơn mô hình phức tạp.** Giữ Implicit ALS làm nền, thêm dữ liệu nghệ sĩ,
   phiên, độ mới, giờ nghe: test NDCG@10 tăng khoảng 6 lần ở đầu phiên (A) và khoảng 120 lần ở giữa phiên (B)
   so với ALS gốc. Ở protocol của bài báo gốc (C), mô hình đếm đơn giản vượt mô hình LLM đa phương thức về
   NDCG@10 (cả Top-50K lẫn toàn kho); Recall@10 chỉ vượt khi xếp trên toàn kho.
2. **Phiên là tín hiệu mạnh nhất, và có tác dụng ngay từ bài đầu tiên.** Gợi ý cập nhật sau từng bài (đúng góp
   ý của cô) tăng NDCG khoảng 8 lần ngay sau bài 1, và xoá khoảng cách giữa user nghe ít với user nghe nhiều.
3. **Kết luận đứng vững khi đánh giá rộng hơn theo L8:** mô hình nhóm đứng đầu ở mọi metric độ chính xác và
   sau hiệu chỉnh popularity bias (IPS). Ở C, chỉ tính bài mới với user vẫn vượt bài báo.
4. **Bias là con dao hai lưỡi.** Mô hình học được quy luật nghe theo album (điểm cộng có thật), nhưng tối ưu
   offline đẩy nó vào bong bóng nghệ sĩ quen. Nhóm không giấu điều này: đo nó, đưa ra chế độ khám phá có
   đánh đổi đo được, và thiết kế đánh giá online cho phần offline không đo được.
5. **Tri thức nội dung giúp đúng chỗ thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại (v2) không giúp user có lịch
   sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Người thật xác nhận giới hạn là độ cũ của dữ liệu, chưa đủ để phân định mô hình chính và nghệ sĩ mới.**
   Buổi thử 08/12 (43 người, mục 5.13): ở 18 người có gu nằm trong kho cũ, bài mô hình chính được ♥ 61%, bài
   nghệ sĩ mới 54%, nhưng chưa đủ bằng chứng (H1, quy tắc đọc chốt trước). Bài hiện nay được ♥ hơn bài kho cũ
   khoảng 35 điểm ở người không có nghệ sĩ nào trong kho, chỉ khoảng 9 điểm (không có ý nghĩa) ở người có. ♥
   trong một buổi thiên về bài quen (người thử nghe vài giây rồi chấm), nên giá trị của khám phá cần đo dài hơn.

## Giới hạn

- Mỗi user một truy vấn ở A/B (khoảng 650 truy vấn) nên khoảng tin cậy rộng; đầu phiên vẫn khó (HitRate
  khoảng 4%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (số user, Top-50K tính từ dữ liệu học).
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có log hiển thị.
- Offline không đo được giá trị của khám phá; thử nghiệm online quy mô nhỏ chỉ cho chỉ dấu (43 người, nhóm
  dùng cho H1 18 người; không có nhóm đối chứng dùng riêng từng chế độ; tín hiệu chỉ trong một buổi).
- Chỗ dành cho nghệ sĩ mới được chọn theo nghệ sĩ tương tự và thể loại (Deezer); offline gần như không trúng
  đáp án (6.11), nên giá trị thật của chúng chỉ đo được online.
- v2 là thí nghiệm sau khi đã chấm test v1; chỉ chọn trên validation và chấm test một lần, nhưng vẫn là lần
  chấm thứ hai trên cùng tập test.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009 (rò rỉ nhỏ;
  không chứa lượt nghe của 1.000 user Last.fm).
- Người dùng mới chỉ là mô phỏng (seed lấy từ lịch sử bị giấu); người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp và ít V-pop; chỉ đánh giá được online.

## Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** v2 đã thêm nghệ sĩ tương tự của Deezer; bước tiếp theo là hiệu chỉnh
   danh sách để tỷ lệ nghệ sĩ mới gần với thói quen của user (calibrated recommendation), và học dần vector
   của bài mới từ lượt nghe online (fold-in phía bài).
2. **Mô hình chuỗi** (SASRec, GRU4Rec; bài giảng L6, L10) làm **thêm một thành phần điểm** cho giữa phiên:
   trọng số chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** (audio, lời bài hát) cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật thì dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Sửa theo góp ý của người thử (phiếu cuối buổi 08/12):**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc không lặp hiện so theo mã bài, nên cùng một bài
     mang mã khác (bản phát hành khác, hoặc có ở cả kho cũ lẫn kho mới) có thể lọt lại. Hướng sửa: so thêm theo
     nghệ sĩ + tên bài đã chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiện.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ hiện chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ, nên nghệ sĩ vẫn quay lại qua các bài khác của họ. Hướng sửa: dùng ⊘ làm
     phản hồi âm ở mức nghệ sĩ (giảm điểm nghệ sĩ sau một hoặc hai lần ⊘), và giới hạn số lần một nghệ sĩ xuất hiện
     qua các vòng để danh sách đa dạng hơn.
