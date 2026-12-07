  # Kế hoạch: Gợi ý bài hát mới bằng lọc cộng tác, khai thác tối đa dữ liệu

**Cập nhật:** 19/11/2026 — thêm kịch bản C (tái hiện protocol bài báo gốc) và D3c (chuyển tiếp trong
phiên). 17/11: đưa kịch bản giữa phiên (B) lên giai đoạn 1. Bản 10/11 thay thế kế hoạch ngày 24/10.
**Nhóm 3:** Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên. Lịch sử phát triển: [HISTORY.md](HISTORY.md).
**Trạng thái:** Đề xuất BTL đã được duyệt. EDA/thống kê CF xong (nay ở `md/archive/`), slide
`md/Music_Recsys.pptx`, kịch bản `md/KICH_BAN_THUYET_TRINH.md`. Môi trường `.venv` (ổ D) đã cài
pandas, numpy, scipy, matplotlib, pytest, `implicit` 0.7.3 (đã chạy thử ALS). Bước 1–2 xong cho kịch
bản A; 2b (B), 2c (C), 4, 5, 6, 7 xong 19/11 (35/35 test qua). **Test (chấm một lần), NDCG@10 của
nhóm:** A 0,0200 (ALS gốc 0,0036); B 0,2174 (ALS gốc 0,0018); C lượt cuối 0,184 Top-50K / 0,298 toàn
kho (bài báo 0,158). Mốc kiểm tra 2 đạt. **Báo cáo duy nhất: `md/REPORT.md` (+ HTML)**, sinh bằng
`scripts/build_report.py` — gồm protocol (chương 3), tín hiệu dữ liệu (4), chọn tham số (6), kết quả (7);
file md cũ ở `md/archive/`. Còn: demo, slide (khi user yêu cầu). Chi tiết:
[HISTORY.md](HISTORY.md).

**Kết quả Bước 5 và phân tích 19/11 (validation, chưa chấm test):**
- ALS gốc NDCG@10: A 0,0065, B 0,0039; mở rộng lưới (35 cấu hình) không vượt 0,0068 → ALS gốc chạm
  trần. ALS hoạt động đúng: chia ngẫu nhiên 20% cho Recall@10 0,21 (MostPop 0,065), cùng cỡ project
  LFM-1b trước đây của nhóm (NDCG 0,18 với 64 factors).
- Thử nhanh nghệ sĩ + phiên: A 0,019; B 0,120 NDCG@10. Cộng điểm ALS thô làm giảm → Bước 6 phải
  tìm cách để phần CF cộng thêm (ALS xếp hạng trong nghệ sĩ, ALS user×nghệ sĩ, D3b, D3c).
- Theo protocol bài báo (đoán lượt 10, Top-50K): Markov Recall@10 0,347 / NDCG@10 0,311; ItemKNN-phiên
  0,344 / 0,207; bài báo tốt nhất (LLaMA-2-13B fine-tune) 0,327 / 0,158. *(Số thử nhanh ban đầu, đã sửa
  sau khi rà protocol 19/11 — xem HISTORY 19/11. Số chính thức: REPORT 1.2 và 6.2, Top-50K Recall@10 0,219 /
  NDCG@10 0,189, thấp hơn bài báo ở Recall; toàn kho 0,349 / 0,301.)*

---

## 0. Góp ý buổi phê duyệt và cách nhóm đáp ứng

**Góp ý chính của cô:** nhóm **chưa tận dụng hết dữ liệu** cho lọc cộng tác. Ví dụ cô đưa: sở thích
phụ thuộc thời điểm ("giờ này thích bài này, giờ khác thích bài khác"), hồ sơ người dùng (User
Profile), và **chưa khai thác phiên (session)**. Ví dụ chỉ để tham khảo — nhóm cần tự tìm cách tận dụng
tối đa dữ liệu. Ngoài ra cần bắt đầu code.

**Cách đáp ứng:** giữ **Implicit ALS** làm mô hình chính, bổ sung **5 nguồn dữ liệu chưa khai thác
(D1–D5)** dưới dạng tín hiệu tương tác cho CF; mỗi nguồn: thống kê có tín hiệu không → đưa vào mô
hình → đo mức cải thiện bằng ablation. Nguồn không giúp vẫn báo cáo kèm số liệu.

Số liệu đo nhanh ngày 10/11 (chưa chính thức, sẽ tính lại ở Bước 3):
- Timestamp là UTC, không có quốc gia user. Giờ ít nghe nhất của user tập trung ở 2–5h UTC (châu Âu)
  và 9–11h UTC (châu Mỹ) → ước lượng được giờ địa phương.
- Giờ trong ngày: tín hiệu **yếu** — cosine phân bố nghệ sĩ khác khung giờ 0,63 vs cùng khung 0,68.
- Phiên: tín hiệu **mạnh** — 43,8% bài mới ở vị trí 4–10 cùng nghệ sĩ với 3 bài đầu phiên; phiên
  liền trước chỉ chứa nghệ sĩ của 9,8% bài mới.

---

## 1. Bài toán

Ba kịch bản, đánh giá và báo cáo tách riêng (chi tiết: `md/REPORT.md` chương 3, nguồn
`scripts/report_text/protocol.md`; "protocol mục N" bên dưới = REPORT §3.N):
- **C — tái hiện protocol bài báo gốc** (thêm 19/11, protocol mục 11): đoán bài kế tiếp trong phiên,
  cho phép bài nghe lại, mốc test phân vị 90%, Top-50K và toàn kho, Recall/NDCG@5/10/20. Mục đích: so
  sánh ngang hàng với Bảng 5 của bài báo.
- **A — đầu phiên** (mô tả bên dưới, giữ nguyên).
- **B — giữa phiên** (thêm 17/11): đã biết 3 lượt đầu phiên, gợi ý Top-10 bài mới cho lượt 4–10. Đáp
  án = bài ở lượt 4–10 mà user chưa nghe trước lượt thứ 4. Lý do đưa lên giai đoạn 1: trả lời trực
  tiếp góp ý "chưa khai thác Session" — đây là nơi tín hiệu phiên mạnh nhất (43,8% so với 9,8% ở A).

- **Kịch bản A:** gợi ý lúc user **mở phiên nghe mới** (chưa nghe bài nào trong phiên).
- **Input:** `user_id`, toàn bộ lịch sử nghe (nghệ sĩ, tên bài, thời điểm, phiên) **trước** thời điểm
  gợi ý, và thời điểm gợi ý (để biết khung giờ).
- **Output:** Top-10 bài **user chưa từng nghe**.
- **Nhãn:** các bài khác nhau trong phiên mục tiêu mà user chưa nghe trước phiên đó.
- **Item** = `lower(strip(nghệ sĩ)) || lower(strip(tên bài))`; không dùng `track_index`, `track_id`,
  `completion_ratio`.

## 2. Protocol đánh giá

- **Chia theo thời gian:** T1 = 08/06/2008, T2 = 30/11/2008 (phân vị 70%/85% thời điểm bắt đầu
  phiên). Train = phiên kết thúc trước T1; validation = phiên trong [T1, T2); test = phiên bắt đầu từ
  T2. 21 phiên vắt qua mốc bị loại.
- **Truy vấn:** mỗi user, phiên đầu tiên trong đoạn val/test có ≥ 1 bài mới. User không có lịch sử học
  được đếm và báo cáo riêng.
- **Lịch sử dùng khi gợi ý** = mọi lượt nghe trước khi phiên mục tiêu bắt đầu (gồm cả validation khi
  chấm test). Không gồm phiên mục tiêu.
- **Loại toàn bộ bài user đã nghe** trước thời điểm gợi ý khỏi danh sách.
- **Catalog ứng viên = toàn bộ 382.727 bài trong kho** (chốt 10/11). Lý do: dịch vụ thật biết toàn bộ
  kho nhạc; biết bài *tồn tại* không làm lộ ai nghe bài đó. Mọi mô hình dùng chung catalog này; ALS gốc
  không chấm được bài ngoài dữ liệu học nên tự bỏ qua → chênh lệch chính là đóng góp của D2.
- **Học mô hình:** chọn tham số khi học trên train và chấm validation. Chấm test: học lại trên
  **train + validation** (D1) với tham số đã chọn. **Test chỉ chấm một lần.**
- **Metric chính:** Recall@10, NDCG@10 (IDCG tính trên toàn bộ bài mục tiêu).
- **Metric long tail:** Recall tách theo số người nghe bài trong dữ liệu học (0 / 1 / 2–4 / 5–9 /
  ≥ 10), catalog coverage, độ phổ biến trung bình của bài được gợi ý, trần độ phủ (tỷ lệ mục tiêu mô
  hình *có thể* gợi ý).
- **Kịch bản B:** cùng mốc chia, catalog, metric. Khác: truy vấn = phiên đầu tiên có đáp án ở lượt
  4–10 (chọn độc lập với A); lịch sử gồm thêm 3 lượt đầu phiên; 3 lượt này là "phiên gần nhất" mới
  nhất cho D3a/D3b; tham số chọn riêng (λ thêm 0,7; N thêm 0); test chấm một lần riêng; bảng kết quả
  riêng, không so điểm trực tiếp với A.

## 3. Mô hình

### 3.1 Công thức tổng
```
u_t    = (1−λ−γ)·u_dài_hạn + λ·u_phiên + γ·u_khung_giờ           (D3a, D4, D5)
s(u,i) = u_t · v_i                    nếu bài i có trong dữ liệu học
       = δ · u_t · v_nghệ_sĩ(i)        nếu bài chưa ai nghe nhưng nghệ sĩ đã có (D2)
       + μ · sim_phiên(bài trong phiên gần nhất, i)                (D3b)
       − β · log(1 + pop(i))                                       (long tail)
→ loại bài user đã nghe → Top-10
```
Mọi tham số bổ sung = 0 → đúng ALS gốc. `u_phiên`, `u_khung_giờ` tính bằng `recalculate_user` của ALS
từ một phần lịch sử (không huấn luyện mô hình mới).

### 3.2 Bộ mô hình
| Mô hình | Vai trò |
| --- | --- |
| **Implicit ALS + D1–D5** | Mô hình chính, đóng góp của nhóm |
| Implicit ALS gốc | Mốc để đo đóng góp từng D |
| BPR | Đối chứng: số lần nghe có giúp không |
| ItemKNN theo phiên (= thành phần D3b dùng riêng) | Đối chứng nhóm láng giềng |
| MostPop | Mốc không cá nhân hóa |
| LightGCN | Tùy chọn, nếu còn thời gian |

### 3.3 Năm nguồn dữ liệu
| | Dữ liệu | Cách làm | Tham số (chọn trên validation) |
| --- | --- | --- | --- |
| **D1** | Log giai đoạn validation | Học lại trên train + val trước khi chấm test; user mới xuất hiện ở val có vector | — |
| **D2** | Nghệ sĩ | Ma trận ghép `[user×bài │ w·user×nghệ sĩ]`; ALS học vector bài và nghệ sĩ; bài chưa có dữ liệu chấm qua vector nghệ sĩ | w ∈ {0,1; 0,5; 1}, δ ∈ {0; 0,5; 1} |
| **D3a** | Phiên gần nhất | Vector ngắn hạn từ N phiên gần nhất trước thời điểm gợi ý | N ∈ {1, 3, 5}, λ ∈ {0; 0,1; 0,3; 0,5} |
| **D3b** | Đồng xuất hiện trong phiên | Tương đồng bài–bài từ các phiên 10 bài (ma trận thưa, top-100 láng giềng/bài) | μ ∈ {0; 0,1; 0,3; 1; 3; 10} (mở rộng 19/11) |
| **D3c** | Chuyển tiếp trong phiên (thêm 19/11) | Đếm cặp "bài i rồi đến bài j" trong phiên học; điểm = log(1 + số lần) từ bài vừa nghe | κ ∈ {0; 0,1; 0,3; 1; 3} |
| D2+ | Ưa thích nghệ sĩ theo ngữ cảnh (thêm 19/11) | Phân bố nghệ sĩ của lịch sử + phiên gần nhất + phần đầu phiên; cộng `log(ưa thích)`; ALS xếp hạng bên trong; thêm điểm ALS user×nghệ sĩ (cfart) | trọng số {0; 0,25; 0,5; 1; 2}, trọng số ALS {1; 0,5; 0,2; 0} |
| **D4** | Độ mới | Trọng số lượt nghe `exp(−(t_cắt − t)/τ)` trước khi tính `c = 1 + α·log(1 + r)` | τ ∈ {90, 180, 365, ∞} ngày |
| **D5** | Giờ trong ngày, thứ trong tuần | Giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h (chỉ dùng dữ liệu học); 4 khung giờ × ngày thường/cuối tuần; vector khung giờ từ lượt nghe cùng khung | γ ∈ {0; 0,1; 0,2; 0,3} |

Tham số ALS gốc: factors {32, 64, 128}, reg {0,01; 0,1}, α {5, 10, 40}, 15 vòng, seed 42.

### 3.4 Xử lý long tail
| Loại bài | Số liệu | Cách xử lý |
| --- | --- | --- |
| Ít dữ liệu (1–4 người nghe) | 77,5% kho; 10,5% mục tiêu test chỉ 1 người nghe | Trừ điểm theo độ phổ biến (β ∈ {0; 0,05; 0,1; 0,2; 0,5}); D2 mượn thông tin nghệ sĩ; D3b dùng bằng chứng đồng xuất hiện trong phiên |
| Chưa có dữ liệu (0 người nghe) | 22,2% mục tiêu test | D1 (thêm log validation); D2 + catalog đầy đủ |

Tương tự gợi ý tin tức (góp ý của cô): nghệ sĩ đóng vai *chuyên mục*, D4 là *độ mới*. Báo cáo đường
đánh đổi Recall tổng ↔ Recall nhóm ít phổ biến khi tăng β.

---

## 4. Cấu trúc code
```
scripts/
  bench/__init__.py
  bench/data.py         đọc log, giờ địa phương, chia T1/T2, mapping, ma trận thưa → cache/
  bench/queries.py      truy vấn val/test: user, thời điểm, khung giờ, nhãn, bài cần loại, các phiên gần nhất
  bench/evaluate.py     metric chính + long tail; chấm C (hạng của 1 đáp án, hòa tính bất lợi)
  bench/models.py       MostPop, BPR, ALS (+D2 ghép nghệ sĩ, D4 độ mới, fold-in cho D3a/D5)
  bench/hybrid.py       bộ chấm chung A/B/C: ALS + D2/D3a/D5 + ưa thích nghệ sĩ + ItemKNN-phiên (D3b)
                        + Markov (D3c) + nghe lại + phổ biến/β; cấu trúc phiên chỉ từ dữ liệu học
  bench/paper_split.py  kịch bản C: mốc T_C, validation 81 user, Top-50K, truy vấn bài kế tiếp
  signal_statistics.py  thống kê D1–D5 → md/results/signals.json (REPORT chương 4)
  build_report.py       ghép md/REPORT.md + HTML (baseline_report, parameter_report, report_text/)
  run_experiments.py    step5 (mốc), step6 (ablation A/B/C trên val) → md/results/; step7 chấm test
  tests/test_data.py, test_evaluate.py, test_models.py, test_paper_split.py, test_hybrid.py (34 test)
cache/                  dữ liệu trung gian (gitignore)
requirements-benchmark.txt
```
Chạy bằng `.venv\Scripts\python`. Đặt `OPENBLAS_NUM_THREADS=1` khi chạy `implicit`.

---

## 5. Giai đoạn 1 — CF khai thác tối đa dữ liệu (làm ngay)

Mỗi bước kết thúc bằng báo cáo ngắn cho cả nhóm; chỉ sang bước sau khi bước trước đạt tiêu chí.

### Bước 1 — Chốt protocol
- **Việc:** viết `md/BENCHMARK_PROTOCOL.md` theo mục 1–2: mốc chia, định nghĩa nhãn, truy vấn,
  catalog đầy đủ, cách học lại cho test, metric.
- **Đầu ra:** file protocol.
- **Xong khi:** nhóm duyệt.

### Bước 2 — Hạ tầng dữ liệu
- **Việc:** `bench/data.py`, `bench/queries.py`, `requirements-benchmark.txt`, thêm `cache/` vào
  `.gitignore`.
  - Đọc log → khóa bài, khóa nghệ sĩ, ánh xạ id cho user / bài (toàn kho) / nghệ sĩ.
  - Giờ địa phương mỗi user (chỉ từ dữ liệu học), khung giờ, cuối tuần.
  - Chia T1/T2; ma trận thưa user×bài, user×nghệ sĩ cho (a) train, (b) train+val; lưu cả timestamp
    để tính trọng số D4.
  - Truy vấn val/test: user, phiên, thời điểm bắt đầu, khung giờ, nhãn bài mới, tập bài đã nghe, N
    phiên gần nhất.
- **Kiểm tra (`tests/test_data.py`, dữ liệu giả nhỏ):** nhãn không chứa bài đã nghe; lịch sử luôn
  trước mục tiêu; ma trận học không chứa lượt sau mốc; giờ địa phương chỉ dùng dữ liệu học.
- **Mốc kiểm tra 1:** tổng lượt các phần + lượt bị loại = 4.213.960; số liệu khớp
  `md/statistics/cf/summary.json` (T1, T2, 706 user × 331.518 bài trong train, 1.240.659 ô).
- **Kết quả (10/11, đạt):** 7/7 test qua; khớp `summary.json`. Ma trận train+val: 773 user × 361.715
  bài, 1.475.491 ô. Truy vấn: val 596 (loại 67 user), test-train 580 (loại 107), test-train+val 646
  (loại 41) → D1 thêm 66 truy vấn. 580 < 582 vì 2 user không có phiên test nào chứa bài mới.
- **Bổ sung cho kịch bản B (sau khi duyệt protocol 17/11):** `build_queries(..., prefix=3)` — cắt
  lịch sử theo thứ tự lượt, đáp án = bài lượt 4–10 không có trong lịch sử, 3 lượt đầu đứng đầu danh
  sách phiên gần nhất. Test mới: đáp án không chứa bài lượt 1–3; lịch sử không chứa lượt 4–10; bài
  nghe ở lượt 2 rồi lặp ở lượt 6 không là đáp án; `prefix=0` cho đúng truy vấn A. In số truy vấn B.
- **Bổ sung cho kịch bản C (2c, sau duyệt 19/11):** `bench/paper_split.py` — mốc T_C (phân vị 90% thời
  điểm lượt nghe), validation theo 81 user ngẫu nhiên (seed 42) với mốc cá nhân, dữ liệu học cho hai
  chế độ, Top-50K từ dữ liệu học, truy vấn "lượt cuối" và "mọi vị trí". Test: không lượt nào của
  phiên validation/test nằm trong dữ liệu học; lượt cần đoán không có trong phần đầu; Top-50K không dùng
  lượt sau mốc. In số user/phiên/truy vấn so với bài báo (638 / 60 / 638 user).
- **Lưu ý cho D5:** tỷ lệ truy vấn cuối tuần val 39,8% / test 18,3% (bình thường ≈ 28,6%) vì T1 và
  T2 đều là Chủ nhật → phiên đầu sau mốc dồn vào cuối tuần (val) / thứ Hai (test). Không phải lỗi;
  ghi vào giới hạn và kiểm tra khi chọn γ ở Bước 6.

### Bước 3 — Thống kê tín hiệu D1–D5
- **Việc:** `signal_statistics.py` → `md/DATA_SIGNALS.md` (+ biểu đồ). Mỗi nguồn có một con số trả lời
  "có tín hiệu không":
  - D1: tỷ lệ mục tiêu test ngoài dữ liệu học khi dùng train so với train+val; số user được bổ sung.
  - D2: trong các mục tiêu ngoài dữ liệu học, bao nhiêu % có nghệ sĩ đã xuất hiện → trần độ phủ mới.
  - D3: tỷ lệ mục tiêu cùng nghệ sĩ / đồng xuất hiện với bài trong 1, 3, 5 phiên gần nhất (A); với
    3 lượt đầu phiên (B) — đặt cạnh nhau để thấy tín hiệu phiên ở B mạnh hơn bao nhiêu.
  - D4: độ trùng nghệ sĩ giữa test và lịch sử theo khoảng cách thời gian.
  - D5: phân bố giờ địa phương; độ khác biệt sở thích giữa khung giờ, giữa ngày thường và cuối tuần;
    tỷ lệ cuối tuần của truy vấn val/test so với toàn bộ phiên (lệch do T1/T2 là Chủ nhật).
  - D6 (chỉ thống kê, không đưa vào mô hình ở giai đoạn 1): độ phủ metadata/embedding theo nhóm long
    tail, so sánh với độ phủ của nghệ sĩ, cảnh báo rò rỉ (Top-50K chọn theo lượt nghe toàn kỳ, gồm cả
    test). Số đo nhanh 10/11: nội dung phủ 13% số bài / 59% lượt; 5,9% mục tiêu có 1 người nghe; trong
    mục tiêu ngoài train+val, nghệ sĩ đã biết 81,8%, chỉ có nội dung mà không có nghệ sĩ 1,4%.
- **Xong khi:** đủ số liệu cho báo cáo và để trả lời cô.

### Bước 4 — Bộ đánh giá
- **Việc:** `bench/evaluate.py`: Recall@10, NDCG@10, trần độ phủ, catalog coverage, độ phổ biến trung
  bình, Recall theo nhóm long tail; nhận vào ma trận điểm hoặc danh sách Top-10.
- **Kiểm tra (`tests/test_evaluate.py`):** ví dụ nhỏ tính tay; mục tiêu ngoài catalog; bài đã nghe bị
  loại; user không có lịch sử.

### Bước 5 — Mô hình mốc
- **Việc:** MostPop, ALS gốc, BPR trong `bench/models.py`; `run_experiments.py` chạy theo cấu hình,
  ghi kết quả JSON. Tinh chỉnh ALS gốc (factors, reg, α) và BPR trên validation.
- **Kiểm tra (`tests/test_models.py`):** chiều ma trận đúng user×bài; tắt bộ lọc mặc định của
  `implicit`, tự loại bài đã nghe; kết quả lặp lại được với seed 42.
- **Xong khi:** có bảng MostPop / ALS / BPR trên validation **cho cả A và B** (mô hình huấn luyện một
  lần, chấm trên hai bộ truy vấn), ghi thời gian chạy.

### Bước 6 — Thêm từng nguồn dữ liệu (ablation trên validation)
Thêm lần lượt, mỗi lần một thành phần, giữ tham số ALS gốc tốt nhất:
1. **+D4** độ mới (τ).
2. **+D2** nghệ sĩ (w, δ) — đo thêm trần độ phủ mới.
3. **+D3a** phiên gần nhất (N, λ).
4. **+D3b** đồng xuất hiện trong phiên (μ); chạy riêng làm ItemKNN-phiên.
5. **+D5** khung giờ (γ).
6. **+β** trừ điểm phổ biến.
- **Kiểm tra:** mỗi thành phần đặt tham số = 0 phải cho đúng kết quả ALS gốc.
- **Kịch bản B:** chạy cùng chuỗi ablation trên truy vấn B, chọn tham số riêng; ở B, D3a/D3b dùng 3
  lượt đầu phiên (N = 0 là chỉ dùng 3 lượt này).
- **Bổ sung 19/11:**
  - **Độ ưa thích nghệ sĩ theo ngữ cảnh** (lịch sử, phiên gần nhất, phần đầu phiên) làm một thành
    phần điểm; ALS dùng để xếp hạng bài trong nghệ sĩ; ALS trên user×nghệ sĩ (D2) để tìm nghệ sĩ mới.
  - **D3c — chuyển tiếp trong phiên (Markov):** đếm cặp "bài i rồi đến bài j" trong các phiên học;
    điểm = chuyển tiếp từ bài cuối của phần đầu phiên. Dùng cho B và C (A không có phần đầu phiên).
- **Kịch bản C:** MostPop, ALS, nghe lại (lịch sử user), ItemKNN-phiên (D3b), Markov (D3c), tổ hợp;
  trọng số tổ hợp chọn trên validation C.
- **Xong khi:** hai bảng ablation (A và B): mỗi dòng một nguồn, cột Recall/NDCG@10 và metric long tail.

### Bước 7 — Tinh chỉnh tổng hợp và chấm test
- **Việc:** tinh chỉnh đồng thời các tham số đã chọn (lưới nhỏ quanh giá trị tốt nhất của Bước 6) trên
  validation → học lại trên train + val (D1) → **chấm test một lần** cho mọi mô hình trong 3.2.
  Làm riêng cho A và B (mỗi kịch bản một bộ tham số, một lần chấm test).
- **Mốc kiểm tra 2:** cùng truy vấn và catalog cho mọi mô hình; test không tham gia chọn tham số; ghi
  lại cấu hình và seed.

### Bước 8 — Báo cáo
- **Việc:** `md/BASELINE_REPORT.md` + HTML (19/11: gộp vào `md/REPORT.md`):
  - Bảng chính: MostPop, BPR, ItemKNN-phiên, ALS gốc, ALS + từng D, ALS + D1–D5.
  - Bảng chính lập riêng cho A và B; thêm bảng "D3 giúp A bao nhiêu, giúp B bao nhiêu".
  - Bảng C đặt cạnh Bảng 5 của bài báo (Recall/NDCG@5/10/20), ghi rõ điểm giống/khác protocol.
  - Bảng "nguồn dữ liệu → mức cải thiện" (trọng tâm góp ý của cô).
  - Phân tích long tail: Recall theo nhóm, đường đánh đổi β, coverage.
  - Giới hạn: giờ địa phương là ước lượng; bài mà cả nghệ sĩ cũng chưa ai nghe vẫn không gợi ý được.
  - Đề xuất cho giai đoạn 2 dựa trên kết quả.
- Cập nhật slide `md/Music_Recsys.pptx` (sửa tại chỗ) khi có kết quả.

**Ước lượng giai đoạn 1:** khoảng 2–3 ngày làm việc (kịch bản B thêm 0,5–1 ngày). Rủi ro: hiệu năng chấm điểm trên 383 nghìn
bài (xử lý theo lô), giờ địa phương ước lượng sai với user di chuyển nhiều, D5 có thể không cải thiện
(vẫn báo cáo).

---

## 6. Giai đoạn 2 — sau khi hoàn thành giai đoạn 1

1. **Mô hình chuỗi cho kịch bản giữa phiên** (GRU4Rec/SASRec); khảo sát độ dài phần đầu phiên khác 3.
   (Kịch bản B với ALS + vector phiên và ItemKNN-phiên đã chuyển lên giai đoạn 1 ngày 17/11.)
2. **Nhánh multimodal (content-based):** embedding lyrics / audio / metadata (Top-50K, phủ 58,97% lượt,
   13% số bài). Chốt 10/11: toàn bộ phần dùng nội dung để ở giai đoạn 2. Chỉ dùng *giá trị* nội dung,
   không dùng việc bài *có* nội dung (rò rỉ do Top-50K chọn theo lượt nghe toàn kỳ). Gồm: ALS + side
   information cho bài ít người nghe; content-based baseline; giải thích gợi ý cho demo.
3. **Hybrid CF + nội dung.**
4. **LightGCN** nếu chưa làm ở giai đoạn 1.
5. **Cold-start user:** form khảo sát sở thích ban đầu.

---

## Nguồn
- Hu, Koren, Volinsky (2008), Collaborative Filtering for Implicit Feedback Datasets.
- Rendle et al. (2009), BPR: Bayesian Personalized Ranking from Implicit Feedback.
- Rendle et al. (2022), Revisiting the Performance of iALS on Item Recommendation Benchmarks.
- Ferrari Dacrema et al. (2019), Are We Really Making Much Progress?
- Dataset MMMR-Data-LLM (Zenodo 10.5281/zenodo.20431748); arXiv:2606.00125.
- `implicit`: https://benfred.github.io/implicit/
