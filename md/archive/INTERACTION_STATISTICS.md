# Thống kê tương tác người dùng–bài hát

## 1. Nguồn và phạm vi

**Trạng thái: đã tính trực tiếp từ file dữ liệu**, không sao chép số thống kê trong paper.

- File: `D:\Project\music_recommendation\dataset\MMMR-Data-LLM\MMMR-Data-LLM\Completion Ratio\user_sessions_with_completion.csv`.
- SHA-256: `8dd53f66fef037f748b04963a27a40d2b6f451e2a8fbffee3f8e0c60df1fd331`.
- Thời điểm chạy (UTC+07:00): `2026-10-08T10:34:28+07:00`.
- Đọc 4.213.960 dòng dữ liệu; giữ
  4.213.960 dòng có user, nghệ sĩ và tên bài; loại
  0 dòng thiếu một trong ba trường này.
- Chi tiết dòng thiếu (mỗi dòng tính một lý do đầu tiên): `{}`.
- Khóa bài là cặp tên nghệ sĩ/tên bài sau bỏ khoảng trắng hai đầu và chuyển chữ thường,
  cùng quy ước ghép trong báo cáo dataset. Không dùng `track_index=0` làm mã bài.
  Quy ước theo tên có thể gộp các phiên bản cùng tên hoặc tách tên viết khác nhau;
  số bài ở đây là số khóa phân biệt theo quy ước đó, chưa phải kiểm chứng MusicBrainz ID.
- Giữ mọi dòng hợp lệ khi đếm lượt nghe; kiểm chứng khóa sự kiện được ghi bên dưới nếu có audit cùng SHA-256.
  Nghe cùng một bài nhiều lần là tương tác lặp, không tự động là lỗi dữ liệu.
- Phạm vi ma trận là user/bài xuất hiện trong các dòng hợp lệ của file này;
  không phải toàn bộ catalog và không gọi đây là dữ liệu chưa lọc nếu nguồn đã qua xử lý.

### Kiểm chứng nguồn và định danh

- File ZIP có 1.732.493.015 byte, MD5 `69f98a0ebf0a11eaeadd4a6c08592c5f`;
  đối chiếu checksum Zenodo: **khớp**.
- Có 382.728 cặp nghệ sĩ/tên bài trước chuẩn hóa,
  382.727 cặp sau chuẩn hóa và
  383.674 `track_id` khác nhau.
  Đây là các định nghĩa item khác nhau; mọi thống kê và ngưỡng lọc trong báo cáo này
  nhất quán dùng **cặp nghệ sĩ/tên đã chuẩn hóa**. Không thay số item từ một định nghĩa
  khác vào mẫu số tính độ thưa. Con số 295.957 bài trong mô tả cũ không được tái hiện
  bởi các cách đếm trên file tải về này; chưa đủ bằng chứng để giải thích nguồn chênh lệch.
- Không có `track_id` trống: 0 dòng thiếu.
- Kiểm tra khóa `(user_id, timestamp, nghệ sĩ/tên đã chuẩn hóa)`:
  **0 dòng trùng vượt lần đầu**.
  Phép kiểm tra hoàn chỉnh cho file này vì các dòng được nhóm liên tục theo user;
  kiểm tra này không chứng minh mọi loại sai sót dữ liệu đều đã được phát hiện.
- Timestamp trong file: **2005-02-14T00:00:07 đến 2009-06-19T19:48:39**.
- Có 421.396 cặp `(user_id, session_id)`;
  phân bố số dòng/phiên: `{'10': 421396}`.
  Trong bản tải về, mỗi phiên có đúng 10 dòng; không dùng bản này để suy ra phân bố
  độ dài phiên tự nhiên trước khi tác giả xử lý dữ liệu.
- `track_index` của log nằm trong khoảng 0–110.000,
  có 1.052.019 dòng trống
  (24,97%) và
  1.016 dòng mang index 0.
  Index 0 cũng xuất hiện ở một bài có tên thật trong catalog tải về; không tự động
  coi index 0 là padding hoặc coi index trong log là vị trí của một dòng catalog.
- Catalog metadata có 50.029 dòng nhưng chỉ
  50.000 khóa nghệ sĩ/tên khác nhau.
  Có 49.962 khóa catalog xuất hiện trong log;
  ghép bằng tên chỉ giữ được 2.484.851 lượt nghe
  (58,97%).
  Vì vậy, giới hạn nghiên cứu vào Top-50K sẽ làm thay đổi tập đánh giá và cần tính lại
  thống kê. Ma trận toàn log dưới đây không phải ma trận chỉ gồm các bài có metadata.

Chi tiết kiểm chứng: `statistics/source_audit.json`. Các cảnh báo định danh không
phải lý do để xóa hàng loạt lượt nghe hợp lệ.


## 2. Tổng quan

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng | 814 |
| Bài phân biệt theo khóa nghệ sĩ/tên | 382.727 |
| Lượt nghe hợp lệ | 4.213.960 |
| Cặp user–bài khác nhau | 1.704.234 |
| Ô trong ma trận U × I | 311.539.778 |
| Mật độ | 0,55% |
| Độ thưa / Complement Ratio | 99,45% |
| Lượt nghe vượt quá lần đầu trên mỗi cặp | 59,56% |

Một user nghe một bài 100 lần tạo 100 lượt, nhưng chỉ một cặp user–bài có tương tác.
Mật độ = số cặp khác nhau / (U × I); độ thưa = 1 − mật độ.
Trong phạm vi trên, **99,45% ô chưa có tương tác quan sát được**.
Ô trống không chứng minh user không thích bài. Completion Ratio (tỷ lệ thời lượng nghe)
là đại lượng khác, không dùng để tính độ thưa.

Tỷ lệ lượt vượt lần đầu chỉ mô tả mức lặp trong file; không phải phép đo bản ghi trùng
hoặc tỷ lệ nghe lại được dự đoán trên test. Nhiều lượt nghe cũng không đồng nghĩa
với ma trận dày nếu chúng lặp trên các cặp user–bài đã biết.

## 3. Phân bố hoạt động và người nghe

| Đại lượng | Min | P25 | Trung vị | Trung bình | P75 | P95 | P99 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| User: lượt nghe | 500 | 1.632,5 | 3.505 | 5.176,86 | 6.960 | 15.060,5 | 21.867,5 | 41.110 |
| User: bài khác nhau | 157 | 857,5 | 1.571,5 | 2.093,65 | 2.788,75 | 5.334,7 | 8.093,04 | 18.515 |
| Bài: lượt nghe | 1 | 2 | 5 | 11,01 | 10 | 39 | 115 | 1.016 |
| Bài: người nghe khác nhau | 1 | 1 | 2 | 4,45 | 4 | 16 | 43 | 235 |

**Cách đọc:** Min/Max là hai đầu phân bố; trung vị là mức ở giữa; P25/P75/P95/P99
là các phân vị 25/75/95/99%, dùng nội suy tuyến tính trên dãy đã sắp xếp.
Với dữ liệu nguyên, phân vị có thể là số thập phân; các điểm bằng nhau làm tỷ lệ
phần tử ≤ phân vị khác đúng mức phần trăm danh nghĩa. Trung bình là tổng chia số
user/bài, dễ bị các giá trị lớn kéo lên.

- Một user có trung vị **1.571,5 bài khác nhau**;
  trung bình là **2.093,65**; ít nhất
  **157**, nhiều nhất **18.515**.
- Số lượt nghe/user có trung vị **3.505**,
  trung bình **5.176,86**. Đây là số lần nghe, không phải số bài.
- Một bài có trung vị **2 user khác nhau**;
  trung bình **4,45**; ít nhất
  **1**, nhiều nhất **235**.

**Diễn giải kết quả:** Trung bình số bài/user lớn hơn trung vị khoảng
1,33 lần; nhóm user nghe
nhiều kéo trung bình lên, nên không xem trung bình là mức hoạt động của mọi người.
Trung vị số bài/user có phần thập phân là do nội suy/lấy giữa hai giá trị trung tâm,
không có nghĩa một user nghe một phần của một bài trong cách đếm này.
Ở phía bài hát, trung bình số người nghe lớn hơn trung vị khoảng
2,23 lần, cho thấy bài có
nhiều người nghe kéo trung bình lên. Hai phía user/item cần được đọc riêng:
user có thể nghe nhiều bài, trong khi từng bài vẫn được rất ít user nghe chung.

Mức tập trung lượt nghe:

- Top 9 user (làm tròn lên 1% số user) đóng góp **5,88%** lượt nghe.
- Top 3.828 bài (làm tròn lên 1% số bài) đóng góp **18,15%** lượt nghe.

So sánh trung bình với trung vị và tỷ trọng top 1% để xem phần lớn hoạt động có
tập trung vào một nhóm nhỏ không. Một con số độ thưa không thể mô tả sự tập trung này.

![Phân bố số bài/user và số user/bài](statistics/distributions.png)

Biểu đồ dùng thang log trên cả hai trục để thể hiện cả nhóm nhỏ lẫn đuôi phân bố.
Đường đỏ là trung vị. Chiều cao cột là số user/bài trong khoảng giá trị, không phải
số lượt nghe; các khoảng trên trục X có độ rộng tăng theo cấp số nhân.

## 4. Các bài có ít người nghe

| Số người nghe/bài | Số bài | % bài | Lượt nghe | % lượt |
| --- | --- | --- | --- | --- |
| 1 user | 151.875 | 39,68% | 530.164 | 12,58% |
| 2–4 user | 144.751 | 37,82% | 857.272 | 20,34% |
| 5–9 user | 49.447 | 12,92% | 684.940 | 16,25% |
| 10–49 user | 33.787 | 8,83% | 1.523.193 | 36,15% |
| ≥50 user | 2.867 | 0,75% | 618.391 | 14,67% |

Bảng này cho biết nhóm bài ít người nghe chiếm bao nhiêu catalog quan sát và bao
nhiêu lượt nghe. Nếu một ngưỡng loại nhiều bài nhưng ít lượt, nó làm tập dễ học hơn
về độ hỗ trợ, đồng thời thu hẹp đáng kể phạm vi bài được phục vụ. Ít user không
đồng nghĩa với noise: có thể là bài ít phổ biến hoặc chỉ xuất hiện gần cuối thời gian ghi log.

## 5. Mô phỏng tác động của ngưỡng lọc

| User ≥ bài | Bài ≥ user | User còn | Bài còn | Lượt còn | % lượt giữ | % user giữ | % bài giữ | Độ thưa |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 814 | 382.727 | 4.213.960 | 100% | 100% | 100% | 99,45% |
| 100 | 1 | 814 | 382.727 | 4.213.960 | 100% | 100% | 100% | 99,45% |
| 500 | 1 | 752 | 380.701 | 4.159.890 | 98,72% | 92,38% | 99,47% | 99,41% |
| 1000 | 1 | 558 | 370.052 | 3.842.370 | 91,18% | 68,55% | 96,69% | 99,26% |
| 1 | 2 | 814 | 230.852 | 3.683.796 | 87,42% | 100% | 60,32% | 99,17% |
| 1 | 5 | 814 | 86.101 | 2.826.524 | 67,08% | 100% | 22,5% | 98,33% |
| 1 | 10 | 814 | 36.654 | 2.141.584 | 50,82% | 100% | 9,58% | 97,15% |
| 500 | 5 | 752 | 86.101 | 2.790.031 | 66,21% | 92,38% | 22,5% | 98,22% |
| 1000 | 5 | 558 | 86.101 | 2.568.896 | 60,96% | 68,55% | 22,5% | 97,82% |
| 1000 | 10 | 558 | 36.654 | 1.941.582 | 46,07% | 68,55% | 9,58% | 96,3% |

Ngưỡng user là **số bài khác nhau**, ngưỡng bài là **số user khác nhau**, tính trên
toàn bộ file để phân tích mô tả. Mỗi kịch bản lọc một lần dựa trên độ hỗ trợ ban đầu;
không phải k-core lặp đến hội tụ. Sau lọc, chỉ đếm user/bài vẫn có tương tác.
Khi lọc đồng thời, độ hỗ trợ cuối cùng có thể thấp hơn ngưỡng do đầu còn lại bị loại.

Các kịch bản không sửa hoặc xuất một dataset đã lọc; chúng chỉ đo tác động.
Độ thưa giảm không chứng minh mô hình tốt hơn: tập user/bài và số ô đã thay đổi.
Nếu dùng ngưỡng cho huấn luyện, phải tính lại bằng **train**, không dùng hỗ trợ từ
validation/test; báo cáo riêng user/bài ngoài phạm vi để tránh che mất cold-start.

**Kết luận sử dụng:** Chưa tự động loại user/bài ít tương tác. Trước hết chọn mức
giữ lượt nghe và độ phủ user/bài có thể chấp nhận, rồi kiểm tra baseline trên cùng
protocol. Có thể báo cáo song song toàn tập và tập đủ hỗ trợ. Các thống kê trên
không đủ để kết luận user ít tương tác hay bài hiếm là lỗi.

### Đề xuất dựa trên kết quả thực tế

- User ít bài nhất vẫn có **157 bài khác nhau** và
  user ít lượt nhất có **500 lượt**. Không có cơ sở
  cần lọc thêm user chỉ vì ngưỡng nhỏ như 5, 10 hay 20 bài.
- Mức độ đánh đổi khi chỉ lọc bài:

| Ngưỡng số người nghe/bài | % bài loại | % lượt nghe mất | Số bài giữ |
| --- | --- | --- | --- |
| 2 | 39,68% | 12,58% | 230.852 |
| 5 | 77,5% | 32,92% | 86.101 |
| 10 | 90,42% | 49,18% | 36.654 |

**Cách bắt đầu:** Giữ toàn bộ log cho EDA và đánh giá độ phủ. Nếu cần một tập đủ
hỗ trợ để thử baseline, ngưỡng bài có ≥2 user là một phương án nhẹ hơn ≥5 hoặc ≥10;
vẫn phải chấp nhận lượng bài/lượt mất ở bảng trên và tính ngưỡng lại trên train.
Đây là đề xuất phạm vi thử nghiệm, chưa phải kết luận mô hình sẽ tốt hơn.
Giữ nhóm bài hiếm để báo cáo riêng; chưa tạo dataset lọc hoặc thay đổi file gốc.

## 6. Cần làm gì từ kết quả thống kê?

**Quyết định đề xuất:** Giữ log gốc và toàn bộ user hiện tại; chốt một benchmark theo
thời gian cho gợi ý phiên tiếp theo; chạy baseline đơn giản; sau đó mới kiểm tra
lọc bài hiếm, sở thích gần đây và nội dung. Các việc dưới đây là kế hoạch thực nghiệm,
chưa phải kết quả mô hình và chưa được thực hiện trong đợt thống kê này.

### 6.1. Chuyển từng kết quả thành quyết định

| Kết quả quan sát | Ý nghĩa | Việc cần làm | Điều chưa được kết luận |
| --- | --- | --- | --- |
| User ít bài nhất có 157 bài khác nhau; toàn bộ file có 814 user | Không có user chỉ nghe vài bài trong bản này; nhiều lượt không đồng nghĩa nhiều người dùng độc lập | Giữ user ở bước đầu; tính lại độ hỗ trợ trên train; báo cáo metric trung bình theo user | Chưa chứng minh mọi user đều có đủ lịch sử trước mốc train hoặc mô hình tổng quát cho user mới |
| Trung bình số bài/user 2.093,65 cao hơn trung vị 1.571,5 | Một nhóm user hoạt động nhiều kéo trung bình lên | Khi phân tích kết quả, chia nhóm theo độ hỗ trợ train và dùng trung vị/phân vị; tránh để user nhiều lượt chi phối điểm chung | Chưa có bằng chứng để xóa user hoạt động nhiều như bot/noise |
| Độ thưa 99,45%; chỉ 1.704.234 cặp có tương tác | Phần lớn user chưa được quan sát nghe phần lớn bài | Lưu tương tác bằng ma trận thưa; thử baseline cho implicit feedback; phân biệt chưa nghe với không thích | Độ thưa không xác định mô hình tốt nhất và không phải nhãn cảm xúc |
| Một bài có trung vị 2 người nghe | Nhiều bài có ít tín hiệu chia sẻ giữa user | Giữ nhóm bài hiếm để đo độ phủ; thử lọc nhẹ trên train nếu cần tập đủ hỗ trợ | Bài ít người nghe chưa chắc sai dữ liệu hoặc không đáng gợi ý |
| 59,56% lượt vượt lần đầu trên mỗi cặp | Có nhiều tương tác lặp trong toàn bộ file | Cho phép gợi ý bài đã nghe trong benchmark chính; thêm baseline bài user thường nghe; tách kết quả nghe lại/khám phá | Tỷ lệ này chưa phải tỷ lệ nghe lại trong test, chưa chứng minh sở thích gần đây đã thay đổi |
| Các phạm vi toàn log và catalog khác nhau; index cần kiểm tra | Giới hạn vào các bài có nội dung có thể làm mất nhiều lượt và đổi bài toán | Dùng khóa nghệ sĩ/tên đã chuẩn hóa để ghép; ghi lại độ phủ; giữ cùng phạm vi khi so sánh thêm nội dung | Chưa thể gọi mọi bài thiếu embedding là noise hoặc so trực tiếp điểm giữa hai catalog khác nhau |

### 6.2. Việc đầu tiên: viết quy định đánh giá trước khi huấn luyện

Tạo một bản quy định benchmark, dự kiến ở `md/BENCHMARK_PROTOCOL.md`, với các nội dung:

1. **Mục tiêu:** Từ lịch sử trước một phiên, xếp hạng 10 bài cho phiên nghe tiếp theo.
   Nhãn mục tiêu là tập bài khác nhau trong phiên mục tiêu. Phiên có 10 lượt vẫn có
   thể có dưới 10 bài khác nhau nếu có nghe lặp; không ép số bài mục tiêu thành 10.
2. **Định nghĩa item:** Dùng nhất quán khóa nghệ sĩ/tên đã chuẩn hóa như EDA.
   Không thay `track_id` hoặc `track_index` vào giữa các thí nghiệm mà không xây dựng
   lại mapping và thống kê. Các phiên bản cùng tên có thể bị gộp theo quy ước này;
   ghi rõ giới hạn đó thay vì coi đây là định danh bản thu đã được xác minh.
3. **Chia thời gian:** Chọn hai mốc T1/T2 sau khi xem mức hoạt động theo thời gian.
   Train ở trước T1, validation giữa T1/T2, test sau T2. Giữ nguyên phiên khi chia;
   quy định và ghi số phiên bị loại nếu một phiên cắt qua mốc. Chưa chọn ngày cụ thể
   vì phân bố hoạt động theo thời gian chưa được phân tích trong đợt thống kê này.
4. **Không nhìn tương lai:** Tính popularity, tần suất user, ngưỡng lọc và tham số
   học chỉ từ train; chọn tham số trên validation. Nếu cập nhật lịch sử ở từng lần
   dự đoán, chỉ dùng lượt đã xảy ra trước phiên mục tiêu, theo cùng quy định cho mọi mô hình.
5. **Tập ứng viên:** Benchmark đầu tiên dùng các bài có tương tác trong train,
   với cùng tập ứng viên giữa các baseline. Đếm riêng bài mục tiêu ngoài tập này
   và tỷ lệ mục tiêu được hỗ trợ; không âm thầm bỏ chúng khỏi báo cáo. Đây là phạm vi
   item đã có tương tác, chưa phải benchmark cold-start.
6. **Metric:** Recall@10 đo tìm lại được bao nhiêu bài mục tiêu; NDCG@10 đánh giá
   việc đưa các bài mục tiêu lên đầu danh sách. Tính điểm theo phiên, lấy trung bình
   trong từng user rồi trung bình giữa các user đủ điều kiện để tránh user nhiều
   phiên chi phối. Ghi cả số user/phiên đánh giá và tỷ lệ mục tiêu được hỗ trợ.
7. **Nghe lại và khám phá:** Cho phép ứng viên user từng nghe trong benchmark chính.
   Tách bài mục tiêu thành đã nghe và chưa nghe dựa trên lịch sử trước phiên mục tiêu.
   Báo cáo metric/tỷ lệ mục tiêu cho từng nhóm; nhóm không có mục tiêu tương ứng
   cần được ghi nhận, không chia Recall cho 0.

**Đầu ra cần có:** Một quy định benchmark cố định và bảng thống kê train/validation/test
gồm user, bài, lượt, cặp khác nhau, độ thưa và độ phủ. Chỉ sau bước này mới có cơ sở
so sánh mô hình. Tách dữ liệu theo thời gian giúp hạn chế rò rỉ thông tin tương lai;
xem [nghiên cứu về data leakage](https://arxiv.org/abs/2010.11060).

### 6.3. Xử lý lọc dữ liệu như một thí nghiệm

**Giữ log gốc làm nguồn đối chiếu.** Chưa có dòng thiếu user/nghệ sĩ/tên bài hoặc
trùng khóa sự kiện được xác nhận trong file hiện tại, nên không có cơ sở cần xóa
thêm những dòng đó. Những kiểm tra này chưa loại trừ mọi sai sót ở nguồn dữ liệu.

Sau khi chia thời gian, tạo hai phạm vi thử nghiệm:

- **A — Toàn bộ tương tác train hợp lệ:** Giữ cả bài có một user nghe để xem baseline
  hoạt động và phục vụ được phạm vi nào. Vẫn cần đếm mục tiêu test ngoài catalog train.
- **B — Train chỉ giữ bài có ít nhất hai user khác nhau:** Một phép thử độ hỗ trợ
  nhẹ hơn ngưỡng năm hoặc mười user. Ngưỡng này tính trên train; không dùng số người
  nghe toàn file để quyết định một bài được vào train.

Với toàn file hiện tại, ngưỡng hai user loại 39,68% bài và 12,58% lượt; ngưỡng năm
user loại 77,50% bài và 32,92% lượt. Những tỷ lệ này chỉ minh họa mức đánh đổi đã đo,
**không phải tỷ lệ giữ lại đã biết trên train**. B cần được thống kê lại sau khi chia.

Để đánh giá tác động của lọc, so sánh A/B trên cùng nhóm truy vấn và tập ứng viên
chung khi đo chất lượng xếp hạng; đồng thời báo cáo riêng số mục tiêu, user và bài
mỗi phạm vi phục vụ được. Nếu B được điểm cao hơn trên một tập ứng viên nhỏ hơn,
chưa thể nói lọc làm mô hình tốt hơn trên toàn bộ bài toán.

**Quyết định lọc chỉ được đưa ra sau khi có cả metric và độ phủ.** Chưa chọn ngưỡng
năm/mười user chỉ để làm độ thưa thấp hơn. User ít tương tác trước mốc train hoặc
không còn tương tác sau lọc phải được báo cáo riêng, dù mọi user trên toàn file có
nhiều lượt nghe.

### 6.4. Dựng ba baseline theo thứ tự

| Thứ tự | Baseline | Dữ liệu sử dụng | Câu hỏi cần trả lời |
| --- | --- | --- | --- |
| 1 | MostPopular | Số lượt nghe từng bài trong train | Chỉ gợi ý bài phổ biến đã đạt mức nào? |
| 2 | Bài user thường nghe | Tần suất nghe từng bài của user trong lịch sử được phép dùng; fallback MostPopular nếu thiếu ứng viên | Hành vi nghe lại giải thích được bao nhiêu kết quả? |
| 3 | Implicit ALS | Ma trận user–bài từ tương tác train | Học quan hệ cộng tác có bổ sung giá trị ngoài hai cách đơn giản không? |

Dùng cùng benchmark, tập ứng viên và chính sách nghe lại cho cả ba. Lượt nghe là
phản hồi ẩn; tần suất có thể cung cấp độ tin cậy cho tín hiệu quan tâm, không tự
động trở thành điểm yêu thích 1–5 sao. ALS là baseline đáng thử, không phải mô hình
đã được chứng minh tốt nhất bởi EDA. Xem [bài báo về implicit feedback](https://yifanhu.net/PUB/cf.pdf).

**Bảng kết quả tối thiểu:** Tên baseline, Recall@10, NDCG@10, số user/phiên đánh giá,
độ phủ mục tiêu và điểm nghe lại/khám phá. Nếu ALS không thắng, giữ kết quả đó và
kiểm tra protocol, mapping, độ hỗ trợ; chưa tự động chuyển sang mô hình lớn hơn.
Việc mô hình hóa nghe lại cũng có cơ sở trong [nghiên cứu PISA](https://arxiv.org/abs/2408.16578).

### 6.5. Chỉ chọn một hướng cải thiện sau baseline

- Nếu baseline tần suất user tốt ở nghe lại nhưng yếu ở khám phá: ưu tiên thử **một
  nguồn nội dung có sẵn** và đánh giá riêng các bài user chưa nghe. Mô hình tìm bài
  tương tự trong cùng catalog chưa tự động chứng minh khả năng xử lý item cold-start.
- Nếu muốn kiểm tra sở thích gần đây: so hồ sơ/tần suất từ toàn lịch sử với lịch sử
  gần đây trên cùng benchmark. Chọn cửa sổ bằng validation. EDA tổng hợp hiện tại
  chưa cung cấp bằng chứng người dùng đổi sở thích theo thời gian.
- Khi thêm lyrics/audio: báo cáo lại số bài và lượt còn được hỗ trợ; so baseline
  tương tác và biến thể có nội dung trên cùng tập bài. Chưa ghép lyrics + audio +
  metadata + sentiment cùng lúc vì sẽ khó xác định thành phần nào tạo thay đổi.

### 6.6. Việc bạn nên bắt đầu ngay

1. **Chốt bản quy định benchmark** ở mục 6.2, đặc biệt mục tiêu, thời gian và tập ứng viên.
2. **Chia dữ liệu và thống kê lại từng phần**, kiểm tra độ hỗ trợ user/item chỉ trên train.
3. **Chạy MostPopular và bài user thường nghe**, lập bảng metric kèm độ phủ.
4. **Chạy Implicit ALS** trên cùng điều kiện, rồi mới quyết định thử lọc hoặc một hướng cải thiện.

Mốc hoàn thành tiếp theo là **một benchmark cố định và bảng kết quả baseline**, chưa
phải một mô hình đa phương thức hoàn chỉnh. Không cần thu thập thêm dữ liệu hoặc
huấn luyện sentiment để bắt đầu các bước này.

## 7. Chạy lại và dữ liệu chi tiết

```powershell
python scripts/audit_dataset.py
python scripts/dataset_statistics.py "D:\Project\music_recommendation\dataset\MMMR-Data-LLM\MMMR-Data-LLM\Completion Ratio\user_sessions_with_completion.csv"
python scripts/test_dataset_statistics.py
```

Trong `D:\Project\music_recommendation\md\statistics` có `users.csv`, `songs.csv`, `filter_scenarios.csv`, `summary.json`
và biểu đồ nếu matplotlib có sẵn. Bộ kiểm tra dùng dữ liệu giả để kiểm chứng đếm
lặp, khóa bài, độ thưa, lọc và phân vị; các số liệu trong báo cáo này đến từ file nguồn.
