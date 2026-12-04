# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · 19/11/2026

Dữ liệu MMMR-Data-LLM (LastFM-1K). Số liệu sinh tự động từ `md/results/*.json` bằng `scripts/build_report.py`. Lịch sử quá trình làm: [tasks/HISTORY.md](../tasks/HISTORY.md).

**Mục lục:** 1. Tóm tắt · 2. Dữ liệu · 3. Protocol đánh giá · 4. Tín hiệu trong dữ liệu (D1–D6) · 5. Mô hình · 6. Quy trình chọn tham số · 7. Kết quả · 8. Kiểm soát chất lượng, giới hạn, hướng tiếp · Phụ lục

## 1. Tóm tắt

- Góp ý của cô: nhóm **chưa tận dụng hết dữ liệu cho lọc cộng tác (CF)**, nhất là dữ liệu phiên. Nhóm giữ Implicit ALS làm nền và bổ sung các nguồn dữ liệu chưa dùng: D1 (dữ liệu mới), D2 (nghệ sĩ), D3 (phiên: vector phiên, ItemKNN-phiên, Markov chuyển tiếp), D4 (độ mới), D5 (giờ nghe).
- **Điểm test chính thức (chấm một lần), NDCG@10:** kịch bản A 0,0200 so với ALS gốc 0,0036 (×5,5); kịch bản B 0,2174 so với 0,0018 (×124); ở B, 34,5% user có ít nhất một bài mới trúng trong Top-10.
- **So với bài báo gốc** (arXiv:2606.00125, LLM đa phương thức), theo protocol tái hiện (kịch bản C, đoán mọi vị trí trong phiên test): NDCG@10 của nhóm 0,189 (Top-50K) / 0,301 (toàn kho) so với 0,158; Recall@10 0,219 / 0,349 so với 0,327.
- Nguồn đóng góp lớn nhất: **ưa thích nghệ sĩ theo ngữ cảnh** và **dữ liệu phiên** (ItemKNN-phiên, Markov). Độ mới giúp vừa phải; giờ nghe giúp rất ít; ghép nghệ sĩ trực tiếp vào ALS và trừ điểm phổ biến (β) không giúp.

### Ba kịch bản đánh giá

| Kịch bản | Câu hỏi | Đáp án | Danh sách xếp hạng |
| --- | --- | --- | --- |
| **A — đầu phiên** | User vừa mở phiên mới: gợi ý 10 bài | Bài **mới với user** trong phiên đó | Toàn kho 382.727 bài, bỏ bài đã nghe |
| **B — giữa phiên** | User đã nghe 3 bài đầu phiên: gợi ý 10 bài | Bài mới ở lượt 4–10 | Như A |
| **C — protocol bài báo** | Đoán **bài kế tiếp** trong phiên | 1 bài, được phép là bài đã nghe | Top-50K hoặc toàn kho |

Chia theo thời gian: A/B học trên phiên trước 08/06/2008, chọn tham số trên đoạn đến 30/11/2008, test từ 30/11/2008 (học lại trên train + validation trước khi chấm test). C dùng mốc phân vị 90% (26/01/2009) và validation 81 user ngẫu nhiên như bài báo. Metric: Recall@K, NDCG@K (A/B: K = 10, IDCG trên toàn bộ đáp án; C: K ∈ {5, 10, 20}). **Test chỉ chấm một lần cho mỗi kịch bản**, sau khi tham số đã được ghi vào `md/results/step7_params.json`. Luật đầy đủ: chương 3.

## 2. Dữ liệu

Nguồn: `Completion Ratio/user_sessions_with_completion.csv` của MMMR-Data-LLM (LastFM-1K). Số liệu tính
bằng `scripts/dataset_statistics.py` và `scripts/cf_statistics.py` (08/10 và 24/10/2026); số gốc trong
`md/statistics/` và `md/statistics/cf/`. Bản đầy đủ của các thống kê cũ nằm trong `md/archive/`.

### 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| User / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp user–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận user × bài | **99,45%** (user × nghệ sĩ: 98,99%) |
| Phiên | 421.396, **mỗi phiên đúng 10 lượt**, hai phiên cách nhau > 20 phút |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu user/nghệ sĩ/tên bài; dòng trùng | 0; 0 |

- **Bài** = `lower(strip(nghệ sĩ)) || lower(strip(tên bài))`. Không dùng `track_id` (1.014 khóa có > 1 id),
  `track_index` (thiếu 24,97%), `completion_ratio` (thiếu 32,36%, chỉ suy từ khoảng cách timestamp, không
  phân biệt hành vi).
- Phiên đã được tác giả dataset cắt cố định 10 lượt → không suy luận về độ dài phiên thật.

### 2.2 Phân bố và long tail

| Đại lượng | Min | Trung vị | Trung bình | P95 | Max |
| --- | --- | --- | --- | --- | --- |
| User: lượt nghe | 500 | 3.505 | 5.176,9 | 15.060,5 | 41.110 |
| User: bài khác nhau | 157 | 1.571,5 | 2.093,7 | 5.334,7 | 18.515 |
| Bài: số user nghe | 1 | **2** | 4,45 | 16 | 235 |
| Cặp user–bài: số lần nghe | 1 | 1 | 2,47 | 8 | 172 |

- Gini theo lượt nghe/bài 0,64. Top 10% bài chiếm 54,4% lượt nghe; **39,7% số bài chỉ có 1 người nghe**.
- 54,6% cặp user–bài chỉ nghe 1 lần → độ tin cậy ALS dùng `1 + α·log(1 + số lần)` thay vì số lần thô.

![Long tail](statistics/cf/long_tail.png)

### 2.3 Mục tiêu "bài mới" và giới hạn của CF

Mô phỏng trên phiên test (sau 30/11/2008), đáp án là bài user **chưa từng nghe**:

| Số user đã nghe bài đáp án trong train | % bài đáp án test |
| --- | --- |
| 0 (CF thuần không thể gợi ý) | 22,24% |
| 1 | 10,48% |
| 2–4 | 19,01% |
| 5–9 | 14,54% |
| ≥ 10 | 33,74% |

- 23,8% phiên không có bài mới nào; phiên có bài mới có trung vị 3 bài mới.
- Bài đáp án hiếm khi phổ biến: chỉ 4,45% nằm trong top-1.000 bài của train → MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ user đã nghe** → tín hiệu nghệ sĩ mạnh (chương 4).
- Jaccard tập nghệ sĩ train và test của mỗi user: trung vị 0,157 → sở thích thay đổi theo thời gian, ủng
  hộ trọng số độ mới (D4).
- Lọc bài ít người nghe làm ma trận bớt thưa nhưng mất nhanh đáp án (lọc ≥ 5 user: chỉ còn 48% đáp án
  gợi ý được) → **không lọc**, catalog là toàn kho.

![Lượt nghe theo tháng](statistics/cf/monthly.png)

## 3. Protocol đánh giá

Protocol chốt ngày 10/11/2026 (trước khi chạy mô hình); **bổ sung kịch bản B (giữa phiên) ngày 17/11/2026;
kịch bản C (tái hiện protocol bài báo gốc) ngày 19/11/2026** — luật của C ở mục 3.11.
Kế hoạch đầy đủ: [tasks/plan.md](../tasks/plan.md).
Mọi mô hình (MostPop, BPR, ItemKNN-phiên, Markov-phiên, ALS gốc, ALS + D1–D5) dùng **cùng** protocol
này trong từng kịch bản.
Các con số ghi "(xác nhận ở Bước 2)" được tính lại bằng code trước khi chạy mô hình.

### 3.1 Bài toán

Ba kịch bản, đánh giá và báo cáo **tách riêng**. Phần bổ sung ngày 17/11 và 19/11 không thay đổi luật
của kịch bản A.
- **A — đầu phiên**, **B — giữa phiên**: chỉ gợi ý bài mới với user (mục 3.1–3.10).
- **C — tái hiện protocol bài báo gốc** (arXiv:2606.00125, mục 3.11): đoán bài kế tiếp, cho phép bài
  nghe lại; dùng để so sánh ngang hàng với bảng kết quả của bài báo.

#### Kịch bản A — đầu phiên

| | |
| --- | --- |
| **Kịch bản** | User mở một phiên nghe mới; hệ thống đưa ra 10 bài trước khi user nghe bài nào trong phiên |
| **Input** | `user_id`; mọi lượt nghe của user **trước** thời điểm bắt đầu phiên (nghệ sĩ, tên bài, thời điểm, phiên); thời điểm bắt đầu phiên |
| **Output** | Danh sách 10 bài xếp hạng, **không chứa bài user đã nghe** trước thời điểm đó |
| **Đáp án (nhãn)** | Các bài khác nhau trong phiên đó mà user **chưa từng nghe** trước khi phiên bắt đầu |

#### Kịch bản B — giữa phiên (bổ sung 17/11)

| | |
| --- | --- |
| **Kịch bản** | User đã nghe **3 lượt đầu** của phiên; hệ thống đưa ra 10 bài cho phần còn lại của phiên |
| **Input** | Như A, cộng thêm 3 lượt đầu của phiên hiện tại; thời điểm gợi ý là lúc bắt đầu lượt thứ 4 |
| **Output** | Danh sách 10 bài xếp hạng, không chứa bài user đã nghe, **kể cả 3 lượt đầu phiên** |
| **Đáp án (nhãn)** | Các bài khác nhau ở **lượt 4–10** của phiên mà user chưa từng nghe trước lượt thứ 4 (bài nghe lần đầu ở lượt 1–3 rồi nghe lại **không** phải đáp án) |

### 3.2 Dữ liệu và định danh

- Nguồn: `Completion Ratio/user_sessions_with_completion.csv` (MMMR-Data-LLM, LastFM-1K): 4.213.960 lượt,
  814 user, 421.396 phiên (mỗi phiên đúng 10 lượt, các phiên cách nhau > 20 phút).
- **Bài** = `lower(strip(artist_name)) || lower(strip(track_name))` → 382.727 bài.
- **Nghệ sĩ** = `lower(strip(artist_name))` → 43.405 nghệ sĩ.
- Giữ mọi dòng (0 dòng thiếu user/nghệ sĩ/tên bài, 0 bản ghi trùng).
- **Không dùng** `track_id` (không nhất quán), `track_index` (trống 24,97%), `song_duration_seconds`,
  `user_listening_duration_seconds`, `completion_ratio` (thiếu 32,36%, không đo thời gian nghe thật).
- Metadata / embedding: không dùng ở giai đoạn 1.

### 3.3 Chia dữ liệu theo thời gian

1. Xếp 421.396 phiên theo thời điểm bắt đầu.
2. **T1 = 08/06/2008** (phân vị 70%), **T2 = 30/11/2008** (phân vị 85%) — mốc chung cho mọi user.
3. Gán từng phiên, **không cắt đôi phiên**:

| Phần | Điều kiện | Lượt | Phiên |
| --- | --- | --- | --- |
| Train | phiên kết thúc trước T1 | 2.949.710 | 294.971 |
| Validation | bắt đầu ≥ T1 và kết thúc < T2 | 631.940 | 63.194 |
| Test | bắt đầu ≥ T2 | 632.100 | 63.210 |
| Loại | phiên vắt qua T1 hoặc T2 | 210 | 21 |

Mốc được chốt trước khi chạy bất kỳ mô hình nào và không chỉnh theo kết quả.

### 3.4 Hai chế độ học

| Chế độ | Dữ liệu học mô hình | Dùng để |
| --- | --- | --- |
| **Tinh chỉnh** | Train | Chấm validation, chọn mọi tham số |
| **Cuối cùng (D1)** | Train + validation | Chấm test **một lần**, với tham số đã chọn |

"Dữ liệu học" quyết định: ma trận user×bài, user×nghệ sĩ, độ phổ biến `pop(i)`, ma trận đồng xuất hiện
phiên, giờ địa phương ước lượng của user. Không thành phần nào được dùng lượt nghe sau mốc tương ứng (T1
khi tinh chỉnh, T2 khi chấm test).

Để đo riêng đóng góp của D1, test cũng được chấm thêm với mô hình chỉ học trên train (cùng tham số).

### 3.5 Truy vấn

#### 3.5.1 Kịch bản A

- **Một truy vấn cho mỗi user:** phiên **đầu tiên** của user trong đoạn validation (hoặc test) có ít nhất
  một bài mới.
- **User đủ điều kiện:** có ít nhất một lượt nghe trong dữ liệu học của chế độ tương ứng. Đã đo: 582 user
  có lịch sử train xuất hiện trong test; 107 user trong test không có lịch sử train (xác nhận ở Bước 2,
  kể cả số user được bổ sung khi học trên train + validation).
- User không đủ điều kiện: không chấm, chỉ đếm và báo cáo riêng (cold-start user — giai đoạn 2).
- **Thời điểm gợi ý t** = thời điểm bắt đầu phiên truy vấn.
- **Lịch sử của truy vấn** = mọi lượt nghe của user có thời điểm < t (gồm cả đoạn validation khi chấm
  test). Dùng để: loại bài đã nghe; tính vector phiên gần nhất (D3a) và vector khung giờ (D5) bằng
  fold-in; tìm bài trong phiên gần nhất (D3b). Fold-in không cập nhật vector bài, nên không làm lộ đáp
  án.
- **Ngữ cảnh của truy vấn:** khung giờ địa phương và ngày thường/cuối tuần tại t (D5).

#### 3.5.2 Kịch bản B

Giống 3.5.1 (một truy vấn mỗi user, cùng điều kiện user, cùng cách loại bài đã nghe), chỉ khác:

- **Phiên truy vấn:** phiên **đầu tiên** của user trong đoạn validation (hoặc test) có ít nhất một đáp
  án theo định nghĩa của B. Phiên này được chọn độc lập với A nên có thể khác phiên truy vấn của A; số
  truy vấn của B được đếm và báo cáo riêng.
- **Phần đầu phiên** = 3 lượt đầu của phiên, xác định theo **thứ tự** lượt nghe (không theo so sánh
  timestamp, để không phụ thuộc lượt trùng thời điểm). Luôn tồn tại vì mỗi phiên có đúng 10 lượt.
- **Thời điểm gợi ý t** = thời điểm của lượt thứ 4.
- **Lịch sử của truy vấn** = mọi lượt nghe trước phiên + 3 lượt đầu phiên.
- **Tín hiệu phiên hiện tại:** 3 lượt đầu phiên đóng vai "phiên gần nhất" mới nhất cho D3a (vector
  phiên bằng fold-in) và D3b (đồng xuất hiện). Ma trận đồng xuất hiện vẫn chỉ tính từ dữ liệu học.
- **Ngữ cảnh (D5):** tính tại t của B.

### 3.6 Catalog ứng viên

- **Catalog = toàn bộ 382.727 bài** trong kho, chung cho mọi mô hình và cả hai chế độ.
- Lý do: dịch vụ nhạc thật biết toàn bộ kho của mình, kể cả bài chưa ai nghe. Biết bài *tồn tại* không
  làm lộ *ai nghe* bài đó; điểm của mọi bài chỉ được tính từ dữ liệu học.
- Bài không có trong dữ liệu học: mô hình nào không chấm được thì đặt điểm −∞ (không bao giờ được gợi
  ý). ALS + D2 chấm được qua vector nghệ sĩ nếu nghệ sĩ có trong dữ liệu học.
- **Loại khỏi danh sách** mọi bài trong lịch sử của truy vấn. Tắt bộ lọc mặc định của `implicit` và tự
  loại để mọi mô hình nhất quán.

### 3.7 Metric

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

Báo cáo thêm: số truy vấn, số user bị loại, thời gian huấn luyện và chấm điểm.

### 3.8 Chọn tham số

- Metric chọn: **NDCG@10 trên validation**.
- Tìm theo lưới đã định trong `tasks/plan.md` mục 3.3; ablation thêm từng thành phần (Bước 6), sau đó
  tinh chỉnh tổng hợp quanh giá trị tốt nhất (Bước 7).
- β (trừ điểm phổ biến) báo cáo thành đường đánh đổi; giá trị dùng cho bảng chính là β tốt nhất theo
  NDCG@10 validation.
- **Mỗi kịch bản chọn tham số riêng** trên truy vấn validation của chính nó (cùng lưới; với B, lưới
  λ thêm giá trị 0,7 và N thêm giá trị 0 = chỉ dùng 3 lượt đầu phiên). Mô hình đã huấn luyện (vector
  user/bài) được dùng chung cho cả hai kịch bản khi cấu hình trùng nhau.
- Seed 42 cho mọi mô hình ngẫu nhiên; ghi lại cấu hình của mỗi lần chạy trong `md/results/`.
- Bổ sung 19/11: lưới thêm cho ưa thích nghệ sĩ, D3c (Markov) và lưới D3b mở rộng — chi tiết
  `tasks/plan.md` mục 3.3. Ablation chọn tham số lần lượt từng thành phần (giữ giá trị tốt nhất của
  thành phần trước); khi hai giá trị bằng điểm, giữ giá trị đứng trước trong lưới (giá trị 0 đứng
  đầu, nên thành phần không giúp sẽ bị tắt).

### 3.9 Quy tắc chống rò rỉ (kiểm tra bằng test tự động)

1. Đáp án không chứa bài user đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm < t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ (T1 hoặc T2).
4. `pop(i)`, ma trận đồng xuất hiện, giờ địa phương chỉ tính từ dữ liệu học.
5. Test không được chấm trước khi chốt tham số; chỉ chấm một lần **cho mỗi kịch bản**.
6. Tổng lượt train + validation + test + bị loại = 4.213.960.
7. Kịch bản B: đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không được thấy
   lượt 4–10 của phiên truy vấn.
8. Kết quả A và B không gộp chung một bảng, không so sánh trực tiếp điểm số giữa hai kịch bản.

### 3.10 Giới hạn đã biết

- Giờ địa phương là **ước lượng** (giờ ít nghe nhất ≈ 5h sáng); sai với user đổi múi giờ.
- Bài mà cả nghệ sĩ cũng chưa ai nghe trong dữ liệu học vẫn không gợi ý được (để giai đoạn 2).
- Mỗi user chỉ có một truy vấn → khoảng 580–700 truy vấn; khác biệt nhỏ giữa mô hình cần được nêu kèm
  khoảng tin cậy (bootstrap theo user).
- Phiên trong dữ liệu đã được tác giả cắt cố định 10 lượt; không suy luận về độ dài phiên thật.
- Kịch bản B dễ hơn A (đo nhanh 10/11: 43,8% bài mới ở lượt 4–10 cùng nghệ sĩ với 3 lượt đầu phiên),
  nên điểm B cao hơn A không có nghĩa là mô hình tốt hơn. Độ dài phần đầu phiên cố định là 3; chưa
  khảo sát độ dài khác. Mô hình chuỗi (GRU4Rec/SASRec) để giai đoạn 2.
- T1 và T2 đều rơi vào Chủ nhật → truy vấn validation lệch về cuối tuần (39,8%), test thì ít (18,3%);
  ảnh hưởng tới việc chọn tham số D5.

### 3.11 Kịch bản C — tái hiện protocol bài báo gốc (bổ sung 19/11)

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125 —
mục 3.1 (dữ liệu), 4 (bài toán), 5.1 (chia dữ liệu, metric), Bảng 5 (kết quả). Mục đích: đặt kết quả
của nhóm cạnh bảng của bài báo trên **cùng dữ liệu, cùng cách chia, cùng metric**. C có cách chia dữ
liệu riêng, độc lập với T1/T2 của A và B.

#### 3.11.1 Luật lấy từ bài báo

| Hạng mục | Luật |
| --- | --- |
| Dữ liệu | Cùng log 4.213.960 lượt, 814 user, phiên 10 lượt (giống A/B) |
| Bài toán | Biết các lượt trước trong phiên (và lịch sử trước phiên), **đoán bài kế tiếp** |
| Đáp án | **1 bài** = bài ở lượt cần đoán; **được phép là bài đã nghe** (không loại bài đã nghe khỏi danh sách) |
| Mốc test | **T_C = phân vị 90% thời điểm của các lượt nghe** (toàn bộ log). Phiên bắt đầu ≥ T_C là test |
| Validation | Chọn ngẫu nhiên ~10% user (81 user, seed 42); với mỗi user, cắt tại phân vị 90% thời điểm các lượt **trước T_C** của user đó; phiên của user này bắt đầu sau mốc cá nhân (và kết thúc trước T_C) là validation. Bài báo ghi 60 user có validation khác rỗng |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm test: học lại trên mọi lượt trước T_C |
| Metric | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K; NDCG@K = 1/log₂(hạng+1) nếu trúng |

#### 3.11.2 Điểm bài báo không ghi rõ — nhóm chạy cả hai phương án

| Điểm chưa rõ | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | **Lượt cuối** (biết lượt 1–9, đoán lượt 10) | **Mọi vị trí** 2–10 (mỗi phiên cho 9 lần đoán) |
| Danh sách xếp hạng | **Top-50K**: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học (bài báo chọn trên toàn log; nhóm chỉ dùng dữ liệu học để không rò rỉ) | **Toàn kho** 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng vẫn được tính (luôn trượt); báo cáo tỷ lệ này.
- Phiên vắt qua mốc bị loại (giống A/B). Lượt thuộc phiên vắt qua mốc không dùng để học.
- Không lọc thêm user/bài; dữ liệu MMMR đã được tác giả lọc (user ≥ 1.000 lượt, bài ≥ 7 lượt).

#### 3.11.3 Quy tắc riêng của C
1. Mô hình chỉ thấy các lượt trước lượt cần đoán (lịch sử + phần đầu phiên); không thấy lượt cần đoán
   và các lượt sau.
2. Ma trận học (ALS), đồng xuất hiện (ItemKNN-phiên), chuyển tiếp (Markov), độ phổ biến, Top-50K chỉ tính
   từ dữ liệu học của chế độ tương ứng.
3. Tham số chọn theo NDCG@10 trên validation C (phương án chính); test C chấm **một lần**.
4. Bảng C đặt cạnh Bảng 5 của bài báo, ghi rõ: cùng dữ liệu và luật chia; khác ở hai điểm chưa rõ (mục
   3.11.2) và việc Top-50K tính từ dữ liệu học. Không gộp C với A/B.

## 4. Tín hiệu trong dữ liệu (D1–D6)

Mỗi nguồn dữ liệu có một số đo trả lời “có tín hiệu không?”, chỉ dùng dữ liệu học (train, trước 08/06/2008) và truy vấn **validation** (A: 596, B: 595); không đọc đáp án test. Mức cải thiện tương ứng khi đưa vào mô hình: mục 7.3.

### 4.1 Tóm tắt

| Nguồn | Số đo chính (validation) | Tín hiệu | Kết quả trong mô hình |
| --- | --- | --- | --- |
| D1 dữ liệu mới | 17,8% đáp án A chưa có dữ liệu học; bài mới liên tục xuất hiện | Có | +20–28% NDCG test |
| D2 nghệ sĩ | 59,3% (A) / 75,2% (B) đáp án thuộc nghệ sĩ user đã nghe | **Mạnh** | ưa thích nghệ sĩ: ×2,5 (A), ×17 (B) |
| D3 phiên | 46,7% đáp án B cùng nghệ sĩ với 3 bài đầu phiên, so với 7,7% (A, phiên trước) | **Mạnh ở B** | ItemKNN +45% (B), +7% (A) |
| D3c thứ tự | 22,5% bài kế tiếp đúng là “bài hay đi sau nhất” trong train | **Mạnh** | Markov là thành phần chính ở C |
| D4 độ mới | 32,1% đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất / 59,3% toàn bộ lịch sử | Vừa | +24% (A) |
| D5 giờ nghe | cosine phân bố nghệ sĩ cùng khung giờ 0,590 so với khác khung 0,545 | Yếu | +2% (A) |
| D6 nội dung | phủ 13,0% số bài, nhưng chỉ 21,1% đáp án B chưa có dữ liệu học | Hẹp, có rủi ro rò rỉ | Giai đoạn 2 |

### 4.2 D1 — Dữ liệu mới (học lại trước khi chấm test)

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Bài mới liên tục xuất hiện; một phần đã có người nghe ngay trước thời điểm gợi ý nhưng sau mốc học — học lại với dữ liệu mới nhất (D1) bắt được phần này. Ở test, D1 còn cho thêm 66 user có dữ liệu học (580 → 646 truy vấn, Bước 2).

### 4.3 D2 — Nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ user đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

Đa số bài mới user nghe là của nghệ sĩ họ đã biết; nghệ sĩ còn cho phép chấm điểm phần lớn bài chưa ai nghe. Đây là lý do thành phần “ưa thích nghệ sĩ” đóng góp lớn nhất.

### 4.4 D3 — Phiên nghe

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

Ba bài đầu của chính phiên đó mang tín hiệu mạnh hơn nhiều so với các phiên trước → kịch bản B dễ hơn A và D3 giúp B nhiều hơn hẳn.

### 4.5 D3c — Thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | 29,6% |
| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài user đã từng nghe | 62,6% |

Một nửa số cặp liền nhau cùng nghệ sĩ; 29,6% cặp đã từng xuất hiện đúng thứ tự trong train, và chỉ cần đoán “bài hay đi sau nhất” đã đúng 22,5% (trong khi chọn ngẫu nhiên từ hàng trăm nghìn bài gần như bằng 0) — dấu hiệu người dùng nghe lại theo album/playlist. Đây là lý do Markov mạnh ở kịch bản C (đoán bài kế tiếp).

### 4.6 D4 — Độ mới

| Kịch bản A, đáp án validation | Tỷ lệ |
| --- | --- |
| nghệ sĩ đáp án đã nghe trong 30 ngày trước | 21,2% |
| nghệ sĩ đáp án đã nghe trong 90 ngày trước | 32,1% |
| nghệ sĩ đáp án đã nghe trong 365 ngày trước | 50,9% |
| nghệ sĩ đáp án đã nghe (bất kỳ lúc nào) | 59,3% |
| chỉ nghe nghệ sĩ đó từ hơn 365 ngày trước | 8,4% |

![Độ mới](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ user đã biết, 85,8% là nghệ sĩ đã nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; lịch sử cũ hơn một năm đóng góp ít → giảm trọng số lượt nghe cũ (τ = 90 ngày) có ích.

### 4.7 D5 — Giờ nghe (giờ địa phương ước lượng)

| Khung giờ | 0–5h | 6–11h | 12–17h | 18–23h |
| --- | --- | --- | --- | --- |
| Tỷ lệ lượt nghe (train) | 9,9% | 15,2% | 36,1% | 38,9% |

| Cosine phân bố nghệ sĩ (chia đôi ngẫu nhiên lượt nghe mỗi user) | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1338 |

| Tỷ lệ cuối tuần | |
| --- | --- |
| tất cả phiên (toàn log) | 27,3% |
| phiên validation | 27,1% |
| truy vấn validation A | 39,8% |
| truy vấn test A (Bước 2) | 18,7% |

Hai nửa được chia theo **phiên** (không theo lượt) để không so một phiên với chính nó. Chênh lệch cùng khung − khác khung là 0,045: gu nghe có thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống nhau → D5 giúp ít (+2% ở A), vì vector khung giờ gần trùng với vector dài hạn. Truy vấn validation lệch về cuối tuần và test lệch về ngày thường do T1, T2 đều là Chủ nhật.

### 4.8 D6 — Nội dung (audio, lời bài hát, metadata) — chỉ thống kê

| Nguồn | bài | lượt nghe | đáp án val A | đáp án val A chưa có dữ liệu học | đáp án val A, 1 người nghe | đáp án val A, 2–4 người nghe | đáp án val B | đáp án val B chưa có dữ liệu học | đáp án val B, 1 người nghe | đáp án val B, 2–4 người nghe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 20,7% | 5,7% | 18,9% | 53,3% | 21,3% | 4,6% | 18,2% |
| audio | 13,0% | 58,7% | 53,2% | 20,5% | 5,7% | 18,8% | 52,7% | 21,1% | 4,6% | 18,0% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 17,9% | 5,7% | 16,5% | 48,6% | 18,0% | 4,6% | 16,3% |

- Nội dung phủ khoảng 13% số bài nhưng phần lớn lượt nghe (bài phổ biến). Với bài ít người nghe — nơi CF yếu — độ phủ thấp, nên nghệ sĩ (D2) hữu ích hơn nội dung ở giai đoạn 1.
- **Cảnh báo rò rỉ:** Top-50K được chọn theo lượt nghe trên toàn bộ log (kể cả giai đoạn test); một bài *có* nội dung ngầm cho biết nó sẽ phổ biến. Dấu hiệu thấy ngay trong bảng: đáp án *chưa ai nghe* trong train lại có nội dung nhiều hơn đáp án *1 người nghe* — vì chúng trở nên phổ biến về sau. Giai đoạn 2 chỉ được dùng *giá trị* nội dung, không dùng việc bài có nội dung hay không.

### 4.9 Cách tính

- Đáp án = bài mới với user trong phiên truy vấn validation (A) hoặc ở lượt 4–10 (B), như protocol.
- “Chưa có dữ liệu học” = 0 người nghe trong train. ItemKNN: top-100 láng giềng mỗi bài, học trên train.
- D3c: cặp liền nhau trong cùng phiên validation; “bài hay đi sau nhất” = bài có số lần đi sau lớn nhất trong train.
- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; cosine tính trên user có ≥ 50 lượt mỗi nửa mỗi nhóm.
## 5. Mô hình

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

## 6. Quy trình chọn tham số

### 6.1 Tóm tắt quy trình

```
Vòng 1 (Bước 5)  grid search đầy đủ ALS gốc ──► factors 64, reg 0,01, α 10
Vòng 2 (Bước 6)  grid search tuần tự, thêm từng nguồn dữ liệu ──► bộ tham số ban đầu + bảng ablation
Vòng 3 (Bước 7)  grid search đầy đủ các trọng số chính quanh vòng 2 ──► bộ tham số cuối
Ghi bộ tham số vào step7_params.json ──► chấm test MỘT lần
```

| Quy tắc | |
| --- | --- |
| Dữ liệu dùng để chọn | **Chỉ validation** (A/B: học trên train, chấm phiên 08/06–30/11/2008; C: 78 user validation) |
| Tiêu chí | NDCG@10 (C: NDCG@10 trên Top-50K, đoán lượt cuối) |
| Mỗi kịch bản | Một bộ tham số riêng (mục 3.8) |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Test | Không tham gia chọn tham số; chấm sau khi đã chốt |

### 6.2 Vòng 1 — Bước 5: tham số ALS gốc (grid search đầy đủ)

Lưới: factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} = **18 cấu hình ALS**, thêm 4 cấu hình BPR và MostPop. Mỗi cấu hình học một lần trên train, chấm trên validation của cả A và B. Chọn theo NDCG@10 riêng cho từng kịch bản.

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

**Kết quả vòng 1:** A chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0065); B chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0039). Cùng một cấu hình cho cả hai → dùng chung ALS gốc. reg 0,01 và 0,1 cho kết quả gần như trùng nhau (độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều).

![Bước 5](results/figures/select_step5.png)

### 6.3 Vòng 2 — Bước 6: thêm từng nguồn dữ liệu (grid search tuần tự)

Mỗi dòng là một **giai đoạn**: thử mọi giá trị trong lưới của thành phần đó, giữ nguyên các tham số đã chọn ở giai đoạn trước, chọn giá trị có NDCG@10 validation cao nhất. Giá trị 0 (tắt) đứng đầu lưới; khi hòa điểm giữ giá trị đứng trước → thành phần không giúp tự tắt.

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

Biểu đồ NDCG@10 sau từng giai đoạn: mục 7.3.

### 6.4 Vòng 3 — Bước 7: tinh chỉnh đồng thời (grid search đầy đủ)

Ablation tuần tự phụ thuộc thứ tự thêm thành phần (ví dụ ở C, ItemKNN được chốt trọng số 30 trước khi có Markov). Vòng 3 thử **mọi tổ hợp** của các trọng số chính quanh kết quả vòng 2; các tham số khác giữ nguyên. Kết quả được ghi vào `md/results/step7_params.json` trước khi chấm test.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

**Lưu ý khi đọc “ở biên lưới”:** điểm tổng là tổng có trọng số của các thành phần, nên nhân *mọi* trọng số với cùng một hằng số cho đúng cùng thứ hạng — chỉ **tỷ lệ** giữa các trọng số có ý nghĩa. Vì vậy một trọng số nằm ở biên lưới không nhất thiết là lưới quá hẹp. Ví dụ ở A: các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) — cùng tỷ lệ 10:1 — đều cho NDCG@10 ≈ 0,0240 (bản đồ nhiệt bên dưới). Trọng số Markov = 0 ở A là biên “tắt” tự nhiên (lúc mở phiên chưa có bài vừa nghe).

#### Kịch bản A — 243 tổ hợp

Chạy lại lưới (chỉ validation) cho đúng bộ đã chốt: **có**.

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

![Bước 7 A](results/figures/select_step7_A.png)

#### Kịch bản B — 243 tổ hợp

Chạy lại lưới (chỉ validation) cho đúng bộ đã chốt: **có**.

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

![Bước 7 B](results/figures/select_step7_B.png)

#### Kịch bản C — 100 tổ hợp

Chạy lại lưới (chỉ validation) cho đúng bộ đã chốt: **có**.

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

![Bước 7 C](results/figures/select_step7_C.png)

### 6.5 Bộ tham số cuối cùng (đã chốt trước khi chấm test)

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

### 6.6 Phụ — Độ nhạy theo số chiều ALS (factors)

Chạy **sau khi đã chấm test**, chỉ trên validation, không thay đổi kết quả chính thức. Giữ nguyên mọi trọng số đã chốt, chỉ đổi factors của ALS.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

### 6.7 Hạn chế của cách chọn

- Grid search chỉ tìm tốt nhất **trong lưới đã định**; tham số được chọn ở biên lưới (đánh dấu ở vòng 3) có thể còn tốt hơn nếu mở rộng lưới.
- Vòng 2 tuần tự phụ thuộc thứ tự; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, các tham số khác (τ, N, λ, γ) giữ từ vòng 2.
- Validation chỉ ~600 truy vấn ở A/B; nhiều tổ hợp gần bằng nhau (cột “cách tốt nhất < 2%”), nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.
## 7. Kết quả

### 7.1 Kết quả test kịch bản A và B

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

Khoảng tin cậy 95% (bootstrap theo user) của mô hình nhóm không chồng lên khoảng của ALS gốc ở cả A và B.

### 7.2 Kịch bản C — so với bài báo gốc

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

### 7.3 Đóng góp của từng nguồn dữ liệu (ablation trên validation)

Thêm lần lượt từng thành phần; mỗi bước giữ giá trị tốt nhất theo NDCG@10 validation (giá trị 0 đứng đầu lưới, nên thành phần không giúp sẽ tự tắt). Bước 7 tinh chỉnh đồng thời các trọng số chính (chương 6). Vì sao từng nguồn giúp nhiều hay ít (thống kê trực tiếp trên dữ liệu): chương 4.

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

### 7.4 Long tail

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

### 7.5 Vì sao CF theo phiên vượt mô hình đa phương thức của bài báo

1. Người dùng LastFM hay nghe album/playlist theo thứ tự; Markov và ItemKNN-phiên đếm trực tiếp quy luật này từ hàng trăm nghìn phiên.
2. Audio/lời bài hát mô tả bài *giống nhau*, không mô tả *thứ tự*; chính bài báo ghi nhận nội dung chỉ đưa NDCG@10 fine-tune từ 0,155 lên 0,158.
3. Mô hình chuỗi + LLM phải học vector cho từng bài; với hàng trăm nghìn bài ít người nghe, vector học kém (zero-shot NDCG@10 0,021–0,033). Phương pháp đếm không cần học vector.
4. Bài báo không so với baseline đơn giản (Markov, ItemKNN-phiên); các nghiên cứu so sánh (Ludewig & Jannach 2018; Ferrari Dacrema et al. 2019) đã chỉ ra baseline đơn giản được tinh chỉnh tốt thường ngang hoặc hơn mạng nơ-ron trong gợi ý theo phiên.

**Điểm khác protocol cần ghi rõ khi so sánh:** số user test 665 (bài báo 638) và validation 78 (60); bài báo không ghi vị trí cần đoán và tập ứng viên (nhóm chạy cả hai phương án); Top-50K của nhóm tính từ dữ liệu học (bài báo: toàn log); Recall Top-50K của nhóm thấp hơn bài báo vì ~50% đáp án test nằm ngoài Top-50K.

## 8. Kiểm soát chất lượng, giới hạn và hướng tiếp

### 8.1 Kiểm soát chất lượng

- 35 test tự động: không rò rỉ tương lai (lịch sử < thời điểm gợi ý, dữ liệu học trước mốc), đáp án B không chứa 3 bài đầu, ngữ cảnh không đọc lượt cần đoán, mọi trọng số phụ = 0 ⇒ đúng ALS gốc, cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ.
- Tham số chốt trước khi chấm test: A 2026-11-19 10:16:21, B 2026-11-19 10:57:52, C 2026-11-19 11:22:27; test chấm 2026-11-19 11:27:01, 2026-11-19 11:31:21, 2026-11-19 11:57:49. Script chấm test từ chối chạy lại khi đã có kết quả.
- Cùng tập truy vấn và catalog cho mọi mô hình trong mỗi kịch bản; seed 42.
- Đính chính trong quá trình làm (ghi trong HISTORY): bản thử đầu của C đã bỏ nhầm đáp án ngoài Top-50K (số bị đẩy cao); một lỗi mặc định ngữ cảnh N ở đường tính nhanh của C được phát hiện và sửa trước khi chấm test.

### 8.2 Giới hạn

- Mỗi user một truy vấn ở A/B (~650 truy vấn) → khoảng tin cậy rộng; A vẫn khó (HitRate 4,2%).
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa val và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe vẫn gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt (mục 7.5).
- Ablation tuần tự phụ thuộc thứ tự thêm thành phần; đã bù bằng tinh chỉnh đồng thời ở Bước 7.

### 8.3 Đề xuất giai đoạn 2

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
.venv\Scripts\python -m scripts.build_report
```
