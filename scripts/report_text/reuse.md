## Dữ liệu

| Dữ liệu | Nguồn | Dùng để |
| --- | --- | --- |
| MMMR-Data-LLM (log LastFM-1K làm giàu, file `user_sessions_with_completion.csv`) | Kandagatla et al., arXiv:2606.00125; Zenodo (MD5 khớp) | Toàn bộ huấn luyện và đánh giá |
| LastFM-1K gốc | Celma (2010), *Music Recommendation and Discovery*, Springer | Nguồn log của bộ trên |
| Bảng kết quả của bài báo | arXiv:2606.00125, Bảng 5 | Đối chiếu ở kịch bản C |
| Deezer API công khai (`api.deezer.com`, không cần khóa) | Deezer; dùng phi thương mại, ghi nguồn trên giao diện | Nghệ sĩ tương tự và thể loại (v2, mục 4.5); kho bài mới 127 nghìn bài; link nghe thử 30 giây. Chỉ lưu metadata và mã bài, không lưu file nhạc |

## Gói phần mềm

| Gói | Phiên bản | Dùng để |
| --- | --- | --- |
| implicit | 0.7.3 | Implicit ALS, BPR (huấn luyện, fold-in) |
| numpy, scipy | 2.2.6, 1.15.3 | Ma trận thưa, chấm điểm, ItemKNN, Markov |
| pandas | 2.3.3 | Đọc và xử lý log |
| matplotlib | 3.10.9 | Biểu đồ |
| markdown-it-py | 4.3.0 | Xuất báo cáo HTML |
| pytest | 9.2.0 | 60 test tự động |
| Thư viện chuẩn Python (`http.server`) | 3.10 | API cho app |
| *Thư viện giao diện* | | *(bổ sung theo danh sách của thành viên làm giao diện)* |

Danh sách đầy đủ phiên bản: `requirements-benchmark.txt`. Toàn bộ mã nguồn trong `scripts/` do nhóm viết;
không sao chép mã của dự án khác.

## Phương pháp của người khác

| Phương pháp | Tài liệu | Dùng ở |
| --- | --- | --- |
| Implicit ALS, độ tin cậy 1 + α·r | Hu, Koren & Volinsky (2008), *Collaborative Filtering for Implicit Feedback Datasets* | Thành phần nền |
| BPR | Rendle et al. (2009) | Đối chứng |
| ItemKNN theo phiên | Hidasi et al. (2016); Ludewig & Jannach (2018), *Evaluation of session-based recommendation algorithms* | Thành phần phiên |
| Markov chuyển tiếp | Bài giảng L6 (xác suất có điều kiện); Rendle et al. (2010) | Thành phần phiên |
| Team-draft interleaving | Radlinski, Kurup & Joachims (2008) | Thử nghiệm online |
| Δ interleaving, phân tích theo người dùng | Chapelle et al. (2012) | Phân tích online |
| Tri thức nội dung (nghệ sĩ tương tự, thể loại) bổ sung cho CF | Bài giảng L4, L7 (lai ghép có trọng số) | v2, mục 4.5 |
| Recall hiệu chỉnh IPS | Yang et al. (2018), *Unbiased offline recommender evaluation for missing-not-at-random implicit feedback* | Mục 6.6 |
| Độ bất ngờ so với bộ gợi ý nguyên thủy | Ge, Delgado-Battenfeld & Jannach (2010) | Mục 6.5 |
| So sánh baseline đơn giản với mạng nơ-ron | Ferrari Dacrema et al. (2019) | Thảo luận mục 6.9 |
