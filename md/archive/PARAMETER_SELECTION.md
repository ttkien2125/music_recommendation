# Quy trình chọn tham số

Nhóm 3 · IT4613 · 19/11/2026. Tài liệu đi kèm [BASELINE_REPORT.md](BASELINE_REPORT.md). Sinh tự động bằng `scripts/parameter_report.py` từ `md/results/`.

## Tóm tắt quy trình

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
| Mỗi kịch bản | Một bộ tham số riêng (protocol mục 8) |
| Khi hòa điểm | Giữ giá trị đứng trước trong lưới; 0 (tắt) luôn đứng đầu |
| Số lần chấm validation | vòng 1: 23; vòng 2: 283; vòng 3: 586 → tổng 892 |
| Test | Không tham gia chọn tham số; chấm sau khi đã chốt |

## Vòng 1 — Bước 5: tham số ALS gốc (grid search đầy đủ)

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

## Vòng 2 — Bước 6: thêm từng nguồn dữ liệu (grid search tuần tự)

Mỗi dòng là một **giai đoạn**: thử mọi giá trị trong lưới của thành phần đó, giữ nguyên các tham số đã chọn ở giai đoạn trước, chọn giá trị có NDCG@10 validation cao nhất. Giá trị 0 (tắt) đứng đầu lưới; khi hòa điểm giữ giá trị đứng trước → thành phần không giúp tự tắt.

### Kịch bản A (596 truy vấn validation)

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

### Kịch bản B (595 truy vấn validation)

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

### Kịch bản C (3662 truy vấn validation)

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

Biểu đồ NDCG@10 sau từng giai đoạn: [BASELINE_REPORT.md](BASELINE_REPORT.md) mục 4.

## Vòng 3 — Bước 7: tinh chỉnh đồng thời (grid search đầy đủ)

Ablation tuần tự phụ thuộc thứ tự thêm thành phần (ví dụ ở C, ItemKNN được chốt trọng số 30 trước khi có Markov). Vòng 3 thử **mọi tổ hợp** của các trọng số chính quanh kết quả vòng 2; các tham số khác giữ nguyên. Kết quả được ghi vào `md/results/step7_params.json` trước khi chấm test.

| Kịch bản | Trục thử | Số tổ hợp | NDCG@10 vòng 2 | NDCG@10 vòng 3 | Số tổ hợp cách tốt nhất < 2% |
| --- | --- | --- | --- | --- | --- |
| A | art_w ∈ {1, 2, 4}; art_recent ∈ {0,5, 1, 2}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {3, 10, 30}; mk_w ∈ {0, 0,3, 1} | 243 | 0,0239 | 0,0240 | 22 |
| B | art_w ∈ {1, 2, 4}; art_prefix ∈ {2, 5, 10}; als_w ∈ {0,1, 0,2, 0,4}; knn_w ∈ {0,3, 1, 3}; mk_w ∈ {0,3, 1, 3} | 243 | 0,2053 | 0,2184 | 12 |
| C | mk_w ∈ {1, 3, 10, 30, 100}; knn_w ∈ {0, 1, 3, 10, 30}; als_w ∈ {0, 0,5}; pop_w ∈ {0, 0,25} | 100 | 0,1773 | 0,2059 | 32 |

**Lưu ý khi đọc “ở biên lưới”:** điểm tổng là tổng có trọng số của các thành phần, nên nhân *mọi* trọng số với cùng một hằng số cho đúng cùng thứ hạng — chỉ **tỷ lệ** giữa các trọng số có ý nghĩa. Vì vậy một trọng số nằm ở biên lưới không nhất thiết là lưới quá hẹp. Ví dụ ở A: các ô (ưa thích nghệ sĩ 1; ALS 0,1), (2; 0,2), (4; 0,4) — cùng tỷ lệ 10:1 — đều cho NDCG@10 ≈ 0,0240 (bản đồ nhiệt bên dưới). Trọng số Markov = 0 ở A là biên “tắt” tự nhiên (lúc mở phiên chưa có bài vừa nghe).

### Kịch bản A — 243 tổ hợp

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

### Kịch bản B — 243 tổ hợp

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

### Kịch bản C — 100 tổ hợp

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

## Bộ tham số cuối cùng (đã chốt trước khi chấm test)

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

## Phụ — Độ nhạy theo số chiều ALS (factors)

Chạy **sau khi đã chấm test**, chỉ trên validation, không thay đổi kết quả chính thức. Giữ nguyên mọi trọng số đã chốt, chỉ đổi factors của ALS.

| factors | A: ALS gốc | A: mô hình đầy đủ | B: ALS gốc | B: mô hình đầy đủ |
| --- | --- | --- | --- | --- |
| 32 | 0,0028 | 0,0229 | 0,0011 | 0,2156 |
| 64 (đang dùng) | 0,0065 | 0,0240 | 0,0039 | 0,2184 |
| 128 | 0,0027 | 0,0236 | 0,0023 | 0,2174 |
| 256 | 0,0035 | 0,0229 | 0,0030 | 0,2158 |

![factors](results/figures/select_factors.png)

## Hạn chế của cách chọn

- Grid search chỉ tìm tốt nhất **trong lưới đã định**; tham số được chọn ở biên lưới (đánh dấu ở vòng 3) có thể còn tốt hơn nếu mở rộng lưới.
- Vòng 2 tuần tự phụ thuộc thứ tự; vòng 3 chỉ tinh chỉnh đồng thời các trọng số chính, các tham số khác (τ, N, λ, γ) giữ từ vòng 2.
- Validation chỉ ~600 truy vấn ở A/B; nhiều tổ hợp gần bằng nhau (cột “cách tốt nhất < 2%”), nên chênh lệch nhỏ giữa chúng nằm trong sai số thống kê.