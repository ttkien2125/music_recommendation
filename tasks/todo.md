# Các bước thực hiện

Chi tiết và lý do: [plan.md](plan.md). Lịch sử toàn bộ quá trình: [HISTORY.md](HISTORY.md). Hướng: Implicit ALS + khai thác 5 nguồn dữ liệu (D1–D5) và CF theo
phiên (ItemKNN-phiên, Markov). Ba kịch bản chấm riêng: A đầu phiên, B giữa phiên (chỉ bài mới), C tái
hiện protocol bài báo gốc arXiv:2606.00125 (đoán bài kế tiếp).

**Trạng thái 08/12/2026:** Bước 1–8 xong; test v1 chấm 19/11, v2 chấm 07/12 (mỗi bản một lần). Báo cáo duy
nhất `md/REPORT.md` (+ HTML, `scripts/build_report.py`). API thật + A/B pilot sẵn sàng; chờ frontend. Nộp
báo cáo sáng thứ Tư 09/12, trình bày chiều thứ Năm 10/12. Slide: chờ duyệt nội dung.

## Đã xong
- [x] Xác nhận dataset, schema, khóa bài, timestamp (`scripts/audit_dataset.py`).
- [x] EDA tổng quát (`md/INTERACTION_STATISTICS.md`).
- [x] Thống kê cho CF + mục tiêu "bài mới" (`scripts/cf_statistics.py`, `md/CF_DATA_STATISTICS.md`).
- [x] Slide `md/Music_Recsys.pptx`, kịch bản `md/KICH_BAN_THUYET_TRINH.md`.
- [x] Đề xuất BTL được duyệt; góp ý: chưa tận dụng hết dữ liệu (thời điểm, phiên, hồ sơ user).
- [x] Môi trường `.venv` trên ổ D, cài `implicit` 0.7.3.
- [x] Chốt kế hoạch 10/11/2026: ALS chính, D1–D5, catalog toàn kho.

## Giai đoạn 1 — CF khai thác tối đa dữ liệu
- [x] 1. `md/BENCHMARK_PROTOCOL.md` → nhóm duyệt (10/11).
- [x] 2. `bench/data.py`, `bench/queries.py`, `requirements-benchmark.txt`, `tests/test_data.py` (7 test).
- [x] Mốc kiểm tra 1: không rò rỉ tương lai; tổng lượt = 4.213.960; khớp `summary.json` (10/11).
  Truy vấn: val 596, test 580 (chỉ train) / 646 (train+val).
- [x] 1b. Nhóm duyệt phần bổ sung protocol cho kịch bản B — giữa phiên (duyệt 19/11).
- [x] 2b. `build_queries(prefix=3)` + 3 test mới (10/10 qua). Truy vấn B: val 595, test 580 / 646;
  truy vấn A giữ nguyên 596 / 580 / 646.
- [x] 1c. Duyệt kịch bản C — tái hiện protocol bài báo gốc (19/11; protocol mục 11).
- [x] 2c. `bench/paper_split.py` + 4 test (25/25 qua, 19/11). T_C = 26/01/2009; user học/val/test
  791/78/665 (bài báo 638/60/638); phiên val 3.662, test 42.130; đáp án trong Top-50K: val 53,6%,
  test 50,0%; đáp án là bài nghe lại ≈ 63–65%.
- [x] 3. `scripts/signal_statistics.py` → `md/DATA_SIGNALS.md` + HTML + 2 biểu đồ (19/11; chỉ train + val).
  D2 nghệ sĩ: 59% (A) / 75% (B) đáp án thuộc nghệ sĩ đã nghe; D3: 47% đáp án B cùng nghệ sĩ với 3 bài
  đầu (A, phiên trước: 8%); D3c: Markov top-1 đúng 22,5%; D5 yếu (cosine 0,590 so với 0,545); D6 phủ 13% bài.
- [x] 4. `bench/evaluate.py` + `tests/test_evaluate.py` (5 test, 19/11).
- [x] 5. MostPop, ALS gốc, BPR + `run_experiments.py`; tinh chỉnh trên validation (A và B) — 19/11,
  21/21 test qua, kết quả `md/results/step5_val.json`. ALS tốt nhất: factors 64, reg 0,01, α 10
  (NDCG@10 val A 0,0065 / B 0,0039).
- [x] 6a. Code Bước 6 (19/11): `bench/hybrid.py` (bộ chấm chung A/B/C: ALS + D2/D3a/D4/D5, ưa thích
  nghệ sĩ, ItemKNN-phiên D3b, Markov D3c, nghe lại, phổ biến/β), `models.py` (D2 ALS ghép nghệ sĩ,
  D4 trọng số độ mới, fold-in), `evaluate.py` (chấm C: hạng đáp án, hòa tính bất lợi), 9 test mới
  `tests/test_hybrid.py` (34/34 qua).
- [x] 6b. Ablation trên validation (`run_experiments step6 A B C` → `md/results/step6_val_{A,B,C}.json`).
  NDCG@10: A 0,0065 → 0,0239; B 0,0039 → 0,2053; C tổ hợp 0,177 (Top-50K) nhưng Markov riêng 0,195
  → cần tinh chỉnh đồng thời ở Bước 7. D2 (ghép ALS), CF nghệ sĩ, β không giúp ở validation.
- [x] 7. Tinh chỉnh đồng thời → chốt `step7_params.json` → chấm test một lần (19/11). Test NDCG@10 của
  nhóm: **A 0,0200** (ALS gốc 0,0036), **B 0,2174** (0,0018), **C 0,184–0,301** (bài báo 0,158).
  Kết quả: `md/results/step7_test_{A,B,C}.json`; chi tiết trong [HISTORY.md](HISTORY.md).
- [x] Mốc kiểm tra 2 (19/11): cùng truy vấn/catalog cho mọi mô hình trong từng kịch bản (A/B 646 và
  580, C 42.130 và 379.170); test chỉ đọc trong `step7_test`; tham số chốt trước khi chấm; seed 42;
  35/35 test qua.
- [x] 8a. `md/BASELINE_REPORT.md` + `.html` + 3 biểu đồ `md/results/figures/`, sinh tự động từ JSON
  bằng `scripts/baseline_report.py` (19/11).
- [x] 8c. Báo cáo quy trình chọn tham số `md/PARAMETER_SELECTION.md` (+ HTML) — bảng/biểu đồ 3 vòng
  grid search, độ nhạy factors; lưới Bước 7 chạy lại trên val cho đúng bộ đã chốt (19/11).
- [x] 8d. Gộp protocol, tín hiệu dữ liệu, chọn tham số, kết quả vào một báo cáo `md/REPORT.md` (+ HTML),
  `scripts/build_report.py`; chuyển 10 file md cũ vào `md/archive/` (19/11). Tên file ở các mục trên là
  tên cũ, nay nằm trong `md/archive/`.
- [x] 10. Góp ý cô 03/12 (05/12): API thật cho app (`scripts/app/`), gợi ý cập nhật theo từng bài
  (`scripts/session_curve.py`), đánh giá và bias theo L8 (`scripts/l8_eval.py`), núm khám phá
  (`scripts/explore_curve.py`, chốt m = 2), phân tích interleaving (`scripts/app/interleave_report.py`).
  Đã ghép vào REPORT (06/12). Chi tiết: HISTORY 05/12.
- [x] 11a. Trọng số riêng theo độ dài phiên: **không làm** (nhóm chốt 06/12), giữ một bộ B cho mọi độ dài ≥ 1.
- [ ] 11b. Pilot online (đổi 08/12 ~03:00, thay A/B): mọi người thử cùng một danh sách 10 bài = 5 mô hình chính +
  2 nghệ sĩ chưa biết + 3 kho mới (theo gu / phổ biến), trộn thứ tự, không kệ; so trong từng người thử (phần `mix`
  của `interleave_report`). Code xong; chạy buổi thử tối 08/12 rồi điền mục 5.13 báo cáo.
- [x] 11c. Kế hoạch kho bài mới và đánh giá online đã duyệt (`tasks/plan_new_songs_online.md` bản 2, Deezer).
- [x] 11d. v2 khóa và chấm test 07/12 17:08–17:10; app dựng lại, tương đương benchmark (HISTORY 07/12 17:08).
- [x] 11d2. **(Xong: khóa 21:58, test 22:07 — HISTORY 07/12 tối)** **v2 cho kịch bản C (nhóm yêu cầu 07/12 17:25, "khách quan vì sản phẩm dùng v2"):** cách (2) — từ C v1
  đã khóa (knn 3, mk 10, rep 0,1, chỉ thành phần thưa) thêm núm v2 (art_w để β có tác dụng, β, gen_w, cap), chọn hai giai
  đoạn trên validation C (lưới nhỏ hơn vì đường điểm dày chậm), báo nhóm duyệt → khóa → chấm test C một lần (cả Top-50K,
  toàn kho; thêm dòng chỉ đáp án bài mới với user). Không dùng tham số B của sản phẩm cho C (sản phẩm không gợi ý lại
  bài đã nghe, 63% đáp án C là bài nghe lại). Tạm dừng các lượt thu khi chạy (bộ nhớ).
- [x] 11e0. **(Đã sửa bằng `relabel` 07/12 17:50, HISTORY)** **LỖI PHÂN VÙNG kho mới (phát hiện 07/12 17:35, lượt chính đã dừng):** mẫu 60 bài cho thấy khoảng một nửa
  "K-pop" không phải K-pop (Halestorm, Thornhill, True Damage, Dj Boss… — lọt qua danh sách tương tự, ngưỡng fan K-pop
  thấp) và khoảng một nửa "US-UK" không phải tiếng Anh (rap Pháp/Đức, Latin, Brazil — mặc định mọi thứ không phải chữ
  châu Á là US-UK). Cần: nhận diện ngôn ngữ tên bài theo nghệ sĩ (thư viện nhận diện ngôn ngữ) + tỉ lệ thể loại album
  (Latin 197, Brazil, châu Phi, Ả Rập), K-pop cần Hangul hoặc album Asian Music hoặc nguồn playlist K-pop; gán lại vùng
  cho bản ghi đã có (không thu lại). **Nhóm đã chốt (17:40):** nhạc ngoài tiếng Anh → vùng "Quốc tế" ≤10% kho, chỉ
  tầng nổi tiếng; hạ ngưỡng fan K-pop (đề xuất 500 → 100) kèm điều kiện nhận diện K-pop chặt; rồi thu bù. Nghe thử: 57/60 mẫu phát
  được; 3 bài K-pop `readable=false` (bản quyền vùng) → app kiểm tra `readable` khi phát, lùi về link YouTube.
- [x] 11e. **Kho mới đã thu xong (07/12 18:16): 127.687 bài** (A 30.320, US-UK 67.618, Quốc tế 16.807, K-pop 10.757,
  V-pop 2.185). Không thu thêm. Khi nạp: gộp `new_catalog.jsonl` + `new_catalog_vpop.jsonl` (bỏ trùng mã nghệ sĩ/bài).
- [x] 11f. (làm sớm tối 07/12) Kho mới vào API, kệ 5 bài (team-draft theo gu / phổ biến theo vùng), tìm hai kho
  không dấu, dịch seed ngoài kho, `/api/preview`, log hiển thị, phân tích kệ, API.md/HANDOVER Mức 4; báo cáo v2
  (`scripts/v2_report.py`: 1.2, 4.5, 4.6, 5.13, 5.15, 6.2, 6.11, 7.5; chương 7–10). **Cắt:** học dần vector bài mới
  và số đếm online (H2) — không làm, ghi hướng phát triển.
- [x] 11g. (Xong 21:55: v1 0, v2 Acold 8/624) Đo thêm Acold "trúng bài của nghệ sĩ mới" v1/v2 trên test (tham số đã chốt, chỉ đo) — chạy sau lưới C.
- [x] 11h. (Xong 07/12 khuya) Ba chế độ app: accurate 10 + 0, balanced 7 + 3, explore 2 + 8; interleave trộn cả ba (thiết kế cũ, không dùng; pilot xem 11b).
- [ ] 12. Tích hợp app của thành viên (`frontend/`) với API thật trên máy demo (07–08/12).
- [x] 13a. Tái cấu trúc REPORT theo dàn ý L0 (10 chương + 2 phụ lục), ghép phần L8 (06/12).
- [ ] 13b. Ảnh chụp app + thư viện giao diện vào chương 7–8; PDF; README cuối; zip mã nguồn.
- [ ] 8b. Cập nhật slide `md/Music_Recsys.pptx` (sửa tại chỗ) — chờ duyệt nội dung.
- [ ] 9. Sản phẩm nộp: demo gợi ý (ba chế độ, có lý do; buổi thử A/B ẩn lý do), báo cáo PDF, thuyết trình ~15 phút.

## Giai đoạn 2
- [ ] Mô hình chuỗi (GRU4Rec/SASRec) cho kịch bản giữa phiên.
- [ ] Nhánh multimodal (lyrics / audio / metadata).
- [ ] Hybrid CF + nội dung.
- [ ] LightGCN (nếu chưa làm).
- [x] Form khảo sát cho cold-start user: đã có trong app (chọn 3 nghệ sĩ + 3 bài, `seeds`).
