# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026

**Mục lục:** 1. Giới thiệu · 2. Dữ liệu · 3. Phương pháp · 4. Thực nghiệm · 5. Hệ thống thử nghiệm · 6. Dữ liệu, gói phần mềm và phương pháp sử dụng lại · 7. Khó khăn và cách giải quyết · 8. Kết luận và hướng phát triển · Phụ lục A. Quy trình chọn tham số · Phụ lục B. Tham số đã chốt và cách chạy lại · Phụ lục C. Chi tiết phân tích tín hiệu · Phụ lục D. Chi tiết thiết kế đánh giá · Phụ lục E. Chi tiết thử nghiệm với người dùng

## Phân công công việc

Nhóm gồm 3 thành viên, khối lượng công việc chia theo tỉ lệ 4 : 3 : 3.

| STT | Thành viên (MSSV) | Nhiệm vụ | Tỉ lệ |
| --- | --- | --- | --- |
| 1 | Đỗ Đức Thành (20235222) | Phân tích bài toán; thiết kế kịch bản đánh giá A, B, C và quy tắc chống rò rỉ dữ liệu; cài đặt Implicit ALS với time-decay, ưa thích nghệ sĩ, gợi ý theo phiên và lai ghép có trọng số; chọn tham số, so sánh với baseline và ablation; API gợi ý; thiết kế và phân tích thử nghiệm với người dùng | 40% |
| 2 | Lưu Trọng Nghĩa (20235178) | Tiền xử lý và thống kê dữ liệu; phân tích tín hiệu cho lọc cộng tác; kho bài mới, nghệ sĩ tương tự và thể loại từ Deezer; đánh giá long tail và người dùng mới | 30% |
| 3 | Trần Trung Kiên (20235130) | Thu thập dữ liệu ban đầu; giao diện web của ứng dụng thử nghiệm và chế độ thử nghiệm; triển khai ứng dụng, hỗ trợ người thử | 30% |
| | Cả nhóm | Viết báo cáo, slide thuyết trình | |

## 1. Giới thiệu

### 1.1 Bối cảnh

Mỗi người dùng dịch vụ nghe nhạc trực tuyến chỉ nghe một phần rất nhỏ của kho bài, và phần lớn là nghe lại bài
quen: trong bộ dữ liệu của nhóm, 59,56% lượt nghe là nghe lại. Giá trị chính của hệ gợi ý vì vậy là giúp người dùng tìm **bài chưa từng nghe** mà vẫn hợp sở thích. Bài
toán này khó vì ba lý do: dữ liệu chỉ có phản hồi ngầm là lượt nghe; lượt nghe tập trung vào số ít bài phổ biến
trong khi phần lớn kho nằm ở đuôi dài, nơi lọc cộng tác thiếu dữ liệu; sở thích thay đổi theo thời gian và theo
từng phiên nghe.

Nhóm sử dụng bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM, gồm lịch sử nghe của 814 người dùng trong giai đoạn
2005–2009. Kết quả của một nghiên cứu gần đây dùng mô hình ngôn ngữ lớn đa phương thức để dự đoán bài nghe tiếp
theo trên cùng bộ dữ liệu (arXiv:2606.00125) được dùng làm một mốc so sánh.

### 1.2 Bài toán

Cho một người dùng tại đầu hoặc giữa một phiên nghe, hệ thống trả về 10 bài người dùng chưa từng nghe, xếp theo
khả năng được nghe trong phiên đó, và cập nhật danh sách sau mỗi bài người dùng nghe. Người dùng mới chưa có lịch
sử được gợi ý từ vài nghệ sĩ hoặc bài họ tự chọn.

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng gồm bài, nghệ sĩ, thời điểm; các bài đã nghe trong phiên hiện tại; hoặc các nghệ sĩ, bài do người dùng mới chọn |
| Đầu ra | 10 bài người dùng chưa nghe, đã xếp hạng, mỗi bài kèm lý do gợi ý |

**Ràng buộc.**

- Chỉ dùng phản hồi ngầm; dữ liệu được chia theo thời gian, chỉ dùng quá khứ để dự đoán tương lai.
- Ứng viên là toàn bộ kho 382.727 bài trừ các bài người dùng đã nghe.
- Mỗi yêu cầu gợi ý được trả lời dưới 0,1 giây.

### 1.3 Phạm vi và đóng góp

- Phân tích dữ liệu, bias của dữ liệu và các nguồn tín hiệu cho lọc cộng tác: dữ liệu mới, nghệ sĩ, phiên, thứ
  tự nghe, độ mới, giờ nghe, nội dung, thể loại (chương 2).
- Một mô hình lai có trọng số gồm Implicit ALS với time-decay và ngữ cảnh khung giờ, ưa thích nghệ sĩ, ItemKNN
  theo phiên, xích Markov bậc 1, nghệ sĩ tương tự và thể loại từ Deezer, huấn luyện lại với dữ liệu mới
  (chương 3).
- Đánh giá offline theo ba kịch bản, so với các baseline và với nghiên cứu nêu trên; thử nghiệm với người dùng
  thực (chương 4).
- Một ứng dụng web gợi ý theo thời gian thực với ba chế độ chính xác, cân bằng và khám phá (chương 5).

## 2. Dữ liệu

Mọi thống kê trong chương tính trên toàn bộ bộ dữ liệu MMMR-Data-LLM.

### 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định **10 lượt mỗi phiên**, hai phiên cách nhau > 20 phút |
| Lượt nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu giá trị; dòng trùng | 0; 0 |

Bài được định danh bằng cặp nghệ sĩ, tên bài chuẩn hóa vì `track_id` có 1.014 khóa nhiều id; `track_index` và
`completion_ratio` thiếu 24,97% và 32,36% nên không dùng.

![Lượt nghe theo tháng và hai mốc chia dữ liệu (mục 4.1)](statistics/fig/monthly.png)

### 2.2 Phân bố và long tail

![Số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- **39,7% số bài chỉ có 1 người nghe**; Gini theo lượt nghe mỗi bài là 0,64; top 10% bài chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần.

![Long tail](statistics/cf/long_tail.png)

### 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án bài mới trong tập kiểm tra theo số người nghe trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; trung vị 3 bài mới ở phiên còn lại.
- 4,45% đáp án thuộc top-1.000 bài của train, nên MostPop yếu.
- **64,4% đáp án thuộc nghệ sĩ người dùng đã nghe** (mục 2.5).
- Gu đổi theo thời gian: trung vị Jaccard nghệ sĩ của người dùng giữa train và tập kiểm tra là 0,157.
- Chỉ giữ bài có ≥ 5 người nghe thì còn 48% đáp án gợi ý được, nên ứng viên là toàn kho.

### 2.4 Hạn chế và bias của dữ liệu

- **Popularity bias:** 10% số bài chiếm 54,4% lượt nghe, Gini 0,64; 39,7% số bài chỉ có 1 người nghe.
- **Exposure bias:** không có phản hồi âm hay nhật ký hiển thị; bài chưa nghe có thể là chưa thấy hoặc không thích.
- **Position bias, nghe theo album:** 51,7% cặp lượt liền nhau cùng nghệ sĩ; bài kế tiếp phổ biến nhất chiếm trung bình 35,7% lượt chuyển tiếp.
- **Phiên cắt cố định:** mọi phiên đúng 10 lượt, không phải độ dài thật.
- **Nghe lại:** 59,6% lượt nghe là bài đã nghe.
- **Feedback loop:** một phần lượt nghe đến từ radio và gợi ý của Last.fm thời đó.
- **Hoạt động lệch:** 10% người dùng chiếm 32,2% lượt nghe, 50% ít nghe nhất chỉ 17,1%.
- **Dữ liệu cũ và nhỏ:** 814 người dùng; nhật ký 2005–2009, 82% lượt nghe trong 2006–2008.

### 2.5 Phân tích tín hiệu cho lọc cộng tác

Mỗi nguồn được kiểm tra bằng một số đo trên train và truy vấn validation, không dùng tập kiểm tra; chi tiết ở Phụ lục C.

| Nguồn | Số đo chính trên validation | Tín hiệu | Thành phần |
| --- | --- | --- | --- |
| D1 dữ liệu mới | 17,8% đáp án A chưa có trong dữ liệu học | Có | Huấn luyện lại (3.5) |
| D2 nghệ sĩ | 59,3% (A) / 75,2% (B) đáp án thuộc nghệ sĩ người dùng đã nghe | **Mạnh** | Ưa thích nghệ sĩ (3.3) |
| D3 phiên | 46,7% đáp án B cùng nghệ sĩ với 3 bài đầu phiên; 7,7% đáp án A cùng nghệ sĩ với phiên trước | **Mạnh ở B** | ItemKNN theo phiên (3.4) |
| D3c thứ tự | 22,5% bài kế tiếp là bài hay đi sau nhất trong train | **Mạnh** | Xích Markov bậc 1 (3.4) |
| D4 độ mới | 32,1% đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất, 59,3% trong toàn bộ lịch sử | Vừa | Time-decay (3.2) |
| D5 giờ nghe | Cosine phân bố nghệ sĩ cùng khung giờ 0,590, khác khung 0,545 | Yếu | Lọc trước theo khung giờ (3.2) |
| D6 nội dung | Phủ 13,0% số bài, 21,1% đáp án B chưa có dữ liệu học | Hẹp, rủi ro rò rỉ | Không dùng |
| D7 thể loại, nghệ sĩ tương tự | 95,9% trong 16.145 nghệ sĩ khớp Deezer; phủ cả bài ít người nghe | Có ích khi thiếu lịch sử | Nghệ sĩ tương tự, thể loại (3.7) |

Tín hiệu mạnh nhất là nghệ sĩ quen và ngữ cảnh phiên hiện tại, nên B dễ hơn A; nghe theo album hoặc playlist làm xích Markov mạnh ở C.

## 3. Phương pháp

### 3.1 Tổng quan

**Mô hình lai có trọng số** của nhóm gồm các thành phần sau.

| Phương pháp | Vấn đề giải quyết | Nguồn dữ liệu | Bài giảng |
| --- | --- | --- | --- |
| Implicit ALS với time-decay và lọc trước theo khung giờ | Phản hồi ngầm; gu đổi theo thời gian và giờ trong ngày | Lịch sử nghe, D4, D5 | L2–L4 |
| Ưa thích nghệ sĩ | Đáp án phần lớn thuộc nghệ sĩ quen | D2 | L4 |
| Vector phiên, ItemKNN theo phiên, xích Markov bậc 1 | Gợi ý đổi ngay sau mỗi bài | D3 | L6 |
| Huấn luyện lại với dữ liệu mới | Bài, người dùng xuất hiện sau mốc học | D1 | L2–L3 |
| Nghệ sĩ tương tự, thể loại (mục 3.7) | Người dùng mới | D7 | L4, L7 |
| Lai ghép có trọng số | Kết hợp các thành phần trên | Tất cả | L7 |

Mỗi thành phần chỉ được giữ khi có tín hiệu trong dữ liệu (mục 2.5) và làm tăng NDCG@10 trên validation
(Phụ lục A).

### 3.2 Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS (Hu, Koren & Volinsky, 2008) học vector người dùng *u* và vector bài *v_i* với độ tin cậy
`c_ui = 1 + α·log(1 + r_ui)`; *r_ui* là số lượt nghe, mỗi lượt nhân trọng số time-decay `exp(−tuổi/τ)` (D4).
**Fold-in** tính vector người dùng từ một danh sách lượt nghe, giữ nguyên vector bài. **Lọc trước theo ngữ cảnh
(D5):** *u_khung* là fold-in của các lượt nghe cũ cùng khung 6 giờ và cùng loại ngày với thời điểm gợi ý. ALS góp
điểm `z(u_t·v_i)`, chuẩn hóa z theo từng truy vấn, và không chấm được bài chưa có trong dữ liệu học.

### 3.3 Ưa thích nghệ sĩ

**Ưa thích nghệ sĩ (D2)** gộp phân bố nghệ sĩ *P* của ba cửa sổ thời gian và chấm được cả bài chưa có dữ liệu học
của nghệ sĩ quen:

```
aff(a) = P_lịch sử(a) + w_gần·P_N phiên trước(a) + w_phiên·P_phiên hiện tại(a)
```

### 3.4 Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài của phiên hiện tại và N phiên trước đó (D3).

- **Vector phiên (D3a):** `u_t = (1−γ)·[(1−λ)·u + λ·u_phiên] + γ·u_khung`, *u_phiên* là fold-in của ngữ cảnh phiên.
- **ItemKNN theo phiên (D3b)** (Hidasi et al., 2016; Ludewig & Jannach, 2018): `knn(i) = Σ_j sim(j, i)` trên
  các bài *j* của ngữ cảnh phiên; *sim* là cosine đồng xuất hiện trong phiên học, 100 láng giềng mỗi bài.
- **Xích Markov bậc 1 (D3c)** (Rendle et al., 2010): *T[j, i]* là số lần bài *i* được nghe ngay sau bài *j*
  trong phiên học.

### 3.5 Huấn luyện lại với dữ liệu mới

**D1:** ALS, ItemKNN và Markov được học lại trên train + validation với tham số đã chọn trước khi chấm tập kiểm
tra (mục 4.3).

### 3.6 Lai ghép có trọng số

```
điểm(u, i) = w_ALS·z(u_t·v_i) + w_ns·log(aff(nghệ sĩ(i)) + ε) + w_knn·knn(i)
           + w_mk·log(1 + T[bài vừa nghe, i]) + w_lặp·log(1 + n_ui) + w_pop·log(1 + pop(i))
```

*n_ui* là số lần người dùng đã nghe bài *i*, chỉ dùng ở kịch bản C; *pop(i)* là số lượt nghe trong dữ liệu học.
Ba kiểu lai theo bài giảng L7 (Burke, 2002):

1. **Lai song song có trọng số:** trọng số chung, chọn bằng tìm kiếm lưới trên validation
   (Phụ lục A).
2. **Lai chuyển dịch:** bộ trọng số A khi phiên chưa có bài nào, bộ B từ bài đầu tiên (mục 4.4).
3. **Lai kết hợp ở giao diện:** chế độ cân bằng và khám phá dành chỗ cuối danh sách cho nghệ sĩ mới (mục 5.4).

### 3.7 Nghệ sĩ tương tự và thể loại

Thành phần nghệ sĩ ở mục 3.3, `art_w · log(aff(a) + 10⁻⁵)`, phạt rất nặng nghệ sĩ chưa nghe, nên người dùng mới chỉ nhận bài của 2–3 nghệ sĩ đã chọn. Hai nguồn tri thức nội dung (L4) từ Deezer API được thêm vào:

- **Nghệ sĩ tương tự (β):** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo 20 nghệ sĩ "related" của Deezer, đối xứng hóa bằng max; `art_eps` thay hằng số 10⁻⁵, quy định mức phạt nghệ sĩ lạ.
- **Hồ sơ thể loại (gen_w):** `gen_w · cos(aff·G, G[a])`, G là 20 thể loại gốc của Deezer (*coarse*) hoặc ghép thêm genre/tag của bộ dữ liệu (*fine*).
- **w_song:** trọng số bài chọn ở biểu mẫu so với bài nổi bật của nghệ sĩ được chọn, chỉ cho người mới.

95,9% trong 16.145 nghệ sĩ nhiều người nghe khớp với Deezer. Tham số chọn trên validation:

| Tình huống | β | gen_w | art_eps |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| B — giữa phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| Acold — người mới, đầu phiên | 4 | 0,5 (fine) | 10⁻³ |
| Bcold — người mới, giữa phiên | 0,25 | 0,5 (coarse) | 10⁻⁵ |
| C — bài kế tiếp | 0 | 4 (coarse) | 10⁻⁵ |

Các trọng số ở mục 3.2–3.5 được chọn lại đồng thời.

## 4. Thực nghiệm

### 4.1 Thiết lập thực nghiệm

Ba kịch bản được báo cáo tách riêng; trong mỗi kịch bản, mọi mô hình dùng cùng truy vấn, đáp án và ứng viên.

| Kịch bản | Thời điểm gợi ý | Đáp án | Danh sách ứng viên | Độ đo |
| --- | --- | --- | --- | --- |
| **A — đầu phiên** | Khi người dùng mở phiên mới | Các bài trong phiên mà người dùng chưa từng nghe | Toàn kho 382.727 bài trừ bài đã nghe | Recall@10, NDCG@10 |
| **B — giữa phiên** | Sau 3 lượt đầu phiên | Các bài chưa từng nghe ở lượt 4–10 | Như A | Như A |
| **C — protocol bài báo** | Trước một lượt trong phiên | Bài kế tiếp, có thể là bài đã nghe | Top-50K bài phổ biến hoặc toàn kho | Recall@K, NDCG@K, K ∈ {5, 10, 20} |

**Chia dữ liệu.** Các phiên được xếp theo thời điểm bắt đầu và gán trọn vào một phần theo hai mốc
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train 294.971 phiên, validation 63.194, tập kiểm tra
63.210, bỏ 21 phiên vắt qua mốc. Tham số mỗi kịch bản được chọn theo NDCG@10 trên validation (Phụ lục
A); sau đó mô hình học lại trên train + validation và chấm tập kiểm tra đúng một lần. Mọi thống kê chỉ tính từ
dữ liệu học trước mốc; các quy tắc chống rò rỉ được kiểm thử tự động (Phụ lục D.2).

**Truy vấn và độ đo.** Mỗi người dùng có một truy vấn ở A và một ở B: phiên đầu tiên trong đoạn đánh giá có ít
nhất một đáp án (Phụ lục D.1). Recall@10 và NDCG@10 lấy trung bình theo truy vấn, IDCG trên toàn bộ đáp án;
HitRate@10, MRR@10 và catalog coverage là độ đo phụ; KTC 95% bootstrap theo người dùng. Mỗi truy vấn chỉ có vài
đáp án giữa hàng trăm nghìn ứng viên nên NDCG@10 nhỏ và chỉ nên so trong cùng kịch bản.

**Kịch bản C** tái hiện protocol của Kandagatla et al. (arXiv:2606.00125): mốc kiểm tra là phân vị 90% thời điểm
lượt nghe (26/01/2009), validation 81 người dùng ngẫu nhiên. Bài báo không nêu vị trí cần đoán và tập ứng
viên; phương án chính đoán lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất trong dữ liệu học (Phụ lục D.3),
nên so sánh với Bảng 5 là gần đúng.

**Người dùng mới và bước chọn tham số cuối.** Acold và Bcold dùng truy vấn và đáp án của A và B nhưng ẩn lịch sử, thay bằng biểu mẫu gồm 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn; vector ALS fold-in từ các lựa chọn đó. Bước cuối chọn tham số nghệ sĩ tương tự, thể loại và các trọng số khác cho từng tình huống, chỉ trên validation. Số cấu hình thử: A 140, B 167, Acold 644, Bcold 887, C 171.

### 4.2 So sánh với baseline

ALS gốc là Implicit ALS với tham số tốt nhất. Mỗi mô hình được chấm một lần trên tập kiểm tra, 646 truy vấn mỗi kịch bản.

#### Kịch bản A

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0008 | — | 0,0013 | 0,6% | 0,02% |
| BPR | 0,0020 | — | 0,0031 | 0,6% | 1,25% |
| ALS gốc | 0,0036 | 0,0011–0,0070 | 0,0058 | 1,2% | 0,88% |
| Markov | 0,0056 | 0,0015–0,0106 | 0,0060 | 1,2% | 0,89% |
| ItemKNN theo phiên | 0,0176 | 0,0094–0,0269 | 0,0201 | 3,7% | 1,56% |
| **Mô hình lai của nhóm** | **0,0198** | 0,0112–0,0301 | 0,0223 | 4,2% | 1,47% |

#### Kịch bản B

| Mô hình | NDCG@10 | KTC 95% | Recall@10 | HitRate@10 | Coverage |
| --- | --- | --- | --- | --- | --- |
| MostPop | 0,0002 | — | 0,0003 | 0,2% | 0,02% |
| BPR | 0,0009 | — | 0,0008 | 0,2% | 1,43% |
| ALS gốc | 0,0018 | 0,0003–0,0037 | 0,0036 | 0,8% | 0,88% |
| Markov | 0,0937 | 0,0793–0,1082 | 0,0799 | 23,5% | 0,93% |
| ItemKNN theo phiên | 0,0923 | 0,0754–0,1094 | 0,1217 | 20,4% | 1,55% |
| **Mô hình lai của nhóm** | **0,2238** | 0,1957–0,2511 | 0,2486 | 35,0% | 1,56% |

**Kịch bản B.** NDCG@10 của mô hình lai gấp 2,4 lần baseline mạnh nhất, và KTC 95% của nó không chồng lên KTC của baseline nào.

**Kịch bản A.** Mô hình lai chỉ hơn ItemKNN theo phiên 0,0022 NDCG@10; hai KTC 95% chồng lên nhau và không có kiểm định cặp do kết quả theo từng truy vấn không được lưu, nên mức tăng so với baseline mạnh nhất ở A chưa được khẳng định. So với ALS gốc, KTC của mô hình lai tách hẳn ở cả A và B.

**ALS gốc yếu** vì mô hình hóa sở thích dài hạn, còn đáp án ở A và B là bài chưa từng nghe; theo Ludewig và Jannach (2018), phương pháp láng giềng theo phiên thường ngang hoặc hơn mô hình phức tạp.

#### Kịch bản C: so với bài báo

Phương án chính đoán lượt cuối phiên, 42.130 truy vấn; đường ngang là kết quả fine-tune tốt nhất của bài báo, LLaMA-2-13B ở Bảng 5.

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

Trên Top-50K, mô hình lai cao hơn bài báo theo NDCG@10 nhưng thấp hơn theo Recall@10, một phần vì đáp án ngoài Top-50K luôn tính là trượt; trên toàn kho, mô hình lai cao hơn ở cả hai độ đo. Riêng xích Markov bậc 1 đã đạt NDCG@10 0,174 trên Top-50K, cao hơn 0,158 của bài báo: lợi thế ở C phần lớn đến từ thứ tự nghe theo album hoặc playlist, và bài báo không so với baseline tuần tự.

### 4.3 Đóng góp của từng thành phần

Các thành phần được thêm lần lượt vào Implicit ALS với trọng số tốt nhất trên validation; thành phần không có ích nhận trọng số 0. Thanh cuối là bước tinh chỉnh đồng thời (Phụ lục A.4).

![Đóng góp của từng thành phần](results/figures/ablation_AB.png)

Ở A và B, ưa thích nghệ sĩ cho bước tăng lớn nhất, tiếp theo là ItemKNN theo phiên; ở C, xích Markov bậc 1 là thành phần chính.

**Nghệ sĩ tương tự và thể loại** được thêm ở bước cuối, sau khi bộ trọng số trước đó đã được chấm trên tập kiểm tra. So với bộ trọng số đó, trên tập kiểm tra: ở A và B validation chọn trọng số hai thành phần bằng 0; NDCG@10 ở A đổi −0,0001 [−0,0008; 0,0005], ở B tăng +0,0064 [0,0027; 0,0104] nhờ hạ trọng số xích Markov từ 1 xuống 0,5. Ở C, thể loại có trọng số 4, NDCG@10 tăng +0,0026 [0,0021; 0,0031] trên Top-50K và +0,0077 [0,0069; 0,0085] trên toàn kho; KTC lấy mẫu theo truy vấn nên có thể hẹp hơn thực tế.

Với bộ trọng số trước bước cuối, học lại trên train + validation nâng NDCG@10 trên tập kiểm tra từ 0,0166 lên 0,0200 ở A và từ 0,1699 lên 0,2174 ở B, một phần do số truy vấn tăng từ 580 lên 646.

### 4.4 Cập nhật gợi ý trong phiên

Hình dưới đo trên tập validation với k = 0…5 bài đã nghe trong phiên, đáp án là các bài mới ở vị trí k+1…10, 516 truy vấn chung.

![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)

Một bài đầu phiên đã tăng NDCG@10 khoảng 8 lần, các bài sau tăng tiếp nhưng giảm dần. Tham số riêng cho k = 1, 2, 5 chỉ tăng tối đa 1,5%, một cận trên lạc quan vì chọn trên chính các truy vấn này, và KTC 95% bootstrap cặp chỉ loại trừ 0 ở k = 2; vì vậy ứng dụng giữ một bộ B cho mọi k ≥ 1.

### 4.5 Long tail và popularity bias

Ở B, 20,4% đáp án là bài có không quá 1 người nghe trong dữ liệu học. Hình dưới đo trên tập kiểm tra với bộ trọng số trước bước cuối của mục 4.3.

![Long tail](results/figures/longtail_AB.png)

ALS gốc chỉ trúng bài có từ 10 người nghe trở lên; mô hình lai trúng cả bài có 1–9 người nghe và một phần bài chưa ai nghe nhờ chấm điểm qua nghệ sĩ.

**Hiệu chỉnh popularity bias của metric.** Recall SNIPS (Yang et al., 2018) gán cho mỗi đáp án trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ, xấp xỉ theo độ phổ biến vì không có nhật ký hiển thị; γ = 0 là Recall thường.

![Recall@10 hiệu chỉnh IPS](results/figures/l8_ips_bias.png)

Thứ hạng các mô hình không đổi khi γ tăng, nên vị trí dẫn đầu của mô hình lai của nhóm không đến từ popularity bias của metric; ALS gốc giảm mạnh nhất, −28% ở A và −45% ở B, so với −16% và −9% của mô hình lai.

**Hai mặt của bias.** Nghe theo album là hành vi thật nên đáng học, nhưng cái giá là bong bóng nghệ sĩ quen: trên tập kiểm tra, 100% gợi ý của mô hình lai của nhóm thuộc nghệ sĩ đã nghe trong khi 36% (A) và 25% (B) đáp án là nghệ sĩ mới, và bài long tail chiếm 41% và 47% gợi ý so với 58% và 57% đáp án. Nguyên nhân là thành phần nghệ sĩ (mục 3.3) trừ khoảng 46 điểm cho nghệ sĩ chưa nghe; chế độ khám phá (mục 5.4) bù lại cái giá này.

### 4.6 Người dùng mới

Bảng so mô hình chính với bộ trọng số trước bước cuối (mục 4.3): NDCG@10 trên tập kiểm tra, 646 truy vấn mỗi tình huống, KTC 95% bootstrap theo truy vấn; hai cột cuối ghi trước → sau.

| Tình huống | Trước bước cuối | Mô hình chính | Hiệu [KTC 95%] | Số nghệ sĩ trong top-10 | Bài của nghệ sĩ chưa biết |
| --- | --- | --- | --- | --- | --- |
| Acold — người mới, đầu phiên | 0,0035 | 0,0049 | 0,0015 [−0,0016; 0,0057] | 1,95 → 3,66 | 0% → 56% |
| Bcold — người mới, giữa phiên | 0,2169 | 0,2223 | 0,0055 [0,0014; 0,0096] | 1,48 → 1,50 | 0% → 1% |

- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa, cao hơn ở 12/12 cách điền biểu mẫu khác nhau trên validation.
- *Acold:* NDCG@10 tăng không có ý nghĩa vì chỉ khoảng 1% truy vấn có bài trúng, nhưng mô hình chính trúng bài của nghệ sĩ mới ở 8 truy vấn so với 0 (kiểm định dấu, p ≈ 0,008): nghệ sĩ tương tự tìm ra nghệ sĩ mới đúng gu. Mô hình chính cao hơn ở 8/12 cách điền biểu mẫu, ngang nhau khi biểu mẫu chọn ngẫu nhiên.

Sau một bài trong phiên, gợi ý cho người mới đã gần bằng người có lịch sử; khó khăn nằm ở lúc chưa nghe bài nào.

![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)

### 4.7 Thử nghiệm với người dùng

**Thiết kế.** Sinh viên 18–30 tuổi ngoài nhóm chọn 3 nghệ sĩ và 3 bài yêu thích, rồi qua 5–10 vòng: chấm 10 bài bằng thích (♥) hoặc không thích (⊘), có thể nghe thử 30 giây, bấm **+** đưa một bài vào phiên để nhận danh sách mới; cuối cùng là phiếu hài lòng 4 câu. Mỗi danh sách 5 + 2 + 3 xáo ngẫu nhiên, không lộ nguồn: 5 bài đầu của mô hình chính từ kho 2005–2009, 2 bài kho cũ của nghệ sĩ chưa biết (mục 3.7), 3 bài kho mới từ 2010 (mục 5.5).

![Một vòng chấm bài ở chế độ thử nghiệm](app_screens/thu_nghiem_danh_sach.png)

**Giả thuyết H1**, chốt trước khi thu dữ liệu: ở người thử có ít nhất 1 nghệ sĩ kho cũ trong biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới. Hiệu tính trong từng người thử; kiểm định hoán vị dấu hai phía, α = 0,05, KTC 95% bootstrap theo người thử.

| Kết quả H1 | Diễn giải |
| --- | --- |
| p < 0,05, mô hình chính cao hơn | Offline phản ánh đúng; ưu tiên độ chính xác |
| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá do exposure bias |
| p ≥ 0,05, cả KTC 95% trong ±10 điểm %, từ 8 người | Khác biệt nếu có là nhỏ; ủng hộ chế độ 7 + 3 |
| Còn lại | Chưa đủ bằng chứng; **không** kết luận "không khác nhau" |

**H1: chưa đủ bằng chứng.** Trên dữ liệu chốt lúc 21:20 ngày 08/12, ở 18 người thử có nghệ sĩ trong kho cũ, nghệ sĩ mới − mô hình chính = −6,5 điểm % (KTC 95% −18,8 … 5,8; p = 0,320). Nếu nghệ sĩ mới được ưa thích hơn thì mức chênh không quá khoảng 5,8 điểm, nhưng chưa thể khẳng định mô hình chính tốt hơn; không tập con độ vững nào ngược chiều có ý nghĩa (danh sách đầu: chưa đủ bằng chứng, bài nghe thử được: chưa đủ bằng chứng, mọi người thử: khác biệt nhỏ; Phụ lục E).

![Tỷ lệ ♥ theo nguồn bài và nhóm người thử](results/figures/online_like_by_group.png)

**Độ hài lòng (M7)** vừa phải: 3,41/5 ở câu hài lòng chung, 3,56/5 ở câu tìm được bài hoặc nghệ sĩ mới (32 người), tương quan với tỷ lệ ♥ của từng người (Spearman ρ = 0,52, p = 0,002).

- **Khoảng cách với kho mới chủ yếu do độ cũ của dữ liệu:** ở người không có nghệ sĩ trong kho cũ, bài kho mới được ♥ hơn mô hình chính 34,8 điểm (22 người, p < 0,001), ở người có nghệ sĩ trong kho cũ chỉ 9,0 điểm (p = 0,193), chưa rõ chiều.
- **♥ phản ánh việc nhận ra bài nhiều hơn khám phá:** trong kho mới, nghệ sĩ đã biết được ♥ hơn chưa biết 15,7 điểm (p = 0,040); trung vị mỗi lượt nghe 3,5 giây.
- **Online không mâu thuẫn với offline:** ở người có gu nằm trong kho, không có dấu hiệu mô hình chính kém hơn nghệ sĩ mới; mẫu nhỏ nên đây là chỉ dấu.

## 5. Hệ thống thử nghiệm

### 5.1 Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

Hệ thống chạy trên một máy tính. Ứng dụng không lưu tệp nhạc; đoạn nghe thử được phát trực tiếp từ Deezer.

### 5.2 Chức năng và cách sử dụng

1. **Chọn gu:** chọn nghệ sĩ yêu thích bằng ô tìm không cần gõ dấu hoặc từ lưới nghệ sĩ phổ biến, rồi chọn bài.
2. **Gợi ý đầu phiên:** 10 bài chưa nghe kèm lý do; bài của nghệ sĩ chưa biết có nhãn "Nghệ sĩ mới".
3. **Phản hồi:** ▶ nghe thử 30 giây hoặc mở YouTube khi Deezer không có đoạn nghe thử; ♥ / ⊘ chấm bài, bài bị ⊘
   không được gợi ý lại; **+** đưa bài vào "Phiên đang nghe".
4. **Cập nhật theo phiên:** sau mỗi bài đưa vào phiên, danh sách và lý do được tính lại ngay; "Bắt đầu phiên mới"
   xoá phiên.
5. **Đổi chế độ:** Chính xác / Cân bằng / Khám phá dành 0, 3 và 8 chỗ cuối danh sách cho nghệ sĩ chưa biết; mặc
   định là Cân bằng (mục 5.4).
6. **Bài mới phát hành:** 5 bài phát hành gần đây từ kho mới, dưới danh sách chính, cập nhật sau mỗi bài (mục 5.5).

![Bước chọn bài yêu thích sau khi chọn nghệ sĩ](app_screens/chon_bai.png)

Phản hồi, sự kiện nghe và các danh sách đã hiển thị được ghi vào nhật ký (mục 4.7).

**Gợi ý trực tuyến.**

- Cùng công thức của mục 3.6; mô hình học một lần trên toàn bộ nhật ký, sau đó chỉ fold-in vector người dùng; trả
  lời trong 0,03–0,08 giây.
- Top-10 trùng hoàn toàn với bộ đánh giá offline trên 40 truy vấn validation mỗi tình huống; điểm lệch ≤ 7,6·10⁻⁶.
- Bộ tham số A khi phiên rỗng, B từ bài đầu tiên, Acold / Bcold cho người dùng mới; phiên là 9 bài gần nhất.
- Người dùng mới: bài đã chọn và 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch sử giả để fold-in.
- Lý do gợi ý lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ "thường được nghe ngay sau *X*".

### 5.3 Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```

### 5.4 Ba chế độ gợi ý

Ở A, tăng β lên 1 mất 24% NDCG mà chỉ 13% bài thuộc nghệ sĩ mới, nên ứng dụng dành d vị trí cuối cho nghệ sĩ chưa biết, xếp với tham số Acold. Ba chế độ: *mô hình chính* 10 + 0, *cân bằng* 7 + 3 là mặc định, *khám phá* 2 + 8; NDCG@10 trên validation:

| Tình huống | 10 + 0 | 7 + 3 | 2 + 8 |
| --- | --- | --- | --- |
| A | 0,0241 | 0,0226 | 0,0120 |
| B | 0,2197 | 0,2036 | 0,1254 |
| Acold | 0,0088 | 0,0083 | 0,0073 |
| Bcold | 0,2211 | 0,2074 | 0,1292 |

Chế độ 7 + 3 nâng số nghệ sĩ trong top-10 từ khoảng 1,5–2 lên 4,5. Chọn theo nghệ sĩ tương tự thay vì điểm mô hình chính cho NDCG như nhau nhưng bài ít phổ biến hơn, log độ phổ biến trung bình ở A 3,52 so với 4,59.

Hình dưới: tối đa m bài của nghệ sĩ quen, còn lại là nghệ sĩ mới, trên tập validation.

![Đường đánh đổi khám phá](results/figures/explore_curve.png)

Ở B, m = 2 trúng nghệ sĩ mới nhiều nhất nhưng chỉ giữ 56% NDCG@10: mất gần nửa NDCG để trúng thêm khoảng 1% truy vấn, nên offline gần như không đo được giá trị khám phá.

### 5.5 Kho bài mới và khối bài mới phát hành

**Kho bài mới** từ Deezer phục vụ khối bài mới phát hành và phần kho mới trong thử nghiệm (mục 4.7): 127.694 bài của 10.716 nghệ sĩ, 98,8% nghe thử được, chia ba tầng head, mid, tail theo số fan Deezer.

| Vùng | Bài | Nghệ sĩ | Head | Mid | Tail |
| --- | --- | --- | --- | --- | --- |
| Bài mới của nghệ sĩ kho cũ | 30.328 | 1.821 | — | — | — |
| Âu Mỹ | 67.617 | 6.615 | 8.602 | 26.378 | 32.637 |
| K-pop | 10.757 | 1.244 | 900 | 2.201 | 7.656 |
| V-pop | 2.177 | 247 | 235 | 403 | 1.539 |
| Quốc tế, không tiếng Anh | 16.815 | 789 | 16.807 | 0 | 8 |

Kho lệch về nhạc Pháp, ít V-pop, và không dùng trong đánh giá offline.

Bài kho mới chưa có lượt nghe nên được chấm theo mục 3.7 với tham số Acold:

`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + 0,1 · log(1 + rank Deezer)`

X là nghệ sĩ của bài, P là hồ sơ nghệ sĩ của người dùng, cộng 2 lần nghệ sĩ trong phiên; số hạng cuối xếp các bài của cùng nghệ sĩ, mỗi nghệ sĩ tối đa 1 bài. Nghệ sĩ chỉ có trong kho mới mà người dùng chọn được ánh xạ sang tối đa 3 nghệ sĩ kho cũ tương tự, không có thì theo thể loại.

## 6. Dữ liệu, gói phần mềm và phương pháp sử dụng lại

### 6.1 Dữ liệu

| Dữ liệu | Nguồn | Dùng để |
| --- | --- | --- |
| MMMR-Data-LLM, tệp `user_sessions_with_completion.csv` | Kandagatla et al., arXiv:2606.00125; Zenodo, MD5 khớp; nhật ký gốc LastFM-1K của Celma (2010) | Huấn luyện, đánh giá; đối chiếu với Bảng 5 ở kịch bản C |
| Deezer API công khai `api.deezer.com` | Deezer; dùng phi thương mại, ghi nguồn trên giao diện | Nghệ sĩ tương tự, thể loại; kho 127 nghìn bài mới; nghe thử 30 giây; chỉ lưu metadata và mã bài |

### 6.2 Gói phần mềm

| Gói | Phiên bản | Dùng để |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR |
| numpy, scipy, pandas | 2.2.6, 1.15.3, 2.3.3 | Ma trận thưa, chấm điểm, xử lý nhật ký |
| matplotlib, markdown-it-py | 3.10.9, 4.3.0 | Biểu đồ, xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử |
| Python `http.server` | 3.10 | API cho ứng dụng |

Phiên bản đầy đủ ở `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

### 6.3 Phương pháp của người khác

| Phương pháp | Tài liệu | Dùng ở |
| --- | --- | --- |
| Implicit ALS | Hu, Koren & Volinsky (2008) | Mô hình lai, baseline |
| BPR | Rendle et al. (2009) | Baseline |
| ItemKNN theo phiên | Hidasi et al. (2016); Ludewig & Jannach (2018) | Mô hình lai, baseline |
| Xích Markov bậc 1 | Rendle et al. (2010) | Mô hình lai, baseline |
| Lai ghép có trọng số | Burke (2002) | Mục 3.6, 3.7 |
| Recall hiệu chỉnh IPS | Yang et al. (2018) | Mục 4.5 |

## 7. Khó khăn và cách giải quyết

| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Dữ liệu ban đầu không dùng được cho lọc cộng tác | Bảng xếp hạng tự thu thập không có lịch sử nghe theo người dùng | Chuyển sang MMMR-Data-LLM, kiểm tra MD5 với Zenodo |
| ALS gốc rất yếu, NDCG@10 validation 0,0065 | Chỉ bài mới, chia theo thời gian, 18% đáp án chưa ai nghe | Xác nhận cài đặt bằng chia ngẫu nhiên; khai thác phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Nhiều thống kê có thể dùng nhầm dữ liệu sau thời điểm gợi ý | Cố định protocol trước; 68 kiểm thử tự động |
| Bài báo không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Báo cáo 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Hai lỗi ở kịch bản C | Đáp án ngoài Top-50K bị bỏ thay vì tính trượt; ngữ cảnh mặc định N = 1 thay vì N = 0 | Sửa trước khi chấm tập kiểm tra |
| Số đo giờ nghe D5 bị thổi phồng | Chia ngẫu nhiên theo lượt, so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Người dùng mới chỉ nhận bài của 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt nặng nghệ sĩ chưa nghe | Nghệ sĩ tương tự và thể loại từ Deezer (mục 3.7) |
| Kết quả tập kiểm tra đã biết trước khi thêm hai thành phần Deezer | Nguy cơ chọn theo tập kiểm tra | Chỉ chọn trên validation, chấm một lần, báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc 2005–2009 | Dữ liệu là nhật ký 2005–2009 | Kho bài mới từ Deezer (mục 4.7, 5.5) |
| Kho mới gán sai vùng khoảng một nửa số bài | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ và thể loại Deezer; bỏ 39 nghìn bài |

## 8. Kết luận và hướng phát triển

### 8.1 Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Ở giữa phiên (B), NDCG@10 của mô hình lai
   gấp 2,4 lần baseline mạnh nhất với KTC 95% tách rời; ở đầu phiên (A), mức tăng so với ItemKNN theo phiên chưa
   được khẳng định vì hai KTC chồng nhau và không có kiểm định cặp.
2. **Theo protocol của bài báo (C), mô hình đếm đơn giản vượt mô hình LLM đa phương thức** về NDCG@10 ở cả Top-50K
   lẫn toàn kho, về Recall@10 chỉ trên toàn kho. Riêng xích Markov bậc 1 đã vượt 0,158 của bài báo, nên lợi thế
   chủ yếu đến từ tín hiệu tuần tự của dữ liệu.
3. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG@10 tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít với người dùng nghe nhiều biến mất.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album và vẫn dẫn đầu sau hiệu chỉnh popularity
   bias bằng IPS, nhưng tối ưu offline đẩy mô hình vào bong bóng nghệ sĩ quen, nên nhóm thêm chế độ khám phá và
   thử nghiệm với người dùng.
5. **Tri thức nội dung giúp người dùng mới, còn giới hạn lớn nhất là độ cũ của dữ liệu.** Trong 43 người thử, bài
   hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở người không có nghệ sĩ nào trong kho, còn H1 so
   mô hình chính với nghệ sĩ mới chưa đủ bằng chứng: KTC 95% −18,8 … 5,8 điểm %, p = 0,320.

### 8.2 Giới hạn

- A và B chỉ có một truy vấn mỗi người dùng, khoảng 650 truy vấn, nên KTC rộng; đầu phiên vẫn khó với HitRate khoảng 4%.
- Giờ địa phương là ước lượng; bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt về số người dùng và cách chọn Top-50K; IPS xấp xỉ xác suất được thấy
  bằng độ phổ biến.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình trước đó đã được chấm trên tập kiểm tra; tham số chỉ chọn
  trên validation và chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Quan hệ nghệ sĩ và thể loại của Deezer là dữ liệu hiện nay, có thể hình thành sau 2009.
- Người dùng mới offline chỉ là mô phỏng với lựa chọn lấy từ lịch sử bị giấu.
- Thử nghiệm với người dùng chỉ là tín hiệu sơ bộ: 43 người, 18 người cho H1, một lần thử; kho bài mới lệch về
  nhạc Pháp.

### 8.3 Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen người dùng và học dần vector
   bài mới bằng fold-in phía bài.
2. **Mô hình chuỗi** SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; audio và lời
   bài hát cho bài ít hoặc chưa có người nghe.
3. **Đánh giá online dài hạn hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; multi-armed bandit
   điều chỉnh mức khám phá theo từng người.
4. **Bài đã chọn vẫn được gợi ý lại**, theo phiếu khảo sát: loại bài theo cả nghệ sĩ và tên bài đã chuẩn hóa, không
   chỉ theo mã bài.
5. **Gợi ý chỉ quanh 2–3 nghệ sĩ dù đã ⊘**, theo phiếu khảo sát: dùng ⊘ làm phản hồi âm ở mức nghệ sĩ và giới hạn
   số lần một nghệ sĩ xuất hiện qua các vòng.

## Phụ lục A. Quy trình chọn tham số

### A.1 Tóm tắt quy trình

```
Vòng 1  grid search đầy đủ ALS gốc ──► factors 64, reg 0,01, α 10
Vòng 2  grid search tuần tự, thêm từng nguồn dữ liệu ──► bộ tham số ban đầu + bảng ablation
Vòng 3  grid search đầy đủ các trọng số chính quanh vòng 2 ──► bộ tham số cuối
Cố định bộ tham số ──► chấm tập kiểm tra một lần duy nhất
```

| Quy tắc | |
| --- | --- |
| Dữ liệu dùng để chọn | **Chỉ validation** (A/B: học trên train, chấm phiên 08/06–30/11/2008; C: 78 người dùng validation) |
| Tiêu chí | NDCG@10, một bộ tham số riêng cho mỗi kịch bản (C: trên Top-50K, đoán lượt cuối) |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu, nên thành phần không có ích tự tắt |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |

### A.2 Vòng 1: tham số ALS gốc

Lưới factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} gồm 18 cấu hình ALS, cùng 4 cấu hình BPR và MostPop, học trên train. Cả A và B chọn factors 64, reg 0,01, α 10, với NDCG@10 validation 0,0065 ở A và 0,0039 ở B; BPR tốt nhất đạt 0,0029 và 0,0025, MostPop 0,0006 và 0,0006. Reg 0,01 và 0,1 cho kết quả gần như trùng nhau vì độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều.

![Vòng 1: tham số ALS gốc](results/figures/select_step5.png)

### A.3 Vòng 2: thêm từng nguồn dữ liệu

Mỗi giai đoạn thử mọi giá trị của một thành phần, giữ tham số các giai đoạn trước và chọn giá trị có NDCG@10 validation cao nhất; số cấu hình đã thử là 85 ở A, 156 ở B, 42 ở C. NDCG@10 sau từng giai đoạn ở hình của mục 4.3. Giá trị τ, N, λ, γ chọn ở vòng này được giữ nguyên ở vòng 3, còn các trọng số được chọn lại.

### A.4 Vòng 3: tinh chỉnh đồng thời

Vì vòng 2 phụ thuộc thứ tự thêm thành phần, vòng 3 chạy grid search đầy đủ các trọng số chính quanh kết quả vòng 2, giữ nguyên các tham số khác.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

Chạy lại cả ba lưới trên validation cho đúng tổ hợp đã chốt. Nhân mọi trọng số với cùng một hằng số cho cùng thứ hạng, nên chỉ tỷ lệ giữa các trọng số có ý nghĩa và trọng số ở biên lưới không nhất thiết cho thấy lưới quá hẹp: ở A, các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) cùng tỷ lệ 10:1 đều cho NDCG@10 ≈ 0,0240.

![Vòng 3: NDCG@10 validation theo hai trục chính](results/figures/select_step7.png)

### A.5 Bộ tham số sau vòng 3

Bước cuối thêm nghệ sĩ tương tự, thể loại và chọn lại một số trọng số (mục 4.1); bộ tham số cuối của mô hình ở Phụ lục B.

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
| | NDCG@10 validation | 0,0240 | 0,2184 | 0,2059 |
| | Thời điểm chốt | 2026-11-19 10:16:21 | 2026-11-19 10:57:52 | 2026-11-19 11:22:27 |

### A.6 Độ nhạy theo số chiều ALS

Sau khi chấm tập kiểm tra, chỉ trên validation và giữ mọi trọng số đã chốt, số chiều ALS được thay bằng 32, 64, 128, 256; phân tích này không thay đổi kết quả chính thức. Factors 64 cho NDCG@10 cao nhất ở cả ALS gốc và mô hình đầy đủ, ở A và B. Với mô hình đầy đủ, NDCG@10 chỉ dao động trong khoảng 0,0229–0,0240 ở A và 0,2156–0,2184 ở B.

### A.7 Hạn chế của cách chọn

Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, nên τ, N, λ, γ vẫn phụ thuộc thứ tự thêm thành phần ở vòng 2. Validation ở A/B chỉ có khoảng 600 truy vấn và nhiều tổ hợp cách tốt nhất dưới 2%, nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.

## Phụ lục B. Tham số đã chốt và cách chạy lại

Bộ tham số của mô hình cho từng tình huống; Acold và Bcold là người dùng mới:

- **A:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 4, "art_prefix": 0, "als_w": 0.8, "cfart_w": 0, "knn_w": 6, "mk_w": 0, "gamma": 0.2, "pop_w": 0, "beta": 0, "gen_w": 0, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0}`
- **B:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 5, "als_w": 0.1, "cfart_w": 0, "knn_w": 1, "mk_w": 0.5, "gamma": 0.1, "pop_w": 0, "beta": 0, "gen_w": 0, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0}`
- **Acold:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 1.0, "art_prefix": 0, "als_w": 0.8, "cfart_w": 0, "knn_w": 6, "mk_w": 0, "gamma": 0.2, "pop_w": 0, "beta": 4, "gen_w": 0.5, "gen_var": "fine", "art_eps": 0.001, "max_per_artist": 0, "w_song": 1}`
- **Bcold:** `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 10, "als_w": 0.1, "cfart_w": 0, "knn_w": 2, "mk_w": 1, "gamma": 0.1, "pop_w": 0, "beta": 0.25, "gen_w": 0.5, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0, "w_song": 3}`
- **C:** `{"N": 0, "knn_w": 1.5, "mk_w": 10, "rep_w": 0.2, "art_w": 1.0, "art_prefix": 5, "als_w": 0, "pop_w": 0, "beta": 0, "gen_w": 4, "art_eps": 1e-05, "gen_var": "coarse"}`

ALS: factors 64, reg 0,01, α 10, 15 vòng, seed 42, chọn ở vòng 1 (Phụ lục A.2) với NDCG@10 trên validation A 0,0065, B 0,0039.

```
.venv\Scripts\python -m pytest scripts/tests -q
.venv\Scripts\python -m scripts.run_experiments step5
.venv\Scripts\python -m scripts.run_experiments step6 A B C
.venv\Scripts\python -m scripts.run_experiments step7_tune A B C
.venv\Scripts\python -m scripts.run_experiments step7_test A B C   # baseline, chỉ chạy một lần
.venv\Scripts\python -m scripts.v2_experiments tune A            # lần lượt A B Acold Bcold
.venv\Scripts\python -m scripts.v2_experiments test A B Acold Bcold
.venv\Scripts\python -m scripts.v2_c tune
.venv\Scripts\python -m scripts.v2_c lock
.venv\Scripts\python -m scripts.v2_c test
.venv\Scripts\python -m scripts.build_report
```

**Kiểm soát chất lượng.**

- 68 kiểm thử tự động: lịch sử và dữ liệu học chỉ gồm lượt trước mốc, ngữ cảnh không đọc lượt cần đoán, trọng số phụ bằng 0 cho đúng ALS gốc, cách tính nhanh của C khớp cách tính đầy đủ.
- Tham số A, B, Acold, Bcold cố định lúc 2026-12-07 17:08:13, C lúc 2026-12-07 21:58:08; tập kiểm tra chấm lúc 2026-12-07 17:08:53, 2026-12-07 17:09:22, 2026-12-07 22:07:37; chương trình chấm từ chối chạy lại khi đã có kết quả.
- Lỗi đã sửa trước khi chấm: C từng bỏ nhầm đáp án ngoài Top-50K thay vì tính là trượt; giá trị mặc định của N trong cách tính nhanh của C bị sai.

## Phụ lục C. Chi tiết phân tích tín hiệu

### C.1 D1: dữ liệu mới

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

### C.2 D2: nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

### C.3 D3: phiên nghe

![Tỷ lệ đáp án cùng nghệ sĩ với ngữ cảnh phiên](results/figures/signals_session.png)

Láng giềng ItemKNN của 3 bài đầu phiên chứa 31,0% đáp án B, so với 3,8%–9,0% đáp án A khi lấy 1–5 phiên trước.

### C.4 D3c: thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp bài trước → bài sau đã từng xuất hiện trong train | 29,6% |
| Bài sau là bài hay đi sau nhất trong train, Markov top-1 | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài người dùng đã từng nghe | 62,6% |

Với hàng trăm nghìn bài, đoán ngẫu nhiên cho tỷ lệ top-1 gần bằng 0.

### C.5 D4: độ mới

![Nghệ sĩ của đáp án trong lịch sử gần đây, kịch bản A](results/figures/signals_recency.png)

Chỉ 8,4% đáp án thuộc nghệ sĩ chỉ nghe từ hơn 365 ngày trước, nên lượt nghe cũ được giảm trọng số với τ = 90 ngày.

### C.6 D5: giờ nghe

| Cosine phân bố nghệ sĩ | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2.324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1.338 |

Vector khung giờ gần trùng vector dài hạn. Do T1, T2 đều là Chủ nhật, tỷ lệ cuối tuần của truy vấn validation A là 39,8%, so với 27,3% trên toàn bộ phiên và 18,7% ở truy vấn kiểm tra A.

### C.7 D6: nội dung bài hát

| Độ phủ | Bài | Lượt nghe | Đáp án A | Đáp án B | B, chưa có dữ liệu học | B, 1 người nghe |
| --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 53,3% | 21,3% | 4,6% |
| audio | 13,0% | 58,7% | 53,2% | 52,7% | 21,1% | 4,6% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 48,6% | 18,0% | 4,6% |

Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký, kể cả giai đoạn kiểm tra, nên việc có nội dung báo trước bài sẽ phổ biến: đáp án chưa ai nghe trong train có nội dung nhiều hơn đáp án có 1 người nghe.

### C.8 D7: thể loại và nghệ sĩ tương tự

Nguồn này không có số đo riêng; tín hiệu được đọc qua trọng số validation chọn cho từng tình huống, ở bảng của mục 3.7. Dữ liệu Deezer là dữ liệu hiện tại, chứa cả quan hệ hình thành sau 2009 nhưng không chứa lượt nghe của người dùng Last.fm.


### C.9 Cách tính

- Train trước 08/06/2008; truy vấn validation A: 596, B: 595; đáp án là bài mới với người dùng trong phiên ở A, ở lượt 4–10 ở B. “Chưa có dữ liệu học” là 0 người nghe trong train; ItemKNN lấy top-100 láng giềng mỗi bài.
- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; lịch sử mỗi người dùng chia đôi ngẫu nhiên theo phiên; cosine trên người dùng có ≥ 50 lượt nghe ở mỗi nửa của mỗi nhóm.

## Phụ lục D. Chi tiết thiết kế đánh giá

### D.1 Định danh, truy vấn và đáp án ở kịch bản A và B

- **Định danh.** Bài = `lower(strip(artist_name)) || lower(strip(track_name))`; nghệ sĩ = `lower(strip(artist_name))`.
- **Kịch bản A.** Phiên truy vấn là phiên đầu tiên trong đoạn đánh giá có ít nhất một bài mới; thời điểm gợi ý t
  là lúc bắt đầu phiên; đáp án là các bài trong phiên chưa nghe trước t.
- **Kịch bản B.** Phiên truy vấn là phiên đầu tiên có ít nhất một đáp án của B, chọn độc lập với A; t là thời điểm
  lượt thứ 4 theo thứ tự lượt nghe; đáp án là các bài ở lượt 4–10 chưa nghe trước t và không có ở lượt 1–3.
- **Lịch sử của truy vấn** gồm mọi lượt nghe trước t, kể cả đoạn validation khi chấm tập kiểm tra, ở B thêm 3 lượt
  đầu phiên. Fold-in từ lịch sử không cập nhật vector bài nên không làm lộ đáp án.
- **Ứng viên.** Bài không có trong dữ liệu học nhận điểm −∞ ở mô hình không chấm được nó; bộ lọc bài đã nghe của
  `implicit` được tắt để mọi mô hình loại bài như nhau.
- **Long tail.** Recall@10 theo nhóm số người nghe trong dữ liệu học: 0, 1, 2–4, 5–9, ≥ 10; catalog coverage là
  số bài khác nhau được gợi ý chia cho kích thước kho.
- **Chọn tham số.** Khi bằng điểm, giữ giá trị đứng trước trong lưới; seed 42.

### D.2 Quy tắc chống rò rỉ dữ liệu

Kiểm thử tự động xác nhận: đáp án không chứa bài đã nghe trước t; lịch sử truy vấn chỉ có lượt trước t; dữ liệu
học không chứa lượt sau mốc của chế độ; độ phổ biến, đồng xuất hiện và giờ địa phương chỉ tính từ dữ liệu học; ở
B mô hình không thấy lượt 4–10 của phiên truy vấn; các phần cộng lại đủ 4.213.960 lượt; tập kiểm tra không được
chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.

### D.3 Protocol của kịch bản C

Theo Kandagatla et al., arXiv:2606.00125, mục 3.1, 4, 5.1 và Bảng 5; cách chia độc lập với T1 và T2.

- **Chia dữ liệu:** phiên bắt đầu từ T_C, phân vị 90% thời điểm các lượt nghe, thuộc tập kiểm tra; validation là
  các phiên sau phân vị 90% riêng của 81 người dùng ngẫu nhiên, seed 42, và kết thúc trước T_C; phiên vắt qua mốc
  bị loại. Mô hình học trên mọi lượt trước T_C, trừ phiên validation khi chọn tham số.
- **Độ đo:** Recall@K và NDCG@K, K ∈ {5, 10, 20}; đáp án ngoài danh sách xếp hạng tính là trượt.

| Điểm bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | Lượt cuối: biết lượt 1–9, đoán lượt 10 | Mọi vị trí 2–10 |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

Tham số được chọn theo NDCG@10 trên validation C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
Khác biệt với bài báo: tập kiểm tra có 665 người dùng so với 638, validation khác rỗng 78 so với 60, và Top-50K của bài báo được chọn trên toàn bộ nhật ký.

## Phụ lục E. Chi tiết thử nghiệm với người dùng

**Mô tả nghiên cứu** theo khung "Nghiên cứu thực nghiệm" của bài giảng L8:

| Đặc trưng | Thử nghiệm của nhóm |
| --- | --- |
| Đối tượng | Sinh viên 18–30 tuổi, không gồm thành viên nhóm; mẫu thuận tiện gồm bạn bè, người quen của nhóm; 43 người thử |
| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn trong cùng danh sách |
| Bối cảnh | Trên máy của người thử, có hướng dẫn ngắn; mã ẩn danh theo trình duyệt, không thu thông tin cá nhân |

**Cỡ mẫu.** Với α = 0,05 và lực 80%, phép t cặp trên hiệu theo từng người phát hiện được hiệu ứng chuẩn hóa nhỏ nhất d = 1,00; 0,78; 0,67; 0,53 với 10, 15, 20, 30 người; A/B testing hai nhóm 15 người cần d khoảng 1,06, so cặp trên cả 30 người cần khoảng một nửa. Kết quả vì vậy chỉ mang tính chỉ dấu, nhất là theo nhóm.

**Chi tiết thiết kế.**

- Mỗi bài chỉ hiện tên, nghệ sĩ, nút nghe thử và ảnh bìa, không có lý do gợi ý hay nhãn kho. Thứ tự được xáo để ba nguồn có cùng vị trí trung bình, tránh position bias (L8 tr.7); phần mô hình chính có tối đa 2 bài mỗi nghệ sĩ.
- Metric theo từng nguồn (L8 tr.16): tỷ lệ ♥, tỷ lệ nghe ≥ 20 giây, tỷ lệ được chọn bằng + và số vòng hoàn thành; bài được chọn bằng + tính là ♥. Chỉ tính bài đã chấm; đơn vị phân tích là người thử. Kiểm định hoán vị dấu tính chính xác đến 16 người; cần ít nhất 6 người thì p mới có thể nhỏ hơn 0,05.
- Người thử được chia theo số nghệ sĩ kho 2005–2009 trong biểu mẫu: 0, 1, từ 2. Với nhóm 0, 7 bài kho cũ chỉ dựa trên nghệ sĩ được ánh xạ, gần như luôn theo thể loại, nên H1 chỉ xét nhóm có ít nhất 1 nghệ sĩ.
- Chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm được loại trước khi phân tích. Giả thuyết và quy tắc đọc kết quả được lưu trong lịch sử phiên bản của mã nguồn trước khi thu dữ liệu và áp dụng tự động khi phân tích.

**Độ vững của H1** trên ba tập con: (a) chỉ danh sách đầu, (b) chỉ bài nghe thử được, (c) mọi người thử. Kết luận H1 chỉ vững khi cả ba cho hiệu cùng chiều và không tập con nào có ý nghĩa theo chiều ngược lại; với kết luận "khác biệt nhỏ", không tập con nào được có ý nghĩa.

**Phân tích mô tả**, có báo cáo p nhưng không dùng làm kiểm định vì nhiều phép so sánh không hiệu chỉnh: M1 mô hình chính so với kho mới, đo độ lệch thời đại của dữ liệu; M2 kho mới, nghệ sĩ đã biết so với chưa biết; M3 danh sách đầu so với các danh sách sau; M4 theo nhóm 0, 1, từ 2 nghệ sĩ kho cũ; M5 ♥ mà không nghe đủ 20 giây; M6 số vòng mỗi người hoàn thành; M7 phiếu hài lòng 4 câu thang 1–5 rút gọn từ ResQue (Pu, Chen & Hu, 2011).

**Giới hạn.** Danh sách 5 + 2 + 3 không phải chế độ nào của ứng dụng, nên chỉ đo mức ưa thích tương đối giữa các nguồn. Phép so với kho mới lẫn độ lệch thời đại với lợi thế quen thuộc của bài mới và không hoàn toàn mù. Tín hiệu ngắn hạn, có hiệu ứng mới lạ, mẫu nhỏ và thuận tiện; tỷ lệ ♥ tương tự precision, không đo được recall. Vì không lặp bài, phần kho cũ có thể kém dần theo vòng, nên có tập con (a) và M3.

**M6, mức tham gia:** trung bình 6,5 vòng mỗi người; 34 người đủ 5 vòng, 18 người đủ 10 vòng. Quy tắc dừng và cỡ mẫu không đăng ký trước; thu thập dừng theo hạn nộp, khi H1 chưa từng có ý nghĩa ở các lần xem tạm thời, nên việc dừng không làm tăng sai lầm loại I.

**Theo nguồn bài**, mọi người thử; M5 là tỷ lệ bài được ♥ mà không nghe đủ 20 giây:

| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Được chọn bằng + | M5 |
| --- | --- | --- | --- | --- |
| Mô hình chính (5 chỗ) | 1.392 | 48% | 6% | 96% |
| Nghệ sĩ mới, kho cũ (2 chỗ) | 572 | 48% | 5% | 97% |
| Kho mới (3 chỗ) | 857 | 73% | 17% | 97% |

**M4:** trên 60 nghệ sĩ hiện nay được đo, kho cũ có V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24. Kho mới − mô hình chính theo số nghệ sĩ kho cũ đã chọn: 0 nghệ sĩ 34,8 điểm % (22 người, p < 0,001), 1 nghệ sĩ 11,7 điểm % (14 người, p = 0,156), từ 2 nghệ sĩ −0,2 điểm % (4 người, p = 1,000).

**Độ vững của H1**; cột kho mới chỉ mang tính mô tả.

| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Kho mới − mô hình chính |
| --- | --- | --- | --- |
| (a) Chỉ danh sách đầu | 18 | 3,3 điểm % (KTC 95% −10,6 … 17,2; p = 0,703) | 16,3 điểm % (KTC 95% −0,2 … 33,0; p = 0,081) |
| (b) Chỉ bài nghe thử được | 18 | −6,6 điểm % (KTC 95% −19,2 … 5,8; p = 0,318) | 8,8 điểm % (KTC 95% −4,2 … 21,5; p = 0,204) |
| (c) Mọi người thử | 40 | −0,2 điểm % (KTC 95% −6,6 … 5,6; p = 0,958) | 23,2 điểm % (KTC 95% 13,0 … 33,2; p < 0,001) |

**M1:** kho mới − mô hình chính = 9,0 điểm % (KTC 95% −3,9 … 21,8; p = 0,193); chưa rõ chiều. **M2:** trong kho mới, nghệ sĩ đã biết − chưa biết = 15,7 điểm % (KTC 95% 2,6 … 28,0; p = 0,040), nghệ sĩ đã biết cao hơn.


**M3:** ♥ các danh sách sau − ♥ danh sách đầu, 15 người có nghệ sĩ kho cũ: mô hình chính 5,1 điểm % (p = 0,386), nghệ sĩ mới −10,2 điểm % (p = 0,240), kho mới −5,3 điểm % (p = 0,446).

**M7:** phiếu cuối thử nghiệm, thang đồng ý 1–5; 32 người trả lời, 1 người bỏ qua.

| Câu | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) |
| --- | --- | --- |
| Nhìn chung hài lòng với các bài được gợi ý | 3,41 (0,95) | 41% |
| Các bài hợp với gu nhạc của tôi | 3,31 (0,93) | 38% |
| Tìm được bài hoặc nghệ sĩ mới mà tôi thích | 3,56 (1,16) | 56% |
| Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc | 3,47 (0,95) | 50% |


**Phân tích khám phá**, đặt ra sau khi xem dữ liệu, chỉ mang tính mô tả. Trong 1.535 lượt bấm nghe có ghi thời lượng, 64% dưới 5 giây và chỉ 4% đủ 20 giây, nên metric nghe ≥ 20 giây chốt trước không phân biệt được các nguồn.

*Bài được tương tác đầu tiên.* Vị trí 1 chiếm 72% tương tác đầu dù thứ tự đã xáo, nên bảng chỉ xét 84 danh sách có tương tác đầu ở vị trí khác, 31 người; hiệu tính trong từng người thử:

| Nguồn | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |
| --- | --- | --- | --- |
| Mô hình chính | 26% | 49% | −25,3 điểm % (KTC 95% −36,4 … −13,5; p < 0,001) |
| Nghệ sĩ mới | 18% | 20% | 5,0 điểm % (KTC 95% −6,8 … 17,2; p = 0,433) |
| Kho mới | 56% | 31% | 20,3 điểm % (KTC 95% 5,8 … 34,8; p = 0,012) |


