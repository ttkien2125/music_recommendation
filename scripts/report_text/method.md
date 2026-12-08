## Tổng quan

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

## Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS [2] học vector người dùng $\mathbf{u}$ và vector bài $\mathbf{v}_i$ với độ tin cậy
$c_{ui} = 1 + \alpha \log(1 + r_{ui})$, trong đó $r_{ui}$ là số lượt nghe và mỗi lượt được nhân trọng số time-decay
$\exp(-\Delta t / \tau)$, với $\Delta t$ là tuổi của lượt nghe tính theo ngày (D4). Fold-in tính vector người dùng từ một danh sách lượt nghe và giữ nguyên vector bài.
*Lọc trước theo ngữ cảnh (D5):* $\mathbf{u}_{\text{slot}}$ là vector fold-in từ các lượt nghe trước đó thuộc cùng khung 6 giờ và
cùng loại ngày với thời điểm gợi ý. Thành phần ALS đóng góp điểm $z(\mathbf{u}_t^\top \mathbf{v}_i)$, trong đó $z(\cdot)$ là chuẩn hóa z theo từng truy vấn;
thành phần này không chấm điểm được bài chưa có trong dữ liệu học.

## Ưa thích nghệ sĩ

*Ưa thích nghệ sĩ (D2)* kết hợp phân bố nghệ sĩ $P$ trên ba cửa sổ thời gian, nhờ đó chấm điểm được cả những bài
chưa có dữ liệu học của nghệ sĩ quen thuộc:

$$\text{aff}(a) = P_{\text{hist}}(a) + w_{\text{recent}}\, P_{\text{prev}}(a) + w_{\text{prefix}}\, P_{\text{sess}}(a)$$

Trong đó $P_{\text{hist}}$, $P_{\text{prev}}$ và $P_{\text{sess}}$ lần lượt là phân bố nghệ sĩ trong toàn bộ lịch sử,
trong $N$ phiên trước và trong phiên hiện tại; $w_{\text{recent}}$ và $w_{\text{prefix}}$ ứng với tham số `art_recent`
và `art_prefix` ở Phụ lục A.

## Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài của phiên hiện tại và N phiên trước đó (D3).

- *Vector phiên (D3a):* $\mathbf{u}_t = (1-\gamma)\left[(1-\lambda)\,\mathbf{u} + \lambda\,\mathbf{u}_{\text{sess}}\right] + \gamma\,\mathbf{u}_{\text{slot}}$, trong đó $\mathbf{u}_{\text{sess}}$ là vector fold-in
  từ ngữ cảnh phiên.
- *ItemKNN theo phiên (D3b)* [3], [4]: $\text{knn}(i) = \sum_{j \in S} \text{sim}(j, i)$, lấy tổng
  trên các bài $j$ của ngữ cảnh phiên $S$; $\text{sim}$ là độ tương đồng cosine theo đồng xuất hiện trong các phiên của dữ liệu
  học, giữ 100 láng giềng cho mỗi bài.
- *Xích Markov bậc 1 (D3c)* [5]: $T[j, i]$ là số lần bài $i$ được nghe ngay sau bài $j$
  trong các phiên của dữ liệu học.

## Huấn luyện lại với dữ liệu mới

*D1:* trước khi chấm tập kiểm tra, ALS, ItemKNN và xích Markov được huấn luyện lại trên train + validation với bộ
tham số đã chọn (mục 4.3).

## Lai ghép có trọng số

$$\begin{aligned} \text{score}(u, i) ={}& w_{\text{als}}\, z(\mathbf{u}_t^\top \mathbf{v}_i) + w_{\text{art}} \log\big(\text{aff}(\text{artist}(i)) + \varepsilon\big) + w_{\text{knn}}\, \text{knn}(i) \\ &+ w_{\text{mk}} \log\big(1 + T[j_{\text{last}}, i]\big) + w_{\text{rep}} \log(1 + n_{ui}) + w_{\text{pop}} \log\big(1 + \text{pop}(i)\big) \end{aligned}$$

Trong đó $j_{\text{last}}$ là bài vừa nghe, $n_{ui}$ là số lần người dùng đã nghe bài $i$ (chỉ dùng ở kịch bản C) và
$\text{pop}(i)$ là số lượt nghe của bài $i$ trong dữ liệu học; các trọng số $w$ ứng với tham số `als_w`, `art_w`,
`knn_w`, `mk_w`, `rep_w`, `pop_w` ở Phụ lục A. Mô hình áp dụng ba kiểu lai theo bài giảng L7 [6] và Burke [7]:

1. *Lai song song có trọng số:* một bộ trọng số chung, được chọn bằng tìm kiếm lưới trên validation
   (Phụ lục A).
2. *Lai chuyển dịch:* dùng bộ trọng số A khi phiên chưa có bài nào và chuyển sang bộ B từ bài đầu tiên (mục 4.4).
3. *Lai kết hợp ở giao diện:* chế độ cân bằng và chế độ khám phá dành các vị trí cuối danh sách cho nghệ sĩ mới
   (mục 5.4).
