## Kết luận

1. **Khai thác đủ dữ liệu quan trọng hơn mô hình phức tạp.** Giữ Implicit ALS làm nền, thêm dữ liệu nghệ sĩ,
   phiên, độ mới, giờ nghe: test NDCG@10 tăng khoảng 6 lần ở đầu phiên (A) và khoảng 120 lần ở giữa phiên (B)
   so với ALS gốc. Ở protocol của bài báo gốc (C), mô hình đếm đơn giản vượt mô hình LLM đa phương thức.
2. **Phiên là tín hiệu mạnh nhất, và có tác dụng ngay từ bài đầu tiên.** Gợi ý cập nhật sau từng bài (đúng góp
   ý của cô) tăng NDCG khoảng 8 lần ngay sau bài 1, và xoá khoảng cách giữa user nghe ít với user nghe nhiều.
3. **Kết luận đứng vững khi đánh giá rộng hơn theo L8:** mô hình nhóm đứng đầu ở mọi metric độ chính xác và
   sau hiệu chỉnh popularity bias (IPS). Ở C, chỉ tính bài mới với user vẫn vượt bài báo.
4. **Bias là con dao hai lưỡi.** Mô hình học được quy luật nghe theo album (điểm cộng có thật), nhưng tối ưu
   offline đẩy nó vào bong bóng nghệ sĩ quen. Nhóm không giấu điều này: đo nó, đưa ra chế độ khám phá có
   đánh đổi đo được, và thiết kế đánh giá online cho phần offline không đo được.

## Giới hạn

- Mỗi user một truy vấn ở A/B (khoảng 650 truy vấn) nên khoảng tin cậy rộng; đầu phiên vẫn khó (HitRate
  khoảng 4%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (số user, Top-50K tính từ dữ liệu học).
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có log hiển thị.
- Offline không đo được giá trị của khám phá; thử nghiệm online quy mô nhỏ chỉ cho chỉ dấu.
- Bài của nghệ sĩ mới trong chế độ khám phá chủ yếu do ALS chấm, nên nghiêng về bài phổ biến.

## Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới** (nơi mô hình yếu nhất về khám phá): dùng nghệ sĩ tương tự qua đồng
   xuất hiện trong phiên, hoặc hiệu chỉnh danh sách để tỷ lệ nghệ sĩ mới gần với thói quen của user
   (calibrated recommendation).
2. **Mô hình chuỗi** (SASRec, GRU4Rec; bài giảng L6, L10) làm **thêm một thành phần điểm** cho giữa phiên:
   trọng số chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** (audio, lời bài hát) cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật thì dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
