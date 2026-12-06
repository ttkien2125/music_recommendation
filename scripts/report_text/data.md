Nguồn: `Completion Ratio/user_sessions_with_completion.csv` của MMMR-Data-LLM (LastFM-1K). Số liệu tính
bằng `scripts/dataset_statistics.py` và `scripts/cf_statistics.py` (08/10 và 24/10/2026); số gốc trong
`md/statistics/` và `md/statistics/cf/`. Bản đầy đủ của các thống kê cũ nằm trong `md/archive/`.

## 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| User / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp user–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận user × bài | **99,45%** (user × nghệ sĩ: 98,99%) |
| Phiên | 421.396, **mỗi phiên đúng 10 lượt**, hai phiên cách nhau > 20 phút |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu user/nghệ sĩ/tên bài; dòng trùng | 0; 0 |

- **Bài** = `lower(strip(nghệ sĩ)) || lower(strip(tên bài))`. Không dùng `track_id` (1.014 khóa có > 1 id),
  `track_index` (thiếu 24,97%), `completion_ratio` (thiếu 32,36%, chỉ suy từ khoảng cách timestamp, không
  phân biệt hành vi).
- Phiên đã được tác giả dataset cắt cố định 10 lượt → không suy luận về độ dài phiên thật.

## 2.2 Phân bố và long tail

| Đại lượng | Min | Trung vị | Trung bình | P95 | Max |
| --- | --- | --- | --- | --- | --- |
| User: lượt nghe | 500 | 3.505 | 5.176,9 | 15.060,5 | 41.110 |
| User: bài khác nhau | 157 | 1.571,5 | 2.093,7 | 5.334,7 | 18.515 |
| Bài: số user nghe | 1 | **2** | 4,45 | 16 | 235 |
| Cặp user–bài: số lần nghe | 1 | 1 | 2,47 | 8 | 172 |

- Gini theo lượt nghe/bài 0,64. Top 10% bài chiếm 54,4% lượt nghe; **39,7% số bài chỉ có 1 người nghe**.
- 54,6% cặp user–bài chỉ nghe 1 lần → độ tin cậy ALS dùng `1 + α·log(1 + số lần)` thay vì số lần thô.

![Long tail](statistics/cf/long_tail.png)

## 2.3 Mục tiêu "bài mới" và giới hạn của CF

Mô phỏng trên phiên test (sau 30/11/2008), đáp án là bài user **chưa từng nghe**:

| Số user đã nghe bài đáp án trong train | % bài đáp án test |
| --- | --- |
| 0 (CF thuần không thể gợi ý) | 22,24% |
| 1 | 10,48% |
| 2–4 | 19,01% |
| 5–9 | 14,54% |
| ≥ 10 | 33,74% |

- 23,8% phiên không có bài mới nào; phiên có bài mới có trung vị 3 bài mới.
- Bài đáp án hiếm khi phổ biến: chỉ 4,45% nằm trong top-1.000 bài của train → MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ user đã nghe** → tín hiệu nghệ sĩ mạnh (chương 3).
- Jaccard tập nghệ sĩ train và test của mỗi user: trung vị 0,157 → sở thích thay đổi theo thời gian, ủng
  hộ trọng số độ mới (D4).
- Lọc bài ít người nghe làm ma trận bớt thưa nhưng mất nhanh đáp án (lọc ≥ 5 user: chỉ còn 48% đáp án
  gợi ý được) → **không lọc**, catalog là toàn kho.

![Lượt nghe theo tháng](statistics/cf/monthly.png)
