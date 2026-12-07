## Kiểu lai ghép (bài giảng L7)

1. **Lai song song có trọng số.** Điểm cuối là tổng có trọng số của các thành phần (4.2). Trọng số chọn trên
   validation bằng grid search (Phụ lục A), không học động theo từng user.
2. **Lai chuyển dịch.** Hệ thống có hai bộ trọng số: bộ A khi phiên chưa có bài nào (chỉ dựa vào lịch sử,
   ALS và nghệ sĩ đóng vai trò chính) và bộ B từ bài đầu tiên của phiên (ItemKNN-phiên, Markov và nghệ sĩ
   trong phiên đóng vai trò chính). Tiêu chí chuyển là số bài đã nghe trong phiên; mục 6.4 kiểm tra quy tắc
   này cho 0–5 bài.
3. **Lai kết hợp ở giao diện.** Chế độ *khám phá* giữ tối đa m = 2 bài của nghệ sĩ quen, các chỗ còn lại là
   bài tốt nhất của từng nghệ sĩ mới (mục 6.8). Trong thử nghiệm online, mỗi danh sách trộn 5 bài
   mô hình chính, 2 bài nghệ sĩ mới và 3 bài kho mới, xáo thứ tự (mục 5.13).

## Gợi ý trực tuyến trong hệ thống thử nghiệm

Hệ thống thử nghiệm (chương 7) dùng **đúng công thức chấm điểm** của benchmark, viết lại cho một yêu cầu
(`scripts/app/recommender.py`):

- **Không huấn luyện lại khi người dùng nghe thêm bài.** Mỗi yêu cầu gồm lịch sử và các bài trong phiên;
  vector user được cập nhật bằng fold-in, còn ItemKNN, Markov và ưa thích nghệ sĩ chỉ là phép tra bảng.
  Thời gian trả lời 0,03–0,08 giây.
- **Mô hình triển khai** học một lần trên toàn bộ log với đúng siêu tham số đã chốt (khoảng 30 giây). Số
  liệu đánh giá vẫn chỉ lấy từ benchmark.
- **Kiểm tra tương đương** (`scripts/app/check_equivalence.py`): trên 40 truy vấn validation cho mỗi trường
  hợp (A, B, Acold, Bcold, cả v1 và v2), top-10 của app trùng hoàn toàn với bộ chấm benchmark; chênh lệch điểm
  ≤ 7,6·10⁻⁶.
- **Tham số theo tình huống (v2, mục 4.5):** phiên rỗng dùng bộ A, từ 1 bài dùng bộ B; người dùng mới (form)
  dùng Acold / Bcold. Phiên không giới hạn số bài: 9 bài gần nhất là phiên, bài cũ hơn gộp vào lịch sử.
- **User mới:** nghệ sĩ/bài được chọn chuyển thành lịch sử giả (bài đã chọn, lặp `w_song` lần, + 5 bài nổi bật
  của mỗi nghệ sĩ đã chọn), rồi fold-in vào ALS và dùng như một user bình thường.
- **Lý do gợi ý** lấy từ thành phần đóng góp nhiều điểm nhất cho bài đó: Markov ("thường được nghe ngay sau
  *X*, n lần"), ItemKNN ("hay được nghe cùng phiên với *X*"), nghệ sĩ ("bạn đã nghe n lượt của *X*"), nghệ sĩ tương tự
  ("*Y* giống *X*, nghệ sĩ bạn đang nghe"), thể loại, ALS ("người có gu giống bạn hay nghe bài này").
