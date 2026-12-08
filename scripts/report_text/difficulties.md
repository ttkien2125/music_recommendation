| Vấn đề | Nguyên nhân | Cách giải quyết |
| --- | --- | --- |
| Dữ liệu ban đầu không dùng được cho lọc cộng tác | Bảng xếp hạng tự thu thập không có lịch sử nghe theo người dùng | Chuyển sang MMMR-Data-LLM, kiểm tra MD5 với Zenodo |
| ALS gốc rất yếu, NDCG@10 validation 0,0065 | Chỉ bài mới, chia theo thời gian, 18% đáp án chưa ai nghe | Xác nhận cài đặt bằng chia ngẫu nhiên; khai thác phiên và nghệ sĩ |
| Dễ rò rỉ thông tin tương lai | Nhiều thống kê có thể dùng nhầm dữ liệu sau thời điểm gợi ý | Cố định protocol trước; 68 kiểm thử tự động |
| Bài báo không ghi rõ protocol | Không nêu vị trí cần đoán và tập ứng viên | Báo cáo 4 phương án: lượt cuối / mọi vị trí × Top-50K / toàn kho |
| Hai lỗi ở kịch bản C | Đáp án ngoài Top-50K bị bỏ thay vì tính trượt; ngữ cảnh mặc định N = 1 thay vì N = 0 | Sửa trước khi chấm tập kiểm tra |
| Số đo giờ nghe D5 bị thổi phồng | Chia ngẫu nhiên theo lượt, so một phiên với chính nó | Chia theo phiên |
| Ablation tuần tự phụ thuộc thứ tự | Ở C, ItemKNN được chốt trọng số lớn trước khi có Markov | Vòng tinh chỉnh đồng thời (Phụ lục A.4) |
| Người dùng mới chỉ nhận bài của 2–3 nghệ sĩ đã chọn | Thành phần nghệ sĩ phạt nặng nghệ sĩ chưa nghe | Nghệ sĩ tương tự và thể loại từ Deezer (mục 3.7) |
| Kết quả tập kiểm tra đã biết trước khi thêm hai thành phần Deezer | Nguy cơ chọn theo tập kiểm tra | Chỉ chọn trên validation, chấm một lần, báo cáo cả phần không cải thiện |
| Người thử năm 2026 ít biết nhạc 2005–2009 | Dữ liệu là nhật ký 2005–2009 | Kho bài mới từ Deezer (mục 4.7, 5.5) |
| Kho mới gán sai vùng khoảng một nửa số bài | Phân vùng theo playlist nguồn và tên | Luật ngôn ngữ và thể loại Deezer; bỏ 39 nghìn bài |
