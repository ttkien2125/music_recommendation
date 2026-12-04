# Tín hiệu trong dữ liệu (Bước 3)

Nhóm 3 · IT4613 · 19/11/2026. Mỗi nguồn dữ liệu có một số đo trả lời “có tín hiệu không?”, chỉ dùng dữ liệu học (train, trước 08/06/2008) và truy vấn **validation** (A: 596, B: 595); không đọc đáp án test. Sinh tự động bằng `scripts/signal_statistics.py`. Mức cải thiện tương ứng khi đưa vào mô hình: [BASELINE_REPORT.md](BASELINE_REPORT.md) mục 4.

## Tóm tắt

| Nguồn | Số đo chính (validation) | Tín hiệu | Kết quả trong mô hình |
| --- | --- | --- | --- |
| D1 dữ liệu mới | 17,8% đáp án A chưa có dữ liệu học; bài mới liên tục xuất hiện | Có | +20–28% NDCG test |
| D2 nghệ sĩ | 59,3% (A) / 75,2% (B) đáp án thuộc nghệ sĩ user đã nghe | **Mạnh** | ưa thích nghệ sĩ: ×2,5 (A), ×17 (B) |
| D3 phiên | 46,7% đáp án B cùng nghệ sĩ với 3 bài đầu phiên, so với 7,7% (A, phiên trước) | **Mạnh ở B** | ItemKNN +45% (B), +7% (A) |
| D3c thứ tự | 22,5% bài kế tiếp đúng là “bài hay đi sau nhất” trong train | **Mạnh** | Markov là thành phần chính ở C |
| D4 độ mới | 32,1% đáp án A thuộc nghệ sĩ nghe trong 90 ngày gần nhất / 59,3% toàn bộ lịch sử | Vừa | +24% (A) |
| D5 giờ nghe | cosine phân bố nghệ sĩ cùng khung giờ 0,590 so với khác khung 0,545 | Yếu | +2% (A) |
| D6 nội dung | phủ 13,0% số bài, nhưng chỉ 21,1% đáp án B chưa có dữ liệu học | Hẹp, có rủi ro rò rỉ | Giai đoạn 2 |

## D1 — Dữ liệu mới (học lại trước khi chấm test)

| | A | B |
| --- | --- | --- |
| Đáp án validation chưa có trong dữ liệu học | 17,8% | 17,7% |
| …trong đó đã có người nghe sau T1, trước thời điểm gợi ý | 20,7% | 22,8% |

Bài mới liên tục xuất hiện; một phần đã có người nghe ngay trước thời điểm gợi ý nhưng sau mốc học — học lại với dữ liệu mới nhất (D1) bắt được phần này. Ở test, D1 còn cho thêm 66 user có dữ liệu học (580 → 646 truy vấn, Bước 2).

## D2 — Nghệ sĩ

| | A | B |
| --- | --- | --- |
| Đáp án thuộc nghệ sĩ user đã nghe trước đó | 59,3% | 75,2% |
| Đáp án chưa có dữ liệu học nhưng nghệ sĩ đã có | 82,1% | 83,3% |
| Trần độ phủ: chấm được theo bài | 82,2% | 82,3% |
| Trần độ phủ: theo bài hoặc nghệ sĩ | 96,8% | 97,1% |

Đa số bài mới user nghe là của nghệ sĩ họ đã biết; nghệ sĩ còn cho phép chấm điểm phần lớn bài chưa ai nghe. Đây là lý do thành phần “ưa thích nghệ sĩ” đóng góp lớn nhất.

## D3 — Phiên nghe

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

## D3c — Thứ tự nghe trong phiên

Trên 568.746 cặp bài liền nhau trong các phiên validation:

| Số đo | Tỷ lệ |
| --- | --- |
| Bài trước có ít nhất một “bài đi sau” trong train | 84,4% |
| Cặp (bài trước → bài sau) đã từng xuất hiện trong train | 29,6% |
| Bài sau đúng là bài hay đi sau nhất trong train (Markov top-1) | 22,5% |
| Bài sau cùng nghệ sĩ với bài trước | 50,1% |
| Bài sau là bài user đã từng nghe | 62,6% |

Một nửa số cặp liền nhau cùng nghệ sĩ; 29,6% cặp đã từng xuất hiện đúng thứ tự trong train, và chỉ cần đoán “bài hay đi sau nhất” đã đúng 22,5% (trong khi chọn ngẫu nhiên từ hàng trăm nghìn bài gần như bằng 0) — dấu hiệu người dùng nghe lại theo album/playlist. Đây là lý do Markov mạnh ở kịch bản C (đoán bài kế tiếp).

## D4 — Độ mới

| Kịch bản A, đáp án validation | Tỷ lệ |
| --- | --- |
| nghệ sĩ đáp án đã nghe trong 30 ngày trước | 21,2% |
| nghệ sĩ đáp án đã nghe trong 90 ngày trước | 32,1% |
| nghệ sĩ đáp án đã nghe trong 365 ngày trước | 50,9% |
| nghệ sĩ đáp án đã nghe (bất kỳ lúc nào) | 59,3% |
| chỉ nghe nghệ sĩ đó từ hơn 365 ngày trước | 8,4% |

![Độ mới](results/figures/signals_recency.png)

Trong các đáp án thuộc nghệ sĩ user đã biết, 85,8% là nghệ sĩ đã nghe trong năm gần nhất và 54,1% trong 90 ngày gần nhất; lịch sử cũ hơn một năm đóng góp ít → giảm trọng số lượt nghe cũ (τ = 90 ngày) có ích.

## D5 — Giờ nghe (giờ địa phương ước lượng)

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

## D6 — Nội dung (audio, lời bài hát, metadata) — chỉ thống kê

| Nguồn | bài | lượt nghe | đáp án val A | đáp án val A chưa có dữ liệu học | đáp án val A, 1 người nghe | đáp án val A, 2–4 người nghe | đáp án val B | đáp án val B chưa có dữ liệu học | đáp án val B, 1 người nghe | đáp án val B, 2–4 người nghe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| metadata (Top-50K) | 13,1% | 59,0% | 53,7% | 20,7% | 5,7% | 18,9% | 53,3% | 21,3% | 4,6% | 18,2% |
| audio | 13,0% | 58,7% | 53,2% | 20,5% | 5,7% | 18,8% | 52,7% | 21,1% | 4,6% | 18,0% |
| lời bài hát | 11,5% | 54,0% | 49,3% | 17,9% | 5,7% | 16,5% | 48,6% | 18,0% | 4,6% | 16,3% |

- Nội dung phủ khoảng 13% số bài nhưng phần lớn lượt nghe (bài phổ biến). Với bài ít người nghe — nơi CF yếu — độ phủ thấp, nên nghệ sĩ (D2) hữu ích hơn nội dung ở giai đoạn 1.
- **Cảnh báo rò rỉ:** Top-50K được chọn theo lượt nghe trên toàn bộ log (kể cả giai đoạn test); một bài *có* nội dung ngầm cho biết nó sẽ phổ biến. Dấu hiệu thấy ngay trong bảng: đáp án *chưa ai nghe* trong train lại có nội dung nhiều hơn đáp án *1 người nghe* — vì chúng trở nên phổ biến về sau. Giai đoạn 2 chỉ được dùng *giá trị* nội dung, không dùng việc bài có nội dung hay không.

## Cách tính

- Đáp án = bài mới với user trong phiên truy vấn validation (A) hoặc ở lượt 4–10 (B), như protocol.
- “Chưa có dữ liệu học” = 0 người nghe trong train. ItemKNN: top-100 láng giềng mỗi bài, học trên train.
- D3c: cặp liền nhau trong cùng phiên validation; “bài hay đi sau nhất” = bài có số lần đi sau lớn nhất trong train.
- D5: giờ địa phương ước lượng từ giờ ít nghe nhất ≈ 5h; cosine tính trên user có ≥ 50 lượt mỗi nửa mỗi nhóm.