# Lịch sử phát triển dự án

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên.
Ghi theo thứ tự thời gian: đã làm gì, quyết định gì, vì sao, kết quả ra sao. Kế hoạch hiện hành:
[plan.md](plan.md); việc cần làm: [todo.md](todo.md); luật chấm và báo cáo: [../md/REPORT.md](../md/REPORT.md) (chương 3; bản protocol cũ ở `md/archive/`).

---

## Giai đoạn 0 — Khởi động và chọn dữ liệu (09–10/2026)

**19/09/2026 — Khởi tạo repo, thử tự thu thập dữ liệu**
- Commit đầu tiên: `music_scraper.py` thu thập bảng xếp hạng (bỏ ZingMP3 và NCT, sửa `play_count`,
  `like_count`, seed từ chart).
- Kết quả: hướng tự cào dữ liệu bị bỏ — không có lịch sử nghe theo user, không làm được lọc cộng tác.
  `music_scraper.py` không dùng nữa.

**24/09/2026 — Chọn bộ dữ liệu MMMR-Data-LLM**
- Đọc bài báo gốc của bộ dữ liệu: Kandagatla et al., *Multimodal Music Recommendation System using
  LLMs*, arXiv:2606.00125 (LastFM-1K làm giàu bằng audio, lời bài hát, metadata, completion ratio).
- Ghi chú pipeline và bảng kết quả của bài báo: `md/PIPELINE_EXPLANATION.md`.

**08/10/2026 — Kiểm tra và thống kê dữ liệu**
- `scripts/audit_dataset.py`, `scripts/dataset_statistics.py` → `md/INTERACTION_STATISTICS.md`,
  `md/DATASET_REPORT.md`.
- Số liệu chính: 814 user, 4.213.960 lượt nghe, 382.727 bài (khóa = nghệ sĩ || tên bài, chuẩn hóa chữ
  thường), 421.396 phiên (mỗi phiên đúng 10 lượt), độ thưa 99,45%, 77,5% bài chỉ có 1–4 người nghe.
- Quyết định: không dùng `track_id` (không nhất quán), `track_index` (trống 25%), `completion_ratio`
  (thiếu 32%).
- Chuẩn bị bộ câu hỏi gặp cô: `md/CAU_HOI_GAP_CO_BENCHMARK.md`.

**Hai buổi gặp cô (trước 24/10)**
- Benchmark **chỉ gợi ý bài mới với user** (không gợi ý lại bài đã nghe).
- Dữ liệu bị **long tail**; tham khảo cách xử lý long tail của gợi ý tin tức.
- Cold-start user: có thể làm form khảo sát (để sau).
- Điểm phụ thuộc mức khai thác dữ liệu, không cần mô hình phức tạp.

**24/10/2026 — Thống kê cho lọc cộng tác, đề xuất được duyệt**
- `scripts/cf_statistics.py` → `md/CF_DATA_STATISTICS.md`: mốc chia thời gian T1 = 08/06/2008,
  T2 = 30/11/2008 (phân vị 70%/85%); thống kê mục tiêu "bài mới".
- Slide `md/Music_Recsys.pptx`, dàn ý `md/SLIDE_OUTLINE.md`; kịch bản thuyết trình
  `md/KICH_BAN_THUYET_TRINH.md` (09/11).
- **Đề xuất được duyệt.** Góp ý chính: nhóm **chưa tận dụng hết dữ liệu cho CF** — ví dụ giờ nghe, hồ
  sơ user, **phiên nghe**; ví dụ chỉ để tham khảo, nhóm phải tự tìm.

---

## Giai đoạn 1 — CF khai thác tối đa dữ liệu (từ 10/11/2026)

**10/11/2026 — Chốt kế hoạch và protocol (Bước 1–2)**
- Kế hoạch: Implicit ALS làm mô hình chính; đối chứng BPR, ItemKNN-phiên, MostPop; khai thác 5 nguồn
  dữ liệu D1 (học lại train+val), D2 (nghệ sĩ), D3 (phiên), D4 (độ mới), D5 (giờ địa phương).
  Catalog = toàn bộ 382.727 bài.
- Bước 1: `md/BENCHMARK_PROTOCOL.md` — nhóm duyệt. Kịch bản A: gợi ý lúc user mở phiên mới; đáp án =
  bài mới trong phiên; metric Recall@10, NDCG@10 + long tail; test chỉ chấm một lần.
- Bước 2: `scripts/bench/data.py`, `queries.py`, 7 test. Mốc kiểm tra 1 đạt: tổng lượt khớp
  4.213.960, khớp `summary.json`. Truy vấn A: val 596, test 580 (học trên train) / 646 (train+val).
- Phát hiện: T1 và T2 đều là Chủ nhật → truy vấn val lệch về cuối tuần (39,8%), test ít (18,3%). Ghi
  vào giới hạn (ảnh hưởng D5).
- Môi trường: `.venv` trên ổ D, `implicit` 0.7.3; không cài gói vào Python chung (ổ C từng đầy).

**17/11/2026 — Đưa kịch bản B (giữa phiên) lên giai đoạn 1**
- Lý do: tín hiệu phiên mạnh nhất ở giữa phiên — 43,8% bài mới ở lượt 4–10 cùng nghệ sĩ với 3 lượt
  đầu, so với 9,8% với phiên trước. Trả lời trực tiếp góp ý "chưa khai thác session".
- Kịch bản B: biết 3 lượt đầu, gợi ý bài mới cho lượt 4–10; chấm và báo cáo tách riêng A.
- Cập nhật protocol (mục 1, 5.2, 8, 9, 10) và plan.

**19/11/2026 — Duyệt B; Bước 2b, 4, 5**
- 2b: `build_queries(prefix=3)` + 3 test. Truy vấn B: val 595, test 580 / 646; truy vấn A không đổi.
- Bước 4: `bench/evaluate.py` + 5 test (Recall, NDCG, long tail, coverage, khoảng tin cậy bootstrap).
- Bước 5: MostPop, ALS, BPR + `run_experiments.py`; 18 cấu hình ALS, 4 cấu hình BPR. Kết quả
  validation (NDCG@10): A — MostPop 0,0006, BPR 0,0029, **ALS 0,0065**; B — 0,0006 / 0,0025 / 0,0039.
  ALS tốt nhất: factors 64, reg 0,01, α 10. Kết quả: `md/results/step5_val.json`.

**19/11/2026 — Điểm thấp: kiểm tra lại code và nguyên nhân**
- Kiểm tra ALS: ma trận khớp Bước 2; thời gian tăng tuyến tính theo vòng lặp (~0,5 giây/vòng); chia
  ngẫu nhiên 20% kiểu bài báo thông thường cho Recall@10 0,211 (MostPop 0,065) → ALS đúng; điểm thấp
  do bài toán khó (chỉ bài mới, tương lai, 383 nghìn bài, 18% đáp án chưa ai nghe).
- Mở rộng lưới ALS lên 35 cấu hình: tốt nhất 0,0068 → ALS gốc đã chạm trần.
- Thử nhanh trên validation: ưa thích nghệ sĩ + phiên → A 0,019, B 0,120 NDCG@10; cộng điểm ALS thô
  làm giảm → cần cách kết hợp tốt hơn.
- So với project cũ của nhóm (ALS trên LFM-1b, album, chia ngẫu nhiên, NDCG 0,15–0,33): khác dữ liệu
  và cách chấm; thời gian train lâu vì 74 nghìn user × 192 nghìn album, factors tới 1.536.

**19/11/2026 — So sánh với bài báo gốc; thêm kịch bản C**
- Đọc PDF bài báo (mục 3.1, 4, 5.1, Bảng 5): bài toán là **đoán bài kế tiếp**, được tính bài nghe
  lại, mốc test phân vị 90%, validation 10% user, Recall/NDCG@5/10/20. Kết quả tốt nhất: Recall@10
  0,327, NDCG@10 0,158 (LLaMA-2-13B fine-tune).
- **Kịch bản C được duyệt:** tái hiện protocol bài báo để so sánh ngang hàng (protocol mục 11). Hai
  điểm bài báo không ghi rõ (lượt cần đoán; Top-50K hay toàn kho) → chạy cả hai phương án.
- 2c: `bench/paper_split.py` + 4 test. T_C = 26/01/2009; user học/val/test 791/78/665 (bài báo
  638/60/638 — lệch, ghi vào giới hạn); phiên val 3.662, test 42.130; ~64% đáp án là bài nghe lại;
  chỉ 50–54% đáp án nằm trong Top-50K.
- **Đính chính:** bản thử đầu (Recall@10 0,34–0,36 ở Top-50K) đã bỏ nhầm các đáp án ngoài Top-50K.
  Chấm lại đúng luật (ngoài catalog = trượt, hòa điểm tính bất lợi), validation C: NDCG@10 0,19–0,34
  (bài báo 0,158); Recall@10 Top-50K 0,22–0,25 (thấp hơn 0,327), toàn kho 0,37–0,41 (cao hơn).

**19/11/2026 — Bước 6: code và chạy ablation**
- Code: `bench/hybrid.py` — một bộ chấm chung cho A/B/C: ALS + D2/D3a/D4/D5 + ưa thích nghệ sĩ +
  ItemKNN-phiên (D3b) + **Markov chuyển tiếp trong phiên (D3c, mới)** + nghe lại + phổ biến/β.
  `models.py` thêm D2 (ALS ghép nghệ sĩ), D4 (trọng số độ mới), fold-in. 9 test mới; tổng 34/34 qua,
  gồm test "mọi trọng số phụ = 0 cho đúng ALS gốc".
- Đang chạy ablation trên validation (`run_experiments step6 A B C`). Kết quả đầu tiên (A, NDCG@10):
  ALS gốc 0,0065 (khớp Bước 5) → +D4 0,0080 → +D2 không tăng (tắt) → +D3a 0,0086.

**19/11/2026 — Kết quả Bước 6 (ablation trên validation)**
Kết quả: `md/results/step6_val_{A,B,C}.json`. NDCG@10 sau mỗi lần thêm một thành phần:

| Thêm vào | A (596) | B (595) |
| --- | --- | --- |
| ALS gốc | 0,0065 | 0,0039 |
| +D4 độ mới (τ = 90 ngày) | 0,0080 | 0,0049 |
| +D2 ghép nghệ sĩ vào ALS | không tăng (tắt) | không tăng (tắt) |
| +D3a vector phiên gần nhất | 0,0086 | 0,0079 |
| +ưa thích nghệ sĩ (lịch sử, phiên trước, 3 lượt đầu) | 0,0212 | 0,1335 |
| +D2 CF nghệ sĩ | không tăng | không tăng |
| +D3b ItemKNN-phiên | 0,0228 | 0,1939 |
| +D3c Markov | 0,0234 | 0,2045 |
| +D5 khung giờ | **0,0239** | **0,2053** |
| +phổ biến / β | không tăng | không tăng |

- A: ×3,7 so với ALS gốc (Recall@10 0,034, HitRate 6,4%). B: ×53 (Recall@10 0,234, HitRate 33,6%).
  Recall nhóm bài 1–9 người nghe ở B lên 0,26–0,31 (ALS gốc: 0).
- C (3.662 truy vấn, lượt cuối): tổ hợp NDCG@10 0,177 Top-50K / 0,266 toàn kho; **Markov dùng riêng
  cao hơn tổ hợp** (0,195 / 0,324) vì ablation tuần tự chốt ItemKNN với trọng số 30 trước khi thêm
  Markov (lưới Markov tối đa 10). Ghi nhận là hạn chế của ablation tuần tự; sửa ở Bước 7 bằng tinh
  chỉnh đồng thời.
- So với bài báo (NDCG@10 0,158, Recall@10 0,327): C hiện cao hơn ở NDCG (0,195 Top-50K; 0,324 toàn
  kho); Recall@10 Top-50K 0,22 thấp hơn, toàn kho 0,37 cao hơn.

**19/11/2026 — Bước 7 được duyệt: code tinh chỉnh đồng thời và chấm test**
- `run_experiments step7_tune`: lưới đồng thời quanh tham số Bước 6 (A, B: 243 tổ hợp các trọng số
  nghệ sĩ, ALS, ItemKNN, Markov; C: 100 tổ hợp do Markov dẫn, vì ablation tuần tự đã chốt ItemKNN quá
  lớn). Tham số được ghi vào `md/results/step7_params.json` **trước** khi chấm test.
- `run_experiments step7_test`: chấm test một lần; script từ chối chạy lại nếu file
  `step7_test_{A,B,C}.json` đã tồn tại. A/B chấm thêm mô hình chỉ học trên train để đo D1. C chấm cả
  4 cách (lượt cuối / mọi vị trí × Top-50K / toàn kho) cho MostPop, ALS, ItemKNN, Markov, tổ hợp.
- Tối ưu thời gian chấm C (379.170 truy vấn): đặc trưng tính theo lô và chỉ tính phần tham số dùng;
  mô hình không có thành phần dày (Markov, ItemKNN, MostPop) tính hạng chính xác từ ma trận thưa + tìm
  kiếm nhị phân trên độ phổ biến (test đối chiếu với cách tính đầy đủ: khớp tuyệt đối).
- **Lỗi phát hiện khi kiểm tra và đã sửa:** đường tính mới lấy mặc định N = 1 (thêm phiên trước vào
  ngữ cảnh) thay vì N = 0 như Bước 6 → ItemKNN ở C ra 0,087 thay vì 0,120. Sửa về N = 0; sau khi sửa,
  Markov, ALS, ItemKNN, MostPop và mô hình tổ hợp đều khớp tuyệt đối số Bước 6. 35/35 test qua.

**19/11/2026 — Kết quả Bước 7: tinh chỉnh đồng thời và CHẤM TEST (chính thức)**
- Tinh chỉnh đồng thời (validation NDCG@10): A 0,0239 → 0,0240; B 0,2053 → 0,2184; C 0,1773 → 0,2059
  (C: Markov dẫn — mk 10, ItemKNN 3, nghe lại 0,1, không ALS). Tham số chốt trong
  `md/results/step7_params.json` lúc 10:16 (A), 10:57 (B), 11:22 (C); test chấm sau đó, mỗi đề một lần
  (11:27, 11:31, 11:57) → `md/results/step7_test_{A,B,C}.json`.
- **Test A** (646 user, NDCG@10): MostPop 0,0008; BPR 0,0020; ALS gốc 0,0036; Markov 0,0056;
  ItemKNN-phiên 0,0176; **nhóm 0,0200** (KTC 95% 0,011–0,030; ALS gốc 0,001–0,007) — ×5,6 ALS gốc.
- **Test B** (646 user): MostPop 0,0002; ALS gốc 0,0018; ItemKNN 0,0923; Markov 0,0937; **nhóm 0,2174**
  (KTC 0,191–0,244), Recall@10 0,245, HitRate 34,5% — ×120 ALS gốc. Recall nhóm bài 1 / 2–4 / 5–9
  người nghe: 0,15 / 0,33 / 0,28.
- **D1** (học thêm dữ liệu val; so với chỉ học train, cùng tham số): A 0,0166 → 0,0200; B 0,1699 →
  0,2174 (khác tập truy vấn: 580 so với 646 vì D1 thêm 66 user).
- **Test C** (NDCG@10 / Recall@10): lượt cuối (42.130) — nhóm 0,184 / 0,213 (Top-50K), 0,298 / 0,347
  (toàn kho); mọi vị trí (379.170) — 0,189 / 0,219 (Top-50K), 0,301 / 0,349 (toàn kho). Markov riêng
  0,174–0,178 (Top-50K). Bài báo tốt nhất: NDCG@10 0,158, Recall@10 0,327.
- So với bài báo: NDCG@5/10/20 của nhóm cao hơn ở mọi cách chấm; Recall toàn kho @5/@10 cao hơn, @20
  thấp hơn (0,377 so với 0,404); Recall Top-50K thấp hơn ở mọi K (một nửa đáp án ngoài Top-50K).
- Validation và test gần nhau (A 0,024/0,020; B 0,218/0,217; C 0,206/0,184) → không quá khớp val.

**19/11/2026 — Mốc kiểm tra 2 và Bước 8 (báo cáo)**
- Mốc kiểm tra 2 đạt: cùng tập truy vấn cho mọi mô hình trong mỗi kịch bản (A/B 646 với D1, 580 không
  D1; C 42.130 lượt cuối, 379.170 mọi vị trí); test chỉ được đọc trong `step7_test`; tham số chốt trước
  khi chấm; seed 42; 35/35 test qua.
- `scripts/baseline_report.py` sinh `md/BASELINE_REPORT.md`, `.html` và 3 biểu đồ
  (`md/results/figures/`: ablation A/B, C so với bài báo, long tail) trực tiếp từ `md/results/*.json` —
  không chép số tay. Cài thêm `markdown-it-py` vào `.venv` (ghi vào `requirements-benchmark.txt`).

**19/11/2026 — Bước 3: thống kê tín hiệu dữ liệu**
- Slide: user yêu cầu chưa làm.
- `scripts/signal_statistics.py` → `md/DATA_SIGNALS.md` (+ HTML, 2 biểu đồ). Chỉ dùng train và truy vấn
  validation; không đọc đáp án test.
- Số đo chính: D1 — 17,8% đáp án val chưa có dữ liệu học; D2 — 59% (A) / 75% (B) đáp án thuộc nghệ sĩ
  user đã nghe, nghệ sĩ nâng trần độ phủ 82% → 97%; D3 — 47% đáp án B cùng nghệ sĩ với 3 bài đầu phiên
  so với 8% với phiên trước (A); D3c — 50% cặp liền nhau cùng nghệ sĩ, Markov top-1 đúng 22,5%;
  D4 — 86% nghệ sĩ quen là nghệ sĩ đã nghe trong năm gần nhất; D5 — cosine cùng/khác khung giờ
  0,590/0,545 (yếu); D6 — nội dung phủ 13% bài, 59% lượt nghe, dấu hiệu rò rỉ của Top-50K.
- **Đính chính trong lúc làm:** lần chạy đầu chia đôi lượt nghe ngẫu nhiên theo lượt nên D5 ra 0,856 so
  với 0,625 (bị phồng vì so một phiên với chính nó); sửa sang chia theo phiên.

**19/11/2026 — Báo cáo quy trình chọn tham số**
- User yêu cầu làm rõ quá trình chọn tham số bằng bảng/biểu đồ và đưa vào báo cáo.
- Bước 7 ban đầu chỉ lưu tổ hợp tốt nhất → thêm `run_experiments step7_log` chạy lại lưới **chỉ trên
  validation**, ghi mọi tổ hợp vào `md/results/step7_grid_{A,B,C}.json` (không ghi đè tham số đã chốt,
  không đọc test). Chạy song song B và C. Kết quả: cả ba kịch bản cho **đúng bộ tham số đã chốt** →
  Bước 7 tái lập được.
- Độ nhạy theo factors (validation, sau khi đã chấm test, `md/results/sensitivity_factors.json`):
  mô hình đầy đủ A 0,0229 / **0,0240** / 0,0236 / 0,0229 và B 0,2156 / **0,2184** / 0,2174 / 0,2158 với
  factors 32 / 64 / 128 / 256 → 64 tốt nhất, tăng factors không giúp.
- `scripts/parameter_report.py` → `md/PARAMETER_SELECTION.md` (+ HTML, 5 biểu đồ): vòng 1 bảng 18 cấu
  hình ALS + bản đồ nhiệt factors × α; vòng 2 mọi giá trị đã thử ở từng giai đoạn; vòng 3 top 10, ảnh
  hưởng từng trục, bản đồ nhiệt, đường NDCG của mọi tổ hợp; tham số cuối; độ nhạy factors. Tổng 892
  lần chấm validation. `BASELINE_REPORT.md` thêm mục “Quy trình chọn tham số”.
- Ghi nhận: nhiều trọng số ở biên lưới, nhưng điểm chỉ phụ thuộc tỷ lệ giữa trọng số (A: các ô cùng tỷ
  lệ nghệ sĩ/ALS = 10 đều 0,0240) → không phải lưới quá hẹp.

**19/11/2026 — Gộp một báo cáo duy nhất `md/REPORT.md`, lưu trữ file cũ**
- User yêu cầu gộp quy trình chọn tham số, protocol và các kết quả khác vào một báo cáo; lưu trữ các file
  md cũ.
- `scripts/build_report.py` → `md/REPORT.md` + `REPORT.html` (tự chứa, 12 hình nhúng), 8 chương: tóm tắt,
  dữ liệu, protocol, tín hiệu D1–D6, mô hình, chọn tham số, kết quả (A/B, C so với bài báo, ablation, long
  tail), kiểm soát chất lượng/giới hạn/giai đoạn 2, phụ lục.
- Nguồn: `baseline_report.parts()`, `parameter_report.section()`, `signal_statistics.section()` (nay lưu số
  đo vào `md/results/signals.json`; tính lại cho đúng các số cũ), văn bản viết tay
  `scripts/report_text/data.md` (chương 2, rút gọn từ thống kê cũ) và `scripts/report_text/protocol.md`
  (chương 3 = nội dung BENCHMARK_PROTOCOL, đánh số lại mục 1–11 thành 3.1–3.11; **luật không đổi**; từ nay
  sửa luật ở file này).
- Kiểm tra: mọi dòng bảng của BASELINE_REPORT, PARAMETER_SELECTION, DATA_SIGNALS có trong REPORT, trừ bảng
  tóm tắt 3 vòng trùng với chương 6. Không chấm lại test; tham số không đổi; 35/35 test code qua.
- Chuyển (không xóa) vào `md/archive/`: BASELINE_REPORT, PARAMETER_SELECTION, DATA_SIGNALS,
  BENCHMARK_PROTOCOL, INTERACTION_STATISTICS, CF_DATA_STATISTICS, DATASET_REPORT, CAU_HOI_GAP_CO_BENCHMARK,
  PIPELINE_EXPLANATION, SLIDE_OUTLINE. Các link tới những file này trong các mục lịch sử phía trên nay nằm
  ở `md/archive/`.

**03–05/12/2026 — Góp ý mới của cô; bàn giao app demo**
- Góp ý của cô: (1) xem lại dữ liệu vì có thể quá bias; (2) bám slide bài giảng, nhất là các buổi cuối
  (`slide/L0–L10`, thêm `L8_Evaluation Online&Offline.pdf`, `L6_..._bổ sung kiến thức.pdf`, `Recsys_lecture_note.pdf`);
  (3) gợi ý đợi đủ 3 bài thì chậm, nên cập nhật sau từng bài 1, 2, 3, 4... trong phiên.
- Quyết định với user: không thêm mô hình học mới (SASRec, LightGCN) trừ khi lấp được một lỗ hổng cụ thể; ưu tiên đánh
  giá theo L8 (độ đo ngoài độ chính xác, bias), nút khám phá, giải thích gợi ý, form cho user mới. Báo cáo thứ 5,
  10/12/2026; chốt mô hình tối 07/12, chốt code tối 08/12.
- App do thành viên khác làm, chạy trên laptop trình bày (không deploy). Bàn giao: `docs/app/HANDOVER.md`,
  hợp đồng API `docs/app/API.md`, server giả `scripts/app/mock_server.py` (chỉ cần Python, thư viện chuẩn), dữ liệu giả
  `docs/app/mock/*.json` sinh bằng `scripts/app/make_mock.py` (tên bài, lịch sử thật; danh sách gợi ý là luật đơn giản,
  không phải mô hình).
- Theo góp ý (3), API nhận `session` = 0–9 bài đã nghe trong phiên thay cho "đúng 3 bài đầu". Mô hình hiện tại không cần
  học lại: phần phiên (ItemKNN-phiên, Markov, ưa thích nghệ sĩ trong phiên, vector phiên) tính lúc gợi ý từ các bài đã có.

**05/12/2026 — Chốt cách làm phần đánh giá theo L8**
- (1) Các độ đo L8 (MAP, MRR, Precision, novelty, diversity, serendipity, tỷ lệ nghệ sĩ quen, Recall khử bias phổ biến,
  nhóm user, tách C thành bài nghe lại / bài mới) tính trên **test**, bằng cách chạy lại mô hình với đúng tham số đã chốt
  (seed 42). **Chỉ đo thêm, không chọn lại tham số**; NDCG/Recall chạy lại phải khớp `step7_test_*.json`.
- (2) Phiên có 1, 2, 4+ bài dùng trọng số của B; vẽ đường NDCG theo số bài đã nghe (0–5) trên validation. Việc chọn
  trọng số riêng cho từng độ dài phiên để xem lại sau khi có đường này.
- (3) Đánh giá online: thiết kế trong báo cáo, kèm chạy thử interleaving (Chính xác vs Khám phá) nếu app kịp; quyết định
  cuối lúc chốt code tối 08/12.
- (4) Đầu mối kỹ thuật cho người làm app: Thành.
- Bàn giao bổ sung: nút 👍/👎 (`/api/feedback`, `action` = like/dislike, kèm mã người thử) và `mode = "interleave"`:
  server tự trộn danh sách Chính xác và Khám phá theo team-draft (Radlinski et al. 2008), gắn nhãn `list` cho từng bài;
  app không tự trộn và không hiện nhãn cho người thử. Đóng gói lại `dist/app_demo_handover.zip`.

**05/12/2026 — API thật cho app demo**
- `scripts/app/recommender.py`: bộ gợi ý trực tuyến, tính đúng công thức `Hybrid` cho một yêu cầu (lịch sử + phiên
  0–9 bài, hoặc lựa chọn của user mới). Phiên 0 bài dùng tham số A, từ 1 bài dùng tham số B. Mô hình cho app học trên
  **toàn bộ log** với đúng siêu tham số đã chốt (mô hình triển khai; số benchmark vẫn chỉ lấy từ `run_experiments`).
  Học mất ~30 giây, file `cache/app_model.pkl` 444 MB.
- Kiểm tra `scripts/app/check_equivalence.py` (validation, cùng ALS chế độ tune): top-10 trùng 40/40 truy vấn ở cả A
  và B, |Δ điểm| ≤ 3,8e-6. Ghi nhận: chính `Hybrid` chấm theo lô so với chấm từng truy vấn lệch tới 1,1e-3 (nhân ma
  trận float32 khác kích thước); không ảnh hưởng thứ tự top-10 ở 40 truy vấn này.
- User mới: lựa chọn trong form → lịch sử giả (bài chọn + 5 bài nổi bật mỗi nghệ sĩ chọn) → fold-in ALS, không học lại.
- Chế độ Khám phá: tối đa 2 bài nghệ sĩ quen, mỗi nghệ sĩ mới 1 bài. Lần đầu chỉ ra 2 bài vì 500 bài điểm cao nhất
  đều là nghệ sĩ quen (thành phần ưa thích nghệ sĩ rất nặng: minh họa trực tiếp cho bias nghệ sĩ quen) → sửa: xếp hạng
  riêng nhóm nghệ sĩ mới. Giá trị 2 là tạm, chốt sau khi có đường đánh đổi (việc 2).
- Lỗi 2 giây mỗi yêu cầu khi gọi qua `localhost` trên Windows (thử IPv6 trước, server chỉ nghe IPv4) → cả hai server
  nghe IPv4 và IPv6. Sau sửa: gợi ý 0,03–0,08 giây, tìm bài ~0,12 giây.
- Quan sát cho báo cáo: sau 1 bài trong phiên, gợi ý gần như toàn bài cùng nghệ sĩ, nhiều bài đúng thứ tự album (nghe
  *Karma Police* → *Fitter Happier*, “nghe ngay sau 173 lần”): bias nghe theo album ở slide L8 tr.7.
- Gợi ý đầu phiên đã dùng toàn bộ lịch sử (trọng số giảm theo tuổi, τ = 90 ngày) + phiên gần nhất (10 bài). Đã thử
  10 / 30 / 50 bài gần nhất trên validation A: NDCG@10 0,0086 / 0,0084 / 0,0086, không khác biệt → giữ 10.

**05/12/2026 — Đánh giá và bias theo L8; gợi ý theo từng bài trong phiên; núm khám phá**
- Chương nháp `md/L8_DANH_GIA.md` (ghép vào REPORT khi tái cấu trúc theo L0). Mọi số sinh bằng script.
- Gợi ý theo số bài đã nghe (`scripts/session_curve.py`, validation, 516 truy vấn chung, quy tắc app
  A khi 0 bài, B từ 1 bài): NDCG@10 0,022 / 0,178 / 0,202 / 0,214 / 0,221 / 0,234 với 0…5 bài. Bài đầu
  của phiên tăng khoảng 8 lần; dùng tham số A cho giữa phiên chỉ được 0,024–0,030.
- Trọng số riêng theo độ dài (`session_curve.py sens`): đổi từng tham số của B ở k = 1, 2, 5, chọn trên
  chính validation. Lời tối đa +0,0017 / +0,0031 / +0,0010, KTC chứa 0 ở k = 1, 5, mỗi k thích một tham
  số khác nhau. **Khuyến nghị giữ một bộ B** — chờ nhóm quyết.
- L8 trên test (`scripts/l8_eval.py ab c`): chạy lại mô hình đã chốt, **chỉ đo thêm**. NDCG@10 khớp
  `step7_test_*.json` ở mọi mô hình của A, B, C (|Δ| < 1e-6).
  - Mô hình nhóm đứng đầu ở cả 6 metric độ chính xác (P, R, MAP, NDCG, MRR, Hit) ở A và B.
  - IPS (pᵢ ∝ (người nghe + 1)^γ, γ 0…1): thứ hạng không đổi; nhóm giảm 16% (A) / 9% (B) khi γ = 1, ALS gốc
    giảm 28% / 44%.
  - **Bong bóng nghệ sĩ quen:** 100% gợi ý của nhóm là nghệ sĩ đã nghe (đa dạng nghệ sĩ 0,15–0,18),
    trong khi 36% (A) / 25% (B) đáp án là nghệ sĩ mới.
  - Theo mức độ nghe: A nghe nhiều / ít = 0,032 / 0,007; B đều nhau 0,226 / 0,220 / 0,207.
  - C: 63% đáp án là bài nghe lại ở phiên trước, 37% bài mới, không có bài lặp trong phiên. Chỉ tính bài
    mới, nhóm vẫn đạt 0,167 (Top-50K) / 0,280 (toàn bộ), trên mức 0,158 của bài báo.
  - Serendipity theo Ge et al. trùng Precision vì MostPop gần như không trúng; thay bằng "trúng bài nghệ
    sĩ mới".
- Bias trong log (`l8_eval.py data`):
  - 10% số bài chiếm 54% lượt nghe; Gini 0,64; 90% số bài dưới 10 người nghe.
  - 10% user chiếm 32% lượt nghe; 60% lượt nghe là nghe lại.
  - 52% bài nghe liền nhau cùng nghệ sĩ; chuyển tiếp nhiều nhất *Nude* → *Weird Fishes* (426 lần, thứ tự
    album).
- Núm khám phá (`scripts/explore_curve.py`, validation): m = 0…7 bài nghệ sĩ quen. **Chốt m = 2**: giữ
  tỉ lệ trúng nghệ sĩ mới ở mức tối đa (B 1,0%) mà còn 56% NDCG của chế độ chính xác (0,123 so với
  0,218). Offline gần như không đo được giá trị khám phá → lý do cần đánh giá online.
- Online: `scripts/app/interleave_report.py` (credit team-draft = like − dislike, kiểm định dấu, Δ
  Chapelle 2012, bootstrap theo người thử; đã thử trên dữ liệu giả). Cỡ mẫu: khoảng 150 lượt có phản hồi
  thì phát hiện 65/35 với xác suất 0,96, nhưng 60/40 chỉ 0,66.
- Kiểm tra: 35/35 test tự động qua.

**06/12/2026 — Tái cấu trúc REPORT theo yêu cầu báo cáo của slide L0**
- L0 yêu cầu tài liệu báo cáo gồm: bài toán thực tế, chi tiết phương pháp, chức năng chính và cách dùng, phần dùng
  lại của người khác, khó khăn và cách vượt qua, thảo luận và hướng phát triển. REPORT cũ (8 chương, 19/11) thiếu
  chức năng hệ thống, phần dùng lại, khó khăn, và chưa có phần L8.
- Dàn ý mới (10 chương + 2 phụ lục): 1 Giới thiệu bài toán · 2 Dữ liệu và bias · 3 Tín hiệu D1–D6 · 4 Phương pháp
  (đối chiếu L2–L10, kiểu lai L7: song song có trọng số, chuyển dịch A/B theo số bài trong phiên, kết hợp ở giao
  diện) · 5 Thiết kế đánh giá (protocol cũ 3.1–3.11 → 5.1–5.11, + đối chiếu L8, đánh giá online, kiểm soát chất
  lượng) · 6 Kết quả và thảo luận (+ metric L8, C bài lặp/mới, theo từng bài trong phiên, ngoài độ chính xác, IPS,
  theo nhóm user, khám phá, học bias có phải điểm cộng) · 7 Hệ thống thử nghiệm · 8 Dùng lại · 9 Khó khăn ·
  10 Kết luận · Phụ lục A Quy trình chọn tham số (chương 6 cũ) · Phụ lục B Tham số và cách chạy lại.
- Số liệu phần L8 sinh tự động từ JSON (`scripts/l8_report.py`), không chép tay; văn bản viết tay mới trong
  `scripts/report_text/` (intro, method, method_hybrid, system, reuse, difficulties, conclusion). Sửa mọi tham
  chiếu chéo theo số chương mới. **Luật đánh giá và mọi số đã chốt không đổi.**
- Phần còn để trống: ảnh chụp app và thư viện giao diện (chương 7–8), kết quả thử nghiệm online (tự điền khi có
  `md/results/online_interleave.json`).
- Chương nháp `md/L8_DANH_GIA.md` đã ghép vào REPORT → chuyển vào `md/archive/`.
- **Quyết định (06/12):** không dùng trọng số riêng theo độ dài phiên; giữ một bộ tham số B cho mọi phiên từ 1 bài
  (lời tối đa +0,003 NDCG, trong nhiễu). Khai báo công cụ hỗ trợ trong chương 8: Thành tự xử lý.

**07/12/2026 — Lập kế hoạch kho bài mới và đánh giá online (chờ duyệt)**
- Vấn đề: người thử là sinh viên 2026, kho nhạc là 2005–2009. Bài và nghệ sĩ ngoài kho không có mối nối (vector,
  số đếm, nghệ sĩ) nên mô hình không gợi ý được (cold-start phía bài hát).
- Đo nghe thử: đoạn 30 giây của iTunes có cho khoảng 77% bài mô hình gợi ý (mẫu 70 bài; 80% / 72% với bài
  ≥5 / <5 người nghe). Kho cũ 382.727 bài nghe được qua tra khi cần, không tải file nhạc.
- Đề xuất: kệ "Bài mới" riêng, chấm bằng công thức lai hiện có, cộng thêm ưa thích nghệ sĩ mở rộng bằng nghệ sĩ
  tương tự của Last.fm (β), fold-in phía bài hát, số đếm ItemKNN/Markov cộng dồn trực tuyến. 10 gợi ý chính giữ
  nguyên mô hình đã chấm (β = 0). Chỉ đánh giá online. Không đưa Last.fm vào mô hình chính vì phải tune lại và
  similarity Last.fm gây rò rỉ tương lai.
- Kế hoạch và 9 quyết định cần chốt: `tasks/plan_new_songs_online.md`. Chưa làm code.

**07/12/2026 — Phản hồi lần 1 cho kế hoạch kho bài mới**
- Chốt: H1–H3, H1 là câu chính (Q1); kho mới khoảng 100k bài (Q3), thu qua đêm 07/12, thiếu thì dùng phần đã thu.
- Sửa: nghệ sĩ ngoài kho cũng vào hồ sơ phiên của kệ. Chỉ 10 gợi ý chính là không bị nó tác động, vì không có
  bài cũ nào của nghệ sĩ đó (trừ khi bật β, không làm). Viết lại phần vì sao không chấm lại test.
- Thêm: form khảo sát tự tìm nghệ sĩ/bài trong cả hai kho và câu hỏi chia nhóm; quyết định mới Q9 (dịch seed
  ngoài kho sang nghệ sĩ trong kho cho 10 gợi ý chính) và Q10 (thể loại có làm seed không).

**07/12/2026 — Đính chính về Last.fm trong mô hình chính**
- Bản trước nói chấm lại test thì con số "mất giá trị": quá tay. Làm được v2 (v1 + Last.fm, chọn β trên
  validation, chấm test một lần, báo cáo là thí nghiệm bổ sung). Train lại từ đầu không giải quyết việc đã thấy test.
- Rò rỉ: LastFM-1K là log của người dùng Last.fm, nên lượt nghe giai đoạn test nằm trong dữ liệu tính similarity.
  Ảnh hưởng nhỏ (1.000 trên hàng chục triệu người dùng), ghi là hạn chế. Rào cản chính là thời gian.
- Thêm quyết định Q11 (làm v2 hay để hướng phát triển). Ghi rõ: mô hình hiện không dùng thể loại; metadata top-50K
  (tag, 81 thể loại) để dành giai đoạn 2.

**07/12/2026 — Đánh giá khả thi v2 (Last.fm + thể loại)**
- Yêu cầu: bản app test là bản tốt nhất có thể. Đo lúc 10:00: chấm một cấu hình validation khoảng 7–10 giây; chấm
  test A/B khoảng 4–5 phút, C khoảng 26 phút.
- Thể loại có sẵn ở top-50K (cột `genre`, `tags`), gom theo nghệ sĩ: 4.200 nghệ sĩ, phủ 80% lượt nghe (2.000 nghệ
  sĩ đầu phủ 95%). Last.fm getTopTags bù phần thiếu.
- Thiết kế v2: thêm β (nghệ sĩ tương tự) và gen_w · cos(hồ sơ thể loại, thể loại nghệ sĩ). Chọn trên validation,
  cổng quyết định trước khi chấm test một lần. Nếu thắng thì hai danh sách dùng chung mô hình; thể loại cũng làm cầu
  nối cho nghệ sĩ mới không có nghệ sĩ tương tự trong kho.
- Kết luận: khả thi trong ngày nếu có key trước khoảng 11:00. Lịch và cổng ở `tasks/plan_new_songs_online.md` 1.6, 8.

**07/12/2026 — Kế hoạch bản 2: thay Last.fm bằng Deezer (chờ duyệt)**
- Last.fm bắt buộc tài khoản Pro từ 01/12/2026 cho key mới và các hàm nghệ sĩ tương tự/tag. Trang tạo key còn bị
  tường lửa chặn. Quyết định không dùng.
- API Deezer miễn phí, không cần key, đã gọi thử: nghệ sĩ tương tự (thứ hạng, tối đa 20), bài nổi bật có nghe thử
  30 giây, thể loại theo album. Giới hạn khoảng 50 lần gọi mỗi 5 giây, nhanh hơn iTunes khoảng 30 lần.
- Viết lại `tasks/plan_new_songs_online.md` thành bản 2: v2 (nghệ sĩ tương tự Deezer + thể loại, cổng quyết định
  trên validation), kho mới 100k từ Deezer, kệ, nghe thử, form, quyết định mới Q12 (tìm trực tiếp Deezer). Rò rỉ
  nhỏ hơn Last.fm vì LastFM-1K không phải người dùng Deezer. Chưa chạy gì.

**07/12/2026 — Đo khớp tên nghệ sĩ với Deezer**
- Mẫu 60 nghệ sĩ mỗi nhóm, khớp chặt tên sau chuẩn hóa: top 1–500 98%, 501–2.000 98%, 2.001–10.800 93%
  (khoảng 97% lượt nghe). Có danh sách tương tự: 56, 58, 50/60. Có thể loại từ một album: 54, 47, 16/60.
- Quyết định (user): làm v2 đầy đủ, nghệ sĩ tương tự + thể loại. Thể loại nhóm đuôi yếu: ưu tiên bộ dữ liệu, Deezer
  xét nhiều album, thiếu thì thành phần thể loại bằng 0.

**07/12/2026 — Duyệt kế hoạch bản 2**
- Duyệt toàn bộ khuyên ở mục 10. Nghe nhạc: đoạn 30 giây cộng nút "Nghe đầy đủ" mở YouTube ở tab mới.
- Thể loại: bảng chung khoảng 20 thể loại theo danh mục Deezer. Validation chọn giữa bảng thô và bảng thô + 100 tag
  chi tiết của bộ dữ liệu (chỉ ở kho cũ). Kệ bài mới luôn dùng bảng thô.
- Đánh giá lại v2 theo hai giai đoạn trên validation: chọn tham số mới, rồi chọn lại toàn bộ trọng số. Không train
  lại ALS/ItemKNN/Markov vì hai thành phần mới chỉ cộng vào tổng điểm. Cổng, rồi chấm test một lần.

**07/12/2026 — Duyệt lại hệ thống, bổ sung kế hoạch**
- Chạy API thật với người dùng mới: chế độ chính xác cho 10/10 bài của nghệ sĩ đã chọn (Radiohead/Coldplay/Muse →
  chỉ Radiohead, Muse; nghe 1 bài Radiohead → 10/10 Radiohead). Chế độ khám phá thì đa dạng. Nguyên nhân: phạt
  khoảng 46 điểm cho nghệ sĩ chưa nghe, tham số chọn cho người có lịch sử dài.
- Đã duyệt: luôn dùng v2 (v2 chứa v1); thêm ε, giới hạn m bài mỗi nghệ sĩ vào grid; mô phỏng người dùng mới trên
  validation/test (seed 3 nghệ sĩ + 3 bài), bộ tham số riêng cho người mới; form 3–10 nghệ sĩ, 0–10 bài vào lịch
  sử; phiên không giới hạn, mô hình dùng 9 bài gần nhất; 👍/👎 có tác dụng, `/api/listen`; gộp tên nghệ sĩ ở lớp
  tìm kiếm theo mã Deezer; hạn chế offline với bài mới đưa vào hướng multimodal (17,8% đáp án A chưa có dữ liệu học).
- Phát hiện thêm: tên nghệ sĩ trùng/viết sai trong kho (ví dụ "Rhianna" và "Rihanna").

**07/12/2026 — Code v2 (chưa chọn tham số)**
- `scripts/external/deezer_fetch.py`: thu Deezer cho 16.145 nghệ sĩ ≥3 người nghe (94% lượt nghe), chạy nền, khớp
  khoảng 99%. `scripts/bench/v2_signals.py`: ma trận nghệ sĩ tương tự S, thể loại thô (20 thể loại Deezer) và chi
  tiết (tag bộ dữ liệu), nhóm tên cùng mã Deezer.
- `hybrid.py`: thêm beta, art_eps, gen_w, gen_var (tắt mặc định); `evaluate.recommend`: max_per_artist.
  `scripts/bench/cold.py`: mô phỏng người dùng mới. `scripts/v2_experiments.py`: tune/robust/lock/test.
- Kiểm tra: v1 qua code mới ra đúng số đã khóa (val A 0,0240, B 0,2184). 41/41 test qua.
- Đo trên v1 (validation): top 10 chỉ có 1,83 nghệ sĩ (A), 1,50 (B), 0% nghệ sĩ người dùng chưa nghe; người dùng
  mới mô phỏng NDCG@10 A 0,0053 (so với 0,024 khi có lịch sử).
- App: `recommender.py` dùng v2 và bộ tham số người mới khi có `v2_params.json`; phiên không giới hạn (cửa sổ 9 bài);
  form = seed vào lịch sử và phiên gần nhất; giới hạn mỗi nghệ sĩ; lý do mới `similar_artist`, `genre`.
  `api_server.py`: bỏ lỗi phiên >9 bài, thêm `disliked`, `/api/listen`. `check_equivalence.py`: app = bench cho v1,
  v2, người mới (40/40 truy vấn mỗi loại). API.md cập nhật.

**07/12/2026 — Thiết kế kho bài mới theo vùng, kệ 5 bài**
- Vì sao: người thử 18–30 tuổi ít nghe nhạc 2005–2009; nhóm muốn tập trung US-UK (tiếng Anh), sau đó V-pop, K-pop.
- Quyết định: kho mới khoảng 200k bài (trước là 100k), hạn mức nhóm A (nghệ sĩ kho cũ còn hoạt động) 30k, US-UK
  110k, V-pop 30k, K-pop 30k; phần thừa chuyển sang US-UK. Kệ bài mới 5 bài (trước là 3).
- Cách thu (`deezer_fetch.py newcat`): nghệ sĩ nhóm B từ playlist Deezer theo từ khóa vùng và danh sách tương tự
  (ưu tiên: bài trong playlist, nghệ sĩ tương tự của nghệ sĩ mới đã thu, rồi tương tự của nghệ sĩ kho cũ, cộng theo
  số fan). `chart/{thể loại}` của Deezer trả cùng một danh sách nên bỏ. Vùng theo chữ viết. Lọc ≥1.000 fan, có
  album từ 2018, bài từ album từ 2010, tối đa 20 bài/nghệ sĩ, bỏ trùng mã bài và trùng bài kho cũ.
- Chạy thử hạn mức nhỏ: 963 bài, nghệ sĩ đúng vùng (US-UK: Bruno Mars, Ariana Grande, Olivia Rodrigo; V-pop: Sơn
  Tùng M-TP, Đen, Vũ.; K-pop: BTS, BLACKPINK, Stray Kids). Lỗi nhỏ còn lại: vài "nghệ sĩ" là tên chương trình (Rap
  Việt), vài bài không có ngày phát hành vẫn giữ. Bản đầy đủ đang chạy nền → `cache/deezer/new_catalog.jsonl`.
- Kế hoạch `plan_new_songs_online.md` mục 11 và các chỗ 100k/3 bài đã sửa.

**07/12/2026 — Kho mới: ba tầng phổ biến, chỉ nghệ sĩ gần đây**
- Yêu cầu: kho 200k có cả nghệ sĩ nổi tiếng lẫn ít phổ biến, nhưng đều là nghệ sĩ gần đây. Bản trước xếp hàng theo
  số fan nên tầng ít phổ biến gần như không vào, và chỉ cần một album từ 2018 nên nghệ sĩ đời cũ vẫn lọt.
- Đo số fan Deezer: US-UK nổi tiếng 2–20 triệu, tầm trung 150–500k (Clairo, beabadoobee), nhỏ vài nghìn; K-pop BTS
  3,9 triệu, NewJeans 361k; V-pop Sơn Tùng M-TP 26k, Đen 8k, Vũ. 1,3k → ngưỡng tầng phải riêng từng vùng.
- Quyết định (đã duyệt): ba tầng theo vùng, chia bài 40/35/25, 25/15/8 bài mỗi nghệ sĩ; "gần đây" = còn phát hành
  từ 2022 và ra mắt từ 2010; ngoại lệ cho tầng nổi tiếng ra mắt sớm hơn (chỉ lấy bài từ 2015). Chi tiết ở
  `plan_new_songs_online.md` mục 11.
- Sửa khi chạy thử: `artist/top` của Deezer chỉ trả 1 bài cho một số nghệ sĩ (wave to earth, Gus Dapperton) → lấy
  thêm từ album nhiều fan nhất; nghệ sĩ EDM phương Tây lọt vào V-pop qua playlist "edm viet" → V-pop phải có chữ
  Việt có dấu trong tên nghệ sĩ hoặc tên bài.
- Sửa thêm: nhóm A có Queen, Michael Jackson nhờ bản tái phát hành sau 2010 (bài cũ, ngày mới) → bỏ album tuyển tập
  và bài/album remaster, live, deluxe, anniversary, "version"; nghệ sĩ kho cũ nhiều cách viết cùng mã Deezer chỉ thu
  một lần. Chạy thử lần 2 (1.065 bài): đủ 25/15/8 bài mỗi nghệ sĩ, vùng đúng, 2/3 số bài phát hành từ 2019.
  Bản đầy đủ chạy nền từ 12:13 → `cache/deezer/new_catalog.jsonl`.

**07/12/2026 — Thu Deezer cho kho cũ xong; chọn tham số v2 (validation, chưa khóa)**
- Kho cũ: 15.489/16.145 nghệ sĩ khớp Deezer (96%). Tín hiệu v2 dựng lại: 93,1% lượt nghe có thể loại, 90,6% có
  nghệ sĩ tương tự.
- A và B (user có lịch sử): v2 không hơn v1 — A 0,0240 → 0,0241, B 0,2184 → 0,2197, KTC chênh lệch chứa 0; tham số
  tốt nhất tắt nghệ sĩ tương tự và thể loại. Các núm mới đổi độ chính xác lấy đa dạng (A, β = 1: NDCG −24%, nghệ sĩ
  khác nhau trong top 10 1,8 → 2,9, 13% nghệ sĩ chưa nghe). Giải thích: lịch sử dài đã đủ tín hiệu nghệ sĩ; đáp án
  offline chủ yếu nghệ sĩ quen; exploration bias (L8). Chương 6 (v1) không phải tính lại.
- Acold (người mới mô phỏng) sơ bộ: 0,0068 → 0,0083 với β = 2 và thể loại; Bcold đang chạy.
- Kho mới: V-pop trên Deezer rất mỏng (lượt chính chỉ tìm được 113 nghệ sĩ, 1.167 bài). Đã duyệt lượt bổ sung V-pop
  (`deezer_fetch.py vpop`): khoảng 70 tên nghệ sĩ V-pop tra trực tiếp và thêm từ khóa playlist, cùng ngưỡng và quy
  tắc, ghi `cache/deezer/new_catalog_vpop.jsonl` (gộp với file chính, bỏ trùng mã nghệ sĩ/bài khi nạp).
- Phạm vi sửa báo cáo (đối chiếu L0, L8): thêm v2 và người mới (1.2, 1.3, chương 4–6), viết lại 4.4 và 5.13 (kệ 5 bài,
  kho 200k), bias của kho mới (2.4), Deezer ở chương 8, khó khăn mới ở chương 9; số v1 giữ nguyên.

**07/12/2026 16:25 — Chọn tham số v2 xong cả 4 kịch bản (validation), CHỜ DUYỆT khóa và chấm test**
- NDCG@10 validation v1 → v2: A 0,0240 → 0,0241 (KTC chênh lệch chứa 0); B 0,2184 → 0,2197 (chứa 0); Acold 0,0068 →
  0,0088 (chứa 0; nghệ sĩ khác nhau trong top 10 2,00 → 3,59, nghệ sĩ chưa nghe 0,3% → 54%); Bcold 0,2165 → 0,2211
  (KTC 0,0005–0,0088, có ý nghĩa). File: `md/results/v2_val_{A,B,Acold,Bcold}.json`.
- Tham số: A, B tắt nghệ sĩ tương tự và thể loại (= v1). Acold β 4 (biên lưới), gen_w 0,5 fine, art_eps 1e-3,
  w_song 1. Bcold β 0,25, gen_w 0,5 coarse, knn_w 2, art_prefix 10, w_song 3.
- Độ vững (12 cách chọn seed, `robustness` + `robustness_extra` trong file val): Bcold v2 thắng 12/12. Acold thắng
  khi seed là nghệ sĩ nghe nhiều; seed ngẫu nhiên thì trung bình bằng nhau (6 lần gieo, 3 thắng 3 thua, dao động
  0,0016–0,0094) → Acold: độ chính xác không kém, đa dạng tốt hơn rõ.
- Đường cong người mới (`md/results/session_curve_cold.json`, 516 truy vấn chung): v2 0,005 / 0,182 / 0,209 / 0,219 /
  0,225 / 0,230 cho 0–5 bài; người có lịch sử 0,022 / 0,178 / …; sau 1 bài người mới ngang người có lịch sử.
- Sự cố: Acold chạy lại 2 lần do hết bộ nhớ commit (lần đầu do chạy thử song song); đã tắt SQL Server.
- Đề xuất chờ duyệt: khóa v2 cho cả 4 kịch bản (A, B thực chất = v1), không mở rộng lưới Acold (nhiễu), rồi
  `v2_experiments lock` → `test A B Acold Bcold` (một lần) → dựng lại `app_model.pkl` → `check_equivalence`.
- Kho mới lúc 16:22: 126,3k bài (A 30,3k, US-UK ~77k, K-pop ~15k, V-pop 1,3k). Lượt V-pop bổ sung đã sửa 3 lỗi (Deezer
  gộp người trùng tên → ngày ra mắt ảo; single 1 bài → lấy tới 12 album; đ/ẹ/ọ không riêng tiếng Việt). Nghệ sĩ bị
  loại ghi `cache/deezer/new_catalog_rejected.txt` để chạy tiếp không gọi lại.
- 16:59: lượt V-pop bổ sung tự dừng (hết ứng viên đạt ngưỡng) — V-pop cả kho chỉ 1.290 bài (nổi tiếng 261, tầm trung
  408, ít phổ biến 621). Deezer quá mỏng với V-pop ở ngưỡng đã duyệt. Kho mới 151,7k bài (A 30,3k, US-UK 100k, K-pop
  20,1k). Lượt chính chạy lại ở 9,5 lượt/giây.

**07/12/2026 17:08 — Duyệt và khóa v2, chấm test một lần**
- Nhóm duyệt khóa v2 cả 4 kịch bản theo đúng kết quả giai đoạn 2 (A, B: tín hiệu mới tắt, chỉ cân lại trọng số cũ).
  Khóa `md/results/v2_params.json` lúc 17:08:13; test chấm 17:08:53 (A), 17:09:22 (B), 17:09:49 (Acold), 17:10:18 (Bcold),
  `md/results/v2_test_*.json`, script từ chối chấm lại.
- NDCG@10 test v1 → v2 (646 truy vấn mỗi kịch bản; v1 khớp số chấm 19/11: A 0,0200, B 0,2174):
  A 0,0200 → 0,0198 (−0,7%, KTC chênh lệch −0,0008…0,0005, không khác); B 0,2174 → **0,2238** (+2,9%, KTC 0,0027…0,0104,
  có ý nghĩa — chỉ do Markov 1 → 0,5); Acold 0,0035 → 0,0049 (+42%, KTC −0,0016…0,0057, không chắc; nghệ sĩ khác nhau
  1,95 → 3,66, nghệ sĩ chưa nghe 0,4% → 55,6%); Bcold 0,2169 → **0,2223** (+2,5%, KTC 0,0014…0,0096, có ý nghĩa).
- Test khớp validation về chiều và độ lớn ở Acold, Bcold; B có ý nghĩa trên test dù validation chưa (KTC validation chứa 0).
- App: dựng lại `cache/app_model.pkl` với tham số đã khóa (app giờ dùng v2 và tham số người mới). `check_equivalence`:
  A/B × v1/v2/người mới, 40/40 top-10 trùng, |Δ| ≤ 7,6·10⁻⁶. 41/41 test tự động qua.
- V-pop: nhóm duyệt hạ ngưỡng fan V-pop từ 150 xuống 20 (Deezer quá nhỏ ở VN); lượt V-pop chạy lại với ngưỡng mới.

**07/12/2026 17:35 — Kiểm tra nghe thử và phát hiện lỗi phân vùng kho mới**
- Nghe thử: lấy mẫu 60 bài (6 bài mỗi vùng/tầng), xin link mới theo mã bài và tải thử: 57/60 ra âm thanh (audio/mpeg).
  3 bài K-pop (iKON, WOODZ, lIlBOI) có `readable=false` — Deezer chặn theo vùng → app phải kiểm tra khi phát và lùi về
  link YouTube.
- Lỗi phân vùng: trong mẫu, khoảng một nửa nhãn "K-pop" là nghệ sĩ phương Tây/Nhật/Brazil (lọt qua danh sách tương tự
  vì ngưỡng fan K-pop thấp) và khoảng một nửa nhãn "US-UK" không phải tiếng Anh (rap Pháp, Đức, Latin, Brazil) vì quy tắc
  cũ coi mọi tên không có chữ châu Á là US-UK. Ước lượng thô bằng heuristic: ~45k/107k bài US-UK nghi không phải tiếng
  Anh. Đã dừng lượt thu chính để không tốn thêm lượt gọi; sửa và gán lại vùng tối 07/12 (todo 11e0).
- Quyết định của nhóm (17:40): nhạc không phải tiếng Anh giữ thành nhóm **"Quốc tế"** tối đa 10% kho, chỉ tầng nổi
  tiếng; **hạ ngưỡng fan K-pop** để thu thêm (đi kèm điều kiện nhận diện K-pop chặt: Hangul / album Asian Music / nguồn
  playlist K-pop).
- Nhúng vào app: link nghe thử Deezer trả `206 audio/mpeg`, có `Access-Control-Allow-Origin: *`, không chặn khi gọi từ
  trang localhost → phát được bằng thẻ `<audio>`. Link hết hạn sau **15 phút** → server phải xin link mới theo mã bài
  ngay lúc bấm ▶ (`/api/preview`), lỗi thì xin lại một lần, bài `readable=false` thì chỉ hiện nút YouTube.
- Sửa phân vùng (`deezer_fetch.py`, 17:50): ngôn ngữ nghệ sĩ từ tên bài (từ thông dụng Anh/Tây Ban Nha/Bồ Đào Nha/Pháp/
  Đức/Ý + chữ có dấu) và thể loại album (Latin, Brazil, châu Phi, Ấn Độ); không cài được thư viện nhận diện ngôn ngữ
  nên dùng quy tắc tự viết — thử 39 nghệ sĩ mẫu đều đúng hướng (sai số: vài nghệ sĩ Hàn tên bài tiếng Anh → US-UK).
  K-pop cần Hangul / ≥30% album Asian Music / nguồn playlist K-pop; ngưỡng fan K-pop 500 → 100. Vùng "intl" chỉ tầng
  nổi tiếng, tối đa 20k bài.
- `relabel` (bản sao lưu `new_catalog_before_relabel.jsonl`, bản ghi bị loại `new_catalog_dropped.jsonl`): giữ 121.521
  bài (A 30.320, US-UK 67.618, K-pop 5.363, V-pop 1.388, Quốc tế 16.832), loại 39.061 bài (nhạc ngoài tiếng Anh không
  thuộc tầng nổi tiếng, nghệ sĩ phương Tây nhỏ từng bị gắn K-pop). Lượt thu chính chạy tiếp theo quy tắc mới.
- Quyết định của nhóm (18:00): **kho mới dừng ở khoảng 150k bài**, phần còn lại chỉ bổ sung K-pop và V-pop cho đa
  dạng. US-UK, Quốc tế, nhóm A giữ nguyên mức hiện có. Lượt chính: `newcat --only kpop --total 150000`; V-pop do lượt
  `vpop` (ngưỡng 20 fan) đảm nhận; thiếu thì không dồn sang US-UK.
- 17:55: lượt K-pop (ngưỡng 100) hết ứng viên — K-pop 9.656 bài. 18:01: kho 126.581 bài (A 30.320, US-UK 67.618,
  Quốc tế 16.807, K-pop 9.656, V-pop 2.180).
- Quyết định của nhóm (18:05): dừng V-pop (2.180 bài), **hạ ngưỡng K-pop xuống 10 fan**, chạy một lượt vét hết K-pop
  (thử lại cả nghệ sĩ K-pop từng bị loại vì dưới ngưỡng cũ) rồi **dừng thu**. Không thu thêm US-UK.
- 18:16: lượt vét K-pop hết ứng viên (+1.101 bài). **Kho mới chốt 127.687 bài** (bỏ trùng giữa 2 file): A 30.320,
  US-UK 67.618, Quốc tế 16.807, K-pop 10.757, V-pop 2.185. Đã dừng thu. Còn lại: gộp `new_catalog.jsonl` +
  `new_catalog_vpop.jsonl` khi nạp vào recommender (thứ Ba).

### 07/12/2026 tối — v2 cho kịch bản C, kho mới + kệ trong app, báo cáo v2
- Nhóm chọn (20:30): **cách (2)** cho C — thêm núm v2 vào C v1, chọn trên validation C, chấm test một lần; và đồng ý
  đo thêm "trúng bài của nghệ sĩ mới" cho Acold (đo lại tham số đã chốt, không chọn lại). Báo cáo nộp sáng thứ Tư,
  pilot app khoảng 30 người ngày thứ Ba → làm xong phần còn lại trong tối nay.
- `scripts/v2_c.py` (tune / lock / test): lưới 1a art_w × art_prefix × β × gen_w (72), 1b art_eps × gen_var × mức
  β/gen_w, 2 nhân ×{0,5; 1; 2} knn_w, mk_w, rep_w, art_w; báo cáo thêm chỉ số trên truy vấn có đáp án là bài mới
  với user (64,3% đáp án validation C là bài nghe lại). Không dùng giới hạn bài/nghệ sĩ (C xếp hạng một đáp án).
  Sửa nhỏ `run_experiments._C.ranks`: `gen_w` thuộc nhóm thành phần dày (trước đó gen_w ≠ 0 mà art_w = 0 sẽ đi nhầm
  đường thưa và bị bỏ qua; không ảnh hưởng số cũ vì v1 có gen_w = 0).
- **Kho mới vào app** (`scripts/app/new_catalog.py`, `api_server.py`): 127.694 bài (bỏ trùng theo mã Deezer và tên),
  chung dãy mã với kho cũ (`song_id` ≥ 382.727). Kệ 5 bài = team-draft "theo gu" (thành phần nghệ sĩ + thể loại v2,
  tham số Acold, áp lên nghệ sĩ Deezer) với "phổ biến". Đối chứng phổ biến lấy theo **số fan nghệ sĩ, lần lượt từng
  vùng**: xếp theo rank bài của Deezer thì toàn rap Pháp (Deezer lệch người nghe Pháp). Tìm hai kho không phân biệt
  dấu ("son tung" ra Sơn Tùng). Nghệ sĩ chỉ có ở kho mới trong form được dịch sang ≤3 nghệ sĩ kho cũ (tương tự Deezer,
  ≥30 người nghe; không có thì cùng thể loại) cho 10 gợi ý chính; kệ dùng lựa chọn thật. Lỗi tìm thấy khi thử:
  BLACKPINK dịch nhầm sang "Lisa & Kmp" (khớp tên sai) → thêm ngưỡng người nghe; kệ ban đầu dùng nghệ sĩ dịch thay vì
  lựa chọn thật → sửa. `/api/preview/{id}`: link Deezer mới mỗi lần ▶ (kho cũ tra theo tên), giữ 10 phút, không có thì
  link YouTube. Log mọi danh sách hiển thị vào `online_impressions.jsonl`. `interleave_report.py` phân tích cả kệ
  (model/popular) và biến thể tính nghe ≥15 giây. 43/43 test.
- Tài liệu: `docs/app/API.md` (mục "Kho mới, kệ và nghe thử"), `docs/app/HANDOVER.md` (Mức 4 cho buổi thử).
- Báo cáo: `scripts/v2_report.py` sinh mục 1.2 (v2), 4.5 (v2), 4.6 (kệ), 5.13 (thử nghiệm kệ), 5.15 (quy trình v2,
  người mới), 6.2 (C với v2, khi đã chấm), 6.11 (kết quả v2, độ vững, đường cong người mới), 7.5 (kho mới); sửa tay
  4.4, chương 7–10; số test 43. Thống kê kho: `md/results/new_catalog_stats.json`.
- **C v2, validation (21:52, 171 cấu hình):** NDCG@10 Top-50K 0,2059 → 0,2090 (KTC chênh lệch [0,0015; 0,0048]), toàn
  kho 0,3443 → 0,3502, đáp án bài mới với user 0,1922 → 0,1965. Tham số: art_w 1, art_prefix 5, gen_w 4 (coarse, mép
  lưới nhưng 2→4 gần như không đổi), β = 0, knn_w 3 → 1,5, rep_w 0,1 → 0,2, mk_w 10. Nhóm duyệt (bộ tốt nhất
  validation), **khóa 21:58:08** vào `v2_params.json` mục "C".
- **C v2, test chấm một lần (22:07:37, 42.130 truy vấn bài cuối phiên):** v1 chạy lại khớp số 19/11. Top-50K NDCG@10
  0,1837 → 0,1863 (KTC [0,0021; 0,0031]), Recall@10 0,2126 → 0,2169; toàn kho 0,2980 → 0,3057 (KTC [0,0069;
  0,0085]), Recall@10 0,3466 → 0,3613; đáp án bài mới với user (15.768 truy vấn) Top-50K 0,1666 → 0,1684, toàn kho
  0,2804 → 0,2871. Có ý nghĩa, mức tăng nhỏ. `md/results/v2_test_C.json`.
- **Đo thêm 11g (21:55, test, tham số đã khóa, NDCG khớp lần chấm):** trúng bài của nghệ sĩ người dùng chưa biết —
  v1 0 ở cả 4 tình huống; v2 chỉ Acold trúng 8/624 truy vấn (0 ở A, B, Bcold). `md/results/v2_test_newartist.json`.

### 07/12/2026 khuya — ba chế độ của app (quyết định của nhóm)
- **Vì sao:** user dùng lâu cũng nên được gợi ý nghệ sĩ tương tự, nhưng trên validation β không được chọn cho A, B,
  C (mô hình chính v2 khóa β = 0 với user có lịch sử). Thay vì đổi mô hình chính, dành **chỗ cuối danh sách** cho
  nghệ sĩ người dùng chưa biết.
- **Ba chế độ:** `accurate` = 10 + 0 (mô hình chính v2, không đổi); `balanced` = 7 + 3; `explore` = 2 + 8. Bài khám
  phá: nghệ sĩ không có trong lịch sử, lựa chọn hay phiên; mỗi nghệ sĩ 1 bài; xếp theo điểm của mô hình nhưng với
  bộ núm của Acold (β 4, art_eps 1e-3, gen_w 0,5 thể loại chi tiết). Đặt cuối danh sách, không gắn nhãn riêng.
- **Đo trên validation** (`md/results/discover_slots.json`): 7 + 3 giảm NDCG@10 khoảng 6–7% (A 0,0241 → 0,0226;
  B 0,2197 → 0,2036), tỉ lệ nghệ sĩ mới 0 → 30%, số nghệ sĩ khác nhau ~1,5–2 → ~4,5. 2 + 8: A 0,0120, B 0,1254.
  Chọn theo nghệ sĩ tương tự hay theo điểm chính: NDCG như nhau, điểm chính chọn bài phổ biến hơn 3–4 lần
  (`md/results/discover_explore_compare.json`) → giữ nghệ sĩ tương tự.
- **Thử nghiệm online:** `mode = interleave` trộn cả ba chế độ (team-draft multileaving, Schuth và cộng sự 2014);
  `interleave_report.py` so từng cặp (👍 − 👎, kiểm định dấu, bootstrap theo người thử).
- **Sửa lỗi:** app chỉ lấy ứng viên khám phá trong top 50·d bài nên 2 + 8 chỉ ra 5 nghệ sĩ mới; nay chọn bài tốt
  nhất của từng nghệ sĩ trên mọi bài có điểm → đúng 2 + 8 và 7 + 3 (thử với API, 0,5 giây/lượt).
- Kiểm tra: `check_equivalence` 40/40 ở cả 6 bộ (Δ tối đa 7,6e-6), 43 test qua. Server giả có thêm `balanced`.
- Tài liệu: `docs/app/API.md` (trường `mode`, `discover`, `items[].discover`, `list`, mục trộn), `HANDOVER.md` (công
  tắc ba nấc, mặc định nên để `balanced`), báo cáo 6.8 (trỏ tới 6.11), bảng chức năng chương 7; build lại báo cáo.

### 07/12/2026 khuya — người thử tự tạo tên
- **Vì sao:** nhóm không muốn phát mã người thử trước (giới hạn số người); tên chỉ dùng để phân biệt người thử.
- **Làm:** `POST /api/register`, `POST /api/login` nhận `{"name"}`, không mật khẩu, không lưu gì khác. Trùng tên khi
  giống nhau bỏ dấu, hoa thường, dấu cách (409 `NAME_TAKEN`); `login` trả lại tên lúc đăng ký. Logic chung ở
  `scripts/app/testers.py`; API thật ghi `md/results/online_testers.jsonl` (theo `--logs`), server giả giữ trong bộ
  nhớ; `/api/health` có `testers`. Thử qua HTTP (201 / 409 / 200 / 404 / 400), 44 test qua.
- **Chốt sau đó (nhóm):** mọi người mở **cùng một link**, không gõ tên. `register` với `{}` cấp mã ẩn danh tăng dần
  `tester_01`, `tester_02`, … (nhớ qua khởi động lại; tên tự đặt dạng `tester_số` bị từ chối để không trùng). App
  lưu mã vào `localStorage`; mỗi trình duyệt là một người thử. Tên tự đặt và `login` vẫn giữ làm tùy chọn. Thử 10
  người mở cùng lúc: 10 mã khác nhau. 45 test qua.
- Tài liệu: `docs/app/API.md` (mục mới), `HANDOVER.md` (không hỏi mã, tự cấp mã, lưu `localStorage`), bảng chức
  năng chương 7.

### 08/12/2026 — thiết kế pilot đối chiếu slide L8
- **Đối chiếu L8** (`slide/L8_Evaluation Online&Offline.pdf`, `L8_Đánh giá hệ thống gợi ý`): pilot là interleaving
  (tr.15); không dùng A/B hay bandit vì quá ít người (tr.14); thứ tự chế độ ngẫu nhiên mỗi vòng giảm position
  bias (tr.7). Nhóm chốt bổ sung theo tr.16: **nhiều metric** (tỷ lệ 👍, tỷ lệ 👎, tỷ lệ nghe ≥ 20 giây, số bài
  nghệ sĩ mới được 👍, theo từng chế độ) và **chia nhóm** người thử (kho cũ / kho mới, theo việc API có phải dịch
  nghệ sĩ đã chọn hay không). Báo cáo 5.13 có mô tả nghiên cứu (đối tượng, phương pháp, bối cảnh — tr.6 file
  chính) và giới hạn (tr.13, 16, 29); số người chốt sau. **Không đo sự hài lòng.**
- **Kịch bản (chốt):** chọn 3 nghệ sĩ + 3 bài; mỗi vòng chấm **đủ 10/10** bài danh sách chính bằng 👍/👎 (▶ nghe
  thử bài chưa biết), bấm **+** đưa một bài vào phiên (tính là 👍) → danh sách mới. 👍/👎 không đổi danh sách.
  **Không có nút bỏ qua** (nhóm: chấm theo tên bài khi không nghe thử được cũng là thái độ thật với app gợi ý).
  Mục tiêu 10 vòng (khớp phiên 10 lượt của dữ liệu và cửa sổ 9 bài của mô hình), ít nhất 5. Kệ giữ làm phụ: chấm
  tùy chọn, frontend làm sau cùng, không kịp thì gửi `"shelf": false`. Thành viên nhóm không làm người thử.
- **Đường cong online theo vòng:** `interleave_report.py` thêm `by_round` (metric theo số bài đã có trong phiên,
  0–9); báo cáo 5.13 có bảng tương ứng mục 6.4 (offline chỉ đo được đến 5 bài). 47 test qua.
- Tài liệu: HANDOVER Mức 4 viết lại (thứ tự ưu tiên, bảng nút, kịch bản, lời dặn, lệnh chạy buổi thử với
  cloudflared); API.md: 👍/👎 chỉ chấm, nút + mới đổi phiên.
- **Bỏ lý do trong buổi thử (nhóm chốt, tránh bias):** lý do "X giống Y" lộ bài của chế độ khám phá. Ở
  `mode = interleave` server bỏ `reasons`, `known_artist`, `discover`, `score` khỏi phản hồi (sau khi ghi log),
  cả API thật lẫn server giả (`mock_server.blind`). Chế độ demo vẫn có lý do. 48 test qua.
- **Code:** ngưỡng nghe tích cực 15 → 20 giây; `interleave_report.py` thêm `metrics` và `groups`, đọc/ghi cạnh
  file log được chỉ định; impression ghi thêm `discover` (danh sách chính) và `known_artist` (kệ; trước đây kệ
  chỉ có cờ `cold` luôn bằng true). 46 test qua; chạy thử đầu cuối trên log giả ở thư mục nháp.

### 08/12/2026 — pilot chuyển sang A/B; đối chiếu hướng đi với slide L0 và L8
- **Quyết định (nhóm):** bỏ mô hình chính khỏi pilot; so **Cân bằng (7 + 3)** với **Khám phá (2 + 8)** bằng **A/B**:
  mỗi người thử được gán một chế độ và thấy chế độ đó suốt buổi. Khi dùng bình thường app vẫn có đủ ba chế độ.
  Lý do (nhóm nêu): trộn 7 + 3 với 2 + 8 thì danh sách nào cũng thành khoảng 6 + 4, nên không so được hai *tỷ lệ*;
  tỷ lệ là tính chất của cả danh sách.
- **Code:** `scripts/app/testers.py` gán chế độ lúc `register` theo khối 2 (mỗi cặp người đăng ký liên tiếp có một
  người mỗi bên, thứ tự ngẫu nhiên), lưu cùng tên trong `online_testers.jsonl`, không trả về app. `/api/recommend`
  có `mode = "pilot"` (cần `tester`; phản hồi ghi `"mode": "pilot"`, mỗi bài có `list` = chế độ); `mock_server.blind`
  bỏ thêm chế độ khỏi phản hồi. `interleave_report.py` thêm `ab`: tỷ lệ 👍 của từng người thử trên danh sách chính,
  so hai nhóm bằng kiểm định hoán vị và bootstrap theo người thử; trong mỗi nhóm so chỗ dành cho nghệ sĩ mới với
  chỗ của mô hình chính; `metrics`, `by_round`, `groups` tính theo hai chế độ. Kệ vẫn trộn team-draft theo gu /
  phổ biến. Thử qua HTTP (4 người: 2 / 2, khối đúng; log ghi chế độ, phản hồi không lộ). 50 test qua.
  `docs/app/API.md` viết lại mục thử nghiệm online. **Chưa sửa** (chờ giao): HANDOVER Mức 3 còn ghi
  `mode = "interleave"`; báo cáo 5.13 còn tả cách trộn ba chế độ.
- **Đối chiếu slide L0** (yêu cầu đồ án):

  | L0 yêu cầu | Hiện trạng |
  |---|---|
  | Bài toán thực tế, đầu vào/đầu ra, kịch bản ứng dụng (tr.8) | Có: chương 1, 5.1 (A/B/C), app |
  | Hệ thống thử nghiệm, chức năng, dễ dùng (tr.7, 10) | Có API thật + app; frontend đang làm |
  | Báo cáo PDF đủ 6 mục: bài toán, phương pháp, chức năng và cách dùng, dùng lại của người khác, khó khăn, thảo luận và hướng phát triển (tr.9) | Đủ các chương 1, 4, 7, 8, 9, 10; **chưa xuất PDF** |
  | Mã nguồn nén + README cài đặt/chạy (tr.9) | **README cũ**: chưa có API thật, kho mới Deezer, app, buổi thử; **chưa nén** (việc 13b) |
  | Nêu rõ phần dùng lại trong báo cáo **và bài trình bày** (tr.10) | Báo cáo chương 8 có; slide chưa cập nhật (8b) |
  | Trình bày ~15 phút, khớp báo cáo (tr.10) | Chưa làm slide (chờ duyệt nội dung) |
  | Mục tiêu: gợi ý phiên, ngữ cảnh, học sâu (tr.6) | Phiên (L6) và ngữ cảnh (D5) có; **học sâu chưa dùng**, đã giải thích ở 4.1 và đưa vào 10.3 |

- **Đối chiếu slide L8** (đánh giá):

  | L8 | Hiện trạng |
  |---|---|
  | Offline: chia theo thời gian, tránh rò rỉ (tr.6, 10) | Có (5.3, 5.9, test tự động) |
  | Bias trong log: exposure, popularity, position, feedback loop (tr.7); IPS (tr.8) | Có: 2, 6.6 (IPS), 6.10 |
  | Ngoài độ chính xác: novelty, diversity (tr.11); serendipity (tr.12) | Novelty, diversity có (6.5); serendipity chưa đo offline; online "bài nghệ sĩ mới được 👍" là thước đo gần với serendipity (mới + được thích) |
  | Độ đo xếp hạng: NDCG, recall (file chính tr.12, 21) | Có NDCG@10, Recall@10, HitRate |
  | Online: A/B so **thuật toán mới** với **nhóm đối chứng dùng thuật toán cũ** (tr.14) | A/B có, nhưng **không có nhóm dùng mô hình chính**. Cân bằng là chế độ mặc định của app nên đóng vai đối chứng, Khám phá là thuật toán mới; so với mô hình chính chỉ có gián tiếp qua so sánh trong cùng danh sách (chỗ của mô hình chính với chỗ nghệ sĩ mới) |
  | Interleaving (tr.15) | Còn ở kệ (theo gu / phổ biến) |
  | Nhiều metric, xem theo nhóm, tín hiệu ngắn hạn (tr.16) | Có nhiều metric và hai nhóm kho cũ / kho mới; ngắn hạn ghi là giới hạn |
  | Online: mọi bài được gợi ý đều được chấm; precision ổn, recall không đo được (file chính tr.29) | Chấm đủ 10/10 |
  | Mô tả nghiên cứu: đối tượng, phương pháp, bối cảnh (file chính tr.6) | Đã ghi ở 5.13 (cần sửa phương pháp: gán ngẫu nhiên giữa hai nhóm người) |

- **Rủi ro của A/B phải ghi trong báo cáo:**
  - khoảng 15 người mỗi nhóm chỉ phát hiện được khác biệt rất lớn: hiệu ứng chuẩn hóa d ≈ 1,06 với power 80%
    (t hai mẫu, α = 0,05; 20 người mỗi nhóm: d ≈ 0,91; 30 người: d ≈ 0,74), nên kết quả là chỉ dấu;
  - chia nhóm kho cũ / kho mới trong mỗi bên còn ít người hơn;
  - so sánh trong cùng danh sách (chỗ nghệ sĩ mới với chỗ mô hình chính) bị lẫn **vị trí**, vì bài nghệ sĩ mới luôn ở
    cuối; việc bắt chấm đủ 10/10 giảm nhưng không xóa ảnh hưởng này.
- **Nhóm trả lời ba rủi ro (cùng ngày):** (1) so với mô hình chính **đã có offline** (6.11), buổi thử chỉ so hai
  cách dành chỗ cho nghệ sĩ mới; (2) mẫu nhỏ là **giới hạn không khắc phục được**, chỉ ghi trong báo cáo;
  (3) **xáo thứ tự**: ở `mode = "pilot"` server xáo ngẫu nhiên 10 bài (theo `request_id`) rồi đánh lại `rank`, nên
  bài nghệ sĩ mới không còn luôn ở cuối; dùng bình thường vẫn đặt cuối. Server giả làm giống. 51 test qua.
- **Báo cáo 5.13 viết lại theo A/B** (`l8_report.py`, `v2_report.py`): vì sao A/B (tỷ lệ là tính chất cả danh
  sách), thiết kế (hai nhóm, so với mô hình chính đã làm offline, gán theo khối 2, xáo thứ tự, không hiện lý do,
  kịch bản 10/10, metric chính là tỷ lệ 👍 của từng người thử, nhiều metric, theo vòng, theo nhóm kho, so trong
  cùng danh sách), mô tả nghiên cứu, bảng cỡ mẫu A/B (d nhỏ nhất với power 80%: 10 / 15 / 20 / 30 người mỗi nhóm
  → 1,33 / 1,06 / 0,91 / 0,74), giới hạn; kệ vẫn interleaving, cỡ mẫu kệ tính bằng kiểm định dấu. Bảng kết quả A/B
  thay bảng so theo cặp ba chế độ; kiểm tra hiển thị bằng log thử ở thư mục nháp.
- **HANDOVER theo A/B:** Mức 3 dùng `mode = "pilot"` + `tester`, server gán nhóm và xáo thứ tự, app không hiện
  lý do / nhãn / công tắc; Mức 4 và lời dặn (khác trình duyệt là mã mới, có thể sang nhóm khác). API.md thêm
  dòng xáo thứ tự.

### 08/12/2026 — Rà soát toàn dự án theo L0 và L8, sửa các chỗ lệch
- Lịch: **nộp báo cáo sáng thứ Tư 09/12, trình bày chiều thứ Năm 10/12/2026** (đính chính các mục cũ chỉ ghi "thứ 5").
  Nhóm chốt chỉ bám chặt slide L0 (dàn ý) và L8 (đánh giá); không viết lại bảng 4.1 theo từng bài giảng.
- **Đính chính mục A/B ở trên ("phản hồi không lộ"):** ở `mode = "pilot"` mỗi bài của danh sách chính vẫn trả
  `list` = tên nhóm, nên app/trình duyệt vẫn thấy nhóm. Sửa: `blind()` bỏ `items[].list` ở pilot (kệ vẫn giữ
  `shelf[].list`); phân tích đọc nhóm từ log hiển thị nên không đổi. Test pilot thêm kiểm tra này; API.md (bảng
  trường, bước 4 mục A/B), HANDOVER (Mức 3, bảng nút) sửa theo. 51 test qua.
- Báo cáo bỏ chỗ còn nói "chế độ khám phá + interleaving": 1.2 (ba chế độ 0 / 3 / 8 chỗ, pilot A/B 5.13), bảng L8
  (A/B cho danh sách chính, interleaving cho kệ), giới hạn ở kết luận (chỗ nghệ sĩ mới chọn theo nghệ sĩ tương tự và
  thể loại, offline gần như không trúng, 6.11), phần mở đầu (ba chế độ).
- Kịch bản C có hai biến thể, nay ghi rõ: 1.2 dùng **mọi vị trí** (biến thể chính); so v1 → v2 dùng **bài cuối
  phiên**. Kết luận 1 sửa cho đúng: vượt bài báo về NDCG@10 (Top-50K và toàn kho); Recall@10 Top-50K 0,219 thấp hơn
  0,327, chỉ vượt khi xếp toàn kho (0,349). `plan.md` ghi chú số thử nhanh cũ (0,347 / 0,311) đã bị thay.
- `todo.md`: dòng trạng thái lên 08/12; 11b là A/B; interleave ba chế độ ghi là thiết kế cũ; form cold-start đã có
  trong app; sản phẩm nộp ghi rõ "ba chế độ, có lý do; buổi thử A/B ẩn lý do".
- **Đối chiếu số lệch giữa các mục HISTORY** (báo cáo tự nó nhất quán, không phải sửa):
  - Kho mới 127.687 (18:16, đếm lúc thu, bỏ trùng giữa 2 file) và 127.694 (app, `new_catalog_stats.json`, bỏ trùng
    theo mã Deezer và tên, gán lại vùng khi nạp): báo cáo dùng **127.694**.
  - Acold v1 0,0053 (số sơ bộ đầu tiên, không còn trong file kết quả hiện tại, không truy lại được nguồn) và 0,0068
    (`v2_val_Acold.json`, form chuẩn 3 nghệ sĩ + 3 bài, dùng cho mọi so sánh v1/v2): báo cáo dùng **0,0068**.
  - Tín hiệu phiên 43,8% / 9,8% (đo nhanh 10/11 trên bài mới lượt 4–10) và 47% / 8% (`signal_statistics.py`, đáp án
    validation B): hai cách đo khác nhau; báo cáo ghi rõ 43,8% là đo nhanh.
  - Quốc tế: quyết định 17:40 là "tối đa 10% kho", nhưng thu theo trần 20k bài với kho dự kiến 150k; kho dừng ở
    127.694 nên Quốc tế 16.815 bài = **13%**. Báo cáo chỉ ghi số bài, không ghi 10%.

### 08/12/2026 — Frontend theo HANDOVER Mức 2–4 (nhánh `frontend-demo`)
- Nhóm giao sửa code frontend theo bản bàn giao; **bỏ màn User mẫu** (nhóm quyết định: không cần cho demo hay buổi
  thử). HANDOVER Mức 1 và kịch bản demo ghi lại; API vẫn hỗ trợ `user_id`.
- Rà code đã push (92a0016) thấy: chế độ thử gọi `interleave` (thiết kế cũ), mã người thử tự sinh ở trình duyệt
  (server sẽ trả `TESTER_NOT_FOUND` với `pilot`), đọc `it.reasons.map` nên **trắng trang** khi server ẩn lý do,
  trình phát chỉ giả lập (không nghe thử, không `/api/listen`), thiếu Cân bằng, kệ, 10/10, đếm vòng, + kèm 👍,
  `allowedHosts` cho cloudflared.
- Sửa (`frontend/src`): `api.ts` theo hợp đồng mới (mọi trường ẩn ở pilot đều tuỳ chọn; register, preview, listen,
  sendBeacon); `testMode.tsx` gọi `/api/register` lấy `tester_NN` (localStorage), tự đăng ký lại khi
  `TESTER_NOT_FOUND`, màn chào có kịch bản, màn cảm ơn; `SessionRecommender` dùng `pilot` + `tester` ở buổi thử,
  ba chế độ (mặc định Cân bằng), lý do hiện dưới tên bài (không ở buổi thử), 👍/👎 đổi ý được, 👎 gửi trong
  `disliked` ở lần gọi sau, + gửi 👍 trước nếu chưa, + chỉ mở khi chấm đủ 10/10 (buổi thử), "Vòng x/10 · Đã chấm
  y/10", nút Kết thúc sau vòng 5, cảm ơn sau vòng 10, kệ 5 bài (ảnh bìa, ▶, 👍/👎 gửi `list`, +), dòng
  `translated_seeds`; ẩn ô tìm và "phiên mới" ở buổi thử; `PlayerBar` phát đoạn 30 giây Deezer, hết đoạn thì dừng
  (không tự phát bài sau, để số giây nghe là chủ động), xin lại link một lần khi lỗi, không có đoạn nghe thì link
  YouTube, ghi "Nghe thử: Deezer", gửi `play` / `end` + số giây thực nghe (kể cả khi đóng trang); form bắt buộc
  3 nghệ sĩ + 3 bài ở buổi thử, nhãn "mới" cho kho mới, số fan; `vite.config.ts` thêm `allowedHosts`
  `.trycloudflare.com` và proxy cho `npm run preview`.
- Kiểm tra: `npm run build` (tsc + vite) qua; chạy API thật (log nháp) + `vite preview`, đi đúng luồng qua proxy:
  register → pilot (10 bài chỉ còn 5 trường, kệ giữ `list`) → chấm → preview (0,5 s) → listen → vòng 2 (bài đã
  chọn và bài 👎 không quay lại) → mã lạ trả `TESTER_NOT_FOUND` → `interleave_report` ra bảng A/B. Chưa xem giao
  diện bằng trình duyệt (không có công cụ); cần thử tay trên điện thoại trước buổi thử.
- API.md sửa câu cũ "bấm ▶ hoặc 👍 bài kệ thì vào phiên" (nay chỉ +); HANDOVER Mức 1 sửa "👍 thêm vào phiên".
- Render (`songnhac.onrender.com`) gọi **server giả** (`songnhac-api.onrender.com`, `backend: mock`): không nghe thử,
  không kho mới, nhãn "Nghệ sĩ mới" theo luật giả. API thật cần khoảng 1,9 GB RAM và `cache/` khoảng 1 GB không có
  trên git, nên không chạy được trên Render miễn phí. Nhóm chọn **chạy trên laptop + cloudflared** (HANDOVER Mức 4);
  Render chỉ để xem giao diện. Nhóm tự thử với `--logs cache/logs/thu`. Link: định dùng link rút gọn, nhưng TinyURL chặn tên
  miền trycloudflare ("URL domain banned") → **gửi thẳng link trycloudflare** (bấm trong tin nhắn, hoặc mã QR khi thử
  tại chỗ). Địa chỉ đổi mỗi lần chạy lại `cloudflared`; chạy lại API hay `vite preview` thì không đổi.
- Nhóm chốt: **chỉ đăng ký người thử khi bấm "Bắt đầu"** (trước đó mở link là đăng ký ngay): người mở link rồi bỏ đi
  không được ghi vào `online_testers.jsonl` và không chiếm suất trong cặp chia nhóm A/B. API.md, HANDOVER sửa theo.
- Nút 👍/👎 làm lại: icon ngón cái SVG (không phụ thuộc font emoji), một cụm hai nút, đã chọn thì tô (thích xanh,
  không thích đỏ) kèm hiệu ứng nhỏ; thẻ kệ dùng bản nhỏ hơn.
- Theo góp ý khi nhóm xem app: nút thích / không thích đổi sang **trái tim / vòng gạch chéo**, hai nút rời không
  viền (ngón cái trông xấu); **bỏ nhãn "mới" và số fan** ở form và ô tìm (nghệ sĩ kho mới chỉ có fan Deezer, không
  so được với số người nghe LastFM). Hỏi "chọn bài thì thêm nghệ sĩ vào ưa thích": API đã làm sẵn (nghệ sĩ của
  `seeds.song_ids` vào hồ sơ nghệ sĩ, `known_artist`, lý do, kệ), nên không đổi.
- Thẻ nghệ sĩ trong form chỉ còn tên (bỏ cả số người nghe).
- Nhóm tự thử thấy kệ hợp gu hơn 10 bài chính và nhiều tên lạ (mã thử ở nhóm Khám phá 2 + 8; 10 bài chính chỉ lấy
  từ kho LastFM 2005–2009). Thêm dòng nhắc "Chưa biết bài? Bấm ▶ nghe thử trước khi chấm" ở buổi thử, và **bộ chọn
  chế độ ẩn** cho nhóm (bấm 5 lần vào chữ "Sóng Nhạc"): chọn Chính xác / Cân bằng / Khám phá thay cho A/B; khi đang
  chọn tay app không gửi `tester`, đánh giá, sự kiện nghe nên không lẫn vào dữ liệu buổi thử. Chọn lại "Tự động"
  trước khi đưa máy cho người thử (lựa chọn lưu trong trình duyệt).


**08/12/2026 ~03:00 — Pilot đổi từ A/B sang một danh sách 5 + 2 + 3**
- Vì sao: ~30 người chia hai nhóm thì mỗi nhóm ~15, chỉ thấy chênh lệch rất lớn; nhóm muốn đánh giá **một** thiết kế
  qua tương tác thật (♥, ⊘, nghe ≥ 20 giây, bấm +, số vòng). Nhóm cũng thấy kệ kho mới hợp gu hơn vì kho chính là
  nhạc 2005–2009, nên kho mới vào thẳng danh sách.
- Thiết kế: 10 bài = 5 mô hình chính + 2 nghệ sĩ chưa biết (kho cũ) + 3 kho mới (team-draft theo gu / phổ biến như
  kệ), trộn thứ tự; mọi người thử cùng thiết kế; buổi thử không có kệ; ẩn ảnh bìa, `catalog`, `artist_id` cùng các
  trường cũ (ảnh bìa chỉ bài kho mới có). Dùng bình thường vẫn ba chế độ và kệ 5 bài.
- Phân tích `mix` trong `scripts/app/interleave_report.py`: so trong từng người thử các cặp chính / khám phá,
  chính / kho mới, kho mới theo gu / phổ biến (trung bình hiệu, hoán vị dấu, bootstrap theo người); tỷ lệ ♥, ⊘, nghe,
  được chọn bằng +; số vòng làm. Người thử đã gán A/B trước đó giữ nhóm cũ.
- Đã thử với API thật (log nhóm `cache/logs/thu`): danh sách 5/2/3 trộn, chỉ còn `rank`, `song_id`, `track`,
  `artist`; log có `slot`; phân tích ra phần `mix`. 52 test qua. API.md, HANDOVER, lời dặn trong app sửa theo.


**08/12/2026 — 3 bài kho mới của pilot cố định 2 theo gu + 1 phổ biến**
- Vì sao: thử API với ba kiểu gu (V-pop, K-pop, Âu Mỹ) thấy danh sách theo gu đúng gu, còn danh sách phổ biến giống
  nhau cho mọi người (fan K-pop vẫn gặp Sơn Tùng). Trộn team-draft trên 3 chỗ cho 1–2 bài lệch gu mỗi vòng.
- Làm: `NewCatalog.shelf(..., quota={"model": 2, "popular": 1})` lấy theo gu trước, phổ biến sau (bỏ bài trùng nghệ
  sĩ), phần phổ biến không còn bài thì lấy thêm theo gu; `MIX_NEW` trong `api_server.py`. Kệ khi dùng bình thường
  vẫn team-draft. Phép so theo gu / phổ biến vẫn tính trên tỷ lệ từng bài trong cùng người thử.
- API.md, HANDOVER, báo cáo 5.13 sửa theo.


**08/12/2026 — 3 bài kho mới đều theo gu; buổi thử không lặp bài**
- Nhóm chọn bỏ bài phổ biến khỏi 3 chỗ kho mới (bản 2 + 1 ở mục trên): bài phổ biến giống nhau cho mọi người nên
  lặp ở mọi vòng và lệch gu. `MIX_NEW = {"model": 3}`. So theo gu / phổ biến chỉ còn ở kệ khi dùng bình thường.
- Phát hiện khi thử: server chỉ loại bài trong phiên và bài bị ⊘, nên bài được ♥ mà không được chọn quay lại vòng
  sau (gu Âu Mỹ: 9/10 bài lặp ở vòng 2). Thêm `shown_before(tester)` trong `api_server.py`: ở buổi thử loại mọi bài
  đã hiện cho người thử ở các vòng trước, đọc từ log hiển thị. Thử lại ba gu × 3 vòng: 0 bài lặp, 3 bài kho mới đều
  đúng gu (vd. K-pop: LISA, ROSÉ, JISOO, JENNIE, BLACKPINK, KATSEYE). 53 test qua.


**08/12/2026 — Mã người thử cũ vẫn ra 15 bài: sửa**
- Nhóm mở app bằng trình duyệt còn giữ mã cũ (tester_01–03, nhóm A/B): server giữ nhóm cũ nên trả 10 bài + kệ 5 bài,
  kệ mất ảnh bìa (bị ẩn ở buổi thử). Sửa: buổi thử luôn dùng 5 + 2 + 3, nhóm đã lưu chỉ còn để kiểm tra mã đã đăng ký
  (`api_server.py`, server giả cũng vậy). Ẩn dòng "Kho 2005–2009 chưa có X, gợi ý dựa trên …" ở chế độ thử nghiệm
  (lộ cách gợi ý; kiểu aespa → 浜崎あゆみ trông vô lý).


**08/12/2026 ~04:00 — Rà soát logic toàn sản phẩm trước buổi thử**
- Ba lượt rà soát độc lập (backend, frontend, log → phân tích) và một người thử giả lập 6 vòng qua proxy của app:
  không lặp bài, không lộ trường, đủ 10 bài; số liệu phân tích khớp từng thao tác (kể cả đổi ý khi chấm).
- Sửa phân tích (`interleave_report.mix_analysis`): chỉ tính bài **đã được chấm** (bài của danh sách bỏ dở do tải
  lại trang / kết thúc giữa vòng làm loãng tỷ lệ, người chưa chấm bài nào từng vào phép so với hiệu 0); **vòng =
  danh sách chấm đủ 10/10** (cách cũ lấy độ dài phiên nên vòng 10 không bao giờ được tính); bài được chọn bằng +
  ghép theo phiên chứ không theo thứ tự log; bỏ danh sách bản nháp 2 + 1; kiểm định hoán vị dấu **chính xác** khi
  đến 16 người, khoảng tin cậy bootstrap chỉ hiện từ 8 người; bảng theo vòng cũng chỉ tính bài đã chấm.
- Sửa app: tải lại trang giữ lựa chọn, các bài đã + và bài ⊘ (trước đây về vòng 1); tải danh sách lỗi thì khóa + và
  có nút "Thử lại" (trước đây bấm + lần nữa trên danh sách cũ, thành hai lựa chọn một vòng); + chỉ mở khi server
  đã nhận cả 10 đánh giá; gửi `end` khi thanh phát bị gỡ (bấm "Kết thúc"); ẩn ảnh bìa ở thanh phát trong buổi thử;
  "Người thử tiếp theo" tắt bộ chọn ẩn; xin mã mới giữa buổi giữ trạng thái đã bắt đầu.
- Sửa API: body không phải object JSON, Content-Length sai, mã nghệ sĩ kho mới trùng kho cũ → lỗi 400 thay vì cắt
  kết nối; lỗi bất ngờ trả 500; dòng log bị cắt do tắt server không làm hỏng `shown_before` và danh sách người thử;
  mã người thử so theo dạng chuẩn hóa; ẩn trường lộ nguồn trong `session` trả về.
- Ghi nhận, không sửa: mô hình chính hay cho cả 5 bài cùng một nghệ sĩ (bias album của dữ liệu, mục 2.4); nghe thử:
  bài kho mới gần như luôn có đoạn 30 giây còn bài kho cũ đôi khi chỉ có link YouTube; server giả trên Render không
  loại bài ⊘ và bài đã hiện (chỉ để demo giao diện). 54 test qua.


**08/12/2026 — Buổi thử: tối đa 2 bài một nghệ sĩ mỗi danh sách**
- Nhóm thấy danh sách có 5 bài Muse (mô hình chính v2 không giới hạn số bài mỗi nghệ sĩ, `max_per_artist = 0`).
  Ở buổi thử bật `max_per_artist = 2` cho 5 bài mô hình chính, và 3 bài kho mới lấy từ 12 ứng viên theo gu, bỏ bài
  của nghệ sĩ đã đủ 2 bài trong danh sách (`MIX_MAX_PER_ARTIST`, `api_server.py`). Dùng bình thường và số liệu
  offline không đổi. Thử hai người giả lập × 10 vòng (một người gu Muse / Radiohead / Depeche Mode): không nghệ sĩ
  nào quá 2 bài, luôn đủ 5 + 2 + 3, không lặp bài.
- Hỏi ảnh bìa: buổi thử ẩn ảnh bìa vì chỉ bài kho mới có (lộ nguồn bài).


**08/12/2026 — Ảnh bìa cho cả 10 bài; server nhận nhiều kết nối cùng lúc**
- Nhóm muốn có ảnh bìa. Kho chỉ có ảnh của bài kho mới (lộ nguồn bài), nên app lấy ảnh của mọi bài từ
  `GET /api/preview` (Deezer, như nhau cho hai kho) ngay khi danh sách hiện ra; kết quả nhớ 10 phút ở app nên bấm ▶
  không gọi lại. Server lấy ảnh từ kết quả Deezer đầu tiên cả khi bài không có đoạn nghe thử, và không nhớ kết quả
  khi Deezer lỗi mạng.
- Khi thử 10 yêu cầu ảnh cùng lúc thì proxy trả 502: hàng đợi kết nối mặc định của Python chỉ 5. Tăng lên 128
  (`DualStackServer.request_queue_size`), luồng xử lý là daemon. Thử 3 người × 10 bài = 30 yêu cầu cùng lúc: 1,5 giây,
  cả 30 bài có ảnh và có đoạn nghe thử.


**08/12/2026 ~07:00 — Bấm + bài kho mới lái được phần kho cũ; câu gợi ý ở lời chào; tách phân tích theo số nghệ sĩ kho cũ**
- **Lỗi:** bấm + bài kho mới chỉ đổi 3 bài kho mới, 7 bài kho cũ đứng yên. Nguyên nhân: bộ tham số chọn theo số bài
  *kho cũ* trong phiên, nên phiên chỉ có bài kho mới bị coi là trống (bộ đầu phiên, trọng số nghệ sĩ của phiên = 0).
  Bài của nghệ sĩ chỉ có ở kho mới còn không vào hồ sơ phiên chút nào. Sửa (`api_server.recommend`,
  `recommender.user_request/cold_request(n_session=…)`):
  - bài kho mới nào mô hình đọc được nghệ sĩ cũng tính vào độ dài phiên (dùng bộ B / Bcold);
  - bài kho mới của nghệ sĩ kho cũ: đưa chính nghệ sĩ đó vào hồ sơ phiên;
  - bài của nghệ sĩ chỉ có ở kho mới: đưa 3 nghệ sĩ kho cũ gần nhất (cùng cách dịch như form), **chỉ với người mà
    lựa chọn ở form không có nghệ sĩ kho cũ nào**.
- **Vì sao giới hạn:** gần như mọi bản dịch đến từ thể loại, không từ đồ thị nghệ sĩ tương tự của Deezer (aespa,
  NewJeans, BTS, IU, TWICE, BLACKPINK đều thành 浜崎あゆみ / Pizzicato Five; V-pop thành Nelly Furtado / Kylie Minogue
  / Maroon 5). Thử với người chọn Radiohead + aespa + Sơn Tùng: một lần + bài K-pop làm cả 7 bài kho cũ thành J-pop,
  mất Radiohead, làm bẩn đúng nhóm dùng để đánh giá mô hình chính. Nhóm chọn: chỉ lái bằng bản dịch khi người thử
  không có nghệ sĩ kho cũ nào (phần cũ của họ vốn đã theo nghệ sĩ dịch).
- **Lời chào và bước 1** (chỉ chế độ thử): "Nếu có, nên chọn ít nhất 1 nghệ sĩ đã nổi tiếng trước 2010 mà bạn thật sự
  thích". Lý do: kho cũ có V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24 nghệ sĩ (đo trên 60 nghệ sĩ).
- **Phân tích:** log ghi `old_seed_artists` (số nghệ sĩ kho cũ trong lựa chọn ở form, tính cả nghệ sĩ của bài) và
  `translated_session`; `interleave_report.tester_groups` chia 0 / 1 / 2+ và nhóm "từ 1"; kết luận về mô hình chính
  lấy từ nhóm "từ 1". Báo cáo 5.13 có bảng theo nhóm.
- **Kiểm tra:**
  - giả lập 3 người × 4 vòng, lần nào cũng + bài kho mới: người 0 nghệ sĩ kho cũ có phần cũ đổi theo phiên; người
    1–2 nghệ sĩ giữ nghệ sĩ thật; không lặp bài; không quá 2 bài một nghệ sĩ;
  - log và báo cáo chia nhóm đúng;
  - 55 test qua.


**08/12/2026 ~10:30 — Trước buổi thử: log sạch, Deezer quá tải, K-pop dịch sang K-pop, bài của nghệ sĩ đã chọn**
- **Rà soát toàn dự án** (offline, buổi thử, tài liệu). Các điểm cần sửa ở báo cáo (biến thể chính của C ở 1.2,
  "vượt bài báo", tỷ lệ so với baseline mạnh nhất, rò rỉ của catalog và tín hiệu v2, chương 7 cũ, slide và kịch bản
  thuyết trình cũ) ghi lại để làm sau; mục này chỉ sửa app cho buổi thử.
- **Log thật:** `md/results/online_*.jsonl` có 2 mã thử của nhóm (tester_01, tester_02, 05:11–05:21). Chuyển (không
  xóa) sang `cache/logs/thu_nhom_0812_sang/`; người thử thật bắt đầu từ tester_01 trên log trống.
- **Deezer quá tải:** Deezer báo lỗi quota trong thân HTTP 200, nên kết quả rỗng bị nhớ 10 phút như bài "không có
  nghe thử". Sửa (`api_server._deezer`): lỗi khác "no data" thì ném lỗi, không nhớ; quá tải thì chờ 1 giây thử lại
  một lần; tối đa 4 yêu cầu Deezer cùng lúc. Phản hồi có `retry: true`, app không nhớ và hỏi lại (`api.ts`).
- **Ghi log nghe thử** (`online_preview.jsonl`): mỗi bài có đoạn nghe thử / ảnh bìa hay không. Bài kho cũ tìm theo
  tên nên đôi khi không có, bài kho mới luôn có: cần để tách yếu tố này khi so mô hình chính với kho mới.
- **K-pop → J-pop:** thể loại "Asian Music" của Deezer gộp J-pop với K-pop; K-pop thật trong kho cũ chỉ có BoA (18
  người nghe), Lee Hyori, Se7en, Wonder Girls, Super Junior (1–3), đều dưới ngưỡng 30; hạ ngưỡng xuống 5 vẫn ra Gackt.
  "Bigbang" trong kho cũ là ban nhạc Na Uy, "Bôa" là ban nhạc Anh (xem theo tên bài). Nhóm chọn: nghệ sĩ K-pop chỉ có
  ở kho mới dịch sang `KPOP_OLD` (BoA, Lee Hyori, Se7en), cả ở form và ở phiên (`translate_old`).
- **Bài của nghệ sĩ đã chọn không hiện** (aespa, wave to earth): mỗi nghệ sĩ chỉ 2 bài ứng viên, bài đã chọn ở form bị
  loại, nghệ sĩ tương tự (β = 4) xếp trên. Nhóm chọn: nghệ sĩ đã chọn có 5 ứng viên, và 1 trong 3 chỗ kho mới dành cho
  bài mới của một nghệ sĩ đã chọn (`NewCatalog.picked_candidates`, `shelf(extra, reserve)`). `known_artist` trong log
  vẫn tách được khi phân tích.
- **Kiểm tra:** giả lập 4 người × 4 vòng (log nháp): người chỉ chọn K-pop có 7 bài kho cũ gồm BoA / Lee Hyori / Se7en
  (trước: 浜崎あゆみ / Pizzicato Five); vòng nào cũng có 1 bài mới của nghệ sĩ đã chọn (aespa, NewJeans, Low G, IU);
  không lặp bài; không quá 2 bài một nghệ sĩ. 56 test qua; build lại app; bật lại API (log `md/results`), vite
  preview và đường hầm.


**08/12/2026 ~14:45 — Chốt giả thuyết và cách đọc kết quả buổi thử, trước khi có dữ liệu**
- **Vì sao:** để kết luận không phụ thuộc vào việc chọn phép so sau khi thấy số. Mục này ghi trước buổi thử tối
  08/12; log thật lúc này chỉ có 1 người thử với 1 danh sách, chưa chấm bài nào.
- **H1 (phép so chính):** ở người thử có ít nhất 1 nghệ sĩ kho cũ, tỷ lệ ♥ của mô hình chính khác tỷ lệ ♥ của nghệ sĩ
  mới. Hai phía, α = 0,05, kiểm định hoán vị dấu theo người thử. Lý do chọn: hai loại bài cùng kho 2005–2009, chỉ
  khác nghệ sĩ quen hay mới; trả lời đúng câu offline không trả lời được (cái giá của khám phá, mục 6.8, 6.10).
- **Quy tắc đọc** (`interleave_report.reading`): p < 0,05 theo chiều nào thì đọc chiều đó; không có ý nghĩa mà cả KTC
  95% nằm trong ±10 điểm % (từ 8 người) là "khác biệt nhỏ"; còn lại "chưa đủ bằng chứng", không bao giờ đọc là
  "không khác nhau". Bảng ý nghĩa của từng kết quả ghi ở báo cáo 5.13.
- **Độ vững:** cùng phép so trên (a) chỉ danh sách đầu, (b) chỉ bài nghe thử được (`online_preview.jsonl`), (c) mọi
  người thử. Vững = cả ba cùng chiều và không tập con nào có ý nghĩa theo chiều ngược lại (`disagreeing`). Bản đầu đòi
  ba tập con cùng cách đọc: giả lập cho thấy (a) chỉ có 7 bài mỗi người nên không đạt p < 0,05 dù cùng chiều, làm một
  hiệu ứng thật bị đọc là "chưa vững"; sửa trước khi có dữ liệu.
- **Mô tả** (có p, không kiểm định): M1 mô hình chính với kho mới (đọc là độ lệch thời đại của dữ liệu, không phải
  mô hình kho mới tốt hơn), M2 kho mới nghệ sĩ đã biết với chưa biết, M3 danh sách đầu với các danh sách sau, M4 theo
  nhóm nghệ sĩ kho cũ, M5 ♥ mà không nghe đủ 20 giây, M6 số vòng.
- **Quy tắc dữ liệu:** mã của thành viên nhóm thử link thật ghi vào `md/results/online_exclude.txt` trước khi phân
  tích; mọi phần bỏ các mã này.
- **Kiểm tra:** giả lập 16 người × 4 vòng (danh sách thật từ API, phản hồi giả lập, log nháp, 1 mã bị loại):
  - có hiệu ứng cài sẵn (♥ 60% / 35%): đọc "mô hình chính cao hơn", vững;
  - không hiệu ứng (♥ 50% mọi nguồn): "chưa đủ bằng chứng", không bịa kết luận.
  60 test qua. File: `scripts/app/interleave_report.py`, `scripts/l8_report.py`, `scripts/v2_report.py`,
  `docs/app/API.md`.


**08/12/2026 ~15:05 — Phiếu hài lòng cuối buổi thử (M7)**
- **Vì sao:** ♥/⊘ từng bài không cho biết người thử thấy cả hệ thống thế nào. Thêm đánh giá tự báo cáo, chuẩn của
  đánh giá lấy người dùng làm trung tâm (ResQue, Pu, Chen & Hu 2011).
- **Thiết kế:** phiếu hiện một lần khi bấm "Kết thúc" hoặc xong 10 vòng, trước màn cảm ơn; 4 câu thang đồng ý 1–5
  (hài lòng chung, hợp gu, khám phá được bài / nghệ sĩ mới, muốn dùng tiếp), góp ý tuỳ chọn, có "Bỏ qua" (ghi lại).
  Chỉ một phiếu cuối buổi, không hỏi sau mỗi vòng: thêm gánh nặng cho người thử, và danh sách trộn nên không gán
  được cho nguồn bài nào.
- **Phân tích:** M7, chỉ mô tả, thêm trước khi có dữ liệu (log thật lúc này 2 người thử, chưa ai xong buổi); H1 đã
  chốt lúc 14:48 không đổi. Từng câu: số người, trung bình, độ lệch chuẩn, phân bố, tỷ lệ đồng ý (4–5); theo nhóm
  nghệ sĩ kho cũ; tương quan Spearman giữa hài lòng chung và tỷ lệ ♥ của chính người đó. Mã bị loại trừ cũng bị bỏ ở
  phiếu.
- **Code:** `POST /api/survey` (`testers.check_survey`, API thật ghi `md/results/online_survey.jsonl`, server giả chỉ
  kiểm tra); app `testMode.tsx` (màn `Survey`), `api.ts`, `styles.css`; `interleave_report.survey_summary`; báo cáo
  5.13 (`l8_report`, `v2_report.online_survey`).
- **Kiểm tra:** 63 test qua (kiểm tra phiếu; tóm tắt; gọi HTTP thật vào `/api/survey`: chỉ mã đã đăng ký được ghi);
  build lại app; khởi động lại API; qua đường hầm: mã lạ → `TESTER_NOT_FOUND`, điểm ngoài 1–5 → `INVALID_INPUT`,
  không ghi gì vào log thật; báo cáo M7 thử trên log giả lập (15 người, 1 bỏ qua, mã nhóm bị loại) đúng.

**08/12/2026 (~16:45) — Hai phân tích khám phá trong lúc buổi thử đang chạy (đặt ra sau khi xem dữ liệu)**
- **Vì sao:** xem log thật cho thấy người thử chỉ nghe vài giây (trung vị ~3,7 giây, chỉ ~5% lượt đủ 20 giây) và
  bấm ♥ thẳng cho bài đã biết mà không bấm nghe (khoảng 55–60% số ♥). Metric "nghe ≥ 20 giây" chốt trước vì thế rất
  thấp ở mọi nguồn và không phân biệt được nguồn. Nhóm xác nhận đây là cách người dùng dùng app, không phải lỗi.
- **Quyết định:** giữ nguyên H1, các quy tắc đọc và metric 20 giây như đã chốt lúc 14:48 (vẫn in trong bảng); thêm
  hai phân tích, ghi rõ là đặt ra sau khi có dữ liệu, chỉ để mô tả, không dùng để kết luận H1:
  (1) cách nghe theo nguồn: tỷ lệ bài có bấm nghe, tỷ lệ ♥ không bấm nghe, trung vị giây nghe, phân bố giây nghe;
  (2) bài được tương tác đầu tiên của mỗi danh sách (bấm nghe, ♥ hoặc ⊘ đầu tiên) theo nguồn, so với tỷ lệ chỗ của
  nguồn đó; tách tập "bỏ qua vị trí 1" vì ~60% lần đầu là bài đứng đầu. Log ghi đến giây; trong một log, thứ tự dòng
  là thứ tự thật; danh sách mà ♥/⊘ đầu và lần nghe đầu cùng giây trên hai bài khác nhau bị bỏ (log hiện tại: 0).
  Không sửa app, không thêm mốc thời gian chi tiết hơn, không khởi động lại API. Lần sau nên chốt trước "có bấm
  nghe" thay cho ngưỡng 20 giây.
- **Số liệu tạm (bản chụp log lúc 16:33, chưa phải kết quả cuối):** 35 mã, 30 người mở danh sách, 28 người chấm,
  176 danh sách, 18 phiếu; bài kho mới được chạm đầu tiên ở 47% danh sách so với 30% số chỗ (bỏ qua vị trí 1: 59% so
  với 31%), mô hình chính 36% so với 49%.
- **Code:** `interleave_report.listening_summary`, `first_interaction` (khối `exploratory` trong
  `online_interleave.json`); báo cáo 5.13 `v2_report.online_exploratory`.
- **Kiểm tra:** 65 test qua (thêm test cho hai hàm: bài chưa chấm không tính, thứ tự giữa hai log, cùng giây cùng
  bài / khác bài, tỷ lệ kỳ vọng khi bỏ vị trí 1); chạy trên bản sao log trong thư mục tạm, không ghi vào
  `md/results`.

**08/12/2026 (21:20) — Chốt dữ liệu buổi thử và viết kết luận**
- **Quyết định:** chốt dữ liệu lúc 21:20:05 ngày 08/12 (dòng log cuối lúc 20:46); app và đường hầm vẫn mở để demo.
  Thiết kế không đặt trước mốc dừng hay cỡ mẫu tối thiểu; dừng vì hạn nộp báo cáo (sáng 09/12), không vì kết quả.
  Nhóm có xem kết quả tạm vài lần trong lúc thu (16:33, 16:45, 17:11, 17:56, 21:08); H1 chưa lần nào có ý nghĩa, nên
  dừng lúc này không làm tăng sai lầm loại I.
- **Code:** `interleave_report --until <giờ>`: mọi log (feedback, nghe, hiển thị, nghe thử, phiếu, mã) bỏ dòng ghi sau
  giờ chốt; ghi `cutoff` vào kết quả. Báo cáo: câu giờ chốt và lý do dừng ở 5.13, khối "Kết luận buổi thử"
  (`v2_report.online_conclusion`), gạch đầu dòng buổi thử ở 1.2, số người trong bảng mô tả nghiên cứu (`l8_report`),
  p < 0,001 thay cho "0,000", kết luận 6 và giới hạn ở chương 10 (`report_text/conclusion.md`).
- **Kết quả (43 người thử, 318 danh sách; 32 phiếu):** H1 (18 người có nghệ sĩ kho cũ) ♥ mô hình chính 61%, nghệ sĩ
  mới 54%, hiệu −6,5 điểm (KTC −18,8 … 5,8; p = 0,32) → **chưa đủ bằng chứng**; không tập con độ vững nào ngược
  chiều. Kho mới hơn mô hình chính +34,8 điểm (p < 0,001) ở người không có nghệ sĩ kho cũ, +9,0 (p = 0,19) ở người
  có. Kho mới: nghệ sĩ đã biết hơn chưa biết +15,7 (p = 0,04). Hài lòng chung 3,41/5, tương quan với tỷ lệ ♥ ρ = 0,52.
- **Kiểm tra:** 67 test qua (thêm test giờ chốt, khối kết luận, định dạng p); `online_interleave.json` chạy trên log
  thật với `--until`, báo cáo dựng lại. Log gốc `online_*.jsonl` không commit (đã sao lưu trong
  `cache/logs/backup_pilot_0812_toi`).

**08/12/2026 (~21:45) — Hai góp ý của người thử vào hướng phát triển**
- Phiếu cuối buổi có 4 góp ý bằng chữ; hai góp ý chỉ ra điểm cần sửa, đưa vào chương 10, hướng phát triển 5
  (`report_text/conclusion.md`). Không sửa app (buổi thử đã chốt, app đang mở để demo).
  (1) "Đã chọn bài rồi vẫn gợi ý lại chính bài đó": bộ lọc không lặp so theo mã bài, bản trùng mang mã khác có thể
  lọt; hướng sửa là so thêm nghệ sĩ + tên bài chuẩn hóa. (2) "Nghệ sĩ chỉ quanh 2–3 người, không thích vẫn hiện suốt
  10 vòng": ⊘ chỉ loại đúng bài (`api_server`, `req.exclude`), không hạ điểm nghệ sĩ; hướng sửa là phản hồi âm ở mức
  nghệ sĩ và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.

**08/12/2026 (~22:30) — Bản LaTeX của báo cáo theo template (thư mục `report/`)**
- **Yêu cầu:** viết báo cáo vào `report/` theo template (`main.tex` có logo, trang bìa), chia mỗi chương một file,
  để xuất PDF sau.
- **Cách làm:** `scripts/build_latex.py` chuyển `md/REPORT.md` bằng pandoc thành `report/chapters/chuong01.tex` …
  `chuong10.tex`, `phuluc_a.tex`, `phuluc_b.tex`, chép hình vào `report/image/`. Nội dung vẫn một nguồn (sửa
  `scripts/*_report.py`, `report_text/`, chạy `build_report.py` rồi `build_latex.py`); không sửa tay file chương.
  `report/main.tex` giữ template (gói, logo, trang bìa) và `\input` từng chương; thêm tiếng Việt (pdflatex: T5 +
  babel; xelatex: fontspec), bảng ký hiệu (♥ ⊘ ≥ β … qua `newunicodechar`), mục lục; tên mục giữ số có sẵn
  (1., 1.1, Phụ lục A) nên tắt đánh số tự động.
- **Sửa khi biên dịch thử:** pandoc trên Windows ghi CRLF, Python ghi thêm lần nữa thành `\r\r\n`, TeX đọc như dòng
  trống giữa khai báo cột bảng → ghi LF; `\maketitle` của article tự sang trang nên tên báo cáo rơi sang trang 2 →
  in thẳng tên, nhóm, ngày dưới logo; tên file dài trong `\texttt` tràn lề → cho ngắt sau `_ / .`; mục lục bỏ khoảng
  cách đoạn của template.
- **Kiểm tra:** pdflatex và xelatex đều biên dịch được (77 trang), không thiếu ký tự; còn vài ô bảng tràn dưới 5 mm;
  68 test qua (thêm test tách chương, ngắt tên file, độ rộng cột).

**08/12/2026 (~22:50) — Chương 3 thêm D7: thể loại và nghệ sĩ tương tự**
- **Vì sao:** chương 3 ("tín hiệu khai thác cho lọc cộng tác", trả lời góp ý tận dụng hết dữ liệu) viết ở giai đoạn 1
  nên chỉ có D1–D6; thể loại và nghệ sĩ tương tự (Deezer, v2 07/12) chỉ nằm ở 4.5 và 6.11, dù thể loại có trọng số
  lớn nhất ở kịch bản C. Không đo thêm gì; chỉ dùng số đã có.
- **Nội dung:** dòng D7 trong bảng 3.1; mục 3.9 D7 (nguồn: Deezer theo tên nghệ sĩ, 95,9% trong 16.145 tên khớp,
  biến thể fine/coarse; bảng β và trọng số thể loại validation chọn cho A, B, Acold, Bcold, C đọc từ
  `v2_params.json`; A/B chọn 0; người mới dùng cả hai; C chọn thể loại 4, NDCG@10 validation 0,206 → 0,209, ghi rõ
  bộ v2 còn đổi trọng số khác; rò rỉ nhỏ do dữ liệu Deezer hiện nay). "Cách tính" thành 3.10; tên chương "(D1–D7)".
- **Code:** `signal_statistics.d7_section`, dòng D7 trong `section()`; `build_report.CHAPTERS`. Dựng lại REPORT.md/html
  và LaTeX (78 trang). Slide chưa sửa (chỉ sửa khi được duyệt).

**08/12/2026 (~23:30) — Biên tập ngôn ngữ toàn báo cáo theo văn phong báo cáo khoa học**
- **Yêu cầu:** coi đây là báo cáo khoa học; sửa ngôn từ, bỏ các chú thích, lời giải thích kiểu ghi chú làm việc.
- **Đã sửa (ở nguồn: `report_text/*.md`, `build_report.py`, `baseline_report.py`, `signal_statistics.py`,
  `parameter_report.py`, `l8_report.py`, `v2_report.py`):** bỏ ngày tháng ghi quá trình làm ("bổ sung 07/12",
  "chốt 08/12", "đo lại 07/12"; giữ mốc chia dữ liệu, việc chốt giả thuyết trước khi thu dữ liệu và giờ chốt dữ liệu
  thử nghiệm); bỏ đường dẫn file, tên script, tên JSON khỏi thân bài (giữ ở mục cài đặt 7.3, chương 8, Phụ lục B);
  bỏ lời dẫn hội thoại ("Đọc:", "Điều nói được:", "Nhóm không giấu điều này", "lần sau nên"), giảm in đậm, thay
  "→" trong câu bằng lời; thống nhất thuật ngữ (người dùng, ứng dụng, nhật ký, đường dẫn, tập kiểm tra, kiểm thử
  tự động, thử nghiệm với người dùng, khối gợi ý bài mới phát hành, biểu mẫu); "góp ý của cô" thành "góp ý của giảng
  viên", nêu một lần ở 1.1; bỏ nhãn nội bộ "Bước 2/5/6/7" (dùng "vòng 1/2/3" của Phụ lục A); sửa tham chiếu sai còn
  sót ("3.5.1" thành "5.5.1", "3.11.2" thành "5.11.2", "mục 5.12" thành "4.6"); bỏ hai chỗ giữ chỗ trống (ảnh chụp màn
  hình 7.4, dòng thư viện giao diện ở chương 8). Nhãn lưu trong file kết quả cũ ("toàn log", "truy vấn test A
  (Bước 2)", "Bài mới với user", "quy tắc của app") đổi khi dựng báo cáo (`build_report.DATA_LABELS`), không chạy lại
  thí nghiệm; tiêu đề hình "test" thành "tập kiểm tra".
- **Thêm:** một gạch đầu dòng long tail ở 1.2 (số lấy từ 6.6: Recall@10 ở B với bài chưa ai nghe 0,127, bài 1
  người nghe 0,150, ALS gốc 0; trừ điểm phổ biến không giúp).
- **Kiểm tra:** so mọi số thập phân / phần trăm / số nghìn giữa bản cũ và bản mới: không số nào mất, chỉ thêm hai
  số của gạch đầu dòng long tail; số mục không đổi; 68 test qua; LaTeX biên dịch được (81 trang).

**09/12/2026 (~00:30) — Rút gọn báo cáo, bỏ chú thích trong ngoặc**
- **Yêu cầu:** báo cáo cần ngắn gọn; mục lục và thân bài không có chú thích trong ngoặc hay lời giải thích kiểu ghi chú.
- **Đã sửa (cùng các file nguồn như mục trên):** tiêu đề mục và mục lục không còn ngoặc ("3. Tín hiệu khai thác cho
  lọc cộng tác", "D1: dữ liệu mới" … "D7: thể loại và nghệ sĩ tương tự", "Vòng 1/2/3", "Phụ lục A. …", "4.6 Khối gợi
  ý bài mới phát hành"); số truy vấn, số tổ hợp chuyển vào câu đầu của mục. Ngoặc giải thích được viết lại thành câu
  hoặc bỏ; giữ ngoặc cho số liệu thống kê, trích dẫn, tham chiếu mục, viết tắt lần đầu, ký hiệu. Bỏ câu nhắc lại số
  đã có trong bảng hoặc mục khác, ví dụ minh họa, ghi chú đầu báo cáo; 1.2 mỗi ý một đến hai câu; bỏ ba bảng "Chi
  tiết mọi giá trị đã thử" ở Phụ lục A (giữ bảng tóm tắt, top-10, theo từng trục, hình và giá trị đã chọn). Tiêu đề
  cột bảng D5 sửa cho khớp cách tính: lịch sử chia đôi theo phiên.
- **Kết quả:** REPORT.md 36.905 → 29.506 từ; PDF 81 → 67 trang. LaTeX: hình đặt cố định (`float`, `H`) vì longtable
  tính sai trang khi có hình trôi, làm hai trang bị tràn.
- **Kiểm tra:** số mất đi chỉ là giá trị trong ba bảng chi tiết Phụ lục A và các lần nhắc lại (H1 61% / 54% vẫn ở
  1.2, 5.13, 10; 24,97% / 32,36% ở 2.1); không số mới; số mục không đổi; 68 test qua.

**09/12/2026 (~02:30) — Tái cấu trúc báo cáo theo góp ý đọc duyệt**
- **Góp ý:** bỏ 1.2; phần đầu là bối cảnh và bài toán; 2.1–2.2 nên có đồ thị; 2.4 chỉ nêu hạn chế dữ liệu; chương
  tín hiệu lan man; phương pháp phải liệt kê kèm vấn đề giải quyết rồi mới chi tiết và lai ghép; thiết kế đánh giá
  khó hiểu và tách rời kết quả; không thấy so sánh với baseline; bảng kịch bản C khó đọc; chương kết quả quá dày;
  5.13 quá dài; chương hệ thống cần cách sử dụng phía người dùng. Đã phản biện trước khi làm: giữ kịch bản C vì là so
  sánh duy nhất với kết quả đã công bố; giữ phân tích tín hiệu dạng rút gọn vì là căn cứ chọn thành phần; giữ các quy
  tắc thiết lập cốt lõi dạng một trang thay vì bỏ.
- **Cấu trúc mới (8 chương, 5 phụ lục):** 1 Giới thiệu (bối cảnh, bài toán, phạm vi và đóng góp); 2 Dữ liệu (2.1–2.3
  dùng hình thay bảng, 2.4 hạn chế và bias, 2.5 phân tích tín hiệu thay chương 3 cũ); 3 Phương pháp (bảng tổng quan
  phương pháp – vấn đề – nguồn – bài giảng, từng phương pháp với tên chuẩn và trích dẫn, lai ghép, v2); 4 Thực nghiệm
  (thiết lập chung một lần, rồi mỗi câu hỏi một mục: so sánh baseline, đóng góp thành phần, cập nhật trong phiên, long
  tail và bias, người dùng mới, thử nghiệm với người dùng); 5 Hệ thống (luồng sử dụng 6 bước, ba chế độ, kho bài mới);
  6–8 như cũ. Phụ lục C chi tiết tín hiệu, D chi tiết thiết kế đánh giá và protocol C, E chi tiết thử nghiệm với
  người dùng. Bỏ: 1.2, đối chiếu L8 dạng mục riêng, các mục 6.5, 6.7 và bảng trùng số.
- **Nội dung sửa theo dữ liệu/mã:** mô hình được trình bày là mô hình lai có trọng số, ALS là một thành phần, không
  phải nền; tên mô hình trong bảng là "Mô hình lai của nhóm". Mục 4.2 nêu rõ: ở B vượt baseline mạnh nhất 2,3 lần; ở
  A hơn ItemKNN theo phiên 0,0023 NDCG@10, hai KTC chồng nhau, không có kết quả theo truy vấn để kiểm định cặp nên
  chưa khẳng định; ở C riêng xích Markov đã vượt bài báo. Time-decay và khung giờ được mô tả đúng chỗ tác động là ALS;
  công thức vector người dùng và độ tin cậy `1 + α·log(1 + r)` sửa theo mã. Kết luận ý 1 sửa tương ứng.
- **Hình mới:** `md/statistics/fig/` (lượt nghe theo tháng có mốc chia, phân bố, độ hỗ trợ đáp án; `scripts/data_figures.py`),
  kịch bản C dạng cột nhóm có đường tham chiếu bài báo, IPS, tỷ lệ ♥ theo nhóm người thử.
- **Kết quả:** REPORT.md 29.506 → khoảng 20.700 từ; PDF 67 → 50 trang, thân bài khoảng 25 trang. LaTeX: thêm ε, cột
  bảng không hẹp hơn token dài nhất. Kiểm tra: số mới đều tính từ file kết quả; 68 test qua. Ảnh chụp web làm sau.

**09/12/2026 (~03:30) — Báo cáo chỉ còn một mô hình, bỏ cách gọi v1/v2**
- **Yêu cầu:** không chia v1/v2; mô hình có nghệ sĩ tương tự và thể loại từ Deezer là mô hình chính.
- **Đã sửa:** bảng so sánh baseline ở 4.2 và hình kịch bản C dùng kết quả của mô hình chính trên tập kiểm tra
  (`v2_test_*.json`, cùng truy vấn với baseline): A 0,0198, B 0,2238 (gấp 2,4 lần baseline mạnh nhất), C đoán bài
  cuối 0,186 / 0,306. Bỏ cột MRR@10 vì mô hình chính không có số MRR; bỏ phương án C "mọi vị trí" vì chỉ có cho mô
  hình trước bước cuối. Phần "v1 so với v2" viết thành bước chọn tham số cuối, thêm nghệ sĩ tương tự và thể loại:
  4.3 nêu hiệu ở A, B, C; 4.6 so mô hình chính với mô hình trước bước cuối cho người dùng mới. Mục 3.7 đổi tên
  "Nghệ sĩ tương tự và thể loại"; Phụ lục A.5 đổi thành "Bộ tham số sau vòng 3"; Phụ lục B in bộ tham số cuối cho
  A, B, Acold, Bcold, C và lệnh chạy lại. Nhãn hình người dùng mới vẽ lại từ JSON đã lưu.
- **Giữ cho trung thực:** 8.2 vẫn nêu hai thành phần Deezer được thêm sau khi mô hình chưa có chúng đã được chấm
  trên tập kiểm tra, tức tập kiểm tra được chấm lần thứ hai. Hình long tail và phần tỷ lệ theo độ phổ biến dùng bộ
  trọng số trước bước cuối, ghi rõ ở 4.5.
- **Kết quả:** PDF 51 trang; 68 test qua.

**09/12/2026 (sáng) — Rút gọn báo cáo, thêm ảnh giao diện và phân công công việc**
- **Yêu cầu:** báo cáo gọn nhất có thể; chèn ảnh giao diện chế độ thử nghiệm; thêm phần phân công, tỉ lệ 4 : 3 : 3
  (Thành 40%, Nghĩa 30%, Kiên 30%) kèm MSSV.
- **Đã sửa:** rút gọn chữ ở mọi phần, giữ nguyên số liệu, bảng chính và hình. Phụ lục A chỉ còn tóm tắt quy trình,
  bảng tham số sau vòng 3 và một hình ba heatmap (`select_step7.png`). Phụ lục E bỏ các bảng phụ. Bảng kỹ thuật
  ở mục 6.3 bỏ các trích dẫn không còn được dùng. Chương 7 còn 11 hàng. Ảnh `md/app_screens/thu_nghiem_danh_sach.png`
  đặt ở 4.7, `chon_bai.png` đặt ở 5.2. Mục "Phân công công việc" không đánh số đứng trước chương 1
  (`scripts/report_text/team.md`; `build_latex` sinh `phancong.tex`). Bìa thêm MSSV.
- **Giữ cho trung thực:** A chưa xác lập được cải thiện; B gấp 2,4 lần với KTC tách nhau; H1 chưa đủ bằng chứng
  (KTC −18,8 … 5,8; p = 0,320); tập kiểm tra được chấm lần thứ hai (8.2, chương 7).
- **Kết quả:** REPORT.md từ 1244 còn khoảng 830 dòng; PDF từ 51 còn 38 trang, không có overfull; 68 test qua.

**09/12/2026 (trưa) — Khôi phục phần kết quả, rà soát ngôn từ, thêm Lời nói đầu, Tài liệu tham khảo, header/footer**
- **Vì sao:** người dùng thấy bản rút gọn mất phần kết quả, tên mục "Phương pháp của người khác" thiếu trang trọng;
  so với báo cáo nhóm 1 thì thiếu tóm tắt, danh mục tài liệu và header/footer.
- **Khôi phục kết quả:** `parameter_report.py`, `signal_statistics.py` lấy lại bản 86fe54d (đủ bảng vòng 1–3, 10 tổ
  hợp tốt nhất, ảnh hưởng từng trục, độ nhạy factors; bảng D3, D7, trần độ phủ); `v2_report.py` lấy lại các hàm
  `online_survey`, `online_robustness`, `online_appendix` (bảng M4, so sánh trong từng người thử, M3, ♥ theo số bài
  trong phiên, phân bố phiếu M7). Chương 4 đổi tên "Thực nghiệm và kết quả".
- **Ngôn từ:** chương 6 thành "Dữ liệu, thư viện và phương pháp tham khảo" (6.2 Thư viện phần mềm, 6.3 Phương pháp
  tham khảo); toàn bộ nguồn văn bản được rà lại theo văn phong khoa học (bỏ "gu", "bong bóng", "chỉ dấu", "tự tắt",
  câu cụt). Đối chiếu số liệu: không số nào mất so với HEAD ngoài cột tỷ lệ đã bỏ, không có số mới ngoài các bảng
  khôi phục.
- **Bổ sung:** Lời nói đầu kèm từ khóa (`report_text/preface.md`), Tài liệu tham khảo 12 mục chuẩn IEEE
  (`report_text/references.md`), trích dẫn trong bài đổi sang [n]; header/footer bằng fancyhdr trong `main.tex`. Bìa
  theo mẫu của lớp (Nhóm 03, mã lớp 172917); bảng phân công một dòng mỗi thành viên, có cột MSSV, bỏ tỷ lệ.
- **Kết quả:** PDF 50 trang, không có overfull; 68 test qua (một test cập nhật theo câu chữ mới của M1).

**09/12/2026 (chiều) — Bỏ in đậm tràn lan, công thức LaTeX ký hiệu tiếng Anh, sơ đồ luồng**
- **In đậm:** chỉ giữ ở dòng kết quả tốt nhất trong bảng so sánh, các câu kết quả ở 4.2 và 4.7, năm kết luận ở 8.1 và
  "Từ khóa"; nhãn đầu đoạn ở các phần khác chuyển sang in nghiêng, in đậm giữa câu bị bỏ.
- **Công thức:** các công thức trước đây viết trong khối mã (`điểm(u, i) = ...`, `aff(a) = ...`) chuyển sang LaTeX
  ($...$, $$...$$) với ký hiệu tiếng Anh (score, aff, knn, w_als, w_art, ...), có giải thích từng ký hiệu và tham số
  tương ứng ở Phụ lục A; HTML dùng MathJax. Đã kiểm tra hiển thị trong PDF.
- **Sơ đồ:** `scripts/flow_diagrams.py` (matplotlib) vẽ 6 sơ đồ: luồng chấm điểm (3.1), chia dữ liệu và quy trình
  đánh giá (4.1), một buổi thử nghiệm (4.7), kiến trúc (5.1, thay sơ đồ ký tự), luồng sử dụng (5.2), quy trình chọn
  tham số (A.1, thay sơ đồ ký tự).
- **Kết quả:** PDF 52 trang, không có overfull; số liệu không đổi; 68 test qua.

**09/12/2026 (03:30) — Ghi rõ số người thử trong mục 4.7**
- Thêm đoạn *Người thử* ở đầu phần kết quả 4.7, sinh từ `online_interleave.json` và `online_testers.jsonl` theo mốc
  chốt 21:20 ngày 08/12: 53 mã được cấp, 43 người chấm ít nhất một bài, 34 người từ 5 vòng, 18 người đủ 10 vòng, 33
  người mở phiếu (32 trả lời); nhóm 0/1/từ 2 nghệ sĩ kho cũ: 25/14/4; H1 trên 18 người.
- Dữ liệu sau mốc chốt (đến 02:04 ngày 09/12: 66 mã, 53 người đã chấm, 40 người từ 5 vòng, 22 người đủ 10 vòng, 39
  phiếu) chưa đưa vào báo cáo, chờ quyết định của nhóm.

**09/12/2026 (sáng) — Cập nhật thử nghiệm với người dùng theo 53 người thử**
- **Vì sao:** nhóm quyết định dùng toàn bộ dữ liệu thu được; trước khi quyết định, phân tích đã được chạy thử trên bản
  sao log và cho cùng kết luận.
- **Làm gì:** `interleave_report --until 2026-12-09T02:04:35` (bản ghi cuối cùng), dựng lại báo cáo; sửa tay số liệu
  ghi cứng ở Lời nói đầu, 8.1 và 8.2.
- **Kết quả:** 53 người được phân tích (66 mã đã cấp), 40 người từ 5 vòng, 21 người đủ 10 vòng, 38 phiếu trả lời; nhóm
  0/1/từ 2 nghệ sĩ kho cũ 29/19/5. H1 trên 24 người: −8,8 điểm % (KTC 95% −19,2 … 1,1; p = 0,117), vẫn chưa đủ bằng
  chứng; độ vững giữ nguyên. M1 +9,6 điểm % (p = 0,076), M2 +16,8 điểm % (p = 0,007), nhóm 0 nghệ sĩ +35,0 điểm %;
  hài lòng chung 3,34/5, Spearman ρ = 0,50. Mọi kết luận không đổi. PDF 52 trang, 68 test qua.

**09/12/2026 — Draft nội dung thuyết trình cuối kỳ**
- **Vì sao:** chuẩn bị buổi trình bày ~15 phút chiều 10/12; slide chỉ sửa sau khi nội dung được duyệt.
- **Làm gì:** viết `md/THUYET_TRINH_DRAFT.md`: 16 slide kèm thời lượng, người nói gợi ý, lời thoại, hình cần dùng, kịch
  bản demo, bảng chuẩn bị hỏi đáp và việc cần làm. Mọi số liệu lấy từ `md/REPORT.md` bản đã nộp.
- **Kết quả:** chờ nhóm duyệt; sau đó sửa tại chỗ `md/Music_Recsys.pptx`.

---

## Việc tiếp theo
- Rà code frontend đã push (nhánh `frontend-demo`) với HANDOVER Mức 3/4; demo; buổi thử 5 + 2 + 3 tối 08/12.
- Sản phẩm nộp (sáng 09/12): báo cáo PDF, README, zip mã nguồn; demo ba chế độ (buổi thử 5 + 2 + 3 ẩn lý do);
  thuyết trình ~15 phút chiều 10/12; slide khi nội dung được duyệt.
- Giai đoạn 2: SASRec/GRU4Rec làm thêm một thành phần điểm (B, C); nội dung đa phương thức; LightGCN.

## Quy ước ghi lịch sử
Mỗi khi xong một bước, có quyết định mới hoặc phải đính chính số liệu: thêm một mục có ngày, ghi
*làm gì — vì sao — kết quả — file liên quan*. Không xóa mục cũ; nếu sai thì ghi đính chính ở mục mới.
