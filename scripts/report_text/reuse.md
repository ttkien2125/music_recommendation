## Dữ liệu

| Dữ liệu | Nguồn | Mục đích sử dụng |
| --- | --- | --- |
| MMMR-Data-LLM, tệp `user_sessions_with_completion.csv` | Kandagatla và cộng sự [1]; bản trên Zenodo, đã đối chiếu MD5; nhật ký gốc LastFM-1K của Celma [9] | Huấn luyện và đánh giá; đối chiếu với Bảng 5 của bài báo ở kịch bản C |
| Deezer API công khai `api.deezer.com` | Deezer [10]; sử dụng phi thương mại, có ghi nguồn trên giao diện | Nghệ sĩ tương tự và thể loại; kho 127 nghìn bài mới; đoạn nghe thử 30 giây. Chỉ lưu metadata và mã bài |

## Thư viện phần mềm

| Thư viện | Phiên bản | Mục đích sử dụng |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR |
| numpy, scipy, pandas | 2.2.6, 1.15.3, 2.3.3 | Ma trận thưa, chấm điểm, xử lý nhật ký |
| matplotlib, markdown-it-py | 3.10.9, 4.3.0 | Biểu đồ, xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử tự động |
| Python `http.server` | 3.10 | API cho ứng dụng |

Danh sách phiên bản đầy đủ có trong `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

## Phương pháp tham khảo

| Phương pháp | Tài liệu | Sử dụng tại |
| --- | --- | --- |
| Implicit ALS | Hu, Koren và Volinsky [2] | Mô hình lai, baseline |
| BPR | Rendle và cộng sự [11] | Baseline |
| ItemKNN theo phiên | Hidasi và cộng sự [3]; Ludewig và Jannach [4] | Mô hình lai, baseline |
| Xích Markov bậc 1 | Rendle và cộng sự [5] | Mô hình lai, baseline |
| Lai ghép có trọng số | Burke [7] | Mục 3.6, 3.7 |
| Recall hiệu chỉnh IPS | Yang và cộng sự [8] | Mục 4.5 |
