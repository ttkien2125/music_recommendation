| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Dữ liệu ban đầu không phù hợp cho lọc cộng tác | Dữ liệu bảng xếp hạng do nhóm tự thu thập không chứa lịch sử nghe của từng người dùng | Chuyển sang MMMR-Data-LLM và đối chiếu MD5 với bản trên Zenodo |
| ALS cơ bản cho kết quả rất thấp, NDCG@10 trên validation là 0,0065 | Đáp án chỉ gồm bài mới đối với người dùng, dữ liệu chia theo thời gian và 18% đáp án là bài chưa ai nghe | Kiểm chứng cài đặt bằng cách chia ngẫu nhiên; khai thác thêm tín hiệu phiên và nghệ sĩ |
| Nguy cơ rò rỉ thông tin tương lai | Nhiều thống kê có thể vô tình dùng dữ liệu sau thời điểm gợi ý | Cố định protocol từ trước và kiểm tra bằng 68 kiểm thử tự động |
| Bài báo không mô tả rõ protocol | Bài báo không nêu vị trí cần dự đoán và tập ứng viên | Báo cáo 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Hai lỗi trong cài đặt kịch bản C | Đáp án ngoài Top-50K bị loại bỏ thay vì tính là trượt; ngữ cảnh mặc định là N = 1 thay vì N = 0 | Sửa cả hai lỗi trước khi chấm trên tập kiểm tra |
| Hiệu quả của thành phần giờ nghe D5 bị đánh giá cao hơn thực tế | Chia ngẫu nhiên theo lượt nghe khiến một phiên được so sánh với chính nó | Chuyển sang chia theo phiên |
| Kết quả ablation tuần tự phụ thuộc vào thứ tự thêm thành phần | Ở kịch bản C, ItemKNN được cố định trọng số lớn trước khi thêm Markov | Bổ sung một vòng tinh chỉnh đồng thời các trọng số (Phụ lục A.4) |
| Người dùng mới chỉ được gợi ý bài của 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt nặng những nghệ sĩ người dùng chưa nghe | Bổ sung nghệ sĩ tương tự và thể loại từ Deezer (mục 3.7) |
| Kết quả trên tập kiểm tra đã được biết trước khi thêm hai thành phần Deezer | Nguy cơ chọn tham số theo tập kiểm tra | Chỉ chọn tham số trên validation, chấm tập kiểm tra một lần và báo cáo cả những chỉ số không cải thiện |
| Người thử năm 2026 ít biết các bài hát giai đoạn 2005–2009 | Dữ liệu là nhật ký nghe giai đoạn 2005–2009 | Bổ sung kho bài mới từ Deezer (mục 4.7, 5.5) |
| Khoảng một nửa số bài trong kho mới bị gán sai vùng | Vùng được xác định dựa trên playlist nguồn và tên | Phân vùng lại bằng luật theo ngôn ngữ và thể loại Deezer; loại bỏ 39 nghìn bài |
