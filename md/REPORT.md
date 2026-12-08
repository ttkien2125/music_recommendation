# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026

**Mục lục:** 1. Giới thiệu bài toán · 2. Dữ liệu và bias · 3. Tín hiệu khai thác cho lọc cộng tác · 4. Phương pháp · 5. Thiết kế đánh giá offline và online · 6. Kết quả và thảo luận · 7. Hệ thống thử nghiệm · 8. Dữ liệu, gói phần mềm và phương pháp sử dụng lại · 9. Khó khăn và cách giải quyết · 10. Kết luận và hướng phát triển · Phụ lục A. Quy trình chọn tham số · Phụ lục B. Tham số đã chốt và cách chạy lại

## 1. Giới thiệu bài toán

### 1.1 Bài toán thực tế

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

### 1.2 Kết quả chính

- Implicit ALS được giữ làm nền, bổ sung các nguồn dữ liệu cho lọc cộng tác (CF) chưa được khai thác: D1 dữ liệu mới, D2 nghệ sĩ, D3 phiên gồm vector phiên, ItemKNN-phiên và Markov, D4 độ mới, D5 giờ nghe.
- **NDCG@10 trên tập kiểm tra, chấm một lần:** kịch bản A 0,0200 so với ALS gốc 0,0036 (×5,5); kịch bản B 0,2174 so với 0,0018 (×124); ở B, 34,5% người dùng có ít nhất một bài mới trúng trong Top-10.
- **So với bài báo gốc** (arXiv:2606.00125), ở kịch bản C, biến thể đoán mọi vị trí trong phiên, NDCG@10 của nhóm đạt 0,189 trên Top-50K và 0,301 trên toàn kho so với 0,158 của mô hình LLM đa phương thức; Recall@10 đạt 0,219 / 0,349 so với 0,327. Biến thể đoán bài cuối phiên ở mục 6.2.
- Ưa thích nghệ sĩ theo ngữ cảnh và dữ liệu phiên đóng góp lớn nhất; độ mới giúp vừa phải, giờ nghe giúp rất ít, ghép nghệ sĩ trực tiếp vào ALS không cải thiện kết quả.
- **Long tail:** ALS gốc chỉ trúng bài có từ 10 người nghe trở lên; ở B, mô hình nhóm đạt Recall@10 0,127 với bài chưa ai nghe trong dữ liệu học và 0,150 với bài có 1 người nghe, độ phủ catalog gần gấp đôi. Trừ điểm bài phổ biến không cải thiện kết quả trên validation nên không được dùng (mục 6.6).

- **Gợi ý cập nhật sau từng bài trong phiên:** chỉ một bài đầu phiên đã nâng NDCG@10 trên tập validation từ 0,022 lên 0,178; sau 5 bài đạt 0,234, không cần huấn luyện lại.
- **Đánh giá theo bài giảng L8:** mô hình nhóm đứng đầu ở cả sáu metric độ chính xác Precision, Recall, MAP, NDCG, MRR, Hit và vẫn đứng đầu sau khi hiệu chỉnh popularity bias bằng IPS.
- **Bias:** dữ liệu lệch mạnh về bài phổ biến, với 10% số bài chiếm 54% lượt nghe, và về thứ tự album, với 52% bài nghe liền nhau cùng nghệ sĩ. Mô hình gợi ý 100% bài của nghệ sĩ người dùng đã biết, trong khi 25%–36% đáp án là nghệ sĩ mới. Ứng dụng có ba chế độ dành 0, 3 hoặc 8 vị trí cho nghệ sĩ mới; thử nghiệm với người dùng đánh giá danh sách 5 + 2 + 3 gồm bài của mô hình chính, nghệ sĩ mới và kho bài mới (mục 5.13).

- **v2 bổ sung nghệ sĩ tương tự và thể loại từ Deezer cùng bộ tham số riêng cho người dùng mới.** NDCG@10 của A không đổi (0,0200 → 0,0198); B tăng có ý nghĩa từ 0,2174 lên 0,2238 (+2,9%) nhờ chọn lại trọng số Markov, không nhờ Deezer; Bcold tăng có ý nghĩa từ 0,2169 lên 0,2223; Acold không tăng độ chính xác có ý nghĩa nhưng số nghệ sĩ khác nhau trong top-10 tăng từ 1,95 lên 3,66 và 56% bài thuộc nghệ sĩ người dùng chưa chọn.
- **Kịch bản C với v2:** khi đoán bài cuối phiên, NDCG@10 tăng từ 0,184 lên 0,186 trên Top-50K và từ 0,298 lên 0,306 trên toàn kho, so với 0,158 của bài báo (mục 6.2).
- **Kho bài mới:** 127.694 bài phát hành từ 2010 của 10.716 nghệ sĩ, thu thập từ Deezer, chiếm 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng và tạo thành khối gợi ý bài mới phát hành khi dùng bình thường.
- **Thử nghiệm với người dùng** (43 người, 318 danh sách; mục 5.13): ở 18 người có nghệ sĩ trong kho cũ, bài mô hình chính được ♥ 61%, bài nghệ sĩ mới 54%; chênh lệch nghiêng về mô hình chính nhưng H1 chưa đủ bằng chứng. Bài kho mới được ♥ nhiều hơn bài kho cũ chủ yếu ở người không có nghệ sĩ nào trong kho cũ (+34,8 điểm); giới hạn chính là độ cũ của dữ liệu 2005–2009.

### 1.3 Ba kịch bản đánh giá

| Kịch bản | Câu hỏi | Đáp án | Danh sách xếp hạng |
| --- | --- | --- | --- |
| **A — đầu phiên** | Người dùng vừa mở phiên mới: gợi ý 10 bài | Bài mới đối với người dùng trong phiên đó | Toàn kho 382.727 bài, bỏ bài đã nghe |
| **B — giữa phiên** | Người dùng đã nghe 3 bài đầu phiên: gợi ý 10 bài | Bài mới ở lượt 4–10 | Như A |
| **C — protocol bài báo** | Đoán **bài kế tiếp** trong phiên | 1 bài, được phép là bài đã nghe | Top-50K hoặc toàn kho |

Dữ liệu chia theo thời gian. Ở A/B, mô hình học trên các phiên trước 08/06/2008, chọn tham số trên đoạn đến 30/11/2008 và được học lại trên train + validation trước khi chấm tập kiểm tra bắt đầu từ 30/11/2008. C dùng mốc phân vị 90% là 26/01/2009 và tập validation 81 người dùng chọn ngẫu nhiên như bài báo. Độ đo: Recall@K, NDCG@K; ở A/B K = 10 và IDCG tính trên toàn bộ đáp án, ở C K ∈ {5, 10, 20}. **Tập kiểm tra chỉ được chấm một lần cho mỗi kịch bản**, sau khi tham số đã cố định (chương 5).

## 2. Dữ liệu và bias

Nguồn dữ liệu là tệp `Completion Ratio/user_sessions_with_completion.csv` của bộ MMMR-Data-LLM (LastFM-1K);
mọi thống kê trong chương được tính trên toàn bộ tệp.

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

- **Bài** = `lower(strip(nghệ sĩ)) || lower(strip(tên bài))`. Không dùng `track_id` vì 1.014 khóa có nhiều hơn
  một id, `track_index` vì thiếu 24,97%, và `completion_ratio` vì thiếu 32,36% và chỉ được suy từ khoảng cách
  timestamp.
- Phiên đã được tác giả bộ dữ liệu cắt cố định 10 lượt, nên báo cáo không suy luận về độ dài phiên thật.

### 2.2 Phân bố và long tail

| Đại lượng | Min | Trung vị | Trung bình | P95 | Max |
| --- | --- | --- | --- | --- | --- |
| Người dùng: lượt nghe | 500 | 3.505 | 5.176,9 | 15.060,5 | 41.110 |
| Người dùng: bài khác nhau | 157 | 1.571,5 | 2.093,7 | 5.334,7 | 18.515 |
| Bài: số người nghe | 1 | 2 | 4,45 | 16 | 235 |
| Cặp người dùng–bài: số lần nghe | 1 | 1 | 2,47 | 8 | 172 |

- Hệ số Gini theo lượt nghe trên mỗi bài là 0,64; top 10% bài chiếm 54,4% lượt nghe; **39,7% số bài chỉ có
  1 người nghe**.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần, nên độ tin cậy trong ALS dùng `1 + α·log(1 + số lần)` thay cho số
  lần thô.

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
- Chỉ 4,45% bài đáp án nằm trong top-1.000 bài của train, nên MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ người dùng đã nghe**: tín hiệu nghệ sĩ mạnh (chương 3).
- Hệ số Jaccard giữa tập nghệ sĩ trong train và trong test của mỗi người dùng có trung vị 0,157: sở thích
  thay đổi theo thời gian, ủng hộ trọng số độ mới D4.
- Chỉ giữ bài có ≥ 5 người nghe thì chỉ còn 48% đáp án gợi ý được, nên nhóm không lọc bài và tập ứng viên
  (catalog) là toàn kho.

![Lượt nghe theo tháng](statistics/cf/monthly.png)


### 2.4 Bias trong dữ liệu

Bảng dưới đo năm loại bias của dữ liệu hệ gợi ý nêu trong bài giảng L8 trên toàn bộ dữ liệu nghe, cùng cách nhóm xử lý; ảnh hưởng lên kết quả được phân tích ở mục 6.5–6.8.

| Loại bias | Bằng chứng trong dữ liệu | Ảnh hưởng | Nhóm xử lý |
| --- | --- | --- | --- |
| **Phổ biến (popularity)** | 10% số bài chiếm 54,4% lượt nghe (1%: 18,2%); Gini 0,64; 39,7% số bài chỉ 1 người nghe, 90,4% dưới 10 người | MostPop và ALS gốc kéo về bài phổ biến, gần như không trúng bài mới | Chấm theo nhóm long tail; Recall hiệu chỉnh IPS (mục 6.6); thử trừ điểm phổ biến β (không giúp) |
| **Tiếp xúc (exposure)** | Nhật ký chỉ ghi bài người dùng đã nghe; không có nhật ký hiển thị, không có phản hồi âm | Không nghe ≠ không thích; metric offline coi mọi bài chưa nghe là sai | IPS, giả định xác suất được thấy tỷ lệ với độ phổ biến; thử nghiệm với người dùng thu phản hồi thích / không thích (mục 5.13) |
| **Vị trí / thứ tự (position)** | 51,7% bài nghe liền nhau cùng nghệ sĩ; với 39.536 bài có ≥ 20 lượt chuyển tiếp, bài kế tiếp phổ biến nhất chiếm trung bình 35,7%; chuyển tiếp nhiều nhất: *Radiohead — Nude* → *Radiohead — Weird Fishes/Arpeggi* (426 lần), đúng thứ tự album | Markov và ItemKNN-phiên học được thứ tự album: nguồn chính của kết quả ở B và C | Giữ vì là quy luật nghe thật (mục 6.10); tách đáp án lặp và mới ở C (mục 6.2); interleaving khử thiên lệch vị trí trên danh sách hiển thị |
| **Vòng phản hồi (feedback loop)** | Dữ liệu 2005–2009 được thu khi Last.fm đã có radio và gợi ý riêng | Mô hình có thể học lại gu của hệ thống cũ; nếu học lại từ phản hồi trên ứng dụng, bong bóng nghệ sĩ quen tự khuếch đại | Chia theo thời gian; phản hồi trên ứng dụng chỉ dùng để đánh giá, không đưa vào huấn luyện |
| **Khám phá (exploration)** | 25%–36% bài đáp án thuộc nghệ sĩ người dùng chưa nghe | Mô hình nhóm gợi ý 100% nghệ sĩ quen (mục 6.5) | Chế độ khám phá (mục 6.8), thử nghiệm với người dùng |
| *Mức độ hoạt động của người dùng* | 10% người dùng chiếm 32,2% lượt nghe; 50% người dùng ít nghe nhất chiếm 17,1% | Nếu đánh giá theo lượt nghe, người dùng nghe nhiều sẽ chi phối | Mỗi người dùng đúng một truy vấn; kết quả theo nhóm người dùng (mục 6.7) |
| *Thời gian* | 82% lượt nghe rơi vào 2006–2008; T1/T2 là Chủ nhật | Thói quen thay đổi; lệch tỷ lệ cuối tuần giữa tập validation và tập kiểm tra | D1 học lại trước khi đánh giá trên tập kiểm tra; D4 độ mới |

Ngoài ra, 60% lượt nghe là nghe lại bài đã nghe. Kịch bản A/B chỉ đánh giá trên bài mới nên kết quả không bị phần này thổi phồng; kịch bản C tính cả bài nghe lại như bài báo (mục 6.2).

## 3. Tín hiệu khai thác cho lọc cộng tác

Mỗi nguồn dữ liệu được kiểm tra bằng một số đo cho biết nguồn đó có mang tín hiệu hay không, chỉ dùng train trước 08/06/2008 và truy vấn validation (A: 596, B: 595), không dùng đáp án của tập kiểm tra. Mức cải thiện trong mô hình được trình bày ở mục 6.3.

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
| D7 thể loại, nghệ sĩ tương tự | 95,9% trong 16.145 nghệ sĩ kho cũ đã tra khớp Deezer; ở mức nghệ sĩ nên phủ cả bài ít người nghe | Yếu khi có lịch sử, có ích khi thiếu | β = thể loại = 0 ở A, B; dùng cho người dùng mới và ở C, trọng số thể loại 4 |

### 3.2 D1: dữ liệu mới

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Bài mới liên tục xuất hiện; một phần đã có người nghe sau mốc học nhưng trước thời điểm gợi ý, và học lại với dữ liệu mới nhất trước khi chấm tập kiểm tra nắm bắt được phần này.

### 3.3 D2: nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

Đa số bài mới người dùng nghe thuộc nghệ sĩ họ đã biết, và thông tin nghệ sĩ cho phép chấm điểm phần lớn các bài chưa ai nghe; vì vậy thành phần ưa thích nghệ sĩ đóng góp lớn nhất.

### 3.4 D3: phiên nghe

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

Ba bài đầu phiên mang tín hiệu mạnh hơn nhiều so với các phiên trước, nên kịch bản B dễ hơn A và D3 cải thiện B nhiều hơn hẳn.

### 3.5 D3c: thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | 29,6% |
| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài người dùng đã từng nghe | 62,6% |

Một nửa số cặp liền nhau có cùng nghệ sĩ; 29,6% cặp từng xuất hiện đúng thứ tự trong train, và chỉ đoán bài hay đi sau nhất đã đúng 22,5%, trong khi chọn ngẫu nhiên từ hàng trăm nghìn bài cho tỷ lệ gần bằng 0. Đây là dấu hiệu người dùng nghe lại theo album/playlist và là lý do Markov mạnh ở kịch bản C.

### 3.6 D4: độ mới

| Kịch bản A, đáp án validation | Tỷ lệ |
| --- | --- |
| nghệ sĩ đáp án đã nghe trong 30 ngày trước | 21,2% |
| nghệ sĩ đáp án đã nghe trong 90 ngày trước | 32,1% |
| nghệ sĩ đáp án đã nghe trong 365 ngày trước | 50,9% |
| nghệ sĩ đáp án đã nghe (bất kỳ lúc nào) | 59,3% |
| chỉ nghe nghệ sĩ đó từ hơn 365 ngày trước | 8,4% |

![Độ mới](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ người dùng đã biết, 85,8% là nghệ sĩ đã nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; lịch sử cũ hơn một năm đóng góp ít, nên giảm trọng số lượt nghe cũ với τ = 90 ngày có ích.

### 3.7 D5: giờ nghe

| Khung giờ | 0–5h | 6–11h | 12–17h | 18–23h |
| --- | --- | --- | --- | --- |
| Tỷ lệ lượt nghe (train) | 9,9% | 15,2% | 36,1% | 38,9% |

| Cosine phân bố nghệ sĩ | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1338 |

| Tỷ lệ cuối tuần | |
| --- | --- |
| tất cả phiên (toàn bộ nhật ký) | 27,3% |
| phiên validation | 27,1% |
| truy vấn validation A | 39,8% |
| truy vấn tập kiểm tra A | 18,7% |

Lịch sử mỗi người dùng được chia đôi ngẫu nhiên theo phiên để tránh so sánh một phiên với chính nó. Chênh lệch giữa cùng khung và khác khung giờ là 0,045: gu nghe thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống nhau, nên vector khung giờ gần trùng vector dài hạn và D5 chỉ giúp +2% ở A. Do T1, T2 đều là Chủ nhật, truy vấn validation lệch về cuối tuần, truy vấn kiểm tra lệch về ngày thường.

### 3.8 D6: nội dung bài hát

| Nguồn | bài | lượt nghe | đáp án val A | đáp án val A chưa có dữ liệu học | đáp án val A, 1 người nghe | đáp án val A, 2–4 người nghe | đáp án val B | đáp án val B chưa có dữ liệu học | đáp án val B, 1 người nghe | đáp án val B, 2–4 người nghe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 20,7% | 5,7% | 18,9% | 53,3% | 21,3% | 4,6% | 18,2% |
| audio | 13,0% | 58,7% | 53,2% | 20,5% | 5,7% | 18,8% | 52,7% | 21,1% | 4,6% | 18,0% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 17,9% | 5,7% | 16,5% | 48,6% | 18,0% | 4,6% | 16,3% |

- Nội dung gồm audio, lời bài hát và metadata, phủ khoảng 13% số bài, chủ yếu là bài phổ biến chiếm phần lớn lượt nghe. Ở bài ít người nghe, nơi CF yếu, độ phủ thấp, nên ở giai đoạn 1 thông tin nghệ sĩ hữu ích hơn và nội dung chỉ được thống kê.
- **Nguy cơ rò rỉ dữ liệu:** Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký, kể cả giai đoạn kiểm tra, nên việc bài có nội dung ngầm báo trước bài đó sẽ phổ biến: trong bảng, đáp án chưa ai nghe trong train có nội dung nhiều hơn đáp án có 1 người nghe vì về sau trở nên phổ biến. Ở giai đoạn 2, chỉ được dùng giá trị của nội dung, không dùng việc bài có nội dung hay không.

### 3.9 D7: thể loại và nghệ sĩ tương tự

Bộ dữ liệu gần như không có thể loại: genre/tag chỉ có trong metadata, phủ khoảng 13% số bài. Phiên bản v2 bổ sung từ Deezer, theo tên nghệ sĩ, 20 thể loại gốc gán theo album và 20 nghệ sĩ "related" của mỗi nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ nhiều người nghe của kho cũ đã tra cứu khớp được. Ở mức nghệ sĩ, thông tin này phủ cả các bài ít người nghe, nơi D6 còn thiếu. Biến thể *fine* ghép thêm genre/tag từ metadata, biến thể *coarse* chỉ dùng 20 thể loại của Deezer (mục 4.5).

Nguồn này không có số đo riêng như D1–D6; tín hiệu được đánh giá qua trọng số validation chọn cho từng kịch bản, giá trị 0 nghĩa là không có cải thiện đo được.

| Kịch bản | Nghệ sĩ tương tự (β) | Thể loại (gen_w) |
| --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 |
| B — giữa phiên, có lịch sử | 0 | 0 |
| Acold — người dùng mới, đầu phiên | 4 | 0,5 (fine) |
| Bcold — người dùng mới, giữa phiên | 0,25 | 0,5 (coarse) |
| C — bài kế tiếp | 0 | 4 (coarse) |

- **A và B, người dùng có lịch sử:** validation chọn β = 0 và trọng số thể loại = 0; lịch sử nghệ sĩ dài của D2 đã phản ánh sở thích của người dùng.
- **Acold và Bcold, người dùng mới:** cả hai tín hiệu đều được chọn, chủ yếu để mở rộng sang nghệ sĩ người dùng chưa chọn: tăng đa dạng nghệ sĩ ở đầu phiên và độ chính xác ở giữa phiên (mục 6.11).
- **C, bài kế tiếp:** thể loại là tín hiệu Deezer duy nhất được chọn, trọng số 4, β = 0; NDCG@10 validation của bộ v1 là 0,206, của bộ v2 là 0,209 (KTC 95% của hiệu 0,0015 … 0,0048). Bộ v2 còn chọn lại một số trọng số khác nên hiệu này không chỉ đến từ thể loại; kết quả trên tập kiểm tra ở mục 6.2.
- **Rò rỉ nhỏ:** dữ liệu Deezer là dữ liệu hiện tại, chứa cả các quan hệ hình thành sau 2009 nhưng không chứa lượt nghe của người dùng Last.fm; chỉ tên nghệ sĩ được gửi tới Deezer.


### 3.10 Cách tính

- Đáp án là bài mới đối với người dùng trong phiên truy vấn validation ở A, hoặc ở lượt 4–10 ở B.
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

Một thành phần chỉ được thêm khi số đo trên dữ liệu (chương 3) cho thấy có tín hiệu, và chỉ được giữ khi làm
tăng NDCG@10 trên validation (Phụ lục A). Mỗi thành phần vì vậy đơn giản, giải thích được và dùng được làm lý
do gợi ý.

Nhóm chưa dùng học sâu vì ở giữa phiên, các thành phần đếm ItemKNN và Markov đã nắm được quy luật mạnh nhất là
thứ tự album, và baseline đơn giản được tinh chỉnh tốt thường ngang bằng hoặc tốt hơn mạng nơ-ron trong gợi ý
theo phiên (mục 6.9). Mô hình mới chỉ được thêm khi chỉ ra được lỗ hổng cụ thể mà nó lấp.

### 4.2 Các thành phần và công thức chấm điểm

Ba kịch bản dùng chung một bộ chấm điểm; dữ liệu được đưa vào mô hình theo ba cách:

| Cách | Nguồn dữ liệu | Cách thực hiện |
| --- | --- | --- |
| Đổi dữ liệu học của ALS | D1, D4 | Học thêm nhật ký validation trước khi chấm tập kiểm tra; giảm trọng số lượt nghe cũ `exp(−tuổi/τ)` |
| Đổi vector người dùng lúc gợi ý | D3a, D5 | `u = (1−λ−γ)·u_dài hạn + λ·u_phiên gần nhất + γ·u_cùng khung giờ` (fold-in, không học lại) |
| Cộng điểm có trọng số | Nghệ sĩ (D2), D3b, D3c | `+ log(ưa thích nghệ sĩ) + ItemKNN-phiên + log(1 + Markov)` |

```
điểm(u, i) = w_ALS·z(u·v_i) + w_ns·log(ưa thích nghệ sĩ(i)) + w_knn·Σ sim_phiên(j, i)
           + w_mk·log(1 + số lần [bài vừa nghe → i]) + w_lặp·log(1 + số lần u đã nghe i) + w_pop·log(1 + pop(i))
```

- **ItemKNN-phiên (D3b):** hai bài hay xuất hiện trong cùng một phiên được coi là giống nhau, đo bằng cosine, giữ 100 láng giềng mỗi bài.
- **Markov (D3c):** đếm số lần bài *i* được nghe ngay sau bài *j* trong các phiên học.
- **Ưa thích nghệ sĩ:** phân bố nghệ sĩ trong lịch sử, phiên gần nhất và, ở B, 3 bài đầu phiên.
- Mọi cấu trúc chỉ học từ dữ liệu học của chế độ tương ứng; trọng số được chọn trên validation. Khi mọi trọng số phụ bằng 0, mô hình trùng với ALS gốc.

### 4.3 Kiểu lai ghép

1. **Lai song song có trọng số:** điểm cuối là tổng có trọng số của các thành phần (4.2), trọng số chọn bằng
   tìm kiếm lưới trên validation (Phụ lục A), không học theo từng người dùng.
2. **Lai chuyển dịch:** bộ trọng số A, do ALS và nghệ sĩ chi phối, dùng khi phiên chưa có bài nào; bộ B, do
   ItemKNN-phiên, Markov và nghệ sĩ trong phiên chi phối, dùng từ bài đầu tiên. Mục 6.4 kiểm tra quy tắc này
   cho 0–5 bài.
3. **Lai kết hợp ở giao diện:** chế độ *khám phá* giữ tối đa m = 2 bài của nghệ sĩ quen, các chỗ còn lại là
   bài tốt nhất của từng nghệ sĩ mới (mục 6.8). Trong thử nghiệm online, mỗi danh sách gồm 5 bài mô hình chính,
   2 bài nghệ sĩ mới và 3 bài kho mới, xáo thứ tự (mục 5.13).

### 4.4 Gợi ý trực tuyến trong hệ thống thử nghiệm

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

### 4.5 v2: nghệ sĩ tương tự và thể loại

**Hạn chế của v1.** Thành phần nghệ sĩ của v1 là `art_w · log(aff(a) + 10⁻⁵)`: nghệ sĩ người dùng chưa nghe bị phạt rất nặng, nên top-10 gần như chỉ gồm nghệ sĩ quen (mục 6.5) và người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn. v2 thêm hai nguồn tri thức nội dung (L4) vào tổng có trọng số, không thêm mô hình mới:

- **Nghệ sĩ tương tự (β).** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo danh sách 20 nghệ sĩ "related" của Deezer, đối xứng hóa bằng max: nghệ sĩ chưa nghe nhưng tương tự nghệ sĩ người dùng nghe nhiều được nâng điểm. Tham số `art_eps` thay hằng số 10⁻⁵, quy định mức phạt nghệ sĩ hoàn toàn lạ.
- **Hồ sơ thể loại (gen_w).** `gen_w · cos(aff·G, G[a])`, với G là 20 thể loại gốc của Deezer lấy theo album ở biến thể *coarse*, hoặc ghép thêm genre/tag trong metadata của bộ dữ liệu ở biến thể *fine*.
- **Giới hạn số bài mỗi nghệ sĩ** trong top-10, `max_per_artist`; với người mới, thêm `w_song` là trọng số của bài được chọn so với bài nổi bật của nghệ sĩ được chọn.
- Khi β = gen_w = 0, `art_eps` = 10⁻⁵ và không giới hạn số bài, điểm số trùng với v1, đã kiểm thử tự động.

Dữ liệu lấy từ Deezer API công khai, chỉ gửi đi tên nghệ sĩ; 95,9% trong 16.145 nghệ sĩ nhiều người nghe của kho cũ khớp được với một nghệ sĩ trên Deezer.

**Bộ tham số theo tình huống**, chọn theo số bài trong phiên và việc người dùng có lịch sử hay không:

| Tình huống | β | gen_w | art_eps | Thay đổi khác so với v1 |
| --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 | 10⁻⁵ | als_w 0,4 → 0,8, knn_w 3 → 6, art_recent 2 → 4 |
| B — giữa phiên, có lịch sử | 0 | 0 | 10⁻⁵ | mk_w 1 → 0,5 |
| Acold — người mới, đầu phiên | 4 | 0,5 (fine) | 10⁻³ | als_w 0,4 → 0,8, knn_w 3 → 6, art_recent 2 → 1,0, w_song 1 |
| Bcold — người mới, giữa phiên | 0,25 | 0,5 (coarse) | 10⁻⁵ | knn_w 1 → 2, art_prefix 5 → 10, w_song 3 |
| C — bài kế tiếp | 0 | 4 (coarse) | 10⁻⁵ | art_w 1,0, art_prefix 5, knn_w 1,5, mk_w 10, rep_w 0,2 |

Với A và B, validation chọn β = 0 và gen_w = 0: lịch sử dài đã đủ xác định nghệ sĩ ưa thích, nên tín hiệu Deezer không mang lại cải thiện đo được.

### 4.6 Khối gợi ý bài mới phát hành

Người dùng năm 2026 ít nghe nhạc 2005–2009, nên ứng dụng có thêm **kho bài mới** (mục 7) cho khối gợi ý bài mới phát hành 5 bài khi dùng bình thường và cho 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng. Bài mới chưa có lượt nghe nào, tức cold-start phía bài, nên được chấm điểm bằng thành phần nghệ sĩ và thể loại của v2 trên nghệ sĩ Deezer:

`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + 0,1 · log(1 + rank Deezer)`

- X là nghệ sĩ của bài; P là hồ sơ nghệ sĩ của người dùng từ lịch sử hoặc biểu mẫu, ánh xạ sang Deezer, cộng 2 × các nghệ sĩ trong phiên, kể cả bài kho mới.
- β, gen_w, art_eps, art_w lấy đúng bộ tham số Acold đã chốt, vì với kho mới mọi người dùng đều là người mới.
- Số hạng cuối chỉ để xếp các bài của cùng một nghệ sĩ, bài nổi bật trước; mỗi nghệ sĩ có tối đa 1 bài trong khối.
- Để 10 gợi ý chính vẫn hoạt động, nghệ sĩ chỉ có trong kho mới mà người thử chọn ở biểu mẫu được ánh xạ sang tối đa 3 nghệ sĩ kho cũ gần nhất theo danh sách tương tự, nếu không có thì sang nghệ sĩ nhiều người nghe nhất cùng thể loại. Riêng nghệ sĩ K-pop được ánh xạ sang BoA, Lee Hyori, Se7en, vì thể loại "Asian Music" của Deezer gộp J-pop với K-pop và các nghệ sĩ K-pop trong kho cũ đều có dưới 30 người nghe.



## 5. Thiết kế đánh giá offline và online

Giao thức đánh giá (protocol) được cố định trước khi chạy bất kỳ mô hình nào; kịch bản B và C được bổ sung
sau, không thay đổi luật của A. Trong từng kịch bản, mọi mô hình (MostPop, BPR, ItemKNN-phiên, Markov-phiên,
ALS gốc, ALS + D1–D5) dùng cùng một protocol.

### 5.1 Bài toán

Ba kịch bản được đánh giá và báo cáo tách riêng:
- **A: đầu phiên** và **B: giữa phiên**: chỉ gợi ý bài mới với người dùng (mục 5.1–5.10).
- **C: tái hiện protocol bài báo gốc** (arXiv:2606.00125, mục 5.11): đoán bài kế tiếp, cho phép bài nghe lại,
  để so sánh ngang hàng với bảng kết quả của bài báo.

#### Kịch bản A: đầu phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng mở một phiên nghe mới; hệ thống đưa ra 10 bài trước khi người dùng nghe bài nào trong phiên |
| **Đầu vào** | `user_id`; mọi lượt nghe của người dùng **trước** thời điểm bắt đầu phiên (nghệ sĩ, tên bài, thời điểm, phiên); thời điểm bắt đầu phiên |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe trước thời điểm đó |
| **Đáp án (nhãn)** | Các bài khác nhau trong phiên đó mà người dùng **chưa từng nghe** trước khi phiên bắt đầu |

#### Kịch bản B: giữa phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng đã nghe **3 lượt đầu** của phiên; hệ thống đưa ra 10 bài cho phần còn lại của phiên |
| **Đầu vào** | Như A, cộng thêm 3 lượt đầu của phiên hiện tại; thời điểm gợi ý là lúc bắt đầu lượt thứ 4 |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe, kể cả 3 lượt đầu phiên |
| **Đáp án (nhãn)** | Các bài khác nhau ở **lượt 4–10** của phiên mà người dùng chưa từng nghe trước lượt thứ 4 (bài nghe lần đầu ở lượt 1–3 rồi nghe lại **không** phải đáp án) |

### 5.2 Dữ liệu và định danh

- Nguồn: bộ MMMR-Data-LLM (chương 2) với 4.213.960 lượt, 814 người dùng, 421.396 phiên 10 lượt.
- **Bài** = `lower(strip(artist_name)) || lower(strip(track_name))`, tổng cộng 382.727 bài; **nghệ sĩ** =
  `lower(strip(artist_name))`, tổng cộng 43.405 nghệ sĩ.
- Giữ mọi dòng vì không có dòng thiếu hay trùng.
- Không dùng `track_id`, `track_index`, `completion_ratio` (mục 2.1), `song_duration_seconds` và
  `user_listening_duration_seconds`; mô hình v1 không dùng metadata hay embedding.

### 5.3 Chia dữ liệu theo thời gian

421.396 phiên được xếp theo thời điểm bắt đầu. Hai mốc chung cho mọi người dùng là **T1 = 08/06/2008**
(phân vị 70%) và **T2 = 30/11/2008** (phân vị 85%), được cố định trước khi chạy mô hình. Mỗi phiên được gán
trọn vào một phần:

| Phần | Điều kiện | Lượt | Phiên |
| --- | --- | --- | --- |
| Train (huấn luyện) | phiên kết thúc trước T1 | 2.949.710 | 294.971 |
| Validation (kiểm định) | bắt đầu ≥ T1 và kết thúc < T2 | 631.940 | 63.194 |
| Test (kiểm tra) | bắt đầu ≥ T2 | 632.100 | 63.210 |
| Loại | phiên vắt qua T1 hoặc T2 | 210 | 21 |

### 5.4 Hai chế độ học

| Chế độ | Dữ liệu học mô hình | Dùng để |
| --- | --- | --- |
| **Tinh chỉnh** | Train | Chấm validation, chọn mọi tham số |
| **Cuối cùng (D1)** | Train + validation | Chấm trên tập kiểm tra **một lần**, với tham số đã chọn |

Dữ liệu học quyết định ma trận người dùng × bài, người dùng × nghệ sĩ, độ phổ biến `pop(i)`, ma trận đồng
xuất hiện trong phiên và giờ địa phương ước lượng. Để đo riêng đóng góp của D1, tập kiểm tra được chấm thêm với
mô hình chỉ học trên train, cùng tham số.

### 5.5 Truy vấn

#### 5.5.1 Kịch bản A

- **Một truy vấn cho mỗi người dùng:** phiên đầu tiên của người dùng trong đoạn validation hoặc test có ít
  nhất một bài mới.
- **Người dùng đủ điều kiện** có ít nhất một lượt nghe trong dữ liệu học của chế độ tương ứng: 582 người dùng
  có lịch sử train xuất hiện trong test, 107 người dùng trong test không có lịch sử train. Người dùng không đủ
  điều kiện nằm ngoài phạm vi A/B, chỉ được đếm và báo cáo riêng.
- **Thời điểm gợi ý t** = thời điểm bắt đầu phiên truy vấn; ngữ cảnh D5 là khung giờ địa phương và ngày
  thường/cuối tuần tại t.
- **Lịch sử của truy vấn** = mọi lượt nghe của người dùng có thời điểm < t, gồm cả đoạn validation khi chấm
  trên tập kiểm tra. Lịch sử dùng để loại bài đã nghe, tính vector phiên gần nhất (D3a) và vector khung giờ
  (D5) bằng fold-in, và tìm bài trong phiên gần nhất (D3b). Fold-in không cập nhật vector bài nên không làm lộ
  đáp án.

#### 5.5.2 Kịch bản B

Giống 5.5.1, chỉ khác:

- **Phiên truy vấn:** phiên đầu tiên của người dùng trong đoạn validation hoặc test có ít nhất một đáp án
  theo định nghĩa của B, chọn độc lập với A; số truy vấn của B được báo cáo riêng.
- **Phần đầu phiên** = 3 lượt đầu theo thứ tự lượt nghe, không theo timestamp, để không phụ thuộc vào các lượt
  trùng thời điểm.
- **Thời điểm gợi ý t** = thời điểm của lượt thứ 4; ngữ cảnh D5 tính tại t này.
- **Lịch sử của truy vấn** = mọi lượt nghe trước phiên + 3 lượt đầu phiên. 3 lượt này đóng vai phiên gần nhất
  cho D3a và D3b; ma trận đồng xuất hiện vẫn chỉ tính từ dữ liệu học.

### 5.6 Catalog ứng viên

- **Catalog = toàn bộ 382.727 bài**, chung cho mọi mô hình và cả hai chế độ. Dịch vụ nhạc thật biết toàn bộ
  kho của mình; biết bài *tồn tại* không làm lộ *ai nghe* bài đó, và điểm của mọi bài chỉ tính từ dữ liệu học.
- Bài không có trong dữ liệu học nhận điểm −∞ ở mô hình không chấm được nó; ALS + D2 chấm được qua vector nghệ
  sĩ nếu nghệ sĩ có trong dữ liệu học.
- Mọi bài trong lịch sử của truy vấn bị loại khỏi danh sách; bộ lọc có sẵn của `implicit` được tắt để mọi mô
  hình loại bài theo cùng một cách.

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

Báo cáo thêm số truy vấn, số người dùng bị loại, thời gian huấn luyện và chấm điểm.

### 5.8 Chọn tham số

- Metric chọn tham số là **NDCG@10 trên validation**, tìm theo lưới định trước (Phụ lục A): ablation thêm lần
  lượt từng thành phần, giữ giá trị tốt nhất của thành phần trước (Phụ lục A.3), rồi tinh chỉnh đồng thời
  quanh giá trị tốt nhất (Phụ lục A.4). Lưới được mở rộng cho ưa thích nghệ sĩ, D3b và D3c.
- Khi hai giá trị bằng điểm, giữ giá trị đứng trước trong lưới; giá trị 0 đứng đầu nên thành phần không giúp
  sẽ bị tắt.
- Hệ số trừ điểm phổ biến β được báo cáo thành đường đánh đổi; bảng chính dùng β tốt nhất theo NDCG@10 validation.
- **Mỗi kịch bản chọn tham số riêng** trên truy vấn validation của chính nó; với B, lưới λ thêm giá trị 0,7
  và N thêm giá trị 0, tức chỉ dùng 3 lượt đầu phiên. Mô hình đã huấn luyện được dùng chung cho hai kịch bản
  khi cấu hình trùng nhau.
- Seed 42 cho mọi mô hình ngẫu nhiên; cấu hình mỗi lần chạy được lưu cùng kết quả.

### 5.9 Quy tắc chống rò rỉ dữ liệu

Các quy tắc sau được kiểm tra bằng kiểm thử tự động:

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

- Giờ địa phương là ước lượng, lấy giờ ít nghe nhất làm 5 giờ sáng, nên sai với người dùng đổi múi giờ.
- Mỗi người dùng chỉ có một truy vấn, tổng cộng khoảng 580–700 truy vấn; khác biệt nhỏ giữa các mô hình cần
  được nêu kèm khoảng tin cậy bootstrap theo người dùng.
- Kịch bản B dễ hơn A: theo phép đo sơ bộ, 43,8% bài mới ở lượt 4–10 cùng nghệ sĩ với 3 lượt đầu phiên, nên
  điểm B cao hơn A không có nghĩa là mô hình tốt hơn. Độ dài phần đầu phiên cố định là 3.
- T1 và T2 đều rơi vào Chủ nhật: 39,8% truy vấn validation rơi vào cuối tuần so với 18,3% ở test, ảnh hưởng
  tới việc chọn tham số D5.

### 5.11 Kịch bản C: tái hiện protocol bài báo

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125, mục 3.1, 4,
5.1 và Bảng 5. C so sánh kết quả của nhóm với bảng của bài báo trên **cùng dữ liệu, cùng cách chia, cùng
metric**; cách chia này độc lập với T1/T2 của A và B.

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

#### 5.11.2 Điểm chưa rõ trong bài báo và phương án tương ứng

| Điểm chưa rõ | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | **Lượt cuối** (biết lượt 1–9, đoán lượt 10) | **Mọi vị trí** 2–10 (mỗi phiên cho 9 lần đoán) |
| Danh sách xếp hạng | **Top-50K**: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học (bài báo chọn trên toàn bộ nhật ký; nhóm chỉ dùng dữ liệu học để không rò rỉ) | **Toàn kho** 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng vẫn được tính là trượt; tỷ lệ này được báo cáo.
- Phiên vắt qua mốc bị loại và không dùng để học, giống A/B.
- Không lọc thêm người dùng hay bài; dữ liệu MMMR đã được tác giả lọc với người dùng ≥ 1.000 lượt, bài ≥ 7
  lượt.

#### 5.11.3 Quy tắc riêng của C
1. Mô hình chỉ thấy lịch sử và các lượt trước lượt cần đoán.
2. Ma trận học (ALS), đồng xuất hiện (ItemKNN-phiên), chuyển tiếp (Markov), độ phổ biến, Top-50K chỉ tính
   từ dữ liệu học của chế độ tương ứng.
3. Tham số được chọn theo NDCG@10 trên validation C ở phương án chính; tập kiểm tra của C chỉ được chấm
   một lần.
4. Bảng C đặt cạnh Bảng 5 của bài báo, nêu rõ hai điểm chưa rõ và việc Top-50K tính từ dữ liệu học; không
   gộp C với A/B.


### 5.12 Đối chiếu thiết kế đánh giá với bài giảng L8

| Khuyến nghị của L8 | Nhóm đã làm |
| --- | --- |
| Chia theo thời gian, không chia ngẫu nhiên | Mốc T1, T2 theo phân vị thời gian; dữ liệu học luôn trước thời điểm gợi ý, được kiểm thử tự động |
| Loại bài trong tập huấn luyện khỏi danh sách | Loại mọi bài người dùng đã nghe trước thời điểm gợi ý; A/B chỉ đánh giá trên bài mới |
| Chọn tập ứng viên | A/B: toàn kho 382.727 bài; C: Top-50K và toàn kho như bài báo |
| Nhiều metric, tránh một metric duy nhất | Precision, Recall, MAP, NDCG, MRR, HitRate @10 |
| Ngoài độ chính xác | Độ mới, đa dạng, bất ngờ, độ phủ, độ phổ biến, tỷ lệ nghệ sĩ quen |
| Bias và metric hiệu chỉnh | 5 loại bias đo trên dữ liệu (mục 2.4) và trên gợi ý; Recall hiệu chỉnh IPS |
| Không chỉ nhìn trung bình | Theo mức độ nghe của người dùng, nhóm bài long tail, loại đáp án ở C |
| Khoảng tin cậy | Bootstrap theo người dùng, mỗi người dùng một truy vấn |
| Đánh giá online: A/B testing, bandit, interleaving | So sánh trong từng người thử trên danh sách trộn 5 + 2 + 3; interleaving theo gu / phổ biến cho khối gợi ý bài mới phát hành khi sử dụng thông thường (mục 5.13) |

Các số liệu trên tập kiểm tra ngoài bảng chính ở chương 6 được tính bằng cách chạy lại các mô hình với tham số đã chốt, chỉ đo thêm metric, không chọn lại tham số; NDCG@10 của lần chạy lại trùng với kết quả chính thức ở mọi mô hình (|Δ| < 10⁻⁶). Các câu hỏi thiết kế như độ dài phiên và tham số khám phá chỉ dùng tập validation.

### 5.13 Đánh giá online

**Động cơ.** Do exposure bias, đáp án offline chỉ gồm những bài người dùng tự tìm đến dưới hệ thống gợi ý cũ, nên không đo được giá trị của gợi ý mới lạ: chế độ khám phá làm giảm NDCG (mục 6.8), nhưng chưa rõ người nghe có thích các gợi ý này hơn hay không.

**So sánh trong cùng người thử.** Với khoảng 30 người thử, A/B testing hai chế độ 7 + 3 và 2 + 8 chỉ có khoảng 15 người mỗi nhóm và chỉ phát hiện được khác biệt rất lớn, còn multi-armed bandit cần lưu lượng người dùng liên tục. Vì vậy nhóm đánh giá **một** danh sách chứa đủ ba nguồn bài và so sánh các nguồn **trong cùng người thử**, theo nguyên lý của interleaving, để loại khác biệt về gu giữa các cá nhân.

**Thiết kế.**

- **Mỗi danh sách 10 bài = 5 + 2 + 3:** 5 bài đầu của mô hình chính v2 từ kho cũ, mỗi nghệ sĩ tối đa 2 bài trong cả danh sách để hạn chế bias nghe liền nhau cùng nghệ sĩ (mục 2.4), giới hạn không có trong đánh giá offline của v2; 2 bài kho cũ của nghệ sĩ người thử chưa biết, mỗi nghệ sĩ 1 bài, chọn theo nghệ sĩ tương tự và thể loại (mục 6.11); 3 bài từ kho mới phát hành từ 2010 (mục 4.6), chọn theo gu bằng cùng công thức để bù độ cũ của kho chính.
- **Không lặp bài, xáo thứ tự, không chia nhóm:** bài đã hiển thị ở các vòng trước bị loại nên không bài nào được chấm hai lần; 10 bài được xáo ngẫu nhiên nên ba nguồn có cùng vị trí trung bình, tránh position bias (L8 tr.7); mọi người thử dùng cùng một thiết kế.
- **Không lộ nguồn bài:** mỗi bài chỉ hiển thị tên bài, nghệ sĩ, nút nghe thử và ảnh bìa lấy từ Deezer theo cùng một cách cho cả 10 bài, không có lý do gợi ý hay nhãn kho. Bài kho cũ đôi khi thiếu đoạn nghe thử hoặc ảnh bìa; điều này được ghi cho từng bài, cùng nguồn bài và việc nghệ sĩ đã biết hay chưa.
- **Quy trình:** người thử dùng chế độ người dùng mới, tự chọn 3 nghệ sĩ và 3 bài mình thích. Ở mỗi vòng, người thử chấm đủ 10/10 bài bằng thích (♥) hoặc không thích (⊘), không có nút bỏ qua, bài chưa biết thì nghe thử 30 giây; sau đó bấm **+** để đưa một bài vào phiên, tính là ♥, và nhận danh sách mới. Mục tiêu là 10 vòng, tương ứng phiên 10 lượt trong dữ liệu, tối thiểu 5 vòng; cuối cùng là phiếu hài lòng 4 câu không bắt buộc (M7).
- **Nhiều metric** (L8 tr.16), tính riêng cho từng nguồn bài: tỷ lệ ♥, tỷ lệ ⊘, tỷ lệ nghe ≥ 20 giây trên đoạn nghe thử 30 giây, tỷ lệ được chọn bằng + và số vòng mỗi người hoàn thành. Bài của nghệ sĩ mới được ♥ gần với khái niệm serendipity (L8 tr.12).
- **Cách so sánh:** với mỗi người thử, tính hiệu tỷ lệ giữa hai nguồn rồi lấy trung bình qua các người thử; dùng kiểm định hoán vị dấu và khoảng tin cậy bootstrap theo người thử, đơn vị độc lập là người thử. Chỉ tính bài đã chấm, vì bài chưa chấm chỉ có ở danh sách bị bỏ dở; người chưa chấm bài nào bị loại. Với không quá 16 người, kiểm định được tính chính xác trên mọi cách đổi dấu; cần ít nhất 6 người thì p mới có thể nhỏ hơn 0,05.
- **Theo vòng:** tỷ lệ ♥ theo số bài đã có trong phiên (0–9), mở rộng mục 6.4.
- **Theo nhóm người thử** (L8 tr.16): theo số nghệ sĩ thuộc kho 2005–2009 trong lựa chọn ở biểu mẫu: 0, 1 hoặc từ 2. Với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được API ánh xạ sang, gần như luôn theo thể loại, nên kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ; ứng dụng đề nghị người thử chọn ít nhất 1 nghệ sĩ nổi tiếng trước 2010 nếu có thể.

**Giả thuyết và quy tắc đọc kết quả** được chốt trước khi thu dữ liệu, lưu trong lịch sử phiên bản của mã nguồn và áp dụng tự động khi phân tích.

- **H1, nghệ sĩ quen so với nghệ sĩ mới:** ở những người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới; kiểm định hai phía, α = 0,05. Offline, mô hình gợi ý 100% nghệ sĩ quen và chế độ khám phá làm giảm NDCG (mục 6.8), nhưng metric offline thưởng cho việc lặp lại thói quen (mục 6.10). Đây là phép so sánh sạch nhất: cùng kho 2005–2009, cùng một mô hình, chỉ khác ở nghệ sĩ quen hay mới.

| Kết quả H1 | Diễn giải |
| --- | --- |
| p < 0,05, mô hình chính cao hơn | Người nghe thật cũng thích nghệ sĩ quen: offline phản ánh đúng, khám phá có cái giá thật; chế độ mặc định nên ưu tiên độ chính xác, ít chỗ cho nghệ sĩ mới |
| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá (exposure bias, L8): độ chính xác offline dẫn sai hướng ở điểm này |
| p ≥ 0,05 và cả KTC 95% nằm trong ±10 điểm % (từ 8 người) | Khác biệt nếu có là nhỏ: cái giá của khám phá đo offline không thấy rõ ở người thật; ủng hộ chế độ cân bằng 7 + 3 |
| Còn lại | Chưa đủ bằng chứng; **không** kết luận "không khác nhau" |

- **Độ vững của H1:** cùng phép so trên ba tập con: (a) chỉ danh sách đầu, khi phiên còn trống và phần kho cũ chưa cạn dần; (b) chỉ bài nghe thử được; (c) mọi người thử, kể cả nhóm 0 nghệ sĩ kho cũ. Kết luận H1 chỉ vững khi cả ba tập con cho hiệu cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo chiều ngược lại; các tập con ít dữ liệu hơn, nhất là (a), nên không cần có ý nghĩa riêng. Với kết luận "khác biệt nhỏ", không tập con nào được có ý nghĩa theo bất kỳ chiều nào.
- **Phân tích mô tả** trên nhóm có ít nhất 1 nghệ sĩ kho cũ, có báo cáo p nhưng không dùng làm kiểm định vì nhiều phép so sánh không hiệu chỉnh:
  - *M1. Mô hình chính so với kho mới:* độ lệch thời đại của dữ liệu. Kho mới cao hơn phản ánh giới hạn của dữ liệu 2005–2009 cộng với lợi thế quen thuộc, nổi bật, luôn nghe thử được của bài mới, không phải mô hình chọn bài kho mới tốt hơn; gần bằng thì mô hình chính bù được độ cũ của kho; mô hình chính cao hơn thì cách chấm điểm bài mới theo nghệ sĩ và thể loại còn yếu.
  - *M2. Kho mới, nghệ sĩ đã biết so với chưa biết:* mức độ nghệ sĩ quyết định sự yêu thích, vốn là thành phần đóng góp lớn nhất offline (mục 6.3).
  - *M3. Danh sách đầu so với các danh sách sau, theo từng nguồn:* ♥ tăng khi đã có phiên cho thấy cập nhật theo phiên có ích; chỉ phần kho cũ giảm có thể do kho cũ cạn dần; cả ba nguồn cùng giảm có thể do người thử mệt mỏi.
  - *M4. Theo nhóm 0, 1, từ 2 nghệ sĩ kho cũ:* giới hạn độ phủ của dữ liệu, tức cold-start do dữ liệu chứ không do mô hình.
  - *M5. ♥ mà không nghe đủ 20 giây:* tỷ lệ thích bài đã biết sẵn, cho thấy độ chênh giữa phản hồi ngầm và phản hồi trực tiếp.
  - *M6. Số vòng mỗi người hoàn thành:* mức độ muốn tiếp tục sử dụng.
  - *M7. Độ hài lòng tự đánh giá:* phiếu 4 câu thang 1–5 rút gọn từ ResQue (Pu, Chen & Hu, 2011): hài lòng chung, hợp gu, tìm được bài hoặc nghệ sĩ mới mình thích, muốn tiếp tục sử dụng. Báo cáo trung bình, phân bố, tỷ lệ đồng ý 4–5 theo nhóm nghệ sĩ kho cũ và tương quan Spearman giữa hài lòng chung với tỷ lệ ♥ của chính người đó; phiếu đánh giá cả danh sách trộn, không tách theo nguồn bài. Hài lòng lệch với tỷ lệ ♥ cho thấy ♥ từng bài chưa phản ánh hết trải nghiệm; câu khám phá thấp trong khi câu hợp gu cao là dấu hiệu bong bóng nghệ sĩ quen (mục 6.10).
- **Quy tắc dữ liệu định trước:** chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm đã thử trên đường dẫn thật được đưa vào danh sách loại trừ kèm lý do trước khi phân tích; chỉ tính bài đã chấm; đơn vị phân tích là người thử.
- **Phạm vi không trả lời được:** mô hình nào chính xác hơn, vì bằng chứng về độ chính xác vẫn là kết quả offline A/B/C; giá trị của một chế độ khi dùng riêng; hiệu quả lâu dài.

**Mô tả nghiên cứu** theo khung "Nghiên cứu thực nghiệm" của L8:

| Đặc trưng | Thử nghiệm của nhóm |
| --- | --- |
| Đối tượng | Sinh viên 18–30 tuổi, **không** gồm thành viên nhóm; 43 người thử (dữ liệu thu ngày 08/12/2026) |
| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn bài, trộn và xáo trong cùng danh sách |
| Bối cảnh | Có hướng dẫn ngắn, thực hiện trên máy của người thử qua một đường dẫn chung; mỗi trình duyệt nhận một mã ẩn danh tự cấp, không thu thông tin cá nhân |

**Cỡ mẫu.** Hiệu ứng chuẩn hóa nhỏ nhất d của hiệu theo từng người mà phép t cặp phát hiện được với xác suất 80% (α = 0,05), theo tổng số người thử:

| Số người thử | 10 | 15 | 20 | 30 |
| --- | --- | --- | --- | --- |
| d nhỏ nhất | 1,00 | 0,78 | 0,67 | 0,53 |

Với A/B testing hai nhóm, mỗi nhóm 15 người cần d khoảng 1,06; so sánh cặp trên cả 30 người cần khoảng một nửa. Mẫu vẫn nhỏ nên kết quả thử nghiệm là chỉ dấu, không phải kết luận, nhất là các phân tích theo nhóm.

**Giới hạn.** Danh sách 5 + 2 + 3 không phải chế độ nào của ứng dụng, nên phép so đo mức ưa thích tương đối giữa các nguồn chứ không đo giá trị của một chế độ khi dùng riêng. Phép so mô hình chính với kho mới gồm cả độ lệch thời đại của kho 2005–2009 và lợi thế quen thuộc của bài mới phát hành, và không hoàn toàn mù vì người thử nhận ra thời đại qua tên bài và nghệ sĩ. Danh sách kho mới chỉ dùng nghệ sĩ và thể loại, chưa được đánh giá offline, không có mốc bài mới phổ biến, và thường gợi ý bài của chính nghệ sĩ người thử đã chọn, nên kết quả được tách theo nghệ sĩ đã biết hay chưa. Tín hiệu chỉ là ngắn hạn (L8 tr.16); có hiệu ứng mới lạ; mẫu nhỏ và thuận tiện gồm bạn bè, người quen của nhóm (L8 tr.13); chỉ đo được tỷ lệ ♥, tương tự precision, không đo được recall (L8 tr.29); thứ tự xáo ngẫu nhiên khác với khi sử dụng thông thường. Ở người có ít nhất 1 nghệ sĩ kho cũ, bấm + cho bài của nghệ sĩ chỉ có ở kho mới không làm thay đổi 7 bài kho cũ, và vì không lặp bài, mỗi vòng lấy các bài xếp thấp hơn của cùng một bảng xếp hạng, nên phần kho cũ có thể kém dần theo vòng; đây là lý do có phân tích (a) và M3.

Kết quả và kết luận được trình bày ở cuối mục này.

**3 bài kho mới trong danh sách** được chọn theo gu (mục 4.6), mỗi nghệ sĩ 1 bài, và xáo trộn cùng 7 bài còn lại nên người thử không biết nguồn của từng bài. Một chỗ dành cho nghệ sĩ người thử đã chọn ở biểu mẫu, với 5 bài ứng viên thay vì 2, vì nếu không, nghệ sĩ tương tự với β = 4 luôn xếp trên chính nghệ sĩ đó.

- Chỗ dành cho bài mới phổ biến ở phiên bản đầu bị loại vì khi thử với ba kiểu gu V-pop, K-pop, Âu Mỹ, bài này lặp lại ở mọi vòng và lệch gu; so sánh bài theo gu với bài phổ biến chỉ còn ở khối gợi ý bài mới phát hành, bằng team-draft interleaving (Radlinski et al. 2008; L8 tr.15).
- **Không lặp bài:** máy chủ loại mọi bài đã hiển thị cho người thử ở các vòng trước, để không bài nào bị đánh giá hai lần.
- Ứng viên là 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ (21.031 bài) để lượt nghe không bị dàn mỏng trên toàn kho.
- Nhật ký ghi mọi danh sách đã hiển thị cùng người thử, vị trí, nguồn bài, nghệ sĩ quen hay mới, lựa chọn ở biểu mẫu, phiên, phiên bản mô hình và việc bài có đoạn nghe thử hay không.

**Kết quả thử nghiệm với người dùng.** 43 người thử, 318 danh sách đã hiển thị; mỗi người trung bình 6,5 vòng, tức danh sách được đánh giá đủ 10/10; 34 người đủ 5 vòng, 18 người đủ 10 vòng (M6). Chỉ tính bài đã được đánh giá. Dữ liệu chốt lúc 21:20 ngày 08/12. Thiết kế không đăng ký trước quy tắc dừng hay cỡ mẫu; việc thu thập dừng do hạn nộp báo cáo, và vì H1 chưa lần nào có ý nghĩa thống kê trong các lần xem kết quả tạm thời, việc dừng không làm tăng sai lầm loại I.

**Giả thuyết chính H1**, nghệ sĩ quen so với nghệ sĩ mới, trên 18 người thử có ít nhất 1 nghệ sĩ kho cũ: ♥ mô hình chính 61%, ♥ nghệ sĩ mới 54%; nghệ sĩ mới − mô hình chính = −6,5 điểm % (KTC 95% −18,8 … 5,8; p = 0,320); mô hình chính cao hơn ở 9 người, nghệ sĩ mới ở 5, bằng nhau ở 4. Theo quy tắc diễn giải đã định trước: *chưa đủ bằng chứng* (p ≥ 0,05, KTC rộng). Không thể kết luận nguồn nào được ưa thích hơn, cũng không thể kết luận hai nguồn như nhau.

**Độ vững.** Cùng phép so sánh trên ba tập con; cột kho mới là M1, chỉ mang tính mô tả.

| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| (a) Chỉ danh sách đầu | 18 | 3,3 điểm % (KTC 95% −10,6 … 17,2; p = 0,703) | chưa đủ bằng chứng | 16,3 điểm % (KTC 95% −0,2 … 33,0; p = 0,081) | chưa đủ bằng chứng |
| (b) Chỉ bài nghe thử được | 18 | −6,6 điểm % (KTC 95% −19,2 … 5,8; p = 0,318) | chưa đủ bằng chứng | 8,8 điểm % (KTC 95% −4,2 … 21,5; p = 0,204) | chưa đủ bằng chứng |
| (c) Mọi người thử | 40 | −0,2 điểm % (KTC 95% −6,6 … 5,6; p = 0,958) | khác biệt nhỏ | 23,2 điểm % (KTC 95% 13,0 … 33,2; p < 0,001) | kho mới cao hơn |

**Mô tả M1:** kho mới − mô hình chính = 9,0 điểm % (KTC 95% −3,9 … 21,8; p = 0,193); chưa rõ chiều. **Mô tả M2:** trong kho mới, nghệ sĩ đã biết − chưa biết = 15,7 điểm % (KTC 95% 2,6 … 28,0; p = 0,040), nghệ sĩ đã biết cao hơn.


| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Tỷ lệ ⊘ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |
| --- | --- | --- | --- | --- | --- | --- |
| Mô hình chính (5 chỗ) | 1.392 | 48% | 52% | 3% | 6% | 96% |
| Nghệ sĩ mới, kho cũ (2 chỗ) | 572 | 48% | 52% | 2% | 5% | 97% |
| Kho mới (3 chỗ) | 857 | 73% | 27% | 2% | 17% | 97% |
| · kho mới, nghệ sĩ đã biết | 326 | 82% | 18% | 1% | 19% | 99% |
| · kho mới, nghệ sĩ chưa biết | 531 | 67% | 33% | 3% | 15% | 96% |

**So sánh trong từng người thử.** Hiệu tỷ lệ tính trong từng người rồi lấy trung bình; KTC 95% bootstrap theo người thử, chỉ báo cáo khi có từ 8 người; p của kiểm định hoán vị dấu, chính xác khi có tối đa 16 người; cột cuối đếm số người có vế đầu cao hơn / thấp hơn.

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

**M3, danh sách đầu với các danh sách sau.** Nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách sau − ♥ danh sách đầu của cùng người thử.

| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính | 15 | 53% | 58% | 5,1 | 0,386 |
| Nghệ sĩ mới | 15 | 57% | 46% | −10,2 | 0,240 |
| Kho mới | 15 | 73% | 68% | −5,3 | 0,446 |

**M7, độ hài lòng tự đánh giá:** phiếu khảo sát cuối thử nghiệm, thang đồng ý 1–5, đánh giá cả danh sách trộn; 32 người trả lời, 1 người bỏ qua.

| Câu | Số người | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) | Phân bố 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- |
| Nhìn chung hài lòng với các bài được gợi ý | 32 | 3,41 (0,95) | 41% | 0 / 5 / 14 / 8 / 5 |
| Các bài hợp với gu nhạc của tôi | 32 | 3,31 (0,93) | 38% | 0 / 6 / 14 / 8 / 4 |
| Tìm được bài hoặc nghệ sĩ mới mà tôi thích | 32 | 3,56 (1,16) | 56% | 3 / 1 / 10 / 11 / 7 |
| Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc | 32 | 3,47 (0,95) | 50% | 1 / 3 / 12 / 12 / 4 |

Ngoài ra: hài lòng chung ở nhóm có ít nhất 1 nghệ sĩ kho cũ 3,50 (14 người), nhóm 0 nghệ sĩ 3,33 (18 người); tương quan Spearman giữa hài lòng chung và tỷ lệ ♥ của từng người ρ = 0,52 (p = 0,002, 32 người); 4 góp ý dạng văn bản, không chấm điểm.


**Phân tích khám phá.** Phần này được đặt ra sau khi đã xem dữ liệu, chỉ mang tính mô tả và không dùng để kết luận về H1.

*Cách người thử nghe.* 1.535 lượt bấm nghe có ghi thời lượng: trung vị 3,5 giây, 64% dưới 5 giây, chỉ 4% đủ 20 giây. Người thử nghe vài giây để nhận ra bài rồi đánh giá, và bấm ♥ thẳng cho bài đã biết, nên metric "nghe ≥ 20 giây" đã chốt trước theo ngưỡng của bài báo, vốn dành cho người nghe trọn bài, rất thấp và không phân biệt được các nguồn; ♥ phản ánh việc nhận ra bài hơn là thời gian nghe. Metric vẫn được giữ như đã chốt; nghiên cứu sau nên chốt trước metric "có bấm nghe".

| Nguồn | Bài đã đánh giá | Có bấm nghe | ♥ không bấm nghe (trong số ♥) | Trung vị giây nghe |
| --- | --- | --- | --- | --- |
| Mô hình chính | 1.392 | 56% | 53% | 3,6 |
| Nghệ sĩ mới | 572 | 53% | 60% | 3,4 |
| Kho mới | 857 | 53% | 49% | 3,4 |

*Bài được tương tác đầu tiên* trong mỗi danh sách, theo nhật ký: 301 danh sách, loại 1 danh sách có ♥/⊘ và lần nghe đầu tiên cùng giây trên hai bài khác nhau; tương tác đầu là bấm nghe ở 165 danh sách, ♥ ở 110, ⊘ ở 21. Vị trí 1 chiếm 72% tương tác đầu, nên tập "mọi danh sách" chủ yếu đo hiệu ứng vị trí dù thứ tự đã trộn ngẫu nhiên; tập "bỏ qua vị trí 1" là dấu hiệu rõ hơn về bài thu hút sự chú ý. Tỷ lệ kỳ vọng là tỷ lệ chỗ của nguồn, ở tập thứ hai không tính vị trí 1; hiệu là thực tế trừ kỳ vọng, tính trong từng người thử.

| Tập | Nguồn | Lần đầu | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |
| --- | --- | --- | --- | --- | --- |
| Mọi danh sách (301 danh sách, 46 người) | Mô hình chính | 120 | 40% | 49% | −14,9 điểm % (KTC 95% −22,4 … −7,1; p < 0,001) |
| Mọi danh sách (301 danh sách, 46 người) | Nghệ sĩ mới | 63 | 21% | 20% | 2,1 điểm % (KTC 95% −4,5 … 9,8; p = 0,582) |
| Mọi danh sách (301 danh sách, 46 người) | Kho mới | 118 | 39% | 30% | 12,8 điểm % (KTC 95% 3,7 … 22,0; p = 0,008) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Mô hình chính | 22 | 26% | 49% | −25,3 điểm % (KTC 95% −36,4 … −13,5; p < 0,001) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Nghệ sĩ mới | 15 | 18% | 20% | 5,0 điểm % (KTC 95% −6,8 … 17,2; p = 0,433) |
| Bỏ qua vị trí 1 (84 danh sách, 31 người) | Kho mới | 47 | 56% | 31% | 20,3 điểm % (KTC 95% 5,8 … 34,8; p = 0,012) |

Bài kho mới, thường đã quen thuộc, được tương tác đầu tiên nhiều hơn tỷ lệ chỗ, cùng chiều với M1. Vì phân tích đặt ra sau khi xem dữ liệu và gồm nhiều phép so sánh, các giá trị p chỉ để tham khảo.


**Kết luận thử nghiệm với người dùng**, trên dữ liệu chốt lúc 21:20 ngày 08/12:

1. **H1: chưa đủ bằng chứng.** Chênh lệch nghiêng về mô hình chính (9 người so với 5) nhưng KTC 95% (−18,8 … 5,8 điểm) chứa 0: nếu nghệ sĩ mới được ưa thích hơn thì mức chênh không quá khoảng 5,8 điểm, nhưng chưa thể khẳng định mô hình chính tốt hơn. Không tập con độ vững nào ngược chiều có ý nghĩa (danh sách đầu: chưa đủ bằng chứng, bài nghe thử được: chưa đủ bằng chứng, mọi người thử: khác biệt nhỏ). Với 18 người chỉ phát hiện được hiệu ứng khá lớn; cần thêm người thử có gu nằm trong kho cũ.
2. **Khoảng cách với bài hiện nay chủ yếu do độ cũ của dữ liệu.** Ở người không có nghệ sĩ nào trong kho cũ (22 người), bài kho mới được ♥ hơn mô hình chính 34,8 điểm (p < 0,001); ở người có nghệ sĩ trong kho cũ chỉ hơn 9,0 điểm (p = 0,193; chưa rõ chiều). Đây là cold-start do dữ liệu (L8).
3. **♥ phản ánh việc nhận ra bài nhiều hơn việc khám phá.** Trong kho mới, nghệ sĩ người thử đã biết được ♥ hơn nghệ sĩ chưa biết 15,7 điểm; gần như mọi ♥ không kèm việc nghe đủ 20 giây (M5), trung vị chỉ 3,5 giây mỗi lượt nghe. Phản hồi tức thời thiên về bài quen, nên giá trị của khám phá cần được đo dài hạn hơn, qua tỷ lệ quay lại và nghe hết bài.
4. **Mức hài lòng vừa phải:** hài lòng chung 3,41/5 (32 người); người ♥ nhiều hơn thì hài lòng hơn (ρ = 0,52, p = 0,002), nên tỷ lệ ♥ là thước đo hợp lý cho trải nghiệm.
5. **Ý nghĩa đối với hệ thống:** kết quả online không mâu thuẫn với offline. Ở người dùng có gu nằm trong kho, không có dấu hiệu mô hình chính kém hơn nghệ sĩ mới, và chênh lệch với bài hiện nay không có ý nghĩa thống kê; giới hạn lớn nhất là kho dữ liệu 2005–2009. Đây là chỉ dấu từ một thử nghiệm nhỏ, chưa phải kết luận chắc chắn.


**Tỷ lệ ♥ theo số bài đã có trong phiên**, bản online của mục 6.4; dòng 0 là danh sách đầu chỉ dựa trên biểu mẫu, còn offline chỉ đo được đến 5 bài.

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

**Phân tách theo số nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu.** Kho cũ gần như không có V-pop và rất ít K-pop hiện nay (trên 60 nghệ sĩ được đo: V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24), nên người thử không có nghệ sĩ nào trong kho cũ nhận 7 bài kho cũ chỉ từ nghệ sĩ được ánh xạ, gần như luôn theo thể loại; ở nhóm có ít nhất 1 nghệ sĩ, nghệ sĩ chỉ có ở kho mới không tác động đến 7 bài này. Vì vậy kết luận về mô hình chính rút ra từ nhóm có ít nhất 1 nghệ sĩ.

| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Hiệu kho mới − mô hình chính (p) |
| --- | --- | --- | --- | --- | --- |
| 0 nghệ sĩ có trong kho cũ | 25 | 44% | 51% | 79% | 34,8 điểm % (p < 0,001) |
| 1 nghệ sĩ có trong kho cũ | 14 | 47% | 41% | 65% | 11,7 điểm % (p = 0,156) |
| Từ 2 nghệ sĩ có trong kho cũ | 4 | 67% | 56% | 60% | −0,2 điểm % (p = 1,000) |
| Từ 1 nghệ sĩ có trong kho cũ, nhóm đánh giá mô hình chính | 18 | 52% | 45% | 64% | 9,0 điểm % (p = 0,193) |


### 5.14 Kiểm soát chất lượng

- 68 kiểm thử tự động xác nhận: không rò rỉ tương lai, tức lịch sử trước thời điểm gợi ý và dữ liệu học trước mốc; đáp án B không chứa 3 bài đầu; ngữ cảnh không đọc lượt cần đoán; mọi trọng số phụ = 0 ⇒ đúng ALS gốc; cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ; v2 với β = gen_w = 0 ⇒ đúng v1; phân tích thử nghiệm với người dùng gồm interleaving bài kho mới và so sánh trong từng người tham gia.
- Tham số được cố định trước khi chấm tập kiểm tra: A 2026-11-19 10:16:21, B 2026-11-19 10:57:52, C 2026-11-19 11:22:27; tập kiểm tra được chấm lúc 2026-11-19 11:27:01, 2026-11-19 11:31:21, 2026-11-19 11:57:49. Chương trình chấm tập kiểm tra từ chối chạy lại khi đã có kết quả.
- Trong mỗi kịch bản, mọi mô hình dùng cùng tập truy vấn và cùng catalog; seed 42.
- Lỗi đã đính chính: phiên bản đầu của kịch bản C loại nhầm các đáp án ngoài Top-50K, làm kết quả bị đẩy cao; lỗi giá trị mặc định của ngữ cảnh N trong cách tính nhanh của C được sửa trước khi chấm tập kiểm tra.

### 5.15 Đánh giá v2 và người dùng mới

**Thí nghiệm bổ sung sau khi đã có kết quả v1 trên tập kiểm tra.** Mọi lựa chọn của v2 chỉ dựa trên validation; tập kiểm tra được đánh giá **một lần** cho mỗi tình huống và quy trình không cho đánh giá lại.

**Mô phỏng người dùng mới.** Acold và Bcold dùng đúng truy vấn và đáp án của A và B nhưng ẩn toàn bộ lịch sử, thay bằng những gì người mới điền vào biểu mẫu: 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn. Vector ALS được fold-in từ các lựa chọn này như trong ứng dụng.

**Chọn tham số trên validation, hai giai đoạn:**

1. *1a:* β ∈ {0; 0,25; 0,5; 1; 2} × gen_w ∈ {0; 0,5; 1; 2; 4} × biến thể thể loại coarse/fine. *1b:* art_eps × art_w × giới hạn bài mỗi nghệ sĩ, thêm × w_song cho người mới.
2. *Chọn lại đồng thời:* nhân ×{0,5; 1; 2} các trọng số als_w, knn_w, β, gen_w, art_recent/art_prefix, mk_w quanh điểm tốt nhất, vì thành phần mới làm các trọng số cũ không còn tối ưu.

Số cấu hình đã thử: A 140, B 167, Acold 644, Bcold 887.

**Độ vững của mô phỏng người mới.** Mô phỏng được chạy lại trên validation với 12 cách chọn seed khác (mục 6.11): 3 nghệ sĩ ngẫu nhiên với 6 lần rút, chỉ nghệ sĩ, 5 nghệ sĩ, biểu mẫu đầy đủ 10 lựa chọn, 3 nghệ sĩ + 10 bài, nghệ sĩ ngẫu nhiên trong toàn bộ lịch sử.

**Kịch bản C** dùng lưới nhỏ hơn vì chấm điểm đầy đủ 3.662 truy vấn validation mất khoảng 30 giây mỗi cấu hình: 1a art_w × art_prefix × β × gen_w; 1b art_eps × biến thể thể loại × mức β, gen_w; 2 nhân ×{0,5; 1; 2} knn_w, mk_w, rep_w, art_w. Không dùng giới hạn số bài mỗi nghệ sĩ vì C chỉ xếp hạng một đáp án.


## 6. Kết quả và thảo luận

### 6.1 Kết quả trên tập kiểm tra: kịch bản A và B

#### Kịch bản A

646 truy vấn.

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0008 | — | 0,0013 | 0,6% | 0,02% |
| BPR | 0,0020 | — | 0,0031 | 0,6% | 1,25% |
| ALS gốc | 0,0036 | 0,0011–0,0070 | 0,0058 | 1,2% | 0,88% |
| Markov | 0,0056 | 0,0015–0,0106 | 0,0060 | 1,2% | 0,89% |
| ItemKNN-phiên | 0,0176 | 0,0094–0,0269 | 0,0201 | 3,7% | 1,56% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,0200** | 0,0111–0,0304 | 0,0225 | 4,2% | 1,49% |

#### Kịch bản B

646 truy vấn.

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0002 | — | 0,0003 | 0,2% | 0,02% |
| BPR | 0,0009 | — | 0,0008 | 0,2% | 1,43% |
| ALS gốc | 0,0018 | 0,0003–0,0037 | 0,0036 | 0,8% | 0,88% |
| Markov | 0,0937 | 0,0793–0,1082 | 0,0799 | 23,5% | 0,93% |
| ItemKNN-phiên | 0,0923 | 0,0754–0,1094 | 0,1217 | 20,4% | 1,55% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,2174** | 0,1905–0,2443 | 0,2454 | 34,5% | 1,57% |

Mọi mô hình học trên train + validation. Ở cả A và B, KTC 95% bootstrap theo người dùng của mô hình nhóm không chồng lên khoảng của ALS gốc.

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
- Markov ở B có MRR cao (0,195) nhưng Recall thấp: mô hình đoán rất đúng bài kế tiếp, thường là bài tiếp theo trong album, nhưng không phủ được các bài xa hơn trong phiên.

### 6.2 Kịch bản C: so sánh với bài báo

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

Số lần đoán: mọi vị trí 379.170, lượt cuối 42.130, mỗi phiên kiểm tra một lần. Bài báo còn báo cáo Recall@10 = 0,334 cho một cấu hình fusion (mục 5.3).

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

#### Đáp án nghe lại và đáp án mới

60% lượt nghe là nghe lại bài đã nghe, và kịch bản C tính cả bài nghe lại. Để kiểm tra kết quả cao ở C có phải do đoán lại bài cũ hay không, nhóm tách 42.130 truy vấn lượt cuối của tập kiểm tra theo loại đáp án; không có đáp án lặp trong cùng phiên vì phiên trong bộ dữ liệu không chứa bài trùng.

| NDCG@10 (tập kiểm tra) | Tất cả | Lặp lại bài nghe ở phiên trước (63%) | Bài mới với người dùng (37%) |
| --- | --- | --- | --- |
| Top-50K — ItemKNN-phiên | 0,104 | 0,111 | 0,094 |
| Top-50K — Markov | 0,174 | 0,183 | 0,159 |
| **Top-50K — Nhóm (tổ hợp)** | **0,184** | **0,194** | **0,167** |
| Toàn kho — Nhóm (tổ hợp) | 0,298 | 0,309 | 0,280 |
| *Bài báo (Top-50K)* | *0,158* | | |

![C theo loại đáp án](results/figures/l8_c_by_kind.png)

Bài nghe lại dễ đoán hơn một chút, nhưng **khi chỉ tính bài mới với người dùng, mô hình nhóm vẫn đạt 0,167 (Top-50K), cao hơn 0,158 của bài báo**, vốn tính cả bài nghe lại. Lợi thế ở C vì vậy không đến từ việc đoán lại bài đã nghe.

#### Kịch bản C với v2

Kịch bản C được đánh giá lại với v2: bộ C v1 thêm thành phần nghệ sĩ, nghệ sĩ tương tự và thể loại; tham số chọn qua 171 cấu hình trên validation C, tập kiểm tra đánh giá một lần với mục tiêu đoán **bài cuối** phiên trên 42.130 truy vấn, trong đó 15.768 truy vấn có đáp án là bài người dùng chưa từng nghe.

| | Top-50K v1 | Top-50K v2 | Toàn kho v1 | Toàn kho v2 |
| --- | --- | --- | --- | --- |
| NDCG@10 | 0,184 | 0,186 | 0,298 | 0,306 |
| Recall@10 | 0,213 | 0,217 | 0,347 | 0,361 |
| NDCG@10, chỉ đáp án là bài mới với người dùng | 0,167 | 0,168 | 0,280 | 0,287 |
| Recall@10, chỉ đáp án là bài mới với người dùng | 0,190 | 0,192 | 0,324 | 0,331 |

Chênh lệch NDCG@10 v2 − v1, KTC 95%: Top-50K [0,0021; 0,0031] (có ý nghĩa); toàn kho [0,0069; 0,0085]; riêng đáp án là bài mới với người dùng [0,0010; 0,0025]. Bài báo: NDCG@10 0,158, Recall@10 0,327.

Số liệu v1 ở đây là biến thể đoán bài cuối phiên, trùng với kết quả v1 ở bảng trên. Validation chọn thành phần nghệ sĩ và thể loại nhưng không chọn nghệ sĩ tương tự (β = 0), cùng kết luận với A và B: khi đã có phiên và lịch sử, tín hiệu nội dung chỉ cải thiện thêm một chút. KTC lấy mẫu theo truy vấn trong khi mỗi người dùng có nhiều truy vấn, nên khoảng tin cậy thực tế rộng hơn.


### 6.3 Đóng góp của từng nguồn dữ liệu

Các thành phần được thêm lần lượt, mỗi bước giữ giá trị có NDCG@10 validation cao nhất; giá trị 0 đứng đầu lưới nên thành phần không có ích tự tắt. Vòng 3 tinh chỉnh đồng thời các trọng số chính (Phụ lục A.4). Lý do mỗi nguồn đóng góp nhiều hay ít được phân tích ở chương 3.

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

Ở kịch bản C, NDCG@10 validation khi đoán lượt cuối, Top-50K / toàn kho: ALS gốc 0,001 / 0,001; +D3b ItemKNN-phiên 0,121 / 0,185; +D3c Markov 0,177 / 0,266; tinh chỉnh đồng thời đạt 0,206 trên Top-50K. Markov là thành phần chính; ALS và ưa thích nghệ sĩ không cải thiện kết quả.

**D1:** kết quả trên tập kiểm tra khi học thêm nhật ký validation, giữ nguyên tham số:

| | Chỉ học train | Học train + val (D1) |
| --- | --- | --- |
| A — NDCG@10 nhóm (580 / 646 truy vấn) | 0,0166 | 0,0200 |
| B — NDCG@10 nhóm (580 / 646 truy vấn) | 0,1699 | 0,2174 |

D1 còn bổ sung 66 người dùng có dữ liệu học, nên số truy vấn tăng từ 580 lên 646.

### 6.4 Gợi ý cập nhật theo từng bài trong phiên

Theo góp ý của giảng viên, gợi ý cần thay đổi ngay sau bài thứ 1, 2, 3… thay vì chờ đủ 3 bài, còn gợi ý đầu tiên dựa trên toàn bộ lịch sử. Ứng dụng dùng tham số A khi phiên chưa có bài nào và tham số B từ 1 bài trở đi, theo kiểu lai chuyển dịch (mục 4.3), không cần huấn luyện lại.

Kiểm tra trên tập validation, mô hình học trên train: với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí k+1…10, tức định nghĩa của B với tiền tố k, còn k = 0 là A. 516 truy vấn chung là những người dùng có cùng phiên được chọn cho mọi k.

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

**Tham số riêng cho từng độ dài phiên.** Nhóm thay đổi lần lượt 9 tham số của B, mỗi tham số 2–3 giá trị, ở k = 1, 2, 5 và giữ thay đổi tốt nhất; giá trị được chọn trên chính các truy vấn này nên mức tăng là cận trên lạc quan:

| k | NDCG@10 với B | Thay đổi tốt nhất | Sau thay đổi | Mức tăng | KTC 95% (bootstrap cặp) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,1786 | knn_w 1 → 2 | 0,1803 | +0,0017 | −0,0035 … 0,0063 |
| 2 | 0,2024 | N 3 → 1 | 0,2055 | +0,0031 | 0,0002 … 0,0063 |
| 5 | 0,2312 | lam 0,7 → 0,9 | 0,2322 | +0,0010 | −0,0022 … 0,0051 |

Mức tăng tối đa khoảng 1,5%, nằm trong phạm vi nhiễu, và mỗi độ dài phiên lại ưu tiên một tham số khác nhau, dấu hiệu của khớp nhiễu; do đó nhóm giữ một bộ tham số B cho mọi độ dài phiên từ 1 bài trở lên.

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

Độ mới = −log₂(số người nghe / số người dùng), trung bình 10 bài; đa dạng nghệ sĩ = số nghệ sĩ khác nhau / 10; ILD = 1 − cosine trung bình giữa các cặp vector ALS của bài; long tail = bài < 10 người nghe. Độ bất ngờ theo Ge et al. (2010), tức bài trúng không có trong danh sách MostPop, trùng với Precision vì MostPop gần như không trúng; nhóm thay bằng tỷ lệ trúng bài của nghệ sĩ mới (mục 6.8).

1. **Độ phổ biến của gợi ý gần với đáp án**: mô hình nhóm 2,69 / 2,47 so với đáp án 2,06; ALS gốc 4,08, MostPop 5,19.
2. **Bong bóng nghệ sĩ quen**: 100% gợi ý của mô hình nhóm thuộc nghệ sĩ người dùng đã nghe, khoảng 1,5–1,8 nghệ sĩ trong 10 bài, trong khi 36% (A) / 25% (B) đáp án là nghệ sĩ mới. Đây là exploration bias: tối ưu NDCG offline đẩy mô hình về phía nghệ sĩ quen, vì thành phần ưa thích nghệ sĩ có trọng số lớn (art_w = 4) trên log(aff + 10⁻⁵) khiến bài của nghệ sĩ chưa nghe bị trừ khoảng 46 điểm.

### 6.6 Long tail và hiệu chỉnh popularity bias

| Nhóm bài (số người nghe trong dữ liệu học) | 0 | 1 | 2–4 | 5–9 | ≥10 |
| --- | --- | --- | --- | --- | --- |
| A — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,009 |
| A — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,004 | 0,013 | 0,008 | 0,009 | 0,023 |
| B — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,007 |
| B — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,127 | 0,150 | 0,329 | 0,282 | 0,345 |
| B — tỷ lệ đáp án | 12,0% | 8,4% | 21,2% | 16,0% | 42,5% |

![Long tail](results/figures/longtail_AB.png)

ALS gốc chỉ trúng bài có ≥ 10 người nghe; mô hình nhóm trúng cả bài có 1–9 người nghe và một phần bài chưa ai nghe nhờ chấm điểm qua nghệ sĩ, với catalog coverage gần gấp đôi. Trừ điểm phổ biến (β) không cải thiện NDCG ở A và B vì tín hiệu nghệ sĩ và phiên đã đẩy bài ít người nghe lên.

Recall tự chuẩn hóa SNIPS (Yang et al., 2018): mỗi đáp án có trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ. γ = 0 là Recall thường; γ càng lớn thì trúng bài ít người nghe càng được tính nhiều.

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

Chia 646 người dùng của tập kiểm tra thành 3 nhóm bằng nhau theo số lượt nghe trước thời điểm gợi ý; ngưỡng khoảng 2.100 và 5.500 lượt.

| NDCG@10 (tập kiểm tra) | Ít nghe (1/3 dưới) | Trung bình | Nghe nhiều (1/3 trên) |
| --- | --- | --- | --- |
| A — Nhóm (ALS + D1–D5 + phiên) | 0,0071 | 0,0208 | 0,0320 |
| A — ALS gốc | 0,0040 | 0,0029 | 0,0039 |
| B — Nhóm (ALS + D1–D5 + phiên) | 0,2262 | 0,2195 | 0,2067 |
| B — ALS gốc | 0,0039 | 0,0009 | 0,0005 |

![Theo mức độ nghe](results/figures/l8_activity.png)

- **Đầu phiên (A):** người dùng nghe nhiều được gợi ý tốt hơn khoảng 4,5 lần so với người dùng ít nghe, do mô hình dựa vào lịch sử.
- **Giữa phiên (B):** khoảng cách gần như biến mất (0,226 / 0,220 / 0,207): vài bài trong phiên đủ bù cho lịch sử ít, thêm một lý do để cập nhật gợi ý ngay sau từng bài.

### 6.8 Chế độ khám phá: đường đánh đổi

Chế độ khám phá: tối đa **m** bài của nghệ sĩ người dùng đã biết; các vị trí còn lại là bài tốt nhất của từng nghệ sĩ mới, mỗi nghệ sĩ một bài, xếp theo cùng điểm của mô hình. m là tham số của ứng dụng theo kiểu lai kết hợp ở giao diện (mục 4.3), được chọn trên tập validation.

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

- **Chọn m = 2**: ở B giữ tỷ lệ trúng nghệ sĩ mới ở mức cao nhất, 1,0% như m = 0, mà vẫn giữ được 56% NDCG của chế độ chính xác; từ m = 3 tỷ lệ trúng nghệ sĩ mới giảm dần.
- **Offline gần như không đo được giá trị khám phá**: đánh đổi gần một nửa NDCG chỉ để trúng thêm khoảng 1% truy vấn, vì do exposure bias đáp án chỉ gồm bài người dùng tự tìm đến và rất khó trúng đúng từng bài của nghệ sĩ mới; vì vậy cần đánh giá online (mục 5.13).
- Hạn chế: độ mới của chế độ khám phá thấp hơn (5,3 so với 6,6 bit) vì với nghệ sĩ chưa nghe, điểm chủ yếu đến từ ALS vốn nghiêng về bài phổ biến.
- **Ứng dụng hiện dùng ba chế độ** (mục 6.11): mô hình chính (10 + 0), cân bằng (7 + 3) và khám phá (2 + 8). Bài khám phá đứng cuối danh sách và được chọn theo nghệ sĩ tương tự và thể loại thay cho điểm chính ở bảng trên, để giảm thiên hướng về bài phổ biến; NDCG gần như bằng nhau giữa hai cách chọn.

### 6.9 Nguyên nhân CF theo phiên vượt mô hình đa phương thức

1. Người dùng LastFM thường nghe album/playlist theo thứ tự; Markov và ItemKNN-phiên đếm trực tiếp quy luật này từ hàng trăm nghìn phiên.
2. Audio/lời bài hát mô tả bài *giống nhau*, không mô tả *thứ tự*; chính bài báo ghi nhận nội dung chỉ đưa NDCG@10 fine-tune từ 0,155 lên 0,158.
3. Mô hình chuỗi + LLM phải học vector cho từng bài; với hàng trăm nghìn bài ít người nghe, vector học kém (zero-shot NDCG@10 0,021–0,033). Phương pháp đếm không cần học vector.
4. Bài báo không so với baseline đơn giản như Markov, ItemKNN-phiên, trong khi các nghiên cứu so sánh (Ludewig & Jannach, 2018; Ferrari Dacrema et al., 2019) chỉ ra baseline đơn giản được tinh chỉnh tốt thường ngang hoặc hơn mạng nơ-ron trong gợi ý theo phiên.

Khác biệt về protocol so với bài báo: tập kiểm tra có 665 người dùng so với 638, tập validation 78 so với 60; bài báo không nêu vị trí cần đoán và tập ứng viên nên nhóm chạy cả hai phương án; Top-50K tính từ dữ liệu học thay vì toàn bộ nhật ký; Recall trên Top-50K thấp hơn bài báo vì khoảng 50% đáp án của tập kiểm tra nằm ngoài Top-50K.

### 6.10 Tác động hai mặt của bias

Giảng viên góp ý rằng dữ liệu có thể quá bias. Theo nhóm, mô hình học được bias và dự đoán đúng vẫn là điểm cộng, với điều kiện tách bạch được ba vấn đề sau.

1. **Quy luật nghe thật thì nên học.** Nghe theo album/playlist là hành vi thật; hệ gợi ý giữa phiên đoán được bài tiếp theo là có ích, và đây là lý do mô hình vượt bài báo ở C.
2. **Tuy nhiên, metric offline thưởng cho việc tái hiện bias**, nên điểm cao không có nghĩa người dùng được lợi tương ứng. Nhóm đo kết quả đến từ đâu: bài lặp hay bài mới (6.2), bài phổ biến hay long tail (6.6), người dùng nhiều hay ít lịch sử (6.7), nghệ sĩ quen hay mới (6.5).
3. **Cái giá cần chỉ ra:** bong bóng nghệ sĩ quen (100% nghệ sĩ quen). Nhóm không sửa mô hình chính, để giữ kết quả đã chốt, mà đưa ra chế độ khám phá có đường đánh đổi đo được, và để người dùng thật quyết định thông qua thử nghiệm với người dùng.

### 6.11 v2 và người dùng mới

NDCG@10 trên tập kiểm tra, khoảng tin cậy 95% bootstrap theo truy vấn với mỗi người dùng một truy vấn; chênh lệch là v2 − v1 trên cùng truy vấn:

| Tình huống | Truy vấn | v1 | v2 | Chênh lệch [KTC 95%] | Có ý nghĩa | Số nghệ sĩ trong top-10 (v1 → v2) | Bài của nghệ sĩ chưa biết (v1 → v2) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 646 | 0,0200 | 0,0198 | −0,0001 [−0,0008; 0,0005] | không | 1,76 → 1,94 | 0% → 0% |
| B — giữa phiên, có lịch sử | 646 | 0,2174 | 0,2238 | 0,0064 [0,0027; 0,0104] | có | 1,48 → 1,49 | 0% → 0% |
| Acold — người mới, đầu phiên | 646 | 0,0035 | 0,0049 | 0,0015 [−0,0016; 0,0057] | không | 1,95 → 3,66 | 0% → 56% |
| Bcold — người mới, giữa phiên | 646 | 0,2169 | 0,2223 | 0,0055 [0,0014; 0,0096] | có | 1,48 → 1,50 | 0% → 1% |

- *Người dùng có lịch sử:* validation chọn β = 0 và gen_w = 0; B tăng có ý nghĩa nhờ hạ trọng số Markov mk_w từ 1 xuống 0,5 khi chọn đồng thời, không nhờ tín hiệu Deezer, nên với nhóm này v2 thực chất là v1 với trọng số chọn lại.
- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa ở cả validation và tập kiểm tra; v2 thắng ở cả 12 cách chọn seed.
- *Acold:* độ chính xác tăng không có ý nghĩa vì đáp án rất thưa, chỉ khoảng 1% truy vấn có bài trúng, nhưng khoảng một nửa số bài thuộc nghệ sĩ người dùng chưa chọn thay vì gần như 0%, đúng mục đích chính của v2 cho người mới.

**Trúng bài của nghệ sĩ mới.** Đo bổ sung trên tập kiểm tra với tham số đã chốt, chỉ tính đáp án là bài của nghệ sĩ người dùng chưa chọn hoặc chưa nghe và không có trong phiên:

| Tình huống | Truy vấn có đáp án như vậy | Đáp án như vậy | Trúng (v1 → v2) | Recall@10 trên các đáp án này (v1 → v2) | Truy vấn trúng ít nhất 1 (v1 → v2) |
| --- | --- | --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 348 | 1.628 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |
| B — giữa phiên, có lịch sử | 261 | 732 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |
| Acold — người mới, đầu phiên | 624 | 3.442 | 0 → 8 | 0,00% → 0,23% | 0,0% → 1,3% |
| Bcold — người mới, giữa phiên | 425 | 1.430 | 0 → 0 | 0,00% → 0,00% | 0,0% → 0,0% |

v1 không bao giờ trúng bài của nghệ sĩ lạ. Chỉ ở Acold, nơi validation chọn β = 4, v2 trúng 8 truy vấn so với 0 (kiểm định dấu, p ≈ 0,008): con số rất nhỏ nhưng là bằng chứng offline trực tiếp rằng thành phần nghệ sĩ tương tự tìm ra được nghệ sĩ mới đúng gu.

**Độ vững theo cách chọn seed**, NDCG@10 trên validation với tham số đã chốt:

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

v2 thắng v1 ở 8/12 cách với Acold, 12/12 cách với Bcold. Với Acold, v2 thắng khi seed là nghệ sĩ nghe nhiều nhất như người dùng thực chọn, còn với seed ngẫu nhiên thì ngang nhau.

**Người mới theo số bài đã nghe trong phiên**, trên 516 truy vấn validation có đủ 5 bài, cùng truy vấn cho mọi dòng:

| Mô hình | 0 bài | 1 bài | 2 bài | 3 bài | 4 bài | 5 bài |
| --- | --- | --- | --- | --- | --- | --- |
| Người mới, v2 (Acold khi 0 bài, Bcold từ 1 bài) | 0,005 | 0,182 | 0,209 | 0,219 | 0,225 | 0,230 |
| Người mới, v1 (tham số A / B) | 0,004 | 0,175 | 0,201 | 0,213 | 0,221 | 0,230 |
| Người mới, luôn tham số Acold | 0,005 | 0,006 | 0,007 | 0,012 | 0,027 | 0,055 |
| Có lịch sử (mục 6.4, quy tắc của ứng dụng) | 0,022 | 0,178 | 0,202 | 0,214 | 0,221 | 0,234 |

Chỉ sau một bài, kết quả cho người mới đã gần bằng người có lịch sử: dữ liệu phiên quan trọng hơn lịch sử dài. Khi chưa nghe bài nào, kết quả thấp hơn nhiều; đây là trường hợp biểu mẫu và v2 phát huy tác dụng.

![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)

#### Ba chế độ gợi ý

Với người dùng có lịch sử, validation chọn β = 0 nên danh sách chính gần như không có nghệ sĩ mới, còn tăng β thì khó điều khiển và tốn nhiều độ chính xác: ở A, β = 1 mất 24% NDCG mà chỉ 13% bài thuộc nghệ sĩ mới. Vì vậy ứng dụng dành d vị trí cuối của 10 bài cho nghệ sĩ người dùng chưa biết, mỗi nghệ sĩ 1 bài, xếp theo nghệ sĩ tương tự và thể loại với tham số Acold, tạo ba chế độ: *mô hình chính* d = 0, *cân bằng* 7 + 3 mặc định và *khám phá* 2 + 8. Các tham số đã khóa không đổi; số liệu đo trên validation.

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

Mỗi vị trí dành cho nghệ sĩ mới tốn khoảng 2–3% NDCG; chế độ 7 + 3 tốn khoảng 6–7% ở mọi tình huống và nâng số nghệ sĩ khác nhau trong top-10 từ khoảng 1,5–2 lên khoảng 4,5. Số lần trúng bài của nghệ sĩ mới gần như không đổi vì đáp án offline là những gì người dùng tự tìm ra năm 2009; lợi ích của khám phá không đo được offline (exposure bias, L8) mà được đo bằng thử nghiệm với người dùng (mục 5.13).

**Chọn nghệ sĩ mới theo nghệ sĩ tương tự hay theo điểm mô hình chính**, ở chế độ 2 + 8 trên validation:

| Tình huống | NDCG@10 (tương tự / mô hình chính) | Truy vấn trúng bài nghệ sĩ mới | log độ phổ biến trung bình của bài gợi ý |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0,0120 / 0,0126 | 1 / 5 (trên 311) | 3,52 / 4,59 |
| B — giữa phiên, có lịch sử | 0,1254 / 0,1227 | 1 / 8 (trên 234) | 2,84 / 4,21 |

Độ chính xác như nhau. Điểm mô hình chính, chủ yếu từ ALS, chọn nghệ sĩ mới phổ biến gấp khoảng 3–4 lần và trúng nhiều hơn một chút, với số đếm nhỏ và đáp án offline vốn thiên về bài phổ biến. Nhóm chọn nghệ sĩ tương tự vì sát gu, theo hướng long tail và giải thích được: "X giống Y, nghệ sĩ bạn đang nghe"; cách còn lại là tùy chọn của hệ thống.


## 7. Hệ thống thử nghiệm

### 7.1 Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

Hệ thống chạy trên một máy tính, không triển khai lên máy chủ. Giao diện lập trình (API) được đặc tả cố định từ
đầu; một máy chủ giả dùng dữ liệu thật và gợi ý bằng luật đơn giản cho phép phát triển giao diện song song với
mô hình.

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
ký hiển thị để phân tích ở mục 5.13. Ứng dụng không lưu tệp nhạc; nhạc được phát trực tiếp từ máy chủ Deezer.

### 7.3 Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm benchmark
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
```

Lệnh chạy giao diện web được mô tả trong `frontend/README`.

### 7.4 Minh họa

Khi người dùng nghe *Karma Police* (Radiohead) trong phiên, gợi ý đứng đầu do API trả về là *Fitter Happier*
với lý do "Thường được nghe ngay sau “Karma Police” (173 lần)", đúng bài kế tiếp trong album *OK Computer*:
hệ thống học được thói quen nghe theo album (mục 2.4).

### 7.5 Kho bài mới, danh sách bài mới phát hành và nghe thử

**Kho bài mới** thu thập từ Deezer ngày 07/12/2026 gồm 127.694 bài của 10.716 nghệ sĩ, 98,8% nghe thử được.

| Vùng | Bài | Nghệ sĩ | Phổ biến (head) | Vừa (mid) | Ít người biết (tail) |
| --- | --- | --- | --- | --- | --- |
| Bài mới của nghệ sĩ kho cũ | 30.328 | 1.821 | — | — | — |
| Âu Mỹ | 67.617 | 6.615 | 8.602 | 26.378 | 32.637 |
| K-pop | 10.757 | 1.244 | 900 | 2.201 | 7.656 |
| V-pop | 2.177 | 247 | 235 | 403 | 1.539 |
| Quốc tế (không tiếng Anh) | 16.815 | 789 | 16.807 | 0 | 8 |

- **Nghệ sĩ gần đây:** có phát hành từ 2022 và ra mắt từ 2010; nghệ sĩ rất nổi tiếng ra mắt sớm hơn vẫn được giữ nhưng chỉ lấy bài từ 2015. Bỏ bản remaster, live, deluxe, tuyển tập.
- **Ba tầng độ nổi tiếng** theo số fan Deezer, ngưỡng riêng cho từng vùng, thấp nhất ở V-pop vì nghệ sĩ Việt ít fan trên Deezer (Âu Mỹ: ≥300k / 20k–300k / 1k–20k; K-pop: ≥200k / 10k–200k / dưới 10k; V-pop: ≥5k / 1k–5k / trên 20 fan); tỉ lệ bài 40/35/25% để có cả nghệ sĩ ít người biết.
- **Nhạc không tiếng Anh** như Pháp, Latin, Brazil gộp thành vùng "quốc tế", tối đa khoảng 10% kho, chỉ lấy tầng phổ biến. Ngôn ngữ được nhận diện bằng luật trên tên bài, album và thể loại Deezer; luật ban đầu gán sai vùng khoảng một nửa số bài "K-pop" và "Âu Mỹ", sau khi sửa, 39 nghìn bài bị loại.
- **Lệch của kho mới:** Deezer phổ biến ở Pháp nên độ nổi tiếng lệch về nhạc Pháp; V-pop ít bài do nghệ sĩ Việt ít dùng Deezer. Kho mới chỉ dùng cho thử nghiệm online, không vào số liệu offline.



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

Danh sách đầy đủ phiên bản nằm trong `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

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
| Không có dữ liệu để làm lọc cộng tác | Dữ liệu bảng xếp hạng tự thu thập không có lịch sử nghe theo người dùng | Chuyển sang bộ MMMR-Data-LLM (nhật ký LastFM-1K), kiểm tra MD5 với bản trên Zenodo |
| ALS gốc đạt điểm rất thấp (NDCG@10 validation 0,0065) | Chỉ bài mới, chia theo thời gian, 383 nghìn bài, 18% đáp án chưa ai nghe | Chia ngẫu nhiên cho Recall@10 0,21, đúng mức thường gặp, xác nhận cài đặt đúng; lưới ALS 35 cấu hình chỉ đạt 0,0068, ALS đã chạm trần; chuyển sang khai thác dữ liệu phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Lịch sử, độ phổ biến, đồng xuất hiện, giờ địa phương đều có thể dùng nhầm dữ liệu sau thời điểm gợi ý | Cố định protocol trước khi chạy mô hình; 68 kiểm thử tự động; tập kiểm tra chỉ được chấm một lần, chương trình từ chối chấm lại |
| Bài báo gốc không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Báo cáo đủ 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Kết quả C ở lần chạy thử đầu bị thổi phồng | Đáp án ngoài Top-50K bị bỏ nhầm thay vì tính là trượt | Sửa trước khi chấm trên tập kiểm tra |
| Lỗi giá trị mặc định của ngữ cảnh trong cách tính nhanh của C | N = 1 thay vì N = 0 | Phát hiện nhờ đối chiếu với ablation tuần tự (Phụ lục A.3); sửa trước khi chấm trên tập kiểm tra |
| Chấm 379.170 truy vấn C quá lâu | Mỗi truy vấn cần điểm cho toàn kho | Tính hạng chính xác từ ma trận thưa và tìm kiếm nhị phân trên độ phổ biến; kiểm thử tự động xác nhận khớp tuyệt đối với cách tính đầy đủ |
| Số đo giờ nghe (D5) bị thổi phồng | Chia ngẫu nhiên theo lượt nên so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự thêm thành phần | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Thêm vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Không có múi giờ của người dùng | Nhật ký chỉ có giờ UTC | Ước lượng giờ địa phương từ giờ ít nghe nhất, giả định là 5 giờ sáng |
| Dữ liệu có thể bị bias mạnh | Popularity bias, nghe theo album, nghe lại | Đo 5 loại bias của L8 trên dữ liệu và trên gợi ý; tách nguồn điểm (mục 6.2, 6.5–6.7, 6.10) |
| Chỉ số bất ngờ không thêm thông tin | MostPop gần như không trúng nên "bất ngờ" trùng Precision | Thay bằng tỷ lệ trúng bài của nghệ sĩ mới |
| Chế độ khám phá ban đầu chỉ ra 2 bài | 500 bài điểm cao nhất đều của nghệ sĩ quen do thành phần nghệ sĩ rất nặng | Xếp hạng riêng nhóm nghệ sĩ mới, mỗi nghệ sĩ một bài |
| Điểm của ứng dụng lệch so với bộ chấm tới 10⁻³ | Nhân ma trận float32 theo lô và theo từng truy vấn cho kết quả khác nhau | So sánh theo từng truy vấn: lệch ≤ 3,8·10⁻⁶, top-10 trùng 40/40 |
| API trả lời chậm 2 giây trên Windows | `localhost` thử IPv6 trước, máy chủ chỉ nghe IPv4 | Máy chủ nghe cả IPv4 và IPv6: 0,03–0,08 giây |
| Người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt rất nặng nghệ sĩ chưa nghe | v2: nghệ sĩ tương tự và thể loại từ Deezer, tham số riêng cho người mới (mục 4.5, 6.11) |
| Kết quả v1 trên tập kiểm tra đã được biết trước khi xây dựng v2 | Chọn v2 theo tập kiểm tra sẽ làm sai lệch đánh giá | Chỉ chọn trên validation, mô phỏng người dùng mới trên chính truy vấn A/B, chấm trên tập kiểm tra một lần; báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc 2005–2009 | Dữ liệu là nhật ký Last.fm 2005–2009 | Kho bài mới từ Deezer: 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng, danh sách bài mới phát hành khi dùng bình thường (mục 4.6, 5.13, 7.5) |
| Kho mới gán sai vùng, khoảng một nửa ở "K-pop" và "Âu Mỹ" | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ trên tên bài/album và thể loại Deezer; gán lại toàn kho, bỏ 39 nghìn bài |
| Thứ hạng Deezer lệch về nhạc Pháp | Deezer phổ biến nhất ở Pháp | Danh sách đối chứng lấy theo số fan nghệ sĩ, lần lượt từng vùng |
| Thiếu bộ nhớ khi chạy song song nhiều lưới | Giới hạn bộ nhớ ảo của Windows | Chạy lần lượt từng tình huống |
| Phát triển giao diện và mô hình song song | Mô hình cần dữ liệu vài trăm MB, chỉ chạy được trên một máy | Đặc tả API cố định và máy chủ giả dùng dữ liệu thật |


## 10. Kết luận và hướng phát triển

### 10.1 Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Bổ sung nghệ sĩ, phiên, độ mới và giờ
   nghe vào Implicit ALS làm NDCG@10 trên tập kiểm tra tăng khoảng 6 lần ở đầu phiên (A) và khoảng 120 lần ở
   giữa phiên (B) so với ALS gốc. Theo protocol của bài báo (C), mô hình đếm đơn giản vượt mô hình LLM đa
   phương thức về NDCG@10 ở cả Top-50K lẫn toàn kho, và về Recall@10 chỉ khi xếp hạng trên toàn kho.
2. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít với người dùng nghe nhiều biến mất.
3. **Kết luận không đổi khi đánh giá rộng hơn theo bài giảng L8.** Mô hình đứng đầu ở mọi metric độ chính xác,
   kể cả sau hiệu chỉnh popularity bias bằng IPS; ở C, khi chỉ tính bài mới với người dùng, mô hình vẫn vượt
   bài báo.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album, một ưu điểm thực sự, nhưng tối ưu
   offline đẩy mô hình vào bong bóng nghệ sĩ quen. Nhóm đo hiện tượng này, đưa ra chế độ khám phá với mức đánh
   đổi đo được và thiết kế đánh giá online cho phần offline không đo được.
5. **Tri thức nội dung giúp ở nơi thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại (v2) không giúp người dùng có
   lịch sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Thử nghiệm với người dùng xác nhận giới hạn về độ cũ của dữ liệu, nhưng chưa phân định được mô hình chính
   và nghệ sĩ mới.** Trong 43 người thử (mục 5.13), ở 18 người có sở thích nằm trong kho cũ, bài của mô hình
   chính được ♥ 61%, bài nghệ sĩ mới 54%, chênh lệch chưa đủ bằng chứng theo quy tắc H1 chốt trước. Bài hiện
   nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở người không có nghệ sĩ nào trong kho, và khoảng
   9 điểm, không có ý nghĩa thống kê, ở người có. Người thử nghe vài giây rồi chấm nên lượt ♥ thiên về bài
   quen; giá trị của khám phá cần được đo trong thời gian dài hơn.

### 10.2 Giới hạn

- A/B chỉ có một truy vấn mỗi người dùng, khoảng 650 truy vấn, nên khoảng tin cậy rộng; gợi ý đầu phiên vẫn
  khó với HitRate khoảng 4%.
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt về số người dùng và Top-50K tính từ dữ liệu học.
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có nhật ký hiển thị.
- Đánh giá offline không đo được giá trị của khám phá; thử nghiệm online chỉ cho tín hiệu sơ bộ: 43 người,
  18 người cho H1, không có nhóm đối chứng dùng riêng từng chế độ, chỉ một lần thử.
- Bài nghệ sĩ mới chọn theo nghệ sĩ tương tự và thể loại Deezer gần như không trúng đáp án offline (mục 6.11);
  giá trị thật của chúng chỉ đo được online.
- v2 được xây dựng sau khi v1 đã được chấm trên tập kiểm tra; tham số v2 chỉ chọn trên validation và chấm một
  lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009; rò rỉ này
  nhỏ vì không chứa lượt nghe của 1.000 người dùng Last.fm.
- Người dùng mới chỉ là mô phỏng với seed lấy từ lịch sử bị giấu; người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp, ít V-pop và chỉ đánh giá được online.

### 10.3 Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen của người dùng
   (calibrated recommendation) và học dần vector bài mới từ lượt nghe online bằng fold-in phía bài.
2. **Mô hình chuỗi** SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; trọng số
   chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** gồm audio và lời bài hát cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật, dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Khắc phục các vấn đề người thử nêu trong phiếu khảo sát:**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc chống lặp so theo mã bài, nên cùng một bài
     mang mã khác ở bản phát hành khác hoặc ở kho kia có thể lọt lại. Cần so thêm theo nghệ sĩ và tên bài đã
     chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiển thị.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ. Cần dùng ⊘ làm phản hồi âm ở mức nghệ sĩ, giảm điểm sau một hoặc hai
     lần ⊘, và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.


## Phụ lục A. Quy trình chọn tham số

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

### A.2 Vòng 1: tham số ALS gốc

Grid search đầy đủ trên lưới factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} = 18 cấu hình ALS, cùng 4 cấu hình BPR và MostPop; mỗi cấu hình học một lần trên train, chấm trên validation của A và B và được chọn theo NDCG@10 riêng cho từng kịch bản.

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

**Kết quả vòng 1:** A chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0065); B chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0039), nên hai kịch bản dùng chung một ALS gốc. Reg 0,01 và 0,1 cho kết quả gần như trùng nhau vì độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều.

![Vòng 1: tham số ALS gốc](results/figures/select_step5.png)

### A.3 Vòng 2: thêm từng nguồn dữ liệu

Grid search tuần tự: mỗi dòng là một giai đoạn, thử mọi giá trị của thành phần đó với tham số các giai đoạn trước giữ nguyên và chọn giá trị có NDCG@10 validation cao nhất. Giá trị 0 đứng đầu lưới, khi hòa điểm giữ giá trị đứng trước, nên thành phần không có ích tự tắt.

#### Kịch bản A

596 truy vấn validation.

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

#### Kịch bản B

595 truy vấn validation.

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

#### Kịch bản C

3662 truy vấn validation.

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

Biểu đồ NDCG@10 sau từng giai đoạn được trình bày ở mục 6.3.

### A.4 Vòng 3: tinh chỉnh đồng thời

Ablation tuần tự phụ thuộc thứ tự thêm thành phần; chẳng hạn ở C, ItemKNN được chốt trọng số 30 trước khi có Markov. Vòng 3 là grid search đầy đủ các trọng số chính quanh kết quả vòng 2, các tham số khác giữ nguyên.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

Điểm tổng là tổng có trọng số nên nhân mọi trọng số với cùng một hằng số cho đúng cùng thứ hạng; chỉ tỷ lệ giữa các trọng số có ý nghĩa, và trọng số ở biên lưới không nhất thiết cho thấy lưới quá hẹp. Ở A, các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) cùng tỷ lệ 10:1 đều cho NDCG@10 ≈ 0,0240 trên bản đồ nhiệt bên dưới. Trọng số Markov = 0 ở A là biên tắt tự nhiên vì khi mở phiên chưa có bài vừa nghe.

#### Kịch bản A

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

#### Kịch bản B

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

#### Kịch bản C

100 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

### A.5 Bộ tham số cuối cùng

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

### A.6 Độ nhạy theo số chiều ALS

Phân tích bổ sung này chạy sau khi chấm tập kiểm tra, chỉ trên validation, và không thay đổi kết quả chính thức; mọi trọng số đã chốt giữ nguyên, chỉ factors của ALS thay đổi.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

### A.7 Hạn chế của cách chọn

- Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; với tham số chọn ở biên lưới, đánh dấu ở vòng 3, mở rộng lưới có thể cho giá trị tốt hơn.
- Vòng 2 là tìm kiếm tuần tự nên phụ thuộc thứ tự thêm thành phần; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, còn τ, N, λ, γ được giữ từ vòng 2.
- Validation ở A/B chỉ có khoảng 600 truy vấn; nhiều tổ hợp cách tốt nhất dưới 2% nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.

## Phụ lục B. Tham số đã chốt và cách chạy lại

- **A:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 2, "art_prefix": 0, "als_w": 0.4, "cfart_w": 0, "knn_w": 3, "mk_w": 0, "gamma": 0.2, "pop_w": 0}`
- **B:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 5, "als_w": 0.1, "cfart_w": 0, "knn_w": 1, "mk_w": 1, "gamma": 0.1, "pop_w": 0}`
- **C:** `{"N": 0, "knn_w": 3, "mk_w": 10, "rep_w": 0.1, "art_w": 0, "art_prefix": 0, "als_w": 0, "pop_w": 0}`

ALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42, chọn ở vòng 1 (Phụ lục A.2) với NDCG@10 trên validation A 0,0065, B 0,0039.

```
.venv\Scripts\python -m pytest scripts/tests -q
.venv\Scripts\python -m scripts.run_experiments step5
.venv\Scripts\python -m scripts.run_experiments step6 A B C
.venv\Scripts\python -m scripts.run_experiments step7_tune A B C
.venv\Scripts\python -m scripts.run_experiments step7_test A B C   # chỉ chạy một lần
.venv\Scripts\python -m scripts.build_report
```
