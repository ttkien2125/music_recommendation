## Kiểu lai ghép

1. **Lai song song có trọng số:** điểm cuối là tổng có trọng số của các thành phần (4.2), trọng số chọn bằng
   tìm kiếm lưới trên validation (Phụ lục A), không học theo từng người dùng.
2. **Lai chuyển dịch:** bộ trọng số A, do ALS và nghệ sĩ chi phối, dùng khi phiên chưa có bài nào; bộ B, do
   ItemKNN-phiên, Markov và nghệ sĩ trong phiên chi phối, dùng từ bài đầu tiên. Mục 6.4 kiểm tra quy tắc này
   cho 0–5 bài.
3. **Lai kết hợp ở giao diện:** chế độ *khám phá* giữ tối đa m = 2 bài của nghệ sĩ quen, các chỗ còn lại là
   bài tốt nhất của từng nghệ sĩ mới (mục 6.8). Trong thử nghiệm online, mỗi danh sách gồm 5 bài mô hình chính,
   2 bài nghệ sĩ mới và 3 bài kho mới, xáo thứ tự (mục 5.13).

## Gợi ý trực tuyến trong hệ thống thử nghiệm

Hệ thống thử nghiệm (chương 7) cài đặt lại đúng công thức chấm điểm của bộ đánh giá offline (benchmark) cho
từng yêu cầu riêng lẻ:

- **Không huấn luyện lại khi người dùng nghe thêm bài:** vector người dùng được cập nhật bằng fold-in; ItemKNN,
  Markov và ưa thích nghệ sĩ là phép tra bảng. Thời gian trả lời 0,03–0,08 giây.
- **Mô hình triển khai** được học một lần trên toàn bộ nhật ký với bộ siêu tham số đã chọn, khoảng 30 giây;
  mọi số liệu đánh giá chỉ lấy từ benchmark.
- **Kiểm tra tương đương:** trên 40 truy vấn validation cho mỗi trường hợp A, B, Acold, Bcold của cả v1 và v2,
  top-10 của ứng dụng trùng hoàn toàn với benchmark; chênh lệch điểm ≤ 7,6·10⁻⁶.
- **Tham số theo tình huống** (v2, mục 4.5): bộ A khi phiên rỗng, bộ B từ 1 bài, Acold / Bcold cho người dùng
  mới. 9 bài gần nhất là phiên, các bài cũ hơn gộp vào lịch sử.
- **Người dùng mới:** bài đã chọn lặp `w_song` lần và 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch sử
  giả, được fold-in vào ALS như một người dùng bình thường.
- **Lý do gợi ý** lấy từ thành phần đóng góp nhiều điểm nhất: Markov ("thường được nghe ngay sau *X*, n lần"),
  ItemKNN ("hay được nghe cùng phiên với *X*"), nghệ sĩ ("bạn đã nghe n lượt của *X*"), nghệ sĩ tương tự
  ("*Y* giống *X*, nghệ sĩ bạn đang nghe"), thể loại, ALS ("người có gu giống bạn hay nghe bài này").
