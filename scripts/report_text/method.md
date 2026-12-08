## Tổng quan

**Mô hình lai có trọng số** của nhóm gồm các thành phần sau.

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

## Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS [2] học vector người dùng *u* và vector bài *v_i* với độ tin cậy
`c_ui = 1 + α·log(1 + r_ui)`, trong đó *r_ui* là số lượt nghe và mỗi lượt được nhân trọng số time-decay
`exp(−tuổi/τ)` (D4). **Fold-in** tính vector người dùng từ một danh sách lượt nghe và giữ nguyên vector bài.
**Lọc trước theo ngữ cảnh (D5):** *u_khung* là vector fold-in từ các lượt nghe trước đó thuộc cùng khung 6 giờ và
cùng loại ngày với thời điểm gợi ý. Thành phần ALS đóng góp điểm `z(u_t·v_i)`, được chuẩn hóa z theo từng truy vấn;
thành phần này không chấm điểm được bài chưa có trong dữ liệu học.

## Ưa thích nghệ sĩ

**Ưa thích nghệ sĩ (D2)** kết hợp phân bố nghệ sĩ *P* trên ba cửa sổ thời gian, nhờ đó chấm điểm được cả những bài
chưa có dữ liệu học của nghệ sĩ quen thuộc:

```
aff(a) = P_lịch sử(a) + w_gần·P_N phiên trước(a) + w_phiên·P_phiên hiện tại(a)
```

## Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài của phiên hiện tại và N phiên trước đó (D3).

- **Vector phiên (D3a):** `u_t = (1−γ)·[(1−λ)·u + λ·u_phiên] + γ·u_khung`, trong đó *u_phiên* là vector fold-in
  từ ngữ cảnh phiên.
- **ItemKNN theo phiên (D3b)** [3], [4]: `knn(i) = Σ_j sim(j, i)` lấy tổng
  trên các bài *j* của ngữ cảnh phiên; *sim* là độ tương đồng cosine theo đồng xuất hiện trong các phiên của dữ liệu
  học, giữ 100 láng giềng cho mỗi bài.
- **Xích Markov bậc 1 (D3c)** [5]: *T[j, i]* là số lần bài *i* được nghe ngay sau bài *j*
  trong các phiên của dữ liệu học.

## Huấn luyện lại với dữ liệu mới

**D1:** trước khi chấm tập kiểm tra, ALS, ItemKNN và xích Markov được huấn luyện lại trên train + validation với bộ
tham số đã chọn (mục 4.3).

## Lai ghép có trọng số

```
điểm(u, i) = w_ALS·z(u_t·v_i) + w_ns·log(aff(nghệ sĩ(i)) + ε) + w_knn·knn(i)
           + w_mk·log(1 + T[bài vừa nghe, i]) + w_lặp·log(1 + n_ui) + w_pop·log(1 + pop(i))
```

Trong đó *n_ui* là số lần người dùng đã nghe bài *i*, chỉ dùng ở kịch bản C, và *pop(i)* là số lượt nghe của bài *i*
trong dữ liệu học. Mô hình áp dụng ba kiểu lai theo bài giảng L7 [6] và Burke [7]:

1. **Lai song song có trọng số:** một bộ trọng số chung, được chọn bằng tìm kiếm lưới trên validation
   (Phụ lục A).
2. **Lai chuyển dịch:** dùng bộ trọng số A khi phiên chưa có bài nào và chuyển sang bộ B từ bài đầu tiên (mục 4.4).
3. **Lai kết hợp ở giao diện:** chế độ cân bằng và chế độ khám phá dành các vị trí cuối danh sách cho nghệ sĩ mới
   (mục 5.4).
