# Câu hỏi trao đổi với cô: dữ liệu, benchmark và hướng nghiên cứu gợi ý nhạc

Ngày chuẩn bị: 08/10/2026. Trạng thái: câu hỏi và phương án đề xuất, chưa phải quyết định đã được cô duyệt.

Mục tiêu buổi gặp: thống nhất bài toán đầu tiên đủ nhỏ để thực hiện, quy định đánh giá có thể viết thành văn bản và điều kiện để chuyển sang hướng cải thiện. Không cần hỏi hết trong một buổi; dùng 12 câu ưu tiên bên dưới, rồi chọn câu sâu theo câu trả lời của cô.

## 1. Tóm tắt để mở đầu buổi gặp

> Em đã kiểm tra dữ liệu hiện có: 814 người dùng, 4.213.960 lượt nghe, 382.727 bài theo khóa nghệ sĩ/tên đã chuẩn hóa. Ma trận có độ thưa 99,453%; trung vị mỗi người nghe 1.571,5 bài khác nhau, nhưng 77,50% bài chỉ có 1–4 người nghe. Em chưa xem bài ít tương tác là nhiễu và chưa lọc chúng. Em muốn thống nhất benchmark trước, chạy các baseline đơn giản, sau đó chọn một vấn đề cụ thể để cải thiện thay vì ghép lyric, audio, sentiment và xu hướng cùng lúc.

Các số trên là thống kê toàn bộ file, không phải thống kê train. Khóa tên bài/nghệ sĩ chưa phải định danh bản thu đã được xác minh. Chi tiết và giới hạn nằm trong [báo cáo thống kê](INTERACTION_STATISTICS.md).

## 2. Mười hai câu cần ưu tiên nếu chỉ có 20–30 phút

| Mã | Câu hỏi có thể hỏi trực tiếp | Điều cần ghi lại |
| --- | --- | --- |
| U01 | Cô muốn mục tiêu chính là dự đoán phiên nghe tiếp theo, khám phá bài chưa nghe, hay xử lý bài mới chưa có tương tác? Em nên chọn mục tiêu nào trước? | Một mục tiêu chính và các mục tiêu để sau |
| U02 | Trong góp ý “bài cũ và 5 bài mới”, mới là mới với người dùng, mới với hệ thống, hay mới phát hành? Đây là ràng buộc đầu ra bắt buộc hay hướng khảo sát? | Định nghĩa “mới”, số bài và thời điểm áp dụng |
| U03 | Giai đoạn đầu em cho phép gợi ý lại bài đã nghe và báo cáo riêng nghe lại/khám phá, có phù hợp không? | Chính sách bài đã nghe |
| U04 | Nhãn cần dự đoán là tập bài của phiên tiếp theo, một bài tiếp theo hay một khoảng thời gian tiếp theo? | Đơn vị dự đoán và nhãn đúng |
| U05 | Em chia theo hai mốc thời gian chung, giữ nguyên phiên và chỉ dùng quá khứ để dự đoán. Cô muốn chia như vậy hay cần theo protocol của một bài báo cụ thể? | Cách chia và nguồn protocol |
| U06 | Tập ứng viên ban đầu gồm toàn bộ bài có trong train, dùng chung cho mọi mô hình. Các bài test ngoài tập này được tính và báo cáo riêng. Phạm vi này có phù hợp không? | Catalog ứng viên và cách tính bài ngoài catalog |
| U07 | Dữ liệu chỉ có 814 người dùng, còn phần lớn bài có ít người nghe. Dataset này đủ cho câu hỏi nghiên cứu đang chọn không, hay cô yêu cầu thêm dataset để kiểm chứng? | Vai trò và giới hạn của dataset |
| U08 | Em giữ dữ liệu gốc ở thí nghiệm đầu; nếu lọc thì coi đó là một thí nghiệm có báo cáo lượng bị mất. Cô có yêu cầu ngưỡng hỗ trợ nào và vì lý do gì không? | Chính sách lọc và lý do |
| U09 | MostPopular, tần suất nghe cá nhân và Implicit ALS đã đủ làm baseline đầu tiên chưa? Có mô hình hoặc bài báo nào bắt buộc phải so sánh không? | Baseline tối thiểu |
| U10 | Recall@10, NDCG@10, độ hỗ trợ mục tiêu và kết quả nghe lại/khám phá đã đủ chưa? Chỉ số nào là tiêu chí chính để chọn mô hình? | Metric chính, phụ và cách lấy trung bình |
| U11 | Sau baseline, em nên kiểm chứng xu hướng gần đây trước hay thêm một nguồn nội dung trước? Bằng chứng nào sẽ quyết định lựa chọn đó? | Một hướng cải thiện và điều kiện chọn |
| U12 | Mốc tiếp theo cô muốn nhận là protocol, bảng baseline hay cả phân tích lỗi? Kết quả như thế nào được xem là đủ để chuyển bước? | Sản phẩm, tiêu chí hoàn thành và ngày báo cáo |

## 3. Bộ câu hỏi sâu

Các câu dưới đây là câu hỏi bổ sung, không phải yêu cầu phải thực hiện tất cả các thí nghiệm. Ưu tiên những câu có thể làm thay đổi mục tiêu, dữ liệu hoặc cách đánh giá trước những câu chỉ liên quan đến lựa chọn thuật toán.

### A. Mục tiêu nghiên cứu và đóng góp

**Cần chốt:** một câu mô tả bài toán, một câu hỏi nghiên cứu chính, phạm vi đóng góp.

1. **A01.** Người dùng mục tiêu của hệ thống là người đã có lịch sử nghe dài hay người mới bắt đầu sử dụng?
2. **A02.** Tình huống sử dụng cụ thể là tự động phát bài tiếp theo, tạo playlist, hay đề xuất để người dùng chủ động chọn? Ba tình huống có cần cùng một benchmark không?
3. **A03.** Cô kỳ vọng em giải thích hành vi nghe nhạc hay chủ yếu xây mô hình đạt kết quả tốt hơn baseline?
4. **A04.** Giả thuyết nào nên kiểm chứng trước: nghe lại chi phối kết quả, lịch sử gần đây có ích hơn toàn lịch sử, hay nội dung giúp bài ít tương tác?
5. **A05.** Với phạm vi đề tài, một phương pháp đơn giản nhưng được đánh giá chặt chẽ có đủ đóng góp không? Nếu chưa, cần bổ sung phần nào?
6. **A06.** Nếu kết quả không ủng hộ giả thuyết ban đầu, em có thể báo cáo kết quả đó và phân tích nguyên nhân, hay cần đổi hướng? Điều kiện đổi hướng là gì?
7. **A07.** Nên tập trung vào chất lượng xếp hạng, khả năng khám phá, khả năng xử lý cold-start hay tính giải thích được? Nếu các mục tiêu xung đột, ưu tiên mục tiêu nào?
8. **A08.** Phạm vi tối thiểu để hoàn thành đề tài là gì, và phần nào chỉ là mở rộng nếu còn thời gian?

### B. Dataset có phù hợp và đáng tin đến mức nào?

**Cần chốt:** vai trò dataset, định nghĩa item, các kiểm tra nguồn còn thiếu và giới hạn phải ghi trong báo cáo.

1. **B01.** Với 814 người dùng, em nên giới hạn kết luận trong tập này thế nào? Có cần dataset thứ hai để kiểm tra khả năng tổng quát không?
2. **B02.** Số lượt nghe lớn nhưng số người dùng ít có đáp ứng câu hỏi học sở thích người dùng đang chọn không?
3. **B03.** Cô có muốn kiểm tra cách nguồn dữ liệu chọn người dùng và bài hát để xác định thiên lệch chọn mẫu không?
4. **B04.** Log trải từ năm 2005 đến 2009; điều này giới hạn kết luận về hành vi nghe nhạc hiện tại như thế nào?
5. **B05.** Mọi session trong file đều có đúng 10 lượt. Em có cần xác minh session được tạo từ cửa sổ 10 lượt hay từ phiên nghe tự nhiên trước khi gọi bài toán là “phiên tiếp theo” không?
6. **B06.** Số bài đo được theo tên/nghệ sĩ, số track ID và số mô tả trong tài liệu nguồn chưa trùng nhau. Cô muốn em đối chiếu đến mức nào trước khi chạy baseline?
7. **B07.** Dùng khóa nghệ sĩ/tên chuẩn hóa có chấp nhận được cho benchmark đầu tiên không? Nếu có các bản live, remix hoặc remaster cùng tên, cần tách đến mức nào?
8. **B08.** Có cần xem xét trùng nghệ sĩ, khác cách viết tên, tên bị thiếu dấu hoặc sai chính tả không? Chấp nhận sai số ghép item đến mức nào?
9. **B09.** Metadata khoảng 50 nghìn bài chỉ khớp khoảng 58,97% lượt nghe toàn log. Có nên giữ benchmark tương tác toàn log và lập benchmark nội dung riêng trên tập khớp không?
10. **B10.** Cần kiểm tra nguồn và thời điểm tạo metadata, embedding, annotation đến mức nào để tránh sử dụng thông tin không sẵn có tại thời điểm giả lập?

### C. Tương tác ẩn, nghe lặp và “nhiễu”

**Cần chốt:** tín hiệu nào được dùng, cách xử lý nghe lặp và tiêu chí loại dữ liệu.

1. **C01.** Trong bài toán này, một lượt nghe là bằng chứng quan tâm ở mức nào? Có được diễn giải thành “thích” không, hay chỉ là hành vi đã quan sát?
2. **C02.** Nên dùng tương tác nhị phân, số lượt nghe hay biến đổi log của số lượt để xây baseline? Có cần đối chiếu các cách này hay để sau?
3. **C03.** Nghe lặp nhiều lần được xem là sở thích mạnh, thói quen hay có thể do tự động phát? Dataset có đủ thông tin để phân biệt không?
4. **C04.** Tên dataset có “Completion Ratio”; giá trị đó là đo thật hay được bổ sung/ước lượng? Nếu chưa xác minh được, em có nên tạm không dùng nó làm tín hiệu học?
5. **C05.** Nếu có tỷ lệ nghe hết hoặc bỏ qua, cô muốn dùng chúng làm trọng số, nhãn mục tiêu hay chỉ phân tích bổ sung?
6. **C06.** Thế nào mới được coi là noise: bản ghi sai, ghép bài sai, hành vi bất thường hay chỉ ít tương tác? Bằng chứng nào cần có để loại?
7. **C07.** Với user nghe rất nhiều, em nên giữ và chia nhóm phân tích hay đặt quy tắc phát hiện bất thường? Làm sao tránh gọi nhầm người hoạt động mạnh là bot?
8. **C08.** Có cần phân tích mức trùng bài giữa người dùng để hiểu tín hiệu cộng tác trước khi quyết định lọc không?

### D. Thời gian, nhãn mục tiêu và tránh rò rỉ

**Cần chốt:** cách chọn mốc, phiên hợp lệ, lịch sử được phép dùng và tần suất cập nhật mô hình.

1. **D01.** Mốc thời gian nên chọn theo ngày cố định, theo tỷ lệ phiên hay theo mức hoạt động đủ cho các tập? Quy tắc nào phải ghi trước khi xem điểm test?
2. **D02.** Nếu số người có cả lịch sử train và phiên test quá ít sau khi chia, tiêu chí điều chỉnh mốc là gì? Có cần báo cáo toàn bộ các lựa chọn đã thử không?
3. **D03.** Phiên cắt qua mốc chia nên bị loại hay đưa nguyên phiên về một phía? Chọn cách nào để không có sự kiện tương lai trong train?
4. **D04.** Một người bắt đầu xuất hiện sau mốc train được loại khỏi benchmark cá nhân hóa chính hay đánh giá riêng như user cold-start?
5. **D05.** Có nên đánh giá một phiên đầu tiên hợp lệ cho mỗi user ở giai đoạn đầu, rồi mở rộng nhiều phiên? Giới hạn này có đủ cho báo cáo baseline không?
6. **D06.** Nếu đánh giá nhiều phiên, mỗi lần dự đoán có được sử dụng những phiên validation/test đã xảy ra trước đó không?
7. **D07.** Nếu cho phép cập nhật lịch sử, cô muốn chỉ cập nhật hồ sơ user hay huấn luyện lại toàn mô hình? Có cần tách hai chế độ đánh giá không?
8. **D08.** Nhãn phiên là tập bài khác nhau hay có xét số lần lặp và thứ tự phát trong phiên? Điều đó phù hợp với mục tiêu nào đã chọn?
9. **D09.** Sau khi chọn tham số bằng validation, có huấn luyện lại trên train + validation trước test không? Nếu có, catalog và thời điểm có thông tin thay đổi như thế nào?
10. **D10.** Nếu dùng embedding hoặc nhãn được tạo sau thời gian log, em đang đánh giá mô hình hồi cứu với nội dung có sẵn hay mô phỏng hệ thống tại thời điểm lịch sử? Cần ghi giả định nào?

### E. Tập ứng viên, bài mới và cold-start

**Cần chốt:** bài nào được phép xuất hiện trong danh sách và cách xử lý những mục tiêu hệ thống chưa thể phục vụ.

1. **E01.** Catalog tại thời điểm dự đoán gồm bài đã xuất hiện trong train hay tất cả bài có metadata? Dựa vào dữ liệu nào để biết bài đã có sẵn ở thời điểm đó?
2. **E02.** Đánh giá trên toàn catalog hay lấy mẫu bài không có tương tác? Nếu lấy mẫu vì tài nguyên, cô có chấp nhận và yêu cầu báo cáo quy tắc lấy mẫu nào?
3. **E03.** Các bài chưa được người dùng nghe có thể được coi là nhãn âm không, hay chỉ là ứng viên chưa biết mức quan tâm?
4. **E04.** Bài trong nhãn test nhưng ngoài catalog ứng viên nên vẫn nằm trong mẫu số metric chính hay đánh giá riêng? Có cần báo cáo cả hai cách với tên rõ ràng không?
5. **E05.** Có cần tách ba nhóm: bài user đã nghe; bài user chưa nghe nhưng có tương tác train; bài không có tương tác train?
6. **E06.** Để gọi là item cold-start, bài phải không có tương tác của mọi user trong train hay chỉ không có tương tác của user đang được gợi ý?
7. **E07.** Nếu tạo thí nghiệm cold-start bằng cách giữ lại một nhóm bài, cách chọn bài cần mô phỏng trường hợp thực tế nào? Bài được chọn ngẫu nhiên hay theo thời gian xuất hiện?
8. **E08.** Thiếu tương tác trong train có đủ để gọi là “mới phát hành” không? Nếu không có ngày phát hành, có nên tránh kết luận về nhạc mới phát hành?
9. **E09.** Nếu yêu cầu đúng 5 bài mới trong Top 10, phải đánh giá chất lượng của chính danh sách có ràng buộc đó hay đánh giá xếp hạng trước khi áp dụng ràng buộc?
10. **E10.** Với user hoàn toàn mới, hệ thống sẽ có thông tin gì: vài bài chọn lúc đăng ký, nghệ sĩ yêu thích, metadata cá nhân hay không có gì? Cô muốn mô phỏng tình huống nào?

### F. Metric và cách diễn giải kết quả

**Cần chốt:** metric chính, mẫu số, cách lấy trung bình và những nhóm kết quả cần tách.

1. **F01.** Tại sao chọn Top 10 trong tình huống sử dụng này? Có cần thêm K = 5 hoặc 20 để kiểm tra độ ổn định không?
2. **F02.** Recall@10 hay NDCG@10 là tiêu chí chính khi chọn tham số? Nếu hai chỉ số chọn hai mô hình khác nhau, ưu tiên mô hình nào?
3. **F03.** Với phiên có dưới 10 bài khác nhau, công thức Recall và NDCG được quy định thế nào? Nhãn lặp được xử lý ra sao?
4. **F04.** Lấy trung bình ngang nhau theo user hay theo phiên? Cô muốn tránh người nghe nhiều chi phối hay muốn phản ánh số lượt phục vụ thực tế?
5. **F05.** Điểm nghe lại và khám phá được tính trên danh sách Top 10 ban đầu hay tạo hai danh sách riêng? Hai cách trả lời hai câu hỏi khác nhau như thế nào?
6. **F06.** User/phiên không có mục tiêu khám phá được bỏ khỏi trung bình nhóm hay ghi điểm 0? Cần ghi số mẫu của từng nhóm thế nào?
7. **F07.** “Độ phủ” cần đo những gì: tỷ lệ mục tiêu có trong catalog, tỷ lệ user được phục vụ, số bài từng được gợi ý hay độ phủ danh mục? Có cần tách tên để tránh nhầm không?
8. **F08.** Có cần đo đa dạng, mới lạ hoặc mức độ ưu tiên bài phổ biến không? Nếu cần, định nghĩa nào phù hợp với dữ liệu đang có?
9. **F09.** Chênh lệch metric bao nhiêu mới có ý nghĩa thực tế? Có cần khoảng tin cậy theo user hoặc kiểm định so sánh cặp trước khi kết luận mô hình tốt hơn không?
10. **F10.** Nếu mô hình tăng điểm chung nhưng giảm điểm ở bài hiếm hoặc nhóm user ít lịch sử, cô đánh giá sự đánh đổi đó thế nào?

### G. Baseline, lọc dữ liệu và so sánh công bằng

**Cần chốt:** baseline bắt buộc, ngân sách chọn tham số và điều kiện so sánh.

1. **G01.** MostPopular nên tính theo tổng lượt nghe hay số người nghe khác nhau? Có cần hai biến thể hay chọn một cách phù hợp mục tiêu trước?
2. **G02.** Baseline cá nhân nên dùng bài nghe thường xuyên, bài nghe gần đây hay cả hai để phân biệt thói quen lâu dài với ngắn hạn?
3. **G03.** Khi baseline cá nhân chưa đủ 10 bài, cách bổ sung bằng bài phổ biến có chấp nhận được không? Quy tắc xử lý điểm bằng nhau cần cố định thế nào?
4. **G04.** ALS có đủ làm baseline cộng tác đầu tiên không? Có cần Item-kNN hoặc BPR ngay, hay chỉ bổ sung nếu kết quả đặt ra câu hỏi cụ thể?
5. **G05.** Có cần baseline nội dung đơn giản trước mọi mô hình hợp nhất, để biết riêng lyric hoặc audio có mang lại tín hiệu không?
6. **G06.** Mỗi mô hình được thử bao nhiêu cấu hình trên validation? Cần cân bằng ngân sách để tránh một mô hình được tối ưu nhiều hơn các mô hình khác không?
7. **G07.** Khi thử lọc item theo số user train, nên so trên tập ứng viên chung để cô lập chất lượng xếp hạng, đồng thời báo cáo phạm vi phục vụ riêng, có đúng mục tiêu không?
8. **G08.** Nếu lọc làm mất mục tiêu của test, chúng vẫn được tính trong đánh giá toàn phạm vi hay chuyển sang một benchmark hẹp có tên khác?
9. **G09.** Khi so mô hình có nội dung với mô hình tương tác, có cần cùng tập bài có embedding và cùng truy vấn để tránh thay đổi dữ liệu gây ra chênh lệch điểm không?
10. **G10.** Nếu ALS thua tần suất cá nhân, cần kiểm tra những gì trước khi kết luận? Kết quả đó có thể trở thành động lực nghiên cứu nghe lại hoặc khám phá không?

### H. Xu hướng gần đây và sở thích thay đổi

**Cần chốt:** giả thuyết về thời gian, thí nghiệm nhỏ nhất và bằng chứng cần quan sát.

1. **H01.** “Xu hướng người dùng gần đây” là thay đổi nghệ sĩ/thể loại, thay đổi bài cụ thể hay thay đổi cảm xúc? Dữ liệu có đủ để đo khái niệm đã chọn không?
2. **H02.** Có nên kiểm tra mức trùng giữa bài nghe gần đây và phiên kế tiếp trước khi xây mô hình thời gian phức tạp?
3. **H03.** Lịch sử gần đây nên tính theo ngày, số phiên hay số lượt? Nếu tần suất hoạt động khác nhau giữa user, cách nào phù hợp hơn?
4. **H04.** So toàn lịch sử với cửa sổ gần đây hoặc trọng số giảm theo thời gian có đủ là thí nghiệm đầu tiên không?
5. **H05.** Nếu phương pháp gần đây tốt hơn, làm sao phân biệt lợi ích do sở thích thay đổi với lợi ích do bài được nghe lặp liên tiếp?
6. **H06.** Có cần đối chiếu xu hướng toàn cộng đồng với xu hướng cá nhân để tránh quy thay đổi độ phổ biến thành thay đổi sở thích user?
7. **H07.** Cần báo cáo nhóm user hoạt động liên tục và nhóm có khoảng nghỉ dài riêng không?
8. **H08.** Nếu không thấy cải thiện từ thông tin gần đây, khi nào nên dừng hướng này để chuyển sang nội dung?

### I. Lyric, audio, metadata và sentiment

**Cần chốt:** một nguồn nội dung đầu tiên, mục đích sử dụng và cách chứng minh đóng góp của từng thành phần.

1. **I01.** Nếu chỉ chọn một nguồn nội dung trước, cô ưu tiên metadata, lyric hay audio? Nguồn đó giải quyết vấn đề cụ thể nào của baseline?
2. **I02.** Em nên dùng embedding có sẵn hay tự trích xuất? Yêu cầu đóng góp có bắt buộc huấn luyện bộ mã hóa không?
3. **I03.** Có cần kiểm tra embedding đúng bài, không trùng hàng và mapping chính xác trước khi dùng? Mức độ kiểm tra mẫu nào đủ?
4. **I04.** Khi thiếu lyric/audio, hệ thống dùng fallback tương tác hay loại bài? Có cần tách đánh giá các nhóm đủ và thiếu nội dung không?
5. **I05.** Hồ sơ user từ nội dung là trung bình embedding các bài đã nghe hay cần trọng số tần suất/gần đây? Cách đơn giản nào nên làm mốc?
6. **I06.** Có thể bắt đầu bằng xếp hạng tương đồng nội dung rồi kết hợp điểm với baseline không? Khi nào mới cần mô hình hợp nhất phức tạp?
7. **I07.** Thí nghiệm loại bỏ thành phần cần gồm những biến thể nào để xác định cải thiện đến từ nội dung, thời gian hay chỉ do đổi catalog?
8. **I08.** Nhãn sentiment đang mô tả cảm xúc trong lời bài hát, cảm xúc âm thanh, hay cảm xúc của người nghe? Nguồn dữ liệu có xác nhận điều đó không?
9. **I09.** Nếu sentiment do mô hình/LLM sinh ra, cần kiểm tra chất lượng nhãn thế nào? Có mẫu đánh giá thủ công, nhãn tham chiếu hoặc độ thống nhất giữa người đánh giá không?
10. **I10.** Có được suy ra tâm trạng user từ các bài họ nghe không? Nếu chỉ có log nghe, nên giới hạn diễn giải đến mức nào?
11. **I11.** Metadata đã có sẵn có thể đáp ứng mục tiêu bài mới trước khi cần sentiment không? Tiêu chí nào chứng minh sentiment cần thiết?
12. **I12.** Nếu dữ liệu đa ngôn ngữ hoặc có nhạc không lời, phương pháp lyric/sentiment sẽ phục vụ những bài nào và bỏ sót những nhóm nào?

### J. Tiêu chí hoàn thành và cách làm việc tiếp theo

**Cần chốt:** sản phẩm lần tới, giới hạn thí nghiệm, thời hạn và điều kiện đổi hướng.

1. **J01.** Buổi báo cáo tiếp theo cô muốn thấy những bảng/biểu đồ nào ngoài bảng metric?
2. **J02.** Có cần một bảng phân tích lỗi cụ thể: bài hiếm, bài ngoài train, nghe lại, khám phá và user ít lịch sử không?
3. **J03.** Cô muốn xem protocol trước khi em chạy, hay cho phép em chạy phương án đã thống nhất rồi báo cáo kết quả?
4. **J04.** Nếu thiếu tài nguyên, phần nào được thu hẹp trước: số cấu hình, số phiên đánh giá hay số mô hình? Phần nào phải giữ để so sánh vẫn có ý nghĩa?
5. **J05.** Cần lưu những gì để có thể tái lập: seed, mapping, mốc chia, cấu hình, phiên bản thư viện, danh sách truy vấn và điểm từng user?
6. **J06.** Khi nào cần thêm dataset hoặc thêm mô hình, và khi nào nên dừng mở rộng để tập trung phân tích kết quả hiện có?
7. **J07.** Nếu muốn điều chỉnh benchmark sau khi xem kết quả, cần đánh dấu là thí nghiệm mới và giữ lại kết quả cũ như thế nào?
8. **J08.** Cô có thể chỉ định một hoặc hai bài báo làm tài liệu chính về bài toán và protocol, thay vì em đọc nhiều hướng cùng lúc không?

## 4. Phương án đề xuất để cô chỉnh trực tiếp

Đây là phương án mang đi trao đổi, không phải cấu hình đã được duyệt. Kế hoạch triển khai chi tiết đang ở [tasks/plan.md](../tasks/plan.md).

| Nội dung | Phương án ban đầu | Cô đồng ý / chỉnh thành |
| --- | --- | --- |
| Mục tiêu | Top 10 cho phiên tiếp theo của user đã có lịch sử | … |
| Nhãn | Các bài khác nhau trong phiên mục tiêu | … |
| Item | Khóa nghệ sĩ/tên chuẩn hóa, ghi giới hạn bản thu | … |
| Chia thời gian | Hai mốc chung, giữ phiên nguyên vẹn; chọn mốc trước khi xem điểm test | … |
| Phạm vi lần chạy đầu | Tối đa một phiên validation và một phiên test/user có lịch sử train | … |
| Lịch sử truy vấn | Chỉ các sự kiện trước phiên mục tiêu; cùng quy tắc cho mọi mô hình | … |
| Cập nhật mô hình | Item model học từ train; nếu cập nhật hồ sơ user thì chỉ dùng quá khứ và ghi rõ | … |
| Catalog | Toàn bộ bài có trong train; cùng tập ứng viên giữa baseline | … |
| Bài đã nghe | Được xuất hiện; tách điểm nghe lại/khám phá | … |
| Mục tiêu ngoài catalog | Giữ trong mẫu số metric chính; báo cáo tỷ lệ được hỗ trợ và điểm trên tập hỗ trợ riêng | … |
| Lọc dữ liệu | Chưa lọc theo mức hỗ trợ; nếu thử thì là thí nghiệm riêng dựa trên train | … |
| Baseline | MostPopular, tần suất cá nhân, Implicit ALS | … |
| Metric | Recall@10, NDCG@10; trung bình theo user, thêm số mẫu và độ hỗ trợ | … |
| Chọn tham số | Dùng validation, cố định lựa chọn trước đánh giá test | … |
| Cold-start | Thống kê giới hạn trước; triển khai nội dung sau khi chốt loại cold-start | … |
| Hướng cải thiện | Chỉ một hướng sau baseline: thời gian hoặc một nguồn nội dung | … |
| Mốc bàn giao | Protocol + thống kê split + bảng baseline + phân tích giới hạn | … |

## 5. Mẫu ghi kết luận ngay sau buổi gặp

Không ghi “cô đồng ý” nếu chưa trao đổi rõ mục đó. Với mục còn mở, ghi người cần kiểm tra, bằng chứng cần thu thập và thời hạn quyết định.

- **Ngày trao đổi:** …
- **Bài toán được chọn:** …
- **Câu hỏi nghiên cứu chính:** …
- **“Bài mới” được định nghĩa là:** …
- **Protocol/bài báo tham chiếu:** …
- **Quy định thời gian và lịch sử đầu vào:** …
- **Tập ứng viên và xử lý mục tiêu ngoài tập:** …
- **Nghe lại có được phép không:** …
- **Chính sách lọc và lý do:** …
- **Baseline bắt buộc:** …
- **Metric chính và cách lấy trung bình:** …
- **Các nhóm cần báo cáo riêng:** …
- **Hướng cải thiện được ưu tiên và bằng chứng để chọn:** …
- **Việc chưa làm trong giai đoạn này:** …
- **Điểm còn chưa chốt / người kiểm tra / thời hạn:** …
- **Sản phẩm lần báo cáo tới và hạn nộp:** …

### Câu xác nhận cuối buổi

> Để em xác nhận lại: trước mắt em làm [mục tiêu], dùng [dữ liệu và cách chia], cho phép [quy tắc nghe lại], xếp hạng trên [tập ứng viên], so [baseline] bằng [metric]. Phần [nội dung/cold-start/sentiment] để sau. Lần tới em gửi [sản phẩm] vào [thời điểm]. Em hiểu như vậy đã đúng ý cô chưa?

## 6. Những phân biệt cần giữ rõ khi trao đổi

| Dễ nhầm | Cách nói chính xác hơn |
| --- | --- |
| Độ thưa cao = dữ liệu xấu | Độ thưa mô tả thiếu tương tác quan sát; cần xem độ hỗ trợ và kết quả thực nghiệm |
| Bài ít người nghe = noise | Ít người nghe là ít bằng chứng; cần tiêu chí riêng để xác nhận dữ liệu lỗi |
| Chưa nghe = không thích | Chưa có lượt nghe được ghi nhận, chưa biết mức quan tâm |
| Bài user chưa nghe = item cold-start | Phải kiểm tra bài có tương tác của người khác trong train hay không |
| Bài ngoài train = mới phát hành | Không suy ra ngày phát hành chỉ từ thiếu tương tác train |
| Sentiment bài hát = tâm trạng user | Đây là hai khái niệm khác nhau, cần bằng chứng để liên hệ |
| Lọc xong điểm cao hơn = mô hình tốt hơn | Cần kiểm tra truy vấn, catalog, mục tiêu bị loại và phạm vi phục vụ |
| Tỷ lệ nghe lặp toàn file = tỷ lệ nghe lại test | Phải tính nhãn nghe lại từ lịch sử trước mỗi truy vấn test |
| Toàn bộ session có 10 lượt = phiên tự nhiên dài 10 lượt | Cần kiểm tra cách dataset tạo session |
| Thêm lyric/audio = đã giải quyết cold-start | Phải có thí nghiệm bài không có tương tác train và nội dung được phép sử dụng |

Tài liệu này tổng hợp câu hỏi và đề xuất từ bối cảnh hiện tại. Những vấn đề về nguồn nhãn, cách tạo session, cold-start và chất lượng nội dung được đặt dưới dạng cần xác minh; chưa coi chúng là đặc tính đã được chứng minh của dataset.
