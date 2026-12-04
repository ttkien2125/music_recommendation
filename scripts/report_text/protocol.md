Protocol chốt ngày 10/11/2026 (trước khi chạy mô hình); **bổ sung kịch bản B (giữa phiên) ngày 17/11/2026;
kịch bản C (tái hiện protocol bài báo gốc) ngày 19/11/2026** — luật của C ở mục 3.11.
Kế hoạch đầy đủ: [tasks/plan.md](../tasks/plan.md).
Mọi mô hình (MostPop, BPR, ItemKNN-phiên, Markov-phiên, ALS gốc, ALS + D1–D5) dùng **cùng** protocol
này trong từng kịch bản.
Các con số ghi "(xác nhận ở Bước 2)" được tính lại bằng code trước khi chạy mô hình.

## 3.1 Bài toán

Ba kịch bản, đánh giá và báo cáo **tách riêng**. Phần bổ sung ngày 17/11 và 19/11 không thay đổi luật
của kịch bản A.
- **A — đầu phiên**, **B — giữa phiên**: chỉ gợi ý bài mới với user (mục 3.1–3.10).
- **C — tái hiện protocol bài báo gốc** (arXiv:2606.00125, mục 3.11): đoán bài kế tiếp, cho phép bài
  nghe lại; dùng để so sánh ngang hàng với bảng kết quả của bài báo.

### Kịch bản A — đầu phiên

| | |
| --- | --- |
| **Kịch bản** | User mở một phiên nghe mới; hệ thống đưa ra 10 bài trước khi user nghe bài nào trong phiên |
| **Input** | `user_id`; mọi lượt nghe của user **trước** thời điểm bắt đầu phiên (nghệ sĩ, tên bài, thời điểm, phiên); thời điểm bắt đầu phiên |
| **Output** | Danh sách 10 bài xếp hạng, **không chứa bài user đã nghe** trước thời điểm đó |
| **Đáp án (nhãn)** | Các bài khác nhau trong phiên đó mà user **chưa từng nghe** trước khi phiên bắt đầu |

### Kịch bản B — giữa phiên (bổ sung 17/11)

| | |
| --- | --- |
| **Kịch bản** | User đã nghe **3 lượt đầu** của phiên; hệ thống đưa ra 10 bài cho phần còn lại của phiên |
| **Input** | Như A, cộng thêm 3 lượt đầu của phiên hiện tại; thời điểm gợi ý là lúc bắt đầu lượt thứ 4 |
| **Output** | Danh sách 10 bài xếp hạng, không chứa bài user đã nghe, **kể cả 3 lượt đầu phiên** |
| **Đáp án (nhãn)** | Các bài khác nhau ở **lượt 4–10** của phiên mà user chưa từng nghe trước lượt thứ 4 (bài nghe lần đầu ở lượt 1–3 rồi nghe lại **không** phải đáp án) |

## 3.2 Dữ liệu và định danh

- Nguồn: `Completion Ratio/user_sessions_with_completion.csv` (MMMR-Data-LLM, LastFM-1K): 4.213.960 lượt,
  814 user, 421.396 phiên (mỗi phiên đúng 10 lượt, các phiên cách nhau > 20 phút).
- **Bài** = `lower(strip(artist_name)) || lower(strip(track_name))` → 382.727 bài.
- **Nghệ sĩ** = `lower(strip(artist_name))` → 43.405 nghệ sĩ.
- Giữ mọi dòng (0 dòng thiếu user/nghệ sĩ/tên bài, 0 bản ghi trùng).
- **Không dùng** `track_id` (không nhất quán), `track_index` (trống 24,97%), `song_duration_seconds`,
  `user_listening_duration_seconds`, `completion_ratio` (thiếu 32,36%, không đo thời gian nghe thật).
- Metadata / embedding: không dùng ở giai đoạn 1.

## 3.3 Chia dữ liệu theo thời gian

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

## 3.4 Hai chế độ học

| Chế độ | Dữ liệu học mô hình | Dùng để |
| --- | --- | --- |
| **Tinh chỉnh** | Train | Chấm validation, chọn mọi tham số |
| **Cuối cùng (D1)** | Train + validation | Chấm test **một lần**, với tham số đã chọn |

"Dữ liệu học" quyết định: ma trận user×bài, user×nghệ sĩ, độ phổ biến `pop(i)`, ma trận đồng xuất hiện
phiên, giờ địa phương ước lượng của user. Không thành phần nào được dùng lượt nghe sau mốc tương ứng (T1
khi tinh chỉnh, T2 khi chấm test).

Để đo riêng đóng góp của D1, test cũng được chấm thêm với mô hình chỉ học trên train (cùng tham số).

## 3.5 Truy vấn

### 3.5.1 Kịch bản A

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

### 3.5.2 Kịch bản B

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

## 3.6 Catalog ứng viên

- **Catalog = toàn bộ 382.727 bài** trong kho, chung cho mọi mô hình và cả hai chế độ.
- Lý do: dịch vụ nhạc thật biết toàn bộ kho của mình, kể cả bài chưa ai nghe. Biết bài *tồn tại* không
  làm lộ *ai nghe* bài đó; điểm của mọi bài chỉ được tính từ dữ liệu học.
- Bài không có trong dữ liệu học: mô hình nào không chấm được thì đặt điểm −∞ (không bao giờ được gợi
  ý). ALS + D2 chấm được qua vector nghệ sĩ nếu nghệ sĩ có trong dữ liệu học.
- **Loại khỏi danh sách** mọi bài trong lịch sử của truy vấn. Tắt bộ lọc mặc định của `implicit` và tự
  loại để mọi mô hình nhất quán.

## 3.7 Metric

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

## 3.8 Chọn tham số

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

## 3.9 Quy tắc chống rò rỉ (kiểm tra bằng test tự động)

1. Đáp án không chứa bài user đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm < t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ (T1 hoặc T2).
4. `pop(i)`, ma trận đồng xuất hiện, giờ địa phương chỉ tính từ dữ liệu học.
5. Test không được chấm trước khi chốt tham số; chỉ chấm một lần **cho mỗi kịch bản**.
6. Tổng lượt train + validation + test + bị loại = 4.213.960.
7. Kịch bản B: đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không được thấy
   lượt 4–10 của phiên truy vấn.
8. Kết quả A và B không gộp chung một bảng, không so sánh trực tiếp điểm số giữa hai kịch bản.

## 3.10 Giới hạn đã biết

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

## 3.11 Kịch bản C — tái hiện protocol bài báo gốc (bổ sung 19/11)

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125 —
mục 3.1 (dữ liệu), 4 (bài toán), 5.1 (chia dữ liệu, metric), Bảng 5 (kết quả). Mục đích: đặt kết quả
của nhóm cạnh bảng của bài báo trên **cùng dữ liệu, cùng cách chia, cùng metric**. C có cách chia dữ
liệu riêng, độc lập với T1/T2 của A và B.

### 3.11.1 Luật lấy từ bài báo

| Hạng mục | Luật |
| --- | --- |
| Dữ liệu | Cùng log 4.213.960 lượt, 814 user, phiên 10 lượt (giống A/B) |
| Bài toán | Biết các lượt trước trong phiên (và lịch sử trước phiên), **đoán bài kế tiếp** |
| Đáp án | **1 bài** = bài ở lượt cần đoán; **được phép là bài đã nghe** (không loại bài đã nghe khỏi danh sách) |
| Mốc test | **T_C = phân vị 90% thời điểm của các lượt nghe** (toàn bộ log). Phiên bắt đầu ≥ T_C là test |
| Validation | Chọn ngẫu nhiên ~10% user (81 user, seed 42); với mỗi user, cắt tại phân vị 90% thời điểm các lượt **trước T_C** của user đó; phiên của user này bắt đầu sau mốc cá nhân (và kết thúc trước T_C) là validation. Bài báo ghi 60 user có validation khác rỗng |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm test: học lại trên mọi lượt trước T_C |
| Metric | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K; NDCG@K = 1/log₂(hạng+1) nếu trúng |

### 3.11.2 Điểm bài báo không ghi rõ — nhóm chạy cả hai phương án

| Điểm chưa rõ | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | **Lượt cuối** (biết lượt 1–9, đoán lượt 10) | **Mọi vị trí** 2–10 (mỗi phiên cho 9 lần đoán) |
| Danh sách xếp hạng | **Top-50K**: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học (bài báo chọn trên toàn log; nhóm chỉ dùng dữ liệu học để không rò rỉ) | **Toàn kho** 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng vẫn được tính (luôn trượt); báo cáo tỷ lệ này.
- Phiên vắt qua mốc bị loại (giống A/B). Lượt thuộc phiên vắt qua mốc không dùng để học.
- Không lọc thêm user/bài; dữ liệu MMMR đã được tác giả lọc (user ≥ 1.000 lượt, bài ≥ 7 lượt).

### 3.11.3 Quy tắc riêng của C
1. Mô hình chỉ thấy các lượt trước lượt cần đoán (lịch sử + phần đầu phiên); không thấy lượt cần đoán
   và các lượt sau.
2. Ma trận học (ALS), đồng xuất hiện (ItemKNN-phiên), chuyển tiếp (Markov), độ phổ biến, Top-50K chỉ tính
   từ dữ liệu học của chế độ tương ứng.
3. Tham số chọn theo NDCG@10 trên validation C (phương án chính); test C chấm **một lần**.
4. Bảng C đặt cạnh Bảng 5 của bài báo, ghi rõ: cùng dữ liệu và luật chia; khác ở hai điểm chưa rõ (mục
   3.11.2) và việc Top-50K tính từ dữ liệu học. Không gộp C với A/B.
