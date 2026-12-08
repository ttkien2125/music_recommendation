Mọi thống kê trong chương tính trên toàn bộ bộ dữ liệu MMMR-Data-LLM.

## 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định **10 lượt mỗi phiên**, hai phiên cách nhau > 20 phút |
| Lượt nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu giá trị; dòng trùng | 0; 0 |

Bài được định danh bằng cặp nghệ sĩ, tên bài chuẩn hóa vì `track_id` có 1.014 khóa nhiều id; `track_index` và
`completion_ratio` thiếu 24,97% và 32,36% nên không dùng.

![Lượt nghe theo tháng và hai mốc chia dữ liệu (mục 4.1)](statistics/fig/monthly.png)

## 2.2 Phân bố và long tail

![Số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- **39,7% số bài chỉ có 1 người nghe**; Gini theo lượt nghe mỗi bài là 0,64; top 10% bài chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần.

![Long tail](statistics/cf/long_tail.png)

## 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án bài mới trong tập kiểm tra theo số người nghe trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; trung vị 3 bài mới ở phiên còn lại.
- 4,45% đáp án thuộc top-1.000 bài của train, nên MostPop yếu.
- **64,4% đáp án thuộc nghệ sĩ người dùng đã nghe** (mục 2.5).
- Gu đổi theo thời gian: trung vị Jaccard nghệ sĩ của người dùng giữa train và tập kiểm tra là 0,157.
- Chỉ giữ bài có ≥ 5 người nghe thì còn 48% đáp án gợi ý được, nên ứng viên là toàn kho.
