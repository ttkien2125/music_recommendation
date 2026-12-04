# Báo cáo kết quả giai đoạn 1 — Lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · 19/11/2026

Dữ liệu: MMMR-Data-LLM (LastFM-1K, 814 user, 4.213.960 lượt nghe, 382.727 bài). Luật chấm: [BENCHMARK_PROTOCOL.md](BENCHMARK_PROTOCOL.md). Lịch sử: [../tasks/HISTORY.md](../tasks/HISTORY.md). Mọi số liệu trong báo cáo được sinh tự động từ `md/results/*.json` bằng `scripts/baseline_report.py`.

## Tóm tắt

- Góp ý của cô: nhóm **chưa tận dụng hết dữ liệu cho lọc cộng tác (CF)**, nhất là dữ liệu phiên. Nhóm giữ Implicit ALS làm nền và bổ sung các nguồn dữ liệu chưa dùng: D1 (dữ liệu mới), D2 (nghệ sĩ), D3 (phiên: vector phiên, ItemKNN-phiên, Markov chuyển tiếp), D4 (độ mới), D5 (giờ nghe).
- **Điểm test chính thức (chấm một lần), NDCG@10:** kịch bản A 0,0200 so với ALS gốc 0,0036 (×5,5); kịch bản B 0,2174 so với 0,0018 (×124); ở B, 34,5% user có ít nhất một bài mới trúng trong Top-10.
- **So với bài báo gốc** (arXiv:2606.00125, LLM đa phương thức), theo protocol tái hiện (kịch bản C, đoán mọi vị trí trong phiên test): NDCG@10 của nhóm 0,189 (Top-50K) / 0,301 (toàn kho) so với 0,158; Recall@10 0,219 / 0,349 so với 0,327.
- Nguồn đóng góp lớn nhất: **ưa thích nghệ sĩ theo ngữ cảnh** và **dữ liệu phiên** (ItemKNN-phiên, Markov). Độ mới giúp vừa phải; giờ nghe giúp rất ít; ghép nghệ sĩ trực tiếp vào ALS và trừ điểm phổ biến (β) không giúp.

## 1. Bài toán và ba kịch bản

| Kịch bản | Câu hỏi | Đáp án | Danh sách xếp hạng |
| --- | --- | --- | --- |
| **A — đầu phiên** | User vừa mở phiên mới: gợi ý 10 bài | Bài **mới với user** trong phiên đó | Toàn kho 382.727 bài, bỏ bài đã nghe |
| **B — giữa phiên** | User đã nghe 3 bài đầu phiên: gợi ý 10 bài | Bài mới ở lượt 4–10 | Như A |
| **C — protocol bài báo** | Đoán **bài kế tiếp** trong phiên | 1 bài, được phép là bài đã nghe | Top-50K hoặc toàn kho |

Chia theo thời gian: A/B học trên phiên trước 08/06/2008, chọn tham số trên đoạn đến 30/11/2008, test từ 30/11/2008 (học lại trên train + validation trước khi chấm test). C dùng mốc phân vị 90% (26/01/2009) và validation 81 user ngẫu nhiên như bài báo. Metric: Recall@K, NDCG@K (A/B: K = 10, IDCG trên toàn bộ đáp án; C: K ∈ {5, 10, 20}). **Test chỉ chấm một lần cho mỗi kịch bản**, sau khi tham số đã được ghi vào `md/results/step7_params.json`.

## 2. Mô hình

Một bộ chấm điểm chung cho cả ba kịch bản (`scripts/bench/hybrid.py`); dữ liệu được đưa vào theo ba cách:

| Cách | Nguồn dữ liệu | Làm gì |
| --- | --- | --- |
| Đổi dữ liệu học của ALS | D1, D4 | Học thêm log validation trước khi chấm test; giảm trọng số lượt nghe cũ `exp(−tuổi/τ)` |
| Đổi vector user lúc gợi ý | D3a, D5 | `u = (1−λ−γ)·u_dài hạn + λ·u_phiên gần nhất + γ·u_cùng khung giờ` (fold-in, không học lại) |
| Cộng điểm có trọng số | Nghệ sĩ (D2), D3b, D3c | `+ log(ưa thích nghệ sĩ) + ItemKNN-phiên + log(1 + Markov)` |

```
điểm(u, i) = w_ALS·z(u·v_i) + w_ns·log(ưa thích nghệ sĩ(i)) + w_knn·Σ sim_phiên(j, i)
           + w_mk·log(1 + số lần [bài vừa nghe → i]) + w_lặp·log(1 + số lần u đã nghe i) + w_pop·log(1 + pop(i))
```

- **ItemKNN-phiên (D3b):** hai bài hay xuất hiện trong cùng một phiên được coi là giống nhau (cosine, 100 láng giềng/bài).
- **Markov (D3c):** đếm số lần bài *i* được nghe ngay sau bài *j* trong các phiên học.
- **Ưa thích nghệ sĩ:** phân bố nghệ sĩ trong lịch sử, phiên gần nhất và (ở B) 3 bài đầu phiên.
- Mọi cấu trúc chỉ học từ dữ liệu học của chế độ tương ứng; trọng số chọn trên validation. Khi mọi trọng số phụ bằng 0, mô hình trùng đúng ALS gốc (có test tự động).

## 3. Kết quả test chính thức

### Kịch bản A (646 truy vấn, học trên train + validation)

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0008 | — | 0,0013 | 0,6% | 0,02% |
| BPR | 0,0020 | — | 0,0031 | 0,6% | 1,25% |
| ALS gốc | 0,0036 | 0,0011–0,0070 | 0,0058 | 1,2% | 0,88% |
| Markov | 0,0056 | 0,0015–0,0106 | 0,0060 | 1,2% | 0,89% |
| ItemKNN-phiên | 0,0176 | 0,0094–0,0269 | 0,0201 | 3,7% | 1,56% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,0200** | 0,0111–0,0304 | 0,0225 | 4,2% | 1,49% |

### Kịch bản B (646 truy vấn, học trên train + validation)

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Catalog coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0002 | — | 0,0003 | 0,2% | 0,02% |
| BPR | 0,0009 | — | 0,0008 | 0,2% | 1,43% |
| ALS gốc | 0,0018 | 0,0003–0,0037 | 0,0036 | 0,8% | 0,88% |
| Markov | 0,0937 | 0,0793–0,1082 | 0,0799 | 23,5% | 0,93% |
| ItemKNN-phiên | 0,0923 | 0,0754–0,1094 | 0,1217 | 20,4% | 1,55% |
| **Nhóm (ALS + D1–D5 + phiên)** | **0,2174** | 0,1905–0,2443 | 0,2454 | 34,5% | 1,57% |

Khoảng tin cậy 95% (bootstrap theo user) của mô hình nhóm không chồng lên khoảng của ALS gốc ở cả A và B.

### Kịch bản C — tái hiện protocol bài báo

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

Số lần đoán: mọi vị trí 379.170, lượt cuối 42.130 (một lần mỗi phiên test). Bài báo còn báo cáo Recall@10 = 0,334 cho một cấu hình fusion (mục 5.3).

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

## 4. Mỗi nguồn dữ liệu đóng góp bao nhiêu (ablation trên validation)

Thêm lần lượt từng thành phần; mỗi bước giữ giá trị tốt nhất theo NDCG@10 validation (giá trị 0 đứng đầu lưới, nên thành phần không giúp sẽ tự tắt). Bước 7 tinh chỉnh đồng thời các trọng số chính. Vì sao từng nguồn giúp nhiều hay ít (thống kê trực tiếp trên dữ liệu): [DATA_SIGNALS.md](DATA_SIGNALS.md).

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
| Tinh chỉnh đồng thời (Bước 7) | 0,0240 | | 0,2184 | |

![Ablation A và B](results/figures/ablation_AB.png)

Kịch bản C (validation, lượt cuối, NDCG@10 Top-50K / toàn kho): ALS gốc 0,001 / 0,001; +D3b ItemKNN-phiên 0,121 / 0,185; +D3c Markov 0,177 / 0,266. Tinh chỉnh đồng thời: 0,206 (Top-50K). Ở C, Markov là thành phần chính; ALS và ưa thích nghệ sĩ không giúp khi đoán bài kế tiếp.

**D1 — học thêm log validation trước khi chấm test** (cùng tham số, test):

| | Chỉ học train | Học train + val (D1) |
| --- | --- | --- |
| A — NDCG@10 nhóm (580 / 646 truy vấn) | 0,0166 | 0,0200 |
| B — NDCG@10 nhóm (580 / 646 truy vấn) | 0,1699 | 0,2174 |

D1 còn cho thêm 66 user có dữ liệu học nên tập truy vấn khác nhau (580 so với 646).

### Quy trình chọn tham số

Tham số được chọn bằng **grid search trên validation** qua ba vòng; test không tham gia. Chi tiết từng giá trị đã thử, bảng xếp hạng và bản đồ nhiệt: [PARAMETER_SELECTION.md](PARAMETER_SELECTION.md).

| Vòng | Cách làm | Số lần chấm val (A / B / C) | Kết quả |
| --- | --- | --- | --- |
| 1 — Bước 5 | Grid search đầy đủ ALS gốc: factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} (+ BPR, MostPop) | 23 cấu hình, mỗi cấu hình chấm cả A và B | factors 64, reg 0,01, α 10 |
| 2 — Bước 6 | Grid search tuần tự: thêm từng thành phần, giữ giá trị tốt nhất | 85 / 156 / 42 | NDCG@10 val 0,0239 / 0,2053 / 0,1773 |
| 3 — Bước 7 | Grid search đầy đủ các trọng số chính quanh vòng 2 | 243 / 243 / 100 | NDCG@10 val 0,0240 / 0,2184 / 0,2059 → chốt, rồi chấm test |

![Vòng 3 — A](results/figures/select_step7_A.png)

![Vòng 3 — B](results/figures/select_step7_B.png)

![Vòng 3 — C](results/figures/select_step7_C.png)

## 5. Long tail

| Nhóm bài (số người nghe trong dữ liệu học) | 0 | 1 | 2–4 | 5–9 | ≥10 |
| --- | --- | --- | --- | --- | --- |
| A — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,009 |
| A — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,004 | 0,013 | 0,008 | 0,009 | 0,023 |
| B — ALS gốc (Recall@10) | 0,000 | 0,000 | 0,000 | 0,000 | 0,007 |
| B — Nhóm (ALS + D1–D5 + phiên) (Recall@10) | 0,127 | 0,150 | 0,329 | 0,282 | 0,345 |
| B — tỷ lệ đáp án | 12,0% | 8,4% | 21,2% | 16,0% | 42,5% |

![Long tail](results/figures/longtail_AB.png)

- ALS gốc chỉ trúng bài có ≥ 10 người nghe; mô hình nhóm trúng cả bài 1–9 người nghe và một phần bài chưa ai nghe (chấm qua nghệ sĩ). Catalog coverage tăng gần gấp đôi so với ALS gốc.
- Trừ điểm phổ biến (β) không cải thiện NDCG ở cả A và B; tín hiệu nghệ sĩ và phiên đã tự đẩy bài ít người nghe lên.

## 6. Vì sao CF theo phiên vượt mô hình đa phương thức của bài báo

1. Người dùng LastFM hay nghe album/playlist theo thứ tự; Markov và ItemKNN-phiên đếm trực tiếp quy luật này từ hàng trăm nghìn phiên.
2. Audio/lời bài hát mô tả bài *giống nhau*, không mô tả *thứ tự*; chính bài báo ghi nhận nội dung chỉ đưa NDCG@10 fine-tune từ 0,155 lên 0,158.
3. Mô hình chuỗi + LLM phải học vector cho từng bài; với hàng trăm nghìn bài ít người nghe, vector học kém (zero-shot NDCG@10 0,021–0,033). Phương pháp đếm không cần học vector.
4. Bài báo không so với baseline đơn giản (Markov, ItemKNN-phiên); các nghiên cứu so sánh (Ludewig & Jannach 2018; Ferrari Dacrema et al. 2019) đã chỉ ra baseline đơn giản được tinh chỉnh tốt thường ngang hoặc hơn mạng nơ-ron trong gợi ý theo phiên.

**Điểm khác protocol cần ghi rõ khi so sánh:** số user test 665 (bài báo 638) và validation 78 (60); bài báo không ghi vị trí cần đoán và tập ứng viên (nhóm chạy cả hai phương án); Top-50K của nhóm tính từ dữ liệu học (bài báo: toàn log); Recall Top-50K của nhóm thấp hơn bài báo vì ~50% đáp án test nằm ngoài Top-50K.

## 7. Kiểm soát chất lượng

- 35 test tự động: không rò rỉ tương lai (lịch sử < thời điểm gợi ý, dữ liệu học trước mốc), đáp án B không chứa 3 bài đầu, ngữ cảnh không đọc lượt cần đoán, mọi trọng số phụ = 0 ⇒ đúng ALS gốc, cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ.
- Tham số chốt trước khi chấm test: A 2026-11-19 10:16:21, B 2026-11-19 10:57:52, C 2026-11-19 11:22:27; test chấm 2026-11-19 11:27:01, 2026-11-19 11:31:21, 2026-11-19 11:57:49. Script chấm test từ chối chạy lại khi đã có kết quả.
- Cùng tập truy vấn và catalog cho mọi mô hình trong mỗi kịch bản; seed 42.
- Đính chính trong quá trình làm (ghi trong HISTORY): bản thử đầu của C đã bỏ nhầm đáp án ngoài Top-50K (số bị đẩy cao); một lỗi mặc định ngữ cảnh N ở đường tính nhanh của C được phát hiện và sửa trước khi chấm test.

## 8. Giới hạn

- Mỗi user một truy vấn ở A/B (~650 truy vấn) → khoảng tin cậy rộng; A vẫn khó (HitRate 4,2%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa val và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe vẫn gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (mục 6).
- Ablation tuần tự phụ thuộc thứ tự thêm thành phần; đã bù bằng tinh chỉnh đồng thời ở Bước 7.

## 9. Đề xuất giai đoạn 2

1. Mô hình chuỗi (SASRec/GRU4Rec) làm **thêm một thành phần điểm** cho B và C — trọng số chọn trên validation nên không làm giảm kết quả hiện có.
2. Nội dung đa phương thức cho bài ít/không có người nghe (nơi CF yếu nhất).
3. Cold-start user: form khảo sát sở thích.

## Phụ lục — Tham số đã chốt và cách chạy lại

- **A:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 2, "art_prefix": 0, "als_w": 0.4, "cfart_w": 0, "knn_w": 3, "mk_w": 0, "gamma": 0.2, "pop_w": 0}`
- **B:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 5, "als_w": 0.1, "cfart_w": 0, "knn_w": 1, "mk_w": 1, "gamma": 0.1, "pop_w": 0}`
- **C:** `{"N": 0, "knn_w": 3, "mk_w": 10, "rep_w": 0.1, "art_w": 0, "art_prefix": 0, "als_w": 0, "pop_w": 0}`

ALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42 (chọn ở Bước 5: NDCG@10 val A 0,0065, B 0,0039).

```
.venv\Scripts\python -m pytest scripts/tests -q
.venv\Scripts\python -m scripts.run_experiments step5
.venv\Scripts\python -m scripts.run_experiments step6 A B C
.venv\Scripts\python -m scripts.run_experiments step7_tune A B C
.venv\Scripts\python -m scripts.run_experiments step7_test A B C   # chỉ chạy một lần
.venv\Scripts\python -m scripts.baseline_report
```
