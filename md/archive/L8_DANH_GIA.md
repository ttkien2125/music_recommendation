# Đánh giá offline, online và phân tích bias (theo bài giảng L8)

> Bản nháp chương báo cáo, viết 05/12/2026. Sẽ ghép vào REPORT.md khi tái cấu trúc theo dàn ý L0.
> Mọi số liệu sinh bằng script trong repo. Các số trên **test** là chạy lại mô hình đã chốt tham số
> từ 19/11, **chỉ đo thêm, không chọn lại tham số** (quyết định 05/12, 1a). Script kiểm tra trước rằng
> NDCG@10 của lần chạy lại trùng hoàn toàn với kết quả chấm test 19/11. Các phân tích dùng để chọn
> (núm explore, độ dài phiên) chỉ chạy trên **validation**.

| Script | Kết quả |
|---|---|
| `scripts/l8_eval.py ab` | `md/results/l8_eval_ab.json`, `figures/l8_beyond_accuracy.png`, `l8_activity.png`, `l8_ips.png` |
| `scripts/l8_eval.py c` | `md/results/l8_eval_c.json`, `figures/l8_c_by_kind.png` |
| `scripts/l8_eval.py data` | `md/results/l8_eval_data.json` |
| `scripts/session_curve.py` (+ `sens`) | `md/results/session_curve*.json`, `figures/session_curve.png` |
| `scripts/explore_curve.py` | `md/results/explore_curve.json`, `figures/explore_curve.png` |
| `scripts/app/interleave_report.py` | `md/results/online_interleave.json` (sau khi chạy thử nghiệm online) |

## 1. Thiết kế đánh giá offline đối chiếu với L8

| Khuyến nghị của L8 | Nhóm đã làm |
|---|---|
| Chia theo thời gian, không chia ngẫu nhiên | Mốc T1, T2 theo phân vị thời gian (70%, 85%); dữ liệu học luôn trước thời điểm gợi ý (test tự động) |
| Loại bài trong tập huấn luyện khỏi danh sách | Loại mọi bài user đã nghe trước thời điểm gợi ý; đáp án chỉ gồm bài mới |
| Tập ứng viên | A/B: toàn bộ 382.727 bài. C: Top-50K và toàn bộ, như bài báo |
| Nhiều metric độ chính xác | Precision, Recall, MAP, NDCG, MRR, HitRate @10 (mục 2) |
| Ngoài độ chính xác | Độ mới, đa dạng, bất ngờ, độ phủ, độ phổ biến, tỉ lệ nghệ sĩ quen (mục 3) |
| Bias và metric hiệu chỉnh | 5 loại bias của L8 đo trên dữ liệu và trên gợi ý; Recall hiệu chỉnh IPS (mục 4–5) |
| Không chỉ nhìn trung bình | Kết quả theo nhóm user (mức độ nghe), theo nhóm bài (long tail), theo loại đáp án (C) |
| Khoảng tin cậy | Bootstrap theo user (mỗi user một truy vấn) |
| Online: A/B, bandit, interleaving | Thiết kế và thử nghiệm interleaving quy mô nhỏ (mục 7) |

## 2. Độ chính xác (test, học trên train + validation)

Kịch bản A (646 truy vấn, đầu phiên) và B (646 truy vấn, sau 3 bài đầu phiên). K = 10.

| Mô hình | Precision | Recall | MAP | NDCG | MRR | Hit |
|---|---|---|---|---|---|---|
| **A** — MostPop | 0,0006 | 0,0013 | 0,0002 | 0,0008 | 0,0016 | 0,006 |
| A — ALS gốc | 0,0020 | 0,0058 | 0,0021 | 0,0036 | 0,0037 | 0,012 |
| A — ItemKNN-phiên | 0,0065 | 0,0201 | 0,0148 | 0,0176 | 0,0195 | 0,037 |
| A — Markov | 0,0014 | 0,0060 | 0,0043 | 0,0056 | 0,0084 | 0,012 |
| A — **Nhóm** | **0,0079** | **0,0225** | **0,0164** | **0,0200** | **0,0234** | **0,042** |
| **B** — MostPop | 0,0002 | 0,0003 | 0,0001 | 0,0002 | 0,0004 | 0,002 |
| B — ALS gốc | 0,0012 | 0,0036 | 0,0008 | 0,0018 | 0,0013 | 0,008 |
| B — ItemKNN-phiên | 0,0610 | 0,1217 | 0,0685 | 0,0923 | 0,0875 | 0,204 |
| B — Markov | 0,0430 | 0,0799 | 0,0599 | 0,0937 | 0,1954 | 0,235 |
| B — **Nhóm** | **0,1207** | **0,2454** | **0,1777** | **0,2174** | **0,2543** | **0,345** |

- Mô hình nhóm đứng đầu ở **cả 6 metric** của cả hai kịch bản, nên kết luận không phụ thuộc việc chọn
  một metric duy nhất (L8, "pitfall: single metric").
- Markov ở B có MRR cao (0,195) nhưng Recall thấp: nó đoán rất đúng **bài kế tiếp** (thường là bài sau
  trong album) nhưng không phủ được các bài xa hơn trong phiên. Tổ hợp giữ được cả hai.

## 3. Ngoài độ chính xác

![Ngoài độ chính xác](results/figures/l8_beyond_accuracy.png)

| Mô hình (test) | Độ mới (bit) | Đa dạng nghệ sĩ | ILD (ALS) | Tỉ lệ nghệ sĩ quen | Bài long tail | log độ phổ biến | Độ phủ catalog |
|---|---|---|---|---|---|---|---|
| A — MostPop | 2,19 | 0,83 | 0,47 | 0,40 | 0,00 | 5,19 | 0,02% |
| A — ALS gốc | 3,81 | 0,63 | 0,60 | 0,80 | 0,01 | 4,08 | 0,88% |
| A — ItemKNN-phiên | 7,30 | 0,45 | 0,62 | 0,72 | 0,66 | 1,95 | 1,56% |
| A — Markov | 4,11 | 0,76 | 0,72 | 0,44 | 0,17 | 3,92 | 0,89% |
| A — **Nhóm** | 6,02 | **0,18** | 0,50 | **1,00** | 0,41 | 2,69 | 1,49% |
| A — *đáp án thật* | | | | *0,64* | *0,58* | *2,06* | |
| B — **Nhóm** | 6,35 | **0,15** | 0,47 | **1,00** | 0,47 | 2,47 | 1,57% |
| B — *đáp án thật* | | | | *0,75* | *0,57* | *2,09* | |

Định nghĩa:

- **Độ mới**: −log₂(số người nghe / số user), trung bình trên 10 bài.
- **Đa dạng nghệ sĩ**: số nghệ sĩ khác nhau / 10.
- **ILD**: 1 − cosine trung bình giữa các cặp bài, tính trên vector ALS.
- **Bài long tail**: bài có < 10 người nghe trong dữ liệu học.
- **Bất ngờ** (Ge et al. 2010): bài trúng mà không có trong danh sách MostPop. Ở dữ liệu này MostPop
  gần như không trúng bài nào, nên chỉ số này trùng với Precision và không thêm thông tin. Nhóm báo cáo
  thay bằng "trúng bài của nghệ sĩ mới" ở mục 5.

Nhận xét:

1. **Độ phổ biến của gợi ý gần với đáp án.** Mô hình nhóm gợi ý bài có độ phổ biến (2,5–2,7) gần độ
   phổ biến của đáp án thật (2,1). ALS gốc gợi ý bài phổ biến hơn nhiều (4,1), MostPop càng lệch (5,2).
   41–47% gợi ý là bài long tail, so với 57–58% của đáp án.
2. **Gợi ý toàn nghệ sĩ quen.** 100% bài gợi ý của mô hình nhóm thuộc nghệ sĩ user đã nghe, trung bình
   chỉ khoảng 1,5–1,8 nghệ sĩ trong 10 bài. Trong khi đó 36% (A) và 25% (B) bài đáp án là của nghệ sĩ
   mới. Đây là **exploration bias / bong bóng lọc**: tối ưu NDCG offline đã đẩy mô hình về phía nghệ sĩ
   quen. Nguyên nhân: thành phần ưa thích nghệ sĩ có trọng số lớn (art_w = 4) trên log(aff + 10⁻⁵), nên
   một bài của nghệ sĩ chưa nghe bị trừ khoảng 46 điểm.

## 4. Bias trong dữ liệu (5 loại của L8 và hai loại bổ sung)

Số liệu tính trên toàn bộ log (`l8_eval_data.json`). Cột cuối trả lời câu hỏi của nhóm: *học được bias
có phải điểm cộng không?*

| Loại bias (L8) | Bằng chứng trong dữ liệu | Ảnh hưởng tới mô hình và đánh giá | Cách nhóm xử lý |
|---|---|---|---|
| **Popularity** | 10% số bài chiếm 54,4% lượt nghe (1% chiếm 18,2%); Gini 0,64; 39,7% số bài chỉ 1 người nghe, 90,4% dưới 10 người | MostPop và ALS gốc kéo về bài phổ biến nên gần như không trúng bài mới | Đánh giá theo nhóm long tail (REPORT §7.4); Recall hiệu chỉnh IPS (mục 4.1); thử trừ điểm phổ biến (β) — không giúp |
| **Exposure** | Log chỉ có bài user đã nghe; không có log bài được hiển thị, không có phản hồi âm. Không nghe ≠ không thích | Metric offline coi mọi bài chưa nghe là sai, nên đánh giá thấp bài tốt mà user chưa gặp | IPS với độ phổ biến làm xấp xỉ xác suất được thấy (giả định); thử nghiệm online có like/dislike |
| **Position** (thứ tự) | 51,7% bài nghe liền nhau cùng nghệ sĩ. Với bài có ≥ 20 lượt chuyển tiếp, bài kế tiếp phổ biến nhất chiếm trung bình 35,7%. Chuyển tiếp nhiều nhất là Radiohead *Nude* → *Weird Fishes/Arpeggi* (426 lần), đúng thứ tự album *In Rainbows* | Markov và ItemKNN-phiên học được thứ tự album, là nguồn chính của điểm B và C. Trong app có thể trông "hiển nhiên" (gợi ý bài kế tiếp của album) | Giữ lại vì đây là quy luật nghe thật (xem 4.2); C tách đáp án lặp và mới (mục 4.3); interleaving xử lý thiên lệch vị trí trong danh sách hiển thị |
| **Feedback loop** | Dữ liệu 2005–2009 thu thập khi Last.fm đã có radio và gợi ý riêng; một phần lượt nghe do hệ thống cũ đề xuất | Mô hình có thể học lại gu của hệ thống cũ. Nếu triển khai và học lại từ phản hồi app, bong bóng nghệ sĩ quen sẽ tự khuếch đại | Chia theo thời gian, không học lại từ đầu ra của chính mô hình; chế độ khám phá; phản hồi app chỉ dùng để đánh giá, không đưa vào huấn luyện |
| **Exploration** | Đáp án có 25–36% bài của nghệ sĩ mới | Mô hình nhóm: 100% nghệ sĩ quen, không bao giờ trúng bài của nghệ sĩ mới | Chế độ khám phá trong app, với đường đánh đổi (mục 6) và thử nghiệm online |
| *User selection / mức độ hoạt động* | 10% user chiếm 32,2% lượt nghe; 50% user ít nghe nhất chỉ chiếm 17,1% | Nếu chấm theo lượt nghe, user nghe nhiều sẽ chi phối kết quả | Mỗi user đúng một truy vấn; báo cáo theo nhóm mức độ nghe (mục 4.4) |
| *Thời gian* | Lượt nghe dồn vào 2006–2008 (82%); T1/T2 rơi vào Chủ nhật làm lệch tỉ lệ cuối tuần giữa validation và test | Thói quen 2009 có thể khác dữ liệu học; ảnh hưởng tham số D5 | D1 (học lại trên train + validation trước khi chấm test); nêu trong giới hạn |

Ngoài ra, **60% lượt nghe là nghe lại bài đã nghe** (repeat). A/B chỉ chấm bài mới nên không bị phần này
thổi phồng; C (protocol bài báo) có tính bài lặp, xem 4.3.

### 4.1 Recall hiệu chỉnh IPS

Recall tự chuẩn hoá (SNIPS, Yang et al. 2018): mỗi đáp án có trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ.
γ = 0 là Recall thường; γ càng lớn thì một bài trúng ít người nghe được tính càng nhiều.

![IPS](results/figures/l8_ips.png)

| Recall@10 (test) | γ = 0 | 0,5 | 1 | Giảm khi γ = 1 |
|---|---|---|---|---|
| A — Nhóm | 0,0225 | 0,0202 | 0,0188 | −16% |
| A — ItemKNN-phiên | 0,0201 | 0,0175 | 0,0159 | −21% |
| A — ALS gốc | 0,0058 | 0,0047 | 0,0042 | −28% |
| B — Nhóm | 0,2454 | 0,2328 | 0,2223 | −9% |
| B — ItemKNN-phiên | 0,1217 | 0,1162 | 0,1117 | −8% |
| B — ALS gốc | 0,0036 | 0,0025 | 0,0020 | −44% |

- Thứ hạng các mô hình **không đổi với mọi γ**, nên kết luận "mô hình nhóm tốt nhất" không phải do
  popularity bias của metric.
- ALS gốc mất nhiều nhất: phần ít ỏi nó trúng chủ yếu là bài phổ biến.
- Giới hạn: không có log hiển thị nên pᵢ chỉ là xấp xỉ theo độ phổ biến. Đây là giả định, không phải
  xác suất thật.

### 4.2 Học được bias có phải điểm cộng không?

Có, với điều kiện tách bạch được ba việc:

1. **Quy luật nghe thật thì nên học.** Nghe theo album hoặc playlist là hành vi thật của người dùng. Một
   hệ gợi ý giữa phiên đoán được bài tiếp theo là có ích, và đó là lý do mô hình nhóm vượt bài báo ở C.
2. **Nhưng metric offline thưởng cho việc tái hiện bias.** Điểm cao không có nghĩa là người dùng được
   lợi bằng đó. Vì vậy nhóm đo phần điểm đến từ đâu: bài lặp hay bài mới (4.3), nghệ sĩ quen hay mới
   (mục 3), bài phổ biến hay long tail (IPS, §7.4).
3. **Cái giá phải nêu.** Bong bóng nghệ sĩ quen (100% nghệ sĩ quen). Nhóm không sửa mô hình chính (để
   không đổi kết quả đã chốt) mà đưa ra **chế độ khám phá** có đường đánh đổi đo được, và để người dùng
   thật quyết định qua thử nghiệm online.

### 4.3 Kịch bản C: đáp án lặp và đáp án mới

Protocol của bài báo (C) đoán **bài thứ 10 của phiên**, kể cả khi đó là bài user đã nghe. 60% lượt
nghe trong log là nghe lại, nên câu hỏi là: điểm C cao có phải chỉ vì đoán lại bài cũ không? Nhóm tách
42.130 truy vấn test (biến thể "last") theo loại đáp án. Nhóm "lặp trong phiên" rỗng vì phiên trong bộ
dữ liệu không có bài trùng.

![C theo loại đáp án](results/figures/l8_c_by_kind.png)

| NDCG@10 (test) | Tất cả | Lặp lại bài nghe ở phiên trước (63%) | Bài mới với user (37%) |
|---|---|---|---|
| Top-50K — ItemKNN-phiên | 0,104 | 0,111 | 0,094 |
| Top-50K — Markov | 0,174 | 0,183 | 0,159 |
| Top-50K — **Nhóm** | **0,184** | **0,194** | **0,167** |
| Toàn bộ catalog — **Nhóm** | **0,298** | **0,309** | **0,280** |
| *Bài báo (fine-tune + nội dung, Top-50K)* | *0,158* | | |

- Bài lặp dễ hơn một chút. Nhưng **chỉ tính bài mới, mô hình nhóm vẫn đạt 0,167 (Top-50K), cao hơn
  0,158 của bài báo** (con số của bài báo tính trên mọi đáp án, gồm cả bài lặp). Lợi thế ở C không đến
  từ việc đoán lại bài đã nghe.
- Thứ tự các mô hình giống nhau ở cả hai loại đáp án.

### 4.4 Theo mức độ hoạt động của user

![Theo mức độ nghe](results/figures/l8_activity.png)

Chia 646 user test thành 3 nhóm bằng nhau theo số lượt nghe trước thời điểm gợi ý (ngưỡng khoảng
2.100 và 5.500 lượt).

| NDCG@10 (test) | Ít nghe | Trung bình | Nghe nhiều |
|---|---|---|---|
| A — Nhóm | 0,0071 | 0,0208 | 0,0320 |
| A — ALS gốc | 0,0040 | 0,0029 | 0,0039 |
| B — Nhóm | 0,2262 | 0,2195 | 0,2067 |
| B — ALS gốc | 0,0039 | 0,0009 | 0,0005 |

- **Đầu phiên (A)**: user nghe nhiều được gợi ý tốt hơn khoảng 4,5 lần so với user ít nghe. Mô hình dựa
  vào lịch sử, nên ai có nhiều lịch sử thì lợi hơn.
- **Giữa phiên (B)**: khoảng cách gần như biến mất (0,226 / 0,220 / 0,207). Vài bài trong phiên là tín
  hiệu đủ mạnh, kể cả với user ít lịch sử. Đây là lý lẽ cho việc cập nhật gợi ý ngay sau từng bài trong
  app (mục 5).

## 5. Gợi ý cập nhật theo từng bài trong phiên

Góp ý của cô (03/12): gợi ý nên đổi ngay sau bài 1, 2, 3… thay vì chờ đủ 3 bài; gợi ý đầu tiên dựa trên
toàn bộ lịch sử. App làm đúng như vậy với quy tắc: **0 bài → tham số A; từ 1 bài → tham số B**. Không cần
huấn luyện lại, chỉ thay đổi đầu vào của bộ chấm điểm.

Kiểm tra trên **validation** (học trên train). Với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí
k+1…10 (định nghĩa của B với tiền tố k; k = 0 là A). 516 truy vấn chung là user có cùng phiên được chọn
cho mọi k.

![Đường theo số bài đã nghe](results/figures/session_curve.png)

| Số bài đã nghe | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Quy tắc của app | 0,022 | 0,178 | 0,202 | 0,214 | 0,221 | 0,234 |
| Luôn tham số A | 0,022 | 0,024 | 0,027 | 0,027 | 0,029 | 0,030 |
| ALS gốc | 0,005 | 0,005 | 0,004 | 0,005 | 0,005 | 0,004 |
| Số đáp án trung bình | 6,4 | 5,8 | 5,2 | 4,6 | 4,0 | 3,4 |

- **Bài đầu tiên của phiên đã tăng NDCG khoảng 8 lần** (0,022 → 0,178). Các bài sau tăng thêm đều nhưng
  ít dần. Nếu chờ đủ 3 bài thì bỏ phí phần lớn cải thiện ở bài 1 và 2.
- Tham số B (chọn ở k = 3) dùng tốt cho k = 1…5. Dùng tham số A cho giữa phiên gần như không tận dụng
  được phiên.
- **Có cần trọng số riêng cho từng độ dài phiên không?** Nhóm đổi từng tham số của B (9 tham số, 2–3 giá
  trị mỗi tham số) ở k = 1, 2, 5 và giữ thay đổi tốt nhất. Giá trị tốt nhất được chọn ngay trên các truy
  vấn này, nên mức lời là cận trên lạc quan:

  | k | NDCG@10 với B | Thay đổi tốt nhất | NDCG@10 sau đổi | Lời | KTC 95% (bootstrap cặp) |
  |---|---|---|---|---|---|
  | 1 | 0,1786 | knn_w 1 → 2 | 0,1803 | +0,0017 | −0,0035 … +0,0063 |
  | 2 | 0,2024 | N 3 → 1 | 0,2055 | +0,0031 | +0,0002 … +0,0063 |
  | 5 | 0,2312 | λ 0,7 → 0,9 | 0,2322 | +0,0010 | −0,0022 … +0,0051 |

  Lời tối đa khoảng 1,5% và nằm trong nhiễu (k = 1, 5). Mỗi độ dài lại thích một tham số khác nhau,
  là dấu hiệu của khớp nhiễu. Vì vậy giữ **một bộ tham số B cho mọi độ dài từ 1 bài**: đơn giản hơn,
  không phải chọn thêm 5 bộ tham số trên cùng ~600 truy vấn.

## 6. Chế độ khám phá: đường đánh đổi (validation)

Chế độ khám phá trong app: tối đa **m** bài của nghệ sĩ user đã biết. Các chỗ còn lại là bài tốt nhất
của từng nghệ sĩ mới, mỗi nghệ sĩ một bài, xếp theo cùng điểm của mô hình. Đây là núm của app, không
phải tham số mô hình, và được chọn trên validation.

![Đường đánh đổi khám phá](results/figures/explore_curve.png)

| Validation | NDCG@10 A | NDCG@10 B | Trúng bài nghệ sĩ mới A | Trúng bài nghệ sĩ mới B | Đa dạng nghệ sĩ B | Độ mới B |
|---|---|---|---|---|---|---|
| Chế độ chính xác | 0,024 | 0,218 | 0,0% | 0,0% | 0,15 | 6,56 |
| m = 0 | 0,001 | 0,003 | 1,2% | 1,0% | 1,00 | 4,98 |
| m = 1 | 0,010 | 0,086 | 1,2% | 1,0% | 1,00 | 5,14 |
| **m = 2 (app)** | **0,012** | **0,123** | **0,8%** | **1,0%** | **0,91** | **5,28** |
| m = 3 | 0,015 | 0,143 | 0,8% | 0,8% | 0,82 | 5,42 |
| m = 5 | 0,020 | 0,176 | 0,5% | 0,5% | 0,63 | 5,76 |
| m = 7 | 0,022 | 0,200 | 0,3% | 0,5% | 0,44 | 6,09 |

- **Chọn m = 2.** Ở B, m = 2 giữ được trúng bài nghệ sĩ mới ở mức tối đa (1,0%, như m = 0) mà vẫn giữ
  56% NDCG của chế độ chính xác. Từ m = 3 trở đi, tỉ lệ trúng nghệ sĩ mới bắt đầu giảm.
- **Offline gần như không đo được giá trị của khám phá.** Đổi gần một nửa NDCG mà chỉ trúng thêm
  khoảng 1% truy vấn. Nguyên nhân là đáp án chỉ gồm bài user tự tìm ra dưới hệ thống cũ (exposure bias),
  và bài của nghệ sĩ mới rất khó trúng đúng từng bài một. Đây là lý do cần đánh giá online (mục 7), đúng
  như L8: metric offline không thay được phản hồi của người dùng với bài mới lạ.
- **Hạn chế:** độ mới của chế độ khám phá thấp hơn chế độ chính xác (5,3 so với 6,6 bit). Với nghệ sĩ
  chưa nghe, điểm chủ yếu đến từ ALS, mà ALS nghiêng về bài phổ biến. Cải thiện cách xếp hạng bài của
  nghệ sĩ mới (ví dụ dùng nghệ sĩ tương tự qua đồng xuất hiện) là hướng phát triển, không làm trước
  báo cáo.

## 7. Đánh giá online

### 7.1 Vì sao cần, và vì sao chọn interleaving

- Offline không đo được giá trị của khám phá: đáp án chỉ gồm những gì user **tự tìm ra** dưới hệ thống
  cũ (exposure bias + feedback loop). Mục 6 cho thấy chế độ khám phá mất NDCG offline, nhưng không cho
  biết người nghe có thích hơn không.
- L8 nêu ba cách đánh giá online: A/B testing, multi-armed bandit, interleaving. Nhóm không có người dùng
  thật. A/B cần hai nhóm người lớn để so sánh giữa nhóm; bandit cần lưu lượng liên tục. **Interleaving**
  so sánh trong cùng một người, cùng một lượt, nên cần ít người hơn nhiều. Phù hợp với thử nghiệm
  10–20 người.

### 7.2 Thiết kế

- **So sánh:** danh sách chính xác (mô hình đã chốt) và danh sách khám phá (m = 2 bài nghệ sĩ quen, còn
  lại mỗi nghệ sĩ mới một bài).
- **Trộn:** team-draft interleaving (Radlinski et al. 2008) làm ở server. Mỗi vòng tung đồng xu chọn
  danh sách được chọn trước; mỗi bên lấy bài tốt nhất chưa có. Mỗi bài ghi nhớ nó đến từ danh sách
  nào; giao diện không hiển thị nhãn này.
- **Người thử:** 10–20 người, mỗi người một mã. Ưu tiên chế độ cold-start (chọn nghệ sĩ/bài mình thích)
  để người thử đánh giá theo gu của chính mình, không phải gu của một user LastFM.
- **Tín hiệu:** 👍/👎 trên từng bài. Mỗi lượt, mỗi danh sách được điểm = số like − số dislike trên các
  bài của nó. Danh sách nhiều điểm hơn thắng lượt đó.
- **Phân tích** (`scripts/app/interleave_report.py`):
  - Kiểm định dấu hai phía trên các lượt có bên thắng.
  - Δ = (thắng khám phá − thắng chính xác) / số lượt (Chapelle et al. 2012), khoảng tin cậy bootstrap
    **theo người thử** (người thử mới là đơn vị độc lập).
  - Số người thử nghiêng về mỗi bên; tỉ lệ like của mỗi danh sách.
- **Cỡ mẫu:** với khoảng 150 lượt có phản hồi (15 người × 10 lượt), kiểm định dấu (α = 0,05) phát hiện
  được tỉ lệ thắng 65/35 với xác suất 96%, nhưng 60/40 chỉ với xác suất 66%. Các lượt của cùng một người
  không độc lập, nên con số thật thấp hơn. Vì vậy kết quả pilot chỉ là chỉ dấu, không phải kết luận.

| Số lượt có bên thắng | 30 | 60 | 100 | 150 | 200 | 300 |
|---|---|---|---|---|---|---|
| Xác suất phát hiện khi tỉ lệ thắng 60/40 | 0,18 | 0,26 | 0,46 | 0,66 | 0,79 | 0,93 |
| Xác suất phát hiện khi tỉ lệ thắng 65/35 | 0,36 | 0,56 | 0,83 | 0,96 | 0,99 | 1,00 |

### 7.3 Giới hạn của đánh giá online (theo L8)

- **Tín hiệu ngắn hạn:** like/dislike trong một buổi thử không đo được việc người nghe có quay lại hay
  nghe lâu hơn.
- **Hiệu ứng mới lạ:** người thử có thể thích bài lạ vì tò mò.
- **Người thử không đại diện:** sinh viên năm 2026 nghe nhạc 2005–2009 của LastFM.
- **Trong một lượt chỉ có tín hiệu trên bài được bấm:** bài không bấm không phải là không thích.

## 8. Tóm tắt cho phần thảo luận

1. Mô hình nhóm tốt nhất ở mọi metric độ chính xác, và vẫn tốt nhất sau khi hiệu chỉnh popularity bias
   (IPS).
2. Phần lớn sức mạnh đến từ quy luật nghe trong phiên (thứ tự album, cùng nghệ sĩ). Đây là quy luật thật,
   nhưng là một dạng position bias, và nhóm đã đo nó. Ở C, chỉ tính bài mới với user, mô hình vẫn vượt
   bài báo (0,167 so với 0,158), nên lợi thế không đến từ việc đoán lại bài đã nghe.
3. Cái giá là bong bóng nghệ sĩ quen: 100% gợi ý thuộc nghệ sĩ đã biết, trong khi 25–36% đáp án là nghệ
   sĩ mới. App có chế độ khám phá và thử nghiệm interleaving để đo phần offline không đo được.
4. Gợi ý cập nhật ngay từ bài đầu tiên của phiên tăng NDCG khoảng 8 lần, và xoá khoảng cách giữa user
   nghe ít với user nghe nhiều.
