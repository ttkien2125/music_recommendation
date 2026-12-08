## Tổng quan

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

## Implicit ALS với time-decay và ngữ cảnh khung giờ

Implicit ALS (Hu, Koren & Volinsky, 2008) học vector người dùng *u* và vector bài *v_i* với độ tin cậy
`c_ui = 1 + α·log(1 + r_ui)`; *r_ui* là số lượt nghe, mỗi lượt nhân trọng số time-decay `exp(−tuổi/τ)` (D4).
**Fold-in** tính vector người dùng từ một danh sách lượt nghe, giữ nguyên vector bài. **Lọc trước theo ngữ cảnh
(D5):** *u_khung* là fold-in của các lượt nghe cũ cùng khung 6 giờ và cùng loại ngày với thời điểm gợi ý. ALS góp
điểm `z(u_t·v_i)`, chuẩn hóa z theo từng truy vấn, và không chấm được bài chưa có trong dữ liệu học.

## Ưa thích nghệ sĩ

**Ưa thích nghệ sĩ (D2)** gộp phân bố nghệ sĩ *P* của ba cửa sổ thời gian và chấm được cả bài chưa có dữ liệu học
của nghệ sĩ quen:

```
aff(a) = P_lịch sử(a) + w_gần·P_N phiên trước(a) + w_phiên·P_phiên hiện tại(a)
```

## Gợi ý theo phiên

Ngữ cảnh phiên gồm các bài của phiên hiện tại và N phiên trước đó (D3).

- **Vector phiên (D3a):** `u_t = (1−γ)·[(1−λ)·u + λ·u_phiên] + γ·u_khung`, *u_phiên* là fold-in của ngữ cảnh phiên.
- **ItemKNN theo phiên (D3b)** (Hidasi et al., 2016; Ludewig & Jannach, 2018): `knn(i) = Σ_j sim(j, i)` trên
  các bài *j* của ngữ cảnh phiên; *sim* là cosine đồng xuất hiện trong phiên học, 100 láng giềng mỗi bài.
- **Xích Markov bậc 1 (D3c)** (Rendle et al., 2010): *T[j, i]* là số lần bài *i* được nghe ngay sau bài *j*
  trong phiên học.

## Huấn luyện lại với dữ liệu mới

**D1:** ALS, ItemKNN và Markov được học lại trên train + validation với tham số đã chọn trước khi chấm tập kiểm
tra (mục 4.3).

## Lai ghép có trọng số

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
