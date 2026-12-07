| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Không có dữ liệu để làm lọc cộng tác | Tự thu thập bảng xếp hạng (`music_scraper.py`) không có lịch sử nghe theo user | Chuyển sang bộ MMMR-Data-LLM (log LastFM-1K), kiểm tra MD5 với Zenodo |
| ALS gốc điểm rất thấp (NDCG@10 validation 0,0065) | Bài toán khó: chỉ bài mới, chia theo thời gian, 383 nghìn bài, 18% đáp án chưa ai nghe | Kiểm tra code bằng cách chia ngẫu nhiên kiểu thông thường (Recall@10 0,21, đúng mức quen thuộc) → code đúng; mở rộng lưới ALS lên 35 cấu hình (tốt nhất 0,0068 → ALS đã chạm trần); chuyển hướng sang khai thác dữ liệu phiên và nghệ sĩ |
| Dễ rò rỉ tương lai | Lịch sử, độ phổ biến, đồng xuất hiện, giờ địa phương đều có thể vô tình dùng dữ liệu sau thời điểm gợi ý | Chốt protocol trước khi chạy mô hình; 52 test tự động; test chỉ chấm một lần và script từ chối chấm lại |
| Bài báo gốc không ghi rõ protocol | Không nói vị trí cần đoán và tập ứng viên | Chạy cả hai phương án (lượt cuối / mọi vị trí × Top-50K / toàn kho), báo cáo đủ 4 cách |
| Số C bản thử đầu bị phồng | Đáp án ngoài Top-50K bị bỏ nhầm thay vì tính là trượt | Đính chính trước khi chấm test; ghi trong lịch sử |
| Lỗi mặc định ngữ cảnh ở đường tính nhanh của C | Mặc định N = 1 thay vì N = 0 | Phát hiện nhờ đối chiếu với kết quả Bước 6; sửa trước khi chấm test |
| Chấm 379.170 truy vấn C quá lâu | Mỗi truy vấn cần điểm cho toàn kho | Tính hạng chính xác từ ma trận thưa + tìm kiếm nhị phân trên độ phổ biến; test xác nhận khớp tuyệt đối cách tính đầy đủ |
| Số đo giờ nghe (D5) bị phồng | Chia lượt nghe ngẫu nhiên theo lượt, so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự thêm thành phần | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Thêm vòng tinh chỉnh đồng thời (Bước 7) |
| Không có múi giờ của user | Log chỉ có giờ UTC | Ước lượng giờ địa phương từ giờ ít nghe nhất (giả định 5 giờ sáng) |
| Cô góp ý dữ liệu có thể quá bias | Log có popularity bias, nghe theo album, nghe lại | Đo 5 loại bias của L8 trên dữ liệu và trên gợi ý; tách nguồn điểm (mục 6.2, 6.5–6.7, 6.10) |
| Chỉ số bất ngờ không thêm thông tin | MostPop gần như không trúng nên "bất ngờ" trùng Precision | Thay bằng tỷ lệ trúng bài của nghệ sĩ mới |
| Chế độ khám phá ban đầu chỉ ra 2 bài | 500 bài điểm cao nhất đều của nghệ sĩ quen (thành phần nghệ sĩ rất nặng) | Xếp hạng riêng nhóm nghệ sĩ mới, mỗi nghệ sĩ một bài |
| Điểm của app lệch bộ chấm tới 10⁻³ | Nhân ma trận float32 theo lô và theo từng truy vấn cho kết quả khác nhau | So sánh theo từng truy vấn: lệch ≤ 3,8·10⁻⁶, top-10 trùng 40/40 |
| API trả lời chậm 2 giây trên Windows | `localhost` thử IPv6 trước, máy chủ chỉ nghe IPv4 | Máy chủ nghe cả IPv4 và IPv6: 0,03–0,08 giây |
| Người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt rất nặng nghệ sĩ chưa nghe | v2: nghệ sĩ tương tự và thể loại từ Deezer, tham số riêng cho người mới (mục 4.5, 6.11) |
| Đã thấy kết quả test v1 trước khi làm v2 | Chọn v2 theo test sẽ là gian lận | Chỉ chọn trên validation, mô phỏng người mới trên chính truy vấn A/B, chấm test một lần; báo cáo cả phần không cải thiện |
| Người thử 2026 ít biết nhạc 2005–2009 | Dữ liệu là log Last.fm 2005–2009 | Thu kho bài mới từ Deezer: 3 trên 10 bài mỗi danh sách của buổi thử, kệ "Bài mới phát hành" khi dùng bình thường (mục 4.6, 5.13, 7.5) |
| Kho mới gán sai vùng (khoảng một nửa "K-pop" và "Âu Mỹ") | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ trên tên bài/album + thể loại Deezer; gán lại toàn kho, bỏ 39 nghìn bài |
| Thứ hạng Deezer lệch về nhạc Pháp | Deezer phổ biến nhất ở Pháp | Danh sách đối chứng lấy theo số fan nghệ sĩ, lần lượt từng vùng |
| Thiếu bộ nhớ khi chạy song song nhiều lưới | Giới hạn bộ nhớ ảo của Windows | Chạy lần lượt từng tình huống, tạm dừng thu dữ liệu khi chạy phần nặng |
| Làm giao diện và mô hình song song | Mô hình cần dữ liệu vài trăm MB, chỉ chạy được trên một máy | Hợp đồng API cố định + máy chủ giả dùng dữ liệu thật |
