# Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe nhạc

Nhóm 3 · IT4613 Hệ gợi ý · Đỗ Đức Thành, Lưu Trọng Nghĩa, Trần Trung Kiên · báo cáo ngày 10/12/2026

**Mục lục:** Lời nói đầu · 1. Giới thiệu · 2. Dữ liệu · 3. Phương pháp · 4. Thực nghiệm và kết quả · 5. Hệ thống thử nghiệm · 6. Dữ liệu, thư viện và phương pháp tham khảo · 7. Khó khăn và cách giải quyết · 8. Kết luận và hướng phát triển · Tài liệu tham khảo · Phụ lục A. Quy trình chọn tham số · Phụ lục B. Tham số đã chốt và cách chạy lại · Phụ lục C. Chi tiết phân tích tín hiệu · Phụ lục D. Chi tiết thiết kế đánh giá · Phụ lục E. Chi tiết thử nghiệm với người dùng

## Lời nói đầu

Hệ gợi ý âm nhạc giúp người nghe tìm được bài hát phù hợp trong kho nhạc hàng trăm nghìn bài. Phần lớn lượt nghe là
nghe lại các bài quen thuộc, nên giá trị chính của hệ gợi ý nằm ở việc giới thiệu những bài người dùng chưa từng nghe
nhưng vẫn phù hợp với sở thích. Báo cáo này trình bày đề tài *Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe
nhạc* của Nhóm 03, học phần IT4613 Hệ gợi ý.

Trên bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM gồm 814 người dùng trong giai đoạn 2005–2009, nhóm xây dựng một
mô hình lai có trọng số gồm Implicit ALS với time-decay, ưa thích nghệ sĩ, ItemKNN theo phiên và xích Markov bậc 1,
bổ sung nghệ sĩ tương tự và thể loại từ Deezer để hỗ trợ người dùng mới. Mô hình được đánh giá offline theo ba kịch
bản với dữ liệu chia theo thời gian và tham số chọn trên tập validation. Ở kịch bản giữa phiên, NDCG@10 của mô hình
gấp 2,4 lần baseline mạnh nhất; theo protocol của nghiên cứu [1], mô hình đạt NDCG@10 cao hơn mô hình ngôn ngữ lớn
đa phương thức của nghiên cứu đó. Nhóm cũng xây dựng ứng dụng web gợi ý theo thời gian thực và thử nghiệm với 53
người dùng. Kết quả thử nghiệm cho thấy giới hạn lớn nhất nằm ở độ cũ của dữ liệu, còn giả thuyết so sánh mô hình
chính với gợi ý nghệ sĩ mới chưa đủ bằng chứng để kết luận.

Nhóm xin chân thành cảm ơn PGS.TS. Nguyễn Thị Kim Anh đã hướng dẫn nhóm trong suốt quá trình thực hiện đề tài, và
cảm ơn các bạn sinh viên đã tham gia thử nghiệm ứng dụng.

**Từ khóa:** hệ gợi ý âm nhạc, lọc cộng tác, phản hồi ngầm, Implicit ALS, gợi ý theo phiên, mô hình lai, cold-start,
long tail, thử nghiệm với người dùng.

## Phân công công việc

| STT | Họ và tên | MSSV | Nhiệm vụ |
| --- | --- | --- | --- |
| 1 | Đỗ Đức Thành | 20235222 | Phân tích bài toán; thiết kế kịch bản đánh giá A, B, C và quy tắc chống rò rỉ dữ liệu; cài đặt Implicit ALS với time-decay, các thành phần ưa thích nghệ sĩ, gợi ý theo phiên và lai ghép có trọng số; chọn tham số, so sánh với baseline và thực hiện ablation; xây dựng API gợi ý; thiết kế và phân tích thử nghiệm với người dùng |
| 2 | Lưu Trọng Nghĩa | 20235178 | Tiền xử lý và thống kê dữ liệu; phân tích tín hiệu cho lọc cộng tác; xây dựng kho bài mới và các thành phần nghệ sĩ tương tự, thể loại từ Deezer; đánh giá long tail và người dùng mới |
| 3 | Trần Trung Kiên | 20235130 | Thu thập dữ liệu ban đầu; xây dựng giao diện web và chế độ thử nghiệm của ứng dụng; triển khai ứng dụng và hỗ trợ người thử |
| | Cả nhóm | | Viết báo cáo và chuẩn bị slide thuyết trình |

## 1. Giới thiệu

### 1.1 Bối cảnh

Người dùng dịch vụ nghe nhạc trực tuyến thường chỉ nghe một phần rất nhỏ của kho bài hát, và phần lớn là nghe lại
các bài quen thuộc: trong bộ dữ liệu của nhóm, 59,56% lượt nghe là nghe lại. Vì vậy, giá trị chính của hệ gợi ý là
giúp người dùng tìm được những bài chưa từng nghe nhưng vẫn phù hợp với sở thích. Bài toán này khó vì ba lý do.
Thứ nhất, dữ liệu chỉ có phản hồi ngầm dưới dạng lượt nghe. Thứ hai, lượt nghe tập trung vào số ít bài phổ biến,
trong khi phần lớn kho bài nằm ở long tail, nơi lọc cộng tác thiếu dữ liệu. Thứ ba, sở thích thay đổi theo thời gian
và theo từng phiên nghe.

Nhóm sử dụng bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM, gồm lịch sử nghe của 814 người dùng trong giai đoạn
2005–2009. Kết quả của một nghiên cứu gần đây [1], sử dụng mô hình ngôn ngữ lớn đa phương thức để dự
đoán bài nghe tiếp theo trên cùng bộ dữ liệu, được dùng làm một mốc so sánh.

### 1.2 Bài toán

Với một người dùng ở đầu hoặc giữa một phiên nghe, hệ thống trả về 10 bài người dùng chưa từng nghe, xếp hạng theo
khả năng được nghe trong phiên đó, và cập nhật danh sách sau mỗi bài người dùng nghe. Với người dùng mới chưa có lịch
sử, hệ thống gợi ý dựa trên một vài nghệ sĩ hoặc bài hát do họ tự chọn.

| | Nội dung |
| --- | --- |
| Đầu vào | Lịch sử nghe của người dùng gồm bài, nghệ sĩ, thời điểm và các bài đã nghe trong phiên hiện tại; hoặc các nghệ sĩ, bài hát do người dùng mới chọn |
| Đầu ra | 10 bài người dùng chưa nghe, đã được xếp hạng, mỗi bài kèm lý do gợi ý |

*Ràng buộc.*

- Chỉ dùng phản hồi ngầm. Dữ liệu được chia theo thời gian, chỉ dùng dữ liệu quá khứ để dự đoán tương lai.
- Tập ứng viên là toàn bộ kho 382.727 bài, trừ các bài người dùng đã nghe.
- Mỗi yêu cầu gợi ý được trả lời trong vòng dưới 0,1 giây.

### 1.3 Phạm vi và đóng góp

- Phân tích dữ liệu, bias của dữ liệu và các nguồn tín hiệu cho lọc cộng tác: dữ liệu mới, nghệ sĩ, phiên, thứ
  tự nghe, độ mới, giờ nghe, nội dung, thể loại (chương 2).
- Xây dựng mô hình lai có trọng số gồm Implicit ALS với time-decay và ngữ cảnh khung giờ, ưa thích nghệ sĩ,
  ItemKNN theo phiên, xích Markov bậc 1, nghệ sĩ tương tự và thể loại từ Deezer, kết hợp huấn luyện lại với dữ liệu
  mới (chương 3).
- Đánh giá offline theo ba kịch bản, so sánh với các baseline và với nghiên cứu nêu trên; thử nghiệm với người dùng
  thực (chương 4).
- Xây dựng ứng dụng web gợi ý theo thời gian thực với ba chế độ: chính xác, cân bằng và khám phá (chương 5).

## 2. Dữ liệu

Mọi thống kê trong chương này được tính trên toàn bộ bộ dữ liệu MMMR-Data-LLM.

### 2.1 Quy mô và chất lượng

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe / cặp người dùng–bài khác nhau | 4.213.960 / 1.704.234 |
| Độ thưa ma trận người dùng × bài | 99,45% (người dùng × nghệ sĩ: 98,99%) |
| Phiên | 421.396; tác giả bộ dữ liệu cắt cố định 10 lượt mỗi phiên, hai phiên cách nhau > 20 phút |
| Lượt nghe lại bài đã nghe | 59,56% |
| Thời gian | 14/02/2005 – 19/06/2009 |
| Dòng thiếu giá trị / dòng trùng lặp | 0 / 0 |

Mỗi bài được định danh bằng cặp nghệ sĩ và tên bài đã chuẩn hóa, vì `track_id` không nhất quán: 1.014 khóa ứng với
nhiều id. Hai trường `track_index` và `completion_ratio` thiếu lần lượt 24,97% và 32,36% giá trị nên không được sử
dụng.

![Lượt nghe theo tháng và hai mốc chia dữ liệu (mục 4.1)](statistics/fig/monthly.png)

### 2.2 Phân bố và long tail

![Số bài mỗi người dùng nghe và số người nghe mỗi bài](statistics/fig/distributions.png)

- *39,7% số bài chỉ có 1 người nghe*; hệ số Gini của số lượt nghe mỗi bài là 0,64, và 10% bài phổ biến nhất
  chiếm 54,4% lượt nghe.
- 54,6% cặp người dùng–bài chỉ có 1 lượt nghe.

![Long tail](statistics/cf/long_tail.png)

### 2.3 Mục tiêu "bài mới" và giới hạn của CF

![Đáp án bài mới trong tập kiểm tra theo số người nghe trong train](statistics/fig/test_target_support.png)

- 23,8% phiên không có bài mới; các phiên còn lại có trung vị 3 bài mới.
- Chỉ 4,45% đáp án thuộc 1.000 bài phổ biến nhất trong train, nên MostPop cho kết quả thấp.
- *64,4% đáp án thuộc nghệ sĩ người dùng đã nghe* (mục 2.5).
- Sở thích thay đổi theo thời gian: trung vị hệ số Jaccard giữa tập nghệ sĩ của người dùng trong train và trong tập
  kiểm tra là 0,157.
- Nếu chỉ giữ các bài có ≥ 5 người nghe thì chỉ còn 48% đáp án có thể được gợi ý, vì vậy tập ứng viên là toàn bộ
  kho.

### 2.4 Hạn chế và bias của dữ liệu

- *Popularity bias:* 10% số bài chiếm 54,4% lượt nghe, Gini 0,64; 39,7% số bài chỉ có 1 người nghe.
- *Exposure bias:* dữ liệu không có phản hồi âm hay nhật ký hiển thị, nên một bài chưa được nghe có thể do người dùng chưa thấy hoặc không thích.
- *Position bias, nghe theo album:* 51,7% cặp lượt nghe liền nhau thuộc cùng nghệ sĩ; bài kế tiếp phổ biến nhất chiếm trung bình 35,7% lượt chuyển tiếp.
- *Phiên cắt cố định:* mọi phiên có đúng 10 lượt, không phản ánh độ dài thật của phiên nghe.
- *Nghe lại:* 59,6% lượt nghe là bài đã từng nghe.
- *Feedback loop:* một phần lượt nghe đến từ radio và gợi ý của Last.fm thời đó.
- *Mức hoạt động lệch:* 10% người dùng chiếm 32,2% lượt nghe, trong khi 50% người dùng ít nghe nhất chỉ chiếm 17,1%.
- *Dữ liệu cũ và nhỏ:* chỉ có 814 người dùng; nhật ký thuộc giai đoạn 2005–2009, với 82% lượt nghe nằm trong 2006–2008.

### 2.5 Phân tích tín hiệu cho lọc cộng tác

Mỗi nguồn dữ liệu được kiểm tra bằng một số đo cho biết nguồn đó có mang tín hiệu hay không. Phân tích chỉ dùng train trước 08/06/2008 và truy vấn validation (A: 596, B: 595), không dùng đáp án của tập kiểm tra.

| Nguồn | Số đo chính trên validation | Tín hiệu | Thành phần |
| --- | --- | --- | --- |
| D1 dữ liệu mới | 17,8% đáp án A chưa có trong dữ liệu học | Có | Huấn luyện lại (3.5) |
| D2 nghệ sĩ | 59,3% (A) / 75,2% (B) đáp án thuộc nghệ sĩ người dùng đã nghe | Mạnh | Ưa thích nghệ sĩ (3.3) |
| D3 phiên | 46,7% đáp án B cùng nghệ sĩ với 3 bài đầu phiên; 7,7% đáp án A cùng nghệ sĩ với phiên trước | Mạnh ở B | ItemKNN theo phiên (3.4) |
| D3c thứ tự | 22,5% bài kế tiếp trùng với bài đi sau phổ biến nhất trong train | Mạnh | Xích Markov bậc 1 (3.4) |
| D4 độ mới | 32,1% đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất, 59,3% trong toàn bộ lịch sử | Vừa | Time-decay (3.2) |
| D5 giờ nghe | Cosine phân bố nghệ sĩ cùng khung giờ 0,590, khác khung 0,545 | Yếu | Lọc trước theo khung giờ (3.2) |
| D6 nội dung | Phủ 13,0% số bài, 21,1% đáp án B chưa có dữ liệu học | Hẹp, rủi ro rò rỉ | Không dùng |
| D7 thể loại, nghệ sĩ tương tự | 95,9% trong 16.145 nghệ sĩ khớp Deezer; phủ cả bài ít người nghe | Có ích khi thiếu lịch sử | Nghệ sĩ tương tự, thể loại (3.7) |

Hai tín hiệu mạnh nhất là nghệ sĩ người dùng đã nghe và ngữ cảnh phiên hiện tại: phần lớn bài mới thuộc nghệ sĩ quen thuộc, và ba bài đầu phiên dự báo bài tiếp theo tốt hơn nhiều so với các phiên trước, nên kịch bản B dễ hơn kịch bản A. Việc người dùng nghe lặp lại theo thứ tự album hoặc playlist khiến xích Markov trở thành tín hiệu mạnh ở kịch bản C. Nội dung bài hát chủ yếu phủ các bài phổ biến, nơi CF đã có đủ dữ liệu, đồng thời có rủi ro rò rỉ nên không được sử dụng. Mỗi nguồn có tín hiệu tương ứng với một thành phần trong chương 3; đóng góp của từng thành phần được trình bày ở mục 4.3 và số đo chi tiết ở Phụ lục C.

## 3. Phương pháp

### 3.1 Tổng quan

*Mô hình lai có trọng số* của nhóm gồm các thành phần sau.

| Phương pháp | Vấn đề giải quyết | Nguồn dữ liệu | Bài giảng |
| --- | --- | --- | --- |
| Implicit ALS với time-decay và lọc trước theo khung giờ | Phản hồi ngầm; sở thích thay đổi theo thời gian và theo giờ trong ngày | Lịch sử nghe, D4, D5 | L2–L4 |
| Ưa thích nghệ sĩ | Phần lớn đáp án thuộc nghệ sĩ người dùng đã nghe | D2 | L4 |
| Vector phiên, ItemKNN theo phiên, xích Markov bậc 1 | Cập nhật gợi ý ngay sau mỗi bài | D3 | L6 |
| Huấn luyện lại với dữ liệu mới | Bài và người dùng xuất hiện sau mốc học | D1 | L2–L3 |
| Nghệ sĩ tương tự, thể loại (mục 3.7) | Người dùng mới | D7 | L4, L7 |
| Lai ghép có trọng số | Kết hợp các thành phần trên | Tất cả | L7 |

Mỗi thành phần chỉ được giữ lại khi có tín hiệu trong dữ liệu (mục 2.5) và làm tăng NDCG@10 trên validation
(Phụ lục A).

![Luồng chấm điểm của mô hình lai](results/figures/flow_pipeline.png)

### 3.2 Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS [2] học vector người dùng $\mathbf{u}$ và vector bài $\mathbf{v}_i$ với độ tin cậy
$c_{ui} = 1 + \alpha \log(1 + r_{ui})$, trong đó $r_{ui}$ là số lượt nghe và mỗi lượt được nhân trọng số time-decay
$\exp(-\Delta t / \tau)$, với $\Delta t$ là tuổi của lượt nghe tính theo ngày (D4). Fold-in tính vector người dùng từ một danh sách lượt nghe và giữ nguyên vector bài.
*Lọc trước theo ngữ cảnh (D5):* $\mathbf{u}_{\text{slot}}$ là vector fold-in từ các lượt nghe trước đó thuộc cùng khung 6 giờ và
cùng loại ngày với thời điểm gợi ý. Thành phần ALS đóng góp điểm $z(\mathbf{u}_t^\top \mathbf{v}_i)$, trong đó $z(\cdot)$ là chuẩn hóa z theo từng truy vấn;
thành phần này không chấm điểm được bài chưa có trong dữ liệu học.

### 3.3 Ưa thích nghệ sĩ

*Ưa thích nghệ sĩ (D2)* kết hợp phân bố nghệ sĩ $P$ trên ba cửa sổ thời gian, nhờ đó chấm điểm được cả những bài
chưa có dữ liệu học của nghệ sĩ quen thuộc:

$$\text{aff}(a) = P_{\text{hist}}(a) + w_{\text{recent}}\, P_{\text{prev}}(a) + w_{\text{prefix}}\, P_{\text{sess}}(a)$$

Trong đó $P_{\text{hist}}$, $P_{\text{prev}}$ và $P_{\text{sess}}$ lần lượt là phân bố nghệ sĩ trong toàn bộ lịch sử,
trong $N$ phiên trước và trong phiên hiện tại; $w_{\text{recent}}$ và $w_{\text{prefix}}$ ứng với tham số `art_recent`
và `art_prefix` ở Phụ lục A.

### 3.4 Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài của phiên hiện tại và N phiên trước đó (D3).

- *Vector phiên (D3a):* $\mathbf{u}_t = (1-\gamma)\left[(1-\lambda)\,\mathbf{u} + \lambda\,\mathbf{u}_{\text{sess}}\right] + \gamma\,\mathbf{u}_{\text{slot}}$, trong đó $\mathbf{u}_{\text{sess}}$ là vector fold-in
  từ ngữ cảnh phiên.
- *ItemKNN theo phiên (D3b)* [3], [4]: $\text{knn}(i) = \sum_{j \in S} \text{sim}(j, i)$, lấy tổng
  trên các bài $j$ của ngữ cảnh phiên $S$; $\text{sim}$ là độ tương đồng cosine theo đồng xuất hiện trong các phiên của dữ liệu
  học, giữ 100 láng giềng cho mỗi bài.
- *Xích Markov bậc 1 (D3c)* [5]: $T[j, i]$ là số lần bài $i$ được nghe ngay sau bài $j$
  trong các phiên của dữ liệu học.

### 3.5 Huấn luyện lại với dữ liệu mới

*D1:* trước khi chấm tập kiểm tra, ALS, ItemKNN và xích Markov được huấn luyện lại trên train + validation với bộ
tham số đã chọn (mục 4.3).

### 3.6 Lai ghép có trọng số

$$\begin{aligned} \text{score}(u, i) ={}& w_{\text{als}}\, z(\mathbf{u}_t^\top \mathbf{v}_i) + w_{\text{art}} \log\big(\text{aff}(\text{artist}(i)) + \varepsilon\big) + w_{\text{knn}}\, \text{knn}(i) \\ &+ w_{\text{mk}} \log\big(1 + T[j_{\text{last}}, i]\big) + w_{\text{rep}} \log(1 + n_{ui}) + w_{\text{pop}} \log\big(1 + \text{pop}(i)\big) \end{aligned}$$

Trong đó $j_{\text{last}}$ là bài vừa nghe, $n_{ui}$ là số lần người dùng đã nghe bài $i$ (chỉ dùng ở kịch bản C) và
$\text{pop}(i)$ là số lượt nghe của bài $i$ trong dữ liệu học; các trọng số $w$ ứng với tham số `als_w`, `art_w`,
`knn_w`, `mk_w`, `rep_w`, `pop_w` ở Phụ lục A. Mô hình áp dụng ba kiểu lai theo bài giảng L7 [6] và Burke [7]:

1. *Lai song song có trọng số:* một bộ trọng số chung, được chọn bằng tìm kiếm lưới trên validation
   (Phụ lục A).
2. *Lai chuyển dịch:* dùng bộ trọng số A khi phiên chưa có bài nào và chuyển sang bộ B từ bài đầu tiên (mục 4.4).
3. *Lai kết hợp ở giao diện:* chế độ cân bằng và chế độ khám phá dành các vị trí cuối danh sách cho nghệ sĩ mới
   (mục 5.4).

### 3.7 Nghệ sĩ tương tự và thể loại

Thành phần nghệ sĩ ở mục 3.3, $w_{\text{art}} \log\big(\text{aff}(a) + 10^{-5}\big)$, phạt rất nặng các nghệ sĩ chưa nghe, nên người dùng mới chỉ nhận được bài của 2–3 nghệ sĩ đã chọn. Nhóm bổ sung hai nguồn tri thức nội dung (L4) lấy từ Deezer API:

- *Nghệ sĩ tương tự (β):* $\text{aff}' = \text{aff} + \beta\, \text{aff}\, S$, với $S[a, b] = 1 - (\text{rank}_a(b) - 1)/20$, trong đó $\text{rank}_a(b)$ là thứ hạng của $b$ trong 20 nghệ sĩ “related” của $a$ trên Deezer; $S$ được đối xứng hóa bằng max. Tham số `art_eps` thay cho hằng số $10^{-5}$ và quy định mức phạt đối với nghệ sĩ chưa nghe.
- *Hồ sơ thể loại (gen_w):* $w_{\text{gen}} \cos(\text{aff}\, G, G[a])$, trong đó $G$ là ma trận nghệ sĩ – thể loại theo 20 thể loại gốc của Deezer (*coarse*) hoặc các thể loại này ghép thêm genre/tag của bộ dữ liệu (*fine*).
- *w_song:* trọng số của bài được chọn ở biểu mẫu so với các bài nổi bật của nghệ sĩ được chọn, chỉ áp dụng cho người dùng mới.

95,9% trong số 16.145 nghệ sĩ có nhiều người nghe được khớp với Deezer. Tham số được chọn trên validation:

| Tình huống | β | gen_w | art_eps |
| --- | --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| B — giữa phiên, có lịch sử | 0 | 0 | 10⁻⁵ |
| Acold — người mới, đầu phiên | 4 | 0,5 (fine) | 10⁻³ |
| Bcold — người mới, giữa phiên | 0,25 | 0,5 (coarse) | 10⁻⁵ |
| C — bài kế tiếp | 0 | 4 (coarse) | 10⁻⁵ |

Các trọng số ở mục 3.2–3.5 được chọn lại đồng thời.

## 4. Thực nghiệm và kết quả

### 4.1 Thiết lập thực nghiệm

Kết quả của ba kịch bản được báo cáo riêng. Trong mỗi kịch bản, mọi mô hình được đánh giá trên cùng tập truy vấn, đáp án và danh sách ứng viên.

| Kịch bản | Thời điểm gợi ý | Đáp án | Danh sách ứng viên | Độ đo |
| --- | --- | --- | --- | --- |
| A — đầu phiên | Khi người dùng mở phiên mới | Các bài trong phiên mà người dùng chưa từng nghe | Toàn kho 382.727 bài trừ bài đã nghe | Recall@10, NDCG@10 |
| B — giữa phiên | Sau 3 lượt đầu phiên | Các bài chưa từng nghe ở lượt 4–10 | Như A | Như A |
| C — protocol bài báo | Trước một lượt trong phiên | Bài kế tiếp, có thể là bài đã nghe | Top-50K bài phổ biến hoặc toàn kho | Recall@K, NDCG@K, K ∈ {5, 10, 20} |

*Chia dữ liệu.* Các phiên được sắp theo thời điểm bắt đầu và được gán trọn vẹn vào một phần theo hai mốc
T1 = 08/06/2008 và T2 = 30/11/2008 (phân vị 70% và 85%): train gồm 294.971 phiên, validation 63.194 phiên, tập
kiểm tra 63.210 phiên; 21 phiên cắt ngang mốc bị loại. Tham số của mỗi kịch bản được chọn theo NDCG@10 trên
validation (Phụ lục A); sau đó mô hình được huấn luyện lại trên train + validation và chấm trên tập kiểm tra đúng
một lần. Mọi thống kê chỉ được tính từ dữ liệu học trước mốc, và các quy tắc chống rò rỉ dữ liệu được kiểm thử tự
động (Phụ lục D.2).

![Chia dữ liệu theo thời gian và quy trình đánh giá](results/figures/flow_split.png)

*Truy vấn và độ đo.* Mỗi người dùng có một truy vấn ở kịch bản A và một truy vấn ở kịch bản B, ứng với phiên đầu
tiên trong đoạn đánh giá có ít nhất một đáp án (Phụ lục D.1). Độ đo chính là Recall@10 và NDCG@10, lấy trung bình
theo truy vấn, với IDCG tính trên toàn bộ đáp án; HitRate@10, MRR@10 và catalog coverage là độ đo phụ. KTC 95% được
ước lượng bằng bootstrap theo người dùng. Do mỗi truy vấn chỉ có vài đáp án giữa hàng trăm nghìn ứng viên, NDCG@10
có giá trị nhỏ và chỉ nên so sánh trong cùng một kịch bản.

*Kịch bản C* tái hiện protocol của Kandagatla và cộng sự [1]: mốc kiểm tra là phân vị 90% thời điểm
các lượt nghe (26/01/2009), validation gồm 81 người dùng chọn ngẫu nhiên. Bài báo không nêu rõ vị trí cần dự đoán
và tập ứng viên; phương án chính của nhóm dự đoán lượt cuối phiên trên Top-50K bài nhiều lượt nghe nhất trong dữ
liệu học (Phụ lục D.3), nên phép so sánh với Bảng 5 của bài báo chỉ mang tính gần đúng.

*Người dùng mới và bước chọn tham số cuối.* Acold và Bcold dùng truy vấn và đáp án của A và B nhưng ẩn lịch sử nghe, thay bằng biểu mẫu gồm 3 nghệ sĩ và 3 bài được nghe nhiều nhất trong phần lịch sử đã ẩn; vector ALS của người dùng được tính bằng fold-in từ các lựa chọn này. Bước cuối chọn tham số nghệ sĩ tương tự, thể loại và các trọng số khác cho từng tình huống, chỉ dựa trên validation. Số cấu hình đã thử: A 140, B 167, Acold 644, Bcold 887, C 171.

### 4.2 So sánh với baseline

ALS gốc là Implicit ALS với bộ tham số tốt nhất trên validation. Mỗi mô hình được đánh giá một lần trên tập kiểm tra, gồm 646 truy vấn ở mỗi kịch bản.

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

**Kịch bản B.** NDCG@10 của mô hình lai cao gấp 2,4 lần baseline mạnh nhất, và KTC 95% của mô hình lai không giao với KTC của bất kỳ baseline nào.

**Kịch bản A.** NDCG@10 của mô hình lai chỉ cao hơn ItemKNN theo phiên 0,0022. Hai KTC 95% giao nhau, và không thể thực hiện kiểm định cặp vì kết quả theo từng truy vấn không được lưu, nên mức tăng so với baseline mạnh nhất ở A chưa được khẳng định. So với ALS gốc, KTC của mô hình lai tách biệt ở cả A và B.

**ALS gốc đạt kết quả thấp** vì mô hình hóa sở thích dài hạn, trong khi đáp án ở A và B là các bài người dùng chưa từng nghe. Theo Ludewig và Jannach [4], phương pháp láng giềng theo phiên thường đạt kết quả ngang bằng hoặc tốt hơn các mô hình phức tạp.

#### Kịch bản C: so với bài báo

Phương án chính dự đoán lượt cuối của phiên, gồm 42.130 truy vấn. Đường ngang trong hình là kết quả fine-tune tốt nhất mà bài báo công bố ở Bảng 5, đạt được với LLaMA-2-13B.

![Kịch bản C so với bài báo](results/figures/c_vs_paper.png)

Trên Top-50K, mô hình lai cao hơn bài báo theo NDCG@10 nhưng thấp hơn theo Recall@10, một phần vì đáp án nằm ngoài Top-50K luôn bị tính là trượt. Trên toàn kho, mô hình lai cao hơn ở cả hai độ đo. Chỉ riêng xích Markov bậc 1 đã đạt NDCG@10 0,174 trên Top-50K, cao hơn mức 0,158 của bài báo. Như vậy, lợi thế ở kịch bản C phần lớn đến từ thứ tự nghe theo album hoặc playlist, trong khi bài báo không so sánh với baseline tuần tự.

### 4.3 Đóng góp của từng thành phần

Các thành phần được thêm lần lượt vào Implicit ALS, mỗi thành phần với trọng số tốt nhất trên validation. Thành phần không cải thiện kết quả nhận trọng số 0, tức bị loại. Thanh cuối cùng ứng với bước tinh chỉnh đồng thời (Phụ lục A.4).

![Đóng góp của từng thành phần](results/figures/ablation_AB.png)

Ở A và B, thành phần ưa thích nghệ sĩ mang lại mức tăng lớn nhất, tiếp theo là ItemKNN theo phiên. Ở C, xích Markov bậc 1 là thành phần đóng góp chính.

*Nghệ sĩ tương tự và thể loại* được thêm ở bước cuối, sau khi bộ trọng số trước đó đã được đánh giá trên tập kiểm tra. Ở A và B, validation chọn trọng số bằng 0 cho cả hai thành phần; so với bộ trọng số trước đó, NDCG@10 trên tập kiểm tra ở A thay đổi −0,0001 [−0,0008; 0,0005], còn ở B tăng +0,0064 [0,0027; 0,0104] nhờ giảm trọng số xích Markov từ 1 xuống 0,5. Ở C, thể loại nhận trọng số 4, NDCG@10 tăng +0,0026 [0,0021; 0,0031] trên Top-50K và +0,0077 [0,0069; 0,0085] trên toàn kho. Các KTC này được lấy mẫu lại theo truy vấn nên có thể hẹp hơn thực tế.

Với bộ trọng số trước bước cuối, việc huấn luyện lại trên train + validation nâng NDCG@10 trên tập kiểm tra từ 0,0166 lên 0,0200 ở A và từ 0,1699 lên 0,2174 ở B, một phần do số truy vấn tăng từ 580 lên 646.

### 4.4 Cập nhật gợi ý trong phiên

Hình dưới đây đo trên tập validation với k = 0…5 bài đã nghe trong phiên; đáp án là các bài mới ở vị trí k+1…10, trên 516 truy vấn chung.

![Gợi ý theo số bài đã nghe](results/figures/session_curve.png)

Chỉ một bài đầu phiên đã làm NDCG@10 tăng khoảng 8 lần; các bài tiếp theo tiếp tục cải thiện nhưng với mức tăng giảm dần. Dùng tham số riêng cho k = 1, 2, 5 chỉ tăng tối đa 1,5%, và đây là cận trên lạc quan vì tham số được chọn trên chính các truy vấn này; KTC 95% bootstrap cặp chỉ loại trừ 0 ở k = 2. Vì vậy, ứng dụng giữ một bộ tham số B cho mọi k ≥ 1.

### 4.5 Long tail và popularity bias

Ở B, 20,4% số đáp án là bài có không quá 1 người nghe trong dữ liệu học. Hình dưới đây đo trên tập kiểm tra với bộ trọng số trước bước cuối nêu ở mục 4.3.

![Long tail](results/figures/longtail_AB.png)

ALS gốc chỉ gợi ý đúng các bài có từ 10 người nghe trở lên, trong khi mô hình lai gợi ý đúng cả bài có 1–9 người nghe và một phần bài chưa có ai nghe nhờ chấm điểm thông qua nghệ sĩ.

*Hiệu chỉnh popularity bias của metric.* Recall SNIPS [8] gán cho mỗi đáp án trọng số $1/p_i$ với $p_i \propto (n_i + 1)^{\gamma}$, trong đó $n_i$ là số người nghe bài $i$ trong dữ liệu học; xác suất hiển thị được xấp xỉ theo độ phổ biến vì dữ liệu không có nhật ký hiển thị. Khi $\gamma = 0$, độ đo trở về Recall thông thường.

![Recall@10 hiệu chỉnh IPS](results/figures/l8_ips_bias.png)

Thứ hạng các mô hình không đổi khi γ tăng, nên vị trí dẫn đầu của mô hình lai của nhóm không đến từ popularity bias của metric. ALS gốc giảm mạnh nhất, −28% ở A và −45% ở B, so với −16% và −9% của mô hình lai.

*Hai mặt của bias.* Nghe theo album là hành vi thật nên mô hình cần học, nhưng hệ quả là xu hướng chỉ gợi ý nghệ sĩ quen. Trên tập kiểm tra, 100% gợi ý của mô hình lai của nhóm thuộc nghệ sĩ đã nghe, trong khi 36% (A) và 25% (B) đáp án là nghệ sĩ mới; bài long tail chiếm 41% và 47% số gợi ý so với 58% và 57% số đáp án. Nguyên nhân là thành phần nghệ sĩ (mục 3.3) trừ khoảng 46 điểm đối với nghệ sĩ chưa nghe; chế độ khám phá (mục 5.4) được thiết kế để bù đắp hạn chế này.

### 4.6 Người dùng mới

Bảng dưới đây so sánh mô hình chính với bộ trọng số trước bước cuối (mục 4.3) theo NDCG@10 trên tập kiểm tra, với 646 truy vấn ở mỗi tình huống và KTC 95% bootstrap theo truy vấn. Hai cột cuối ghi giá trị trước → sau.

| Tình huống | Trước bước cuối | Mô hình chính | Hiệu [KTC 95%] | Số nghệ sĩ trong top-10 | Bài của nghệ sĩ chưa biết |
| --- | --- | --- | --- | --- | --- |
| Acold — người mới, đầu phiên | 0,0035 | 0,0049 | 0,0015 [−0,0016; 0,0057] | 1,95 → 3,66 | 0% → 56% |
| Bcold — người mới, giữa phiên | 0,2169 | 0,2223 | 0,0055 [0,0014; 0,0096] | 1,48 → 1,50 | 0% → 1% |

- *Bcold:* mức tăng nhỏ nhưng có ý nghĩa thống kê; mô hình chính cao hơn ở 12/12 cách điền biểu mẫu khác nhau trên validation.
- *Acold:* mức tăng NDCG@10 không có ý nghĩa thống kê vì chỉ khoảng 1% truy vấn có bài được gợi ý đúng. Tuy vậy, mô hình chính gợi ý đúng bài của nghệ sĩ mới ở 8 truy vấn so với 0 (kiểm định dấu, p ≈ 0,008), cho thấy thành phần nghệ sĩ tương tự tìm được nghệ sĩ mới phù hợp với sở thích người dùng. Mô hình chính cao hơn ở 8/12 cách điền biểu mẫu và ngang bằng khi biểu mẫu được chọn ngẫu nhiên.

Chỉ sau một bài trong phiên, chất lượng gợi ý cho người dùng mới đã gần bằng người dùng có lịch sử; khó khăn chủ yếu nằm ở thời điểm người dùng chưa nghe bài nào.

![Người mới theo số bài đã nghe](results/figures/session_curve_cold.png)

### 4.7 Thử nghiệm với người dùng

*Thiết kế.* Người thử là sinh viên 18–30 tuổi ngoài nhóm. Mỗi người chọn 3 nghệ sĩ và 3 bài yêu thích, rồi trải qua 5–10 vòng. Ở mỗi vòng, người thử đánh giá 10 bài bằng thích (♥) hoặc không thích (⊘), có thể nghe thử 30 giây, và bấm + để đưa một bài vào phiên và nhận danh sách mới; cuối buổi là phiếu hài lòng 4 câu. Mỗi danh sách 5 + 2 + 3 được xáo ngẫu nhiên và không hiển thị nguồn: 5 bài đầu của mô hình chính từ kho 2005–2009, 2 bài kho cũ của nghệ sĩ chưa biết (mục 3.7) và 3 bài kho mới từ 2010 (mục 5.5).

![Quy trình một buổi thử nghiệm](results/figures/flow_study.png)

![Một vòng chấm bài ở chế độ thử nghiệm](app_screens/thu_nghiem_danh_sach.png)

*Giả thuyết H1*, chốt trước khi thu dữ liệu: ở người thử có ít nhất 1 nghệ sĩ kho cũ trong biểu mẫu, tỷ lệ ♥ của 5 bài mô hình chính khác tỷ lệ ♥ của 2 bài nghệ sĩ mới. Hiệu được tính trong từng người thử và kiểm định bằng kiểm định hoán vị dấu hai phía với α = 0,05, kèm KTC 95% bootstrap theo người thử.

| Kết quả H1 | Diễn giải |
| --- | --- |
| p < 0,05, mô hình chính cao hơn | Đánh giá offline phản ánh đúng; ưu tiên độ chính xác |
| p < 0,05, nghệ sĩ mới cao hơn | Đánh giá offline đánh giá thấp khám phá do exposure bias |
| p ≥ 0,05, toàn bộ KTC 95% trong ±10 điểm %, từ 8 người | Nếu có khác biệt thì nhỏ; ủng hộ chế độ 7 + 3 |
| Các trường hợp còn lại | Chưa đủ bằng chứng; không kết luận "không khác nhau" |

*Người thử.* Dữ liệu được chốt lúc 02:04 ngày 09/12: 66 mã người thử đã được cấp, trong đó 53 người chấm ít nhất một bài và được đưa vào phân tích; 40 người hoàn thành từ 5 vòng, 21 người đủ 10 vòng; 39 người mở phiếu khảo sát, 38 người trả lời. Theo số nghệ sĩ kho cũ đã chọn ở biểu mẫu, có 29 người chọn 0 nghệ sĩ, 19 người chọn 1 nghệ sĩ và 5 người chọn từ 2 nghệ sĩ; H1 được kiểm định trên 24 người có ít nhất 1 nghệ sĩ kho cũ.

**H1: chưa đủ bằng chứng.** Trên dữ liệu chốt lúc 02:04 ngày 09/12, ở 24 người thử có nghệ sĩ trong kho cũ, nghệ sĩ mới − mô hình chính = −8,8 điểm % (KTC 95% −19,2 … 1,1; p = 0,117). Nếu nghệ sĩ mới được ưa thích hơn thì mức chênh lệch không vượt quá khoảng 1,1 điểm %, nhưng chưa thể khẳng định mô hình chính tốt hơn; không tập con kiểm tra độ vững nào cho kết quả ngược chiều có ý nghĩa (danh sách đầu: chưa đủ bằng chứng, bài nghe thử được: chưa đủ bằng chứng, mọi người thử: khác biệt nhỏ; Phụ lục E).

![Tỷ lệ ♥ theo nguồn bài và nhóm người thử](results/figures/online_like_by_group.png)

**Độ hài lòng (M7)** ở mức vừa phải: 3,34/5 ở câu hài lòng chung, 3,53/5 ở câu tìm được bài hoặc nghệ sĩ mới (38 người), và có tương quan với tỷ lệ ♥ của từng người (Spearman ρ = 0,50, p = 0,002).

- **Khoảng cách với kho mới chủ yếu do độ cũ của dữ liệu:** ở người thử không có nghệ sĩ nào trong kho cũ, tỷ lệ ♥ của bài kho mới cao hơn mô hình chính 35,0 điểm (26 người, p < 0,001), còn ở người thử có nghệ sĩ trong kho cũ chỉ cao hơn 9,6 điểm (p = 0,076), chưa xác định được chiều khác biệt.
- **♥ phản ánh việc nhận ra bài quen nhiều hơn là khám phá:** trong kho mới, bài của nghệ sĩ đã biết có tỷ lệ ♥ cao hơn bài của nghệ sĩ chưa biết 16,8 điểm (p = 0,007); trung vị thời lượng mỗi lượt nghe là 3,4 giây.
- **Kết quả online không mâu thuẫn với offline:** ở người thử có sở thích âm nhạc được kho cũ bao phủ, không có dấu hiệu mô hình chính kém hơn nghệ sĩ mới. Do mẫu nhỏ, đây mới là dấu hiệu ban đầu.

## 5. Hệ thống thử nghiệm

### 5.1 Kiến trúc

![Kiến trúc hệ thống](results/figures/flow_architecture.png)

Ứng dụng web gửi yêu cầu tới API Python qua HTTP/JSON. API gồm máy chủ HTTP viết bằng thư viện chuẩn của Python,
bộ gợi ý dùng mô hình đã học sẵn, và kho bài mới cùng danh sách bài mới phát hành; API cũng ghi nhật ký phản hồi.

Hệ thống chạy trên một máy tính. Ứng dụng không lưu tệp nhạc; đoạn nghe thử được phát trực tiếp từ Deezer.

### 5.2 Chức năng và cách sử dụng

![Luồng sử dụng ứng dụng](results/figures/flow_userflow.png)

1. *Khai báo sở thích:* người dùng chọn nghệ sĩ yêu thích qua ô tìm kiếm hỗ trợ gõ không dấu hoặc từ lưới nghệ
   sĩ phổ biến, sau đó chọn bài hát yêu thích.
2. *Gợi ý đầu phiên:* hệ thống đề xuất 10 bài người dùng chưa nghe, kèm lý do gợi ý. Bài của nghệ sĩ người dùng
   chưa biết được gắn nhãn "Nghệ sĩ mới".
3. *Phản hồi:* nút ▶ phát đoạn nghe thử 30 giây, hoặc mở YouTube khi Deezer không có đoạn nghe thử. Nút ♥ / ⊘
   dùng để đánh giá bài, và bài bị ⊘ không được gợi ý lại. Nút + đưa bài vào "Phiên đang nghe".
4. *Cập nhật theo phiên:* sau mỗi bài được đưa vào phiên, danh sách gợi ý và lý do được tính lại ngay. Nút "Bắt
   đầu phiên mới" xoá phiên hiện tại.
5. *Đổi chế độ:* ba chế độ Chính xác, Cân bằng và Khám phá lần lượt dành 0, 3 và 8 vị trí cuối danh sách cho
   nghệ sĩ người dùng chưa biết; chế độ mặc định là Cân bằng (mục 5.4).
6. *Bài mới phát hành:* 5 bài phát hành gần đây lấy từ kho mới, hiển thị dưới danh sách chính và được cập nhật sau
   mỗi bài (mục 5.5).

![Bước chọn bài yêu thích sau khi chọn nghệ sĩ](app_screens/chon_bai.png)

Phản hồi, sự kiện nghe và các danh sách đã hiển thị được ghi vào nhật ký (mục 4.7).

*Gợi ý trực tuyến.*

- Ứng dụng dùng cùng công thức chấm điểm ở mục 3.6. Mô hình được học một lần trên toàn bộ nhật ký, sau đó chỉ
  fold-in vector người dùng; thời gian phản hồi là 0,03–0,08 giây.
- Trên 40 truy vấn validation của mỗi tình huống, Top-10 trùng hoàn toàn với bộ đánh giá offline và độ lệch điểm
  ≤ 7,6·10⁻⁶.
- Ứng dụng dùng bộ tham số A khi phiên còn trống, bộ B từ bài đầu tiên của phiên và Acold / Bcold cho người dùng
  mới; phiên gồm 9 bài gần nhất.
- Với người dùng mới, các bài đã chọn cùng 5 bài nổi bật của mỗi nghệ sĩ đã chọn tạo thành lịch sử giả để fold-in.
- Lý do gợi ý được lấy từ thành phần đóng góp nhiều điểm nhất, ví dụ "thường được nghe ngay sau *X*".

### 5.3 Cài đặt và chạy

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho ứng dụng một lần (~30 giây, 444 MB)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra điểm trùng với bộ đánh giá offline
.venv\Scripts\python -m scripts.app.api_server          # API: http://localhost:8000/api/health
cd frontend && npm install && npm run dev                 # ứng dụng web: http://localhost:5173
```

### 5.4 Ba chế độ gợi ý

Ở A, tăng β lên 1 làm giảm 24% NDCG trong khi chỉ 13% số bài gợi ý thuộc nghệ sĩ mới. Vì vậy, ứng dụng dành d vị trí cuối danh sách cho nghệ sĩ chưa biết, xếp hạng với tham số của Acold. Ứng dụng có ba chế độ: *mô hình chính* 10 + 0, *cân bằng* 7 + 3 là chế độ mặc định, và *khám phá* 2 + 8. NDCG@10 trên validation của từng chế độ:

| Tình huống | 10 + 0 | 7 + 3 | 2 + 8 |
| --- | --- | --- | --- |
| A | 0,0241 | 0,0226 | 0,0120 |
| B | 0,2197 | 0,2036 | 0,1254 |
| Acold | 0,0088 | 0,0083 | 0,0073 |
| Bcold | 0,2211 | 0,2074 | 0,1292 |

Chế độ 7 + 3 nâng số nghệ sĩ trong top-10 từ khoảng 1,5–2 lên 4,5. Chọn bài cho các vị trí này theo nghệ sĩ tương tự thay vì theo điểm của mô hình chính cho NDCG như nhau nhưng gợi ý các bài ít phổ biến hơn: log độ phổ biến trung bình ở A là 3,52 so với 4,59.

Hình dưới đây đo trên tập validation, với danh sách gồm tối đa m bài của nghệ sĩ quen, các vị trí còn lại dành cho nghệ sĩ mới.

![Đường đánh đổi khám phá](results/figures/explore_curve.png)

Ở B, m = 2 gợi ý đúng nghệ sĩ mới nhiều nhất nhưng chỉ giữ được 56% NDCG@10, đổi lại chỉ có thêm khoảng 1% số truy vấn được gợi ý đúng nghệ sĩ mới. Do đó, đánh giá offline gần như không đo được giá trị của khám phá.

### 5.5 Kho bài mới và khối bài mới phát hành

*Kho bài mới* được thu thập từ Deezer, phục vụ khối bài mới phát hành và phần kho mới trong thử nghiệm (mục 4.7). Kho gồm 127.694 bài của 10.716 nghệ sĩ, trong đó 98,8% số bài nghe thử được, chia thành ba tầng head, mid, tail theo số người hâm mộ trên Deezer.

| Vùng | Bài | Nghệ sĩ | Head | Mid | Tail |
| --- | --- | --- | --- | --- | --- |
| Bài mới của nghệ sĩ kho cũ | 30.328 | 1.821 | — | — | — |
| Âu Mỹ | 67.617 | 6.615 | 8.602 | 26.378 | 32.637 |
| K-pop | 10.757 | 1.244 | 900 | 2.201 | 7.656 |
| V-pop | 2.177 | 247 | 235 | 403 | 1.539 |
| Quốc tế, không tiếng Anh | 16.815 | 789 | 16.807 | 0 | 8 |

Kho lệch về nhạc Pháp và có ít V-pop; kho này không được dùng trong đánh giá offline.

Bài kho mới chưa có lượt nghe nên được chấm điểm theo mục 3.7 với tham số của Acold:

$$\text{score}(i) = w_{\text{art}} \log\Big(P[X] + \beta \sum_{Y} S[X, Y]\, P[Y] + \varepsilon_{\text{art}}\Big) + w_{\text{gen}} \cos(\mathbf{g}_u, G[X]) + 0{,}1 \log\big(1 + \text{rank}_{\text{Deezer}}(i)\big)$$

Trong đó $X$ là nghệ sĩ của bài $i$, $\varepsilon_{\text{art}}$ ứng với `art_eps`, $\mathbf{g}_u$ là hồ sơ thể loại của người dùng và $P$ là hồ sơ nghệ sĩ của người dùng, với mỗi nghệ sĩ trong phiên được cộng 2 lần; số hạng cuối dùng để xếp hạng các bài của cùng một nghệ sĩ, và mỗi nghệ sĩ có tối đa 1 bài. Nghệ sĩ người dùng chọn nếu chỉ có trong kho mới sẽ được ánh xạ sang tối đa 3 nghệ sĩ tương tự trong kho cũ; nếu không có nghệ sĩ tương tự thì ánh xạ theo thể loại.

## 6. Dữ liệu, thư viện và phương pháp tham khảo

### 6.1 Dữ liệu

| Dữ liệu | Nguồn | Mục đích sử dụng |
| --- | --- | --- |
| MMMR-Data-LLM, tệp `user_sessions_with_completion.csv` | Kandagatla và cộng sự [1]; bản trên Zenodo, đã đối chiếu MD5; nhật ký gốc LastFM-1K của Celma [9] | Huấn luyện và đánh giá; đối chiếu với Bảng 5 của bài báo ở kịch bản C |
| Deezer API công khai `api.deezer.com` | Deezer [10]; sử dụng phi thương mại, có ghi nguồn trên giao diện | Nghệ sĩ tương tự và thể loại; kho 127 nghìn bài mới; đoạn nghe thử 30 giây. Chỉ lưu metadata và mã bài |

### 6.2 Thư viện phần mềm

| Thư viện | Phiên bản | Mục đích sử dụng |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR |
| numpy, scipy, pandas | 2.2.6, 1.15.3, 2.3.3 | Ma trận thưa, chấm điểm, xử lý nhật ký |
| matplotlib, markdown-it-py | 3.10.9, 4.3.0 | Biểu đồ, xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử tự động |
| Python `http.server` | 3.10 | API cho ứng dụng |

Danh sách phiên bản đầy đủ có trong `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

### 6.3 Phương pháp tham khảo

| Phương pháp | Tài liệu | Sử dụng tại |
| --- | --- | --- |
| Implicit ALS | Hu, Koren và Volinsky [2] | Mô hình lai, baseline |
| BPR | Rendle và cộng sự [11] | Baseline |
| ItemKNN theo phiên | Hidasi và cộng sự [3]; Ludewig và Jannach [4] | Mô hình lai, baseline |
| Xích Markov bậc 1 | Rendle và cộng sự [5] | Mô hình lai, baseline |
| Lai ghép có trọng số | Burke [7] | Mục 3.6, 3.7 |
| Recall hiệu chỉnh IPS | Yang và cộng sự [8] | Mục 4.5 |

## 7. Khó khăn và cách giải quyết

| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Dữ liệu ban đầu không phù hợp cho lọc cộng tác | Dữ liệu bảng xếp hạng do nhóm tự thu thập không chứa lịch sử nghe của từng người dùng | Chuyển sang MMMR-Data-LLM và đối chiếu MD5 với bản trên Zenodo |
| ALS cơ bản cho kết quả rất thấp, NDCG@10 trên validation là 0,0065 | Đáp án chỉ gồm bài mới đối với người dùng, dữ liệu chia theo thời gian và 18% đáp án là bài chưa ai nghe | Kiểm chứng cài đặt bằng cách chia ngẫu nhiên; khai thác thêm tín hiệu phiên và nghệ sĩ |
| Nguy cơ rò rỉ thông tin tương lai | Nhiều thống kê có thể vô tình dùng dữ liệu sau thời điểm gợi ý | Cố định protocol từ trước và kiểm tra bằng 68 kiểm thử tự động |
| Bài báo không mô tả rõ protocol | Bài báo không nêu vị trí cần dự đoán và tập ứng viên | Báo cáo 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Hai lỗi trong cài đặt kịch bản C | Đáp án ngoài Top-50K bị loại bỏ thay vì tính là trượt; ngữ cảnh mặc định là N = 1 thay vì N = 0 | Sửa cả hai lỗi trước khi chấm trên tập kiểm tra |
| Hiệu quả của thành phần giờ nghe D5 bị đánh giá cao hơn thực tế | Chia ngẫu nhiên theo lượt nghe khiến một phiên được so sánh với chính nó | Chuyển sang chia theo phiên |
| Kết quả ablation tuần tự phụ thuộc vào thứ tự thêm thành phần | Ở kịch bản C, ItemKNN được cố định trọng số lớn trước khi thêm Markov | Bổ sung một vòng tinh chỉnh đồng thời các trọng số (Phụ lục A.4) |
| Người dùng mới chỉ được gợi ý bài của 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt nặng những nghệ sĩ người dùng chưa nghe | Bổ sung nghệ sĩ tương tự và thể loại từ Deezer (mục 3.7) |
| Kết quả trên tập kiểm tra đã được biết trước khi thêm hai thành phần Deezer | Nguy cơ chọn tham số theo tập kiểm tra | Chỉ chọn tham số trên validation, chấm tập kiểm tra một lần và báo cáo cả những chỉ số không cải thiện |
| Người thử năm 2026 ít biết các bài hát giai đoạn 2005–2009 | Dữ liệu là nhật ký nghe giai đoạn 2005–2009 | Bổ sung kho bài mới từ Deezer (mục 4.7, 5.5) |
| Khoảng một nửa số bài trong kho mới bị gán sai vùng | Vùng được xác định dựa trên playlist nguồn và tên | Phân vùng lại bằng luật theo ngôn ngữ và thể loại Deezer; loại bỏ 39 nghìn bài |

## 8. Kết luận và hướng phát triển

### 8.1 Kết luận

1. **Khai thác đầy đủ dữ liệu quan trọng hơn việc dùng mô hình phức tạp.** Ở giữa phiên (B), NDCG@10 của mô hình
   lai của nhóm gấp 2,4 lần baseline mạnh nhất với KTC 95% tách rời. Ở đầu phiên (A), chưa thể khẳng định mức cải
   thiện so với ItemKNN theo phiên vì hai KTC chồng lấn và chưa có kiểm định cặp.
2. **Theo protocol của bài báo (C), mô hình dựa trên phép đếm đơn giản vượt mô hình LLM đa phương thức** về
   NDCG@10 ở cả Top-50K lẫn toàn kho, còn về Recall@10 thì chỉ vượt trên toàn kho. Riêng xích Markov bậc 1 đã vượt
   mức 0,158 của bài báo, cho thấy lợi thế chủ yếu đến từ tín hiệu tuần tự trong dữ liệu.
3. **Phiên là tín hiệu mạnh nhất.** Ngay sau bài đầu tiên của phiên, NDCG@10 tăng khoảng 8 lần và khoảng cách
   giữa người dùng nghe ít và người dùng nghe nhiều không còn.
4. **Bias trong dữ liệu có tác động hai mặt.** Mô hình học được quy luật nghe theo album và vẫn dẫn đầu sau khi
   hiệu chỉnh popularity bias bằng IPS. Tuy nhiên, việc tối ưu offline khiến gợi ý bó hẹp trong các nghệ sĩ người
   dùng đã quen, vì vậy nhóm bổ sung chế độ khám phá và tiến hành thử nghiệm với người dùng.
5. **Tri thức nội dung hỗ trợ người dùng mới, còn giới hạn lớn nhất là dữ liệu đã cũ.** Trong 53 người thử, ở
   những người không có nghệ sĩ nào trong kho, bài hát hiện nay được ♥ nhiều hơn bài kho cũ khoảng 35 điểm phần
   trăm. Giả thuyết H1, so sánh mô hình chính với nghệ sĩ mới, chưa đủ bằng chứng: KTC 95% −19,2 … 1,1 điểm %,
   p = 0,117.

### 8.2 Giới hạn

- Kịch bản A và B chỉ có một truy vấn cho mỗi người dùng, tổng cộng khoảng 650 truy vấn, nên KTC còn rộng; gợi ý
  đầu phiên vẫn khó, HitRate chỉ khoảng 4%.
- Giờ địa phương chỉ là ước lượng. Những bài thuộc nghệ sĩ chưa có ai nghe gần như không thể được gợi ý.
- Bản tái hiện protocol của bài báo chưa trùng khớp hoàn toàn về số người dùng và cách chọn Top-50K. IPS xấp xỉ
  xác suất bài được nhìn thấy bằng độ phổ biến.
- Nghệ sĩ tương tự và thể loại được thêm sau khi mô hình trước đó đã được chấm trên tập kiểm tra. Tham số chỉ được
  chọn trên validation và chỉ chấm một lần, nhưng đây vẫn là lần chấm thứ hai trên cùng tập kiểm tra.
- Quan hệ nghệ sĩ và thể loại của Deezer là dữ liệu hiện nay, có thể đã hình thành sau năm 2009.
- Đánh giá người dùng mới offline chỉ là mô phỏng, với lựa chọn ban đầu lấy từ phần lịch sử bị ẩn.
- Thử nghiệm với người dùng chỉ cho tín hiệu sơ bộ: 53 người thử, trong đó 24 người được dùng cho H1, mỗi người
  thử một lần; kho bài mới còn lệch về nhạc Pháp.

### 8.3 Hướng phát triển

1. *Cải thiện xếp hạng cho nghệ sĩ mới:* hiệu chỉnh tỷ lệ nghệ sĩ mới theo thói quen của người dùng và học dần
   vector bài mới bằng fold-in phía bài.
2. *Mô hình chuỗi* như SASRec, GRU4Rec (bài giảng L6, L10) làm thêm một thành phần điểm cho giữa phiên; dùng đặc
   trưng audio và lời bài hát cho các bài ít hoặc chưa có người nghe.
3. *Đánh giá online dài hạn hơn:* mở rộng số người thử, đo thời gian nghe và việc quay lại; dùng multi-armed
   bandit để điều chỉnh mức khám phá cho từng người.
4. *Tránh gợi ý lại bài đã chọn*, vấn đề được nêu trong phiếu khảo sát: loại trừ bài theo cả nghệ sĩ và tên bài
   đã chuẩn hóa, không chỉ theo mã bài.
5. *Đa dạng hóa nghệ sĩ trong gợi ý*, vì phiếu khảo sát cho thấy gợi ý chỉ xoay quanh 2–3 nghệ sĩ dù người dùng
   đã bấm ⊘: dùng ⊘ làm phản hồi âm ở mức nghệ sĩ và giới hạn số lần một nghệ sĩ xuất hiện qua các vòng.

## Tài liệu tham khảo

\[1\] Kandagatla *et al.*, "Multimodal Music Recommendation System using LLMs," arXiv:2606.00125, 2026.

\[2\] Y. Hu, Y. Koren, and C. Volinsky, "Collaborative filtering for implicit feedback datasets," in *Proc. 8th IEEE
Int. Conf. Data Mining (ICDM)*, 2008, pp. 263–272.

\[3\] B. Hidasi, A. Karatzoglou, L. Baltrunas, and D. Tikk, "Session-based recommendations with recurrent neural
networks," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2016.

\[4\] M. Ludewig and D. Jannach, "Evaluation of session-based recommendation algorithms," *User Modeling and
User-Adapted Interaction*, vol. 28, no. 4–5, pp. 331–390, 2018.

\[5\] S. Rendle, C. Freudenthaler, and L. Schmidt-Thieme, "Factorizing personalized Markov chains for next-basket
recommendation," in *Proc. 19th Int. Conf. World Wide Web (WWW)*, 2010, pp. 811–820.

\[6\] Bài giảng học phần IT4613 Hệ gợi ý, Trường Công nghệ Thông tin và Truyền thông, Đại học Bách khoa Hà Nội,
2026. Trong báo cáo, ký hiệu L*x* tr.*y* chỉ bài giảng thứ *x*, trang *y*.

\[7\] R. Burke, "Hybrid recommender systems: Survey and experiments," *User Modeling and User-Adapted Interaction*,
vol. 12, no. 4, pp. 331–370, 2002.

\[8\] L. Yang, Y. Cui, Y. Xuan, C. Wang, S. Belongie, and D. Estrin, "Unbiased offline recommender evaluation for
missing-not-at-random implicit feedback," in *Proc. 12th ACM Conf. Recommender Systems (RecSys)*, 2018,
pp. 279–287.

\[9\] O. Celma, *Music Recommendation and Discovery: The Long Tail, Long Fail, and Long Play in the Digital Music
Space*. Berlin, Germany: Springer, 2010.

\[10\] Deezer, "Deezer API documentation." \[Online\]. Available: https://developers.deezer.com/api

\[11\] S. Rendle, C. Freudenthaler, Z. Gantner, and L. Schmidt-Thieme, "BPR: Bayesian personalized ranking from
implicit feedback," in *Proc. 25th Conf. Uncertainty in Artificial Intelligence (UAI)*, 2009, pp. 452–461.

\[12\] P. Pu, L. Chen, and R. Hu, "A user-centric evaluation framework for recommender systems," in *Proc. 5th ACM
Conf. Recommender Systems (RecSys)*, 2011, pp. 157–164.

## Phụ lục A. Quy trình chọn tham số

### A.1 Tóm tắt quy trình

![Quy trình chọn tham số](results/figures/flow_selection.png)

Vòng 1 chạy grid search đầy đủ cho ALS gốc và chọn factors 64, reg 0,01, α 10. Vòng 2 chạy grid search tuần tự, thêm lần lượt từng nguồn dữ liệu, cho bộ tham số ban đầu và bảng ablation. Vòng 3 chạy grid search đầy đủ các trọng số chính quanh kết quả vòng 2. Sau bước cuối, bộ tham số được cố định trước khi chấm tập kiểm tra.

| Quy tắc | |
| --- | --- |
| Dữ liệu dùng để chọn | Chỉ validation (A/B: học trên train, chấm phiên 08/06–30/11/2008; C: 78 người dùng validation) |
| Tiêu chí | NDCG@10 (C: NDCG@10 trên Top-50K, đoán lượt cuối) |
| Mỗi kịch bản | Một bộ tham số riêng |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Tập kiểm tra | Không tham gia chọn tham số; chỉ chấm sau khi tham số đã được cố định |

### A.2 Vòng 1: tham số ALS gốc

Grid search đầy đủ trên lưới factors {32, 64, 128} × reg {0,01; 0,1} × α {5, 10, 40} = 18 cấu hình ALS, cùng 4 cấu hình BPR và MostPop. Mỗi cấu hình được huấn luyện một lần trên train, đánh giá trên validation của A và B, và được chọn theo NDCG@10 riêng cho từng kịch bản.

| # | factors | reg | α | NDCG@10 A | NDCG@10 B | Recall@10 A | Recall@10 B | Thời gian học |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 64 | 0,01 | 10 | 0,0065 | 0,0039 | 0,0087 | 0,0052 | 7 s ✓ chọn |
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

*Kết quả vòng 1:* A chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0065); B chọn factors 64, reg 0,01, α 10 (NDCG@10 0,0039), nên hai kịch bản dùng chung một ALS gốc. Reg 0,01 và 0,1 cho kết quả gần như trùng nhau vì độ tin cậy $c_{ui} = 1 + \alpha \log(1 + r_{ui})$ lớn hơn reg rất nhiều.

![Vòng 1: tham số ALS gốc](results/figures/select_step5.png)

### A.3 Vòng 2: thêm từng nguồn dữ liệu

Vòng 2 dùng grid search tuần tự. Mỗi dòng là một giai đoạn: thử mọi giá trị của thành phần tương ứng trong khi giữ nguyên tham số của các giai đoạn trước, rồi chọn giá trị có NDCG@10 trên validation cao nhất. Giá trị 0 đứng đầu lưới và khi hòa điểm thì giữ giá trị đứng trước, nên thành phần không cải thiện kết quả sẽ bị loại (trọng số 0).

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

Ablation tuần tự phụ thuộc vào thứ tự thêm thành phần; chẳng hạn ở C, trọng số ItemKNN được chốt ở 30 trước khi thêm Markov. Vòng 3 là grid search đầy đủ trên các trọng số chính quanh kết quả vòng 2, các tham số khác giữ nguyên.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

Điểm tổng là tổng có trọng số, nên nhân mọi trọng số với cùng một hằng số sẽ cho đúng cùng thứ hạng. Vì vậy chỉ tỷ lệ giữa các trọng số có ý nghĩa, và trọng số nằm ở biên lưới không nhất thiết cho thấy lưới quá hẹp. Ở A, các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) cùng tỷ lệ 10:1 đều cho NDCG@10 ≈ 0,0240 trên bản đồ nhiệt bên dưới. Trọng số Markov bằng 0 ở A là giá trị biên tự nhiên, vì khi mở phiên mới chưa có bài vừa nghe.

#### Kịch bản A

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng với bộ tham số đã chốt: có.

*10 tổ hợp tốt nhất*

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

*Ảnh hưởng của từng trục:* NDCG@10 tốt nhất và trung vị theo từng giá trị của trục.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
| --- | --- | --- | --- | --- |
| trọng số ưa thích nghệ sĩ | 1 | 0,0240 | 0,0200 |  |
| trọng số ưa thích nghệ sĩ | 2 | 0,0240 | 0,0218 |  |
| trọng số ưa thích nghệ sĩ | 4 | 0,0240 | 0,0220 | chọn — ở biên |
| nghệ sĩ phiên trước | 0,5 | 0,0233 | 0,0211 |  |
| nghệ sĩ phiên trước | 1 | 0,0240 | 0,0217 |  |
| nghệ sĩ phiên trước | 2 | 0,0240 | 0,0221 | chọn — ở biên |
| trọng số ALS | 0,1 | 0,0240 | 0,0217 |  |
| trọng số ALS | 0,2 | 0,0240 | 0,0216 |  |
| trọng số ALS | 0,4 | 0,0240 | 0,0212 | chọn — ở biên |
| ItemKNN-phiên (D3b) | 3 | 0,0240 | 0,0220 | chọn — ở biên |
| ItemKNN-phiên (D3b) | 10 | 0,0240 | 0,0223 |  |
| ItemKNN-phiên (D3b) | 30 | 0,0220 | 0,0200 |  |
| Markov (D3c) | 0 | 0,0240 | 0,0214 | chọn — ở biên |
| Markov (D3c) | 0,3 | 0,0240 | 0,0217 |  |
| Markov (D3c) | 1 | 0,0239 | 0,0216 |  |

![Vòng 3, kịch bản A](results/figures/select_step7_A.png)

#### Kịch bản B

243 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng với bộ tham số đã chốt: có.

*10 tổ hợp tốt nhất*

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

*Ảnh hưởng của từng trục:* NDCG@10 tốt nhất và trung vị theo từng giá trị của trục.

| Trục | Giá trị | Tốt nhất | Trung vị | Ở biên lưới |
| --- | --- | --- | --- | --- |
| trọng số ưa thích nghệ sĩ | 1 | 0,2081 | 0,1675 |  |
| trọng số ưa thích nghệ sĩ | 2 | 0,2173 | 0,1913 |  |
| trọng số ưa thích nghệ sĩ | 4 | 0,2184 | 0,2007 | chọn — ở biên |
| nghệ sĩ 3 bài đầu phiên | 2 | 0,2149 | 0,1810 |  |
| nghệ sĩ 3 bài đầu phiên | 5 | 0,2184 | 0,1913 | chọn |
| nghệ sĩ 3 bài đầu phiên | 10 | 0,2173 | 0,1940 |  |
| trọng số ALS | 0,1 | 0,2184 | 0,2011 | chọn — ở biên |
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

100 tổ hợp. Tổ hợp tốt nhất khi chạy lại lưới trên validation trùng với bộ tham số đã chốt: có.

*10 tổ hợp tốt nhất*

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

*Ảnh hưởng của từng trục:* NDCG@10 tốt nhất và trung vị theo từng giá trị của trục.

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

Bước cuối thêm nghệ sĩ tương tự, thể loại và chọn lại một số trọng số (mục 4.1, 4.3); bộ tham số cuối cùng của mô hình được trình bày ở Phụ lục B.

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

Phân tích bổ sung này được thực hiện sau khi chấm tập kiểm tra, chỉ trên validation, và không thay đổi kết quả chính thức. Mọi trọng số đã chốt được giữ nguyên, chỉ factors của ALS thay đổi.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

### A.7 Hạn chế của cách chọn

- Grid search chỉ tìm giá trị tốt nhất trong lưới đã định; với các tham số được chọn ở biên lưới, được đánh dấu ở vòng 3, việc mở rộng lưới có thể cho giá trị tốt hơn.
- Vòng 2 là tìm kiếm tuần tự nên phụ thuộc vào thứ tự thêm thành phần; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, còn τ, N, λ, γ được giữ nguyên từ vòng 2.
- Validation ở A/B chỉ có khoảng 600 truy vấn, và nhiều tổ hợp chỉ kém tổ hợp tốt nhất dưới 2%, nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.

## Phụ lục B. Tham số đã chốt và cách chạy lại

Bộ tham số của mô hình cho từng tình huống, trong đó Acold và Bcold ứng với người dùng mới:

- *A:* `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 4, "art_prefix": 0, "als_w": 0.8, "cfart_w": 0, "knn_w": 6, "mk_w": 0, "gamma": 0.2, "pop_w": 0, "beta": 0, "gen_w": 0, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0}`
- *B:* `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 5, "als_w": 0.1, "cfart_w": 0, "knn_w": 1, "mk_w": 0.5, "gamma": 0.1, "pop_w": 0, "beta": 0, "gen_w": 0, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0}`
- *Acold:* `{"tau": 90, "w_artist": 0, "delta": 0, "N": 1, "lam": 0.5, "art_w": 4, "art_recent": 1.0, "art_prefix": 0, "als_w": 0.8, "cfart_w": 0, "knn_w": 6, "mk_w": 0, "gamma": 0.2, "pop_w": 0, "beta": 4, "gen_w": 0.5, "gen_var": "fine", "art_eps": 0.001, "max_per_artist": 0, "w_song": 1}`
- *Bcold:* `{"tau": 90, "w_artist": 0, "delta": 0, "N": 3, "lam": 0.7, "art_w": 4, "art_recent": 1, "art_prefix": 10, "als_w": 0.1, "cfart_w": 0, "knn_w": 2, "mk_w": 1, "gamma": 0.1, "pop_w": 0, "beta": 0.25, "gen_w": 0.5, "gen_var": "coarse", "art_eps": 1e-05, "max_per_artist": 0, "w_song": 3}`
- *C:* `{"N": 0, "knn_w": 1.5, "mk_w": 10, "rep_w": 0.2, "art_w": 1.0, "art_prefix": 5, "als_w": 0, "pop_w": 0, "beta": 0, "gen_w": 4, "art_eps": 1e-05, "gen_var": "coarse"}`

ALS dùng factors 64, reg 0,01, α 10, 15 vòng lặp, seed 42, được chọn ở vòng 1 (Phụ lục A.2) với NDCG@10 trên validation là 0,0065 ở A và 0,0039 ở B.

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

*Kiểm soát chất lượng.*

- 68 kiểm thử tự động xác nhận rằng lịch sử và dữ liệu học chỉ gồm các lượt trước mốc thời gian, ngữ cảnh không đọc lượt cần dự đoán, mô hình trùng với ALS gốc khi mọi trọng số phụ bằng 0, và cách tính nhanh ở C cho kết quả khớp với cách tính đầy đủ.
- Tham số của A, B, Acold, Bcold được cố định lúc 2026-12-07 17:08:13, của C lúc 2026-12-07 21:58:08; tập kiểm tra được chấm lúc 2026-12-07 17:08:53, 2026-12-07 17:09:22, 2026-12-07 22:07:37. Chương trình chấm từ chối chạy lại khi đã có kết quả.
- Hai lỗi đã được sửa trước khi chấm: kịch bản C từng loại nhầm các đáp án ngoài Top-50K thay vì tính là trượt, và giá trị mặc định của N trong cách tính nhanh của C bị đặt sai.

## Phụ lục C. Chi tiết phân tích tín hiệu

### C.1 D1: dữ liệu mới

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Một phần bài mới đã có người nghe sau mốc học nhưng trước thời điểm gợi ý; việc huấn luyện lại với dữ liệu mới nhất giúp mô hình khai thác được phần này.

### C.2 D2: nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ người dùng đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm điểm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc theo nghệ sĩ | 96,8% | 97,1% |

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
| Bài sau trùng với bài đi sau phổ biến nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài người dùng đã từng nghe | 62,6% |

Nếu chọn ngẫu nhiên trong hàng trăm nghìn bài, tỷ lệ top-1 gần bằng 0; tỷ lệ trên cho thấy người dùng nghe lặp lại theo album hoặc playlist.

### C.5 D4: độ mới

![Nghệ sĩ của đáp án trong lịch sử gần đây, kịch bản A](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ người dùng đã nghe, 85,8% thuộc nghệ sĩ được nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; chỉ 8,4% đáp án thuộc nghệ sĩ mà người dùng chỉ nghe từ hơn 365 ngày trước. Vì vậy, mô hình giảm trọng số các lượt nghe cũ với τ = 90 ngày.

### C.6 D5: giờ nghe

| Cosine phân bố nghệ sĩ | Cùng nhóm | Khác nhóm | Số cặp cùng nhóm |
| --- | --- | --- | --- |
| Theo khung giờ | 0,590 | 0,545 | 2.324 |
| Ngày thường / cuối tuần | 0,687 | 0,648 | 1.338 |

Sở thích có thay đổi theo giờ nhưng phần lớn nghệ sĩ vẫn giống nhau, nên vector theo khung giờ gần trùng với vector dài hạn. Do T1 và T2 đều rơi vào Chủ nhật, tỷ lệ cuối tuần của truy vấn validation A là 39,8%, so với 27,3% trên toàn bộ phiên và 18,7% ở truy vấn tập kiểm tra A.

### C.7 D6: nội dung bài hát

| Độ phủ | Bài | Lượt nghe | Đáp án A | Đáp án B | B, chưa có dữ liệu học | B, 1 người nghe |
| --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 53,3% | 21,3% | 4,6% |
| audio | 13,0% | 58,7% | 53,2% | 52,7% | 21,1% | 4,6% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 48,6% | 18,0% | 4,6% |

- Dữ liệu nội dung chủ yếu phủ các bài phổ biến; ở các bài ít người nghe, nơi CF yếu, độ phủ thấp.
- *Rủi ro rò rỉ:* Top-50K được chọn theo lượt nghe trên toàn bộ nhật ký, kể cả giai đoạn kiểm tra, nên việc một bài có dữ liệu nội dung đã báo trước rằng bài đó sẽ phổ biến: đáp án chưa ai nghe trong train có dữ liệu nội dung nhiều hơn đáp án có 1 người nghe. Nếu sử dụng nguồn này, chỉ được dùng giá trị của đặc trưng nội dung, không được dùng thông tin bài có dữ liệu nội dung hay không.

### C.8 D7: thể loại và nghệ sĩ tương tự

Genre/tag của bộ dữ liệu chỉ có trong metadata và phủ khoảng 13% số bài. Mô hình lấy từ Deezer, tra cứu theo tên nghệ sĩ, 20 thể loại gốc và 20 nghệ sĩ "related" của mỗi nghệ sĩ; 95,9% trong 16.145 tên nghệ sĩ nhiều người nghe trong kho cũ được tra cứu khớp. Do gắn ở mức nghệ sĩ, thông tin này phủ được cả các bài ít người nghe, nơi D6 còn thiếu (mục 3.7).

Nguồn này không có số đo riêng; tín hiệu được đánh giá qua trọng số được chọn trên validation cho từng kịch bản, trong đó trọng số 0 nghĩa là không đo được cải thiện.

| Kịch bản | Nghệ sĩ tương tự (β) | Thể loại (gen_w) |
| --- | --- | --- |
| A — đầu phiên, có lịch sử | 0 | 0 |
| B — giữa phiên, có lịch sử | 0 | 0 |
| Acold — người dùng mới, đầu phiên | 4 | 0,5 (fine) |
| Bcold — người dùng mới, giữa phiên | 0,25 | 0,5 (coarse) |
| C — bài kế tiếp | 0 | 4 (coarse) |

- *A và B, người dùng có lịch sử:* validation chọn β = 0 và trọng số thể loại = 0, vì lịch sử nghệ sĩ ở D2 đã phản ánh sở thích của người dùng.
- *Acold và Bcold, người dùng mới:* cả hai tín hiệu đều được chọn, chủ yếu để mở rộng sang nghệ sĩ người dùng chưa chọn (mục 4.6).
- *C, bài kế tiếp:* thể loại là tín hiệu Deezer duy nhất được chọn, với trọng số 4 và β = 0; NDCG@10 trên validation tăng từ 0,206 lên 0,209 (KTC 95% của hiệu 0,0015 … 0,0048). Bước chọn này đồng thời thay đổi một số trọng số khác, nên phần chênh lệch không hoàn toàn do thể loại; kết quả trên tập kiểm tra được trình bày ở mục 4.3.
- *Rò rỉ nhỏ:* dữ liệu Deezer được lấy ở thời điểm hiện tại nên chứa cả các quan hệ hình thành sau 2009, nhưng không chứa lượt nghe của người dùng Last.fm.


### C.9 Cách tính

- Chỉ dùng train trước 08/06/2008 và truy vấn validation (A: 596, B: 595); không dùng đáp án của tập kiểm tra.
- Đáp án là bài mới đối với người dùng trong phiên truy vấn validation ở A, hoặc ở lượt 4–10 ở B.
- “Chưa có dữ liệu học” nghĩa là có 0 người nghe trong train. ItemKNN giữ top-100 láng giềng cho mỗi bài và được học trên train.
- D3c xét các cặp bài liền nhau trong cùng phiên validation; “bài đi sau phổ biến nhất” là bài có số lần đi ngay sau lớn nhất trong train.
- D5: giờ địa phương được ước lượng bằng cách coi giờ ít nghe nhất là khoảng 5h; lịch sử của mỗi người dùng được chia đôi ngẫu nhiên theo phiên; cosine được tính trên những người dùng có ≥ 50 lượt nghe ở mỗi nửa của mỗi nhóm.

## Phụ lục D. Chi tiết thiết kế đánh giá

### D.1 Định danh, truy vấn và đáp án ở kịch bản A và B

- *Định danh.* Khóa của bài là `lower(strip(artist_name)) || lower(strip(track_name))`; khóa của nghệ sĩ là
  `lower(strip(artist_name))`.
- *Kịch bản A.* Phiên truy vấn là phiên đầu tiên trong đoạn đánh giá có ít nhất một bài mới. Thời điểm gợi ý t
  là lúc bắt đầu phiên, và đáp án là các bài trong phiên mà người dùng chưa nghe trước t.
- *Kịch bản B.* Phiên truy vấn là phiên đầu tiên có ít nhất một đáp án theo định nghĩa của B, được chọn độc lập
  với A. Thời điểm t là thời điểm của lượt nghe thứ 4 trong phiên; đáp án là các bài ở lượt 4–10 mà người dùng chưa
  nghe trước t và không xuất hiện ở lượt 1–3.
- *Lịch sử của truy vấn* gồm mọi lượt nghe trước t, kể cả đoạn validation khi chấm tập kiểm tra; ở B, lịch sử có
  thêm 3 lượt đầu phiên. Fold-in từ lịch sử không cập nhật vector bài nên không làm lộ đáp án.
- *Ứng viên.* Bài không có trong dữ liệu học nhận điểm −∞ ở các mô hình không chấm điểm được bài đó; bộ lọc bài đã
  nghe của thư viện `implicit` được tắt để mọi mô hình loại bài đã nghe theo cùng một cách.
- *Long tail.* Recall@10 được tính theo nhóm số người nghe trong dữ liệu học: 0, 1, 2–4, 5–9, ≥ 10. Catalog
  coverage là số bài khác nhau được gợi ý chia cho kích thước kho.
- *Chọn tham số.* Khi hai cấu hình bằng điểm, giá trị đứng trước trong lưới được giữ lại; seed ngẫu nhiên là 42.

### D.2 Quy tắc chống rò rỉ dữ liệu

Các kiểm thử tự động xác nhận rằng: đáp án không chứa bài đã nghe trước t; lịch sử truy vấn chỉ gồm các lượt trước
t; dữ liệu học không chứa lượt nghe sau mốc tương ứng; độ phổ biến, đồng xuất hiện và giờ địa phương chỉ được tính từ
dữ liệu học; ở B, mô hình không thấy lượt 4–10 của phiên truy vấn; tổng các phần bằng đúng 4.213.960 lượt; tập kiểm
tra không được chấm trước khi cố định tham số và chỉ được chấm một lần cho mỗi kịch bản.

### D.3 Protocol của kịch bản C

Protocol được xây dựng theo Kandagatla và cộng sự [1], mục 3.1, 4, 5.1 và Bảng 5; cách chia dữ liệu độc
lập với T1 và T2.

- *Chia dữ liệu:* các phiên bắt đầu từ T_C, tức phân vị 90% thời điểm các lượt nghe, thuộc tập kiểm tra.
  Validation gồm các phiên của 81 người dùng chọn ngẫu nhiên với seed 42, nằm sau phân vị 90% thời điểm nghe của
  chính người dùng đó và kết thúc trước T_C. Phiên cắt ngang mốc bị loại. Mô hình được huấn luyện trên mọi lượt
  trước T_C, trừ các phiên validation trong giai đoạn chọn tham số.
- *Độ đo:* Recall@K và NDCG@K với K ∈ {5, 10, 20}; đáp án nằm ngoài danh sách xếp hạng được tính là dự đoán sai.

| Chi tiết bài báo không nêu | Phương án chính | Phương án phụ |
| --- | --- | --- |
| Lượt cần dự đoán | Lượt cuối: biết lượt 1–9, dự đoán lượt 10 | Mọi vị trí 2–10 |
| Danh sách xếp hạng | Top-50K: 50.029 bài nhiều lượt nghe nhất trong dữ liệu học | Toàn kho 382.727 bài |

Tham số được chọn theo NDCG@10 trên validation của C ở phương án chính; tập kiểm tra của C chỉ được chấm một lần.
Các khác biệt so với bài báo: tập kiểm tra có 665 người dùng so với 638; validation có 78 người dùng có dữ liệu so
với 60; Top-50K của bài báo được chọn trên toàn bộ nhật ký.

## Phụ lục E. Chi tiết thử nghiệm với người dùng

*Mô tả nghiên cứu* theo khung "Nghiên cứu thực nghiệm" của bài giảng L8 [6]:

| Đặc trưng | Thử nghiệm của nhóm |
| --- | --- |
| Đối tượng | Sinh viên 18–30 tuổi, không gồm thành viên nhóm; mẫu thuận tiện gồm bạn bè, người quen của nhóm; 53 người thử |
| Phương pháp | Thực nghiệm trong cùng người thử (within-subject): mỗi người thấy cả ba nguồn trong cùng danh sách |
| Bối cảnh | Trên thiết bị của người thử, có hướng dẫn ngắn; mã ẩn danh theo trình duyệt, không thu thông tin cá nhân |

*Cỡ mẫu.* Với α = 0,05 và lực kiểm định 80%, phép kiểm định t cặp trên hiệu theo từng người phát hiện được hiệu ứng chuẩn hóa nhỏ nhất d = 1,00; 0,78; 0,67; 0,53 lần lượt với 10, 15, 20, 30 người. A/B testing với hai nhóm 15 người cần d khoảng 1,06, trong khi so sánh cặp trên cả 30 người chỉ cần khoảng một nửa. Vì vậy, kết quả chỉ là dấu hiệu ban đầu, nhất là khi phân tích theo nhóm.

*Chi tiết thiết kế.*

- Mỗi bài chỉ hiển thị tên bài, nghệ sĩ, nút nghe thử và ảnh bìa, không có lý do gợi ý hay nhãn kho. Thứ tự được xáo để ba nguồn có cùng vị trí trung bình, nhằm tránh position bias (L8 tr.7); phần mô hình chính có tối đa 2 bài cho mỗi nghệ sĩ.
- Metric theo từng nguồn (L8 tr.16) gồm tỷ lệ ♥, tỷ lệ nghe ≥ 20 giây, tỷ lệ được chọn bằng + và số vòng hoàn thành; bài được chọn bằng + được tính là ♥. Chỉ tính bài đã được đánh giá, và đơn vị phân tích là người thử. Kiểm định hoán vị dấu được tính chính xác với tối đa 16 người; cần ít nhất 6 người thì p mới có thể nhỏ hơn 0,05.
- Người thử được chia theo số nghệ sĩ thuộc kho 2005–2009 trong biểu mẫu: 0, 1, từ 2. Với nhóm 0, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được ánh xạ, gần như luôn theo thể loại, nên H1 chỉ xét nhóm có ít nhất 1 nghệ sĩ.
- Chỉ dùng danh sách của chế độ thử nghiệm; mã của thành viên nhóm được loại trước khi phân tích. Giả thuyết và quy tắc diễn giải kết quả được lưu trong lịch sử phiên bản của mã nguồn trước khi thu dữ liệu và được áp dụng tự động khi phân tích.

*Độ vững của H1* trên ba tập con: (a) chỉ danh sách đầu, (b) chỉ bài nghe thử được, (c) mọi người thử. Kết luận về H1 chỉ được coi là vững khi cả ba tập con cho hiệu cùng chiều và không tập con nào có ý nghĩa theo chiều ngược lại; với kết luận "khác biệt nhỏ", không tập con nào được phép có ý nghĩa thống kê.

*Phân tích mô tả* có báo cáo p nhưng không dùng làm kiểm định, vì có nhiều phép so sánh mà không hiệu chỉnh: M1 so sánh mô hình chính với kho mới, đo độ lệch thời đại của dữ liệu; M2 so sánh trong kho mới giữa nghệ sĩ đã biết và chưa biết; M3 so sánh danh sách đầu với các danh sách sau; M4 phân tích theo nhóm 0, 1, từ 2 nghệ sĩ kho cũ; M5 là tỷ lệ ♥ mà không nghe đủ 20 giây; M6 là số vòng mỗi người hoàn thành; M7 là phiếu hài lòng 4 câu thang 1–5 rút gọn từ ResQue [12].

*Giới hạn.* Danh sách 5 + 2 + 3 không trùng với chế độ nào của ứng dụng, nên chỉ đo mức ưa thích tương đối giữa các nguồn. Phép so sánh với kho mới lẫn độ lệch thời đại với lợi thế quen thuộc của bài mới, và không hoàn toàn mù. Tín hiệu thu được là ngắn hạn, chịu hiệu ứng mới lạ, trên mẫu nhỏ và thuận tiện; tỷ lệ ♥ tương tự precision và không đo được recall. Vì không lặp bài, phần kho cũ có thể kém dần qua các vòng, nên nhóm phân tích thêm tập con (a) và M3.

*Chọn bài kho mới trong danh sách.* 3 bài kho mới được chọn theo sở thích của người thử bằng công thức ở mục 5.5, mỗi nghệ sĩ 1 bài, lấy trong 2 bài nổi bật nhất nghe thử được của mỗi nghệ sĩ (21.031 bài). Một chỗ được dành cho nghệ sĩ mà người thử đã chọn ở biểu mẫu, với 5 bài ứng viên; nếu không, các nghệ sĩ tương tự với β = 4 luôn được xếp trên chính nghệ sĩ đó. Phiên bản đầu có một chỗ dành cho bài mới phổ biến, nhưng chỗ này đã bị loại vì khi thử với ba kiểu sở thích V-pop, K-pop, Âu Mỹ, bài đó lặp lại ở mọi vòng và không phù hợp với sở thích của người nghe.

*Mức tham gia (M6).* Trung bình mỗi người thử hoàn thành 6,3 vòng; 40 người hoàn thành đủ 5 vòng và 21 người đủ 10 vòng. Các phân tích chỉ tính bài đã được đánh giá. Thiết kế không đăng ký trước quy tắc dừng hay cỡ mẫu. Việc thu thập dữ liệu dừng lại do hạn nộp báo cáo; vì H1 chưa lần nào có ý nghĩa thống kê trong các lần xem kết quả tạm thời, việc dừng không làm tăng sai lầm loại I.

*Theo nguồn bài*, gộp mọi người thử:

| Nguồn bài | Bài đã đánh giá | Tỷ lệ ♥ | Nghe ≥ 20 giây | Được chọn bằng + | ♥ mà không nghe đủ 20 giây (M5) |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính (5 chỗ) | 1.669 | 47% | 2% | 6% | 96% |
| Nghệ sĩ mới, kho cũ (2 chỗ) | 683 | 47% | 1% | 5% | 98% |
| Kho mới (3 chỗ) | 1.023 | 73% | 2% | 17% | 98% |
| · kho mới, nghệ sĩ đã biết | 392 | 83% | 1% | 21% | 98% |
| · kho mới, nghệ sĩ chưa biết | 631 | 66% | 3% | 14% | 97% |

*Theo số nghệ sĩ kho cũ trong biểu mẫu (M4).* Kho cũ gần như không có V-pop và có rất ít nghệ sĩ K-pop hiện nay (trong số 60 nghệ sĩ được kiểm tra: V-pop 0/20, K-pop 2/16, Âu Mỹ 11/24), nên với nhóm 0 nghệ sĩ, 7 bài kho cũ chỉ dựa trên các nghệ sĩ được ánh xạ.

| Nhóm | Người thử | ♥ mô hình chính | ♥ nghệ sĩ mới | ♥ kho mới | Kho mới − mô hình chính (p) |
| --- | --- | --- | --- | --- | --- |
| 0 nghệ sĩ có trong kho cũ | 29 | 42% | 50% | 79% | 35,0 điểm % (p < 0,001) |
| 1 nghệ sĩ có trong kho cũ | 19 | 47% | 38% | 65% | 12,2 điểm % (p = 0,048) |
| Từ 2 nghệ sĩ có trong kho cũ | 5 | 73% | 64% | 67% | −0,2 điểm % (p = 1,000) |
| Từ 1 nghệ sĩ, nhóm đánh giá mô hình chính | 24 | 53% | 44% | 65% | 9,6 điểm % (p = 0,076) |

*So sánh trong từng người thử*, trên mọi người thử. KTC 95% được bootstrap theo người thử và chỉ báo cáo khi có từ 8 người; p là của kiểm định hoán vị dấu; cột cuối đếm số người có vế đầu cao hơn / thấp hơn. Vì mọi bài đều được đánh giá, tỷ lệ ⊘ là phần bù của tỷ lệ ♥.

| Cặp | Metric | Số người | Hiệu (điểm %) | KTC 95% | p | Cao hơn / thấp hơn |
| --- | --- | --- | --- | --- | --- | --- |
| Nghệ sĩ mới − mô hình chính | tỷ lệ ♥ | 50 | −1,8 | −7,7 … 3,6 | 0,545 | 22 / 18 |
| Kho mới − mô hình chính | tỷ lệ ♥ | 50 | 22,8 | 14,4 … 31,5 | < 0,001 | 32 / 9 |
| Kho mới: nghệ sĩ đã biết − chưa biết | tỷ lệ ♥ | 48 | 10,6 | 3,9 … 16,9 | 0,003 | 25 / 9 |
| Nghệ sĩ mới − mô hình chính | nghe ≥ 20 giây | 50 | −1,2 | −6,9 … 4,7 | 0,510 | 8 / 20 |
| Kho mới − mô hình chính | nghe ≥ 20 giây | 50 | −2,0 | −6,5 … 1,0 | 0,513 | 15 / 18 |
| Kho mới: nghệ sĩ đã biết − chưa biết | nghe ≥ 20 giây | 48 | −2,0 | −4,2 … 0,4 | 0,110 | 5 / 12 |

*Độ vững của H1* trên ba tập con. Cột kho mới ứng với M1 và chỉ mang tính mô tả.

| Tập con | Người thử | Nghệ sĩ mới − mô hình chính | Diễn giải | Kho mới − mô hình chính | Diễn giải |
| --- | --- | --- | --- | --- | --- |
| (a) Chỉ danh sách đầu | 24 | −4,3 điểm % (KTC 95% −18,3 … 9,5; p = 0,567) | chưa đủ bằng chứng | 14,3 điểm % (KTC 95% 1,2 … 27,5; p = 0,044) | kho mới cao hơn |
| (b) Chỉ bài nghe thử được | 24 | −8,9 điểm % (KTC 95% −19,4 … 1,1; p = 0,117) | chưa đủ bằng chứng | 9,3 điểm % (KTC 95% −0,9 … 18,6; p = 0,082) | chưa đủ bằng chứng |
| (c) Mọi người thử | 50 | −1,8 điểm % (KTC 95% −7,7 … 3,6; p = 0,545) | khác biệt nhỏ | 22,8 điểm % (KTC 95% 14,4 … 31,5; p < 0,001) | kho mới cao hơn |

*M1:* kho mới − mô hình chính = 9,6 điểm % (KTC 95% −0,8 … 18,9; p = 0,076); chưa xác định được chiều khác biệt. *M2:* trong kho mới, nghệ sĩ đã biết − chưa biết = 16,8 điểm % (KTC 95% 5,6 … 27,1; p = 0,007), nghệ sĩ đã biết cao hơn.


*M3, danh sách đầu so với các danh sách sau*, ở nhóm có ít nhất 1 nghệ sĩ kho cũ; hiệu = ♥ các danh sách sau − ♥ danh sách đầu của cùng người thử.

| Nguồn | Số người | ♥ danh sách đầu | ♥ các danh sách sau | Hiệu (điểm %) | p |
| --- | --- | --- | --- | --- | --- |
| Mô hình chính | 19 | 57% | 57% | −0,4 | 0,946 |
| Nghệ sĩ mới | 19 | 55% | 47% | −8,0 | 0,391 |
| Kho mới | 19 | 75% | 68% | −7,5 | 0,209 |

*Tỷ lệ ♥ theo số bài đã có trong phiên*, phiên bản online của mục 4.4; dòng 0 là danh sách đầu tiên, chỉ dựa trên biểu mẫu.

| Số bài trong phiên | mô hình chính | nghệ sĩ mới | kho mới | Bài đã đánh giá |
| --- | --- | --- | --- | --- |
| 0 | 58% | 61% | 83% | 526 |
| 1 | 43% | 44% | 73% | 401 |
| 2 | 48% | 45% | 73% | 401 |
| 3 | 46% | 49% | 66% | 397 |
| 4 | 44% | 42% | 74% | 397 |
| 5 | 49% | 44% | 76% | 313 |
| 6 | 50% | 50% | 71% | 261 |
| 7 | 46% | 35% | 68% | 240 |
| 8 | 41% | 45% | 68% | 220 |
| 9 | 39% | 41% | 59% | 219 |

*M7, độ hài lòng tự đánh giá:* phiếu khảo sát cuối buổi thử nghiệm dùng thang đồng ý 1–5 và đánh giá toàn bộ danh sách trộn; 38 người trả lời, 1 người bỏ qua.

| Câu | Số người | Trung bình (độ lệch chuẩn) | Đồng ý (4–5) | Phân bố 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- |
| Nhìn chung hài lòng với các bài được gợi ý | 38 | 3,34 (0,97) | 39% | 1 / 5 / 17 / 10 / 5 |
| Các bài hợp với gu nhạc của tôi | 38 | 3,24 (0,97) | 37% | 1 / 7 / 16 / 10 / 4 |
| Tìm được bài hoặc nghệ sĩ mới mà tôi thích | 38 | 3,53 (1,13) | 53% | 3 / 2 / 13 / 12 / 8 |
| Muốn dùng ứng dụng gợi ý như thế này để tìm nhạc | 38 | 3,53 (0,95) | 50% | 1 / 3 / 15 / 13 / 6 |

Ngoài ra, điểm hài lòng chung ở nhóm có ít nhất 1 nghệ sĩ kho cũ là 3,33 (18 người), ở nhóm 0 nghệ sĩ là 3,35 (20 người); hệ số tương quan Spearman giữa điểm hài lòng chung và tỷ lệ ♥ của từng người là ρ = 0,50 (p = 0,002, 38 người); có 5 góp ý dạng văn bản, không được chấm điểm.


*Phân tích khám phá*, được đặt ra sau khi xem dữ liệu nên chỉ mang tính mô tả. Trong 1.863 lượt bấm nghe có ghi thời lượng, 64% dưới 5 giây và chỉ 4% đủ 20 giây, nên metric nghe ≥ 20 giây đã chốt trước không phân biệt được các nguồn.

*Bài được tương tác đầu tiên.* Vị trí 1 chiếm 72% số tương tác đầu tiên dù thứ tự đã được xáo, nên bảng chỉ xét 100 danh sách có tương tác đầu tiên ở vị trí khác, từ 37 người thử; hiệu được tính trong từng người thử:

| Nguồn | Tỷ lệ thực tế | Tỷ lệ kỳ vọng | Hiệu trong từng người |
| --- | --- | --- | --- |
| Mô hình chính | 25% | 49% | −25,2 điểm % (KTC 95% −35,8 … −13,6; p < 0,001) |
| Nghệ sĩ mới | 17% | 20% | 4,0 điểm % (KTC 95% −6,4 … 15,4; p = 0,493) |
| Kho mới | 58% | 31% | 21,2 điểm % (KTC 95% 7,9 … 34,1; p = 0,006) |


