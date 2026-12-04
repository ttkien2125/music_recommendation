# Khung slide — Phê duyệt đề xuất BTL (24/10/2026)

Môn IT4613 Hệ gợi ý. Bản nháp nội dung, **chưa dựng slide**. Số liệu tính lại từ file gốc
bằng `scripts/cf_statistics.py` (chi tiết: `md/CF_DATA_STATISTICS.md`, `md/statistics/cf/`).
Mỗi slide gồm: **Nội dung** (đưa lên slide) và **Ý nghĩa / Lời nói** (giải thích khi trình bày).

---

## Slide 1 — Tiêu đề

- Tên đề tài (đề xuất): **Gợi ý bài hát mới cho người dùng bằng lọc cộng tác trên phản hồi ẩn**
- Nhóm, thành viên (họ tên, MSSV, email) — *cần bổ sung*

---

## Slide 2 — Bài toán và Input/Output

**Nội dung**
- Bối cảnh: kho nhạc hàng trăm nghìn bài; người dùng chỉ biết một phần nhỏ.
- Kịch bản: khi user bắt đầu phiên nghe mới → hệ thống đưa **10 bài user chưa từng nghe**.
- Input: `user_id` + lịch sử nghe (nghệ sĩ, tên bài, thời điểm) trước thời điểm gợi ý.
- Output: Top-10 bài mới, xếp theo điểm phù hợp.
- Yêu cầu: chỉ học từ hành vi nghe (không có rating); chỉ dùng dữ liệu quá khứ; đo được chất lượng.

**Ý nghĩa / Lời nói**
- "Chỉ bài mới" theo góp ý của cô: bài toán là *khám phá*, không phải nhắc lại bài cũ.
  Vì vậy mọi bài user đã nghe bị loại khỏi danh sách gợi ý và khỏi nhãn đánh giá.

---

## Slide 3 — Nguồn dữ liệu và kiểm tra chất lượng

**Nội dung**
- MMMR-Data-LLM (Zenodo 10.5281/zenodo.20431748), xây từ **LastFM-1K**; ZIP khớp MD5.
- File dùng: `user_sessions_with_completion.csv` — 4.213.960 dòng, 02/2005 – 06/2009.

| Kiểm tra | Kết quả |
| --- | --- |
| Thiếu user / nghệ sĩ / tên bài | 0 dòng |
| Trùng (user, thời điểm, bài) | 0 dòng |
| `track_index` trống | 24,97% → không dùng làm ID |
| `completion_ratio` trống | 32,36% |

**Ý nghĩa / Lời nói**
- Dữ liệu sạch, không cần loại dòng → mọi lượt nghe đều được giữ.
- ID bài = `nghệ sĩ + tên bài` (chuẩn hóa chữ thường, bỏ khoảng trắng) vì `track_index`
  thiếu 1/4 và index 0 là một bài thật, không phải padding.
- `user_listening_duration` thực chất = khoảng cách tới bài kế tiếp (khớp 100%), trống
  đúng ở bài cuối mỗi phiên → completion ratio là đại lượng suy ra, không phải thời gian nghe thật.

---

## Slide 4 — Tổng quan ma trận user × bài

**Nội dung**

| Chỉ số | Giá trị |
| --- | --- |
| User / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe | 4.213.960 |
| Cặp user–bài khác nhau | 1.704.234 |
| Số ô ma trận | 311.539.778 |
| **Complement Ratio (độ thưa)** | **99,45%** |
| Lượt là nghe lại bài đã nghe | 59,56% |

Công thức: mật độ = số cặp khác nhau / (U × I); độ thưa = 1 − mật độ.

**Ý nghĩa / Lời nói**
- 99,45% ô trống: mỗi user chỉ chạm tới ~0,5% kho nhạc → đúng bài toán CF thưa.
- Ô trống ≠ "không thích", chỉ là "chưa quan sát" → phải dùng mô hình cho **phản hồi ẩn**.
- 59,56% lượt là nghe lại → số lần nghe mang thông tin về mức độ yêu thích, nên giữ
  lại làm trọng số thay vì chỉ ghi "có nghe / không nghe".

---

## Slide 5 — Phân bố theo user, bài, cặp

**Nội dung**

| Đại lượng | Min | Trung vị | TB | Max |
| --- | --- | --- | --- | --- |
| User: số bài khác nhau | **157** | 1.571,5 | 2.093,7 | **18.515** |
| User: lượt nghe | 500 | 3.505 | 5.176,9 | 41.110 |
| Bài: số user nghe | **1** | **2** | 4,45 | 235 |
| Cặp user–bài: số lần nghe | 1 | 1 | 2,47 | 172 |

Cặp user–bài: 54,6% nghe 1 lần · 33,1% nghe 2–4 lần · 12,3% nghe ≥5 lần.

**Ý nghĩa / Lời nói**
- **Phía user giàu dữ liệu:** user ít nhất cũng có 157 bài → không có user "noise",
  không cần lọc user; đủ lịch sử để học vector sở thích cho từng người.
- **Phía bài nghèo dữ liệu:** trung vị chỉ 2 người nghe một bài → khó tìm "láng giềng"
  dựa trên bài chung.
- Hai phía lệch nhau: ít user (814) nhưng rất nhiều bài (382K).
- Số lần nghe lệch mạnh (đa số 1, đuôi tới 172) → cần nén bằng log khi làm trọng số.

---

## Slide 6 — Long tail

**Nội dung** (biểu đồ `md/statistics/cf/long_tail.png`)
- Gini (lượt nghe theo bài) = **0,64**.
- Top 1% bài = 18,2% lượt · top 10% = 54,4% · 8% số bài đủ cho 50% lượt.

| Số user nghe bài | % số bài | % lượt nghe |
| --- | --- | --- |
| 1 | 39,68% | 12,58% |
| 2–4 | 37,82% | 20,34% |
| 5–9 | 12,92% | 16,25% |
| 10–49 | 8,83% | 36,15% |
| ≥ 50 | 0,75% | 14,67% |

**Ý nghĩa / Lời nói**
- Đúng hiện tượng long tail cô nhận xét: số ít bài phổ biến chiếm phần lớn lượt nghe,
  77,5% bài chỉ có 1–4 người nghe.
- Bài hiếm không phải "noise" — chúng là phần lớn kho nhạc, và chính là bài mới mà
  user cần được gợi ý. Nếu lọc bỏ, hệ thống sẽ chỉ còn gợi ý bài phổ biến.
- Mô hình dễ thiên vị bài phổ biến → cần metric riêng cho long tail khi đánh giá.

---

## Slide 7 — Thời gian, phiên nghe, xu hướng

**Nội dung** (biểu đồ `md/statistics/cf/monthly.png`)
- Lượt nghe tăng dần 2005 → 2008 (2008: 1,29 triệu lượt).
- Tỷ lệ lượt nghe là *lần đầu nghe bài đó* ổn định ~37–40% từ 2007.
- 421.396 phiên, mỗi phiên đúng 10 bài, các phiên cách nhau > 20 phút.
- Trung vị 3 bài mới / phiên; 23,8% phiên không có bài mới.
- Độ trùng nghệ sĩ giữa giai đoạn train và test của mỗi user (Jaccard): trung vị **0,157**.

**Ý nghĩa / Lời nói**
- Người dùng liên tục khám phá: ~40% lượt nghe là bài lần đầu → nhu cầu gợi ý bài mới là thật.
- Sở thích thay đổi theo thời gian (chỉ ~16% nghệ sĩ trùng) → phải **chia dữ liệu theo
  thời gian**, không chia ngẫu nhiên; xu hướng gần đây là hướng cải tiến sau.
- Phiên đã được tác giả cắt cố định 10 bài → không suy ra độ dài phiên tự nhiên.

---

## Slide 8 — Chia dữ liệu theo thời gian và mục tiêu "bài mới"

**Nội dung**
- Mốc T1 = 08/06/2008, T2 = 30/11/2008 (phân vị 70% / 85% thời điểm bắt đầu phiên).

| Phần | Lượt | User | Bài | Độ thưa |
| --- | --- | --- | --- | --- |
| Train | 2.949.710 | 706 | 331.518 | 99,47% |
| Validation | 631.940 | 666 | 178.400 | 99,68% |
| Test | 632.100 | 689 | 173.641 | 99,68% |

- Bài mới với user trong test: 228.669. Độ hỗ trợ của chúng trong train
  (biểu đồ `test_target_support.png`):

| Số user nghe bài đó trong train | % bài mục tiêu |
| --- | --- |
| 0 — không có trong train | **22,24%** |
| 1 | 10,48% |
| 2–4 | 19,01% |
| ≥ 5 | 48,28% |

- Chỉ 0,67% bài mục tiêu nằm trong top-100 phổ biến; 4,45% trong top-1.000.
- **64,4%** bài mục tiêu thuộc nghệ sĩ user đã nghe trước đó.

**Ý nghĩa / Lời nói**
- Chia theo thời gian mô phỏng đúng thực tế: học quá khứ, dự đoán tương lai, không rò rỉ.
- 22,24% bài mục tiêu chưa từng xuất hiện trong train → **mọi mô hình CF thuần đều
  không gợi ý được** → trần độ phủ của CF ≈ 77,8%. Đây là giới hạn, cũng là lý do cho
  nhánh multimodal sau.
- Bài mục tiêu hầu như không phải bài phổ biến → gợi ý theo độ phổ biến gần như vô ích;
  cần mô hình cá nhân hóa.
- 64,4% cùng nghệ sĩ → lịch sử nghe chứa tín hiệu cộng tác mạnh mà CF khai thác được.
- 107 user test không có lịch sử train → cold-start user, báo cáo riêng.

---

## Slide 9 — Biến đổi dữ liệu cho CF

**Nội dung** (sơ đồ pipeline)

1. Log nghe → chuẩn hóa ID bài (`nghệ sĩ || tên bài`).
2. Chia train / validation / test theo T1, T2; không cắt phiên.
3. Gộp lượt nghe train → ma trận thưa CSR **706 × 331.518**, giá trị `r_ui` = số lần nghe.
4. `p_ui = 1` nếu `r_ui > 0` (sở thích); `c_ui = 1 + α·log(1 + r_ui)` (độ tin cậy).
5. Huấn luyện → chấm điểm mọi bài trong catalog train → **loại bài đã nghe** → Top-10.
6. Không lọc bài hiếm ở bản chính; không dùng completion ratio.

**Ý nghĩa / Lời nói**
- Bước 4 theo đúng WMF trong bài giảng (L3, slide 41); dùng log vì 54,6% cặp chỉ nghe
  1 lần còn có cặp nghe 172 lần — không nén thì vài bài nghe lặp lấn át (Hu et al. 2008
  cũng đề xuất dạng log).
- Không lọc vì lọc bài ≥2 user (tính trên train) giảm bài mục tiêu còn gợi ý được từ
  77,8% xuống 67,3%; ≥5 user còn 48,3% — mất đúng phần long tail cần gợi ý.
- Không dùng completion ratio: thiếu 32%, suy ra từ timestamp, lần đầu nghe và nghe lại
  gần bằng nhau (0,939 / 0,941) → không phân biệt được thích / không thích.

---

## Slide 10 — Mô hình chính: Implicit ALS (Weighted Matrix Factorization)

**Nội dung** (L3 slide 40–41; Hu, Koren, Volinsky 2008)
- Mỗi user `x_u` và mỗi bài `y_i` là vector ẩn k chiều; điểm = `x_uᵀ y_i`.
- Hàm mục tiêu: `min Σ_{u,i} c_ui (p_ui − x_uᵀ y_i)² + λ(Σ‖x_u‖² + Σ‖y_i‖²)`.
- Tổng trên **mọi** ô (cả ô trống với c = 1) → ô trống là tín hiệu âm yếu.
- Giải xen kẽ: cố định Y giải X, cố định X giải Y (nghiệm đóng).
- Tham số thử: k ∈ {32, 64}, λ ∈ {0,01; 0,1}, α ∈ {10, 40}.

---

## Slide 11 — Mô hình đối chứng: BPR (Bayesian Personalized Ranking)

**Nội dung** (L3 slide 42–47; Rendle et al. 2009)
- Học thứ tự: với mỗi user, bài đã nghe `i` phải xếp trên bài chưa nghe `j`.
- `max Σ ln σ(x_uᵀ y_i − x_uᵀ y_j) − λ‖Θ‖²`, học bằng SGD trên bộ ba (u, i, j).
- Chỉ dùng có nghe / không nghe, không dùng số lần nghe.

**Ý nghĩa / Lời nói**
- Cùng loại dữ liệu và cùng dạng vector ẩn như ALS; khác ở hàm mục tiêu (xếp hạng
  theo cặp) và việc bỏ số lần nghe → so sánh ALS vs BPR trả lời câu hỏi
  *"số lần nghe lặp có giúp gợi ý bài mới tốt hơn không?"*.

---

## Slide 12 — Lý do chọn mô hình dựa trên thống kê

**Nội dung**

| Thống kê | Hệ quả | Quyết định |
| --- | --- | --- |
| Chỉ có lượt nghe, không rating; 59,56% lượt nghe lại | Phản hồi ẩn, có cường độ | Mô hình cho implicit feedback (L3), giữ số lần nghe → **ALS** |
| Độ thưa 99,45%; trung vị 2 user/bài; 77,5% bài ≤4 user | Ít bài chung giữa các user → láng giềng (KNN) yếu | Mô hình **vector ẩn** (MF) khái quát qua quan hệ bắc cầu |
| Bài mục tiêu hiếm khi phổ biến (0,67% trong top-100) | Popularity không giải quyết được | Cần **cá nhân hóa**, xếp hạng toàn catalog |
| 64,4% bài mục tiêu cùng nghệ sĩ đã nghe | Có tín hiệu cộng tác | CF khai thác được, không cần nội dung ở giai đoạn 1 |
| 706 user × 331.518 bài | Item-KNN toàn catalog ≈ 6,2 tỷ cặp đồng xuất hiện | ALS/BPR chạy được trên CPU |
| Cặp nghe 1 lần chiếm 54,6%, đuôi 172 lần | Cường độ lệch | `c_ui` dạng log trong ALS |
| Cần đánh giá thứ hạng Top-10 bài mới | Mục tiêu là ranking | **BPR** tối ưu ranking trực tiếp → đối chứng |

**Ý nghĩa / Lời nói**
- Không chọn KNN (L2): dữ liệu quá thưa ở phía bài và chi phí item-item quá lớn.
- Không chọn content-based (L4) làm chính: nội dung chỉ có cho Top-50K, phủ 58,97% lượt →
  để dành cho nhánh multimodal.
- Không chọn knowledge-based (L5): không có yêu cầu tường minh hay cơ sở tri thức; ý tưởng
  hỏi user chỉ dùng cho form khảo sát cold-start sau này.
- ALS là lựa chọn đề xuất theo đặc điểm dữ liệu; kết luận ALS hay BPR tốt hơn chỉ đưa ra
  sau khi đo trên validation.

---

## Slide 13 — Dữ liệu có phù hợp không?

**Nội dung**

| Phù hợp | Hạn chế → cách xử lý |
| --- | --- |
| Log thật, có timestamp → chia theo thời gian | 22,24% bài mục tiêu ngoài train → báo cáo độ phủ; nhánh multimodal |
| User có lịch sử dài (≥157 bài) | Long tail mạnh → metric riêng cho bài ít phổ biến |
| Đủ lớn: 1,24 triệu cặp trong train | 107 user test không có lịch sử → báo cáo riêng; form khảo sát (sau) |
| Dữ liệu sạch, không trùng | Completion ratio không tin cậy → không dùng |

**Kết luận:** dữ liệu phù hợp cho gợi ý Top-N bài mới bằng CF trên phản hồi ẩn, với
giới hạn đã đo được và hướng xử lý rõ ràng.

---

## Slide 14 — Đánh giá và kế hoạch

**Nội dung**
- Truy vấn: phiên validation/test đầu tiên có bài mới của mỗi user có lịch sử train.
- Metric: Recall@10, NDCG@10; độ phủ mục tiêu; catalog coverage, độ phổ biến trung bình
  của bài gợi ý, Recall trên bài ít phổ biến.
- Chọn tham số trên validation, chấm test một lần.
- Giai đoạn 1: protocol → split/ma trận → ALS, BPR → bảng kết quả.
- Giai đoạn 2: nhánh multimodal (embedding lyrics/audio/metadata có sẵn) + hybrid với CF,
  re-ranking long tail, trọng số xu hướng gần đây, form khảo sát cold-start.

---

## Slide 15 — Tài liệu tham khảo

- Hu, Koren, Volinsky (2008). Collaborative Filtering for Implicit Feedback Datasets.
- Rendle et al. (2009). BPR: Bayesian Personalized Ranking from Implicit Feedback.
- Bài giảng IT4613 — L2, L3 (lọc cộng tác), L4 (nội dung), L5 (tri thức).
- MMMR-Data-LLM, Zenodo 10.5281/zenodo.20431748; arXiv:2606.00125 (LastFM-1K).
- Thư viện dự kiến: `implicit`, `scipy.sparse`.
