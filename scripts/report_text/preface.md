Hệ gợi ý âm nhạc giúp người nghe tìm được bài hát phù hợp trong kho nhạc hàng trăm nghìn bài. Phần lớn lượt nghe là
nghe lại các bài quen thuộc, nên giá trị chính của hệ gợi ý nằm ở việc giới thiệu những bài người dùng chưa từng nghe
nhưng vẫn phù hợp với sở thích. Báo cáo này trình bày đề tài *Gợi ý bài hát bằng lọc cộng tác khai thác dữ liệu nghe
nhạc* của Nhóm 03, học phần IT4613 Hệ gợi ý.

Trên bộ dữ liệu LastFM-1K, phiên bản MMMR-Data-LLM gồm 814 người dùng trong giai đoạn 2005–2009, nhóm xây dựng một
mô hình lai có trọng số gồm Implicit ALS với time-decay, ưa thích nghệ sĩ, ItemKNN theo phiên và xích Markov bậc 1,
bổ sung nghệ sĩ tương tự và thể loại từ Deezer để hỗ trợ người dùng mới. Mô hình được đánh giá offline theo ba kịch
bản với dữ liệu chia theo thời gian và tham số chọn trên tập validation. Ở kịch bản giữa phiên, NDCG@10 của mô hình
gấp 2,4 lần baseline mạnh nhất; theo protocol của nghiên cứu [1], mô hình đạt NDCG@10 cao hơn mô hình ngôn ngữ lớn
đa phương thức của nghiên cứu đó. Nhóm cũng xây dựng ứng dụng web gợi ý theo thời gian thực và thử nghiệm với 43
người dùng. Kết quả thử nghiệm cho thấy giới hạn lớn nhất nằm ở độ cũ của dữ liệu, còn giả thuyết so sánh mô hình
chính với gợi ý nghệ sĩ mới chưa đủ bằng chứng để kết luận.

Nhóm xin chân thành cảm ơn PGS.TS. Nguyễn Thị Kim Anh đã hướng dẫn nhóm trong suốt quá trình thực hiện đề tài, và
cảm ơn các bạn sinh viên đã tham gia thử nghiệm ứng dụng.

**Từ khóa:** hệ gợi ý âm nhạc, lọc cộng tác, phản hồi ngầm, Implicit ALS, gợi ý theo phiên, mô hình lai, cold-start,
long tail, thử nghiệm với người dùng.
