## Dữ liệu

| Dữ liệu | Nguồn | Dùng để |
| --- | --- | --- |
| MMMR-Data-LLM, tệp `user_sessions_with_completion.csv` | Kandagatla et al., arXiv:2606.00125; Zenodo, MD5 khớp; nhật ký gốc LastFM-1K của Celma (2010) | Huấn luyện, đánh giá; đối chiếu với Bảng 5 ở kịch bản C |
| Deezer API công khai `api.deezer.com` | Deezer; dùng phi thương mại, ghi nguồn trên giao diện | Nghệ sĩ tương tự, thể loại; kho 127 nghìn bài mới; nghe thử 30 giây; chỉ lưu metadata và mã bài |

## Gói phần mềm

| Gói | Phiên bản | Dùng để |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR |
| numpy, scipy, pandas | 2.2.6, 1.15.3, 2.3.3 | Ma trận thưa, chấm điểm, xử lý nhật ký |
| matplotlib, markdown-it-py | 3.10.9, 4.3.0 | Biểu đồ, xuất báo cáo HTML |
| pytest | 9.2.0 | 68 kiểm thử |
| Python `http.server` | 3.10 | API cho ứng dụng |

Phiên bản đầy đủ ở `requirements-benchmark.txt`. Toàn bộ mã nguồn do nhóm tự viết.

## Phương pháp của người khác

| Phương pháp | Tài liệu | Dùng ở |
| --- | --- | --- |
| Implicit ALS | Hu, Koren & Volinsky (2008) | Mô hình lai, baseline |
| BPR | Rendle et al. (2009) | Baseline |
| ItemKNN theo phiên | Hidasi et al. (2016); Ludewig & Jannach (2018) | Mô hình lai, baseline |
| Xích Markov bậc 1 | Rendle et al. (2010) | Mô hình lai, baseline |
| Lai ghép có trọng số | Burke (2002) | Mục 3.6, 3.7 |
| Recall hiệu chỉnh IPS | Yang et al. (2018) | Mục 4.5 |
