| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Không có dữ liệu để làm lọc cộng tác | Dữ liệu bảng xếp hạng tự thu thập không có lịch sử nghe theo từng người dùng | Chuyển sang bộ MMMR-Data-LLM (nhật ký LastFM-1K), kiểm tra MD5 với bản trên Zenodo |
| ALS gốc đạt điểm rất thấp (NDCG@10 validation 0,0065) | Bài toán khó: chỉ bài mới, chia theo thời gian, 383 nghìn bài, 18% đáp án chưa ai nghe | Chạy lại với cách chia ngẫu nhiên thông thường (Recall@10 0,21, đúng mức thường gặp), xác nhận cài đặt đúng; mở rộng lưới ALS lên 35 cấu hình (tốt nhất 0,0068, cho thấy ALS đã chạm trần); chuyển hướng sang khai thác dữ liệu phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Lịch sử, độ phổ biến, đồng xuất hiện, giờ địa phương đều có thể vô tình dùng dữ liệu sau thời điểm gợi ý | Cố định protocol trước khi chạy mô hình; 68 kiểm thử tự động; tập kiểm tra chỉ được chấm một lần và chương trình từ chối chấm lại |
| Bài báo gốc không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Chạy cả hai phương án (lượt cuối / mọi vị trí × Top-50K / toàn kho), báo cáo đủ 4 cách |
| Kết quả C ở lần chạy thử đầu bị thổi phồng | Đáp án ngoài Top-50K bị bỏ nhầm thay vì tính là trượt | Sửa lỗi trước khi chấm trên tập kiểm tra |
| Lỗi giá trị mặc định của ngữ cảnh trong cách tính nhanh của C | Mặc định N = 1 thay vì N = 0 | Phát hiện nhờ đối chiếu với kết quả ablation tuần tự (Phụ lục A.3); sửa trước khi chấm trên tập kiểm tra |
| Chấm 379.170 truy vấn C quá lâu | Mỗi truy vấn cần điểm cho toàn kho | Tính hạng chính xác từ ma trận thưa kết hợp tìm kiếm nhị phân trên độ phổ biến; kiểm thử tự động xác nhận kết quả khớp tuyệt đối với cách tính đầy đủ |
| Số đo giờ nghe (D5) bị thổi phồng | Chia lượt nghe ngẫu nhiên theo lượt, so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự thêm thành phần | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Thêm vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Không có múi giờ của người dùng | Nhật ký chỉ có giờ UTC | Ước lượng giờ địa phương từ giờ ít nghe nhất (giả định 5 giờ sáng) |
| Dữ liệu có thể bị bias mạnh | Nhật ký có popularity bias, nghe theo album, nghe lại | Đo 5 loại bias của L8 trên dữ liệu và trên gợi ý; tách nguồn điểm (mục 6.2, 6.5–6.7, 6.10) |
| Chỉ số bất ngờ không thêm thông tin | MostPop gần như không trúng nên "bất ngờ" trùng Precision | Thay bằng tỷ lệ trúng bài của nghệ sĩ mới |
| Chế độ khám phá ban đầu chỉ ra 2 bài | 500 bài điểm cao nhất đều của nghệ sĩ quen (thành phần nghệ sĩ rất nặng) | Xếp hạng riêng nhóm nghệ sĩ mới, mỗi nghệ sĩ một bài |
| Điểm của ứng dụng lệch so với bộ chấm tới 10⁻³ | Nhân ma trận float32 theo lô và theo từng truy vấn cho kết quả khác nhau | So sánh theo từng truy vấn: lệch ≤ 3,8·10⁻⁶, top-10 trùng 40/40 |
| API trả lời chậm 2 giây trên Windows | `localhost` thử IPv6 trước, máy chủ chỉ nghe IPv4 | Máy chủ nghe cả IPv4 và IPv6: 0,03–0,08 giây |
| Người dùng mới chỉ nhận gợi ý của đúng 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt rất nặng nghệ sĩ chưa nghe | v2: nghệ sĩ tương tự và thể loại từ Deezer, tham số riêng cho người mới (mục 4.5, 6.11) |
| Kết quả v1 trên tập kiểm tra đã được biết trước khi xây dựng v2 | Chọn v2 theo tập kiểm tra sẽ làm sai lệch đánh giá | Chỉ chọn trên validation, mô phỏng người dùng mới trên chính truy vấn A/B, chấm trên tập kiểm tra một lần; báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc giai đoạn 2005–2009 | Dữ liệu là nhật ký Last.fm 2005–2009 | Thu thập kho bài mới từ Deezer: 3 trên 10 bài mỗi danh sách trong thử nghiệm với người dùng, danh sách bài mới phát hành khi dùng bình thường (mục 4.6, 5.13, 7.5) |
| Kho mới gán sai vùng (khoảng một nửa "K-pop" và "Âu Mỹ") | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ trên tên bài/album + thể loại Deezer; gán lại toàn kho, bỏ 39 nghìn bài |
| Thứ hạng Deezer lệch về nhạc Pháp | Deezer phổ biến nhất ở Pháp | Danh sách đối chứng lấy theo số fan nghệ sĩ, lần lượt từng vùng |
| Thiếu bộ nhớ khi chạy song song nhiều lưới | Giới hạn bộ nhớ ảo của Windows | Chạy lần lượt từng tình huống, tạm dừng thu dữ liệu khi chạy phần nặng |
| Phát triển giao diện và mô hình song song | Mô hình cần dữ liệu vài trăm MB, chỉ chạy được trên một máy | Đặc tả API cố định và máy chủ giả dùng dữ liệu thật |
