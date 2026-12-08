## Bài toán thực tế

Dịch vụ nghe nhạc có hàng trăm nghìn bài, nhưng mỗi người dùng chỉ nghe vài nghìn bài, phần lớn là nghe lại.
Tìm bài mới phù hợp là việc khó và là nơi hệ gợi ý có giá trị nhất. Nhóm xây dựng hệ gợi ý **bài hát người
dùng chưa từng nghe** từ lịch sử nghe nhạc thực tế.

**Kịch bản ứng dụng.**

1. **Đầu phiên:** gợi ý 10 bài mới từ toàn bộ lịch sử nghe (kịch bản A).
2. **Trong phiên:** danh sách cập nhật ngay sau mỗi bài người dùng nghe; kịch bản B, mở rộng cho 1, 2, 3… bài.
3. **Người dùng mới:** chọn vài nghệ sĩ hoặc bài yêu thích để nhận gợi ý ban đầu.
4. Mỗi bài kèm lý do gợi ý. Ba chế độ: *chính xác* gồm 10 bài của mô hình chính, *cân bằng* là chế độ mặc
   định gồm 7 + 3 với 3 chỗ cuối cho nghệ sĩ chưa biết, *khám phá* gồm 2 + 8.

**Đầu vào / đầu ra.**

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng (bài, nghệ sĩ, thời điểm); các bài đã nghe trong phiên hiện tại (0–9 bài); hoặc nghệ sĩ/bài do người dùng mới chọn; chế độ chính xác / cân bằng / khám phá |
| Đầu ra | 10 bài người dùng chưa nghe, đã xếp hạng, mỗi bài kèm lý do và cờ "nghệ sĩ mới" |

**Yêu cầu và khó khăn.**

- Chỉ có phản hồi ngầm là lượt nghe, không có đánh giá sao hay phản hồi âm.
- Kho 382.727 bài có phân bố đuôi dài: 90% số bài có dưới 10 người nghe; 18% bài đáp án chưa ai nghe trong
  dữ liệu học.
- Chỉ dùng quá khứ để dự đoán tương lai: dữ liệu được chia theo thời gian.
- Mỗi yêu cầu gợi ý phải được trả lời dưới 0,1 giây để cập nhật sau từng bài.
- Định hướng của giảng viên: chỉ gợi ý bài mới, chú ý long tail, tận dụng thời điểm, phiên và hồ sơ người dùng
  cho lọc cộng tác, xem xét bias của dữ liệu, đánh giá offline và online, cập nhật gợi ý sau từng bài.
