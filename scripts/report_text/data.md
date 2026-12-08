Dữ liệu là bộ MMMR-Data-LLM, xây dựng từ LastFM-1K; mọi thống kê trong chương tính trên toàn bộ dữ liệu.

## 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định **10 lượt mỗi phiên**, hai phiên cách nhau > 20 phút |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu người dùng/nghệ sĩ/tên bài; dòng trùng | 0; 0 |

Một bài được định danh bằng cặp nghệ sĩ, tên bài đã chuẩn hóa; không dùng `track_id` vì 1.014 khóa có nhiều
id, `track_index` và `completion_ratio` vì thiếu 24,97% và 32,36%.

![Lượt nghe theo tháng và hai mốc chia train, validation, kiểm tra (mục 4.1)](statistics/fig/monthly.png)

## 2.2 Phân bố và long tail

![Phân bố số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- **39,7% số bài chỉ có 1 người nghe**; người dùng ít hoạt động nhất vẫn nghe 157 bài.
- Hệ số Gini theo lượt nghe trên mỗi bài là 0,64; top 10% bài chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần, nên Implicit ALS dùng độ tin cậy `1 + α·log(1 + số lần)`.

![Long tail](statistics/cf/long_tail.png)

## 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án "bài mới" trong tập kiểm tra theo số người đã nghe bài đó trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; phiên có bài mới có trung vị 3 bài mới.
- Chỉ 4,45% bài đáp án thuộc top-1.000 bài của train, nên MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ người dùng đã nghe** (mục 2.5).
- Sở thích thay đổi theo thời gian: Jaccard giữa tập nghệ sĩ mỗi người dùng nghe trong train và trong tập
  kiểm tra có trung vị 0,157.
- Chỉ giữ bài có ≥ 5 người nghe thì còn 48% đáp án gợi ý được, nên tập ứng viên là toàn kho.
