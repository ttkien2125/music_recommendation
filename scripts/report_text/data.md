Nguồn dữ liệu: tệp `Completion Ratio/user_sessions_with_completion.csv` của bộ MMMR-Data-LLM (LastFM-1K).
Các thống kê trong chương này được tính trực tiếp trên toàn bộ tệp dữ liệu.

## 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396, **mỗi phiên đúng 10 lượt**, hai phiên cách nhau > 20 phút |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu người dùng/nghệ sĩ/tên bài; dòng trùng | 0; 0 |

- **Bài** = `lower(strip(nghệ sĩ)) || lower(strip(tên bài))`. Không dùng `track_id` (1.014 khóa có > 1 id),
  `track_index` (thiếu 24,97%), `completion_ratio` (thiếu 32,36%, chỉ suy từ khoảng cách timestamp, không
  phân biệt hành vi).
- Phiên đã được tác giả bộ dữ liệu cắt cố định 10 lượt, nên báo cáo không suy luận về độ dài phiên thật.

## 2.2 Phân bố và long tail

| Đại lượng | Min | Trung vị | Trung bình | P95 | Max |
| --- | --- | --- | --- | --- | --- |
| Người dùng: lượt nghe | 500 | 3.505 | 5.176,9 | 15.060,5 | 41.110 |
| Người dùng: bài khác nhau | 157 | 1.571,5 | 2.093,7 | 5.334,7 | 18.515 |
| Bài: số người nghe | 1 | 2 | 4,45 | 16 | 235 |
| Cặp người dùng–bài: số lần nghe | 1 | 1 | 2,47 | 8 | 172 |

- Hệ số Gini theo lượt nghe trên mỗi bài là 0,64. Top 10% bài chiếm 54,4% lượt nghe; **39,7% số bài chỉ có
  1 người nghe**.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần, vì vậy độ tin cậy trong ALS dùng `1 + α·log(1 + số lần)` thay vì
  số lần thô.

![Long tail](statistics/cf/long_tail.png)

## 2.3 Mục tiêu "bài mới" và giới hạn của CF

Mô phỏng trên các phiên của tập kiểm tra (sau 30/11/2008), với đáp án là bài người dùng chưa từng nghe:

| Số người dùng đã nghe bài đáp án trong train | % bài đáp án trong tập kiểm tra |
| --- | --- |
| 0 (CF thuần không thể gợi ý) | 22,24% |
| 1 | 10,48% |
| 2–4 | 19,01% |
| 5–9 | 14,54% |
| ≥ 10 | 33,74% |

- 23,8% phiên không có bài mới nào; phiên có bài mới có trung vị 3 bài mới.
- Bài đáp án hiếm khi phổ biến: chỉ 4,45% nằm trong top-1.000 bài của train, nên MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ người dùng đã nghe**, cho thấy tín hiệu nghệ sĩ mạnh (chương 3).
- Hệ số Jaccard giữa tập nghệ sĩ trong train và trong test của mỗi người dùng có trung vị 0,157: sở thích
  thay đổi theo thời gian, ủng hộ việc dùng trọng số độ mới (D4).
- Lọc bỏ bài ít người nghe làm ma trận bớt thưa nhưng làm mất nhanh đáp án (chỉ giữ bài có ≥ 5 người nghe
  thì chỉ còn 48% đáp án gợi ý được); vì vậy nhóm không lọc, tập ứng viên (catalog) là toàn kho.

![Lượt nghe theo tháng](statistics/cf/monthly.png)
