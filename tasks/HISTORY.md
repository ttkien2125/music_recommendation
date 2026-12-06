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

---

## Việc tiếp theo
- Demo; slide khi user yêu cầu.
- Sản phẩm nộp: demo gợi ý (A/B kèm lý do), báo cáo PDF, thuyết trình ~15 phút.
- Giai đoạn 2: SASRec/GRU4Rec làm thêm một thành phần điểm (B, C); nội dung đa phương thức; LightGCN;
  form cold-start.

## Quy ước ghi lịch sử
Mỗi khi xong một bước, có quyết định mới hoặc phải đính chính số liệu: thêm một mục có ngày, ghi
*làm gì — vì sao — kết quả — file liên quan*. Không xóa mục cũ; nếu sai thì ghi đính chính ở mục mới.
