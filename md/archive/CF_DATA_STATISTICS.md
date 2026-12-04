# Thống kê dữ liệu cho bài toán CF gợi ý bài mới

Tính lại toàn bộ từ `Completion Ratio/user_sessions_with_completion.csv` ngày 24/10/2026
bằng `python scripts/cf_statistics.py` (kiểm tra logic: `python scripts/test_cf_statistics.py`).
Số liệu gốc: `md/statistics/cf/summary.json`, `monthly.csv`; biểu đồ trong `md/statistics/cf/`.

**Bài toán đang thống kê cho:** lọc cộng tác (CF) trên phản hồi ẩn; gợi ý Top-10 cho phiên
tiếp theo, **chỉ gồm bài user chưa từng nghe** (yêu cầu của cô). Item = khóa
`lower(strip(nghệ sĩ)) || lower(strip(tên bài))`.

## 1. Chất lượng dữ liệu

| Kiểm tra | Kết quả | Hệ quả |
| --- | --- | --- |
| Dòng thiếu user/nghệ sĩ/tên bài | 0 / 4.213.960 | Không cần loại dòng |
| Dòng trùng hoàn toàn; trùng (user, thời điểm, bài) | 0; 0 | Không cần khử trùng |
| Cùng user, cùng thời điểm, bài khác | 1.483 dòng | Bất thường nhỏ, giữ lại |
| Khóa tên trước/sau chuẩn hóa; số `track_id` | 382.728 / 382.727; 383.674 | 1.014 khóa có >1 `track_id`, 96 `track_id` có >1 khóa → dùng khóa tên |
| `track_index`, `song_duration` thiếu | 1.052.019 dòng (24,97%) | Không dùng `track_index` làm ID |
| `user_listening_duration` thiếu | 421.396 dòng = đúng bài cuối mỗi phiên | Thời lượng nghe = khoảng cách tới bài kế tiếp (khớp 100%) |
| `completion_ratio` thiếu | 32,36% | Chỉ là đại lượng suy từ timestamp, không phải thời gian nghe thật |

## 2. Tổng quan ma trận user × bài

| Chỉ số | Giá trị |
| --- | --- |
| User / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp user–bài khác nhau | 4.213.960 / 1.704.234 |
| Mật độ / **Complement Ratio (độ thưa)** | 0,547% / **99,453%** |
| Độ thưa ở mức nghệ sĩ (user × nghệ sĩ) | 98,99% |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |

## 3. Phân bố theo user, bài, cặp

| Đại lượng | Min | P25 | Trung vị | TB | P75 | P95 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| User: lượt nghe | 500 | 1.632,5 | 3.505 | 5.176,9 | 6.960 | 15.060,5 | 41.110 |
| User: bài khác nhau | **157** | 857,5 | 1.571,5 | 2.093,7 | 2.788,8 | 5.334,7 | **18.515** |
| User: nghệ sĩ khác nhau | 20 | 199,5 | 326,5 | 438,1 | 564,8 | 1.127,4 | 2.725 |
| User: tỷ lệ nghe lại | 0,3% | 37,0% | 52,7% | 50,5% | 65,8% | 78,4% | 89,9% |
| User: số ngày hoạt động | 20 | 118 | 237 | 309,9 | 427 | 807,4 | 1.298 |
| Bài: lượt nghe | 1 | 2 | 5 | 11,0 | 10 | 39 | 1.016 |
| Bài: user khác nhau | **1** | 1 | **2** | 4,45 | 4 | 16 | **235** |
| Nghệ sĩ: user khác nhau | 1 | 1 | 2 | 8,2 | 4 | 34,8 | 545 |
| Cặp user–bài: số lần nghe | 1 | 1 | 1 | 2,47 | 3 | 8 | 172 |

Cặp user–bài: 54,6% nghe đúng 1 lần, 33,1% 2–4 lần, 9,2% 5–9 lần, 3,1% ≥10 lần.

## 4. Long tail

- Gini theo lượt nghe/bài **0,64**; theo số user/bài 0,60.
- Top 1% bài chiếm 18,2% lượt; top 10% chiếm 54,4%; top 20% chiếm 68,9%.
- 30.717 bài (8,0%) đủ cho 50% lượt; 127.595 bài (33,3%) cho 80% lượt.

| Số user nghe bài | % số bài | % lượt nghe |
| --- | --- | --- |
| 1 | 39,68% | 12,58% |
| 2–4 | 37,82% | 20,34% |
| 5–9 | 12,92% | 16,25% |
| 10–49 | 8,83% | 36,15% |
| ≥50 | 0,75% | 14,67% |

![Long tail](statistics/cf/long_tail.png)

## 5. Phiên và thời gian

- 421.396 phiên, **mọi phiên đúng 10 lượt**; khoảng nghỉ giữa hai phiên liên tiếp luôn
  > 20 phút (nhỏ nhất 20,02 phút). Phiên kéo dài trung vị 41,3 phút. Dữ liệu đã được tác
  giả cắt/chọn 10 bài/phiên; không dùng để suy ra độ dài phiên tự nhiên.
- Trung vị mỗi phiên có 3 bài mới với user; **23,8% phiên không có bài mới nào**.
- Lượt nghe tăng dần từ 2005 đến 2009 (2008: 1,29 triệu lượt). Tỷ lệ lượt là lần đầu
  user nghe bài giảm từ ~80% (đầu log) và ổn định khoảng 37–40% từ 2007.

![Theo tháng](statistics/cf/monthly.png)

## 6. Completion ratio

Thiếu 32,36%. Trên phần có giá trị: trung vị 1,0; 56,31% bằng 1; chỉ 0,93% < 0,2 và
2,70% < 0,5. Trung bình lần nghe đầu 0,939, nghe lại 0,941. Vì được suy ra từ khoảng
cách timestamp và gần như không phân biệt hành vi, **chưa dùng làm trọng số CF**.
(Tài liệu nguồn ghi 78,57% bằng 1,0; không tái hiện được.)

## 7. Mô phỏng chia theo thời gian và mục tiêu "bài mới"

Mốc T1/T2 = phân vị 70%/85% thời điểm bắt đầu phiên: **T1 = 08/06/2008**,
**T2 = 30/11/2008**. Phiên không bị cắt đôi; 21 phiên giao mốc bị loại.

| Phần | Lượt | Phiên | User | Bài | Độ thưa |
| --- | --- | --- | --- | --- | --- |
| Train | 2.949.710 | 294.971 | 706 | 331.518 | 99,47% |
| Validation | 631.940 | 63.194 | 666 | 178.400 | 99,68% |
| Test | 632.100 | 63.210 | 689 | 173.641 | 99,68% |

- 84 user ngừng hoạt động trước T1; 107 user trong test không có lịch sử train
  (41 user xuất hiện lần đầu sau T2) → cold-start user, báo cáo riêng.
- **Bài mục tiêu trong test** (bài user chưa từng nghe trước phiên): 228.669.
  71,6% phiên test có ≥1 bài mới; với phiên test đầu tiên của 582 user có lịch sử train,
  76,8% có ≥1 bài mới, trung vị 4 bài mới/phiên.

| Số user nghe bài mục tiêu trong train | % bài mục tiêu test |
| --- | --- |
| 0 (CF không thể gợi ý) | 22,24% |
| 1 | 10,48% |
| 2–4 | 19,01% |
| 5–9 | 14,54% |
| 10–49 | 27,29% |
| ≥50 | 6,45% |

- Bài mục tiêu hiếm khi là bài phổ biến: chỉ 0,67% nằm trong top-100, 4,45% trong
  top-1.000, 20,1% trong top-10.000 bài nhiều lượt nhất của train → MostPopular sẽ yếu.
- **64,4% bài mục tiêu thuộc nghệ sĩ user đã nghe trước đó** → tín hiệu nghệ sĩ mạnh.
- Jaccard tập nghệ sĩ train vs test của mỗi user: trung vị 0,157 → sở thích thay đổi
  theo thời gian, ủng hộ thử trọng số gần đây.

![Độ hỗ trợ bài mục tiêu](statistics/cf/test_target_support.png)

## 8. Ngưỡng lọc tính trên train và cái giá trên test

| Bài ≥ k user (train) | Bài train | % lượt train giữ | Độ thưa train | % bài mục tiêu test còn gợi ý được |
| --- | --- | --- | --- | --- |
| 1 (không lọc) | 331.518 | 100% | 99,47% | 77,76% |
| 2 | 181.136 | 84,79% | 99,15% | 67,28% |
| 3 | 114.930 | 74,89% | 98,82% | 59,13% |
| 5 | 61.233 | 62,13% | 98,20% | 48,27% |
| 10 | 25.260 | 45,53% | 96,93% | 33,74% |

Lọc làm ma trận bớt thưa nhưng mất nhanh phần bài mục tiêu có thể gợi ý; vì vậy lọc
là một thí nghiệm có báo cáo độ phủ, không phải bước tiền xử lý bắt buộc.

## 9. Hệ quả cho việc dùng dữ liệu với CF

1. **Ma trận:** user × bài, giá trị là số lần nghe trong train; confidence
   `1 + α·log(1 + count)` vì 54,6% cặp chỉ nghe 1 lần còn đuôi tới 172 lần.
2. **Mục tiêu và đầu ra:** loại toàn bộ bài user đã nghe khỏi Top-10 (khớp yêu cầu cô);
   nhãn = bài mới trong phiên kế tiếp.
3. **Giới hạn của CF:** 22,24% bài mục tiêu không có trong train và 10,48% chỉ có 1 user
   → trần Recall của CF thuần thấp hơn 1; báo cáo độ phủ cùng metric.
4. **Long tail:** mục tiêu chủ yếu là bài không phổ biến; cần đo thêm độ phủ catalog
   / mức phổ biến của danh sách gợi ý, không chỉ Recall/NDCG.
5. **Cold-start:** user không có lịch sử train và bài chưa có trong train nằm ngoài
   CF; để dành cho nhánh multimodal/khảo sát ban đầu ở giai đoạn sau.
