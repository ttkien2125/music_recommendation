# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026

**Mục lục:** 1. Giới thiệu · 2. Dữ liệu · 3. Phương pháp · 4. Thực nghiệm · 5. Hệ thống thử nghiệm · 6. Dữ liệu, gói phần mềm và phương pháp sử dụng lại · 7. Khó khăn và cách giải quyết · 8. Kết luận và hướng phát triển · Phụ lục A. Quy trình chọn tham số · Phụ lục B. Tham số đã chốt và cách chạy lại · Phụ lục C. Chi tiết phân tích tín hiệu · Phụ lục D. Chi tiết thiết kế đánh giá · Phụ lục E. Chi tiết thử nghiệm với người dùng

## 1. Giới thiệu

### 1.1 Bối cảnh

Các dịch vụ nghe nhạc trực tuyến có kho hàng trăm nghìn đến hàng chục triệu bài, nhưng mỗi người dùng chỉ nghe
một phần rất nhỏ và phần lớn thời gian là nghe lại bài quen: trong bộ dữ liệu của nhóm, 59,56% lượt nghe là nghe
lại. Giá trị chính của hệ gợi ý vì vậy nằm ở việc giúp người dùng tìm được **bài chưa từng nghe** mà vẫn phù hợp
với sở thích. Bài toán này khó vì ba lý do. Thứ nhất, dữ liệu chỉ có phản hồi ngầm là lượt nghe, không có đánh
giá sao hay phản hồi âm. Thứ hai, lượt nghe tập trung vào số ít bài phổ biến trong khi phần lớn kho nằm ở đuôi
dài, nên lọc cộng tác thiếu dữ liệu cho chính những bài người dùng chưa biết. Thứ ba, sở thích thay đổi theo
thời gian và theo từng phiên nghe, nên gợi ý cần phản ánh cả lịch sử dài hạn lẫn ngữ cảnh hiện tại.

Nhóm sử dụng bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM, gồm lịch sử nghe của 814 người dùng trong giai đoạn
2005–2009. Trên bộ dữ liệu này, một nghiên cứu gần đây dùng mô hình ngôn ngữ lớn đa phương thức để dự đoán bài
nghe tiếp theo trong phiên (arXiv:2606.00125); kết quả của nghiên cứu đó được dùng làm một mốc so sánh.

### 1.2 Bài toán

Cho một người dùng tại thời điểm bắt đầu hoặc giữa một phiên nghe, hệ thống trả về danh sách 10 bài người dùng
chưa từng nghe, xếp theo khả năng người dùng sẽ nghe trong phiên đó. Danh sách được cập nhật sau mỗi bài người
dùng nghe. Người dùng mới chưa có lịch sử được gợi ý từ vài nghệ sĩ hoặc bài họ tự chọn.

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng gồm bài, nghệ sĩ, thời điểm; các bài đã nghe trong phiên hiện tại; hoặc các nghệ sĩ, bài do người dùng mới chọn |
| Đầu ra | 10 bài người dùng chưa nghe, đã xếp hạng, mỗi bài kèm lý do gợi ý |

**Ràng buộc.**

- Chỉ dùng phản hồi ngầm.
- Chỉ dùng dữ liệu quá khứ để dự đoán tương lai; dữ liệu được chia theo thời gian.
- Ứng viên là toàn bộ kho 382.727 bài, trừ các bài người dùng đã nghe; không loại bài ít người nghe.
- Mỗi yêu cầu gợi ý được trả lời dưới 0,1 giây để có thể cập nhật sau từng bài.

### 1.3 Phạm vi và đóng góp

- Phân tích dữ liệu, các hạn chế và bias của dữ liệu, và các nguồn tín hiệu có thể khai thác cho lọc cộng tác:
  dữ liệu mới, nghệ sĩ, phiên, thứ tự nghe, độ mới, giờ nghe, nội dung, thể loại (chương 2).
- Một mô hình lai có trọng số gồm Implicit ALS với time-decay và ngữ cảnh khung giờ, ưa thích nghệ sĩ, ItemKNN
  theo phiên, xích Markov bậc 1, nghệ sĩ tương tự và thể loại từ Deezer, huấn luyện lại với dữ liệu mới
  (chương 3).
- Đánh giá offline theo ba kịch bản, so sánh với các baseline và với kết quả của nghiên cứu nêu trên; đánh giá
  online với người dùng thực (chương 4).
- Một ứng dụng web gợi ý theo thời gian thực với ba chế độ chính xác, cân bằng và khám phá (chương 5).

## 2. Dữ liệu

Dữ liệu là bộ MMMR-Data-LLM, xây dựng từ LastFM-1K; mọi thống kê trong chương tính trên toàn bộ dữ liệu.

### 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định **10 lượt mỗi phiên**, hai phiên cách nhau > 20 phút |
| Lượt là nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu người dùng/nghệ sĩ/tên bài; dòng trùng | 0; 0 |

Một bài được định danh bằng cặp nghệ sĩ, tên bài đã chuẩn hóa; không dùng `track_id` vì 1.014 khóa có nhiều
id, `track_index` và `completion_ratio` vì thiếu 24,97% và 32,36%.

![Lượt nghe theo tháng và hai mốc chia train, validation, kiểm tra (mục 4.1)](statistics/fig/monthly.png)

### 2.2 Phân bố và long tail

![Phân bố số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- **39,7% số bài chỉ có 1 người nghe**; người dùng ít hoạt động nhất vẫn nghe 157 bài.
- Hệ số Gini theo lượt nghe trên mỗi bài là 0,64; top 10% bài chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ nghe 1 lần, nên Implicit ALS dùng độ tin cậy `1 + α·log(1 + số lần)`.

![Long tail](statistics/cf/long_tail.png)

### 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án "bài mới" trong tập kiểm tra theo số người đã nghe bài đó trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; phiên có bài mới có trung vị 3 bài mới.
- Chỉ 4,45% bài đáp án thuộc top-1.000 bài của train, nên MostPop yếu.
- **64,4% bài đáp án thuộc nghệ sĩ người dùng đã nghe** (mục 2.5).
- Sở thích thay đổi theo thời gian: Jaccard giữa tập nghệ sĩ mỗi người dùng nghe trong train và trong tập
  kiểm tra có trung vị 0,157.
- Chỉ giữ bài có ≥ 5 người nghe thì còn 48% đáp án gợi ý được, nên tập ứng viên là toàn kho.

### 2.4 Hạn chế và bias của dữ liệu

- **Tập trung vào bài phổ biến (popularity bias):** 10% số bài chiếm 54,4% lượt nghe; Gini 0,64; 39,7% số bài chỉ có 1 người nghe, 90,4% dưới 10 người.
- **Không có phản hồi âm và nhật ký hiển thị (exposure bias):** chỉ ghi bài đã nghe, nên bài chưa nghe có thể là chưa được thấy hoặc không được thích.
- **Nghe theo thứ tự album (position bias):** 51,7% cặp lượt liền nhau cùng nghệ sĩ; bài kế tiếp phổ biến nhất chiếm trung bình 35,7% lượt chuyển tiếp của các bài có ≥ 20 lượt; chuyển tiếp nhiều nhất, *Radiohead — Nude* → *Radiohead — Weird Fishes/Arpeggi* (426 lần), đúng thứ tự album.
- **Phiên cắt cố định:** mọi phiên đúng 10 lượt, không phải độ dài thật.
- **Nghe lại chiếm đa số:** 59,6% lượt nghe.
- **Vòng phản hồi (feedback loop):** dữ liệu được thu khi Last.fm đã có radio và gợi ý riêng, nên một phần lượt nghe đến từ hệ gợi ý cũ.
- **Mức độ hoạt động lệch:** 10% người dùng chiếm 32,2% lượt nghe, 50% ít nghe nhất chỉ 17,1%.
- **Dữ liệu cũ và nhỏ:** 814 người dùng; nhật ký 2005–2009, 82% lượt nghe trong 2006–2008, không có bài phát hành sau đó.

### 2.5 Phân tích tín hiệu cho lọc cộng tác

Mỗi nguồn dữ liệu được kiểm tra bằng một số đo cho biết nguồn đó có mang tín hiệu hay không, chỉ dùng train trước 08/06/2008 và truy vấn validation (A: 596, B: 595), không dùng đáp án của tập kiểm tra.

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

Tín hiệu mạnh nhất là nghệ sĩ người dùng đã nghe và ngữ cảnh phiên hiện tại: phần lớn bài mới thuộc nghệ sĩ quen, và ba bài đầu phiên báo trước bài tiếp theo tốt hơn nhiều so với các phiên trước, nên kịch bản B dễ hơn A. Thứ tự nghe lặp lại theo album hoặc playlist làm xích Markov mạnh ở kịch bản C. Nội dung bài hát chủ yếu phủ bài phổ biến, nơi CF đã đủ dữ liệu, và có rủi ro rò rỉ nên không được dùng. Mỗi nguồn có tín hiệu ứng với một thành phần trong chương 3, đóng góp của từng thành phần ở mục 4.3; số đo chi tiết ở Phụ lục C.

## 3. Phương pháp

### 3.1 Tổng quan

Mô hình của nhóm là một **mô hình lai có trọng số** gồm các thành phần sau.

| Phương pháp | Vấn đề giải quyết | Nguồn dữ liệu | Bài giảng |
| --- | --- | --- | --- |
| Implicit ALS với time-decay và lọc trước theo khung giờ | Chỉ có phản hồi ngầm; gu đổi theo thời gian và theo giờ trong ngày | Lịch sử nghe, D4, D5 | L2–L4 |
| Ưa thích nghệ sĩ | Bài đúng phần lớn thuộc nghệ sĩ quen, kể cả bài chưa có dữ liệu học | D2 | L4 |
| Vector phiên, ItemKNN theo phiên, xích Markov bậc 1 | Gợi ý đổi ngay sau mỗi bài | D3 | L6 |
| Huấn luyện lại với dữ liệu mới | Bài, người dùng xuất hiện sau mốc học | D1 | L2–L3 |
| Nghệ sĩ tương tự, thể loại (mục 3.7) | Người dùng mới | D7 | L4, L7 |
| Lai ghép có trọng số | Kết hợp các thành phần trên | Tất cả | L7 |

Mỗi thành phần chỉ được giữ khi có tín hiệu trong dữ liệu (mục 2.5) và làm tăng NDCG@10 trên validation
(Phụ lục A).

### 3.2 Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS (Hu, Koren & Volinsky, 2008) phân tích ma trận người dùng × bài thành vector người dùng *u* và
vector bài *v_i*, với độ tin cậy `c_ui = 1 + α·log(1 + r_ui)`, *r_ui* là số lượt nghe có time-decay.
**Time-decay (D4)** nhân trọng số `exp(−tuổi/τ)` cho mỗi lượt nghe khi học ALS, để lượt nghe gần đây có ảnh
hưởng lớn hơn. **Fold-in** tính vector người dùng từ một danh sách lượt nghe mà giữ nguyên vector bài, dùng cho
vector phiên, vector khung giờ và người dùng mới. **Lọc trước theo ngữ cảnh (D5):** *u_khung* là fold-in của các
lượt nghe cũ cùng khung 6 giờ và cùng loại ngày với thời điểm gợi ý; *u_khung* được trộn vào vector người dùng
ở mục 3.4. ALS góp điểm `z(u_t·v_i)`, chuẩn hóa z theo từng truy vấn, và không chấm được bài chưa có trong dữ
liệu học.

### 3.3 Ưa thích nghệ sĩ

**Ưa thích nghệ sĩ (D2)** là hồ sơ người dùng ở mức nghệ sĩ, gộp phân bố nghệ sĩ *P* của ba cửa sổ thời gian:

```
aff(a) = P_lịch sử(a) + w_gần·P_N phiên trước(a) + w_phiên·P_phiên hiện tại(a)
```

Thành phần này chấm được cả bài chưa có dữ liệu học của nghệ sĩ quen.

### 3.4 Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài đã nghe trong phiên hiện tại và N phiên trước đó (D3).

- **Vector phiên (D3a):** `u_t = (1−γ)·[(1−λ)·u + λ·u_phiên] + γ·u_khung`, *u_phiên* là fold-in của ngữ cảnh phiên.
- **ItemKNN theo phiên (D3b)** (Hidasi et al., 2016; Ludewig & Jannach, 2018): `knn(i) = Σ_j sim(j, i)` trên
  các bài *j* của ngữ cảnh phiên; *sim* là cosine đồng xuất hiện trong phiên học, giữ 100 láng giềng mỗi bài.
- **Xích Markov bậc 1 (D3c)** (Rendle et al., 2010): *T[j, i]* là số lần bài *i* được nghe ngay sau bài *j*
  trong phiên học, nắm được thứ tự bài trong album.

### 3.5 Huấn luyện lại với dữ liệu mới

**D1:** ALS, ItemKNN và Markov được học lại trên train cùng validation, giữ tham số đã chọn, trước khi chấm tập
kiểm tra (mục 4.3).

### 3.6 Lai ghép có trọng số

```
điểm(u, i) = w_ALS·z(u_t·v_i) + w_ns·log(aff(nghệ sĩ(i)) + ε) + w_knn·knn(i)
           + w_mk·log(1 + T[bài vừa nghe, i]) + w_lặp·log(1 + n_ui) + w_pop·log(1 + pop(i))
```

*n_ui* là số lần người dùng đã nghe bài *i*, chỉ dùng ở kịch bản C; *pop(i)* là số lượt nghe trong dữ liệu học.
Theo bài giảng L7 (Burke, 2002), mô hình dùng ba kiểu lai:

1. **Lai song song có trọng số:** trọng số chung cho mọi người dùng, chọn bằng tìm kiếm lưới trên validation
   (Phụ lục A, B). Phần lớn độ chính xác đến từ ưa thích nghệ sĩ và các thành phần phiên, không phải ALS
   (mục 4.3).
2. **Lai chuyển dịch:** bộ trọng số A khi phiên chưa có bài nào, bộ B từ bài đầu tiên (mục 4.4).
3. **Lai kết hợp ở giao diện:** chế độ cân bằng và khám phá dành chỗ cuối danh sách cho nghệ sĩ mới (mục 5.4).

### 3.7 Nghệ sĩ tương tự và thể loại

Thành phần nghệ sĩ ở mục 3.3 có dạng `art_w · log(aff(a) + 10⁻⁵)`, nên nghệ sĩ người dùng chưa nghe bị phạt rất nặng: top-10 gần như chỉ gồm nghệ sĩ quen, còn người dùng mới chỉ nhận bài của đúng 2–3 nghệ sĩ đã chọn. Hai nguồn tri thức nội dung (L4) lấy từ Deezer API được thêm vào tổng có trọng số:

- **Nghệ sĩ tương tự (β):** `aff′ = aff + β · aff·S`, với `S[a, b] = 1 − (hạng − 1)/20` theo 20 nghệ sĩ "related" của Deezer, đối xứng hóa bằng max; nghệ sĩ chưa nghe nhưng giống nghệ sĩ người dùng nghe nhiều được nâng điểm. `art_eps` thay hằng số 10⁻⁵ và quy định mức phạt nghệ sĩ hoàn toàn lạ.
- **Hồ sơ thể loại (gen_w):** `gen_w · cos(aff·G, G[a])`, với G là 20 thể loại gốc của Deezer theo album (biến thể *coarse*) hoặc ghép thêm genre/tag trong metadata của bộ dữ liệu (*fine*).
- **Trọng số bài được chọn (w_song)** so với bài nổi bật của nghệ sĩ được chọn, chỉ dùng cho người mới.

Khi β = gen_w = 0 và `art_eps` = 10⁻⁵, hai thành phần này không tác động. Chỉ tên nghệ sĩ được gửi tới Deezer; 95,9% trong 16.145 nghệ sĩ nhiều người nghe của kho khớp được với Deezer. Mỗi tình huống có một bộ tham số riêng, chọn trên validation (mục 4.1):

| Tình huống | β | gen_w | art_eps |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| B — giữa phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| Acold — người mới, đầu phiên | 4 | 0,5 (fine) | 10⁻³ |
| Bcold — người mới, giữa phiên | 0,25 | 0,5 (coarse) | 10⁻⁵ |
| C — bài kế tiếp | 0 | 4 (coarse) | 10⁻⁵ |

Với người dùng có lịch sử, validation chọn β = 0: lịch sử và phiên đã đủ xác định nghệ sĩ ưa thích. Các trọng số của những thành phần ở mục 3.2–3.5 được chọn lại đồng thời với tham số mới.

## 4. Thực nghiệm

### 4.1 Thiết lập thực nghiệm

Ba kịch bản được báo cáo tách riêng; trong mỗi kịch bản, mọi mô hình dùng cùng truy vấn, đáp án và danh sách ứng viên.

| Kịch bản | Thời điểm gợi ý | Đáp án | Danh sách ứng viên | Độ đo |
| --- | --- | --- | --- | --- |
| **A — đầu phiên** | Khi người dùng mở phiên mới | Các bài trong phiên mà người dùng chưa từng nghe | Toàn kho 382.727 bài trừ bài đã nghe | Recall@10, NDCG@10 |
| **B — giữa phiên** | Sau 3 lượt đầu phiên | Các bài chưa từng nghe ở lượt 4–10 | Như A | Như A |
| **C — protocol bài báo** | Trước một lượt trong phiên | Bài kế tiếp, có thể là bài đã nghe | Top-50K bài phổ biến hoặc toàn kho | Recall@K, NDCG@K, K ∈ {5, 10, 20} |

**Chia dữ liệu.** Các phiên được xếp theo thời điểm bắt đầu và gán trọn vào một phần theo hai mốc chung
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train gồm 294.971 phiên kết thúc trước T1, validation
63.194 phiên giữa hai mốc, tập kiểm tra 63.210 phiên bắt đầu từ T2; 21 phiên vắt qua mốc bị loại. Tham số
được chọn riêng cho từng kịch bản theo NDCG@10 trên validation, với mô hình học trên train (Phụ lục A). Sau khi
cố định tham số, mô hình học lại trên train + validation và chấm tập kiểm tra đúng một lần.

**Truy vấn và ứng viên.** Mỗi người dùng có lịch sử cho một truy vấn ở A và một ở B: phiên đầu tiên của họ
trong đoạn đánh giá có ít nhất một đáp án (Phụ lục D.1). Mọi mô hình xếp hạng toàn bộ 382.727 bài của kho trừ
các bài người dùng đã nghe. Mỗi truy vấn chỉ có vài đáp án giữa hàng trăm nghìn ứng viên nên NDCG@10 có giá
trị tuyệt đối nhỏ; các con số chỉ nên so sánh giữa các mô hình trong cùng kịch bản.

**Độ đo.** Recall@10 và NDCG@10 tính trên từng truy vấn rồi lấy trung bình, IDCG tính trên toàn bộ đáp án;
HitRate@10, MRR@10 và catalog coverage là độ đo phụ. KTC 95% được ước lượng bằng bootstrap theo người dùng.

**Chống rò rỉ dữ liệu.** Ma trận ALS, độ phổ biến, đồng xuất hiện, chuyển tiếp Markov và giờ địa phương chỉ
tính từ dữ liệu học trước mốc của chế độ tương ứng, còn lịch sử của truy vấn chỉ gồm lượt nghe trước thời điểm
gợi ý. Các quy tắc này được kiểm tra bằng kiểm thử tự động (Phụ lục B, D.2).

**Kịch bản C** tái hiện protocol của Kandagatla et al. (arXiv:2606.00125) để so sánh với Bảng 5 của bài báo
trên cùng dữ liệu và cùng độ đo: mốc kiểm tra là phân vị 90% thời điểm lượt nghe (26/01/2009), validation gồm
81 người dùng chọn ngẫu nhiên. Bài báo không nêu vị trí cần đoán và tập ứng viên, nên phương án chính là đoán
lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất, kèm phương án toàn kho và đoán mọi vị trí (Phụ lục D.3).
Top-50K được tính từ dữ liệu học thay vì toàn bộ nhật ký để tránh rò rỉ; cùng với khác biệt nhỏ về số người
dùng, so sánh với Bảng 5 vì vậy là gần đúng chứ không phải tái hiện chính xác.

**Người dùng mới và bước chọn tham số cuối.** Acold và Bcold dùng đúng truy vấn và đáp án của A và B nhưng ẩn toàn bộ lịch sử, thay bằng biểu mẫu của người mới: 3 nghệ sĩ và 3 bài nghe nhiều nhất trong lịch sử đã ẩn; vector ALS được fold-in từ các lựa chọn này như trong ứng dụng. Bước cuối chọn tham số của nghệ sĩ tương tự và thể loại cùng các trọng số khác cho mỗi tình huống, chỉ trên validation, theo hai giai đoạn: lưới β × gen_w × biến thể thể loại, rồi art_eps × art_w × w_song; sau đó nhân ×{0,5; 1; 2} các trọng số còn lại quanh điểm tốt nhất. Số cấu hình đã thử: A 140, B 167, Acold 644, Bcold 887, C 171. Độ vững của mô phỏng người mới được kiểm tra với 12 cách điền biểu mẫu khác trên validation.

### 4.2 So sánh với baseline

Mô hình lai được so với năm baseline học trên cùng dữ liệu: MostPop, BPR, Implicit ALS với tham số tốt nhất (ALS gốc), xích Markov bậc 1 và ItemKNN theo phiên. Mọi mô hình học trên train + validation và được chấm một lần trên tập kiểm tra. Điểm của A và B không so sánh trực tiếp với nhau vì ở B mô hình đã biết 3 lượt đầu phiên. Mỗi kịch bản có 646 truy vấn.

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

**Kịch bản B.** NDCG@10 của mô hình lai gấp 2,4 lần baseline mạnh nhất và KTC 95% của nó không chồng lên KTC của baseline nào: kết hợp ưa thích nghệ sĩ với ItemKNN theo phiên và xích Markov cải thiện rõ so với hai phương pháp này dùng riêng.

**Kịch bản A.** Mô hình lai đứng đầu theo NDCG@10, Recall@10 và HitRate@10 nhưng chỉ hơn ItemKNN theo phiên 0,0022 NDCG@10, và hai KTC 95% chồng lên nhau. Kết quả theo từng truy vấn không được lưu nên không có kiểm định cặp; mức tăng so với baseline mạnh nhất ở A vì vậy chưa được khẳng định. So với ALS gốc, KTC của mô hình lai tách hẳn ở cả A và B.

**ALS gốc yếu** vì Implicit ALS mô hình hóa sở thích dài hạn và ưu tiên bài gần với lịch sử nghe, trong khi đáp án ở A và B là bài người dùng chưa từng nghe, phải tìm trong toàn kho. Tín hiệu ngắn hạn của phiên dự đoán bài kế tiếp tốt hơn; ItemKNN theo phiên vượt phân rã ma trận phù hợp với Ludewig và Jannach (2018), nơi các phương pháp láng giềng đơn giản thường ngang hoặc hơn mô hình phức tạp trong gợi ý theo phiên.

#### Kịch bản C: so với bài báo

Hình dưới so kết quả trên tập kiểm tra ở phương án chính, đoán lượt cuối phiên (42.130 truy vấn), với kết quả fine-tune tốt nhất của bài báo (LLaMA-2-13B, Bảng 5).

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

Trên Top-50K, mô hình lai cao hơn bài báo theo NDCG@10 nhưng thấp hơn theo Recall@10, một phần vì đáp án nằm ngoài Top-50K luôn bị tính là trượt; trên toàn kho, mô hình lai cao hơn ở cả hai độ đo. Riêng xích Markov bậc 1 đã đạt NDCG@10 0,174 trên Top-50K, cao hơn 0,158 của bài báo: lợi thế ở C phần lớn đến từ tín hiệu tuần tự trong dữ liệu, khi người dùng Last.fm thường nghe album hoặc playlist theo thứ tự. Audio và lời bài hát mô tả độ giống nhau giữa các bài chứ không mô tả thứ tự; chính bài báo ghi nhận nội dung chỉ nâng NDCG@10 fine-tune từ 0,155 lên 0,158, và bài báo không so với baseline tuần tự đơn giản.

### 4.3 Đóng góp của từng thành phần

Các thành phần được thêm lần lượt vào Implicit ALS; mỗi bước giữ trọng số có NDCG@10 validation cao nhất, và vì giá trị 0 đứng đầu lưới, thành phần không có ích tự tắt. Bước cuối tinh chỉnh đồng thời các trọng số chính (Phụ lục A.4).

![Đóng góp của từng thành phần](results/figures/ablation_AB.png)

Ở A và B, ưa thích nghệ sĩ cho bước tăng lớn nhất, tiếp theo là ItemKNN theo phiên; time-decay và vector phiên gần nhất giúp vừa phải, khung giờ gần như không thay đổi kết quả; ghép nghệ sĩ trực tiếp vào ALS, CF nghệ sĩ và trừ điểm phổ biến đều bị tắt. Ở C, xích Markov bậc 1 là thành phần chính, còn ALS và ưa thích nghệ sĩ không có trong bộ tham số cuối.

**Nghệ sĩ tương tự và thể loại** được thêm ở bước cuối, khi chọn lại đồng thời mọi trọng số trên validation (mục 4.1). So với bộ trọng số trước bước này, trên tập kiểm tra: ở A và B validation chọn trọng số của hai thành phần bằng 0; NDCG@10 ở A gần như không đổi, −0,0001 [−0,0008; 0,0005], còn ở B tăng +0,0064 [0,0027; 0,0104] nhờ hạ trọng số xích Markov từ 1 xuống 0,5. Ở C, thể loại được chọn với trọng số 4 và NDCG@10 tăng +0,0026 [0,0021; 0,0031] trên Top-50K, +0,0077 [0,0069; 0,0085] trên toàn kho; KTC lấy mẫu theo truy vấn nên có thể hẹp hơn thực tế. Hai thành phần này có ích chủ yếu cho người dùng mới (mục 4.6).

Học lại trên train + validation, với bộ trọng số trước bước cuối, nâng NDCG@10 trên tập kiểm tra từ 0,0166 lên 0,0200 ở A và từ 0,1699 lên 0,2174 ở B; một phần mức tăng đến từ 66 người dùng có thêm dữ liệu học, làm số truy vấn tăng từ 580 lên 646.

### 4.4 Cập nhật gợi ý trong phiên

Ứng dụng dùng tham số của kịch bản A khi phiên chưa có bài nào và tham số của B từ bài đầu tiên, không huấn luyện lại. Trên tập validation, với k = 0…5 bài đã nghe, đáp án là các bài mới ở vị trí k+1…10 (516 truy vấn chung cho mọi k).

![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)

Chỉ một bài đầu phiên đã tăng NDCG@10 khoảng 8 lần; các bài sau cải thiện tiếp với mức tăng giảm dần, nên chờ đủ 3 bài mới cập nhật sẽ bỏ lỡ phần lớn cải thiện. Giữ tham số A giữa phiên gần như không tận dụng được phiên.

Tinh chỉnh tham số riêng cho k = 1, 2, 5 chỉ tăng NDCG@10 tối đa 1,5%, là cận trên lạc quan vì chọn trên chính các truy vấn này; KTC 95% bootstrap cặp chỉ loại trừ 0 ở k = 2, và mỗi k ưu tiên một tham số khác nhau. Vì vậy ứng dụng giữ một bộ tham số B cho mọi k ≥ 1.

### 4.5 Long tail và popularity bias

Ở B, 20,4% đáp án là bài có không quá 1 người nghe trong dữ liệu học. Hình dưới đo trên tập kiểm tra với bộ trọng số trước bước cuối của mục 4.3.

![Long tail](results/figures/longtail_AB.png)

ALS gốc chỉ trúng bài có từ 10 người nghe trở lên. Mô hình lai trúng cả bài có 1–9 người nghe và một phần bài chưa ai nghe nhờ chấm điểm qua nghệ sĩ, với catalog coverage gần gấp đôi ALS gốc (mục 4.2). Trừ điểm bài phổ biến không cải thiện NDCG@10 validation ở A và B nên không được dùng.

**Hiệu chỉnh popularity bias của metric.** Recall tự chuẩn hóa SNIPS (Yang et al., 2018) gán cho mỗi đáp án trọng số 1/pᵢ với pᵢ ∝ (số người nghe + 1)^γ; γ = 0 là Recall thường, γ = 1 thưởng mạnh cho bài ít người nghe. Do dữ liệu không có nhật ký hiển thị, pᵢ chỉ được xấp xỉ theo độ phổ biến.

![Recall@10 hiệu chỉnh IPS](results/figures/l8_ips_bias.png)

Thứ hạng các mô hình không đổi khi γ tăng, nên vị trí dẫn đầu của mô hình lai của nhóm không đến từ popularity bias của metric. ALS gốc giảm mạnh nhất (−28% ở A, −45% ở B) vì số ít bài nó trúng chủ yếu là bài phổ biến; mô hình lai của nhóm giảm −16% và −9%.

**Hai mặt của bias.**

1. **Quy luật nghe thật nên được học.** Nghe theo album là hành vi thật; đoán đúng bài kế tiếp giữa phiên có ích cho người nghe và là nguồn chính của kết quả ở kịch bản B và C.
2. **Metric offline thưởng cho việc tái hiện bias**, nên điểm cao chưa chắc là lợi ích tương ứng cho người dùng; vì vậy kết quả được tách theo độ phổ biến của bài và theo nghệ sĩ quen hay mới.
3. **Cái giá là bong bóng nghệ sĩ quen.** Trên tập kiểm tra, 100% gợi ý của mô hình lai của nhóm thuộc nghệ sĩ người dùng đã nghe, trong khi 36% (A) và 25% (B) đáp án là nghệ sĩ mới; bài long tail chiếm 41% và 47% gợi ý, so với 58% và 57% đáp án. Nguyên nhân là thành phần ưa thích nghệ sĩ có trọng số lớn (art_w = 4) trên log(aff + 10⁻⁵), trừ khoảng 46 điểm cho bài của nghệ sĩ chưa nghe. Mô hình chính được giữ nguyên; chế độ khám phá (mục 5.4) và thử nghiệm với người dùng (mục 4.7) xử lý cái giá này.

### 4.6 Người dùng mới

Người dùng mới chỉ có biểu mẫu nên nghệ sĩ tương tự và thể loại có vai trò lớn nhất ở đây. Bảng so mô hình chính với mô hình trước bước chọn tham số cuối, khi chưa có hai thành phần này (mục 4.3), NDCG@10 trên tập kiểm tra, 646 truy vấn mỗi tình huống; hiệu tính trên cùng truy vấn, KTC 95% bootstrap theo truy vấn. Hai cột cuối ghi giá trị trước → sau bước cuối.

| Tình huống | Trước bước cuối | Mô hình chính | Hiệu [KTC 95%] | Nghệ sĩ khác nhau trong top-10 | Bài của nghệ sĩ chưa biết |
| --- | --- | --- | --- | --- | --- |
| Acold — người mới, đầu phiên | 0,0035 | 0,0049 | 0,0015 [−0,0016; 0,0057] | 1,95 → 3,66 | 0% → 56% |
| Bcold — người mới, giữa phiên | 0,2169 | 0,2223 | 0,0055 [0,0014; 0,0096] | 1,48 → 1,50 | 0% → 1% |

- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa ở cả validation và tập kiểm tra; mô hình chính cao hơn ở 12/12 cách điền biểu mẫu trên validation.
- *Acold:* độ chính xác tăng không có ý nghĩa vì chỉ khoảng 1% truy vấn có bài trúng, nhưng khoảng một nửa số bài gợi ý thuộc nghệ sĩ người dùng chưa chọn, và mô hình chính trúng bài của nghệ sĩ mới ở 8 truy vấn so với 0 trước bước cuối (kiểm định dấu, p ≈ 0,008): bằng chứng offline trực tiếp rằng nghệ sĩ tương tự tìm ra nghệ sĩ mới đúng gu. Mô hình chính cao hơn ở 8/12 cách điền biểu mẫu: cao hơn khi biểu mẫu chứa nghệ sĩ nghe nhiều nhất như người dùng thực, ngang nhau khi chọn ngẫu nhiên.

Theo số bài đã nghe trong phiên, chỉ sau một bài gợi ý cho người mới đã gần bằng người có lịch sử: dữ liệu phiên quan trọng hơn lịch sử dài. Khó khăn thực sự nằm ở lúc chưa nghe bài nào, là trường hợp biểu mẫu, nghệ sĩ tương tự và thể loại nhắm tới.

![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)

### 4.7 Thử nghiệm với người dùng

**Người thử và quy trình.** Sinh viên 18–30 tuổi, không gồm thành viên nhóm, chọn 3 nghệ sĩ và 3 bài yêu thích ở biểu mẫu. Mỗi vòng, người thử chấm đủ 10 bài bằng thích (♥) hoặc không thích (⊘), nghe thử 30 giây bài chưa biết, rồi bấm **+** đưa một bài vào phiên để nhận danh sách mới; mục tiêu 10 vòng, tối thiểu 5, cuối cùng là phiếu hài lòng 4 câu.

**Danh sách trộn 5 + 2 + 3**, xáo ngẫu nhiên, không lộ nguồn, không lặp bài: 5 bài đầu của mô hình chính từ kho 2005–2009; 2 bài kho cũ của nghệ sĩ người thử chưa biết, chọn theo nghệ sĩ tương tự và thể loại (mục 3.7); 3 bài kho mới phát hành từ 2010 (mục 5.5). Ba nguồn được so sánh trong cùng người thử vì A/B testing hai nhóm thiếu lực với mẫu nhỏ (Phụ lục E).

**Giả thuyết H1**, chốt trước khi thu dữ liệu: ở những người thử có ít nhất 1 nghệ sĩ kho cũ trong lựa chọn ở biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới; kiểm định hai phía, α = 0,05.

| Kết quả H1 | Diễn giải |
| --- | --- |
| p < 0,05, mô hình chính cao hơn | Offline phản ánh đúng; khám phá có cái giá thật, mặc định nên ưu tiên độ chính xác |
| p < 0,05, nghệ sĩ mới cao hơn | Offline đánh giá thấp khám phá (exposure bias) |
| p ≥ 0,05 và cả KTC 95% trong ±10 điểm % (từ 8 người) | Khác biệt nếu có là nhỏ; ủng hộ chế độ cân bằng 7 + 3 |
| Còn lại | Chưa đủ bằng chứng; **không** kết luận "không khác nhau" |

**Phân tích.** Hiệu tỷ lệ giữa hai nguồn tính trong từng người thử rồi lấy trung bình; kiểm định hoán vị dấu, KTC 95% bootstrap theo người thử. Tập con kiểm tra độ vững (a)–(c) và phân tích mô tả M1–M7 ở Phụ lục E.

**H1: chưa đủ bằng chứng.** Trên dữ liệu chốt lúc 21:20 ngày 08/12, ở 18 người thử có nghệ sĩ trong kho cũ, nghệ sĩ mới − mô hình chính = −6,5 điểm % (KTC 95% −18,8 … 5,8; p = 0,320); mô hình chính cao hơn ở 9 người, nghệ sĩ mới ở 5. Nếu nghệ sĩ mới được ưa thích hơn thì mức chênh không quá khoảng 5,8 điểm, nhưng chưa thể khẳng định mô hình chính tốt hơn; không tập con độ vững nào ngược chiều có ý nghĩa (danh sách đầu: chưa đủ bằng chứng, bài nghe thử được: chưa đủ bằng chứng, mọi người thử: khác biệt nhỏ; Phụ lục E).

![Tỷ lệ ♥ theo phần của danh sách và nhóm người thử](results/figures/online_like_by_group.png)

**Độ hài lòng (M7)** vừa phải: trung bình 3,41/5 cho câu hài lòng chung và 3,56/5 cho câu tìm được bài hoặc nghệ sĩ mới mình thích (32 người); người ♥ nhiều hơn thì hài lòng hơn (Spearman ρ = 0,52, p = 0,002), nên tỷ lệ ♥ là thước đo hợp lý cho trải nghiệm.

- **Khoảng cách với bài hiện nay chủ yếu do độ cũ của dữ liệu.** Ở người không có nghệ sĩ nào trong kho cũ, bài kho mới được ♥ hơn mô hình chính 34,8 điểm (22 người, p < 0,001); ở người có nghệ sĩ trong kho cũ chỉ hơn 9,0 điểm (p = 0,193), chưa rõ chiều. Đây là cold-start do dữ liệu, không do mô hình.
- **♥ phản ánh việc nhận ra bài nhiều hơn khám phá.** Trong kho mới, nghệ sĩ người thử đã biết được ♥ hơn nghệ sĩ chưa biết 15,7 điểm (p = 0,040); trung vị mỗi lượt nghe chỉ 3,5 giây. Giá trị của khám phá cần được đo dài hạn hơn, qua tỷ lệ quay lại và nghe hết bài.
- **Ý nghĩa đối với hệ thống:** kết quả online không mâu thuẫn với offline. Ở người có gu nằm trong kho, không có dấu hiệu mô hình chính kém hơn nghệ sĩ mới; giới hạn lớn nhất là kho dữ liệu 2005–2009 và cỡ mẫu nhỏ, nên đây là chỉ dấu, chưa phải kết luận chắc chắn.

## 5. Hệ thống thử nghiệm

### 5.1 Kiến trúc

```
[Ứng dụng web]  --HTTP/JSON-->  [API Python]
                                  ├─ Máy chủ HTTP (thư viện chuẩn Python)
                                  ├─ Bộ gợi ý (mô hình đã học sẵn)
                                  └─ Kho bài mới + danh sách bài mới phát hành
                                       └── Deezer API: đoạn nghe thử 30 giây khi bấm ▶
```

Hệ thống chạy trên một máy tính. Ứng dụng web gửi các bài người dùng đã chọn và đã nghe, API trả về 10 bài kèm
lý do. Ứng dụng không lưu tệp nhạc; đoạn nghe thử được phát trực tiếp từ máy chủ Deezer.

### 5.2 Chức năng và cách sử dụng

**Cách sử dụng từ phía người dùng.**

1. **Mở ứng dụng và chọn gu:** chọn nghệ sĩ yêu thích bằng ô tìm, không cần gõ dấu, hoặc từ lưới nghệ sĩ phổ
   biến; sau đó chọn bài yêu thích trong các bài nổi bật của nghệ sĩ đã chọn hoặc tìm bài bất kỳ.
2. **Nhận gợi ý đầu phiên:** 10 bài người dùng chưa nghe, mỗi bài kèm lý do; bài của nghệ sĩ người dùng chưa
   biết có nhãn "Nghệ sĩ mới".
3. **Phản hồi trên từng bài:** ▶ nghe thử 30 giây, hoặc mở đường dẫn YouTube khi Deezer không có đoạn nghe thử;
   ♥ / ⊘ để chấm bài, bài bị ⊘ không được gợi ý lại; **+** để đưa bài vào "Phiên đang nghe".
4. **Gợi ý cập nhật theo phiên:** sau mỗi bài được đưa vào phiên, danh sách 10 bài được tính lại ngay và lý do
   chuyển sang các bài vừa nghe trong phiên. Ô tìm bài đưa được bài bất kỳ vào phiên; nút "Bắt đầu phiên mới"
   xoá phiên.
5. **Đổi chế độ:** công tắc Chính xác / Cân bằng / Khám phá dành lần lượt 0, 3 và 8 chỗ cuối danh sách cho
   nghệ sĩ người dùng chưa biết; mặc định là Cân bằng (mục 5.4).
6. **Khối "Bài mới phát hành":** 5 bài phát hành gần đây từ kho mới, nằm dưới danh sách chính, cập nhật sau mỗi
   bài, có cùng các nút ▶, ♥ / ⊘, + (mục 5.5).

Phản hồi ♥ / ⊘, sự kiện nghe và mọi danh sách đã hiển thị được ghi vào nhật ký; chế độ thử nghiệm với người
dùng được mô tả ở mục 4.7.

**Gợi ý trực tuyến.** API dùng đúng công thức chấm điểm của mục 3.6.

- **Không huấn luyện lại:** mô hình được học một lần trên toàn bộ nhật ký, khoảng 30 giây; khi người dùng nghe
  thêm bài, chỉ vector người dùng được cập nhật bằng fold-in. Thời gian trả lời 0,03–0,08 giây.
- **Kiểm tra tương đương:** trên 40 truy vấn validation cho mỗi trường hợp A, B, Acold, Bcold, có và không có nghệ sĩ tương tự và thể loại,
  top-10 của API trùng hoàn toàn với bộ đánh giá offline; chênh lệch điểm ≤ 7,6·10⁻⁶.
- **Tham số:** bộ A khi phiên rỗng, bộ B từ bài đầu tiên, Acold / Bcold cho người dùng mới; phiên là 9 bài gần
  nhất.
- **Người dùng mới:** bài đã chọn lặp `w_song` lần cùng 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch
  sử giả, được fold-in vào ALS.
- **Lý do gợi ý** lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ Markov: "thường được nghe ngay sau *X*, n
  lần"; nghệ sĩ: "bạn đã nghe n lượt của *X*"; ALS: "người có gu giống bạn hay nghe bài này".

### 5.3 Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```

### 5.4 Ba chế độ gợi ý

Với người dùng có lịch sử, validation chọn β = 0 nên danh sách chính gần như không có nghệ sĩ mới, còn tăng β thì tốn nhiều độ chính xác: ở A, β = 1 mất 24% NDCG mà chỉ 13% bài thuộc nghệ sĩ mới. Vì vậy ứng dụng dành d vị trí cuối của 10 bài cho nghệ sĩ người dùng chưa biết, mỗi nghệ sĩ 1 bài, xếp theo nghệ sĩ tương tự và thể loại với tham số Acold. Ba chế độ là *mô hình chính* 10 + 0, *cân bằng* 7 + 3 (mặc định) và *khám phá* 2 + 8; NDCG@10 trên validation:

| Tình huống | 10 + 0 | 7 + 3 | 2 + 8 |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0,0241 | 0,0226 | 0,0120 |
| B — giữa phiên, có lịch sử | 0,2197 | 0,2036 | 0,1254 |
| Acold — người mới, đầu phiên | 0,0088 | 0,0083 | 0,0073 |
| Bcold — người mới, giữa phiên | 0,2211 | 0,2074 | 0,1292 |

Mỗi vị trí dành cho nghệ sĩ mới tốn khoảng 2–3% NDCG; chế độ 7 + 3 nâng số nghệ sĩ khác nhau trong top-10 từ khoảng 1,5–2 lên khoảng 4,5. Chọn nghệ sĩ mới theo nghệ sĩ tương tự thay vì theo điểm mô hình chính cho NDCG như nhau nhưng bài ít phổ biến hơn (log độ phổ biến trung bình ở A 3,52 so với 4,59) và giải thích được: "X giống Y, nghệ sĩ bạn đang nghe".

Hình dưới đo trên tập validation khi giữ tối đa m bài của nghệ sĩ quen, các vị trí còn lại là bài tốt nhất của từng nghệ sĩ mới.

![Đường đánh đổi khám phá](results/figures/explore_curve.png)

Ở B, m = 2 vẫn giữ tỷ lệ trúng nghệ sĩ mới cao nhất với 56% NDCG@10 của chế độ chính xác; m = 7 giữ 92%. Vì vậy ứng dụng dành 0, 3 hoặc 8 vị trí cho nghệ sĩ mới. Đánh đổi gần một nửa NDCG chỉ để trúng thêm khoảng 1% truy vấn cho thấy offline gần như không đo được giá trị khám phá do exposure bias, nên cần thử nghiệm với người dùng (mục 4.7).

### 5.5 Kho bài mới và khối bài mới phát hành

Người dùng năm 2026 ít nghe nhạc 2005–2009, nên ứng dụng có thêm **kho bài mới** cho khối gợi ý bài mới phát hành 5 bài và cho 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng (mục 4.7). Kho thu thập từ Deezer, gồm 127.694 bài của 10.716 nghệ sĩ, 98,8% nghe thử được.

| Vùng | Bài | Nghệ sĩ | Phổ biến (head) | Vừa (mid) | Ít người biết (tail) |
| --- | --- | --- | --- | --- | --- |
| Bài mới của nghệ sĩ kho cũ | 30.328 | 1.821 | — | — | — |
| Âu Mỹ | 67.617 | 6.615 | 8.602 | 26.378 | 32.637 |
| K-pop | 10.757 | 1.244 | 900 | 2.201 | 7.656 |
| V-pop | 2.177 | 247 | 235 | 403 | 1.539 |
| Quốc tế (không tiếng Anh) | 16.815 | 789 | 16.807 | 0 | 8 |

- **Nghệ sĩ gần đây:** có phát hành từ 2022 và ra mắt từ 2010; nghệ sĩ rất nổi tiếng ra mắt sớm hơn chỉ được lấy bài từ 2015. Bỏ bản remaster, live, deluxe, tuyển tập.
- **Ba tầng độ nổi tiếng** theo số fan Deezer, ngưỡng riêng cho từng vùng, thấp nhất ở V-pop; tỉ lệ bài 40/35/25% để có cả nghệ sĩ ít người biết.
- **Nhạc không tiếng Anh** gộp thành vùng "quốc tế", tối đa khoảng 10% kho, chỉ lấy tầng phổ biến; ngôn ngữ được nhận diện bằng luật trên tên bài, album và thể loại.
- **Lệch của kho:** độ nổi tiếng trên Deezer lệch về nhạc Pháp, V-pop ít bài do nghệ sĩ Việt ít dùng Deezer. Kho mới không vào số liệu offline.

Bài kho mới chưa có lượt nghe nào, tức cold-start phía bài, nên được chấm điểm bằng thành phần nghệ sĩ, nghệ sĩ tương tự và thể loại (mục 3.7) trên nghệ sĩ Deezer, với bộ tham số Acold vì với kho mới mọi người dùng đều là người mới:

`điểm(bài) = art_w · log(P[X] + β · Σ_Y S[X, Y]·P[Y] + art_eps) + gen_w · cos(hồ sơ thể loại, G[X]) + 0,1 · log(1 + rank Deezer)`

X là nghệ sĩ của bài; P là hồ sơ nghệ sĩ của người dùng từ lịch sử hoặc biểu mẫu, cộng 2 lần các nghệ sĩ trong phiên. Số hạng cuối chỉ xếp các bài của cùng một nghệ sĩ, bài nổi bật trước; mỗi nghệ sĩ có tối đa 1 bài trong khối 5 bài. Để 10 gợi ý chính vẫn hoạt động, nghệ sĩ chỉ có trong kho mới mà người dùng chọn ở biểu mẫu được ánh xạ sang tối đa 3 nghệ sĩ kho cũ gần nhất theo danh sách tương tự, nếu không có thì sang nghệ sĩ nhiều người nghe nhất cùng thể loại; riêng K-pop được ánh xạ sang BoA, Lee Hyori, Se7en vì Deezer gộp J-pop với K-pop.

## 6. Dữ liệu, gói phần mềm và phương pháp sử dụng lại

### 6.1 Dữ liệu

| Dữ liệu | Nguồn | Dùng để |
| --- | --- | --- |
| MMMR-Data-LLM (nhật ký LastFM-1K đã được làm giàu, tệp `user_sessions_with_completion.csv`) | Kandagatla et al., arXiv:2606.00125; Zenodo (MD5 khớp) | Toàn bộ huấn luyện và đánh giá |
| LastFM-1K gốc | Celma (2010), *Music Recommendation and Discovery*, Springer | Nguồn nhật ký gốc của bộ trên |
| Bảng kết quả của bài báo | arXiv:2606.00125, Bảng 5 | Đối chiếu ở kịch bản C |
| Deezer API công khai (`api.deezer.com`, không cần khóa) | Deezer; dùng phi thương mại, ghi nguồn trên giao diện | Nghệ sĩ tương tự và thể loại (mục 3.7); kho bài mới 127 nghìn bài; đường dẫn nghe thử 30 giây. Chỉ lưu metadata và mã bài, không lưu tệp nhạc |

### 6.2 Gói phần mềm

| Gói | Phiên bản | Dùng để |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR (huấn luyện, fold-in) |
| numpy, scipy | 2.2.6, 1.15.3 | Ma trận thưa, chấm điểm, ItemKNN, Markov |
| pandas | 2.3.3 | Đọc và xử lý nhật ký nghe |
| matplotlib | 3.10.9 | Biểu đồ |
| markdown-it-py | 4.3.0 | Xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử tự động |
| Thư viện chuẩn Python (`http.server`) | 3.10 | API cho ứng dụng |

Danh sách đầy đủ phiên bản nằm trong `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

### 6.3 Phương pháp của người khác

| Phương pháp | Tài liệu | Dùng ở |
| --- | --- | --- |
| Implicit ALS, độ tin cậy 1 + α·log(1 + r) | Hu, Koren & Volinsky (2008), *Collaborative Filtering for Implicit Feedback Datasets* | Một thành phần của mô hình lai |
| BPR | Rendle et al. (2009) | Đối chứng |
| ItemKNN theo phiên | Hidasi et al. (2016); Ludewig & Jannach (2018), *Evaluation of session-based recommendation algorithms* | Thành phần phiên |
| Markov chuyển tiếp | Bài giảng L6 (xác suất có điều kiện); Rendle et al. (2010) | Thành phần phiên |
| Team-draft interleaving | Radlinski, Kurup & Joachims (2008) | Thử nghiệm online |
| Δ interleaving, phân tích theo người dùng | Chapelle et al. (2012) | Phân tích online |
| Tri thức nội dung (nghệ sĩ tương tự, thể loại) bổ sung cho CF | Bài giảng L4, L7 (lai ghép có trọng số) | Mục 3.7 |
| Recall hiệu chỉnh IPS | Yang et al. (2018), *Unbiased offline recommender evaluation for missing-not-at-random implicit feedback* | Mục 6.6 |
| Độ bất ngờ so với bộ gợi ý nguyên thủy | Ge, Delgado-Battenfeld & Jannach (2010) | Mục 6.5 |
| So sánh baseline đơn giản với mạng nơ-ron | Ferrari Dacrema et al. (2019) | Thảo luận mục 4.2 |

## 7. Khó khăn và cách giải quyết

| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Không có dữ liệu để làm lọc cộng tác | Dữ liệu bảng xếp hạng tự thu thập không có lịch sử nghe theo người dùng | Chuyển sang bộ MMMR-Data-LLM (nhật ký LastFM-1K), kiểm tra MD5 với bản trên Zenodo |
| ALS gốc đạt điểm rất thấp (NDCG@10 validation 0,0065) | Chỉ bài mới, chia theo thời gian, 383 nghìn bài, 18% đáp án chưa ai nghe | Chia ngẫu nhiên cho Recall@10 0,21, đúng mức thường gặp, xác nhận cài đặt đúng; lưới ALS 35 cấu hình chỉ đạt 0,0068, ALS đã chạm trần; chuyển sang khai thác dữ liệu phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Lịch sử, độ phổ biến, đồng xuất hiện, giờ địa phương đều có thể dùng nhầm dữ liệu sau thời điểm gợi ý | Cố định protocol trước khi chạy mô hình; 68 kiểm thử tự động; tập kiểm tra chỉ được chấm một lần, chương trình từ chối chấm lại |
| Bài báo gốc không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Báo cáo đủ 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Kết quả C ở lần chạy thử đầu bị thổi phồng | Đáp án ngoài Top-50K bị bỏ nhầm thay vì tính là trượt | Sửa trước khi chấm trên tập kiểm tra |
| Lỗi giá trị mặc định của ngữ cảnh trong cách tính nhanh của C | N = 1 thay vì N = 0 | Phát hiện nhờ đối chiếu với ablation tuần tự (Phụ lục A.3); sửa trước khi chấm trên tập kiểm tra |
| Chấm 379.170 truy vấn C quá lâu | Mỗi truy vấn cần điểm cho toàn kho | Tính hạng chính xác từ ma trận thưa và tìm kiếm nhị phân trên độ phổ biến; kiểm thử tự động xác nhận khớp tuyệt đối với cách tính đầy đủ |
| Số đo giờ nghe (D5) bị thổi phồng | Chia ngẫu nhiên theo lượt nên so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự thêm thành phần | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Thêm vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Không có múi giờ của người dùng | Nhật ký chỉ có giờ UTC | Ước lượng giờ địa phương từ giờ ít nghe nhất, giả định là 5 giờ sáng |
| Dữ liệu có thể bị bias mạnh | Popularity bias, nghe theo album, nghe lại | Đo 5 loại bias của L8 trên dữ liệu và trên gợi ý; tách nguồn điểm (mục 2.4, 4.5) |
| Chỉ số bất ngờ không thêm thông tin | MostPop gần như không trúng nên "bất ngờ" trùng Precision | Thay bằng tỷ lệ trúng bài của nghệ sĩ mới |
| Chế độ khám phá ban đầu chỉ ra 2 bài | 500 bài điểm cao nhất đều của nghệ sĩ quen do thành phần nghệ sĩ rất nặng | Xếp hạng riêng nhóm nghệ sĩ mới, mỗi nghệ sĩ một bài |
| Điểm của ứng dụng lệch so với bộ chấm tới 10⁻³ | Nhân ma trận float32 theo lô và theo từng truy vấn cho kết quả khác nhau | So sánh theo từng truy vấn: lệch ≤ 3,8·10⁻⁶, top-10 trùng 40/40 |
| API trả lời chậm 2 giây trên Windows | `localhost` thử IPv6 trước, máy chủ chỉ nghe IPv4 | Máy chủ nghe cả IPv4 và IPv6: 0,03–0,08 giây |
| Người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt rất nặng nghệ sĩ chưa nghe | Thêm nghệ sĩ tương tự và thể loại từ Deezer, tham số riêng cho người mới (mục 3.7, 4.6) |
| Kết quả trên tập kiểm tra đã được biết trước khi thêm nghệ sĩ tương tự và thể loại | Chọn tham số theo tập kiểm tra sẽ làm sai lệch đánh giá | Chỉ chọn trên validation, mô phỏng người dùng mới trên chính truy vấn A/B, chấm trên tập kiểm tra một lần; báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc 2005–2009 | Dữ liệu là nhật ký Last.fm 2005–2009 | Kho bài mới từ Deezer: 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng, danh sách bài mới phát hành khi dùng bình thường (mục 4.7, 5.5) |
| Kho mới gán sai vùng, khoảng một nửa ở "K-pop" và "Âu Mỹ" | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ trên tên bài/album và thể loại Deezer; gán lại toàn kho, bỏ 39 nghìn bài |
| Thứ hạng Deezer lệch về nhạc Pháp | Deezer phổ biến nhất ở Pháp | Danh sách đối chứng lấy theo số fan nghệ sĩ, lần lượt từng vùng |
| Thiếu bộ nhớ khi chạy song song nhiều lưới | Giới hạn bộ nhớ ảo của Windows | Chạy lần lượt từng tình huống |
| Phát triển giao diện và mô hình song song | Mô hình cần dữ liệu vài trăm MB, chỉ chạy được trên một máy | Đặc tả API cố định và máy chủ giả dùng dữ liệu thật |

## 8. Kết luận và hướng phát triển

### 8.1 Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn dùng mô hình phức tạp.** Mô hình lai kết hợp ưa thích nghệ sĩ,
   phiên, độ mới và giờ nghe đạt NDCG@10 trên tập kiểm tra gấp khoảng 6 lần ALS gốc ở đầu phiên (A) và khoảng
   120 lần ở giữa phiên (B). So với baseline mạnh nhất, mô hình lai vượt rõ ở B, gấp 2,4 lần, còn ở A mức tăng
   so với ItemKNN theo phiên chưa được khẳng định. Theo protocol của bài báo (C), mô hình đếm đơn giản vượt mô
   hình LLM đa phương thức về NDCG@10 ở cả Top-50K lẫn toàn kho, và về Recall@10 chỉ khi xếp hạng trên toàn kho;
   riêng xích Markov đã vượt bài báo, nên lợi thế này chủ yếu đến từ tín hiệu tuần tự của dữ liệu.
2. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít với người dùng nghe nhiều biến mất.
3. **Kết luận không đổi khi đánh giá rộng hơn theo bài giảng L8.** Mô hình đứng đầu ở mọi metric độ chính xác,
   kể cả sau hiệu chỉnh popularity bias bằng IPS; ở C, khi chỉ tính bài mới với người dùng, mô hình vẫn vượt
   bài báo.
4. **Bias có tác động hai mặt.** Mô hình học được quy luật nghe theo album, một ưu điểm thực sự, nhưng tối ưu
   offline đẩy mô hình vào bong bóng nghệ sĩ quen. Nhóm đo hiện tượng này, đưa ra chế độ khám phá với mức đánh
   đổi đo được và thiết kế đánh giá online cho phần offline không đo được.
5. **Tri thức nội dung giúp ở nơi thiếu dữ liệu.** Nghệ sĩ tương tự và thể loại không giúp người dùng có
   lịch sử dài, nhưng giúp người dùng mới: chính xác hơn ở giữa phiên và đa dạng nghệ sĩ hơn nhiều ở đầu phiên.
6. **Thử nghiệm với người dùng xác nhận giới hạn về độ cũ của dữ liệu, nhưng chưa phân định được mô hình chính
   và nghệ sĩ mới.** Trong 43 người thử (mục 4.7), ở 18 người có sở thích nằm trong kho cũ, bài của mô hình
   chính được ♥ 61%, bài nghệ sĩ mới 54%, chênh lệch chưa đủ bằng chứng theo quy tắc H1 chốt trước. Bài hiện
   nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần trăm ở người không có nghệ sĩ nào trong kho, và khoảng
   9 điểm, không có ý nghĩa thống kê, ở người có. Người thử nghe vài giây rồi chấm nên lượt ♥ thiên về bài
   quen; giá trị của khám phá cần được đo trong thời gian dài hơn.

### 8.2 Giới hạn

- A/B chỉ có một truy vấn mỗi người dùng, khoảng 650 truy vấn, nên khoảng tin cậy rộng; gợi ý đầu phiên vẫn
  khó với HitRate khoảng 4%.
- Giờ địa phương là ước lượng; T1/T2 rơi vào Chủ nhật làm lệch tỷ lệ cuối tuần giữa validation và test.
- Bài mà cả nghệ sĩ cũng chưa ai nghe gần như không gợi ý được.
- Tái hiện protocol bài báo chưa giống hệt về số người dùng và Top-50K tính từ dữ liệu học.
- IPS dùng độ phổ biến làm xấp xỉ xác suất được thấy vì không có nhật ký hiển thị.
- Đánh giá offline không đo được giá trị của khám phá; thử nghiệm online chỉ cho tín hiệu sơ bộ: 43 người,
  18 người cho H1, không có nhóm đối chứng dùng riêng từng chế độ, chỉ một lần thử.
- Bài nghệ sĩ mới chọn theo nghệ sĩ tương tự và thể loại Deezer gần như không trúng đáp án offline (mục 4.6);
  giá trị thật của chúng chỉ đo được online.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình chưa có hai thành phần này đã được chấm trên tập kiểm
  tra; tham số cuối chỉ chọn trên validation và chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập
  kiểm tra.
- Danh sách tương tự và thể loại của Deezer là dữ liệu hiện nay, chứa quan hệ hình thành sau 2009; rò rỉ này
  nhỏ vì không chứa lượt nghe của 1.000 người dùng Last.fm.
- Người dùng mới chỉ là mô phỏng với seed lấy từ lịch sử bị giấu; người thật có thể chọn khác.
- Kho bài mới lệch về nhạc Pháp, ít V-pop và chỉ đánh giá được online.

### 8.3 Hướng phát triển

1. **Xếp hạng tốt hơn cho nghệ sĩ mới:** hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen của người dùng
   (calibrated recommendation) và học dần vector bài mới từ lượt nghe online bằng fold-in phía bài.
2. **Mô hình chuỗi** SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; trọng số
   chọn trên validation nên không làm giảm kết quả hiện có.
3. **Nội dung đa phương thức** gồm audio và lời bài hát cho bài ít hoặc chưa có người nghe, nơi CF yếu nhất.
4. **Đánh giá online đầy đủ hơn:** nhiều người thử hơn, đo thời gian nghe và việc quay lại; khi có lưu lượng
   thật, dùng multi-armed bandit để điều chỉnh mức khám phá theo từng người.
5. **Khắc phục các vấn đề người thử nêu trong phiếu khảo sát:**
   - *"Sau khi chọn bài rồi vẫn gợi ý lại chính bài đó":* bộ lọc chống lặp so theo mã bài, nên cùng một bài
     mang mã khác ở bản phát hành khác hoặc ở kho kia có thể lọt lại. Cần so thêm theo nghệ sĩ và tên bài đã
     chuẩn hóa khi loại bài đã nghe, đã chọn, đã hiển thị.
   - *"Nghệ sĩ được gợi ý chỉ quanh 2–3 người; không thích nghệ sĩ đó nhưng vẫn hiện suốt 10 vòng":* ⊘ chỉ loại
     đúng bài bị ⊘, không hạ điểm nghệ sĩ. Cần dùng ⊘ làm phản hồi âm ở mức nghệ sĩ, giảm điểm sau một hoặc hai
     lần ⊘, và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.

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
| Tiêu chí | NDCG@10 (C: NDCG@10 trên Top-50K, đoán lượt cuối) |
| Mỗi kịch bản | Một bộ tham số riêng |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |

### A.2 Vòng 1: tham số ALS gốc

Grid search đầy đủ trên lưới factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} = 18 cấu hình ALS, cùng 4 cấu hình BPR và MostPop; mỗi cấu hình học một lần trên train, chấm trên validation của A và B và được chọn theo NDCG@10 riêng cho từng kịch bản.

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

**Kết quả vòng 1:** A chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0065); B chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0039), nên hai kịch bản dùng chung một ALS gốc. Reg 0,01 và 0,1 cho kết quả gần như trùng nhau vì độ tin cậy 1 + α·log(1+r) lớn hơn reg rất nhiều.

![Vòng 1: tham số ALS gốc](results/figures/select_step5.png)

### A.3 Vòng 2: thêm từng nguồn dữ liệu

Grid search tuần tự: mỗi dòng là một giai đoạn, thử mọi giá trị của thành phần đó với tham số các giai đoạn trước giữ nguyên và chọn giá trị có NDCG@10 validation cao nhất. Giá trị 0 đứng đầu lưới, khi hòa điểm giữ giá trị đứng trước, nên thành phần không có ích tự tắt.

#### Kịch bản A

596 truy vấn validation.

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

#### Kịch bản B

595 truy vấn validation.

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

#### Kịch bản C

3662 truy vấn validation.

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

Biểu đồ NDCG@10 sau từng giai đoạn được trình bày ở mục 4.3.

### A.4 Vòng 3: tinh chỉnh đồng thời

Ablation tuần tự phụ thuộc thứ tự thêm thành phần; chẳng hạn ở C, ItemKNN được chốt trọng số 30 trước khi có Markov. Vòng 3 là grid search đầy đủ các trọng số chính quanh kết quả vòng 2, các tham số khác giữ nguyên.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

Điểm tổng là tổng có trọng số nên nhân mọi trọng số với cùng một hằng số cho đúng cùng thứ hạng; chỉ tỷ lệ giữa các trọng số có ý nghĩa, và trọng số ở biên lưới không nhất thiết cho thấy lưới quá hẹp. Ở A, các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) cùng tỷ lệ 10:1 đều cho NDCG@10 ≈ 0,0240 trên bản đồ nhiệt bên dưới. Trọng số Markov = 0 ở A là biên tắt tự nhiên vì khi mở phiên chưa có bài vừa nghe.

#### Kịch bản A

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

![Vòng 3, kịch bản A](results/figures/select_step7_A.png)

#### Kịch bản B

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

![Vòng 3, kịch bản B](results/figures/select_step7_B.png)

#### Kịch bản C

100 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng bộ tham số đã chốt: **có**.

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

**Ảnh hưởng của từng trục:** NDCG@10 tốt nhất và trung vị theo từng giá trị.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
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

![Vòng 3, kịch bản C](results/figures/select_step7_C.png)

### A.5 Bộ tham số sau vòng 3

Bước cuối thêm nghệ sĩ tương tự, thể loại và chọn lại một số trọng số (mục 4.1, 4.3); bộ tham số cuối cùng của mô hình ở Phụ lục B.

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

### A.6 Độ nhạy theo số chiều ALS

Phân tích bổ sung này chạy sau khi chấm tập kiểm tra, chỉ trên validation, và không thay đổi kết quả chính thức; mọi trọng số đã chốt giữ nguyên, chỉ factors của ALS thay đổi.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

### A.7 Hạn chế của cách chọn

- Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; với tham số chọn ở biên lưới, đánh dấu ở vòng 3, mở rộng lưới có thể cho giá trị tốt hơn.
- Vòng 2 là tìm kiếm tuần tự nên phụ thuộc thứ tự thêm thành phần; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, còn τ, N, λ, γ được giữ từ vòng 2.
- Validation ở A/B chỉ có khoảng 600 truy vấn; nhiều tổ hợp cách tốt nhất dưới 2% nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.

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

- 68 kiểm thử tự động xác nhận: lịch sử truy vấn chỉ gồm lượt trước thời điểm gợi ý và dữ liệu học chỉ gồm lượt trước mốc; đáp án B không chứa 3 bài đầu phiên; ngữ cảnh không đọc lượt cần đoán; mọi trọng số phụ bằng 0 cho đúng ALS gốc; cách tính hạng nhanh của C khớp tuyệt đối cách tính đầy đủ; với β = gen_w = 0, điểm số trùng với mô hình không có nghệ sĩ tương tự và thể loại.
- Tham số được cố định trước khi chấm tập kiểm tra: A, B, Acold, Bcold lúc 2026-12-07 17:08:13, C lúc 2026-12-07 21:58:08; tập kiểm tra được chấm lúc 2026-12-07 17:08:53, 2026-12-07 17:09:22, 2026-12-07 22:07:37. Chương trình chấm tập kiểm tra từ chối chạy lại khi đã có kết quả.
- Lỗi đã sửa trước khi chấm tập kiểm tra: phiên bản đầu của kịch bản C bỏ nhầm các đáp án ngoài Top-50K thay vì tính là trượt, làm kết quả bị đẩy cao; giá trị mặc định của ngữ cảnh N trong cách tính nhanh của C bị sai.

## Phụ lục C. Chi tiết phân tích tín hiệu

### C.1 D1: dữ liệu mới

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Một phần bài mới đã có người nghe sau mốc học nhưng trước thời điểm gợi ý; huấn luyện lại với dữ liệu mới nhất nắm bắt được phần này.

### C.2 D2: nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

Thông tin nghệ sĩ cho phép chấm điểm phần lớn các bài chưa ai nghe.

### C.3 D3: phiên nghe

![Tỷ lệ đáp án cùng nghệ sĩ với ngữ cảnh phiên](results/figures/signals_session.png)

| Đáp án validation … | A | B |
| --- | --- | --- |
| là láng giềng ItemKNN của phiên trước (1) | 3,8% | 3,7% |
| là láng giềng ItemKNN của 3 phiên trước | 6,4% | 6,4% |
| là láng giềng ItemKNN của 5 phiên trước | 9,0% | 8,9% |
| là láng giềng ItemKNN của 3 bài đầu phiên | — | 31,0% |
| cùng nghệ sĩ với 3 bài đầu hoặc phiên trước | — | 49,2% |

### C.4 D3c: thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | 29,6% |
| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài người dùng đã từng nghe | 62,6% |

Chọn ngẫu nhiên trong hàng trăm nghìn bài cho tỷ lệ top-1 gần bằng 0; người dùng nghe lặp lại theo album/playlist.

### C.5 D4: độ mới

![Nghệ sĩ của đáp án trong lịch sử gần đây, kịch bản A](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ người dùng đã biết, 85,8% là nghệ sĩ đã nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; chỉ 8,4% đáp án thuộc nghệ sĩ chỉ nghe từ hơn 365 ngày trước, nên giảm trọng số lượt nghe cũ với τ = 90 ngày.

### C.6 D5: giờ nghe

| Cosine phân bố nghệ sĩ | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2.324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1.338 |

Gu nghe thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống nhau, nên vector khung giờ gần trùng vector dài hạn. Do T1, T2 đều là Chủ nhật, tỷ lệ cuối tuần của truy vấn validation A là 39,8%, so với 27,3% trên toàn bộ phiên và 18,7% ở truy vấn kiểm tra A.

### C.7 D6: nội dung bài hát

| Độ phủ | Bài | Lượt nghe | Đáp án A | Đáp án B | B, chưa có dữ liệu học | B, 1 người nghe |
| --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 53,3% | 21,3% | 4,6% |
| audio | 13,0% | 58,7% | 53,2% | 52,7% | 21,1% | 4,6% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 48,6% | 18,0% | 4,6% |

- Nội dung phủ chủ yếu bài phổ biến; ở bài ít người nghe, nơi CF yếu, độ phủ thấp.
- **Rủi ro rò rỉ:** Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký, kể cả giai đoạn kiểm tra, nên việc bài có nội dung báo trước bài đó sẽ phổ biến: đáp án chưa ai nghe trong train có nội dung nhiều hơn đáp án có 1 người nghe. Nếu dùng, chỉ được dùng giá trị của nội dung, không dùng việc bài có nội dung hay không.

### C.8 D7: thể loại và nghệ sĩ tương tự

Genre/tag chỉ có trong metadata, phủ khoảng 13% số bài. Mô hình lấy từ Deezer, theo tên nghệ sĩ, 20 thể loại gốc và 20 nghệ sĩ "related" của mỗi nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ nhiều người nghe của kho cũ tra cứu khớp được. Ở mức nghệ sĩ, thông tin này phủ cả các bài ít người nghe, nơi D6 còn thiếu (mục 3.7).

Nguồn này không có số đo riêng; tín hiệu được đánh giá qua trọng số validation chọn cho từng kịch bản, giá trị 0 nghĩa là không có cải thiện đo được.

| Kịch bản | Nghệ sĩ tương tự (β) | Thể loại (gen_w) |
| --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 |
| B — giữa phiên, có lịch sử | 0 | 0 |
| Acold — người dùng mới, đầu phiên | 4 | 0,5 (fine) |
| Bcold — người dùng mới, giữa phiên | 0,25 | 0,5 (coarse) |
| C — bài kế tiếp | 0 | 4 (coarse) |

- **A và B, người dùng có lịch sử:** validation chọn β = 0 và trọng số thể loại = 0; lịch sử nghệ sĩ của D2 đã phản ánh sở thích của người dùng.
- **Acold và Bcold, người dùng mới:** cả hai tín hiệu đều được chọn, chủ yếu để mở rộng sang nghệ sĩ người dùng chưa chọn (mục 4.6).
- **C, bài kế tiếp:** thể loại là tín hiệu Deezer duy nhất được chọn, trọng số 4, β = 0; NDCG@10 validation tăng từ 0,206 lên 0,209 (KTC 95% của hiệu 0,0015 … 0,0048). Bước chọn này còn đổi một số trọng số khác nên hiệu không chỉ đến từ thể loại; kết quả trên tập kiểm tra ở mục 4.3.
- **Rò rỉ nhỏ:** dữ liệu Deezer là dữ liệu hiện tại, chứa cả các quan hệ hình thành sau 2009 nhưng không chứa lượt nghe của người dùng Last.fm.


### C.9 Cách tính

- Chỉ dùng train trước 08/06/2008 và truy vấn validation (A: 596, B: 595); không dùng đáp án của tập kiểm tra.
- Đáp án là bài mới đối với người dùng trong phiên truy vấn validation ở A, hoặc ở lượt 4–10 ở B.
- “Chưa có dữ liệu học” = 0 người nghe trong train. ItemKNN: top-100 láng giềng mỗi bài, học trên train.
- D3c: cặp liền nhau trong cùng phiên validation; “bài hay đi sau nhất” = bài có số lần đi sau lớn nhất trong train.
- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; lịch sử mỗi người dùng chia đôi ngẫu nhiên theo phiên; cosine tính trên người dùng có ≥ 50 lượt nghe ở mỗi nửa của mỗi nhóm.

## Phụ lục D. Chi tiết thiết kế đánh giá

### D.1 Định danh, truy vấn và đáp án ở kịch bản A và B

- **Định danh.** Bài = `lower(strip(artist_name)) || lower(strip(track_name))`, tổng cộng 382.727 bài; nghệ sĩ
  = `lower(strip(artist_name))`, tổng cộng 43.405 nghệ sĩ. Không dùng `track_id`, `track_index`,
  `completion_ratio` và các cột thời lượng.
- **Người dùng đủ điều kiện** có ít nhất một lượt nghe trong dữ liệu học của chế độ tương ứng; người dùng khác
  nằm ngoài phạm vi A và B.
- **Kịch bản A.** Phiên truy vấn là phiên đầu tiên của người dùng trong đoạn đánh giá có ít nhất một bài mới.
  Thời điểm gợi ý t là lúc bắt đầu phiên. Đáp án là các bài khác nhau trong phiên mà người dùng chưa nghe
  trước t.
- **Kịch bản B.** Phiên truy vấn được chọn độc lập với A: phiên đầu tiên có ít nhất một đáp án theo định nghĩa
  của B. Phần đầu phiên là 3 lượt đầu theo thứ tự lượt nghe, không theo timestamp; t là thời điểm của lượt
  thứ 4. Đáp án là các bài khác nhau ở lượt 4–10 chưa nghe trước t; bài nghe lần đầu ở lượt 1–3 rồi nghe lại
  không phải đáp án.
- **Lịch sử của truy vấn** gồm mọi lượt nghe của người dùng trước t, kể cả đoạn validation khi chấm tập kiểm
  tra, và ở B thêm 3 lượt đầu phiên. Lịch sử dùng để loại bài đã nghe, tính vector phiên gần nhất và vector
  khung giờ bằng fold-in, và lấy bài của phiên gần nhất cho ItemKNN theo phiên. Fold-in không cập nhật vector
  bài nên không làm lộ đáp án. Khung giờ địa phương và ngày thường/cuối tuần được tính tại t.
- **Chấm điểm ứng viên.** Bài không có trong dữ liệu học nhận điểm −∞ ở mô hình không chấm được nó; Implicit
  ALS kết hợp nghệ sĩ vẫn chấm được bài này nếu nghệ sĩ có trong dữ liệu học. Bộ lọc bài đã nghe có sẵn của thư
  viện `implicit` được tắt để mọi mô hình loại bài theo cùng một cách.
- **Độ đo theo long tail.** Recall@10 theo nhóm chỉ tính trên các đáp án có số người nghe trong dữ liệu học
  thuộc nhóm 0, 1, 2–4, 5–9 hoặc ≥ 10. Catalog coverage là số bài khác nhau xuất hiện trong mọi danh sách gợi ý
  chia cho kích thước kho.
- **Chọn tham số.** Khi hai giá trị bằng điểm, giữ giá trị đứng trước trong lưới. Với B, lưới λ có thêm giá trị
  0,7 và lưới N có thêm giá trị 0, tức chỉ dùng 3 lượt đầu phiên. Mọi mô hình ngẫu nhiên dùng seed 42.

### D.2 Quy tắc chống rò rỉ dữ liệu

Các quy tắc sau được kiểm tra bằng kiểm thử tự động:

1. Đáp án không chứa bài người dùng đã nghe trước t.
2. Mọi lượt trong lịch sử truy vấn có thời điểm trước t.
3. Dữ liệu học không chứa lượt nghe nào sau mốc của chế độ, T1 hoặc T2.
4. Độ phổ biến, ma trận đồng xuất hiện và giờ địa phương chỉ tính từ dữ liệu học.
5. Tập kiểm tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.
6. Tổng số lượt của train, validation, tập kiểm tra và phần bị loại bằng 4.213.960.
7. Ở B, đáp án chỉ lấy từ lượt 4–10 và không chứa bài nào ở lượt 1–3; mô hình không thấy lượt 4–10 của phiên
   truy vấn.

### D.3 Protocol của kịch bản C

Nguồn: Kandagatla et al., *Multimodal Music Recommendation System using LLMs*, arXiv:2606.00125, mục 3.1, 4,
5.1 và Bảng 5. Cách chia của C độc lập với T1 và T2 của A và B.

| Hạng mục | Luật lấy từ bài báo |
| --- | --- |
| Bài toán | Biết lịch sử trước phiên và các lượt trước trong phiên, đoán bài kế tiếp |
| Đáp án | 1 bài ở lượt cần đoán, được phép là bài đã nghe; bài đã nghe không bị loại khỏi danh sách |
| Mốc kiểm tra | T_C = phân vị 90% thời điểm các lượt nghe; phiên bắt đầu từ T_C thuộc tập kiểm tra |
| Validation | 81 người dùng chọn ngẫu nhiên với seed 42; với mỗi người, cắt tại phân vị 90% thời điểm các lượt trước T_C của người đó; phiên sau mốc cá nhân và kết thúc trước T_C là validation |
| Học mô hình | Chọn tham số: học trên mọi lượt trước T_C trừ các phiên validation. Chấm tập kiểm tra: học lại trên mọi lượt trước T_C |
| Độ đo | Recall@K và NDCG@K, K ∈ {5, 10, 20}; với 1 đáp án, Recall@K = 1 nếu đáp án nằm trong top-K và NDCG@K = 1/log₂(hạng + 1) nếu trúng |

| Điểm bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần đoán | Lượt cuối: biết lượt 1–9, đoán lượt 10 | Mọi vị trí 2–10, mỗi phiên cho 9 lần đoán |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

- Đáp án nằm ngoài danh sách xếp hạng được tính là trượt. Phiên vắt qua mốc bị loại và không dùng để học.
- Không lọc thêm người dùng hay bài; bộ dữ liệu đã được tác giả lọc với người dùng có ít nhất 1.000 lượt và bài
  có ít nhất 7 lượt.
- Mô hình chỉ thấy lịch sử và các lượt trước lượt cần đoán. Ma trận ALS, đồng xuất hiện, chuyển tiếp Markov, độ
  phổ biến và Top-50K chỉ tính từ dữ liệu học của chế độ tương ứng.
- Tham số được chọn theo NDCG@10 trên validation C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
- Khác biệt còn lại so với bài báo: tập kiểm tra có 665 người dùng so với 638 và tập validation khác rỗng có 78
  người dùng so với 60; Top-50K của bài báo được chọn trên toàn bộ nhật ký.

## Phụ lục E. Chi tiết thử nghiệm với người dùng

**Mô tả nghiên cứu** theo khung "Nghiên cứu thực nghiệm" của bài giảng L8:

| Đặc trưng | Thử nghiệm của nhóm |
| --- | --- |
| Đối tượng | Sinh viên 18–30 tuổi, không gồm thành viên nhóm; mẫu thuận tiện gồm bạn bè, người quen của nhóm; 43 người thử |
| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn bài, trộn và xáo trong cùng danh sách |
| Bối cảnh | Hướng dẫn ngắn, thực hiện trên máy của người thử; mỗi trình duyệt nhận một mã ẩn danh tự cấp, không thu thông tin cá nhân |

**Cỡ mẫu.** Hiệu ứng chuẩn hóa nhỏ nhất d của hiệu theo từng người mà phép t cặp phát hiện được với xác suất 80% (α = 0,05):

| Số người thử | 10 | 15 | 20 | 30 |
| --- | --- | --- | --- | --- |
| d nhỏ nhất | 1,00 | 0,78 | 0,67 | 0,53 |

Với A/B testing hai nhóm, mỗi nhóm 15 người cần d khoảng 1,06; so sánh cặp trên cả 30 người cần khoảng một nửa. Multi-armed bandit cần lưu lượng người dùng liên tục nên không áp dụng được. Mẫu vẫn nhỏ nên kết quả là chỉ dấu, nhất là các phân tích theo nhóm.

**Chi tiết thiết kế.**

- Mỗi bài chỉ hiển thị tên bài, nghệ sĩ, nút nghe thử và ảnh bìa lấy từ Deezer theo cùng một cách cho cả 10 bài, không có lý do gợi ý hay nhãn kho. Bài kho cũ đôi khi thiếu đoạn nghe thử hoặc ảnh bìa; điều này được ghi cho từng bài, cùng nguồn bài và việc nghệ sĩ đã biết hay chưa.
- Xáo thứ tự để ba nguồn có cùng vị trí trung bình, tránh position bias (L8 tr.7); giới hạn 2 bài mỗi nghệ sĩ ở phần mô hình chính để hạn chế bias nghe liền nhau cùng nghệ sĩ (mục 2.4), giới hạn không có trong đánh giá offline.
- Không có nút bỏ qua; bài được chọn bằng + tính là ♥. Metric theo từng nguồn (L8 tr.16): tỷ lệ ♥, tỷ lệ ⊘, tỷ lệ nghe ≥ 20 giây trên đoạn nghe thử 30 giây, tỷ lệ được chọn bằng + và số vòng mỗi người hoàn thành. Bài của nghệ sĩ mới được ♥ gần với khái niệm serendipity (L8 tr.12).
- Chỉ tính bài đã chấm, vì bài chưa chấm chỉ có ở danh sách bị bỏ dở; người chưa chấm bài nào bị loại. Với không quá 16 người, kiểm định hoán vị dấu được tính chính xác trên mọi cách đổi dấu; cần ít nhất 6 người thì p mới có thể nhỏ hơn 0,05.
- Theo vòng: tỷ lệ ♥ theo số bài đã có trong phiên (0–9), bản online của mục 4.4.
- Theo nhóm người thử (L8 tr.16): theo số nghệ sĩ thuộc kho 2005–2009 trong lựa chọn ở biểu mẫu, 0, 1 hoặc từ 2. Với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được ánh xạ sang, gần như luôn theo thể loại, nên kết luận về mô hình chính được rút ra từ nhóm có ít nhất 1 nghệ sĩ; ứng dụng đề nghị người thử chọn ít nhất 1 nghệ sĩ nổi tiếng trước 2010 nếu có thể.

**Lý do chọn H1.** Offline, mô hình gợi ý 100% nghệ sĩ quen và chế độ khám phá làm giảm NDCG (mục 5.4), nhưng metric offline thưởng cho việc lặp lại thói quen (mục 4.5). Đây là phép so sánh sạch nhất: cùng kho 2005–2009, cùng một mô hình, chỉ khác ở nghệ sĩ quen hay mới. Giả thuyết và quy tắc đọc kết quả được lưu trong lịch sử phiên bản của mã nguồn trước khi thu dữ liệu và áp dụng tự động khi phân tích.

**Độ vững của H1:** cùng phép so trên ba tập con: (a) chỉ danh sách đầu, khi phiên còn trống và phần kho cũ chưa cạn dần; (b) chỉ bài nghe thử được; (c) mọi người thử, kể cả nhóm 0 nghệ sĩ kho cũ. Kết luận H1 chỉ vững khi cả ba tập con cho hiệu cùng chiều với kết quả chính và không tập con nào có ý nghĩa theo chiều ngược lại; các tập con ít dữ liệu hơn, nhất là (a), nên không cần có ý nghĩa riêng. Với kết luận "khác biệt nhỏ", không tập con nào được có ý nghĩa theo bất kỳ chiều nào.

**Phân tích mô tả** trên nhóm có ít nhất 1 nghệ sĩ kho cũ, có báo cáo p nhưng không dùng làm kiểm định vì nhiều phép so sánh không hiệu chỉnh:

- *M1. Mô hình chính so với kho mới:* độ lệch thời đại của dữ liệu. Kho mới cao hơn phản ánh giới hạn của dữ liệu 2005–2009 cộng với lợi thế quen thuộc, nổi bật, luôn nghe thử được của bài mới, không phải mô hình chọn bài kho mới tốt hơn; gần bằng thì mô hình chính bù được độ cũ của kho; mô hình chính cao hơn thì cách chấm điểm bài mới theo nghệ sĩ và thể loại còn yếu.
- *M2. Kho mới, nghệ sĩ đã biết so với chưa biết:* mức độ nghệ sĩ quyết định sự yêu thích, vốn là thành phần đóng góp lớn nhất offline (mục 4.3).
- *M3. Danh sách đầu so với các danh sách sau, theo từng nguồn:* ♥ tăng khi đã có phiên cho thấy cập nhật theo phiên có ích; chỉ phần kho cũ giảm có thể do kho cũ cạn dần; cả ba nguồn cùng giảm có thể do người thử mệt mỏi.
- *M4. Theo nhóm 0, 1, từ 2 nghệ sĩ kho cũ:* giới hạn độ phủ của dữ liệu, tức cold-start do dữ liệu chứ không do mô hình.
- *M5. ♥ mà không nghe đủ 20 giây:* tỷ lệ thích bài đã biết sẵn, cho thấy độ chênh giữa phản hồi ngầm và phản hồi trực tiếp.
- *M6. Số vòng mỗi người hoàn thành:* mức độ muốn tiếp tục sử dụng.
- *M7. Độ hài lòng tự đánh giá:* phiếu 4 câu thang 1–5 rút gọn từ ResQue (Pu, Chen & Hu, 2011): hài lòng chung, hợp gu, tìm được bài hoặc nghệ sĩ mới mình thích, muốn tiếp tục sử dụng. Báo cáo trung bình, phân bố, tỷ lệ đồng ý 4–5 theo nhóm nghệ sĩ kho cũ và tương quan Spearman giữa hài lòng chung với tỷ lệ ♥ của chính người đó; phiếu đánh giá cả danh sách trộn, không tách theo nguồn bài.

**Quy tắc dữ liệu định trước:** chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm đã thử trên đường dẫn thật được đưa vào danh sách loại trừ kèm lý do trước khi phân tích; chỉ tính bài đã chấm; đơn vị phân tích là người thử.

**Giới hạn.** Danh sách 5 + 2 + 3 không phải chế độ nào của ứng dụng, nên phép so đo mức ưa thích tương đối giữa các nguồn chứ không đo giá trị của một chế độ khi dùng riêng, cũng không đo được mô hình nào chính xác hơn hay hiệu quả lâu dài. Phép so mô hình chính với kho mới gồm cả độ lệch thời đại của kho 2005–2009 và lợi thế quen thuộc của bài mới phát hành, và không hoàn toàn mù vì người thử nhận ra thời đại qua tên bài và nghệ sĩ. Danh sách kho mới chỉ dùng nghệ sĩ và thể loại, chưa được đánh giá offline và thường gợi ý bài của chính nghệ sĩ người thử đã chọn, nên kết quả được tách theo nghệ sĩ đã biết hay chưa. Tín hiệu chỉ là ngắn hạn (L8 tr.16); có hiệu ứng mới lạ; mẫu nhỏ và thuận tiện (L8 tr.13); chỉ đo được tỷ lệ ♥, tương tự precision, không đo được recall (L8 tr.29). Ở người có ít nhất 1 nghệ sĩ kho cũ, bấm + cho bài của nghệ sĩ chỉ có ở kho mới không làm thay đổi 7 bài kho cũ, và vì không lặp bài, mỗi vòng lấy các bài xếp thấp hơn của cùng một bảng xếp hạng, nên phần kho cũ có thể kém dần theo vòng; đây là lý do có tập con (a) và M3.

**Chọn bài kho mới trong danh sách.** 3 bài kho mới được chọn theo gu bằng công thức ở mục 5.5, mỗi nghệ sĩ 1 bài, trong 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ (21.031 bài). Một chỗ dành cho nghệ sĩ người thử đã chọn ở biểu mẫu, với 5 bài ứng viên, vì nếu không, nghệ sĩ tương tự với β = 4 luôn xếp trên chính nghệ sĩ đó. Chỗ dành cho bài mới phổ biến ở phiên bản đầu bị loại vì khi thử với ba kiểu gu V-pop, K-pop, Âu Mỹ, bài này lặp lại ở mọi vòng và lệch gu.

**Mức tham gia (M6).** Mỗi người thử hoàn thành trung bình 6,5 vòng; 34 người đủ 5 vòng, 18 người đủ 10 vòng. Chỉ tính bài đã được đánh giá. Thiết kế không đăng ký trước quy tắc dừng hay cỡ mẫu; việc thu thập dừng do hạn nộp báo cáo, và vì H1 chưa lần nào có ý nghĩa thống kê trong các lần xem kết quả tạm thời, việc dừng không làm tăng sai lầm loại I.

**Theo nguồn bài**, gộp mọi người thử:

| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính (5 chỗ) | 1.392 | 48% | 3% | 6% | 96% |
| Nghệ sĩ mới, kho cũ (2 chỗ) | 572 | 48% | 2% | 5% | 97% |
| Kho mới (3 chỗ) | 857 | 73% | 2% | 17% | 97% |
| · kho mới, nghệ sĩ đã biết | 326 | 82% | 1% | 19% | 99% |
| · kho mới, nghệ sĩ chưa biết | 531 | 67% | 3% | 15% | 96% |

**Theo số nghệ sĩ kho cũ trong biểu mẫu (M4).** Kho cũ gần như không có V-pop và rất ít K-pop hiện nay (trên 60 nghệ sĩ được đo: V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24), nên với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên nghệ sĩ được ánh xạ.

| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Kho mới − mô hình chính (p) |
| --- | --- | --- | --- | --- | --- |
| 0 nghệ sĩ có trong kho cũ | 25 | 44% | 51% | 79% | 34,8 điểm % (p < 0,001) |
| 1 nghệ sĩ có trong kho cũ | 14 | 47% | 41% | 65% | 11,7 điểm % (p = 0,156) |
| Từ 2 nghệ sĩ có trong kho cũ | 4 | 67% | 56% | 60% | −0,2 điểm % (p = 1,000) |
| Từ 1 nghệ sĩ, nhóm đánh giá mô hình chính | 18 | 52% | 45% | 64% | 9,0 điểm % (p = 0,193) |

**So sánh trong từng người thử**, mọi người thử. KTC 95% bootstrap theo người thử, chỉ báo cáo khi có từ 8 người; p của kiểm định hoán vị dấu; cột cuối đếm số người có vế đầu cao hơn / thấp hơn. Vì mọi bài đều được đánh giá, tỷ lệ ⊘ là phần bù của tỷ lệ ♥.

| Cặp | Metric | Số người | Hiệu (điểm %) | KTC 95% | p | Cao hơn / thấp hơn |
| --- | --- | --- | --- | --- | --- | --- |
| Nghệ sĩ mới − mô hình chính | tỷ lệ ♥ | 40 | −0,2 | −6,6 … 5,6 | 0,958 | 19 / 14 |
| Kho mới − mô hình chính | tỷ lệ ♥ | 40 | 23,2 | 13,0 … 33,2 | < 0,001 | 25 / 9 |
| Kho mới: nghệ sĩ đã biết − chưa biết | tỷ lệ ♥ | 39 | 8,8 | 0,7 … 16,6 | 0,037 | 20 / 9 |
| Nghệ sĩ mới − mô hình chính | nghe ≥ 20 giây | 40 | 0,9 | −2,7 … 6,8 | 0,991 | 7 / 19 |
| Kho mới − mô hình chính | nghe ≥ 20 giây | 40 | −0,5 | −1,7 … 0,6 | 0,387 | 13 / 16 |
| Kho mới: nghệ sĩ đã biết − chưa biết | nghe ≥ 20 giây | 39 | −1,8 | −4,2 … 0,6 | 0,137 | 4 / 11 |

**Độ vững của H1** trên ba tập con; cột kho mới là M1, chỉ mang tính mô tả.

| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| (a) Chỉ danh sách đầu | 18 | 3,3 điểm % (KTC 95% −10,6 … 17,2; p = 0,703) | chưa đủ bằng chứng | 16,3 điểm % (KTC 95% −0,2 … 33,0; p = 0,081) | chưa đủ bằng chứng |
| (b) Chỉ bài nghe thử được | 18 | −6,6 điểm % (KTC 95% −19,2 … 5,8; p = 0,318) | chưa đủ bằng chứng | 8,8 điểm % (KTC 95% −4,2 … 21,5; p = 0,204) | chưa đủ bằng chứng |
| (c) Mọi người thử | 40 | −0,2 điểm % (KTC 95% −6,6 … 5,6; p = 0,958) | khác biệt nhỏ | 23,2 điểm % (KTC 95% 13,0 … 33,2; p < 0,001) | kho mới cao hơn |

**M1:** kho mới − mô hình chính = 9,0 điểm % (KTC 95% −3,9 … 21,8; p = 0,193); chưa rõ chiều. **M2:** trong kho mới, nghệ sĩ đã biết − chưa biết = 15,7 điểm % (KTC 95% 2,6 … 28,0; p = 0,040), nghệ sĩ đã biết cao hơn.


**M3, danh sách đầu với các danh sách sau**, nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách sau − ♥ danh sách đầu của cùng người thử.

| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính | 15 | 53% | 58% | 5,1 | 0,386 |
| Nghệ sĩ mới | 15 | 57% | 46% | −10,2 | 0,240 |
| Kho mới | 15 | 73% | 68% | −5,3 | 0,446 |

**Tỷ lệ ♥ theo số bài đã có trong phiên**, bản online của mục 4.4; dòng 0 là danh sách đầu chỉ dựa trên biểu mẫu.

| Số bài trong phiên | mô hình chính | nghệ sĩ mới | kho mới | Bài đã đánh giá |
| --- | --- | --- | --- | --- |
| 0 | 54% | 62% | 82% | 423 |
| 1 | 42% | 41% | 74% | 341 |
| 2 | 49% | 46% | 74% | 341 |
| 3 | 48% | 50% | 65% | 337 |
| 4 | 46% | 44% | 73% | 337 |
| 5 | 49% | 44% | 77% | 261 |
| 6 | 50% | 52% | 72% | 221 |
| 7 | 49% | 42% | 67% | 200 |
| 8 | 43% | 44% | 72% | 180 |
| 9 | 43% | 50% | 59% | 180 |

**M7, độ hài lòng tự đánh giá:** phiếu khảo sát cuối thử nghiệm, thang đồng ý 1–5, đánh giá cả danh sách trộn; 32 người trả lời, 1 người bỏ qua.

| Câu | Số người | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) | Phân bố 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- |
| Nhìn chung hài lòng với các bài được gợi ý | 32 | 3,41 (0,95) | 41% | 0 / 5 / 14 / 8 / 5 |
| Các bài hợp với gu nhạc của tôi | 32 | 3,31 (0,93) | 38% | 0 / 6 / 14 / 8 / 4 |
| Tìm được bài hoặc nghệ sĩ mới mà tôi thích | 32 | 3,56 (1,16) | 56% | 3 / 1 / 10 / 11 / 7 |
| Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc | 32 | 3,47 (0,95) | 50% | 1 / 3 / 12 / 12 / 4 |

Ngoài ra: hài lòng chung ở nhóm có ít nhất 1 nghệ sĩ kho cũ 3,50 (14 người), nhóm 0 nghệ sĩ 3,33 (18 người); tương quan Spearman giữa hài lòng chung và tỷ lệ ♥ của từng người ρ = 0,52 (p = 0,002, 32 người); 4 góp ý dạng văn bản, không chấm điểm.


**Phân tích khám phá**, đặt ra sau khi đã xem dữ liệu, chỉ mang tính mô tả; các giá trị p chỉ để tham khảo.

*Cách người thử nghe.* Trong 1.535 lượt bấm nghe có ghi thời lượng, 64% dưới 5 giây và chỉ 4% đủ 20 giây: người thử nghe vài giây để nhận ra bài rồi đánh giá. Vì vậy metric "nghe ≥ 20 giây", chốt trước theo ngưỡng của bài báo, rất thấp và không phân biệt được các nguồn; nghiên cứu sau nên chốt trước metric "có bấm nghe".

*Bài được tương tác đầu tiên.* Vị trí 1 chiếm 72% tương tác đầu dù thứ tự đã xáo ngẫu nhiên, nên chỉ xét 84 danh sách mà tương tác đầu không ở vị trí 1 (31 người). Hiệu là tỷ lệ thực tế trừ tỷ lệ chỗ của nguồn, tính trong từng người thử:

| Nguồn | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |
| --- | --- | --- | --- |
| Mô hình chính | 26% | 49% | −25,3 điểm % (KTC 95% −36,4 … −13,5; p < 0,001) |
| Nghệ sĩ mới | 18% | 20% | 5,0 điểm % (KTC 95% −6,8 … 17,2; p = 0,433) |
| Kho mới | 56% | 31% | 20,3 điểm % (KTC 95% 5,8 … 34,8; p = 0,012) |

Bài kho mới, thường đã quen thuộc, được tương tác đầu tiên nhiều hơn tỷ lệ chỗ, cùng chiều với M1.


