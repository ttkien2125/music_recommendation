Giao thức đánh giá (protocol) được cố định trước khi chạy bất kỳ mô hình nào. Kịch bản B (giữa phiên) và
kịch bản C (tái hiện protocol của bài báo gốc, luật ở mục 5.11) được bổ sung sau. Mọi mô hình (MostPop, BPR,
ItemKNN-phiên, Markov-phiên, ALS gốc, ALS + D1–D5) dùng cùng một protocol trong từng kịch bản.

## 5.1 Bài toán

Ba kịch bản được đánh giá và báo cáo tách riêng. Hai kịch bản bổ sung (B và C) không thay đổi luật của
kịch bản A.
- **A — đầu phiên**, **B — giữa phiên**: chỉ gợi ý bài mới với người dùng (mục 5.1–5.10).
- **C — tái hiện protocol bài báo gốc** (arXiv:2606.00125, mục 5.11): đoán bài kế tiếp, cho phép bài
  nghe lại; dùng để so sánh ngang hàng với bảng kết quả của bài báo.

### Kịch bản A — đầu phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng mở một phiên nghe mới; hệ thống đưa ra 10 bài trước khi người dùng nghe bài nào trong phiên |
| **Đầu vào** | `user_id`; mọi lượt nghe của người dùng **trước** thời điểm bắt đầu phiên (nghệ sĩ, tên bài, thời điểm, phiên); thời điểm bắt đầu phiên |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe trước thời điểm đó |
| **Đáp án (nhãn)** | Các bài khác nhau trong phiên đó mà người dùng **chưa từng nghe** trước khi phiên bắt đầu |

### Kịch bản B — giữa phiên

| | |
| --- | --- |
| **Kịch bản** | Người dùng đã nghe **3 lượt đầu** của phiên; hệ thống đưa ra 10 bài cho phần còn lại của phiên |
| **Đầu vào** | Như A, cộng thêm 3 lượt đầu của phiên hiện tại; thời điểm gợi ý là lúc bắt đầu lượt thứ 4 |
| **Đầu ra** | Danh sách 10 bài xếp hạng, không chứa bài người dùng đã nghe, kể cả 3 lượt đầu phiên |
| **Đáp án (nhãn)** | Các bài khác nhau ở **lượt 4–10** của phiên mà người dùng chưa từng nghe trước lượt thứ 4 (bài nghe lần đầu ở lượt 1–3 rồi nghe lại **không** phải đáp án) |

## 5.2 Dữ liệu và định danh

- Nguồn: bộ MMMR-Data-LLM (LastFM-1K, chương 2): 4.213.960 lượt, 814 người dùng, 421.396 phiên (mỗi phiên
  đúng 10 lượt, các phiên cách nhau > 20 phút).
- **Bài** = `lower(strip(artist_name)) || lower(strip(track_name))`, tổng cộng 382.727 bài.
- **Nghệ sĩ** = `lower(strip(artist_name))`, tổng cộng 43.405 nghệ sĩ.
- Giữ mọi dòng (0 dòng thiếu người dùng/nghệ sĩ/tên bài, 0 bản ghi trùng).
- Không dùng `track_id` (không nhất quán), `track_index` (trống 24,97%), `song_duration_seconds`,
  `user_listening_duration_seconds`, `completion_ratio` (thiếu 32,36%, không đo thời gian nghe thật).
- Metadata / embedding: không dùng trong mô hình v1.

## 5.3 Chia dữ liệu theo thời gian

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

## 5.4 Hai chế độ học

| Chế độ | Dữ liệu học mô hình | Dùng để |
| --- | --- | --- |
| **Tinh chỉnh** | Train | Chấm validation, chọn mọi tham số |
| **Cuối cùng (D1)** | Train + validation | Chấm trên tập kiểm tra **một lần**, với tham số đã chọn |

"Dữ liệu học" quyết định: ma trận người dùng × bài, người dùng × nghệ sĩ, độ phổ biến `pop(i)`, ma trận đồng
xuất hiện trong phiên và giờ địa phương ước lượng của người dùng. Không thành phần nào được dùng lượt nghe
sau mốc tương ứng (T1 khi tinh chỉnh, T2 khi chấm trên tập kiểm tra).

Để đo riêng đóng góp của D1, tập kiểm tra được chấm thêm với mô hình chỉ học trên train (cùng tham số).

## 5.5 Truy vấn

### 5.5.1 Kịch bản A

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

### 5.5.2 Kịch bản B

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

## 5.6 Catalog ứng viên

- **Catalog = toàn bộ 382.727 bài** trong kho, chung cho mọi mô hình và cả hai chế độ.
- Lý do: dịch vụ nhạc thật biết toàn bộ kho của mình, kể cả bài chưa ai nghe. Biết bài *tồn tại* không
  làm lộ *ai nghe* bài đó; điểm của mọi bài chỉ được tính từ dữ liệu học.
- Bài không có trong dữ liệu học: mô hình nào không chấm được thì đặt điểm −∞ (không bao giờ được gợi
  ý). ALS + D2 chấm được qua vector nghệ sĩ nếu nghệ sĩ có trong dữ liệu học.
- **Loại khỏi danh sách** mọi bài trong lịch sử của truy vấn. Tắt bộ lọc mặc định của `implicit` và tự
  loại để mọi mô hình nhất quán.

## 5.7 Metric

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

## 5.8 Chọn tham số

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

## 5.9 Quy tắc chống rò rỉ (kiểm tra bằng kiểm thử tự động)

1. Đáp án không chứa bài người dùng đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm < t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ (T1 hoặc T2).
4. `pop(i)`, ma trận đồng xuất hiện, giờ địa phương chỉ tính từ dữ liệu học.
5. Tập kiểm tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.
6. Tổng lượt train + validation + test + bị loại = 4.213.960.
7. Kịch bản B: đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không được thấy
   lượt 4–10 của phiên truy vấn.
8. Kết quả A và B không gộp chung một bảng, không so sánh trực tiếp điểm số giữa hai kịch bản.

## 5.10 Giới hạn đã biết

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

## 5.11 Kịch bản C — tái hiện protocol bài báo gốc

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125 —
mục 3.1 (dữ liệu), 4 (bài toán), 5.1 (chia dữ liệu, metric), Bảng 5 (kết quả). Mục đích: đặt kết quả
của nhóm cạnh bảng của bài báo trên **cùng dữ liệu, cùng cách chia, cùng metric**. C có cách chia dữ
liệu riêng, độc lập với T1/T2 của A và B.

### 5.11.1 Luật lấy từ bài báo

| Hạng mục | Luật |
| --- | --- |
| Dữ liệu | Cùng nhật ký 4.213.960 lượt, 814 người dùng, phiên 10 lượt (giống A/B) |
| Bài toán | Biết các lượt trước trong phiên (và lịch sử trước phiên), **đoán bài kế tiếp** |
| Đáp án | **1 bài** = bài ở lượt cần đoán; **được phép là bài đã nghe** (không loại bài đã nghe khỏi danh sách) |
| Mốc test | **T_C = phân vị 90% thời điểm của các lượt nghe** (toàn bộ nhật ký). Phiên bắt đầu ≥ T_C là test |
| Validation | Chọn ngẫu nhiên ~10% người dùng (81 người dùng, seed 42); với mỗi người dùng, cắt tại phân vị 90% thời điểm các lượt **trước T_C** của người dùng đó; phiên của người dùng này bắt đầu sau mốc cá nhân (và kết thúc trước T_C) là validation. Bài báo ghi 60 người dùng có validation khác rỗng |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm trên tập kiểm tra: học lại trên mọi lượt trước T_C |
| Metric | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K; NDCG@K = 1/log₂(hạng+1) nếu trúng |

### 5.11.2 Các điểm bài báo không ghi rõ và hai phương án tương ứng

| Điểm chưa rõ | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | **Lượt cuối** (biết lượt 1–9, đoán lượt 10) | **Mọi vị trí** 2–10 (mỗi phiên cho 9 lần đoán) |
| Danh sách xếp hạng | **Top-50K**: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học (bài báo chọn trên toàn bộ nhật ký; nhóm chỉ dùng dữ liệu học để không rò rỉ) | **Toàn kho** 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng vẫn được tính (luôn trượt); báo cáo tỷ lệ này.
- Phiên vắt qua mốc bị loại (giống A/B). Lượt thuộc phiên vắt qua mốc không dùng để học.
- Không lọc thêm người dùng/bài; dữ liệu MMMR đã được tác giả lọc (người dùng ≥ 1.000 lượt, bài ≥ 7 lượt).

### 5.11.3 Quy tắc riêng của C
1. Mô hình chỉ thấy các lượt trước lượt cần đoán (lịch sử + phần đầu phiên); không thấy lượt cần đoán
   và các lượt sau.
2. Ma trận học (ALS), đồng xuất hiện (ItemKNN-phiên), chuyển tiếp (Markov), độ phổ biến, Top-50K chỉ tính
   từ dữ liệu học của chế độ tương ứng.
3. Tham số được chọn theo NDCG@10 trên validation C (phương án chính); tập kiểm tra của C chỉ được chấm
   một lần.
4. Bảng C đặt cạnh Bảng 5 của bài báo, ghi rõ: cùng dữ liệu và luật chia; khác ở hai điểm chưa rõ (mục
   5.11.2) và việc Top-50K tính từ dữ liệu học. Không gộp C với A/B.
