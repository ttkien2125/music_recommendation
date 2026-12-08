Mọi thống kê trong chương này được tính trên toàn bộ bộ dữ liệu MMMR-Data-LLM.

## 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định **10 lượt mỗi phiên**, hai phiên cách nhau > 20 phút |
| Lượt nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu giá trị / dòng trùng lặp | 0 / 0 |

Mỗi bài được định danh bằng cặp nghệ sĩ và tên bài đã chuẩn hóa, vì `track_id` không nhất quán: 1.014 khóa ứng với
nhiều id. Hai trường `track_index` và `completion_ratio` thiếu lần lượt 24,97% và 32,36% giá trị nên không được sử
dụng.

![Lượt nghe theo tháng và hai mốc chia dữ liệu (mục 4.1)](statistics/fig/monthly.png)

## 2.2 Phân bố và long tail

![Số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- **39,7% số bài chỉ có 1 người nghe**; hệ số Gini của số lượt nghe mỗi bài là 0,64, và 10% bài phổ biến nhất
  chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ có 1 lượt nghe.

![Long tail](statistics/cf/long_tail.png)

## 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án bài mới trong tập kiểm tra theo số người nghe trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; các phiên còn lại có trung vị 3 bài mới.
- Chỉ 4,45% đáp án thuộc 1.000 bài phổ biến nhất trong train, nên MostPop cho kết quả thấp.
- **64,4% đáp án thuộc nghệ sĩ người dùng đã nghe** (mục 2.5).
- Sở thích thay đổi theo thời gian: trung vị hệ số Jaccard giữa tập nghệ sĩ của người dùng trong train và trong tập
  kiểm tra là 0,157.
- Nếu chỉ giữ các bài có ≥ 5 người nghe thì chỉ còn 48% đáp án có thể được gợi ý, vì vậy tập ứng viên là toàn bộ
  kho.
