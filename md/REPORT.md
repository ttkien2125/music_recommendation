# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026

Dữ liệu: MMMR-Data-LLM (LastFM-1K). Mọi số liệu trong báo cáo được sinh tự động từ kết quả thí nghiệm; cách chạy lại được trình bày ở Phụ lục B.

**Mục lục:** 1. Giới thiệu bài toán · 2. Dữ liệu và bias · 3. Tín hiệu khai thác cho lọc cộng tác (D1–D7) · 4. Phương pháp · 5. Thiết kế đánh giá offline và online · 6. Kết quả và thảo luận · 7. Hệ thống thử nghiệm · 8. Dữ liệu, gói phần mềm và phương pháp sử dụng lại · 9. Khó khăn và cách giải quyết · 10. Kết luận và hướng phát triển · Phụ lục A. Quy trình chọn tham số · Phụ lục B. Tham số đã chốt và cách chạy lại

## 1. Giới thiệu bài toán

### 1.1 Bài toán thực tế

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

### 1.2 Kết quả chính

- Theo góp ý của giảng viên, nhóm chưa tận dụng hết dữ liệu cho lọc cộng tác (CF), nhất là dữ liệu phiên. Vì vậy, nhóm giữ Implicit ALS làm nền và bổ sung các nguồn dữ liệu chưa được sử dụng: D1 (dữ liệu mới), D2 (nghệ sĩ), D3 (phiên: vector phiên, ItemKNN-phiên, Markov chuyển tiếp), D4 (độ mới), D5 (giờ nghe).
- **Kết quả chính thức trên tập kiểm tra (chấm một lần), NDCG@10:** kịch bản A 0,0200 so với ALS gốc 0,0036 (×5,5); kịch bản B 0,2174 so với 0,0018 (×124); ở B, 34,5% người dùng có ít nhất một bài mới trúng trong Top-10.
- **So với bài báo gốc** (arXiv:2606.00125, LLM đa phương thức), theo protocol tái hiện (kịch bản C, biến thể chính: đoán mọi vị trí trong phiên kiểm tra; mục 6.2 trình bày thêm biến thể chỉ đoán bài cuối phiên): NDCG@10 của nhóm đạt 0,189 (Top-50K) / 0,301 (toàn kho) so với 0,158; Recall@10 đạt 0,219 / 0,349 so với 0,327.
- Hai nguồn đóng góp lớn nhất là ưa thích nghệ sĩ theo ngữ cảnh và dữ liệu phiên (ItemKNN-phiên, Markov). Độ mới giúp ở mức vừa phải; giờ nghe giúp rất ít; việc ghép nghệ sĩ trực tiếp vào ALS và trừ điểm phổ biến (β) không cải thiện kết quả.
- **Long tail:** ALS gốc chỉ trúng bài có từ 10 người nghe trở lên. Nhờ chấm điểm qua nghệ sĩ và phiên, mô hình nhóm trúng được cả bài ít người nghe: ở B, Recall@10 đạt 0,127 với bài chưa ai nghe trong dữ liệu học và 0,150 với bài có 1 người nghe (ALS gốc: 0), độ phủ catalog tăng gần gấp đôi. Việc trừ điểm bài phổ biến (β) không cải thiện kết quả trên validation nên không được dùng (mục 6.6).

- **Gợi ý cập nhật sau từng bài trong phiên** (theo góp ý của giảng viên): chỉ một bài đầu phiên đã nâng NDCG@10 trên tập validation từ 0,022 lên 0,178; sau 5 bài đạt 0,234, không cần huấn luyện lại.
- **Đánh giá theo bài giảng L8:** mô hình nhóm đứng đầu ở cả 6 metric độ chính xác (Precision, Recall, MAP, NDCG, MRR, Hit) và vẫn đứng đầu sau khi hiệu chỉnh popularity bias bằng IPS.
- **Bias:** dữ liệu lệch mạnh về bài phổ biến (10% số bài chiếm 54% lượt nghe) và về thứ tự album (52% bài nghe liền nhau cùng nghệ sĩ). Mô hình gợi ý 100% bài của nghệ sĩ người dùng đã biết, trong khi 25%–36% đáp án là nghệ sĩ mới. Ứng dụng có ba chế độ dành 0, 3 hoặc 8 vị trí cho nghệ sĩ mới; thử nghiệm online với người dùng đánh giá một danh sách 5 + 2 + 3 (mô hình chính, nghệ sĩ mới, kho bài mới; mục 5.13).

- **v2: bổ sung nghệ sĩ tương tự và thể loại từ Deezer, cùng bộ tham số riêng cho người dùng mới.** Tham số chỉ được chọn trên validation, tập kiểm tra được đánh giá một lần. Với người dùng có lịch sử, A không đổi (từ 0,0200 thành 0,0198); B tăng từ 0,2174 lên 0,2238 (+2,9%, có ý nghĩa), nhưng phần tăng đến từ việc chọn lại trọng số Markov chứ không từ Deezer (β = 0, thể loại = 0 ở A và B). Người mới giữa phiên (Bcold): tăng từ 0,2169 lên 0,2223 (có ý nghĩa). Người mới đầu phiên (Acold): độ chính xác tăng không có ý nghĩa thống kê, nhưng số nghệ sĩ khác nhau trong top-10 tăng từ 1,95 lên 3,66 và 56% bài là nghệ sĩ người dùng chưa chọn.
- **Kịch bản C với v2:** NDCG@10 Top-50K từ 0,184 lên 0,186, toàn kho từ 0,298 lên 0,306 (bài báo 0,158; biến thể đoán bài cuối phiên, dùng để so sánh v1 với v2; mục 6.2).
- **Kho bài mới cho thử nghiệm online:** 127.694 bài phát hành từ 2010 của 10.716 nghệ sĩ (Âu Mỹ, K-pop, V-pop, quốc tế), thu thập từ Deezer. Trong thử nghiệm với người dùng, 3 trên 10 bài của mỗi danh sách lấy từ kho mới, chọn theo gu (mục 5.13); khi sử dụng bình thường, khối gợi ý bài mới phát hành (5 bài) trộn bài theo gu với bài mới phổ biến (interleaving).
- **Thử nghiệm online với người dùng thực** (43 người, 318 danh sách, mục 5.13): ở 18 người có nghệ sĩ trong kho cũ, bài mô hình chính được ♥ 61%, bài nghệ sĩ mới 54%; chênh lệch nghiêng về mô hình chính nhưng chưa đủ bằng chứng (H1). Bài kho mới được ♥ nhiều hơn bài kho cũ chủ yếu ở người không có nghệ sĩ nào trong kho cũ (+34,8 điểm); giới hạn chính là độ cũ của dữ liệu 2005–2009.

### 1.3 Ba kịch bản đánh giá

| Kịch bản | Câu hỏi | Đáp án | Danh sách xếp hạng |
| --- | --- | --- | --- |
| **A — đầu phiên** | Người dùng vừa mở phiên mới: gợi ý 10 bài | Bài mới đối với người dùng trong phiên đó | Toàn kho 382.727 bài, bỏ bài đã nghe |
| **B — giữa phiên** | Người dùng đã nghe 3 bài đầu phiên: gợi ý 10 bài | Bài mới ở lượt 4–10 | Như A |
| **C — protocol bài báo** | Đoán **bài kế tiếp** trong phiên | 1 bài, được phép là bài đã nghe | Top-50K hoặc toàn kho |

Dữ liệu được chia theo thời gian: ở A/B, mô hình học trên các phiên trước 08/06/2008, tham số được chọn trên đoạn đến 30/11/2008 và tập kiểm tra bắt đầu từ 30/11/2008 (mô hình được học lại trên train + validation trước khi chấm tập kiểm tra). Kịch bản C dùng mốc phân vị 90% (26/01/2009) và tập validation gồm 81 người dùng chọn ngẫu nhiên như bài báo. Độ đo: Recall@K, NDCG@K (A/B: K = 10, IDCG tính trên toàn bộ đáp án; C: K ∈ {5, 10, 20}). **Tập kiểm tra chỉ được chấm một lần cho mỗi kịch bản**, sau khi tham số đã được cố định. Quy tắc đầy đủ được trình bày ở chương 5.

## 2. Dữ liệu và bias

Nguồn dữ liệu: tệp `Completion Ratio/user_sessions_with_completion.csv` của bộ MMMR-Data-LLM (LastFM-1K).
Các thống kê trong chương này được tính trực tiếp trên toàn bộ tệp dữ liệu.

### 2.1 Quy mô và chất lượng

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

### 2.2 Phân bố và long tail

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

### 2.3 Mục tiêu "bài mới" và giới hạn của CF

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


### 2.4 Bias trong dữ liệu (theo bài giảng L8)

Bài giảng L8 nêu năm loại bias của dữ liệu hệ gợi ý. Bảng dưới đo từng loại trên toàn bộ dữ liệu nghe và nêu cách nhóm xử lý. Ảnh hưởng của các loại bias lên kết quả được phân tích ở mục 6.5–6.8.

| Loại bias | Bằng chứng trong dữ liệu | Ảnh hưởng | Nhóm xử lý |
| --- | --- | --- | --- |
| **Phổ biến (popularity)** | 10% số bài chiếm 54,4% lượt nghe (1%: 18,2%); Gini 0,64; 39,7% số bài chỉ 1 người nghe, 90,4% dưới 10 người | MostPop và ALS gốc kéo về bài phổ biến, gần như không trúng bài mới | Chấm theo nhóm long tail; Recall hiệu chỉnh IPS (mục 6.6); thử trừ điểm phổ biến β (không giúp) |
| **Tiếp xúc (exposure)** | Nhật ký chỉ ghi bài người dùng đã nghe; không có nhật ký hiển thị, không có phản hồi âm | Không nghe ≠ không thích; metric offline coi mọi bài chưa nghe là sai | IPS với độ phổ biến làm xấp xỉ xác suất được thấy (giả định); thử nghiệm online thu phản hồi thích / không thích (mục 5.13) |
| **Vị trí / thứ tự (position)** | 51,7% bài nghe liền nhau cùng nghệ sĩ; với 39.536 bài có ≥ 20 lượt chuyển tiếp, bài kế tiếp phổ biến nhất chiếm trung bình 35,7%; chuyển tiếp nhiều nhất: *Radiohead — Nude* → *Radiohead — Weird Fishes/Arpeggi* (426 lần, đúng thứ tự album) | Markov và ItemKNN-phiên học được thứ tự album: nguồn chính của kết quả ở B và C | Giữ vì là quy luật nghe thật (mục 6.10); tách đáp án lặp và mới ở C (mục 6.2); interleaving khử thiên lệch vị trí trên danh sách hiển thị |
| **Vòng phản hồi (feedback loop)** | Dữ liệu 2005–2009 được thu khi Last.fm đã có radio và gợi ý riêng | Mô hình có thể học lại gu của hệ thống cũ; nếu học lại từ phản hồi trên ứng dụng, bong bóng nghệ sĩ quen tự khuếch đại | Chia theo thời gian; phản hồi trên ứng dụng chỉ dùng để đánh giá, không đưa vào huấn luyện |
| **Khám phá (exploration)** | 25%–36% bài đáp án thuộc nghệ sĩ người dùng chưa nghe | Mô hình nhóm gợi ý 100% nghệ sĩ quen (mục 6.5) | Chế độ khám phá (mục 6.8), thử nghiệm online |
| *Mức độ hoạt động của người dùng* | 10% người dùng chiếm 32,2% lượt nghe; 50% người dùng ít nghe nhất chiếm 17,1% | Nếu đánh giá theo lượt nghe, người dùng nghe nhiều sẽ chi phối | Mỗi người dùng đúng một truy vấn; kết quả theo nhóm người dùng (mục 6.7) |
| *Thời gian* | 82% lượt nghe rơi vào 2006–2008; T1/T2 là Chủ nhật | Thói quen thay đổi; lệch tỷ lệ cuối tuần giữa tập validation và tập kiểm tra | D1 học lại trước khi đánh giá trên tập kiểm tra; D4 độ mới |

Ngoài ra, 60% lượt nghe là nghe lại bài đã nghe. Kịch bản A/B chỉ đánh giá trên bài mới nên kết quả không bị phần này thổi phồng; kịch bản C (protocol của bài báo) tính cả bài nghe lại (mục 6.2).

## 3. Tín hiệu khai thác cho lọc cộng tác (D1–D7)

Với mỗi nguồn dữ liệu, nhóm dùng một số đo để kiểm tra nguồn đó có mang tín hiệu hay không. Các số đo chỉ dùng dữ liệu học (train, trước 08/06/2008) và truy vấn validation (A: 596, B: 595); đáp án của tập kiểm tra không được sử dụng. Mức cải thiện tương ứng khi đưa từng nguồn vào mô hình được trình bày ở mục 6.3.

### 3.1 Tóm tắt

| Nguồn | Số đo chính (validation) | Tín hiệu | Kết quả trong mô hình |
| --- | --- | --- | --- |
| D1 dữ liệu mới | 17,8% đáp án A chưa có dữ liệu học; bài mới liên tục xuất hiện | Có | +20–28% NDCG trên tập kiểm tra |
| D2 nghệ sĩ | 59,3% (A) / 75,2% (B) đáp án thuộc nghệ sĩ người dùng đã nghe | **Mạnh** | ưa thích nghệ sĩ: ×2,5 (A), ×17 (B) |
| D3 phiên | 46,7% đáp án B cùng nghệ sĩ với 3 bài đầu phiên, so với 7,7% (A, phiên trước) | **Mạnh ở B** | ItemKNN +45% (B), +7% (A) |
| D3c thứ tự | 22,5% bài kế tiếp đúng là “bài hay đi sau nhất” trong train | **Mạnh** | Markov là thành phần chính ở C |
| D4 độ mới | 32,1% đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất / 59,3% toàn bộ lịch sử | Vừa | +24% (A) |
| D5 giờ nghe | cosine phân bố nghệ sĩ cùng khung giờ 0,590 so với khác khung 0,545 | Yếu | +2% (A) |
| D6 nội dung | phủ 13,0% số bài, nhưng chỉ 21,1% đáp án B chưa có dữ liệu học | Hẹp, có rủi ro rò rỉ | Giai đoạn 2 |
| D7 thể loại, nghệ sĩ tương tự (Deezer, v2) | 95,9% trong 16.145 nghệ sĩ kho cũ đã tra khớp Deezer; ở mức nghệ sĩ nên phủ cả bài ít người nghe | Yếu khi có lịch sử, có ích khi thiếu | β = thể loại = 0 ở A, B; dùng cho người dùng mới (mục 6.11) và ở C (trọng số thể loại 4) |

### 3.2 D1 — Dữ liệu mới (học lại trước khi chấm tập kiểm tra)

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Bài mới liên tục xuất hiện; một phần trong số đó đã có người nghe ngay trước thời điểm gợi ý nhưng sau mốc học, và việc học lại với dữ liệu mới nhất (D1) nắm bắt được phần này. Trên tập kiểm tra, D1 còn bổ sung 66 người dùng có dữ liệu học (số truy vấn tăng từ 580 lên 646).

### 3.3 D2 — Nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

Đa số bài mới mà người dùng nghe thuộc về nghệ sĩ họ đã biết; thông tin nghệ sĩ còn cho phép chấm điểm phần lớn các bài chưa ai nghe. Đây là lý do thành phần “ưa thích nghệ sĩ” đóng góp lớn nhất.

### 3.4 D3 — Phiên nghe

| Đáp án validation … | A | B |
| --- | --- | --- |
| cùng nghệ sĩ với phiên trước (1) | 7,7% | 8,2% |
| là láng giềng ItemKNN của phiên trước (1) | 3,8% | 3,7% |
| cùng nghệ sĩ với 3 phiên trước | 12,8% | 13,8% |
| là láng giềng ItemKNN của 3 phiên trước | 6,4% | 6,4% |
| cùng nghệ sĩ với 5 phiên trước | 17,6% | 18,9% |
| là láng giềng ItemKNN của 5 phiên trước | 9,0% | 8,9% |
| cùng nghệ sĩ với 3 bài đầu phiên | — | 46,7% |
| là láng giềng ItemKNN của 3 bài đầu phiên | — | 31,0% |
| cùng nghệ sĩ với 3 bài đầu hoặc phiên trước | — | 49,2% |

![Phiên](results/figures/signals_session.png)

Ba bài đầu của chính phiên đó mang tín hiệu mạnh hơn nhiều so với các phiên trước, do đó kịch bản B dễ hơn A và D3 cải thiện B nhiều hơn hẳn.

### 3.5 D3c — Thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | 29,6% |
| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài người dùng đã từng nghe | 62,6% |

Một nửa số cặp liền nhau có cùng nghệ sĩ; 29,6% cặp đã từng xuất hiện đúng thứ tự trong train, và chỉ riêng việc đoán “bài hay đi sau nhất” đã đúng 22,5% (trong khi chọn ngẫu nhiên từ hàng trăm nghìn bài cho tỷ lệ gần như bằng 0). Đây là dấu hiệu người dùng nghe lại theo album/playlist, và cũng là lý do Markov mạnh ở kịch bản C (đoán bài kế tiếp).

### 3.6 D4 — Độ mới

| Kịch bản A, đáp án validation | Tỷ lệ |
| --- | --- |
| nghệ sĩ đáp án đã nghe trong 30 ngày trước | 21,2% |
| nghệ sĩ đáp án đã nghe trong 90 ngày trước | 32,1% |
| nghệ sĩ đáp án đã nghe trong 365 ngày trước | 50,9% |
| nghệ sĩ đáp án đã nghe (bất kỳ lúc nào) | 59,3% |
| chỉ nghe nghệ sĩ đó từ hơn 365 ngày trước | 8,4% |

![Độ mới](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ người dùng đã biết, 85,8% là nghệ sĩ đã nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; lịch sử cũ hơn một năm đóng góp ít, nên việc giảm trọng số lượt nghe cũ (τ = 90 ngày) có ích.

### 3.7 D5 — Giờ nghe (giờ địa phương ước lượng)

| Khung giờ | 0–5h | 6–11h | 12–17h | 18–23h |
| --- | --- | --- | --- | --- |
| Tỷ lệ lượt nghe (train) | 9,9% | 15,2% | 36,1% | 38,9% |

| Cosine phân bố nghệ sĩ (chia đôi ngẫu nhiên lượt nghe mỗi người dùng) | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1338 |

| Tỷ lệ cuối tuần | |
| --- | --- |
| tất cả phiên (toàn bộ nhật ký) | 27,3% |
| phiên validation | 27,1% |
| truy vấn validation A | 39,8% |
| truy vấn tập kiểm tra A | 18,7% |

Hai nửa được chia theo phiên (không theo lượt nghe) để tránh so sánh một phiên với chính nó. Chênh lệch giữa cùng khung và khác khung là 0,045: gu nghe có thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống nhau, nên D5 giúp ít (+2% ở A) vì vector khung giờ gần trùng với vector dài hạn. Truy vấn validation lệch về cuối tuần và truy vấn kiểm tra lệch về ngày thường do T1, T2 đều là Chủ nhật.

### 3.8 D6 — Nội dung (audio, lời bài hát, metadata) — chỉ thống kê

| Nguồn | bài | lượt nghe | đáp án val A | đáp án val A chưa có dữ liệu học | đáp án val A, 1 người nghe | đáp án val A, 2–4 người nghe | đáp án val B | đáp án val B chưa có dữ liệu học | đáp án val B, 1 người nghe | đáp án val B, 2–4 người nghe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 20,7% | 5,7% | 18,9% | 53,3% | 21,3% | 4,6% | 18,2% |
| audio | 13,0% | 58,7% | 53,2% | 20,5% | 5,7% | 18,8% | 52,7% | 21,1% | 4,6% | 18,0% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 17,9% | 5,7% | 16,5% | 48,6% | 18,0% | 4,6% | 16,3% |

- Dữ liệu nội dung phủ khoảng 13% số bài nhưng chiếm phần lớn lượt nghe (các bài phổ biến). Với bài ít người nghe, nơi CF yếu, độ phủ thấp, nên thông tin nghệ sĩ (D2) hữu ích hơn nội dung ở giai đoạn 1.
- **Nguy cơ rò rỉ dữ liệu:** Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký (kể cả giai đoạn kiểm tra); việc một bài có nội dung ngầm cho biết bài đó sẽ phổ biến. Dấu hiệu thể hiện ngay trong bảng: đáp án chưa ai nghe trong train lại có nội dung nhiều hơn đáp án có 1 người nghe, vì chúng trở nên phổ biến về sau. Ở giai đoạn 2, chỉ được dùng giá trị của nội dung, không dùng thông tin bài có nội dung hay không.

### 3.9 D7 — Thể loại và nghệ sĩ tương tự (nguồn ngoài, v2)

Bộ dữ liệu gần như không có thông tin thể loại: genre/tag chỉ có trong metadata, phủ khoảng 13% số bài (D6). Phiên bản v2 bổ sung dữ liệu từ Deezer theo tên nghệ sĩ: 20 thể loại gốc (theo album) và danh sách 20 nghệ sĩ "related" của mỗi nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ kho cũ đã tra cứu (các nghệ sĩ nhiều người nghe) khớp được với một nghệ sĩ trên Deezer. Do ở mức nghệ sĩ, thông tin này phủ cả các bài ít người nghe, nơi D6 còn thiếu. Biến thể *fine* ghép thêm genre/tag từ metadata của bộ dữ liệu; biến thể *coarse* chỉ dùng 20 thể loại của Deezer. Công thức được trình bày ở mục 4.5.

Khác với D1–D6, nguồn này không có số đo riêng; tín hiệu được đánh giá qua trọng số được chọn trên validation cho từng kịch bản (giá trị 0 nghĩa là không có cải thiện đo được).

| Kịch bản | Nghệ sĩ tương tự (β) | Thể loại (gen_w) |
| --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 |
| B — giữa phiên, có lịch sử | 0 | 0 |
| Acold — người dùng mới, đầu phiên | 4 | 0,5 (fine) |
| Bcold — người dùng mới, giữa phiên | 0,25 | 0,5 (coarse) |
| C — bài kế tiếp (protocol bài báo) | 0 | 4 (coarse) |

- **Có lịch sử (A, B):** validation chọn β = 0 và trọng số thể loại = 0. Lịch sử nghệ sĩ dài (D2) đã phản ánh sở thích của người dùng; thể loại và nghệ sĩ tương tự không mang lại cải thiện đo được.
- **Người dùng mới (Acold, Bcold):** cả hai tín hiệu đều được chọn; tác dụng chủ yếu là mở rộng sang các nghệ sĩ người dùng chưa chọn (tăng đa dạng nghệ sĩ ở đầu phiên, tăng độ chính xác ở giữa phiên; mục 6.11).
- **Bài kế tiếp (C):** thể loại là tín hiệu Deezer duy nhất được chọn (trọng số 4, β = 0); NDCG@10 trên validation của bộ v1 là 0,206, của bộ v2 là 0,209 (KTC 95% của hiệu 0,0015 … 0,0048); do bộ v2 còn chọn lại một số trọng số khác (mục 4.5), hiệu này không chỉ đến từ thể loại. Kết quả trên tập kiểm tra được trình bày ở mục 6.2.
- **Rò rỉ nhỏ:** thể loại và nghệ sĩ tương tự của Deezer là dữ liệu hiện tại, có chứa các quan hệ hình thành sau 2009 (nhưng không chứa lượt nghe của người dùng Last.fm). Chỉ tên nghệ sĩ được gửi tới Deezer.


### 3.10 Cách tính

- Đáp án là bài mới đối với người dùng trong phiên truy vấn validation (A) hoặc ở lượt 4–10 (B), theo protocol.
- “Chưa có dữ liệu học” = 0 người nghe trong train. ItemKNN: top-100 láng giềng mỗi bài, học trên train.
- D3c: cặp liền nhau trong cùng phiên validation; “bài hay đi sau nhất” = bài có số lần đi sau lớn nhất trong train.
- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; cosine tính trên người dùng có ≥ 50 lượt nghe ở mỗi nửa của mỗi nhóm.

## 4. Phương pháp

### 4.1 Đối chiếu với bài giảng

| Bài giảng | Kỹ thuật | Trong hệ thống của nhóm |
| --- | --- | --- |
| L2–L3 Lọc cộng tác | Phân tích ma trận cho phản hồi ngầm (Weighted ALS); fold-in người dùng mới | **Implicit ALS** (Hu, Koren & Volinsky 2008) làm nền; fold-in để cập nhật vector người dùng theo phiên gần nhất, khung giờ, và cho người dùng mới |
| L4 Gợi ý dựa trên nội dung | Hồ sơ người dùng theo thuộc tính của bài | **Ưa thích nghệ sĩ**: hồ sơ người dùng là phân bố nghệ sĩ trong lịch sử, phiên gần nhất và phiên hiện tại. Nội dung audio, lời bài hát (D6) chỉ được thống kê (chương 3): phủ 13% số bài và có dấu hiệu rò rỉ, nên không dùng |
| L5 Gợi ý dựa trên tri thức | Hỏi trực tiếp nhu cầu, sở thích | Biểu mẫu cho người dùng mới: chọn nghệ sĩ/bài yêu thích, chuyển thành lịch sử giả rồi fold-in (4.4) |
| L6 Gợi ý dựa trên phiên | Item-to-item similarity trên phiên; xác suất có điều kiện theo thứ tự | **ItemKNN-phiên** (cosine đồng xuất hiện trong phiên, 100 láng giềng mỗi bài); **Markov chuyển tiếp** (đếm bài *i* nghe ngay sau bài *j*) |
| L7 Kết hợp các kỹ thuật | Lai song song có trọng số; lai chuyển dịch; lai kết hợp ở giao diện | Tổng có trọng số các thành phần trên (4.2); đổi bộ trọng số theo số bài trong phiên (4.3); trộn danh sách chính xác/khám phá trên giao diện (4.3) |
| L8 Đánh giá | Offline, online, bias | Chương 5 và 6 |
| L6, L9–L10 Học sâu (RNN, SASRec, học tương phản) | Mô hình chuỗi nơ-ron | Chưa dùng; lý do và hướng tiếp ở chương 10 |

Nguyên tắc lựa chọn: một thành phần chỉ được thêm khi số đo trên dữ liệu (chương 3) cho thấy có tín hiệu,
và chỉ được giữ khi làm tăng NDCG@10 trên validation (Phụ lục A). Nhờ vậy, mô hình gồm các thành phần đơn
giản, mỗi thành phần đều giải thích được và có thể dùng làm lý do gợi ý.

Nhóm chưa dùng học sâu vì ở giữa phiên, các thành phần đếm (ItemKNN, Markov) đã nắm được quy luật mạnh nhất
là thứ tự album; các nghiên cứu so sánh cho thấy baseline đơn giản được tinh chỉnh tốt thường ngang bằng
hoặc tốt hơn mạng nơ-ron trong gợi ý theo phiên (mục 6.9). Nhóm ưu tiên đánh giá kỹ mô hình hiện có thay vì
thêm mô hình khi chưa chỉ ra được lỗ hổng cụ thể mà mô hình mới sẽ lấp.

### 4.2 Các thành phần và công thức chấm điểm

Cả ba kịch bản dùng chung một bộ chấm điểm; dữ liệu được đưa vào mô hình theo ba cách:

| Cách | Nguồn dữ liệu | Cách thực hiện |
| --- | --- | --- |
| Đổi dữ liệu học của ALS | D1, D4 | Học thêm nhật ký validation trước khi chấm tập kiểm tra; giảm trọng số lượt nghe cũ `exp(−tuổi/τ)` |
| Đổi vector người dùng lúc gợi ý | D3a, D5 | `u = (1−λ−γ)·u_dài hạn + λ·u_phiên gần nhất + γ·u_cùng khung giờ` (fold-in, không học lại) |
| Cộng điểm có trọng số | Nghệ sĩ (D2), D3b, D3c | `+ log(ưa thích nghệ sĩ) + ItemKNN-phiên + log(1 + Markov)` |

```
điểm(u, i) = w_ALS·z(u·v_i) + w_ns·log(ưa thích nghệ sĩ(i)) + w_knn·Σ sim_phiên(j, i)
           + w_mk·log(1 + số lần [bài vừa nghe → i]) + w_lặp·log(1 + số lần u đã nghe i) + w_pop·log(1 + pop(i))
```

- **ItemKNN-phiên (D3b):** hai bài hay xuất hiện trong cùng một phiên được coi là giống nhau (cosine, 100 láng giềng/bài).
- **Markov (D3c):** đếm số lần bài *i* được nghe ngay sau bài *j* trong các phiên học.
- **Ưa thích nghệ sĩ:** phân bố nghệ sĩ trong lịch sử, phiên gần nhất và (ở B) 3 bài đầu phiên.
- Mọi cấu trúc chỉ học từ dữ liệu học của chế độ tương ứng; trọng số được chọn trên validation. Khi mọi trọng số phụ bằng 0, mô hình trùng khớp với ALS gốc (được xác nhận bằng kiểm thử tự động).

### 4.3 Kiểu lai ghép (bài giảng L7)

1. **Lai song song có trọng số.** Điểm cuối là tổng có trọng số của các thành phần (4.2). Trọng số được chọn
   trên validation bằng tìm kiếm lưới (grid search, Phụ lục A), không học động theo từng người dùng.
2. **Lai chuyển dịch.** Hệ thống có hai bộ trọng số: bộ A khi phiên chưa có bài nào (chỉ dựa vào lịch sử,
   ALS và nghệ sĩ đóng vai trò chính) và bộ B từ bài đầu tiên của phiên (ItemKNN-phiên, Markov và nghệ sĩ
   trong phiên đóng vai trò chính). Tiêu chí chuyển là số bài đã nghe trong phiên; mục 6.4 kiểm tra quy tắc
   này cho 0–5 bài.
3. **Lai kết hợp ở giao diện.** Chế độ *khám phá* giữ tối đa m = 2 bài của nghệ sĩ quen, các chỗ còn lại là
   bài tốt nhất của từng nghệ sĩ mới (mục 6.8). Trong thử nghiệm online, mỗi danh sách trộn 5 bài
   mô hình chính, 2 bài nghệ sĩ mới và 3 bài kho mới, được xáo thứ tự (mục 5.13).

### 4.4 Gợi ý trực tuyến trong hệ thống thử nghiệm

Hệ thống thử nghiệm (chương 7) dùng đúng công thức chấm điểm của benchmark (bộ đánh giá offline), được cài
đặt lại để xử lý từng yêu cầu riêng lẻ:

- **Không huấn luyện lại khi người dùng nghe thêm bài.** Mỗi yêu cầu gồm lịch sử và các bài trong phiên;
  vector người dùng được cập nhật bằng fold-in, còn ItemKNN, Markov và ưa thích nghệ sĩ chỉ là phép tra bảng.
  Thời gian trả lời 0,03–0,08 giây.
- **Mô hình triển khai** được học một lần trên toàn bộ nhật ký nghe với đúng bộ siêu tham số đã chọn (khoảng
  30 giây). Mọi số liệu đánh giá vẫn chỉ lấy từ benchmark.
- **Kiểm tra tương đương:** trên 40 truy vấn validation cho mỗi trường hợp (A, B, Acold, Bcold, cả v1 và v2),
  top-10 của ứng dụng trùng hoàn toàn với bộ chấm benchmark; chênh lệch điểm ≤ 7,6·10⁻⁶.
- **Tham số theo tình huống (v2, mục 4.5):** phiên rỗng dùng bộ A, từ 1 bài dùng bộ B; người dùng mới (nhập
  qua biểu mẫu) dùng Acold / Bcold. Phiên không giới hạn số bài: 9 bài gần nhất được coi là phiên, các bài cũ
  hơn được gộp vào lịch sử.
- **Người dùng mới:** nghệ sĩ/bài được chọn chuyển thành lịch sử giả (bài đã chọn, lặp `w_song` lần, cùng 5 bài
  nổi bật của mỗi nghệ sĩ đã chọn), rồi được fold-in vào ALS và xử lý như một người dùng bình thường.
- **Lý do gợi ý** lấy từ thành phần đóng góp nhiều điểm nhất cho bài đó: Markov ("thường được nghe ngay sau
  *X*, n lần"), ItemKNN ("hay được nghe cùng phiên với *X*"), nghệ sĩ ("bạn đã nghe n lượt của *X*"), nghệ sĩ tương tự
  ("*Y* giống *X*, nghệ sĩ bạn đang nghe"), thể loại, ALS ("người có gu giống bạn hay nghe bài này").

### 4.5 v2: nghệ sĩ tương tự và thể loại

**Hạn chế cần khắc phục.** Thành phần nghệ sĩ của v1 là `art_w · log(aff(a) + 10⁻⁵)`: nghệ sĩ mà người dùng chưa nghe bị phạt rất nặng, nên top-10 gần như chỉ gồm nghệ sĩ quen (mục 6.5). Với người dùng mới chỉ chọn vài nghệ sĩ trong biểu mẫu, điều này có nghĩa là hệ thống chỉ gợi ý đúng 2–3 nghệ sĩ đó. v2 bổ sung hai nguồn tri thức nội dung (bài giảng L4) vào cùng tổng có trọng số, không thêm mô hình mới:

- **Nghệ sĩ tương tự (β).** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo danh sách "related" (20 nghệ sĩ) của Deezer, đối xứng hóa bằng max. Nghệ sĩ chưa nghe nhưng tương tự nghệ sĩ mà người dùng nghe nhiều được nâng điểm. Đi kèm là tham số `art_eps` thay cho hằng số 10⁻⁵ (mức phạt đối với nghệ sĩ hoàn toàn lạ).
- **Hồ sơ thể loại (gen_w).** `gen_w · cos(aff·G, G[a])`: G là 20 thể loại gốc của Deezer (theo album) (biến thể *coarse*), hoặc ghép thêm genre/tag trong metadata của bộ dữ liệu (*fine*).
- **Giới hạn số bài mỗi nghệ sĩ** trong top-10 (`max_per_artist`), và với người mới, trọng số của bài được chọn so với bài nổi bật của nghệ sĩ được chọn (`w_song`).
- Khi β = gen_w = 0, `art_eps` = 10⁻⁵ và không giới hạn số bài, điểm số trùng khớp với v1 (đã xác nhận bằng kiểm thử tự động).

Nguồn dữ liệu: Deezer API công khai (không cần khóa), tra cứu theo tên nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ kho cũ đã tra cứu (các nghệ sĩ có nhiều người nghe) khớp được với một nghệ sĩ trên Deezer. Chỉ tên nghệ sĩ được gửi tới Deezer.

**Bộ tham số cho từng tình huống** (ứng dụng chọn bộ tham số theo số bài trong phiên và việc người dùng có lịch sử hay không):

| Tình huống | β | gen_w | art_eps | Thay đổi khác so với v1 |
| --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 | 10⁻⁵ | als_w 0,4 → 0,8, knn_w 3 → 6, art_recent 2 → 4 |
| B — giữa phiên, có lịch sử | 0 | 0 | 10⁻⁵ | mk_w 1 → 0,5 |
| Acold — người mới, đầu phiên | 4 | 0,5 (fine) | 10⁻³ | als_w 0,4 → 0,8, knn_w 3 → 6, art_recent 2 → 1,0, w_song 1 |
| Bcold — người mới, giữa phiên | 0,25 | 0,5 (coarse) | 10⁻⁵ | knn_w 1 → 2, art_prefix 5 → 10, w_song 3 |
| C — bài kế tiếp (protocol bài báo) | 0 | 4 (coarse) | 10⁻⁵ | art_w 1,0, art_prefix 5, knn_w 1,5, mk_w 10, rep_w 0,2 |

Với người dùng có lịch sử (A, B), validation chọn β = 0 và gen_w = 0: lịch sử dài đã đủ để xác định nghệ sĩ người dùng ưa thích, tín hiệu Deezer không mang lại cải thiện đo được. Nghệ sĩ tương tự và thể loại chỉ được chọn khi thiếu lịch sử (Acold, Bcold).

### 4.6 Khối gợi ý "Bài mới phát hành" trong hệ thống thử nghiệm

Người dùng năm 2026 ít nghe nhạc giai đoạn 2005–2009 của bộ dữ liệu, nên ứng dụng có thêm **kho bài mới** (mục 7): khối gợi ý bài mới phát hành gồm 5 bài đặt dưới 10 gợi ý chính khi sử dụng bình thường, và 3 trên 10 bài của mỗi danh sách trong thử nghiệm với người dùng (mục 5.13). Bài mới không có lượt nghe nào trong dữ liệu (cold-start phía bài), nên khối này chấm điểm bằng chính thành phần nghệ sĩ và thể loại của v2, áp dụng cho nghệ sĩ Deezer:

`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + 0,1 · log(1 + rank Deezer)`

- X là nghệ sĩ của bài; P là hồ sơ nghệ sĩ của người dùng: lịch sử hoặc lựa chọn trong biểu mẫu (nghệ sĩ kho cũ được ánh xạ sang Deezer) cộng 2 × các nghệ sĩ trong phiên đang nghe, kể cả bài của kho mới.
- β, gen_w, art_eps, art_w lấy đúng bộ tham số Acold đã chốt (với kho mới, mọi người dùng đều là "người mới").
- Số hạng cuối chỉ dùng để xếp các bài của cùng một nghệ sĩ (bài nổi bật trước). Mỗi nghệ sĩ có tối đa 1 bài trong khối gợi ý.
- Nghệ sĩ chỉ có trong kho mới mà người thử chọn trong biểu mẫu được ánh xạ ("dịch") sang tối đa 3 nghệ sĩ kho cũ gần nhất (theo danh sách tương tự; nếu không có thì lấy nghệ sĩ nhiều người nghe nhất cùng thể loại) để 10 gợi ý chính vẫn hoạt động; ứng dụng hiển thị kết quả ánh xạ cho người thử. Riêng nghệ sĩ K-pop được ánh xạ sang nghệ sĩ K-pop thập niên 2000 có trong kho cũ (BoA, Lee Hyori, Se7en): thể loại "Asian Music" của Deezer gộp J-pop với K-pop và các nghệ sĩ K-pop trong kho cũ đều có dưới 30 người nghe, nên cách ánh xạ chung sẽ biến mọi nghệ sĩ K-pop thành cùng một vài nghệ sĩ J-pop.



## 5. Thiết kế đánh giá offline và online

Giao thức đánh giá (protocol) được cố định trước khi chạy bất kỳ mô hình nào. Kịch bản B (giữa phiên) và
kịch bản C (tái hiện protocol của bài báo gốc, luật ở mục 5.11) được bổ sung sau. Mọi mô hình (MostPop, BPR,
ItemKNN-phiên, Markov-phiên, ALS gốc, ALS + D1–D5) dùng cùng một protocol trong từng kịch bản.

### 5.1 Bài toán

Ba kịch bản được đánh giá và báo cáo tách riêng. Hai kịch bản bổ sung (B và C) không thay đổi luật của
kịch bản A.
- **A — đầu phiên**, **B — giữa phiên**: chỉ gợi ý bài mới với người dùng (mục 5.1–5.10).
- **C — tái hiện protocol bài báo gốc** (arXiv:2606.00125, mục 5.11): đoán bài kế tiếp, cho phép bài
  nghe lại; dùng để so sánh ngang hàng với bảng kết quả của bài báo.

#### Kịch bản A — đầu phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng mở một phiên nghe mới; hệ thống đưa ra 10 bài trước khi người dùng nghe bài nào trong phiên |
| **Đầu vào** | `user_id`; mọi lượt nghe của người dùng **trước** thời điểm bắt đầu phiên (nghệ sĩ, tên bài, thời điểm, phiên); thời điểm bắt đầu phiên |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe trước thời điểm đó |
| **Đáp án (nhãn)** | Các bài khác nhau trong phiên đó mà người dùng **chưa từng nghe** trước khi phiên bắt đầu |

#### Kịch bản B — giữa phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng đã nghe **3 lượt đầu** của phiên; hệ thống đưa ra 10 bài cho phần còn lại của phiên |
| **Đầu vào** | Như A, cộng thêm 3 lượt đầu của phiên hiện tại; thời điểm gợi ý là lúc bắt đầu lượt thứ 4 |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe, kể cả 3 lượt đầu phiên |
| **Đáp án (nhãn)** | Các bài khác nhau ở **lượt 4–10** của phiên mà người dùng chưa từng nghe trước lượt thứ 4 (bài nghe lần đầu ở lượt 1–3 rồi nghe lại **không** phải đáp án) |

### 5.2 Dữ liệu và định danh

- Nguồn: bộ MMMR-Data-LLM (LastFM-1K, chương 2): 4.213.960 lượt, 814 người dùng, 421.396 phiên (mỗi phiên
  đúng 10 lượt, các phiên cách nhau > 20 phút).
- **Bài** = `lower(strip(artist_name)) || lower(strip(track_name))`, tổng cộng 382.727 bài.
- **Nghệ sĩ** = `lower(strip(artist_name))`, tổng cộng 43.405 nghệ sĩ.
- Giữ mọi dòng (0 dòng thiếu người dùng/nghệ sĩ/tên bài, 0 bản ghi trùng).
- Không dùng `track_id` (không nhất quán), `track_index` (trống 24,97%), `song_duration_seconds`,
  `user_listening_duration_seconds`, `completion_ratio` (thiếu 32,36%, không đo thời gian nghe thật).
- Metadata / embedding: không dùng trong mô hình v1.

### 5.3 Chia dữ liệu theo thời gian

1. Xếp 421.396 phiên theo thời điểm bắt đầu.
2. **T1 = 08/06/2008** (phân vị 70%), **T2 = 30/11/2008** (phân vị 85%), là mốc chung cho mọi người dùng.
3. Gán từng phiên vào một phần, không cắt đôi phiên:

| Phần | Điều kiện | Lượt | Phiên |
| --- | --- | --- | --- |
| Train (huấn luyện) | phiên kết thúc trước T1 | 2.949.710 | 294.971 |
| Validation (kiểm định) | bắt đầu ≥ T1 và kết thúc < T2 | 631.940 | 63.194 |
| Test (kiểm tra) | bắt đầu ≥ T2 | 632.100 | 63.210 |
| Loại | phiên vắt qua T1 hoặc T2 | 210 | 21 |

Hai mốc được cố định trước khi chạy bất kỳ mô hình nào và không điều chỉnh theo kết quả.

### 5.4 Hai chế độ học

| Chế độ | Dữ liệu học mô hình | Dùng để |
| --- | --- | --- |
| **Tinh chỉnh** | Train | Chấm validation, chọn mọi tham số |
| **Cuối cùng (D1)** | Train + validation | Chấm trên tập kiểm tra **một lần**, với tham số đã chọn |

"Dữ liệu học" quyết định: ma trận người dùng × bài, người dùng × nghệ sĩ, độ phổ biến `pop(i)`, ma trận đồng
xuất hiện trong phiên và giờ địa phương ước lượng của người dùng. Không thành phần nào được dùng lượt nghe
sau mốc tương ứng (T1 khi tinh chỉnh, T2 khi chấm trên tập kiểm tra).

Để đo riêng đóng góp của D1, tập kiểm tra được chấm thêm với mô hình chỉ học trên train (cùng tham số).

### 5.5 Truy vấn

#### 5.5.1 Kịch bản A

- **Một truy vấn cho mỗi người dùng:** phiên đầu tiên của người dùng trong đoạn validation (hoặc test) có
  ít nhất một bài mới.
- **Người dùng đủ điều kiện:** có ít nhất một lượt nghe trong dữ liệu học của chế độ tương ứng. Số đo: 582
  người dùng có lịch sử train xuất hiện trong test; 107 người dùng trong test không có lịch sử train (đã kiểm
  tra lại bằng mã nguồn trước khi chạy mô hình, kể cả số người dùng được bổ sung khi học trên train +
  validation).
- Người dùng không đủ điều kiện: không chấm, chỉ đếm và báo cáo riêng (người dùng cold-start, nằm ngoài
  phạm vi kịch bản A/B).
- **Thời điểm gợi ý t** = thời điểm bắt đầu phiên truy vấn.
- **Lịch sử của truy vấn** = mọi lượt nghe của người dùng có thời điểm < t (gồm cả đoạn validation khi chấm
  trên tập kiểm tra). Lịch sử dùng để: loại bài đã nghe; tính vector phiên gần nhất (D3a) và vector khung giờ
  (D5) bằng fold-in; tìm bài trong phiên gần nhất (D3b). Fold-in không cập nhật vector bài, nên không làm lộ
  đáp án.
- **Ngữ cảnh của truy vấn:** khung giờ địa phương và ngày thường/cuối tuần tại t (D5).

#### 5.5.2 Kịch bản B

Giống 5.5.1 (một truy vấn mỗi người dùng, cùng điều kiện người dùng, cùng cách loại bài đã nghe), chỉ khác:

- **Phiên truy vấn:** phiên đầu tiên của người dùng trong đoạn validation (hoặc test) có ít nhất một đáp
  án theo định nghĩa của B. Phiên này được chọn độc lập với A nên có thể khác phiên truy vấn của A; số
  truy vấn của B được đếm và báo cáo riêng.
- **Phần đầu phiên** = 3 lượt đầu của phiên, xác định theo thứ tự lượt nghe (không theo so sánh
  timestamp, để không phụ thuộc vào các lượt trùng thời điểm). Phần này luôn tồn tại vì mỗi phiên có đúng
  10 lượt.
- **Thời điểm gợi ý t** = thời điểm của lượt thứ 4.
- **Lịch sử của truy vấn** = mọi lượt nghe trước phiên + 3 lượt đầu phiên.
- **Tín hiệu phiên hiện tại:** 3 lượt đầu phiên đóng vai "phiên gần nhất" mới nhất cho D3a (vector
  phiên bằng fold-in) và D3b (đồng xuất hiện). Ma trận đồng xuất hiện vẫn chỉ tính từ dữ liệu học.
- **Ngữ cảnh (D5):** tính tại t của B.

### 5.6 Catalog ứng viên

- **Catalog = toàn bộ 382.727 bài** trong kho, chung cho mọi mô hình và cả hai chế độ.
- Lý do: dịch vụ nhạc thật biết toàn bộ kho của mình, kể cả bài chưa ai nghe. Biết bài *tồn tại* không
  làm lộ *ai nghe* bài đó; điểm của mọi bài chỉ được tính từ dữ liệu học.
- Bài không có trong dữ liệu học: mô hình nào không chấm được thì đặt điểm −∞ (không bao giờ được gợi
  ý). ALS + D2 chấm được qua vector nghệ sĩ nếu nghệ sĩ có trong dữ liệu học.
- **Loại khỏi danh sách** mọi bài trong lịch sử của truy vấn. Tắt bộ lọc mặc định của `implicit` và tự
  loại để mọi mô hình nhất quán.

### 5.7 Metric

Tính trên từng truy vấn rồi lấy trung bình; K = 10. Gọi T là tập đáp án, R là danh sách 10 bài gợi ý.

| Metric | Định nghĩa | Vai trò |
| --- | --- | --- |
| **Recall@10** | \|R ∩ T\| / \|T\| | Chính |
| **NDCG@10** | DCG = Σ 1/log₂(rank+1) cho bài trúng; IDCG tính với min(\|T\|, 10) bài trúng ở đầu, **trên toàn bộ T** kể cả bài ngoài dữ liệu học | Chính, dùng để chọn tham số |
| HitRate@10 | 1 nếu R ∩ T ≠ ∅ | Phụ, dễ giải thích |
| Trần độ phủ | Tỷ lệ bài trong T mà mô hình có thể chấm điểm (điểm ≠ −∞) | Long tail |
| Recall theo nhóm | Recall@10 chỉ trên các bài trong T có số người nghe trong dữ liệu học thuộc nhóm 0 / 1 / 2–4 / 5–9 / ≥ 10 | Long tail |
| Catalog coverage | Số bài khác nhau xuất hiện trong mọi R / số bài trong catalog | Long tail |
| Độ phổ biến trung bình | Trung bình log(1 + pop(i)) của bài trong R | Long tail |

Báo cáo thêm: số truy vấn, số người dùng bị loại, thời gian huấn luyện và chấm điểm.

### 5.8 Chọn tham số

- Metric dùng để chọn: **NDCG@10 trên validation**.
- Tìm theo lưới giá trị định trước (Phụ lục A): ablation thêm lần lượt từng thành phần (Phụ lục A.3), sau đó
  tinh chỉnh đồng thời quanh giá trị tốt nhất (Phụ lục A.4).
- β (trừ điểm phổ biến) báo cáo thành đường đánh đổi; giá trị dùng cho bảng chính là β tốt nhất theo
  NDCG@10 validation.
- **Mỗi kịch bản chọn tham số riêng** trên truy vấn validation của chính nó (cùng lưới; với B, lưới
  λ thêm giá trị 0,7 và N thêm giá trị 0 = chỉ dùng 3 lượt đầu phiên). Mô hình đã huấn luyện (vector
  người dùng/bài) được dùng chung cho cả hai kịch bản khi cấu hình trùng nhau.
- Seed 42 cho mọi mô hình ngẫu nhiên; cấu hình của mỗi lần chạy được lưu cùng kết quả.
- Lưới được mở rộng thêm cho ưa thích nghệ sĩ, D3c (Markov) và D3b (chi tiết ở Phụ lục A). Ablation chọn
  tham số lần lượt từng thành phần (giữ giá trị tốt nhất của thành phần trước); khi hai giá trị bằng điểm,
  giữ giá trị đứng trước trong lưới (giá trị 0 đứng đầu, nên thành phần không giúp sẽ bị tắt).

### 5.9 Quy tắc chống rò rỉ (kiểm tra bằng kiểm thử tự động)

1. Đáp án không chứa bài người dùng đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm < t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ (T1 hoặc T2).
4. `pop(i)`, ma trận đồng xuất hiện, giờ địa phương chỉ tính từ dữ liệu học.
5. Tập kiểm tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.
6. Tổng lượt train + validation + test + bị loại = 4.213.960.
7. Kịch bản B: đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không được thấy
   lượt 4–10 của phiên truy vấn.
8. Kết quả A và B không gộp chung một bảng, không so sánh trực tiếp điểm số giữa hai kịch bản.

### 5.10 Giới hạn đã biết

- Giờ địa phương là ước lượng (giờ ít nghe nhất ≈ 5 giờ sáng), sai với người dùng đổi múi giờ.
- Bài mà cả nghệ sĩ cũng chưa ai nghe trong dữ liệu học vẫn không gợi ý được (hướng phát triển, chương 10).
- Mỗi người dùng chỉ có một truy vấn, tổng cộng khoảng 580–700 truy vấn; khác biệt nhỏ giữa các mô hình cần
  được nêu kèm khoảng tin cậy (bootstrap theo người dùng).
- Phiên trong dữ liệu đã được tác giả cắt cố định 10 lượt; không suy luận về độ dài phiên thật.
- Kịch bản B dễ hơn A (phép đo sơ bộ: 43,8% bài mới ở lượt 4–10 cùng nghệ sĩ với 3 lượt đầu phiên),
  nên điểm B cao hơn A không có nghĩa là mô hình tốt hơn. Độ dài phần đầu phiên cố định là 3; chưa
  khảo sát độ dài khác. Mô hình chuỗi (GRU4Rec/SASRec) thuộc hướng phát triển (chương 10).
- T1 và T2 đều rơi vào Chủ nhật, nên truy vấn validation lệch về cuối tuần (39,8%) trong khi test có ít
  truy vấn cuối tuần (18,3%); điều này ảnh hưởng tới việc chọn tham số D5.

### 5.11 Kịch bản C — tái hiện protocol bài báo gốc

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125 —
mục 3.1 (dữ liệu), 4 (bài toán), 5.1 (chia dữ liệu, metric), Bảng 5 (kết quả). Mục đích: đặt kết quả
của nhóm cạnh bảng của bài báo trên **cùng dữ liệu, cùng cách chia, cùng metric**. C có cách chia dữ
liệu riêng, độc lập với T1/T2 của A và B.

#### 5.11.1 Luật lấy từ bài báo

| Hạng mục | Luật |
| --- | --- |
| Dữ liệu | Cùng nhật ký 4.213.960 lượt, 814 người dùng, phiên 10 lượt (giống A/B) |
| Bài toán | Biết các lượt trước trong phiên (và lịch sử trước phiên), **đoán bài kế tiếp** |
| Đáp án | **1 bài** = bài ở lượt cần đoán; **được phép là bài đã nghe** (không loại bài đã nghe khỏi danh sách) |
| Mốc test | **T_C = phân vị 90% thời điểm của các lượt nghe** (toàn bộ nhật ký). Phiên bắt đầu ≥ T_C là test |
| Validation | Chọn ngẫu nhiên ~10% người dùng (81 người dùng, seed 42); với mỗi người dùng, cắt tại phân vị 90% thời điểm các lượt **trước T_C** của người dùng đó; phiên của người dùng này bắt đầu sau mốc cá nhân (và kết thúc trước T_C) là validation. Bài báo ghi 60 người dùng có validation khác rỗng |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm trên tập kiểm tra: học lại trên mọi lượt trước T_C |
| Metric | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K; NDCG@K = 1/log₂(hạng+1) nếu trúng |

#### 5.11.2 Các điểm bài báo không ghi rõ và hai phương án tương ứng

| Điểm chưa rõ | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | **Lượt cuối** (biết lượt 1–9, đoán lượt 10) | **Mọi vị trí** 2–10 (mỗi phiên cho 9 lần đoán) |
| Danh sách xếp hạng | **Top-50K**: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học (bài báo chọn trên toàn bộ nhật ký; nhóm chỉ dùng dữ liệu học để không rò rỉ) | **Toàn kho** 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng vẫn được tính (luôn trượt); báo cáo tỷ lệ này.
- Phiên vắt qua mốc bị loại (giống A/B). Lượt thuộc phiên vắt qua mốc không dùng để học.
- Không lọc thêm người dùng/bài; dữ liệu MMMR đã được tác giả lọc (người dùng ≥ 1.000 lượt, bài ≥ 7 lượt).

#### 5.11.3 Quy tắc riêng của C
1. Mô hình chỉ thấy các lượt trước lượt cần đoán (lịch sử + phần đầu phiên); không thấy lượt cần đoán
   và các lượt sau.
2. Ma trận học (ALS), đồng xuất hiện (ItemKNN-phiên), chuyển tiếp (Markov), độ phổ biến, Top-50K chỉ tính
   từ dữ liệu học của chế độ tương ứng.
3. Tham số được chọn theo NDCG@10 trên validation C (phương án chính); tập kiểm tra của C chỉ được chấm
   một lần.
4. Bảng C đặt cạnh Bảng 5 của bài báo, ghi rõ: cùng dữ liệu và luật chia; khác ở hai điểm chưa rõ (mục
   5.11.2) và việc Top-50K tính từ dữ liệu học. Không gộp C với A/B.


### 5.12 Đối chiếu thiết kế đánh giá với bài giảng L8

| Khuyến nghị của L8 | Nhóm đã làm |
| --- | --- |
| Chia theo thời gian, không chia ngẫu nhiên | Mốc T1, T2 theo phân vị thời gian; dữ liệu học luôn trước thời điểm gợi ý (kiểm thử tự động) |
| Loại bài trong tập huấn luyện khỏi danh sách | Loại mọi bài người dùng đã nghe trước thời điểm gợi ý; A/B chỉ đánh giá trên bài mới |
| Chọn tập ứng viên | A/B: toàn kho 382.727 bài; C: Top-50K và toàn kho như bài báo |
| Nhiều metric, tránh một metric duy nhất | Precision, Recall, MAP, NDCG, MRR, HitRate @10 |
| Ngoài độ chính xác | Độ mới, đa dạng, bất ngờ, độ phủ, độ phổ biến, tỷ lệ nghệ sĩ quen |
| Bias và metric hiệu chỉnh | 5 loại bias đo trên dữ liệu (mục 2.4) và trên gợi ý; Recall hiệu chỉnh IPS |
| Không chỉ nhìn trung bình | Theo nhóm người dùng (mức độ nghe), nhóm bài (long tail), loại đáp án (C) |
| Khoảng tin cậy | Bootstrap theo người dùng (mỗi người dùng một truy vấn) |
| Đánh giá online: A/B testing, bandit, interleaving | So sánh trong từng người thử trên danh sách trộn 5 + 2 + 3; interleaving theo gu / phổ biến cho khối gợi ý bài mới phát hành khi sử dụng thông thường (mục 5.13) |

Các số liệu trên tập kiểm tra ngoài bảng chính (mục 6) có được bằng cách chạy lại các mô hình với tham số đã chốt, chỉ đo thêm metric, không chọn lại tham số. Trước khi đo, nhóm kiểm tra rằng NDCG@10 của lần chạy lại trùng với kết quả đánh giá chính thức trên tập kiểm tra ở mọi mô hình (|Δ| < 10⁻⁶). Các câu hỏi thiết kế (độ dài phiên, tham số khám phá) chỉ dùng tập validation.

### 5.13 Đánh giá online

**Động cơ.** Đáp án offline chỉ gồm những bài người dùng tự tìm đến dưới hệ thống gợi ý cũ (exposure bias, feedback loop), do đó đánh giá offline không đo được giá trị của gợi ý mới lạ: chế độ khám phá làm giảm NDCG offline (mục 6.8), nhưng chưa rõ người nghe có thích các gợi ý này hơn hay không.

**Lựa chọn thiết kế: so sánh trong cùng người thử.** Bài giảng L8 nêu ba phương pháp đánh giá online: A/B testing, multi-armed bandit và interleaving. Với khoảng 30 người thử, A/B testing hai chế độ (7 + 3 và 2 + 8) chỉ có khoảng 15 người mỗi nhóm và chỉ phát hiện được khác biệt rất lớn (bảng cỡ mẫu bên dưới). Vì vậy nhóm đánh giá **một** danh sách chứa đủ ba nguồn bài và so sánh các nguồn **trong cùng người thử**: mỗi người chấm cả ba loại bài trong cùng danh sách, nên khác biệt về gu giữa các cá nhân bị loại khỏi phép so sánh (cùng nguyên lý với interleaving). Bandit đòi hỏi lưu lượng người dùng liên tục, không phù hợp với một đợt thử nghiệm ngắn.

**Thiết kế.**

- **Mỗi danh sách 10 bài = 5 + 2 + 3:** 5 bài đầu của mô hình chính v2 đã chốt (kho cũ), mỗi nghệ sĩ có tối đa 2 bài trong cả danh sách (nếu không giới hạn, mô hình thường đưa cả 5 bài của cùng một nghệ sĩ do bias nghe liền nhau cùng nghệ sĩ trong dữ liệu, mục 2.4; đánh giá offline của v2 không áp dụng giới hạn này); 2 bài của nghệ sĩ mà người thử chưa biết (kho cũ, mỗi nghệ sĩ 1 bài, chọn theo nghệ sĩ tương tự và thể loại, mục 6.11); 3 bài từ kho mới (bài phát hành từ 2010, mục 4.6), cả 3 đều chọn theo gu (nghệ sĩ tương tự và thể loại, cùng công thức với phần nghệ sĩ mới của v2). Kho mới bù cho việc kho chính chỉ gồm nhạc 2005–2009 trong khi người thử nghe nhạc của năm 2026. Thiết kế không giữ chỗ cho bài mới phổ biến làm mốc so sánh: các bài này giống nhau với mọi người nên lặp lại ở mọi vòng và lệch gu; mốc này chỉ được dùng trong khối gợi ý bài mới phát hành khi sử dụng thông thường.
- **Không lặp bài:** hệ thống loại mọi bài đã hiển thị cho người thử ở các vòng trước, nên không bài nào được chấm hai lần.
- **Cùng một thiết kế cho mọi người thử**, không chia nhóm. Khi sử dụng thông thường, ứng dụng vẫn có ba chế độ (10 + 0, 7 + 3, 2 + 8) và khối 5 bài mới phát hành; việc so sánh ba chế độ đã được thực hiện offline (mục 6.11).
- **Xáo thứ tự:** 10 bài được xáo ngẫu nhiên, nên vị trí trung bình của ba nguồn là như nhau và phép so sánh giữa các nguồn không bị lẫn position bias (L8 tr.7).
- **Không lộ nguồn bài:** mỗi bài chỉ hiển thị tên bài, nghệ sĩ và nút nghe thử; không có lý do gợi ý (dạng "X giống Y" sẽ làm lộ bài của nghệ sĩ mới) và không có nhãn kho. Ảnh bìa không lấy từ kho (chỉ bài kho mới có ảnh bìa) mà được ứng dụng lấy từ Deezer cho cả 10 bài theo cùng một cách. Bài kho cũ được tìm trên Deezer theo tên nên đôi khi không có đoạn nghe thử hoặc ảnh bìa; hệ thống ghi nhận điều này cho từng bài để tách yếu tố này khi so sánh. Nguồn bài và việc nghệ sĩ đã biết hay chưa vẫn được ghi đầy đủ vào nhật ký hiển thị.
- **Kịch bản:** người thử dùng chế độ người dùng mới, tự chọn 3 nghệ sĩ và 3 bài mình thích. Ở mỗi vòng, người thử chấm đủ 10/10 bài bằng thích (♥) hoặc không thích (⊘) (bài chưa biết thì nghe thử 30 giây; không có nút bỏ qua), rồi bấm **+** để đưa một bài vào phiên (tính là ♥) và nhận danh sách mới. Mục tiêu là 10 vòng (tương ứng phiên 10 lượt trong dữ liệu), tối thiểu 5 vòng. Khi bấm "Kết thúc" hoặc hoàn thành 10 vòng, người thử trả lời phiếu hài lòng 4 câu (có thể bỏ qua; M7).
- **Nhiều metric thay vì một** (L8 tr.16), tính riêng cho từng nguồn bài: tỷ lệ ♥, tỷ lệ ⊘, tỷ lệ nghe ≥ 20 giây (trên đoạn nghe thử 30 giây), tỷ lệ được chọn bằng + (bài người thử muốn nghe tiếp) và số vòng mỗi người hoàn thành (mức độ muốn tiếp tục sử dụng). Bài của nghệ sĩ mới được ♥ gần với khái niệm serendipity trong L8 (tr.12).
- **Cách so sánh:** với mỗi người thử, tính hiệu tỷ lệ giữa hai nguồn, rồi lấy trung bình qua các người thử; dùng kiểm định hoán vị dấu (đảo dấu hiệu của từng người) và khoảng tin cậy bootstrap theo người thử. Đơn vị độc lập là người thử, không phải lượt chấm. Chỉ tính các bài đã được chấm (ứng dụng yêu cầu chấm đủ 10/10 trước khi bấm +, nên bài chưa chấm thuộc danh sách bị bỏ dở); người chưa chấm bài nào không được đưa vào phép so sánh; khi có không quá 16 người, kiểm định được tính chính xác trên mọi cách đổi dấu (cần ít nhất 6 người thì p mới có thể nhỏ hơn 0,05).
- **Theo vòng:** tỷ lệ ♥ theo số bài đã có trong phiên (0–9), là phiên bản online của mục 6.4 (offline chỉ đo được đến 5 bài).
- **Theo nhóm người thử, không chỉ số tổng** (L8 tr.16): chia theo số nghệ sĩ có trong kho 2005–2009 trong lựa chọn ở biểu mẫu ban đầu (0 / 1 / từ 2). Với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được API ánh xạ sang (gần như luôn theo thể loại), nên kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ. Lời chào đầu ứng dụng đề nghị người thử, nếu có thể, chọn ít nhất 1 nghệ sĩ đã nổi tiếng trước 2010 mà họ thật sự thích.

**Giả thuyết và quy tắc đọc kết quả** (chốt trước khi thu dữ liệu và lưu trong lịch sử phiên bản của mã nguồn; quy tắc đọc được áp dụng tự động khi phân tích). Mục đích là để kết luận không phụ thuộc vào việc chọn phép so sánh sau khi đã thấy số liệu.

- **Câu hỏi chính (H1): người nghe thật có thích bài của nghệ sĩ quen hơn bài của nghệ sĩ mới không?** Trong đánh giá offline, mô hình gợi ý 100% nghệ sĩ quen và chế độ khám phá làm giảm NDCG (mục 6.8), nhưng metric offline thưởng cho việc lặp lại thói quen trong dữ liệu (mục 2.4, 6.10), nên offline không cho biết cái giá đó có thật đối với người nghe hay không. H1: ở những người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới. Kiểm định hai phía, α = 0,05. Đây là phép so sánh sạch nhất: hai loại bài cùng thuộc kho 2005–2009, cùng một mô hình, chỉ khác ở chỗ nghệ sĩ quen hay mới.

| Kết quả H1 | Diễn giải |
| --- | --- |
| p < 0,05, mô hình chính cao hơn | Người nghe thật cũng thích nghệ sĩ quen: offline phản ánh đúng, khám phá có cái giá thật; chế độ mặc định nên ưu tiên độ chính xác, ít chỗ cho nghệ sĩ mới |
| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá (exposure bias, L8): độ chính xác offline dẫn sai hướng ở điểm này |
| p ≥ 0,05 và cả KTC 95% nằm trong ±10 điểm % (từ 8 người) | Khác biệt nếu có là nhỏ: cái giá của khám phá đo offline không thấy rõ ở người thật; ủng hộ chế độ cân bằng 7 + 3 |
| Còn lại | Chưa đủ bằng chứng; **không** kết luận "không khác nhau" |

- **Độ vững của H1** (cùng phép so trên ba tập con): (a) chỉ danh sách đầu (phiên trống, trước khi phần kho cũ cạn dần qua các vòng và trước khi phiên định hướng gợi ý); (b) chỉ bài nghe thử được (bài kho cũ được tìm trên Deezer theo tên, đôi khi không có đoạn nghe thử); (c) mọi người thử, kể cả nhóm 0 nghệ sĩ kho cũ. Kết luận H1 chỉ được coi là vững khi cả ba tập con cho hiệu cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo chiều ngược lại (các tập con có ít dữ liệu hơn, nhất là (a), nên không yêu cầu từng tập con có ý nghĩa riêng); với kết luận "khác biệt nhỏ", yêu cầu không tập con nào có ý nghĩa theo bất kỳ chiều nào.
- **Phân tích mô tả** (có báo cáo p nhưng không dùng làm kiểm định vì có nhiều phép so sánh và không hiệu chỉnh; cùng nhóm có ít nhất 1 nghệ sĩ kho cũ):
  - *M1 — mô hình chính với kho mới:* độ lệch thời đại của dữ liệu. Nếu kho mới cao hơn, kết quả được hiểu là giới hạn của dữ liệu 2005–2009 cộng với lợi thế của bài mới (quen thuộc, nổi bật nhất của nghệ sĩ, luôn nghe thử được), không phải mô hình chọn bài kho mới tốt hơn; nếu gần bằng, mô hình chính bù được độ cũ của kho; nếu mô hình chính cao hơn, cách chấm điểm bài mới (nghệ sĩ, thể loại) còn yếu.
  - *M2 — kho mới, nghệ sĩ đã biết với chưa biết:* mức độ nghệ sĩ quyết định sự yêu thích (offline: ưa thích nghệ sĩ là nguồn đóng góp lớn nhất, mục 6.3).
  - *M3 — danh sách đầu với các danh sách sau, theo từng nguồn:* phiên bản online của mục 6.4. Nếu ♥ tăng khi đã có phiên, đó là dấu hiệu cập nhật theo phiên có ích với người thật; nếu chỉ phần kho cũ giảm, nguyên nhân có thể là phần kho cũ cạn dần (giới hạn của thiết kế); nếu cả ba nguồn cùng giảm, nguyên nhân có thể là người thử mệt mỏi.
  - *M4 — theo nhóm 0 / 1 / từ 2 nghệ sĩ kho cũ:* giới hạn độ phủ của dữ liệu (cold-start do dữ liệu, không do mô hình).
  - *M5 — ♥ mà không nghe đủ 20 giây:* tỷ lệ thích bài đã biết sẵn; cho thấy độ chênh giữa phản hồi ngầm (offline chỉ có lượt nghe) và phản hồi trực tiếp (L8).
  - *M6 — số vòng mỗi người hoàn thành:* mức độ muốn tiếp tục sử dụng.
  - *M7 — độ hài lòng tự đánh giá:* phiếu 4 câu ở cuối phiên thử nghiệm, thang đồng ý 1–5, rút gọn từ ResQue (Pu, Chen & Hu 2011): hài lòng chung, hợp gu (độ chính xác cảm nhận), tìm được bài hoặc nghệ sĩ mới mình thích (khám phá), muốn tiếp tục sử dụng. Báo cáo trung bình, phân bố và tỷ lệ đồng ý (4–5) của từng câu, theo nhóm nghệ sĩ kho cũ, và tương quan Spearman giữa hài lòng chung với tỷ lệ ♥ của chính người đó. Đây là đánh giá cả hệ thống (danh sách trộn), không tách được theo nguồn bài. Cách diễn giải: nếu hài lòng cao mà tỷ lệ ♥ thấp (hoặc ngược lại), ♥ từng bài chưa phản ánh hết trải nghiệm; nếu câu khám phá thấp trong khi câu hợp gu cao, đó là dấu hiệu của bong bóng nghệ sĩ quen (mục 6.10) ở người thật.
- **Quy tắc dữ liệu** (định trước): chỉ dùng danh sách của chế độ thử nghiệm; loại mã của thành viên nhóm đã thử trên đường dẫn thật và ghi vào danh sách mã bị loại trừ (kèm lý do) trước khi phân tích; chỉ tính bài đã chấm; đơn vị phân tích là người thử.
- **Phạm vi không trả lời được:** thử nghiệm không trả lời mô hình nào chính xác hơn (kết quả offline A/B/C vẫn là bằng chứng về độ chính xác), giá trị của một chế độ khi dùng riêng, và hiệu quả lâu dài.

**Mô tả nghiên cứu** (L8, "Nghiên cứu thực nghiệm"):

| Đặc trưng | Thử nghiệm của nhóm |
| --- | --- |
| Đối tượng | Sinh viên 18–30 tuổi, **không** gồm thành viên nhóm; 43 người thử (dữ liệu thu ngày 08/12/2026) |
| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn bài, trộn và xáo trong cùng danh sách |
| Bối cảnh | Có hướng dẫn ngắn, thực hiện trên máy của người thử qua một đường dẫn chung; mỗi trình duyệt nhận một mã ẩn danh tự cấp (`tester_01`, …), không thu thông tin cá nhân |

**Cỡ mẫu.** Hiệu ứng chuẩn hóa nhỏ nhất (d của hiệu theo từng người) mà phép so cặp phát hiện được với xác suất 80% (t cặp, α = 0,05), theo tổng số người thử:

| Số người thử | 10 | 15 | 20 | 30 |
| --- | --- | --- | --- | --- |
| d nhỏ nhất | 1,00 | 0,78 | 0,67 | 0,53 |

Với A/B testing hai nhóm, mỗi nhóm 15 người cần d khoảng 1,06; so sánh cặp trên cả 30 người cần khoảng một nửa. Mẫu vẫn nhỏ: kết quả thử nghiệm là chỉ dấu, không phải kết luận. Các phân tích theo nhóm kho cũ / kho mới còn ít người hơn nữa.

**Giới hạn (theo L8).** So sánh trong cùng danh sách đo mức ưa thích tương đối giữa các nguồn, không phải giá trị của một chế độ khi dùng riêng (danh sách 5 + 2 + 3 không phải là chế độ nào của ứng dụng). Bài kho mới có lợi thế quen thuộc và mới phát hành, nên phép so mô hình chính với kho mới bao gồm cả độ lệch thời đại của kho (2005–2009), không chỉ chất lượng mô hình. Danh sách kho mới theo gu chỉ dùng nghệ sĩ và thể loại, chưa được đánh giá offline, và thử nghiệm không có mốc bài mới phổ biến để so sánh; danh sách theo gu thường gợi ý bài mới của chính nghệ sĩ mà người thử đã chọn, nên kết quả được tách thêm theo nghệ sĩ đã biết / chưa biết. Ngoài ra: tín hiệu chỉ là ngắn hạn (lượt thích trong một phiên, không đo việc quay lại, tr.16); có hiệu ứng mới lạ; mẫu nhỏ và thuận tiện (bạn bè, người quen của nhóm, tr.13 user-selection bias); chỉ biết đánh giá của bài được gợi ý nên đo được tỷ lệ ♥ (tương tự precision) chứ không đo được recall (tr.29); thứ tự xáo ngẫu nhiên khác với khi sử dụng ứng dụng thông thường. Ở người có ít nhất 1 nghệ sĩ kho cũ, bấm + cho bài của nghệ sĩ chỉ có ở kho mới không làm thay đổi 7 bài kho cũ, và vì không lặp bài nên mỗi vòng lấy các bài xếp thấp hơn của cùng một bảng xếp hạng: phần kho cũ có thể kém dần theo vòng do thiết kế (đây là lý do có phân tích (a) và M3). Người thử nhận ra thời đại của bài qua tên bài và nghệ sĩ, nên phép so mô hình chính với kho mới không hoàn toàn mù.

Kết quả và kết luận được trình bày ở cuối mục này.

**3 bài kho mới trong danh sách.** Cả 3 bài được chọn theo gu (công thức mục 4.6, mỗi nghệ sĩ 1 bài), xáo trộn cùng 7 bài còn lại; người thử không biết nguồn của từng bài. Một trong 3 chỗ dành cho bài mới của một nghệ sĩ mà người thử đã chọn ở biểu mẫu (nghệ sĩ đó có 5 bài ứng viên thay vì 2): nếu không có chỗ này, nghệ sĩ tương tự (β = 4) luôn xếp trên chính nghệ sĩ đã chọn và bài của aespa, wave to earth không bao giờ xuất hiện. Nhật ký ghi lại bài có thuộc nghệ sĩ người thử đã biết hay không, nên vẫn tách được bài của nghệ sĩ quen khi so sánh.

- Phiên bản đầu dành 1 chỗ cho bài mới phổ biến (giống nhau cho mọi người, tương ứng MostPop offline) để so sánh với bài theo gu. Thử với ba kiểu gu (V-pop, K-pop, Âu Mỹ) cho thấy bài phổ biến lặp lại ở mọi vòng và lệch gu (người hâm mộ K-pop nhận được bài Giáng sinh của Ed Sheeran), nên nhóm loại bỏ chỗ này khỏi thử nghiệm với người dùng. So sánh bài theo gu với bài phổ biến chỉ còn ở khối gợi ý bài mới phát hành (5 bài) khi sử dụng bình thường (team-draft, Radlinski et al. 2008; interleaving, L8 tr.15); thử nghiệm với người dùng không có số liệu cho câu hỏi này.
- **Không lặp bài:** trong thử nghiệm, máy chủ loại mọi bài đã hiển thị cho người thử ở các vòng trước (cả kho cũ lẫn kho mới), dựa trên nhật ký hiển thị. Nếu không có bước này, bài được ♥ nhưng không được chọn bằng + sẽ xuất hiện lại ở vòng sau và bị đánh giá hai lần.
- Ứng viên: 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ (21.031 bài), để vài trăm lượt nghe không bị dàn mỏng trên toàn kho.
- Mọi danh sách đã hiển thị đều được ghi vào nhật ký: người thử, vị trí, nguồn bài, nghệ sĩ quen hay mới, lựa chọn ở biểu mẫu, phiên, phiên bản mô hình; mỗi lần tìm đoạn nghe thử đều ghi lại bài đó có đoạn nghe thử / ảnh bìa hay không.

**Kết quả thử nghiệm với người dùng.** 43 người thử, 318 danh sách đã hiển thị; trung bình 6,5 vòng mỗi người (vòng = danh sách đã được đánh giá đủ 10/10; chỉ tính bài đã được đánh giá, bài của danh sách bỏ dở không vào mẫu số), 34 người đủ 5 vòng, 18 người đủ 10 vòng (M6). Dữ liệu được chốt lúc 21:20 ngày 08/12; mọi bản ghi nhật ký sau mốc này không được tính. Thiết kế không đăng ký trước quy tắc dừng hay cỡ mẫu tối thiểu; việc thu thập dừng lại do hạn nộp báo cáo. Trong quá trình thu thập, nhóm có xem kết quả tạm thời một số lần; H1 chưa lần nào có ý nghĩa thống kê, và việc dừng khi kết quả chưa có ý nghĩa không làm tăng sai lầm loại I.

**Giả thuyết chính H1** (nghệ sĩ quen so với nghệ sĩ mới; người thử có ít nhất 1 nghệ sĩ kho cũ, 18 người): ♥ mô hình chính 61%, ♥ nghệ sĩ mới 54%; nghệ sĩ mới − mô hình chính = −6,5 điểm % (KTC 95% −18,8 … 5,8; p = 0,320); 9 người có mô hình chính cao hơn, 5 người có nghệ sĩ mới cao hơn, 4 người bằng nhau. Theo quy tắc diễn giải đã định trước: *chưa đủ bằng chứng* (p ≥ 0,05, KTC rộng). Không thể kết luận nguồn nào được ưa thích hơn, cũng không thể kết luận hai nguồn như nhau.

**Độ vững** (cùng phép so sánh trên ba tập con; cột kho mới là M1, chỉ mang tính mô tả).

| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| (a) Chỉ danh sách đầu | 18 | 3,3 điểm % (KTC 95% −10,6 … 17,2; p = 0,703) | chưa đủ bằng chứng | 16,3 điểm % (KTC 95% −0,2 … 33,0; p = 0,081) | chưa đủ bằng chứng |
| (b) Chỉ bài nghe thử được | 18 | −6,6 điểm % (KTC 95% −19,2 … 5,8; p = 0,318) | chưa đủ bằng chứng | 8,8 điểm % (KTC 95% −4,2 … 21,5; p = 0,204) | chưa đủ bằng chứng |
| (c) Mọi người thử | 40 | −0,2 điểm % (KTC 95% −6,6 … 5,6; p = 0,958) | khác biệt nhỏ | 23,2 điểm % (KTC 95% 13,0 … 33,2; p < 0,001) | kho mới cao hơn |

**M1 (mô tả):** kho mới − mô hình chính = 9,0 điểm % (KTC 95% −3,9 … 21,8; p = 0,193); chưa rõ chiều. **M2 (mô tả):** trong kho mới, nghệ sĩ đã biết − chưa biết = 15,7 điểm % (KTC 95% 2,6 … 28,0; p = 0,040) (nghệ sĩ đã biết cao hơn).


| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Tỷ lệ ⊘ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |
| --- | --- | --- | --- | --- | --- | --- |
| Mô hình chính (5 chỗ) | 1.392 | 48% | 52% | 3% | 6% | 96% |
| Nghệ sĩ mới, kho cũ (2 chỗ) | 572 | 48% | 52% | 2% | 5% | 97% |
| Kho mới (3 chỗ) | 857 | 73% | 27% | 2% | 17% | 97% |
| · kho mới, nghệ sĩ đã biết | 326 | 82% | 18% | 1% | 19% | 99% |
| · kho mới, nghệ sĩ chưa biết | 531 | 67% | 33% | 3% | 15% | 96% |

**So sánh trong từng người thử** (hiệu tỷ lệ của mỗi người, lấy trung bình qua người thử; KTC 95% bootstrap theo người thử, chỉ báo cáo khi có từ 8 người; p của kiểm định hoán vị dấu, tính chính xác trên mọi cách đổi dấu khi có tối đa 16 người; số người có vế đầu cao hơn / thấp hơn).

| Cặp | Metric | Số người | Hiệu (điểm %) | KTC 95% | p | Cao hơn / thấp hơn |
| --- | --- | --- | --- | --- | --- | --- |
| Nghệ sĩ mới − mô hình chính | tỷ lệ ♥ | 40 | −0,2 | −6,6 … 5,6 | 0,958 | 19 / 14 |
| Kho mới − mô hình chính | tỷ lệ ♥ | 40 | 23,2 | 13,0 … 33,2 | < 0,001 | 25 / 9 |
| Kho mới: nghệ sĩ đã biết − chưa biết | tỷ lệ ♥ | 39 | 8,8 | 0,7 … 16,6 | 0,037 | 20 / 9 |
| Nghệ sĩ mới − mô hình chính | nghe ≥ 20 giây | 40 | 0,9 | −2,7 … 6,8 | 0,991 | 7 / 19 |
| Kho mới − mô hình chính | nghe ≥ 20 giây | 40 | −0,5 | −1,7 … 0,6 | 0,387 | 13 / 16 |
| Kho mới: nghệ sĩ đã biết − chưa biết | nghe ≥ 20 giây | 39 | −1,8 | −4,2 … 0,6 | 0,137 | 4 / 11 |
| Nghệ sĩ mới − mô hình chính | tỷ lệ ⊘ | 40 | 0,2 | −5,6 … 6,6 | 0,958 | 14 / 19 |
| Kho mới − mô hình chính | tỷ lệ ⊘ | 40 | −23,2 | −33,2 … −13,0 | < 0,001 | 9 / 25 |
| Kho mới: nghệ sĩ đã biết − chưa biết | tỷ lệ ⊘ | 39 | −8,8 | −16,6 … −0,7 | 0,037 | 9 / 20 |

**M3 — danh sách đầu với các danh sách sau** (nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách sau − ♥ danh sách đầu của cùng người thử).

| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính | 15 | 53% | 58% | 5,1 | 0,386 |
| Nghệ sĩ mới | 15 | 57% | 46% | −10,2 | 0,240 |
| Kho mới | 15 | 73% | 68% | −5,3 | 0,446 |

**M7 — độ hài lòng tự đánh giá** (phiếu khảo sát cuối thử nghiệm, thang 1 = hoàn toàn không đồng ý … 5 = hoàn toàn đồng ý; 32 người trả lời, 1 người bỏ qua; đánh giá cả danh sách trộn, không tách nguồn bài).

| Câu | Số người | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) | Phân bố 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- |
| Nhìn chung hài lòng với các bài được gợi ý | 32 | 3,41 (0,95) | 41% | 0 / 5 / 14 / 8 / 5 |
| Các bài hợp với gu nhạc của tôi | 32 | 3,31 (0,93) | 38% | 0 / 6 / 14 / 8 / 4 |
| Tìm được bài hoặc nghệ sĩ mới mà tôi thích | 32 | 3,56 (1,16) | 56% | 3 / 1 / 10 / 11 / 7 |
| Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc | 32 | 3,47 (0,95) | 50% | 1 / 3 / 12 / 12 / 4 |

Ngoài ra: hài lòng chung ở nhóm có ít nhất 1 nghệ sĩ kho cũ 3,50 (14 người), nhóm 0 nghệ sĩ 3,33 (18 người); tương quan Spearman giữa hài lòng chung và tỷ lệ ♥ của từng người ρ = 0,52 (p = 0,002, 32 người); 4 góp ý dạng văn bản (được xem xét riêng, không chấm điểm).


**Phân tích khám phá** (được đặt ra sau khi đã xem dữ liệu, không thuộc phần đăng ký trước; chỉ mang tính mô tả, không dùng để kết luận về H1).

*Cách người thử nghe.* 1.535 lượt bấm nghe có ghi thời lượng; trung vị 3,5 giây, 64% lượt dưới 5 giây, chỉ 4% lượt đủ 20 giây. Người thử nghe vài giây để nhận ra bài rồi đánh giá, và bấm ♥ trực tiếp cho bài đã biết mà không bấm nghe. Do đó metric "nghe ≥ 20 giây" được chốt trước (theo ngưỡng của bài báo, vốn đặt cho người nghe trọn bài) có giá trị rất thấp ở mọi nguồn và không phân biệt được các nguồn; ♥ ở đây phản ánh việc nhận ra và thích bài hơn là thời gian nghe. Metric này vẫn được giữ trong bảng như đã chốt; nghiên cứu tiếp theo nên chốt trước metric "có bấm nghe" thay cho ngưỡng 20 giây.

| Nguồn | Bài đã đánh giá | Có bấm nghe | ♥ không bấm nghe (trong số ♥) | Trung vị giây nghe |
| --- | --- | --- | --- | --- |
| Mô hình chính | 1.392 | 56% | 53% | 3,6 |
| Nghệ sĩ mới | 572 | 53% | 60% | 3,4 |
| Kho mới | 857 | 53% | 49% | 3,4 |

*Bài được tương tác đầu tiên* (lần bấm nghe, ♥ hoặc ⊘ đầu tiên của mỗi danh sách; nhật ký ghi thời điểm đến giây, thứ tự trong cùng một nhật ký là thứ tự thực; 301 danh sách, loại 1 danh sách có ♥/⊘ đầu tiên và lần nghe đầu tiên cùng giây trên hai bài khác nhau). Tương tác đầu tiên là bấm nghe ở 165 danh sách, ♥ ở 110, ⊘ ở 21. Bài ở vị trí 1 được tương tác đầu tiên ở 72% danh sách: người thử duyệt từ trên xuống, nên bảng "mọi danh sách" chủ yếu đo hiệu ứng vị trí (thứ tự đã được trộn ngẫu nhiên nên vẫn so sánh được với tỷ lệ chỗ); bảng "bỏ qua vị trí 1" chỉ giữ các danh sách mà người thử bỏ qua bài đầu để tương tác với một bài khác, là dấu hiệu rõ hơn về bài thu hút sự chú ý. Tỷ lệ kỳ vọng là tỷ lệ chỗ của nguồn đó trong danh sách (bảng sau không tính bài ở vị trí 1); hiệu là thực tế trừ kỳ vọng, tính trong từng người thử.

| Tập | Nguồn | Lần đầu | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |
| --- | --- | --- | --- | --- | --- |
| Mọi danh sách (301 danh sách, 46 người) | Mô hình chính | 120 | 40% | 49% | −14,9 điểm % (KTC 95% −22,4 … −7,1; p < 0,001) |
| Mọi danh sách (301 danh sách, 46 người) | Nghệ sĩ mới | 63 | 21% | 20% | 2,1 điểm % (KTC 95% −4,5 … 9,8; p = 0,582) |
| Mọi danh sách (301 danh sách, 46 người) | Kho mới | 118 | 39% | 30% | 12,8 điểm % (KTC 95% 3,7 … 22,0; p = 0,008) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Mô hình chính | 22 | 26% | 49% | −25,3 điểm % (KTC 95% −36,4 … −13,5; p < 0,001) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Nghệ sĩ mới | 15 | 18% | 20% | 5,0 điểm % (KTC 95% −6,8 … 17,2; p = 0,433) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Kho mới | 47 | 56% | 31% | 20,3 điểm % (KTC 95% 5,8 … 34,8; p = 0,012) |

Việc bài kho mới (bài hiện nay, thường đã quen thuộc) được tương tác đầu tiên nhiều hơn tỷ lệ chỗ của nó là cùng chiều với M1. Do phân tích được đặt ra sau khi xem dữ liệu và gồm nhiều phép so sánh, các giá trị p ở đây chỉ mang tính tham khảo.


**Kết luận thử nghiệm với người dùng** (dữ liệu chốt lúc 21:20 ngày 08/12).

1. **H1: chưa đủ bằng chứng.** Ở 18 người có ít nhất 1 nghệ sĩ kho cũ, bài mô hình chính được ♥ 61%, bài nghệ sĩ mới 54%. Chênh lệch nghiêng về mô hình chính (9 người so với 5) nhưng KTC 95% (−18,8 … 5,8 điểm) vẫn chứa 0. Kết quả cho phép khẳng định rằng nếu bài nghệ sĩ mới được ưa thích hơn thì mức chênh không vượt quá khoảng 5,8 điểm, nhưng chưa cho phép khẳng định mô hình chính tốt hơn. Không tập con kiểm tra độ vững nào ngược chiều có ý nghĩa (danh sách đầu: chưa đủ bằng chứng, bài nghe thử được: chưa đủ bằng chứng, mọi người thử: khác biệt nhỏ). Với 18 người, phép so sánh chỉ phát hiện được hiệu ứng khá lớn (bảng cỡ mẫu); cần thêm người thử có gu nằm trong kho cũ.
2. **Khoảng cách với bài hiện nay chủ yếu đến từ độ cũ của dữ liệu.** Ở người không có nghệ sĩ nào trong kho cũ (22 người), bài kho mới được ♥ hơn bài mô hình chính 34,8 điểm (p < 0,001); ở người có nghệ sĩ trong kho cũ chỉ hơn 9,0 điểm (p = 0,193; chưa rõ chiều). Đây là cold-start do dữ liệu (L8), cũng là lý do nhóm bổ sung kho bài mới.
3. **♥ trong thử nghiệm phản ánh việc nhận ra bài nhiều hơn việc khám phá.** Trong kho mới, bài của nghệ sĩ người thử đã biết được ♥ nhiều hơn nghệ sĩ chưa biết 15,7 điểm; gần như mọi ♥ không kèm theo việc nghe đủ 20 giây (M5), trung vị chỉ 3,5 giây mỗi lượt nghe; bài kho mới được tương tác đầu tiên nhiều hơn tỷ lệ chỗ (phân tích khám phá). Phản hồi trực tiếp trong một lần thử thiên về bài quen, nên giá trị của khám phá cần được đo trong thời gian dài hơn (tỷ lệ quay lại, nghe hết bài).
4. **Mức hài lòng vừa phải:** hài lòng chung 3,41/5 (32 người); người ♥ nhiều hơn thì hài lòng hơn (ρ = 0,52, p = 0,002), nên tỷ lệ ♥ là thước đo hợp lý cho trải nghiệm.
5. **Ý nghĩa đối với hệ thống:** kết quả online không mâu thuẫn với kết quả offline. Ở người dùng có gu nằm trong kho, không có dấu hiệu mô hình chính kém hơn bài nghệ sĩ mới, và chênh lệch với bài hiện nay không có ý nghĩa thống kê; giới hạn lớn nhất đối với người dùng năm 2026 là kho dữ liệu 2005–2009. Đây là chỉ dấu từ một thử nghiệm quy mô nhỏ, không phải kết luận chắc chắn.


**Tỷ lệ ♥ theo số bài đã có trong phiên** (phiên bản online của mục 6.4; 0 = danh sách đầu, chỉ dựa trên nghệ sĩ và bài đã chọn; đánh giá offline chỉ đo được đến 5 bài).

| Số bài trong phiên | mô hình chính | nghệ sĩ mới | kho mới | Bài đã đánh giá |
| --- | --- | --- | --- | --- |
| 0 | 54% | 62% | 82% | 423 |
| 1 | 42% | 41% | 74% | 341 |
| 2 | 49% | 46% | 74% | 341 |
| 3 | 48% | 50% | 65% | 337 |
| 4 | 46% | 44% | 73% | 337 |
| 5 | 49% | 44% | 77% | 261 |
| 6 | 50% | 52% | 72% | 221 |
| 7 | 49% | 42% | 67% | 200 |
| 8 | 43% | 44% | 72% | 180 |
| 9 | 43% | 50% | 59% | 180 |

**Phân tách theo số nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu** (nghệ sĩ đã chọn và nghệ sĩ của bài đã chọn). Kho cũ 2005–2009 gần như không có V-pop và có rất ít K-pop hiện nay (đo trên 60 nghệ sĩ: V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24). Với người thử không có nghệ sĩ nào trong kho cũ, 7 bài kho cũ chỉ dựa vào các nghệ sĩ được ánh xạ ("dịch") sang (gần như luôn theo thể loại, trừ K-pop được ánh xạ sang BoA / Lee Hyori / Se7en), kể cả khi người thử bấm + cho bài kho mới; với người có ít nhất 1 nghệ sĩ, bài kho mới của nghệ sĩ chỉ có ở kho mới không tác động đến 7 bài này, để phần ánh xạ không lấn át nghệ sĩ thực. Vì vậy kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ.

| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Hiệu kho mới − mô hình chính (p) |
| --- | --- | --- | --- | --- | --- |
| 0 nghệ sĩ có trong kho cũ | 25 | 44% | 51% | 79% | 34,8 điểm % (p < 0,001) |
| 1 nghệ sĩ có trong kho cũ | 14 | 47% | 41% | 65% | 11,7 điểm % (p = 0,156) |
| Từ 2 nghệ sĩ có trong kho cũ | 4 | 67% | 56% | 60% | −0,2 điểm % (p = 1,000) |
| Từ 1 nghệ sĩ có trong kho cũ (nhóm dùng để đánh giá mô hình chính) | 18 | 52% | 45% | 64% | 9,0 điểm % (p = 0,193) |


### 5.14 Kiểm soát chất lượng

- 68 kiểm thử tự động xác nhận: không rò rỉ tương lai (lịch sử < thời điểm gợi ý, dữ liệu học trước mốc), đáp án B không chứa 3 bài đầu, ngữ cảnh không đọc lượt cần đoán, mọi trọng số phụ = 0 ⇒ đúng ALS gốc, cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ; v2 tắt (β = gen_w = 0) ⇒ đúng v1; phân tích thử nghiệm với người dùng (interleaving bài kho mới, so sánh trong từng người tham gia).
- Tham số được cố định trước khi chấm tập kiểm tra: A 2026-11-19 10:16:21, B 2026-11-19 10:57:52, C 2026-11-19 11:22:27; tập kiểm tra được chấm lúc 2026-11-19 11:27:01, 2026-11-19 11:31:21, 2026-11-19 11:57:49. Chương trình chấm tập kiểm tra từ chối chạy lại khi đã có kết quả.
- Trong mỗi kịch bản, mọi mô hình dùng cùng tập truy vấn và cùng catalog; seed 42.
- Các lỗi được đính chính trong quá trình thực hiện: phiên bản đầu tiên của kịch bản C đã loại nhầm các đáp án ngoài Top-50K (làm kết quả bị đẩy cao); một lỗi giá trị mặc định của ngữ cảnh N trong cách tính nhanh của C đã được phát hiện và sửa trước khi chấm tập kiểm tra.

### 5.15 Đánh giá v2 và người dùng mới

**Thí nghiệm bổ sung sau khi đã có kết quả v1 trên tập kiểm tra.** Do nhóm đã biết kết quả v1 trên tập kiểm tra, mọi lựa chọn của v2 chỉ dựa trên validation, sau đó tập kiểm tra được đánh giá **một lần** cho mỗi tình huống (quy trình thực nghiệm từ chối đánh giá lại khi kết quả trên tập kiểm tra đã tồn tại).

**Mô phỏng người dùng mới (Acold, Bcold).** Sử dụng đúng các truy vấn của A và B, nhưng ẩn toàn bộ lịch sử của người dùng; thay vào đó là những gì một người mới sẽ điền vào biểu mẫu: 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn. Đáp án giữ nguyên. Vector ALS được fold-in từ các lựa chọn này, giống hệt cách ứng dụng xử lý biểu mẫu.

**Chọn tham số trên validation, hai giai đoạn:**

1. *1a:* β ∈ {0; 0,25; 0,5; 1; 2} × gen_w ∈ {0; 0,5; 1; 2; 4} × biến thể thể loại (coarse/fine). *1b:* art_eps × art_w × giới hạn bài mỗi nghệ sĩ (× w_song cho người mới).
2. *Chọn lại đồng thời:* nhân ×{0,5; 1; 2} các trọng số als_w, knn_w, β, gen_w, art_recent/art_prefix, mk_w quanh điểm tốt nhất, vì việc thêm thành phần mới làm các trọng số cũ không còn tối ưu.

Số cấu hình đã thử: A 140, B 167, Acold 644, Bcold 887.

**Độ vững của mô phỏng người mới.** Cách chọn seed là một giả định, nên nhóm chạy lại trên validation với 12 cách chọn khác (mục 6.11): 3 nghệ sĩ ngẫu nhiên (6 lần rút), chỉ nghệ sĩ, 5 nghệ sĩ, biểu mẫu đầy đủ 10 lựa chọn, 3 nghệ sĩ + 10 bài, nghệ sĩ ngẫu nhiên trong toàn bộ lịch sử.

**Kịch bản C** dùng lưới nhỏ hơn vì quy trình chấm điểm đầy đủ chậm (3.662 truy vấn validation, khoảng 30 giây mỗi cấu hình): 1a art_w × art_prefix × β × gen_w; 1b art_eps × biến thể thể loại × mức β, gen_w; 2 nhân ×{0,5; 1; 2} knn_w, mk_w, rep_w, art_w. Không dùng giới hạn số bài mỗi nghệ sĩ vì C chỉ xếp hạng một đáp án.


## 6. Kết quả và thảo luận

### 6.1 Kết quả trên tập kiểm tra: kịch bản A và B

#### Kịch bản A (646 truy vấn, học trên train + validation)

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0008 | — | 0,0013 | 0,6% | 0,02% |
| BPR | 0,0020 | — | 0,0031 | 0,6% | 1,25% |
| ALS gốc | 0,0036 | 0,0011–0,0070 | 0,0058 | 1,2% | 0,88% |
| Markov | 0,0056 | 0,0015–0,0106 | 0,0060 | 1,2% | 0,89% |
| ItemKNN-phiên | 0,0176 | 0,0094–0,0269 | 0,0201 | 3,7% | 1,56% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,0200** | 0,0111–0,0304 | 0,0225 | 4,2% | 1,49% |

#### Kịch bản B (646 truy vấn, học trên train + validation)

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0002 | — | 0,0003 | 0,2% | 0,02% |
| BPR | 0,0009 | — | 0,0008 | 0,2% | 1,43% |
| ALS gốc | 0,0018 | 0,0003–0,0037 | 0,0036 | 0,8% | 0,88% |
| Markov | 0,0937 | 0,0793–0,1082 | 0,0799 | 23,5% | 0,93% |
| ItemKNN-phiên | 0,0923 | 0,0754–0,1094 | 0,1217 | 20,4% | 1,55% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,2174** | 0,1905–0,2443 | 0,2454 | 34,5% | 1,57% |

Khoảng tin cậy 95% (bootstrap theo người dùng) của mô hình nhóm không chồng lên khoảng của ALS gốc ở cả A và B.

Bảng dưới trình bày đầy đủ bộ metric của L8 trên tập kiểm tra (K = 10):

| Mô hình | Precision | Recall | MAP | NDCG | MRR | Hit |
| --- | --- | --- | --- | --- | --- | --- |
| A — MostPop | 0,0006 | 0,0013 | 0,0002 | 0,0008 | 0,0016 | 0,006 |
| A — ALS gốc | 0,0020 | 0,0058 | 0,0021 | 0,0036 | 0,0037 | 0,012 |
| A — ItemKNN-phiên | 0,0065 | 0,0201 | 0,0148 | 0,0176 | 0,0195 | 0,037 |
| A — Markov | 0,0014 | 0,0060 | 0,0043 | 0,0056 | 0,0084 | 0,012 |
| **A — Nhóm (ALS + D1–D5 + phiên)** | **0,0079** | **0,0225** | **0,0164** | **0,0200** | **0,0234** | **0,042** |
| B — MostPop | 0,0002 | 0,0003 | 0,0001 | 0,0002 | 0,0004 | 0,002 |
| B — ALS gốc | 0,0012 | 0,0036 | 0,0008 | 0,0018 | 0,0013 | 0,008 |
| B — ItemKNN-phiên | 0,0610 | 0,1217 | 0,0685 | 0,0923 | 0,0875 | 0,204 |
| B — Markov | 0,0430 | 0,0799 | 0,0599 | 0,0937 | 0,1954 | 0,235 |
| **B — Nhóm (ALS + D1–D5 + phiên)** | **0,1207** | **0,2454** | **0,1777** | **0,2174** | **0,2543** | **0,345** |

- Mô hình nhóm đứng đầu ở cả 6 metric của cả hai kịch bản: kết luận không phụ thuộc việc chọn metric.
- Markov ở B có MRR cao (0,195) nhưng Recall thấp: mô hình đoán rất đúng bài kế tiếp (thường là bài tiếp theo trong album) nhưng không phủ được các bài xa hơn trong phiên.

### 6.2 Kịch bản C — so với bài báo gốc

| Mô hình | Biến thể | R@5 | NDCG@5 | R@10 | NDCG@10 | R@20 | NDCG@20 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| *Bài báo — tốt nhất fine-tune (LLaMA-2-13B)* | *Bảng 5* | *0,237* | *0,129* | *0,327* | *0,158* | *0,404* | *0,177* |
| *Bài báo — tốt nhất zero-shot (LLaMA-3-70B)* | *Bảng 5* | *0,039* | *0,025* | *0,063* | *0,033* | *0,124* | *0,048* |
| MostPop | mọi vị trí, Top-50K | 0,001 | 0,000 | 0,002 | 0,001 | 0,003 | 0,001 |
| MostPop | mọi vị trí, toàn kho | 0,001 | 0,000 | 0,002 | 0,001 | 0,003 | 0,001 |
| ALS gốc | mọi vị trí, Top-50K | 0,002 | 0,001 | 0,004 | 0,002 | 0,007 | 0,003 |
| ALS gốc | mọi vị trí, toàn kho | 0,002 | 0,001 | 0,004 | 0,002 | 0,007 | 0,003 |
| ItemKNN-phiên | mọi vị trí, Top-50K | 0,161 | 0,121 | 0,204 | 0,135 | 0,237 | 0,143 |
| ItemKNN-phiên | mọi vị trí, toàn kho | 0,234 | 0,169 | 0,312 | 0,194 | 0,370 | 0,209 |
| Markov | mọi vị trí, Top-50K | 0,189 | 0,175 | 0,198 | 0,178 | 0,205 | 0,180 |
| Markov | mọi vị trí, toàn kho | 0,300 | 0,276 | 0,314 | 0,280 | 0,324 | 0,283 |
| **Nhóm (tổ hợp)** | mọi vị trí, Top-50K | **0,202** | **0,183** | **0,219** | **0,189** | **0,236** | **0,193** |
| **Nhóm (tổ hợp)** | mọi vị trí, toàn kho | **0,322** | **0,293** | **0,349** | **0,301** | **0,377** | **0,308** |
| MostPop | lượt cuối, Top-50K | 0,001 | 0,000 | 0,002 | 0,001 | 0,003 | 0,001 |
| MostPop | lượt cuối, toàn kho | 0,001 | 0,000 | 0,002 | 0,001 | 0,003 | 0,001 |
| ALS gốc | lượt cuối, Top-50K | 0,002 | 0,001 | 0,004 | 0,002 | 0,007 | 0,003 |
| ALS gốc | lượt cuối, toàn kho | 0,002 | 0,001 | 0,004 | 0,002 | 0,007 | 0,003 |
| ItemKNN-phiên | lượt cuối, Top-50K | 0,120 | 0,086 | 0,177 | 0,104 | 0,226 | 0,117 |
| ItemKNN-phiên | lượt cuối, toàn kho | 0,174 | 0,125 | 0,271 | 0,156 | 0,360 | 0,179 |
| Markov | lượt cuối, Top-50K | 0,184 | 0,171 | 0,192 | 0,174 | 0,199 | 0,175 |
| Markov | lượt cuối, toàn kho | 0,299 | 0,275 | 0,313 | 0,279 | 0,323 | 0,282 |
| **Nhóm (tổ hợp)** | lượt cuối, Top-50K | **0,196** | **0,178** | **0,213** | **0,184** | **0,230** | **0,188** |
| **Nhóm (tổ hợp)** | lượt cuối, toàn kho | **0,318** | **0,289** | **0,347** | **0,298** | **0,377** | **0,306** |

Số lần đoán: mọi vị trí 379.170, lượt cuối 42.130 (một lần mỗi phiên kiểm tra). Bài báo còn báo cáo Recall@10 = 0,334 cho một cấu hình fusion (mục 5.3).

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

#### Đáp án là bài nghe lại hay bài mới

60% lượt nghe là nghe lại bài đã nghe, và kịch bản C tính cả bài nghe lại. Để kiểm tra kết quả cao ở C có phải do đoán lại bài cũ hay không, nhóm tách 42.130 truy vấn của tập kiểm tra (lượt cuối) theo loại đáp án. Không có đáp án lặp trong cùng phiên vì phiên trong bộ dữ liệu không chứa bài trùng.

| NDCG@10 (tập kiểm tra) | Tất cả | Lặp lại bài nghe ở phiên trước (63%) | Bài mới với người dùng (37%) |
| --- | --- | --- | --- |
| Top-50K — ItemKNN-phiên | 0,104 | 0,111 | 0,094 |
| Top-50K — Markov | 0,174 | 0,183 | 0,159 |
| **Top-50K — Nhóm (tổ hợp)** | **0,184** | **0,194** | **0,167** |
| Toàn kho — Nhóm (tổ hợp) | 0,298 | 0,309 | 0,280 |
| *Bài báo (Top-50K)* | *0,158* | | |

![C theo loại đáp án](results/figures/l8_c_by_kind.png)

Bài nghe lại dễ đoán hơn một chút, nhưng **khi chỉ tính bài mới với người dùng, mô hình nhóm vẫn đạt 0,167 (Top-50K), cao hơn 0,158 của bài báo** (số liệu của bài báo gồm cả bài nghe lại). Như vậy, lợi thế ở C không đến từ việc đoán lại bài đã nghe.

#### Kịch bản C với v2

Do hệ thống sử dụng v2, nhóm đánh giá lại kịch bản C với v2: bổ sung thành phần nghệ sĩ (để β có tác dụng), nghệ sĩ tương tự và thể loại vào bộ C v1; chọn tham số trên validation C (171 cấu hình), đánh giá trên tập kiểm tra một lần, đoán **bài cuối** phiên (42.130 truy vấn; 15.768 truy vấn có đáp án là bài người dùng chưa từng nghe).

| | Top-50K v1 | Top-50K v2 | Toàn kho v1 | Toàn kho v2 |
| --- | --- | --- | --- | --- |
| NDCG@10 | 0,184 | 0,186 | 0,298 | 0,306 |
| Recall@10 | 0,213 | 0,217 | 0,347 | 0,361 |
| NDCG@10, chỉ đáp án là bài mới với người dùng | 0,167 | 0,168 | 0,280 | 0,287 |
| Recall@10, chỉ đáp án là bài mới với người dùng | 0,190 | 0,192 | 0,324 | 0,331 |

Chênh lệch NDCG@10 (v2 − v1), KTC 95%: Top-50K [0,0021; 0,0031] (có ý nghĩa); toàn kho [0,0069; 0,0085]; riêng đáp án là bài mới với người dùng [0,0010; 0,0025]. Bài báo: NDCG@10 0,158, Recall@10 0,327.

Số liệu v1 ở đây là biến thể **đoán bài cuối phiên**, trùng với kết quả v1 đã báo cáo trước đó (bảng trên có thêm biến thể đoán mọi vị trí). v2 cho C chọn thành phần nghệ sĩ và thể loại nhưng không chọn nghệ sĩ tương tự (β = 0), cùng kết luận với A và B: khi đã có phiên và lịch sử, tín hiệu nội dung chỉ cải thiện thêm một chút. Khoảng tin cậy được lấy mẫu theo truy vấn; mỗi người dùng có nhiều truy vấn nên khoảng tin cậy thực tế rộng hơn.


### 6.3 Đóng góp của từng nguồn dữ liệu (ablation trên validation)

Các thành phần được thêm lần lượt; ở mỗi bước, giá trị tốt nhất theo NDCG@10 trên validation được giữ lại (giá trị 0 đứng đầu lưới, nên thành phần không cải thiện kết quả sẽ tự tắt). Vòng 3 (Phụ lục A.4) tinh chỉnh đồng thời các trọng số chính (Phụ lục A). Lý do từng nguồn đóng góp nhiều hay ít, dựa trên thống kê trực tiếp trên dữ liệu, được phân tích ở chương 3.

| Thêm vào | A NDCG@10 | A tăng | B NDCG@10 | B tăng |
| --- | --- | --- | --- | --- |
| ALS gốc | 0,0065 |  | 0,0039 |  |
| +D4 độ mới (tau) | 0,0080 | +24% | 0,0049 | +27% |
| +D2 nghệ sĩ (w, delta) | 0,0080 | 0 (tắt) | 0,0049 | 0 (tắt) |
| +D3a phiên gần nhất (N, lam) | 0,0086 | +7% | 0,0079 | +62% |
| +ưa thích nghệ sĩ | 0,0212 | +146% | 0,1335 | +1580% |
| +D2 CF nghệ sĩ (cfart) | 0,0212 | 0 (tắt) | 0,1335 | 0 (tắt) |
| +D3b ItemKNN-phiên | 0,0228 | +7% | 0,1939 | +45% |
| +D3c Markov | 0,0234 | +3% | 0,2045 | +5% |
| +D5 khung giờ (gamma) | 0,0239 | +2% | 0,2053 | +0% |
| +phổ biến / beta | 0,0239 | 0 (tắt) | 0,2053 | 0 (tắt) |
| Tinh chỉnh đồng thời (vòng 3) | 0,0240 | | 0,2184 | |

![Ablation A và B](results/figures/ablation_AB.png)

Kịch bản C (validation, lượt cuối, NDCG@10 Top-50K / toàn kho): ALS gốc 0,001 / 0,001; +D3b ItemKNN-phiên 0,121 / 0,185; +D3c Markov 0,177 / 0,266. Tinh chỉnh đồng thời: 0,206 (Top-50K). Ở kịch bản C, Markov là thành phần chính; ALS và ưa thích nghệ sĩ không cải thiện kết quả khi đoán bài kế tiếp.

**D1 — học thêm nhật ký validation trước khi chấm tập kiểm tra** (cùng tham số, kết quả trên tập kiểm tra):

| | Chỉ học train | Học train + val (D1) |
| --- | --- | --- |
| A — NDCG@10 nhóm (580 / 646 truy vấn) | 0,0166 | 0,0200 |
| B — NDCG@10 nhóm (580 / 646 truy vấn) | 0,1699 | 0,2174 |

D1 còn bổ sung 66 người dùng có dữ liệu học, nên hai tập truy vấn khác nhau (580 so với 646).

### 6.4 Gợi ý cập nhật theo từng bài trong phiên

Theo góp ý của giảng viên, gợi ý cần thay đổi ngay sau bài thứ 1, 2, 3… thay vì chờ đủ 3 bài, còn gợi ý đầu tiên dựa trên toàn bộ lịch sử. Ứng dụng thực hiện đúng như vậy với quy tắc: khi phiên chưa có bài nào thì dùng tham số A, từ 1 bài trở đi dùng tham số B (lai chuyển dịch, mục 4.3), không cần huấn luyện lại.

Kiểm tra trên tập validation (học trên train): với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí k+1…10 (định nghĩa của B với tiền tố k; k = 0 là A). 516 truy vấn chung là những người dùng có cùng phiên được chọn cho mọi k.

| Số bài đã nghe | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| **Quy tắc của ứng dụng** | 0,022 | 0,178 | 0,202 | 0,214 | 0,221 | 0,234 |
| Luôn tham số A | 0,022 | 0,024 | 0,027 | 0,027 | 0,029 | 0,030 |
| Luôn tham số B | 0,016 | 0,178 | 0,202 | 0,214 | 0,221 | 0,234 |
| ALS gốc | 0,005 | 0,004 | 0,004 | 0,004 | 0,005 | 0,004 |
| Số đáp án trung bình | 6,4 | 5,8 | 5,2 | 4,6 | 4,0 | 3,4 |

![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)

- **Bài đầu tiên của phiên tăng NDCG khoảng 8 lần**; các bài sau tiếp tục cải thiện nhưng mức tăng giảm dần. Chờ đủ 3 bài sẽ bỏ lỡ phần lớn mức cải thiện.
- Tham số B (chọn ở k = 3) cho kết quả tốt với mọi k ≥ 1; dùng tham số A ở giữa phiên gần như không tận dụng được thông tin của phiên.

**Tham số riêng cho từng độ dài phiên.** Nhóm thay đổi từng tham số của B (9 tham số, 2–3 giá trị mỗi tham số) ở k = 1, 2, 5 và giữ thay đổi tốt nhất. Giá trị được chọn trên chính các truy vấn này nên mức tăng là cận trên lạc quan:

| k | NDCG@10 với B | Thay đổi tốt nhất | Sau thay đổi | Mức tăng | KTC 95% (bootstrap cặp) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,1786 | knn_w 1 → 2 | 0,1803 | +0,0017 | −0,0035 … 0,0063 |
| 2 | 0,2024 | N 3 → 1 | 0,2055 | +0,0031 | 0,0002 … 0,0063 |
| 5 | 0,2312 | lam 0,7 → 0,9 | 0,2322 | +0,0010 | −0,0022 … 0,0051 |

Mức tăng tối đa khoảng 1,5%, nằm trong phạm vi nhiễu, và mỗi độ dài phiên lại ưu tiên một tham số khác nhau (dấu hiệu khớp nhiễu). Do đó nhóm giữ một bộ tham số B cho mọi độ dài phiên từ 1 bài trở lên.

### 6.5 Ngoài độ chính xác: độ mới, đa dạng, nghệ sĩ quen

![Ngoài độ chính xác](results/figures/l8_beyond_accuracy.png)

| Mô hình (tập kiểm tra) | Độ mới (bit) | Đa dạng nghệ sĩ | ILD | Nghệ sĩ quen | Bài long tail | log độ phổ biến | Độ phủ catalog |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A — MostPop | 2,19 | 0,83 | 0,47 | 40% | 0% | 5,19 | 0,02% |
| A — ALS gốc | 3,81 | 0,63 | 0,60 | 80% | 1% | 4,08 | 0,88% |
| A — ItemKNN-phiên | 7,30 | 0,45 | 0,62 | 72% | 66% | 1,95 | 1,56% |
| A — Markov | 4,11 | 0,76 | 0,72 | 44% | 17% | 3,92 | 0,89% |
| **A — Nhóm (ALS + D1–D5 + phiên)** | 6,02 | 0,18 | 0,50 | 100% | 41% | 2,69 | 1,49% |
| *A — đáp án thật* | | | | *64%* | *58%* | *2,06* | |
| B — MostPop | 2,19 | 0,83 | 0,47 | 40% | 0% | 5,19 | 0,02% |
| B — ALS gốc | 3,81 | 0,63 | 0,60 | 80% | 1% | 4,08 | 0,88% |
| B — ItemKNN-phiên | 7,14 | 0,40 | 0,65 | 86% | 64% | 2,02 | 1,55% |
| B — Markov | 4,26 | 0,75 | 0,71 | 45% | 19% | 3,83 | 0,93% |
| **B — Nhóm (ALS + D1–D5 + phiên)** | 6,35 | 0,15 | 0,47 | 100% | 47% | 2,47 | 1,57% |
| *B — đáp án thật* | | | | *75%* | *57%* | *2,09* | |

Độ mới = −log₂(số người nghe / số người dùng), trung bình 10 bài; đa dạng nghệ sĩ = số nghệ sĩ khác nhau / 10; ILD = 1 − cosine trung bình giữa các cặp bài (vector ALS); long tail = bài < 10 người nghe. Độ bất ngờ (Ge et al. 2010: bài trúng không có trong danh sách MostPop) trùng với Precision vì MostPop gần như không trúng; nhóm thay bằng "trúng bài của nghệ sĩ mới" (mục 6.8).

1. **Độ phổ biến của gợi ý gần với đáp án**: mô hình nhóm 2,69 / 2,47 so với đáp án 2,06; ALS gốc 4,08, MostPop 5,19.
2. **Bong bóng nghệ sĩ quen**: 100% gợi ý của mô hình nhóm thuộc nghệ sĩ người dùng đã nghe, khoảng 1,5–1,8 nghệ sĩ trong 10 bài, trong khi 36% (A) / 25% (B) đáp án là nghệ sĩ mới. Đây là exploration bias: việc tối ưu NDCG offline đẩy mô hình về phía nghệ sĩ quen. Nguyên nhân là thành phần ưa thích nghệ sĩ có trọng số lớn (art_w = 4) trên log(aff + 10⁻⁵), nên bài của nghệ sĩ chưa nghe bị trừ khoảng 46 điểm.

### 6.6 Long tail và hiệu chỉnh popularity bias (IPS)

| Nhóm bài (số người nghe trong dữ liệu học) | 0 | 1 | 2–4 | 5–9 | ≥10 |
| --- | --- | --- | --- | --- | --- |
| A — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,009 |
| A — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,004 | 0,013 | 0,008 | 0,009 | 0,023 |
| B — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,007 |
| B — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,127 | 0,150 | 0,329 | 0,282 | 0,345 |
| B — tỷ lệ đáp án | 12,0% | 8,4% | 21,2% | 16,0% | 42,5% |

![Long tail](results/figures/longtail_AB.png)

- ALS gốc chỉ trúng bài có ≥ 10 người nghe; mô hình nhóm trúng cả bài có 1–9 người nghe và một phần bài chưa ai nghe (được chấm điểm qua nghệ sĩ). Catalog coverage tăng gần gấp đôi so với ALS gốc.
- Trừ điểm phổ biến (β) không cải thiện NDCG ở cả A và B; tín hiệu nghệ sĩ và phiên đã tự đẩy bài ít người nghe lên.

Recall tự chuẩn hóa (SNIPS, Yang et al. 2018): mỗi đáp án có trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ. γ = 0 là Recall thường; γ càng lớn thì trúng bài ít người nghe càng được tính nhiều.

| Recall@10 (tập kiểm tra) | γ = 0 | γ = 0,5 | γ = 1 | Thay đổi khi γ = 1 |
| --- | --- | --- | --- | --- |
| A — Nhóm (ALS + D1–D5 + phiên) | 0,0225 | 0,0202 | 0,0188 | −16% |
| A — ItemKNN-phiên | 0,0201 | 0,0175 | 0,0159 | −21% |
| A — ALS gốc | 0,0058 | 0,0047 | 0,0042 | −28% |
| B — Nhóm (ALS + D1–D5 + phiên) | 0,2454 | 0,2328 | 0,2223 | −9% |
| B — ItemKNN-phiên | 0,1217 | 0,1162 | 0,1117 | −8% |
| B — ALS gốc | 0,0036 | 0,0025 | 0,0020 | −45% |

![IPS](results/figures/l8_ips.png)

Thứ hạng các mô hình không đổi với mọi γ, nên "mô hình nhóm tốt nhất" không phải do popularity bias của metric; ALS gốc giảm nhiều nhất vì số ít bài nó dự đoán trúng chủ yếu là bài phổ biến. Hạn chế: dữ liệu không có nhật ký hiển thị nên pᵢ chỉ được xấp xỉ theo độ phổ biến.

### 6.7 Theo mức độ hoạt động của người dùng

Chia 646 người dùng của tập kiểm tra thành 3 nhóm bằng nhau theo số lượt nghe trước thời điểm gợi ý (ngưỡng khoảng 2.100 và 5.500 lượt).

| NDCG@10 (tập kiểm tra) | Ít nghe (1/3 dưới) | Trung bình | Nghe nhiều (1/3 trên) |
| --- | --- | --- | --- |
| A — Nhóm (ALS + D1–D5 + phiên) | 0,0071 | 0,0208 | 0,0320 |
| A — ALS gốc | 0,0040 | 0,0029 | 0,0039 |
| B — Nhóm (ALS + D1–D5 + phiên) | 0,2262 | 0,2195 | 0,2067 |
| B — ALS gốc | 0,0039 | 0,0009 | 0,0005 |

![Theo mức độ nghe](results/figures/l8_activity.png)

- **Đầu phiên (A):** người dùng nghe nhiều được gợi ý tốt hơn khoảng 4,5 lần so với người dùng ít nghe, do mô hình dựa vào lịch sử.
- **Giữa phiên (B):** khoảng cách gần như biến mất (0,226 / 0,220 / 0,207): vài bài trong phiên đủ bù cho lịch sử ít. Đây là thêm một lý do để cập nhật gợi ý ngay sau từng bài.

### 6.8 Chế độ khám phá: đường đánh đổi

Chế độ khám phá: tối đa **m** bài của nghệ sĩ người dùng đã biết; các vị trí còn lại là bài tốt nhất của từng nghệ sĩ mới (mỗi nghệ sĩ một bài), xếp theo cùng điểm của mô hình. Đây là tham số điều chỉnh của ứng dụng (lai kết hợp ở giao diện, mục 4.3), được chọn trên tập validation.

| Validation | NDCG@10 A | NDCG@10 B | Trúng nghệ sĩ mới A | Trúng nghệ sĩ mới B | Đa dạng nghệ sĩ B | Độ mới B |
| --- | --- | --- | --- | --- | --- | --- |
| Chế độ chính xác | 0,024 | 0,218 | 0,0% | 0,0% | 0,15 | 6,56 |
| m = 0 | 0,001 | 0,003 | 1,2% | 1,0% | 1,00 | 4,98 |
| m = 1 | 0,010 | 0,086 | 1,2% | 1,0% | 1,00 | 5,14 |
| **m = 2 (ứng dụng)** | 0,012 | 0,122 | 0,8% | 1,0% | 0,91 | 5,28 |
| m = 3 | 0,015 | 0,143 | 0,8% | 0,8% | 0,82 | 5,42 |
| m = 4 | 0,017 | 0,162 | 0,7% | 0,7% | 0,73 | 5,59 |
| m = 5 | 0,019 | 0,176 | 0,5% | 0,5% | 0,63 | 5,76 |
| m = 7 | 0,022 | 0,200 | 0,3% | 0,5% | 0,44 | 6,09 |

![Đường đánh đổi khám phá](results/figures/explore_curve.png)

- **Chọn m = 2**: ở B giữ tỷ lệ trúng nghệ sĩ mới ở mức cao nhất (1,0%, như m = 0) mà vẫn giữ được 56% NDCG của chế độ chính xác; từ m = 3 tỷ lệ trúng nghệ sĩ mới giảm dần.
- **Offline gần như không đo được giá trị khám phá**: đánh đổi gần một nửa NDCG chỉ để trúng thêm khoảng 1% truy vấn, vì đáp án chỉ gồm bài người dùng tự tìm đến (exposure bias) và rất khó trúng đúng từng bài của nghệ sĩ mới. Đó là lý do cần đánh giá online (mục 5.13).
- Hạn chế: độ mới của chế độ khám phá thấp hơn (5,3 so với 6,6 bit) vì với nghệ sĩ chưa nghe, điểm chủ yếu đến từ ALS vốn nghiêng về bài phổ biến.
- **Ứng dụng hiện dùng ba chế độ** (mục 6.11): mô hình chính (10 + 0), cân bằng (7 + 3) và khám phá (2 + 8). Bài khám phá đứng cuối danh sách và được chọn theo nghệ sĩ tương tự và thể loại thay cho điểm chính ở bảng trên, để giảm thiên hướng về bài phổ biến; NDCG gần như bằng nhau giữa hai cách chọn.

### 6.9 Vì sao CF theo phiên vượt mô hình đa phương thức của bài báo

1. Người dùng LastFM thường nghe album/playlist theo thứ tự; Markov và ItemKNN-phiên đếm trực tiếp quy luật này từ hàng trăm nghìn phiên.
2. Audio/lời bài hát mô tả bài *giống nhau*, không mô tả *thứ tự*; chính bài báo ghi nhận nội dung chỉ đưa NDCG@10 fine-tune từ 0,155 lên 0,158.
3. Mô hình chuỗi + LLM phải học vector cho từng bài; với hàng trăm nghìn bài ít người nghe, vector học kém (zero-shot NDCG@10 0,021–0,033). Phương pháp đếm không cần học vector.
4. Bài báo không so với baseline đơn giản (Markov, ItemKNN-phiên); các nghiên cứu so sánh (Ludewig & Jannach 2018; Ferrari Dacrema et al. 2019) đã chỉ ra baseline đơn giản được tinh chỉnh tốt thường ngang hoặc hơn mạng nơ-ron trong gợi ý theo phiên.

Các điểm khác biệt về protocol so với bài báo: số người dùng của tập kiểm tra là 665 (bài báo: 638) và của tập validation là 78 (bài báo: 60); bài báo không nêu vị trí cần đoán và tập ứng viên (nhóm chạy cả hai phương án); Top-50K của nhóm được tính từ dữ liệu học (bài báo: toàn bộ nhật ký); Recall trên Top-50K của nhóm thấp hơn bài báo vì khoảng 50% đáp án của tập kiểm tra nằm ngoài Top-50K.

### 6.10 Học được bias có phải điểm cộng?

Từ góp ý của giảng viên rằng dữ liệu có thể quá bias, nhóm đặt câu hỏi: nếu mô hình học được bias và dự đoán đúng thì đó có phải là điểm cộng hay không. Câu trả lời của nhóm là có, với điều kiện tách bạch được ba vấn đề sau.

1. **Quy luật nghe thật thì nên học.** Nghe theo album/playlist là hành vi thật; hệ gợi ý giữa phiên đoán được bài tiếp theo là có ích, và đây là lý do mô hình vượt bài báo ở C.
2. **Tuy nhiên, metric offline thưởng cho việc tái hiện bias**, nên điểm cao không có nghĩa người dùng được lợi tương ứng. Nhóm đo kết quả đến từ đâu: bài lặp hay bài mới (6.2), bài phổ biến hay long tail (6.6), người dùng nhiều hay ít lịch sử (6.7), nghệ sĩ quen hay mới (6.5).
3. **Cái giá cần chỉ ra:** bong bóng nghệ sĩ quen (100% nghệ sĩ quen). Nhóm không sửa mô hình chính (để giữ kết quả đã chốt) mà đưa ra chế độ khám phá có đường đánh đổi đo được, và để người dùng thật quyết định thông qua thử nghiệm online.

### 6.11 v2 và người dùng mới

Kết quả trên tập kiểm tra (đánh giá một lần), NDCG@10 với khoảng tin cậy 95% (bootstrap theo truy vấn, một truy vấn mỗi người dùng). "Chênh lệch" là v2 − v1 trên cùng truy vấn:

| Tình huống | Truy vấn | v1 | v2 | Chênh lệch [KTC 95%] | Có ý nghĩa | Số nghệ sĩ trong top-10 (v1 → v2) | Bài của nghệ sĩ chưa biết (v1 → v2) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 646 | 0,0200 | 0,0198 | −0,0001 [−0,0008; 0,0005] | không | 1,76 → 1,94 | 0% → 0% |
| B — giữa phiên, có lịch sử | 646 | 0,2174 | 0,2238 | 0,0064 [0,0027; 0,0104] | có | 1,48 → 1,49 | 0% → 0% |
| Acold — người mới, đầu phiên | 646 | 0,0035 | 0,0049 | 0,0015 [−0,0016; 0,0057] | không | 1,95 → 3,66 | 0% → 56% |
| Bcold — người mới, giữa phiên | 646 | 0,2169 | 0,2223 | 0,0055 [0,0014; 0,0096] | có | 1,48 → 1,50 | 0% → 1% |

Nhận xét:

- *Người dùng có lịch sử:* tín hiệu Deezer không cải thiện kết quả (validation chọn β = 0, gen_w = 0). B tăng có ý nghĩa nhờ chọn lại trọng số Markov (mk_w từ 1 xuống 0,5) trong giai đoạn chọn đồng thời, không phải nhờ tín hiệu mới. Như vậy, với người dùng có lịch sử, v2 về thực chất là v1 với trọng số được chọn lại.
- *Người mới giữa phiên (Bcold):* mức tăng nhỏ nhưng có ý nghĩa ở cả validation và tập kiểm tra, và v2 thắng ở cả 12 cách chọn seed (bảng dưới).
- *Người mới đầu phiên (Acold):* độ chính xác tăng không có ý nghĩa (đáp án rất thưa: khoảng 1% truy vấn có bài trúng), nhưng danh sách đa dạng hơn rõ rệt: khoảng một nửa số bài là của nghệ sĩ người dùng chưa chọn, thay vì gần như 0%. Đây là mục đích chính của v2 đối với biểu mẫu cho người mới.

**Trúng bài của nghệ sĩ mới** (tập kiểm tra, đo bổ sung sau lần đánh giá với tham số đã chốt; NDCG@10 của lần đo này trùng với lần đánh giá). Chỉ tính đáp án là bài của nghệ sĩ người dùng chưa biết (chưa chọn trong biểu mẫu / chưa nghe, và không có trong phiên):

| Tình huống | Truy vấn có đáp án như vậy | Đáp án như vậy | Trúng (v1 → v2) | Recall@10 trên các đáp án này (v1 → v2) | Truy vấn trúng ít nhất 1 (v1 → v2) |
| --- | --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 348 | 1.628 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |
| B — giữa phiên, có lịch sử | 261 | 732 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |
| Acold — người mới, đầu phiên | 624 | 3.442 | 0 → 8 | 0,00% → 0,23% | 0,0% → 1,3% |
| Bcold — người mới, giữa phiên | 425 | 1.430 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |

v1 không bao giờ trúng bài của nghệ sĩ lạ (v1 gần như chỉ gợi ý nghệ sĩ quen). Chỉ ở Acold, nơi validation chọn β = 4, v2 trúng được: 8 truy vấn so với 0 trên cùng tập truy vấn (kiểm định dấu p ≈ 0,008). Con số tuyệt đối rất nhỏ, nhưng là bằng chứng offline trực tiếp cho thấy thành phần nghệ sĩ tương tự tìm ra được nghệ sĩ mới đúng gu.

**Độ vững theo cách chọn seed** (validation, NDCG@10, tham số đã chốt):

| Cách chọn seed | Acold v1 | Acold v2 | Bcold v1 | Bcold v2 |
| --- | --- | --- | --- | --- |
| 3 nghệ sĩ + 3 bài nghe nhiều nhất (chuẩn) | 0,0068 | 0,0088 | 0,2165 | 0,2211 |
| 3 nghệ sĩ + 3 bài ngẫu nhiên | 0,0094 | 0,0080 | 0,2178 | 0,2207 |
| Chỉ 3 nghệ sĩ | 0,0068 | 0,0086 | 0,2174 | 0,2213 |
| 5 nghệ sĩ + 5 bài | 0,0071 | 0,0080 | 0,2161 | 0,2194 |
| 3 ngẫu nhiên, lần rút 1 | 0,0024 | 0,0041 | 0,2176 | 0,2198 |
| 3 ngẫu nhiên, lần rút 2 | 0,0091 | 0,0071 | 0,2180 | 0,2198 |
| 3 ngẫu nhiên, lần rút 3 | 0,0089 | 0,0074 | 0,2195 | 0,2212 |
| 3 ngẫu nhiên, lần rút 4 | 0,0016 | 0,0036 | 0,2194 | 0,2235 |
| 3 ngẫu nhiên, lần rút 5 | 0,0066 | 0,0076 | 0,2208 | 0,2230 |
| Form đầy đủ 10 lựa chọn | 0,0068 | 0,0089 | 0,2138 | 0,2164 |
| 3 nghệ sĩ + 10 bài | 0,0067 | 0,0088 | 0,2159 | 0,2189 |
| 3 nghệ sĩ ngẫu nhiên trong toàn lịch sử | 0,0008 | 0,0004 | 0,2154 | 0,2170 |

v2 thắng v1 ở 8/12 cách (Acold), 12/12 cách (Bcold). Với Acold, v2 thắng khi seed là nghệ sĩ nghe nhiều nhất (đúng với lựa chọn của người dùng thực), còn với seed ngẫu nhiên thì hai phiên bản ngang nhau.

**Người mới theo số bài đã nghe trong phiên** (validation, 516 truy vấn có đủ 5 bài, cùng truy vấn cho mọi dòng):

| Mô hình | 0 bài | 1 bài | 2 bài | 3 bài | 4 bài | 5 bài |
| --- | --- | --- | --- | --- | --- | --- |
| Người mới, v2 (Acold khi 0 bài, Bcold từ 1 bài) | 0,005 | 0,182 | 0,209 | 0,219 | 0,225 | 0,230 |
| Người mới, v1 (tham số A / B) | 0,004 | 0,175 | 0,201 | 0,213 | 0,221 | 0,230 |
| Người mới, luôn tham số Acold | 0,005 | 0,006 | 0,007 | 0,012 | 0,027 | 0,055 |
| Có lịch sử (mục 6.4, quy tắc của ứng dụng) | 0,022 | 0,178 | 0,202 | 0,214 | 0,221 | 0,234 |

Chỉ sau một bài trong phiên, kết quả cho người mới đã gần bằng người có lịch sử: dữ liệu phiên (ItemKNN, Markov, nghệ sĩ trong phiên) quan trọng hơn lịch sử dài. Khi chưa nghe bài nào (0 bài), kết quả cho người mới thấp hơn nhiều; đây là trường hợp biểu mẫu và v2 phát huy tác dụng.

![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)

#### Ba chế độ của ứng dụng: số vị trí dành cho nghệ sĩ mới

Với người dùng có lịch sử, validation chọn β = 0, nên danh sách chính gần như không có nghệ sĩ mới. Đưa β trực tiếp vào điểm số thì khó điều khiển và tốn nhiều độ chính xác (A: β = 1 mất 24% NDCG trong khi chỉ 13% bài là của nghệ sĩ mới). Vì vậy ứng dụng dành riêng d vị trí cuối của 10 bài cho nghệ sĩ người dùng chưa biết (chưa nghe, chưa chọn, không có trong phiên), mỗi nghệ sĩ 1 bài, xếp hạng bằng điểm có thành phần nghệ sĩ tương tự và thể loại (bộ tham số của Acold). Ba chế độ: *mô hình chính* d = 0 (v2 đã chốt), *cân bằng* d = 3 (7 + 3, mặc định), *khám phá* d = 8 (2 + 8). Đây là chính sách trình bày của ứng dụng, không thay đổi các tham số đã khóa; các số liệu dưới đây chỉ đo trên validation.

| Tình huống | 10 + 0 | 9 + 1 | 8 + 2 | 7 + 3 | 6 + 4 | 2 + 8 |
| --- | --- | --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử: NDCG@10 | 0,0241 | 0,0237 | 0,0230 | 0,0226 | 0,0209 | 0,0120 |
| A — đầu phiên, có lịch sử: bài của nghệ sĩ mới | 0% | 10% | 20% | 30% | 40% | 80% |
| B — giữa phiên, có lịch sử: NDCG@10 | 0,2197 | 0,2157 | 0,2106 | 0,2036 | 0,1935 | 0,1254 |
| B — giữa phiên, có lịch sử: bài của nghệ sĩ mới | 0% | 10% | 20% | 30% | 40% | 78% |
| Acold — người mới, đầu phiên: NDCG@10 | 0,0088 | 0,0090 | 0,0084 | 0,0083 | 0,0079 | 0,0073 |
| Acold — người mới, đầu phiên: bài của nghệ sĩ mới | 54% | 56% | 59% | 62% | 66% | 86% |
| Bcold — người mới, giữa phiên: NDCG@10 | 0,2211 | 0,2185 | 0,2142 | 0,2074 | 0,1970 | 0,1292 |
| Bcold — người mới, giữa phiên: bài của nghệ sĩ mới | 2% | 11% | 21% | 31% | 41% | 78% |

Mỗi vị trí dành cho nghệ sĩ mới tốn khoảng 2–3% NDCG; chế độ 7 + 3 tốn khoảng 6–7% ở mọi tình huống và nâng số nghệ sĩ khác nhau trong top-10 từ khoảng 1,5–2 lên khoảng 4,5. Số lần trúng bài của nghệ sĩ mới gần như không đổi (vài truy vấn trên vài trăm): đáp án offline là những gì người dùng tự tìm ra vào năm 2009, nên đánh giá offline không đo được lợi ích của khám phá (exposure bias, L8). Lợi ích này được đo bằng thử nghiệm online (mục 5.13).

**Chọn nghệ sĩ mới theo nghệ sĩ tương tự hay theo điểm mô hình chính** (chế độ 2 + 8, validation):

| Tình huống | NDCG@10 (tương tự / mô hình chính) | Truy vấn trúng bài nghệ sĩ mới | log độ phổ biến trung bình của bài gợi ý |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0,0120 / 0,0126 | 1 / 5 (trên 311) | 3,52 / 4,59 |
| B — giữa phiên, có lịch sử | 0,1254 / 0,1227 | 1 / 8 (trên 234) | 2,84 / 4,21 |

Độ chính xác như nhau. Điểm mô hình chính (chủ yếu ALS) chọn nghệ sĩ mới nổi tiếng hơn (độ phổ biến gấp khoảng 3–4 lần) và trúng nhiều hơn một chút (số đếm nhỏ, và đáp án offline thiên về bài phổ biến). Nhóm chọn cách dùng nghệ sĩ tương tự: sát gu, ít phổ biến hơn (đúng hướng long tail) và có lý do giải thích được ("X giống Y, nghệ sĩ bạn đang nghe"). Cách còn lại vẫn được giữ như một tùy chọn của hệ thống.


## 7. Hệ thống thử nghiệm

### 7.1 Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

- Hệ thống chạy trên một máy (máy tính dùng khi trình bày), không triển khai lên máy chủ.
- Giao diện lập trình (API) được đặc tả cố định từ đầu. Một máy chủ giả (chỉ cần Python, dùng dữ liệu thật
  nhưng gợi ý bằng luật đơn giản) cho phép phát triển giao diện song song với mô hình.

### 7.2 Chức năng

| Chức năng | Cách dùng | API |
| --- | --- | --- |
| Chọn người dùng mẫu | Chọn 1 trong 8 người dùng (từ nghe ít đến nghe nhiều), xem số lượt nghe, nghệ sĩ hay nghe, lịch sử gần đây | `GET /users`, `GET /users/{id}/history` |
| Gợi ý đầu phiên | Mở trang người dùng: 10 bài mới kèm lý do | `POST /recommend` với `session: []` |
| Gợi ý theo phiên | Bấm "Nghe" một bài gợi ý hoặc tìm bài bất kỳ; danh sách đổi ngay sau mỗi bài (tối đa 9 bài); "Bắt đầu phiên mới" để xoá phiên | `POST /recommend` với `session` = các bài đã nghe; `GET /songs?q=` |
| Người dùng mới | Chọn nghệ sĩ (tìm hoặc chọn từ lưới nghệ sĩ phổ biến) và bài yêu thích, nhận gợi ý, rồi nghe tiếp như trên | `GET /artists?q=`, `POST /recommend` với `seeds` |
| Chính xác / Cân bằng / Khám phá | Công tắc ba nấc: 10 bài của mô hình chính, 7 + 3 hoặc 2 + 8 (chỗ cuối cho nghệ sĩ chưa biết, chọn theo nghệ sĩ tương tự) | `mode = accurate / balanced / explore` |
| Thử nghiệm online | Đường dẫn có tham số `?test=1`: người thử mở đường dẫn chung, bấm "Bắt đầu" thì máy chủ cấp mã ẩn danh (tester_01, …) chỉ để phân biệt người thử; mỗi danh sách 10 bài gồm 5 bài mô hình chính + 2 bài nghệ sĩ mới + 3 bài kho mới, xáo thứ tự, ẩn nguồn bài và lý do; người thử chấm ♥/⊘ đủ 10 bài rồi bấm + để sang vòng mới (5–10 vòng) | `POST /register`, `mode = pilot`, `POST /feedback`, `POST /listen` |
| Danh sách "Bài mới phát hành" | 5 bài phát hành gần đây từ kho mới, hiển thị dưới 10 gợi ý chính, cập nhật sau mỗi bài; trộn ẩn giữa xếp hạng theo sở thích và theo độ phổ biến. Chỉ có khi dùng bình thường (trong thử nghiệm với người dùng, mỗi danh sách đã có 3 bài kho mới) | trường `shelf` của `POST /recommend` |
| Nghe thử | Nút ▶ trên mọi bài: đoạn 30 giây của Deezer, nếu không có thì mở đường dẫn YouTube | `GET /preview/{song_id}` |
| Tìm cả hai kho | Ô tìm bài/nghệ sĩ tìm trong kho 2005–2009 và kho mới, không cần gõ dấu | `GET /songs?q=`, `GET /artists?q=` |

Phản hồi ♥/⊘, sự kiện nghe và mọi danh sách đã hiển thị được ghi vào nhật ký phản hồi, nhật ký nghe và nhật
ký hiển thị, rồi được phân tích như mô tả ở mục 5.13. Ứng dụng không tải hay lưu tệp nhạc: nhạc được phát
trực tiếp từ máy chủ Deezer.

### 7.3 Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm benchmark
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
```

Lệnh chạy giao diện web được mô tả trong `frontend/README`.

### 7.4 Minh họa

Ví dụ thực tế từ API: người dùng nghe *Karma Police* (Radiohead) trong phiên, gợi ý đứng đầu là *Fitter
Happier*, kèm lý do "Thường được nghe ngay sau “Karma Police” (173 lần)". Đây đúng là bài kế tiếp trong album
*OK Computer*, cho thấy hệ thống học được thói quen nghe theo album (mục 2.4).

### 7.5 Kho bài mới, danh sách bài mới phát hành và nghe thử

**Kho bài mới** (thu thập từ Deezer ngày 07/12/2026): 127.694 bài của 10.716 nghệ sĩ, 98,8% nghe thử được.

| Vùng | Bài | Nghệ sĩ | Phổ biến (head) | Vừa (mid) | Ít người biết (tail) |
| --- | --- | --- | --- | --- | --- |
| Bài mới của nghệ sĩ kho cũ | 30.328 | 1.821 | — | — | — |
| Âu Mỹ | 67.617 | 6.615 | 8.602 | 26.378 | 32.637 |
| K-pop | 10.757 | 1.244 | 900 | 2.201 | 7.656 |
| V-pop | 2.177 | 247 | 235 | 403 | 1.539 |
| Quốc tế (không tiếng Anh) | 16.815 | 789 | 16.807 | 0 | 8 |

- **Nghệ sĩ gần đây:** có phát hành từ 2022 và ra mắt từ 2010; nghệ sĩ rất nổi tiếng ra mắt sớm hơn vẫn được giữ nhưng chỉ lấy bài từ 2015. Bỏ bản remaster, live, deluxe, tuyển tập.
- **Ba tầng độ nổi tiếng** theo số fan Deezer, ngưỡng riêng cho từng vùng (Âu Mỹ: ≥300k / 20k–300k / 1k–20k; K-pop: ≥200k / 10k–200k / dưới 10k; V-pop: ≥5k / 1k–5k / trên 20 fan, vì nghệ sĩ Việt có ít fan trên Deezer), tỉ lệ bài 40/35/25%, để khối gợi ý có cả nghệ sĩ ít người biết.
- **Nhạc không tiếng Anh** (Pháp, Latin, Brazil...) gộp thành vùng "quốc tế", tối đa khoảng 10% kho và chỉ tầng phổ biến. Ngôn ngữ được nhận diện bằng luật trên tên bài/album và thể loại Deezer; phiên bản luật đầu tiên gán sai vùng cho khoảng một nửa số bài "K-pop" và "Âu Mỹ", sau khi sửa luật, 39 nghìn bài đã bị loại bỏ.
- **Lệch của kho mới:** Deezer phổ biến ở Pháp nên độ nổi tiếng lệch về nhạc Pháp; V-pop ít bài (nghệ sĩ Việt ít dùng Deezer). Kho mới chỉ dùng cho thử nghiệm online, không vào số liệu offline.



## 8. Dữ liệu, gói phần mềm và phương pháp sử dụng lại

### 8.1 Dữ liệu

| Dữ liệu | Nguồn | Dùng để |
| --- | --- | --- |
| MMMR-Data-LLM (nhật ký LastFM-1K đã được làm giàu, tệp `user_sessions_with_completion.csv`) | Kandagatla et al., arXiv:2606.00125; Zenodo (MD5 khớp) | Toàn bộ huấn luyện và đánh giá |
| LastFM-1K gốc | Celma (2010), *Music Recommendation and Discovery*, Springer | Nguồn nhật ký gốc của bộ trên |
| Bảng kết quả của bài báo | arXiv:2606.00125, Bảng 5 | Đối chiếu ở kịch bản C |
| Deezer API công khai (`api.deezer.com`, không cần khóa) | Deezer; dùng phi thương mại, ghi nguồn trên giao diện | Nghệ sĩ tương tự và thể loại (v2, mục 4.5); kho bài mới 127 nghìn bài; đường dẫn nghe thử 30 giây. Chỉ lưu metadata và mã bài, không lưu tệp nhạc |

### 8.2 Gói phần mềm

| Gói | Phiên bản | Dùng để |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR (huấn luyện, fold-in) |
| numpy, scipy | 2.2.6, 1.15.3 | Ma trận thưa, chấm điểm, ItemKNN, Markov |
| pandas | 2.3.3 | Đọc và xử lý nhật ký nghe |
| matplotlib | 3.10.9 | Biểu đồ |
| markdown-it-py | 4.3.0 | Xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử tự động |
| Thư viện chuẩn Python (`http.server`) | 3.10 | API cho ứng dụng |

Danh sách đầy đủ phiên bản nằm trong `requirements-benchmark.txt`. Toàn bộ mã nguồn trong `scripts/` do nhóm
tự viết, không sao chép mã của dự án khác.

### 8.3 Phương pháp của người khác

| Phương pháp | Tài liệu | Dùng ở |
| --- | --- | --- |
| Implicit ALS, độ tin cậy 1 + α·r | Hu, Koren & Volinsky (2008), *Collaborative Filtering for Implicit Feedback Datasets* | Thành phần nền |
| BPR | Rendle et al. (2009) | Đối chứng |
| ItemKNN theo phiên | Hidasi et al. (2016); Ludewig & Jannach (2018), *Evaluation of session-based recommendation algorithms* | Thành phần phiên |
| Markov chuyển tiếp | Bài giảng L6 (xác suất có điều kiện); Rendle et al. (2010) | Thành phần phiên |
| Team-draft interleaving | Radlinski, Kurup & Joachims (2008) | Thử nghiệm online |
| Δ interleaving, phân tích theo người dùng | Chapelle et al. (2012) | Phân tích online |
| Tri thức nội dung (nghệ sĩ tương tự, thể loại) bổ sung cho CF | Bài giảng L4, L7 (lai ghép có trọng số) | v2, mục 4.5 |
| Recall hiệu chỉnh IPS | Yang et al. (2018), *Unbiased offline recommender evaluation for missing-not-at-random implicit feedback* | Mục 6.6 |
| Độ bất ngờ so với bộ gợi ý nguyên thủy | Ge, Delgado-Battenfeld & Jannach (2010) | Mục 6.5 |
| So sánh baseline đơn giản với mạng nơ-ron | Ferrari Dacrema et al. (2019) | Thảo luận mục 6.9 |


## 9. Khó khăn và cách giải quyết

| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Không có dữ liệu để làm lọc cộng tác | Dữ liệu bảng xếp hạng tự thu thập không có lịch sử nghe theo từng người dùng | Chuyển sang bộ MMMR-Data-LLM (nhật ký LastFM-1K), kiểm tra MD5 với bản trên Zenodo |
| ALS gốc đạt điểm rất thấp (NDCG@10 validation 0,0065) | Bài toán khó: chỉ bài mới, chia theo thời gian, 383 nghìn bài, 18% đáp án chưa ai nghe | Chạy lại với cách chia ngẫu nhiên thông thường (Recall@10 0,21, đúng mức thường gặp), xác nhận cài đặt đúng; mở rộng lưới ALS lên 35 cấu hình (tốt nhất 0,0068, cho thấy ALS đã chạm trần); chuyển hướng sang khai thác dữ liệu phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Lịch sử, độ phổ biến, đồng xuất hiện, giờ địa phương đều có thể vô tình dùng dữ liệu sau thời điểm gợi ý | Cố định protocol trước khi chạy mô hình; 68 kiểm thử tự động; tập kiểm tra chỉ được chấm một lần và chương trình từ chối chấm lại |
| Bài báo gốc không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Chạy cả hai phương án (lượt cuối / mọi vị trí × Top-50K / toàn kho), báo cáo đủ 4 cách |
| Kết quả C ở lần chạy thử đầu bị thổi phồng | Đáp án ngoài Top-50K bị bỏ nhầm thay vì tính là trượt | Sửa lỗi trước khi chấm trên tập kiểm tra |
| Lỗi giá trị mặc định của ngữ cảnh trong cách tính nhanh của C | Mặc định N = 1 thay vì N = 0 | Phát hiện nhờ đối chiếu với kết quả ablation tuần tự (Phụ lục A.3); sửa trước khi chấm trên tập kiểm tra |
| Chấm 379.170 truy vấn C quá lâu | Mỗi truy vấn cần điểm cho toàn kho | Tính hạng chính xác từ ma trận thưa kết hợp tìm kiếm nhị phân trên độ phổ biến; kiểm thử tự động xác nhận kết quả khớp tuyệt đối với cách tính đầy đủ |
| Số đo giờ nghe (D5) bị thổi phồng | Chia lượt nghe ngẫu nhiên theo lượt, so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự thêm thành phần | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Thêm vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Không có múi giờ của người dùng | Nhật ký chỉ có giờ UTC | Ước lượng giờ địa phương từ giờ ít nghe nhất (giả định 5 giờ sáng) |
| Dữ liệu có thể bị bias mạnh | Nhật ký có popularity bias, nghe theo album, nghe lại | Đo 5 loại bias của L8 trên dữ liệu và trên gợi ý; tách nguồn điểm (mục 6.2, 6.5–6.7, 6.10) |
| Chỉ số bất ngờ không thêm thông tin | MostPop gần như không trúng nên "bất ngờ" trùng Precision | Thay bằng tỷ lệ trúng bài của nghệ sĩ mới |
| Chế độ khám phá ban đầu chỉ ra 2 bài | 500 bài điểm cao nhất đều của nghệ sĩ quen (thành phần nghệ sĩ rất nặng) | Xếp hạng riêng nhóm nghệ sĩ mới, mỗi nghệ sĩ một bài |
| Điểm của ứng dụng lệch so với bộ chấm tới 10⁻³ | Nhân ma trận float32 theo lô và theo từng truy vấn cho kết quả khác nhau | So sánh theo từng truy vấn: lệch ≤ 3,8·10⁻⁶, top-10 trùng 40/40 |
| API trả lời chậm 2 giây trên Windows | `localhost` thử IPv6 trước, máy chủ chỉ nghe IPv4 | Máy chủ nghe cả IPv4 và IPv6: 0,03–0,08 giây |
| Người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt rất nặng nghệ sĩ chưa nghe | v2: nghệ sĩ tương tự và thể loại từ Deezer, tham số riêng cho người mới (mục 4.5, 6.11) |
| Kết quả v1 trên tập kiểm tra đã được biết trước khi xây dựng v2 | Chọn v2 theo tập kiểm tra sẽ làm sai lệch đánh giá | Chỉ chọn trên validation, mô phỏng người dùng mới trên chính truy vấn A/B, chấm trên tập kiểm tra một lần; báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc giai đoạn 2005–2009 | Dữ liệu là nhật ký Last.fm 2005–2009 | Thu thập kho bài mới từ Deezer: 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng, danh sách bài mới phát hành khi dùng bình thường (mục 4.6, 5.13, 7.5) |
| Kho mới gán sai vùng (khoảng một nửa "K-pop" và "Âu Mỹ") | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ trên tên bài/album + thể loại Deezer; gán lại toàn kho, bỏ 39 nghìn bài |
| Thứ hạng Deezer lệch về nhạc Pháp | Deezer phổ biến nhất ở Pháp | Danh sách đối chứng lấy theo số fan nghệ sĩ, lần lượt từng vùng |
| Thiếu bộ nhớ khi chạy song song nhiều lưới | Giới hạn bộ nhớ ảo của Windows | Chạy lần lượt từng tình huống, tạm dừng thu dữ liệu khi chạy phần nặng |
| Phát triển giao diện và mô hình song song | Mô hình cần dữ liệu vài trăm MB, chỉ chạy được trên một máy | Đặc tả API cố định và máy chủ giả dùng dữ liệu thật |


## 10. Kết luận và hướng phát triển

### 10.1 Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Khi giữ Implicit ALS làm nền và bổ sung
   dữ liệu nghệ sĩ, phiên, độ mới và giờ nghe, NDCG@10 trên tập kiểm tra tăng khoảng 6 lần ở đầu phiên (A) và
   khoảng 120 lần ở giữa phiên (B) so với ALS gốc. Theo protocol của bài báo gốc (C), mô hình đếm đơn giản vượt
   mô hình LLM đa phương thức về NDCG@10 (cả Top-50K lẫn toàn kho); về Recall@10, mô hình chỉ vượt khi xếp hạng
   trên toàn kho.
2. **Phiên là tín hiệu mạnh nhất và có tác dụng ngay từ bài đầu tiên.** Cập nhật gợi ý sau từng bài làm NDCG
   tăng khoảng 8 lần ngay sau bài đầu tiên và xoá khoảng cách giữa người dùng nghe ít với người dùng nghe nhiều.
3. **Kết luận không đổi khi đánh giá rộng hơn theo bài giảng L8.** Mô hình của nhóm đứng đầu ở mọi metric độ
   chính xác và vẫn đứng đầu sau khi hiệu chỉnh popularity bias (IPS). Ở C, khi chỉ tính các bài mới với người
   dùng, mô hình vẫn vượt bài báo.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album (một ưu điểm thực sự), nhưng việc tối
   ưu offline đẩy mô hình vào bong bóng nghệ sĩ quen. Nhóm đo hiện tượng này, đưa ra chế độ khám phá với mức
   đánh đổi đo được, và thiết kế đánh giá online cho phần mà đánh giá offline không đo được.
5. **Tri thức nội dung giúp đúng ở nơi thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại (v2) không giúp người dùng
   có lịch sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Thử nghiệm với người dùng thật xác nhận giới hạn về độ cũ của dữ liệu, nhưng chưa đủ để phân định giữa mô
   hình chính và nghệ sĩ mới.** Trong thử nghiệm online (43 người, mục 5.13), ở 18 người có sở thích nằm trong
   kho cũ, bài của mô hình chính được ♥ 61%, bài nghệ sĩ mới 54%, nhưng chênh lệch chưa đủ bằng chứng (H1, quy
   tắc đánh giá chốt trước khi thu dữ liệu). Bài hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở
   người không có nghệ sĩ nào trong kho, và chỉ khoảng 9 điểm (không có ý nghĩa thống kê) ở người có. Lượt ♥
   trong một lần thử thiên về bài quen (người thử nghe vài giây rồi chấm), nên giá trị của khám phá cần được đo
   trong thời gian dài hơn.

### 10.2 Giới hạn

- Mỗi người dùng chỉ có một truy vấn ở A/B (khoảng 650 truy vấn), nên khoảng tin cậy rộng; gợi ý đầu phiên vẫn
  khó (HitRate khoảng 4%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (số người dùng, Top-50K tính từ dữ liệu học).
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có nhật ký hiển thị.
- Đánh giá offline không đo được giá trị của khám phá; thử nghiệm online quy mô nhỏ chỉ cho tín hiệu sơ bộ
  (43 người, trong đó 18 người dùng cho H1; không có nhóm đối chứng dùng riêng từng chế độ; tín hiệu chỉ thu
  trong một lần thử).
- Chỗ dành cho nghệ sĩ mới được chọn theo nghệ sĩ tương tự và thể loại (Deezer); offline các bài này gần như
  không trúng đáp án (mục 6.11), nên giá trị thật của chúng chỉ đo được online.
- v2 được thực hiện sau khi v1 đã được chấm trên tập kiểm tra; tham số v2 chỉ được chọn trên validation và chỉ
  chấm trên tập kiểm tra một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009 (rò rỉ nhỏ;
  không chứa lượt nghe của 1.000 người dùng Last.fm).
- Người dùng mới chỉ là mô phỏng (seed lấy từ lịch sử bị giấu); người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp và ít V-pop; chỉ đánh giá được online.

### 10.3 Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** v2 đã thêm nghệ sĩ tương tự của Deezer; bước tiếp theo là hiệu chỉnh
   danh sách để tỷ lệ nghệ sĩ mới gần với thói quen của người dùng (calibrated recommendation), và học dần vector
   của bài mới từ lượt nghe online (fold-in phía bài).
2. **Mô hình chuỗi** (SASRec, GRU4Rec; bài giảng L6, L10) làm **thêm một thành phần điểm** cho giữa phiên:
   trọng số chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** (audio, lời bài hát) cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật thì dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Khắc phục các vấn đề người thử nêu trong phiếu khảo sát cuối thử nghiệm:**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc chống lặp hiện so theo mã bài, nên cùng một bài
     mang mã khác (bản phát hành khác, hoặc có ở cả kho cũ lẫn kho mới) có thể lọt lại. Hướng khắc phục: so thêm
     theo nghệ sĩ và tên bài đã chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiển thị.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ hiện chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ, nên nghệ sĩ vẫn quay lại qua các bài khác của họ. Hướng khắc phục: dùng ⊘ làm
     phản hồi âm ở mức nghệ sĩ (giảm điểm nghệ sĩ sau một hoặc hai lần ⊘), và giới hạn số lần một nghệ sĩ xuất hiện
     qua các vòng để danh sách đa dạng hơn.


## Phụ lục A — Quy trình chọn tham số

### A.1 Tóm tắt quy trình

```
Vòng 1  grid search đầy đủ ALS gốc ──► factors 64, reg 0,01, α 10
Vòng 2  grid search tuần tự, thêm từng nguồn dữ liệu ──► bộ tham số ban đầu + bảng ablation
Vòng 3  grid search đầy đủ các trọng số chính quanh vòng 2 ──► bộ tham số cuối
Cố định bộ tham số ──► chấm tập kiểm tra một lần duy nhất
```

| Quy tắc | |
| --- | --- |
| Dữ liệu dùng để chọn | **Chỉ validation** (A/B: học trên train, chấm phiên 08/06–30/11/2008; C: 78 người dùng validation) |
| Tiêu chí | NDCG@10 (C: NDCG@10 trên Top-50K, đoán lượt cuối) |
| Mỗi kịch bản | Một bộ tham số riêng (mục 5.8) |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |

### A.2 Vòng 1 — Tham số ALS gốc (grid search đầy đủ)

Lưới: factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} = 18 cấu hình ALS, cùng 4 cấu hình BPR và MostPop. Mỗi cấu hình được học một lần trên train và chấm trên validation của cả A và B; cấu hình được chọn theo NDCG@10 riêng cho từng kịch bản.

| # | factors | reg | α | NDCG@10 A | NDCG@10 B | Recall@10 A | Recall@10 B | Thời gian học |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 64 | 0,01 | 10 | 0,0065 | 0,0039 | 0,0087 | 0,0052 | 7 s **✓ chọn** |
| 2 | 64 | 0,01 | 5 | 0,0064 | 0,0031 | 0,0088 | 0,0047 | 7 s |
| 3 | 64 | 0,1 | 10 | 0,0063 | 0,0039 | 0,0087 | 0,0052 | 7 s |
| 4 | 64 | 0,1 | 5 | 0,0063 | 0,0030 | 0,0085 | 0,0043 | 7 s |
| 5 | 128 | 0,01 | 5 | 0,0048 | 0,0036 | 0,0064 | 0,0050 | 9 s |
| 6 | 128 | 0,1 | 5 | 0,0047 | 0,0034 | 0,0064 | 0,0050 | 9 s |
| 7 | 128 | 0,1 | 10 | 0,0029 | 0,0025 | 0,0049 | 0,0048 | 9 s |
| 8 | 128 | 0,1 | 40 | 0,0028 | 0,0020 | 0,0046 | 0,0039 | 9 s |
| 9 | 32 | 0,1 | 10 | 0,0028 | 0,0011 | 0,0054 | 0,0020 | 6 s |
| 10 | 32 | 0,01 | 10 | 0,0028 | 0,0011 | 0,0054 | 0,0020 | 6 s |
| 11 | 128 | 0,01 | 10 | 0,0027 | 0,0023 | 0,0043 | 0,0042 | 9 s |
| 12 | 64 | 0,1 | 40 | 0,0027 | 0,0010 | 0,0046 | 0,0017 | 7 s |
| 13 | 64 | 0,01 | 40 | 0,0027 | 0,0010 | 0,0046 | 0,0017 | 7 s |
| 14 | 128 | 0,01 | 40 | 0,0025 | 0,0020 | 0,0042 | 0,0039 | 9 s |
| 15 | 32 | 0,01 | 5 | 0,0022 | 0,0011 | 0,0035 | 0,0015 | 6 s |
| 16 | 32 | 0,1 | 5 | 0,0022 | 0,0011 | 0,0035 | 0,0015 | 6 s |
| 17 | 32 | 0,01 | 40 | 0,0010 | 0,0006 | 0,0010 | 0,0007 | 6 s |
| 18 | 32 | 0,1 | 40 | 0,0010 | 0,0006 | 0,0010 | 0,0007 | 6 s |

| BPR: factors | lr | NDCG@10 A | NDCG@10 B |
| --- | --- | --- | --- |
| 64 | 0,01 | 0,0024 | 0,0007 |
| 64 | 0,05 | 0,0015 | 0,0007 |
| 128 | 0,01 | 0,0029 | 0,0014 |
| 128 | 0,05 | 0,0026 | 0,0025 |

MostPop: A 0,0006, B 0,0006.

**Kết quả vòng 1:** A chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0065); B chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0039). Cả hai kịch bản chọn cùng một cấu hình, nên dùng chung một ALS gốc. Hai giá trị reg 0,01 và 0,1 cho kết quả gần như trùng nhau (độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều).

![Vòng 1: tham số ALS gốc](results/figures/select_step5.png)

### A.3 Vòng 2 — Thêm từng nguồn dữ liệu (grid search tuần tự)

Mỗi dòng là một giai đoạn: thử mọi giá trị trong lưới của thành phần đó, giữ nguyên các tham số đã chọn ở giai đoạn trước và chọn giá trị có NDCG@10 trên validation cao nhất. Giá trị 0 (tắt) đứng đầu lưới; khi hòa điểm, giá trị đứng trước được giữ, nên thành phần không cải thiện kết quả sẽ tự tắt.

#### Kịch bản A (596 truy vấn validation)

| Giai đoạn | Số giá trị thử | NDCG@10 tốt nhất | Giá trị chọn |
| --- | --- | --- | --- |
| ALS gốc | 1 | 0,0065 | (mặc định) |
| +D4 độ mới (tau) | 4 | 0,0080 | tau = 90 |
| +D2 nghệ sĩ (w, delta) | 10 | 0,0080 | w_artist = 0, delta = 0 |
| +D3a phiên gần nhất (N, lam) | 10 | 0,0086 | N = 1, lam = 0,5 |
| +ưa thích nghệ sĩ | 33 | 0,0212 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0,2 |
| +D2 CF nghệ sĩ (cfart) | 4 | 0,0212 | cfart_w = 0 |
| +D3b ItemKNN-phiên | 6 | 0,0228 | knn_w = 10 |
| +D3c Markov | 5 | 0,0234 | mk_w = 0,3 |
| +D5 khung giờ (gamma) | 4 | 0,0239 | gamma = 0,2 |
| +phổ biến / beta | 8 | 0,0239 | pop_w = 0 |

<details><summary>Chi tiết mọi giá trị đã thử</summary>

**+D4 độ mới (tau)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | tau = 90 ✓ | 0,0080 |
| 2 | tau = ∞ | 0,0065 |
| 3 | tau = 180 | 0,0059 |
| 4 | tau = 365 | 0,0058 |

**+D2 nghệ sĩ (w, delta)** — 10 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | w_artist = 0, delta = 0 ✓ | 0,0080 |
| 2 | w_artist = 0,1, delta = 0 | 0,0076 |
| 3 | w_artist = 0,1, delta = 0,5 | 0,0076 |
| 4 | w_artist = 0,5, delta = 0 | 0,0062 |
| 5 | w_artist = 0,5, delta = 0,5 | 0,0062 |
| 6 | w_artist = 1, delta = 0,5 | 0,0059 |
| 7 | w_artist = 1, delta = 0 | 0,0055 |
| 8 | w_artist = 0,5, delta = 1 | 0,0020 |
| 9 | w_artist = 1, delta = 1 | 0,0011 |
| 10 | w_artist = 0,1, delta = 1 | 0,0004 |

**+D3a phiên gần nhất (N, lam)** — 10 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | N = 1, lam = 0,5 ✓ | 0,0086 |
| 2 | N = 5, lam = 0,5 | 0,0086 |
| 3 | N = 5, lam = 0,3 | 0,0085 |
| 4 | N = 3, lam = 0,5 | 0,0084 |
| 5 | N = 3, lam = 0,3 | 0,0082 |
| 6 | N = 5, lam = 0,1 | 0,0082 |
| 7 | N = 1, lam = 0,3 | 0,0081 |
| 8 | N = 1, lam = 0 | 0,0080 |
| 9 | N = 1, lam = 0,1 | 0,0080 |
| 10 | N = 3, lam = 0,1 | 0,0080 |

**+ưa thích nghệ sĩ** — 33 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0,2 ✓ | 0,0212 |
| 2 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0194 |
| 3 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0170 |
| 4 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0138 |
| 5 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0132 |
| 6 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0132 |
| 7 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0132 |
| 8 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0132 |
| 9 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0131 |
| 10 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0131 |
| 11 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0122 |
| 12 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0118 |
| 13 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0118 |
| 14 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0115 |
| 15 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0115 |
| 16 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0115 |
| 17 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0112 |
| 18 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0112 |
| 19 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0107 |
| 20 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0107 |
| 21 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0105 |
| 22 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0102 |
| 23 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0098 |
| 24 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0094 |
| 25 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0093 |
| 26 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0093 |
| 27 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0091 |
| 28 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0086 |
| 29 | art_w = 0, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0086 |
| 30 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0059 |
| 31 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0059 |
| 32 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0059 |
| 33 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0059 |

**+D2 CF nghệ sĩ (cfart)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | cfart_w = 0 ✓ | 0,0212 |
| 2 | cfart_w = 0,25 | 0,0212 |
| 3 | cfart_w = 0,5 | 0,0212 |
| 4 | cfart_w = 1 | 0,0212 |

**+D3b ItemKNN-phiên** — 6 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | knn_w = 10 ✓ | 0,0228 |
| 2 | knn_w = 3 | 0,0223 |
| 3 | knn_w = 1 | 0,0220 |
| 4 | knn_w = 0 | 0,0212 |
| 5 | knn_w = 0,1 | 0,0212 |
| 6 | knn_w = 0,3 | 0,0207 |

**+D3c Markov** — 5 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | mk_w = 0,3 ✓ | 0,0234 |
| 2 | mk_w = 0,1 | 0,0234 |
| 3 | mk_w = 1 | 0,0231 |
| 4 | mk_w = 0 | 0,0228 |
| 5 | mk_w = 3 | 0,0226 |

**+D5 khung giờ (gamma)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | gamma = 0,2 ✓ | 0,0239 |
| 2 | gamma = 0,1 | 0,0236 |
| 3 | gamma = 0 | 0,0234 |
| 4 | gamma = 0,3 | 0,0233 |

**+phổ biến / beta** — 8 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | pop_w = 0 ✓ | 0,0239 |
| 2 | pop_w = -0,1 | 0,0238 |
| 3 | pop_w = -0,2 | 0,0231 |
| 4 | pop_w = 0,1 | 0,0230 |
| 5 | pop_w = 0,25 | 0,0230 |
| 6 | pop_w = -0,5 | 0,0226 |
| 7 | pop_w = 0,5 | 0,0224 |
| 8 | pop_w = 1 | 0,0214 |

</details>

#### Kịch bản B (595 truy vấn validation)

| Giai đoạn | Số giá trị thử | NDCG@10 tốt nhất | Giá trị chọn |
| --- | --- | --- | --- |
| ALS gốc | 1 | 0,0039 | (mặc định) |
| +D4 độ mới (tau) | 4 | 0,0049 | tau = 90 |
| +D2 nghệ sĩ (w, delta) | 10 | 0,0049 | w_artist = 0, delta = 0 |
| +D3a phiên gần nhất (N, lam) | 17 | 0,0079 | N = 3, lam = 0,7 |
| +ưa thích nghệ sĩ | 97 | 0,1335 | art_w = 2, art_recent = 1, art_prefix = 5, als_w = 0,2 |
| +D2 CF nghệ sĩ (cfart) | 4 | 0,1335 | cfart_w = 0 |
| +D3b ItemKNN-phiên | 6 | 0,1939 | knn_w = 1 |
| +D3c Markov | 5 | 0,2045 | mk_w = 1 |
| +D5 khung giờ (gamma) | 4 | 0,2053 | gamma = 0,1 |
| +phổ biến / beta | 8 | 0,2053 | pop_w = 0 |

<details><summary>Chi tiết mọi giá trị đã thử</summary>

**+D4 độ mới (tau)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | tau = 90 ✓ | 0,0049 |
| 2 | tau = ∞ | 0,0039 |
| 3 | tau = 180 | 0,0026 |
| 4 | tau = 365 | 0,0026 |

**+D2 nghệ sĩ (w, delta)** — 10 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | w_artist = 0, delta = 0 ✓ | 0,0049 |
| 2 | w_artist = 0,1, delta = 0 | 0,0048 |
| 3 | w_artist = 0,1, delta = 0,5 | 0,0048 |
| 4 | w_artist = 0,5, delta = 0 | 0,0042 |
| 5 | w_artist = 0,5, delta = 0,5 | 0,0042 |
| 6 | w_artist = 1, delta = 0,5 | 0,0029 |
| 7 | w_artist = 1, delta = 0 | 0,0026 |
| 8 | w_artist = 0,5, delta = 1 | 0,0023 |
| 9 | w_artist = 1, delta = 1 | 0,0013 |
| 10 | w_artist = 0,1, delta = 1 | 0,0000 |

**+D3a phiên gần nhất (N, lam)** — 17 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | N = 3, lam = 0,7 ✓ | 0,0079 |
| 2 | N = 5, lam = 0,7 | 0,0078 |
| 3 | N = 1, lam = 0,7 | 0,0077 |
| 4 | N = 0, lam = 0,7 | 0,0072 |
| 5 | N = 1, lam = 0,5 | 0,0062 |
| 6 | N = 5, lam = 0,5 | 0,0059 |
| 7 | N = 3, lam = 0,5 | 0,0059 |
| 8 | N = 5, lam = 0,3 | 0,0059 |
| 9 | N = 3, lam = 0,3 | 0,0056 |
| 10 | N = 0, lam = 0,5 | 0,0056 |
| 11 | N = 1, lam = 0,3 | 0,0055 |
| 12 | N = 0, lam = 0,3 | 0,0053 |
| 13 | N = 5, lam = 0,1 | 0,0051 |
| 14 | N = 0, lam = 0,1 | 0,0051 |
| 15 | N = 1, lam = 0,1 | 0,0050 |
| 16 | N = 3, lam = 0,1 | 0,0050 |
| 17 | N = 1, lam = 0 | 0,0049 |

**+ưa thích nghệ sĩ** — 97 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | art_w = 2, art_recent = 1, art_prefix = 5, als_w = 0,2 ✓ | 0,1335 |
| 2 | art_w = 2, art_recent = 0, art_prefix = 5, als_w = 0,2 | 0,1334 |
| 3 | art_w = 2, art_recent = 0, art_prefix = 1, als_w = 0,2 | 0,1333 |
| 4 | art_w = 1, art_recent = 0, art_prefix = 5, als_w = 0,2 | 0,1312 |
| 5 | art_w = 2, art_recent = 0, art_prefix = 5, als_w = 0,5 | 0,1287 |
| 6 | art_w = 1, art_recent = 0, art_prefix = 1, als_w = 0,2 | 0,1218 |
| 7 | art_w = 1, art_recent = 1, art_prefix = 5, als_w = 0,2 | 0,1189 |
| 8 | art_w = 2, art_recent = 1, art_prefix = 5, als_w = 0,5 | 0,1138 |
| 9 | art_w = 2, art_recent = 1, art_prefix = 1, als_w = 0,2 | 0,1135 |
| 10 | art_w = 2, art_recent = 0, art_prefix = 1, als_w = 0,5 | 0,1114 |
| 11 | art_w = 0,5, art_recent = 0, art_prefix = 5, als_w = 0,2 | 0,1071 |
| 12 | art_w = 1, art_recent = 0, art_prefix = 5, als_w = 0,5 | 0,0911 |
| 13 | art_w = 2, art_recent = 0, art_prefix = 5, als_w = 1 | 0,0911 |
| 14 | art_w = 1, art_recent = 1, art_prefix = 1, als_w = 0,2 | 0,0904 |
| 15 | art_w = 0,5, art_recent = 1, art_prefix = 5, als_w = 0,2 | 0,0895 |
| 16 | art_w = 0,25, art_recent = 1, art_prefix = 5, als_w = 0 | 0,0866 |
| 17 | art_w = 0,5, art_recent = 1, art_prefix = 5, als_w = 0 | 0,0866 |
| 18 | art_w = 1, art_recent = 1, art_prefix = 5, als_w = 0 | 0,0866 |
| 19 | art_w = 2, art_recent = 1, art_prefix = 5, als_w = 0 | 0,0866 |
| 20 | art_w = 0,25, art_recent = 1, art_prefix = 1, als_w = 0 | 0,0841 |
| 21 | art_w = 0,5, art_recent = 1, art_prefix = 1, als_w = 0 | 0,0841 |
| 22 | art_w = 1, art_recent = 1, art_prefix = 1, als_w = 0 | 0,0841 |
| 23 | art_w = 2, art_recent = 1, art_prefix = 1, als_w = 0 | 0,0841 |
| 24 | art_w = 0,5, art_recent = 0, art_prefix = 1, als_w = 0,2 | 0,0820 |
| 25 | art_w = 0,25, art_recent = 0, art_prefix = 1, als_w = 0 | 0,0817 |
| 26 | art_w = 0,25, art_recent = 0, art_prefix = 5, als_w = 0 | 0,0817 |
| 27 | art_w = 0,5, art_recent = 0, art_prefix = 1, als_w = 0 | 0,0817 |
| 28 | art_w = 0,5, art_recent = 0, art_prefix = 5, als_w = 0 | 0,0817 |
| 29 | art_w = 1, art_recent = 0, art_prefix = 1, als_w = 0 | 0,0817 |
| 30 | art_w = 1, art_recent = 0, art_prefix = 5, als_w = 0 | 0,0817 |
| 31 | art_w = 2, art_recent = 0, art_prefix = 1, als_w = 0 | 0,0817 |
| 32 | art_w = 2, art_recent = 0, art_prefix = 5, als_w = 0 | 0,0817 |
| 33 | art_w = 2, art_recent = 1, art_prefix = 1, als_w = 0,5 | 0,0786 |
| 34 | art_w = 1, art_recent = 1, art_prefix = 5, als_w = 0,5 | 0,0745 |
| 35 | art_w = 2, art_recent = 1, art_prefix = 5, als_w = 1 | 0,0745 |
| 36 | art_w = 1, art_recent = 0, art_prefix = 1, als_w = 0,5 | 0,0637 |
| 37 | art_w = 2, art_recent = 0, art_prefix = 1, als_w = 1 | 0,0637 |
| 38 | art_w = 0,5, art_recent = 1, art_prefix = 1, als_w = 0,2 | 0,0577 |
| 39 | art_w = 0,25, art_recent = 0, art_prefix = 5, als_w = 0,2 | 0,0519 |
| 40 | art_w = 1, art_recent = 1, art_prefix = 1, als_w = 0,5 | 0,0474 |
| 41 | art_w = 2, art_recent = 1, art_prefix = 1, als_w = 1 | 0,0474 |
| 42 | art_w = 0,25, art_recent = 1, art_prefix = 5, als_w = 0,2 | 0,0444 |
| 43 | art_w = 0,5, art_recent = 0, art_prefix = 5, als_w = 0,5 | 0,0391 |
| 44 | art_w = 1, art_recent = 0, art_prefix = 5, als_w = 1 | 0,0391 |
| 45 | art_w = 0,5, art_recent = 1, art_prefix = 5, als_w = 0,5 | 0,0346 |
| 46 | art_w = 1, art_recent = 1, art_prefix = 5, als_w = 1 | 0,0346 |
| 47 | art_w = 0,25, art_recent = 0, art_prefix = 1, als_w = 0,2 | 0,0341 |
| 48 | art_w = 0,25, art_recent = 1, art_prefix = 1, als_w = 0,2 | 0,0298 |
| 49 | art_w = 0,5, art_recent = 0, art_prefix = 1, als_w = 0,5 | 0,0273 |
| 50 | art_w = 1, art_recent = 0, art_prefix = 1, als_w = 1 | 0,0273 |
| 51 | art_w = 0,5, art_recent = 1, art_prefix = 1, als_w = 0,5 | 0,0256 |
| 52 | art_w = 1, art_recent = 1, art_prefix = 1, als_w = 1 | 0,0256 |
| 53 | art_w = 0,25, art_recent = 0, art_prefix = 5, als_w = 0,5 | 0,0193 |
| 54 | art_w = 0,5, art_recent = 0, art_prefix = 5, als_w = 1 | 0,0193 |
| 55 | art_w = 0,25, art_recent = 1, art_prefix = 5, als_w = 0,5 | 0,0190 |
| 56 | art_w = 0,5, art_recent = 1, art_prefix = 5, als_w = 1 | 0,0190 |
| 57 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0184 |
| 58 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0166 |
| 59 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0160 |
| 60 | art_w = 0,25, art_recent = 0, art_prefix = 1, als_w = 0,5 | 0,0157 |
| 61 | art_w = 0,5, art_recent = 0, art_prefix = 1, als_w = 1 | 0,0157 |
| 62 | art_w = 0,25, art_recent = 1, art_prefix = 1, als_w = 0,5 | 0,0156 |
| 63 | art_w = 0,5, art_recent = 1, art_prefix = 1, als_w = 1 | 0,0156 |
| 64 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0140 |
| 65 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0135 |
| 66 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0135 |
| 67 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0,2 | 0,0123 |
| 68 | art_w = 0,25, art_recent = 0, art_prefix = 5, als_w = 1 | 0,0115 |
| 69 | art_w = 0,25, art_recent = 1, art_prefix = 5, als_w = 1 | 0,0115 |
| 70 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0114 |
| 71 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0114 |
| 72 | art_w = 0,25, art_recent = 0, art_prefix = 1, als_w = 1 | 0,0112 |
| 73 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0111 |
| 74 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0111 |
| 75 | art_w = 1, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0111 |
| 76 | art_w = 2, art_recent = 1, art_prefix = 0, als_w = 0 | 0,0111 |
| 77 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0110 |
| 78 | art_w = 0,25, art_recent = 1, art_prefix = 1, als_w = 1 | 0,0107 |
| 79 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0106 |
| 80 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0106 |
| 81 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0105 |
| 82 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0105 |
| 83 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 0,5 | 0,0104 |
| 84 | art_w = 0,5, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0104 |
| 85 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0104 |
| 86 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0101 |
| 87 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0,5 | 0,0096 |
| 88 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0096 |
| 89 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0094 |
| 90 | art_w = 0,25, art_recent = 1, art_prefix = 0, als_w = 1 | 0,0091 |
| 91 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0087 |
| 92 | art_w = 0, art_recent = 0, art_prefix = 0, als_w = 1 | 0,0079 |
| 93 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0,2 | 0,0079 |
| 94 | art_w = 0,25, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0058 |
| 95 | art_w = 0,5, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0058 |
| 96 | art_w = 1, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0058 |
| 97 | art_w = 2, art_recent = 0, art_prefix = 0, als_w = 0 | 0,0058 |

**+D2 CF nghệ sĩ (cfart)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | cfart_w = 0 ✓ | 0,1335 |
| 2 | cfart_w = 0,25 | 0,1335 |
| 3 | cfart_w = 0,5 | 0,1335 |
| 4 | cfart_w = 1 | 0,1335 |

**+D3b ItemKNN-phiên** — 6 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | knn_w = 1 ✓ | 0,1939 |
| 2 | knn_w = 3 | 0,1774 |
| 3 | knn_w = 0,3 | 0,1705 |
| 4 | knn_w = 0,1 | 0,1508 |
| 5 | knn_w = 10 | 0,1377 |
| 6 | knn_w = 0 | 0,1335 |

**+D3c Markov** — 5 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | mk_w = 1 ✓ | 0,2045 |
| 2 | mk_w = 3 | 0,2037 |
| 3 | mk_w = 0,3 | 0,2010 |
| 4 | mk_w = 0,1 | 0,1984 |
| 5 | mk_w = 0 | 0,1939 |

**+D5 khung giờ (gamma)** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | gamma = 0,1 ✓ | 0,2053 |
| 2 | gamma = 0 | 0,2045 |
| 3 | gamma = 0,2 | 0,2042 |
| 4 | gamma = 0,3 | 0,2039 |

**+phổ biến / beta** — 8 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | pop_w = 0 ✓ | 0,2053 |
| 2 | pop_w = -0,1 | 0,2043 |
| 3 | pop_w = -0,2 | 0,2043 |
| 4 | pop_w = 0,1 | 0,2016 |
| 5 | pop_w = 0,25 | 0,1980 |
| 6 | pop_w = -0,5 | 0,1903 |
| 7 | pop_w = 0,5 | 0,1894 |
| 8 | pop_w = 1 | 0,1690 |

</details>

#### Kịch bản C (3662 truy vấn validation)

| Giai đoạn | Số giá trị thử | NDCG@10 tốt nhất | Giá trị chọn |
| --- | --- | --- | --- |
| ALS gốc | 1 | 0,0010 | N = 0 |
| +D3b ItemKNN-phiên | 6 | 0,1214 | knn_w = 30 |
| +D3c Markov | 5 | 0,1767 | mk_w = 10 |
| +nghe lại | 4 | 0,1768 | rep_w = 0,1 |
| +ưa thích nghệ sĩ | 13 | 0,1768 | art_w = 0, art_prefix = 0 |
| trọng số ALS | 5 | 0,1773 | als_w = 0,5 |
| +phổ biến | 5 | 0,1773 | pop_w = 0,25 |
| N phiên trước (ngữ cảnh) | 3 | 0,1773 | N = 0 |

<details><summary>Chi tiết mọi giá trị đã thử</summary>

**+D3b ItemKNN-phiên** — 6 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | knn_w = 30 ✓ | 0,1214 |
| 2 | knn_w = 10 | 0,1157 |
| 3 | knn_w = 3 | 0,0858 |
| 4 | knn_w = 1 | 0,0274 |
| 5 | knn_w = 0,3 | 0,0023 |
| 6 | knn_w = 0 | 0,0010 |

**+D3c Markov** — 5 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | mk_w = 10 ✓ | 0,1767 |
| 2 | mk_w = 3 | 0,1454 |
| 3 | mk_w = 1 | 0,1314 |
| 4 | mk_w = 0,3 | 0,1242 |
| 5 | mk_w = 0 | 0,1214 |

**+nghe lại** — 4 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | rep_w = 0,1 ✓ | 0,1768 |
| 2 | rep_w = 0 | 0,1767 |
| 3 | rep_w = 1 | 0,1766 |
| 4 | rep_w = 0,3 | 0,1766 |

**+ưa thích nghệ sĩ** — 13 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | art_w = 0, art_prefix = 0 ✓ | 0,1768 |
| 2 | art_w = 0,1, art_prefix = 0 | 0,1768 |
| 3 | art_w = 0,1, art_prefix = 1 | 0,1768 |
| 4 | art_w = 0,1, art_prefix = 5 | 0,1768 |
| 5 | art_w = 0,25, art_prefix = 0 | 0,1767 |
| 6 | art_w = 0,25, art_prefix = 1 | 0,1767 |
| 7 | art_w = 0,5, art_prefix = 0 | 0,1766 |
| 8 | art_w = 0,25, art_prefix = 5 | 0,1766 |
| 9 | art_w = 0,5, art_prefix = 1 | 0,1766 |
| 10 | art_w = 1, art_prefix = 1 | 0,1765 |
| 11 | art_w = 0,5, art_prefix = 5 | 0,1764 |
| 12 | art_w = 1, art_prefix = 5 | 0,1763 |
| 13 | art_w = 1, art_prefix = 0 | 0,1762 |

**trọng số ALS** — 5 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | als_w = 0,5 ✓ | 0,1773 |
| 2 | als_w = 0,2 | 0,1770 |
| 3 | als_w = 0 | 0,1770 |
| 4 | als_w = 1 | 0,1768 |
| 5 | als_w = 0,1 | 0,1768 |

**+phổ biến** — 5 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | pop_w = 0,25 ✓ | 0,1773 |
| 2 | pop_w = 0,1 | 0,1773 |
| 3 | pop_w = 0 | 0,1773 |
| 4 | pop_w = 0,5 | 0,1772 |
| 5 | pop_w = -0,1 | 0,1771 |

**N phiên trước (ngữ cảnh)** — 3 giá trị

| Hạng | Giá trị | NDCG@10 |
| --- | --- | --- |
| 1 | N = 0 ✓ | 0,1773 |
| 2 | N = 1 | 0,1426 |
| 3 | N = 3 | 0,1140 |

</details>

Biểu đồ NDCG@10 sau từng giai đoạn được trình bày ở mục 6.3.

### A.4 Vòng 3 — Tinh chỉnh đồng thời (grid search đầy đủ)

Ablation tuần tự phụ thuộc thứ tự thêm thành phần (ví dụ ở C, ItemKNN được chốt trọng số 30 trước khi có Markov). Vòng 3 thử mọi tổ hợp của các trọng số chính quanh kết quả vòng 2; các tham số khác giữ nguyên. Bộ tham số được cố định trước khi chấm tập kiểm tra.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

Về các trọng số “ở biên lưới”: điểm tổng là tổng có trọng số của các thành phần, nên nhân mọi trọng số với cùng một hằng số sẽ cho đúng cùng thứ hạng; chỉ tỷ lệ giữa các trọng số có ý nghĩa. Vì vậy, một trọng số nằm ở biên lưới không nhất thiết cho thấy lưới quá hẹp. Ví dụ ở A: các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) — cùng tỷ lệ 10:1 — đều cho NDCG@10 ≈ 0,0240 (bản đồ nhiệt bên dưới). Trọng số Markov = 0 ở A là biên “tắt” tự nhiên (khi mở phiên chưa có bài vừa nghe).

#### Kịch bản A — 243 tổ hợp

Khi chạy lại lưới (chỉ trên validation), tổ hợp tốt nhất trùng với bộ tham số đã chốt: **có**.

**10 tổ hợp tốt nhất**

| Hạng | art_w | art_recent | als_w | knn_w | mk_w | NDCG@10 | Recall@10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 ✓ | 4 | 2 | 0,4 | 3 | 0 | 0,0240 | 0,0334 |
| 2 | 1 | 1 | 0,1 | 3 | 0,3 | 0,0240 | 0,0337 |
| 3 | 1 | 1 | 0,1 | 3 | 0 | 0,0240 | 0,0337 |
| 4 | 4 | 2 | 0,4 | 3 | 0,3 | 0,0240 | 0,0334 |
| 5 | 2 | 2 | 0,2 | 10 | 0,3 | 0,0240 | 0,0340 |
| 6 | 2 | 1 | 0,2 | 10 | 0,3 | 0,0239 | 0,0340 |
| 7 | 4 | 1 | 0,2 | 10 | 0,3 | 0,0239 | 0,0339 |
| 8 | 4 | 1 | 0,4 | 10 | 0,3 | 0,0239 | 0,0328 |
| 9 | 4 | 2 | 0,4 | 3 | 1 | 0,0239 | 0,0334 |
| 10 | 4 | 1 | 0,4 | 10 | 1 | 0,0239 | 0,0328 |

**Ảnh hưởng của từng trục** (với mỗi giá trị: NDCG@10 tốt nhất và trung vị trên các tổ hợp còn lại)

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới? |
| --- | --- | --- | --- | --- |
| trọng số ưa thích nghệ sĩ | 1 | 0,0240 | 0,0200 |  |
| trọng số ưa thích nghệ sĩ | 2 | 0,0240 | 0,0218 |  |
| trọng số ưa thích nghệ sĩ | 4 | 0,0240 | 0,0220 | chọn — **ở biên** |
| nghệ sĩ phiên trước | 0,5 | 0,0233 | 0,0211 |  |
| nghệ sĩ phiên trước | 1 | 0,0240 | 0,0217 |  |
| nghệ sĩ phiên trước | 2 | 0,0240 | 0,0221 | chọn — **ở biên** |
| trọng số ALS | 0,1 | 0,0240 | 0,0217 |  |
| trọng số ALS | 0,2 | 0,0240 | 0,0216 |  |
| trọng số ALS | 0,4 | 0,0240 | 0,0212 | chọn — **ở biên** |
| ItemKNN-phiên (D3b) | 3 | 0,0240 | 0,0220 | chọn — **ở biên** |
| ItemKNN-phiên (D3b) | 10 | 0,0240 | 0,0223 |  |
| ItemKNN-phiên (D3b) | 30 | 0,0220 | 0,0200 |  |
| Markov (D3c) | 0 | 0,0240 | 0,0214 | chọn — **ở biên** |
| Markov (D3c) | 0,3 | 0,0240 | 0,0217 |  |
| Markov (D3c) | 1 | 0,0239 | 0,0216 |  |

![Vòng 3, kịch bản A](results/figures/select_step7_A.png)

#### Kịch bản B — 243 tổ hợp

Khi chạy lại lưới (chỉ trên validation), tổ hợp tốt nhất trùng với bộ tham số đã chốt: **có**.

**10 tổ hợp tốt nhất**

| Hạng | art_w | art_prefix | als_w | knn_w | mk_w | NDCG@10 | Recall@10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 ✓ | 4 | 5 | 0,1 | 1 | 1 | 0,2184 | 0,2445 |
| 2 | 4 | 5 | 0,1 | 1 | 0,3 | 0,2181 | 0,2454 |
| 3 | 2 | 10 | 0,1 | 1 | 1 | 0,2173 | 0,2453 |
| 4 | 4 | 10 | 0,1 | 1 | 1 | 0,2171 | 0,2430 |
| 5 | 4 | 10 | 0,1 | 1 | 0,3 | 0,2169 | 0,2439 |
| 6 | 2 | 10 | 0,1 | 1 | 0,3 | 0,2164 | 0,2450 |
| 7 | 4 | 10 | 0,1 | 3 | 1 | 0,2155 | 0,2486 |
| 8 | 4 | 10 | 0,2 | 3 | 1 | 0,2151 | 0,2507 |
| 9 | 4 | 2 | 0,1 | 1 | 1 | 0,2149 | 0,2409 |
| 10 | 4 | 2 | 0,1 | 1 | 0,3 | 0,2145 | 0,2418 |

**Ảnh hưởng của từng trục** (với mỗi giá trị: NDCG@10 tốt nhất và trung vị trên các tổ hợp còn lại)

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới? |
| --- | --- | --- | --- | --- |
| trọng số ưa thích nghệ sĩ | 1 | 0,2081 | 0,1675 |  |
| trọng số ưa thích nghệ sĩ | 2 | 0,2173 | 0,1913 |  |
| trọng số ưa thích nghệ sĩ | 4 | 0,2184 | 0,2007 | chọn — **ở biên** |
| nghệ sĩ 3 bài đầu phiên | 2 | 0,2149 | 0,1810 |  |
| nghệ sĩ 3 bài đầu phiên | 5 | 0,2184 | 0,1913 | chọn |
| nghệ sĩ 3 bài đầu phiên | 10 | 0,2173 | 0,1940 |  |
| trọng số ALS | 0,1 | 0,2184 | 0,2011 | chọn — **ở biên** |
| trọng số ALS | 0,2 | 0,2151 | 0,1902 |  |
| trọng số ALS | 0,4 | 0,2109 | 0,1689 |  |
| ItemKNN-phiên (D3b) | 0,3 | 0,2032 | 0,1864 |  |
| ItemKNN-phiên (D3b) | 1 | 0,2184 | 0,2005 | chọn |
| ItemKNN-phiên (D3b) | 3 | 0,2155 | 0,1832 |  |
| Markov (D3c) | 0,3 | 0,2181 | 0,1827 |  |
| Markov (D3c) | 1 | 0,2184 | 0,1902 | chọn |
| Markov (D3c) | 3 | 0,2144 | 0,1929 |  |

![Vòng 3, kịch bản B](results/figures/select_step7_B.png)

#### Kịch bản C — 100 tổ hợp

Khi chạy lại lưới (chỉ trên validation), tổ hợp tốt nhất trùng với bộ tham số đã chốt: **có**.

**10 tổ hợp tốt nhất**

| Hạng | mk_w | knn_w | als_w | pop_w | NDCG@10 | Recall@10 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 ✓ | 10 | 3 | 0 | 0 | 0,2059 | 0,2419 |
| 2 | 100 | 30 | 0 | 0,25 | 0,2058 | 0,2419 |
| 3 | 30 | 10 | 0 | 0 | 0,2058 | 0,2428 |
| 4 | 100 | 30 | 0,5 | 0 | 0,2057 | 0,2422 |
| 5 | 30 | 10 | 0 | 0,25 | 0,2057 | 0,2425 |
| 6 | 100 | 30 | 0 | 0 | 0,2057 | 0,2417 |
| 7 | 100 | 30 | 0,5 | 0,25 | 0,2056 | 0,2417 |
| 8 | 3 | 1 | 0 | 0 | 0,2056 | 0,2428 |
| 9 | 30 | 10 | 0,5 | 0,25 | 0,2056 | 0,2425 |
| 10 | 30 | 10 | 0,5 | 0 | 0,2055 | 0,2422 |

**Ảnh hưởng của từng trục** (với mỗi giá trị: NDCG@10 tốt nhất và trung vị trên các tổ hợp còn lại)

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới? |
| --- | --- | --- | --- | --- |
| Markov (D3c) | 1 | 0,1981 | 0,1538 |  |
| Markov (D3c) | 3 | 0,2056 | 0,1918 |  |
| Markov (D3c) | 10 | 0,2059 | 0,1978 | chọn |
| Markov (D3c) | 30 | 0,2058 | 0,2015 |  |
| Markov (D3c) | 100 | 0,2058 | 0,2047 |  |
| ItemKNN-phiên (D3b) | 0 | 0,1975 | 0,1971 |  |
| ItemKNN-phiên (D3b) | 1 | 0,2056 | 0,2005 |  |
| ItemKNN-phiên (D3b) | 3 | 0,2059 | 0,2031 | chọn |
| ItemKNN-phiên (D3b) | 10 | 0,2058 | 0,1978 |  |
| ItemKNN-phiên (D3b) | 30 | 0,2058 | 0,1771 |  |
| trọng số ALS | 0 | 0,2059 | 0,1975 | chọn |
| trọng số ALS | 0,5 | 0,2057 | 0,1972 |  |
| phổ biến (âm = β long tail) | 0 | 0,2059 | 0,1975 | chọn |
| phổ biến (âm = β long tail) | 0,25 | 0,2058 | 0,1972 |  |

![Vòng 3, kịch bản C](results/figures/select_step7_C.png)

### A.5 Bộ tham số cuối cùng (đã chốt trước khi chấm tập kiểm tra)

| Tham số | Ý nghĩa | A | B | C |
| --- | --- | --- | --- | --- |
| factors / reg / α | ALS gốc (vòng 1) | 64 / 0,01 / 10 | 64 / 0,01 / 10 | 64 / 0,01 / 10 (trọng số 0) |
| `tau` | τ độ mới (ngày, D4) | 90 | 90 | — |
| `w_artist` | w ghép nghệ sĩ vào ALS (D2) | 0 | 0 | — |
| `delta` | δ chấm bài qua vector nghệ sĩ (D2) | 0 | 0 | — |
| `N` | N phiên gần nhất (D3a) | 1 | 3 | 0 |
| `lam` | λ trộn vector phiên (D3a) | 0,5 | 0,7 | — |
| `art_w` | trọng số ưa thích nghệ sĩ | 4 | 4 | 0 |
| `art_recent` | nghệ sĩ phiên trước | 2 | 1 | — |
| `art_prefix` | nghệ sĩ 3 bài đầu phiên | 0 | 5 | 0 |
| `als_w` | trọng số ALS | 0,4 | 0,1 | 0 |
| `cfart_w` | CF nghệ sĩ (D2) | 0 | 0 | — |
| `knn_w` | ItemKNN-phiên (D3b) | 3 | 1 | 3 |
| `mk_w` | Markov (D3c) | 0 | 1 | 10 |
| `gamma` | γ khung giờ (D5) | 0,2 | 0,1 | — |
| `pop_w` | phổ biến (âm = β long tail) | 0 | 0 | 0 |
| `rep_w` | nghe lại (chỉ C) | — | — | 0,1 |

| | A | B | C |
| --- | --- | --- | --- |
| Thời điểm chốt | 2026-11-19 10:16:21 | 2026-11-19 10:57:52 | 2026-11-19 11:22:27 |
| NDCG@10 validation | 0,0240 | 0,2184 | 0,2059 |

### A.6 Phân tích bổ sung — Độ nhạy theo số chiều ALS (factors)

Phân tích này được thực hiện sau khi đã chấm tập kiểm tra, chỉ trên validation, và không thay đổi kết quả chính thức: mọi trọng số đã chốt được giữ nguyên, chỉ thay đổi factors của ALS.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

### A.7 Hạn chế của cách chọn

- Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; tham số được chọn ở biên lưới (đánh dấu ở vòng 3) có thể còn tốt hơn nếu mở rộng lưới.
- Vòng 2 là tìm kiếm tuần tự nên phụ thuộc thứ tự thêm thành phần; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, các tham số khác (τ, N, λ, γ) được giữ từ vòng 2.
- Tập validation ở A/B chỉ có khoảng 600 truy vấn; nhiều tổ hợp cho kết quả gần bằng nhau (cột “cách tốt nhất < 2%”), nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.

## Phụ lục B — Tham số đã chốt và cách chạy lại

- **A:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 2, "art_prefix": 0, "als_w": 0.4, "cfart_w": 0, "knn_w": 3, "mk_w": 0, "gamma": 0.2, "pop_w": 0}`
- **B:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 5, "als_w": 0.1, "cfart_w": 0, "knn_w": 1, "mk_w": 1, "gamma": 0.1, "pop_w": 0}`
- **C:** `{"N": 0, "knn_w": 3, "mk_w": 10, "rep_w": 0.1, "art_w": 0, "art_prefix": 0, "als_w": 0, "pop_w": 0}`

ALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42 (chọn ở vòng 1, Phụ lục A.2: NDCG@10 trên validation A 0,0065, B 0,0039).

```
.venv\Scripts\python -m pytest scripts/tests -q
.venv\Scripts\python -m scripts.run_experiments step5
.venv\Scripts\python -m scripts.run_experiments step6 A B C
.venv\Scripts\python -m scripts.run_experiments step7_tune A B C
.venv\Scripts\python -m scripts.run_experiments step7_test A B C   # chỉ chạy một lần
.venv\Scripts\python -m scripts.build_report
```
