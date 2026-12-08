## Bài toán thực tế

Một dịch vụ nghe nhạc trực tuyến có hàng trăm nghìn bài hát, nhưng mỗi người dùng chỉ nghe vài nghìn bài.
Phần lớn lượt nghe là nghe lại bài quen; tìm được bài mới phù hợp với sở thích là việc khó, và đó là nơi hệ
gợi ý mang lại giá trị lớn nhất. Nhóm xây dựng hệ gợi ý **bài hát người dùng chưa từng nghe** dựa trên lịch
sử nghe nhạc thực tế.

**Kịch bản ứng dụng.** Khi người dùng mở ứng dụng:

1. **Đầu phiên:** hệ thống gợi ý 10 bài mới dựa trên toàn bộ lịch sử nghe (kịch bản A).
2. **Trong phiên:** mỗi khi người dùng nghe thêm một bài, danh sách gợi ý cập nhật ngay theo các bài vừa
   nghe (kịch bản B, mở rộng cho 1, 2, 3… bài).
3. **Người dùng mới:** chọn vài nghệ sĩ hoặc bài mình thích để nhận gợi ý ban đầu (cold-start).
4. Mỗi bài gợi ý kèm lý do (ví dụ "thường được nghe ngay sau bài bạn vừa nghe"). Người dùng chọn một
   trong ba chế độ: *chính xác* (10 bài của mô hình chính), *cân bằng* (7 + 3: 3 chỗ cuối cho nghệ sĩ chưa
   biết, mặc định) hoặc *khám phá* (2 + 8).

**Đầu vào / đầu ra.**

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng (bài, nghệ sĩ, thời điểm); các bài đã nghe trong phiên hiện tại (0–9 bài); hoặc nghệ sĩ/bài do người dùng mới chọn; chế độ chính xác / cân bằng / khám phá |
| Đầu ra | 10 bài người dùng chưa nghe, đã xếp hạng, mỗi bài kèm lý do và cờ "nghệ sĩ mới" |

**Yêu cầu và khó khăn.**

- Dữ liệu chỉ có phản hồi ngầm (lượt nghe), không có đánh giá sao, không có phản hồi âm.
- Kho 382.727 bài, 90% số bài có dưới 10 người nghe (long tail, phân bố đuôi dài); 18% bài đáp án chưa ai
  nghe trong dữ liệu học.
- Chỉ được dùng quá khứ để dự đoán tương lai (chia dữ liệu theo thời gian).
- Gợi ý phải đủ nhanh để cập nhật sau từng bài (dưới 0,1 giây mỗi yêu cầu).
- Định hướng từ góp ý của giảng viên trong quá trình thực hiện: chỉ gợi ý bài mới; chú ý long tail; tận dụng
  hết dữ liệu cho lọc cộng tác (thời điểm, phiên, hồ sơ người dùng); xem xét bias của dữ liệu; đánh giá theo
  bài giảng (offline và online); cập nhật gợi ý sau từng bài trong phiên.
