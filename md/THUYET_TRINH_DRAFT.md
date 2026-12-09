# Draft nội dung thuyết trình cuối kỳ — IT4613 Nhóm 03

> Bản nháp để cả nhóm duyệt **trước khi sửa slide**. Khi đã duyệt, nội dung sẽ được đưa vào `md/Music_Recsys.pptx`
> (sửa tại chỗ). Kịch bản cũ `md/KICH_BAN_THUYET_TRINH.md` là kịch bản của buổi phê duyệt đề xuất, giờ không còn dùng.

- **Thời gian:** chiều thứ Năm 10/12/2026, khoảng 15 phút trình bày và phần hỏi đáp.
- **Nguồn số liệu:** mọi con số lấy từ `md/REPORT.md` (bản đã nộp sáng 09/12). Mục báo cáo tương ứng được ghi ở mỗi slide
  để tra nhanh khi bị hỏi.
- **Phân công gợi ý** (nhóm có thể đổi): Thành trình bày bài toán, phương pháp, kết quả và thử nghiệm người dùng; Nghĩa
  trình bày dữ liệu, bias, long tail và người dùng mới; Kiên trình bày hệ thống và demo.

## Khung thời gian

| # | Slide | Người nói | Thời lượng | Mục báo cáo |
| --- | --- | --- | --- | --- |
| 1 | Tiêu đề, thành viên | Thành | 0:30 | — |
| 2 | Bài toán | Thành | 1:00 | 1.2 |
| 3 | Dữ liệu và long tail | Nghĩa | 1:00 | 2.1–2.2 |
| 4 | Bias của dữ liệu | Nghĩa | 1:00 | 2.4 |
| 5 | Tín hiệu cho lọc cộng tác | Nghĩa | 0:30 | 2.5 |
| 6 | Phương pháp: mô hình lai | Thành | 1:15 | 3 |
| 7 | Thiết kế đánh giá A, B, C | Thành | 1:00 | 4.1 |
| 8 | So sánh với baseline | Thành | 1:15 | 4.2 |
| 9 | So sánh với bài báo (kịch bản C) | Thành | 0:45 | 4.2 |
| 10 | Đóng góp từng thành phần, cập nhật trong phiên | Thành | 0:45 | 4.3–4.4 |
| 11 | Long tail và popularity bias | Nghĩa | 0:45 | 4.5 |
| 12 | Người dùng mới | Nghĩa | 0:45 | 4.6 |
| 13 | Hệ thống và ba chế độ | Kiên | 0:45 | 5.1, 5.4 |
| 14 | Demo | Kiên | 1:45 | 5.2 |
| 15 | Thử nghiệm với người dùng | Thành | 1:30 | 4.7 |
| 16 | Kết luận, giới hạn, hướng phát triển | Thành | 0:30 | 8 |
| | **Tổng** | | **≈ 15:00** | |

Nếu bị quá giờ: rút gọn slide 5 và 10 xuống mỗi slide một câu, demo chỉ chạy một vòng.

---

## Slide 1 — Tiêu đề (0:30, Thành)

**Trên slide:** tên đề tài, "IT4613 — Nhóm 03", ba thành viên và MSSV.

**Nói:**
> Em chào cô và các bạn. Nhóm 03 trình bày hệ gợi ý bài hát **mới** cho người dùng dựa trên lịch sử nghe nhạc.
> Nhóm gồm ba thành viên là Đỗ Đức Thành, Lưu Trọng Nghĩa và Trần Trung Kiên.

## Slide 2 — Bài toán (1:00, Thành)

**Trên slide:** sơ đồ Input → Mô hình → Output và ba ràng buộc.

- **Input:** lịch sử nghe của người dùng (bài, nghệ sĩ, thời điểm) cùng các bài đã nghe trong phiên hiện tại; với người
  dùng mới thì là vài nghệ sĩ hoặc bài họ tự chọn.
- **Output:** 10 bài người dùng **chưa từng nghe**, đã xếp hạng, có lý do gợi ý, và được cập nhật sau mỗi bài nghe.
- **Ràng buộc:** chỉ có phản hồi ngầm; chia dữ liệu theo thời gian; tập ứng viên là toàn kho 382.727 bài; thời gian trả
  lời dưới 0,1 giây.

**Nói:**
> Trong dữ liệu của nhóm, gần 60% lượt nghe là nghe lại bài cũ. Gợi ý lại bài cũ thì rất dễ, nên theo góp ý của cô, nhóm
> chỉ gợi ý bài người dùng chưa nghe. Bài toán khó ở ba điểm: dữ liệu chỉ có lượt nghe, không có điểm đánh giá; lượt nghe
> tập trung vào ít bài phổ biến; và sở thích thay đổi theo từng phiên nghe.

## Slide 3 — Dữ liệu và long tail (1:00, Nghĩa)

**Trên slide:** bảng quy mô và hình `statistics/cf/long_tail.png`.

| Chỉ số | Giá trị |
| --- | --- |
| Người dùng / bài / nghệ sĩ | 814 / 382.727 / 43.405 |
| Lượt nghe | 4.213.960 |
| Độ thưa người dùng × bài | 99,45% |
| Phiên (10 lượt mỗi phiên) | 421.396 |
| Thời gian | 2005–2009 |

**Nói:**
> Nhóm dùng LastFM-1K, bản MMMR-Data-LLM. Ma trận người dùng × bài thưa 99,45%. Long tail rất rõ: 39,7% số bài chỉ có
> 1 người nghe, 10% bài phổ biến nhất chiếm 54,4% lượt nghe, hệ số Gini là 0,64. Với gần 40% kho bài, lọc cộng tác gần như
> không có dữ liệu để học.

## Slide 4 — Bias của dữ liệu (1:00, Nghĩa)

**Trên slide:** hai cột, "bias do hành vi thật" và "bias do cách thu thập".

| Do hành vi thật — mô hình nên học | Do cách thu thập — cần kiểm soát |
| --- | --- |
| Nghe lại 59,56% | Độ phổ biến: bài hay được hiển thị thì hay được nghe |
| Trung thành với nghệ sĩ | Ít người dùng đóng góp phần lớn lượt nghe |
| Nghe theo album hoặc playlist | 814 người dùng LastFM, 2005–2009, không có nhạc mới |

**Nói:**
> Theo góp ý của cô, nhóm tách bias thành hai loại. Bias do hành vi thật như nghe lại, trung thành với nghệ sĩ, nghe theo
> album là tín hiệu mô hình nên học, và nhóm đã khai thác chúng. Bias do cách thu thập thì cần kiểm soát: nhóm hiệu chỉnh
> độ đo bằng IPS ở slide 11, và kiểm tra độ cũ của dữ liệu bằng thử nghiệm với người dùng thật ở slide 15.

## Slide 5 — Tín hiệu cho lọc cộng tác (0:30, Nghĩa)

**Trên slide:** danh sách D1–D7, đánh dấu tín hiệu được dùng.

**Nói:**
> Trước khi xây dựng mô hình, nhóm kiểm tra từng nguồn tín hiệu xem có giúp dự đoán bài mới không: dữ liệu mới, nghệ sĩ,
> phiên, thứ tự nghe trong phiên, độ mới, giờ nghe, nội dung và thể loại. Mỗi tín hiệu được giữ lại đều tương ứng với một
> thành phần của mô hình ở slide tiếp theo.

## Slide 6 — Phương pháp: mô hình lai (1:15, Thành)

**Trên slide:** hình `results/figures/flow_pipeline.png` và công thức điểm.

$$\text{score}(u,i) = w_{\text{als}}\,s_{\text{als}} + w_{\text{art}}\,s_{\text{art}} + w_{\text{knn}}\,s_{\text{knn}} + w_{\text{mk}}\,s_{\text{mk}} + \dots$$

- **Implicit ALS** với time-decay và ngữ cảnh khung giờ: sở thích dài hạn (lọc cộng tác, L3).
- **Ưa thích nghệ sĩ:** từ lịch sử, phiên trước và phiên hiện tại.
- **ItemKNN theo phiên** và **xích Markov bậc 1**: gợi ý theo phiên (L6).
- **Nghệ sĩ tương tự và thể loại** lấy từ Deezer: dùng cho bài và người dùng ít dữ liệu.
- **Lai ghép có trọng số** (L7); trọng số được chọn trên validation.

**Nói:**
> Mô hình chính là mô hình lai có trọng số. Mỗi thành phần ứng với một tín hiệu đã kiểm tra ở slide 5. Một thành phần
> không cải thiện kết quả trên validation sẽ nhận trọng số 0, tức là bị loại. Trước khi đánh giá trên tập kiểm tra, mô
> hình được huấn luyện lại trên train và validation.

## Slide 7 — Thiết kế đánh giá (1:00, Thành)

**Trên slide:** hình `results/figures/flow_split.png` và bảng ba kịch bản.

| Kịch bản | Thời điểm gợi ý | Đáp án |
| --- | --- | --- |
| A | Đầu phiên | Bài mới trong phiên |
| B | Giữa phiên, đã biết vài bài đầu | Bài mới trong phần còn lại |
| C | Protocol của bài báo [1] | Bài kế tiếp, có thể là bài đã nghe |

**Nói:**
> Dữ liệu được chia theo thời gian, nên mô hình chỉ thấy quá khứ khi dự đoán tương lai. A và B là hai bài toán chính của
> nhóm, còn C tái hiện protocol của bài báo để so sánh. Độ đo chính là NDCG@10 với KTC 95% bootstrap theo truy vấn (L8).
> Mỗi mô hình chỉ được chấm trên tập kiểm tra một lần, gồm 646 truy vấn ở mỗi kịch bản.

## Slide 8 — So sánh với baseline (1:15, Thành)

**Trên slide:** bảng NDCG@10 trên tập kiểm tra, mỗi kịch bản 646 truy vấn.

| Mô hình | A | B |
| --- | --- | --- |
| MostPop | 0,0008 | 0,0002 |
| BPR | 0,0020 | 0,0009 |
| ALS gốc | 0,0036 | 0,0018 |
| Markov | 0,0056 | 0,0937 |
| ItemKNN theo phiên | 0,0176 | 0,0923 |
| **Mô hình lai** | **0,0198** | **0,2238** |

**Nói:**
> Ở kịch bản B, mô hình lai đạt NDCG@10 bằng 0,2238, gấp 2,4 lần baseline mạnh nhất, và KTC không giao với KTC của bất kỳ
> baseline nào. Ở kịch bản A, mô hình lai chỉ cao hơn ItemKNN theo phiên 0,0022 và hai KTC giao nhau, nên nhóm **không**
> khẳng định thắng ở A. ALS gốc rất thấp vì nó học sở thích dài hạn, trong khi đáp án là bài chưa nghe trong phiên. Kết
> quả này khớp với Ludewig và Jannach: phương pháp láng giềng theo phiên thường ngang hoặc hơn mô hình phức tạp.

## Slide 9 — So sánh với bài báo (0:45, Thành)

**Trên slide:** hình `results/figures/c_vs_paper.png`.

**Nói:**
> Bài báo dùng LLM đa phương thức fine-tune LLaMA-2-13B. Mô hình lai của nhóm cao hơn bài báo theo NDCG@10 cả trên
> Top-50K lẫn toàn kho; theo Recall@10 thì chỉ cao hơn trên toàn kho. Điểm đáng chú ý nhất là chỉ riêng xích Markov bậc 1
> đã đạt 0,174 trên Top-50K, cao hơn mức 0,158 của bài báo. Như vậy lợi thế chủ yếu đến từ thứ tự nghe theo album, và bài
> báo không so sánh với baseline tuần tự nào.

## Slide 10 — Đóng góp từng thành phần, cập nhật trong phiên (0:45, Thành)

**Trên slide:** hai hình `results/figures/ablation_AB.png` và `results/figures/session_curve.png`.

**Nói:**
> Ở A và B, thành phần ưa thích nghệ sĩ cho mức tăng lớn nhất, tiếp theo là ItemKNN theo phiên; ở C thì xích Markov đóng
> góp chính. Hình bên phải cho thấy chỉ cần một bài đầu phiên, NDCG@10 đã tăng khoảng 8 lần, nên việc cập nhật gợi ý sau
> mỗi bài là cần thiết.

## Slide 11 — Long tail và popularity bias (0:45, Nghĩa)

**Trên slide:** hai hình `results/figures/longtail_AB.png` và `results/figures/l8_ips_bias.png`.

**Nói:**
> ALS gốc chỉ gợi ý đúng bài có từ 10 người nghe trở lên; mô hình lai gợi ý đúng cả bài có 1–9 người nghe. Khi hiệu chỉnh
> độ đo bằng IPS, thứ hạng các mô hình không đổi, nên vị trí dẫn đầu không phải do độ đo thiên về bài phổ biến. Điểm yếu
> là 100% gợi ý thuộc nghệ sĩ người dùng đã nghe, trong khi 25–36% đáp án là nghệ sĩ mới. Chế độ khám phá ở slide 13 được
> thiết kế để bù đắp hạn chế này.

## Slide 12 — Người dùng mới (0:45, Nghĩa)

**Trên slide:** bảng Acold / Bcold và hình `results/figures/session_curve_cold.png`.

| Tình huống | Trước | Sau | Ghi chú |
| --- | --- | --- | --- |
| Acold: người mới, đầu phiên | 0,0035 | 0,0049 | Không có ý nghĩa thống kê; đúng nghệ sĩ mới 8 so với 0 truy vấn (p ≈ 0,008) |
| Bcold: người mới, giữa phiên | 0,2169 | 0,2223 | Tăng nhỏ, có ý nghĩa thống kê |

**Nói:**
> Người dùng mới chọn vài nghệ sĩ và bài ở biểu mẫu, theo góp ý của cô về cold-start. Chỉ sau một bài trong phiên, chất
> lượng gợi ý đã gần bằng người dùng có lịch sử; khó khăn nằm ở thời điểm người dùng chưa nghe bài nào.

## Slide 13 — Hệ thống và ba chế độ (0:45, Kiên)

**Trên slide:** hình `results/figures/flow_architecture.png` và bảng ba chế độ.

| Chế độ | Bố cục | NDCG@10 ở B (validation) |
| --- | --- | --- |
| Mô hình chính | 10 + 0 | 0,2197 |
| Cân bằng (mặc định) | 7 + 3 | 0,2036 |
| Khám phá | 2 + 8 | 0,1254 |

**Nói:**
> Ứng dụng web gồm API gợi ý và giao diện; thời gian trả lời 0,03–0,08 giây. "7 + 3" nghĩa là 7 bài của mô hình chính và
> 3 vị trí dành cho nghệ sĩ người dùng chưa biết. Chế độ cân bằng giảm NDCG một chút nhưng tăng số nghệ sĩ trong top-10
> từ khoảng 2 lên 4,5. Ngoài ra còn khối bài mới phát hành, lấy từ kho 127.694 bài mới trên Deezer.

## Slide 14 — Demo (1:45, Kiên)

**Kịch bản demo:**

1. Tạo người dùng mới: chọn 3 nghệ sĩ và 3 bài (khoảng 20 giây).
2. Xem 10 bài gợi ý, mỗi bài có lý do gợi ý; nghe thử 30 giây một bài (khoảng 30 giây).
3. Bấm + để đưa một bài vào phiên và chỉ ra danh sách thay đổi ngay (khoảng 20 giây).
4. Chuyển chế độ 10 + 0 → 7 + 3 → 2 + 8 và chỉ ra nghệ sĩ mới xuất hiện (khoảng 20 giây).
5. Mở khối bài mới phát hành (khoảng 15 giây).

**Phương án dự phòng:** API và tunnel hiện đang tắt. Trước buổi thuyết trình nhóm cần thống nhất ai bật lại và kiểm tra.
Chuẩn bị sẵn ảnh chụp màn hình trong `md/app_screens/` hoặc một video quay trước, phòng khi mạng hoặc server gặp sự cố.

## Slide 15 — Thử nghiệm với người dùng (1:30, Thành)

**Trên slide:** hình `results/figures/flow_study.png` (nhỏ), hình `results/figures/online_like_by_group.png` và ba ý chính.

- 66 mã được cấp, **53 người thử** được phân tích; 40 người hoàn thành từ 5 vòng, 21 người đủ 10 vòng. Dữ liệu chốt lúc
  02:04 ngày 09/12.
- Mỗi danh sách gồm 5 bài của mô hình chính, 2 bài nghệ sĩ mới ở kho cũ và 3 bài kho mới, được xáo ngẫu nhiên và không
  hiển thị nguồn.
- **H1** (chốt trước khi thu dữ liệu, kiểm định trên 24 người có nghệ sĩ trong kho cũ): nghệ sĩ mới − mô hình chính =
  −8,8 điểm %, KTC 95% −19,2 … 1,1, p = 0,117 → **chưa đủ bằng chứng**.
- Người thử không có nghệ sĩ nào trong kho cũ (26 người): kho mới cao hơn mô hình chính 35,0 điểm (p < 0,001).
- Hài lòng 3,34/5, tìm được bài mới 3,53/5 (38 người); tương quan với tỷ lệ ♥ là ρ = 0,50.

**Nói:**
> Để kiểm tra bias do độ cũ của dữ liệu, nhóm thử nghiệm với 53 sinh viên. Giả thuyết H1 được chốt trước khi thu dữ liệu
> và chưa đủ bằng chứng: chưa thấy nghệ sĩ mới được thích hơn mô hình chính, nhưng cũng chưa khẳng định được mô hình chính
> tốt hơn. Phát hiện rõ nhất là khoảng cách với kho mới: với người không có nghệ sĩ nào trong kho 2005–2009, bài kho mới
> được thích hơn 35 điểm. Như vậy hạn chế chính nằm ở độ cũ của dữ liệu, không phải ở mô hình. Ngoài ra, trong kho mới,
> bài của nghệ sĩ đã biết được thích hơn 16,8 điểm, nên lượt ♥ phản ánh việc nhận ra bài quen nhiều hơn là khám phá.

## Slide 16 — Kết luận, giới hạn, hướng phát triển (0:30, Thành)

**Kết luận:**

- Mô hình lai vượt mọi baseline ở B (×2,4) và vượt bài báo theo NDCG@10 ở C; ở A chưa khẳng định được.
- Tín hiệu phiên và nghệ sĩ là chìa khóa; một bài đầu phiên đã tăng NDCG@10 khoảng 8 lần.

**Giới hạn:** dữ liệu cũ (2005–2009) và chỉ có 814 người dùng; khám phá nghệ sĩ mới khó đo bằng đánh giá offline; mẫu thử
nghiệm người dùng còn nhỏ.

**Hướng phát triển:** huấn luyện lại trên dữ liệu nghe gần đây; thử mô hình tuần tự học sâu (L6, L9–L10) khi có đủ dữ
liệu; mở rộng thử nghiệm người dùng.

**Nói:**
> Nhóm xin cảm ơn cô và các bạn đã lắng nghe, và mong nhận được câu hỏi.

---

## Chuẩn bị hỏi đáp

| Câu hỏi có thể gặp | Hướng trả lời | Mục |
| --- | --- | --- |
| Vì sao không dùng mô hình học sâu (GRU4Rec, SASRec)? | Phiên cố định 10 lượt, 814 người dùng; phương pháp láng giềng theo phiên thường ngang hoặc hơn mô hình phức tạp [4]. Nhóm ưu tiên khai thác tín hiệu của dữ liệu trước, và đã đưa học sâu vào hướng phát triển. | 4.2, 8.3 |
| Ở A có thắng không? | Không khẳng định được: KTC giao với ItemKNN. Nhóm báo cáo trung thực, chỉ khẳng định thắng ở B và thắng ALS gốc ở cả A và B. | 4.2 |
| Tập kiểm tra có bị dùng nhiều lần không? | Mỗi mô hình chỉ được chấm một lần. Nghệ sĩ tương tự và thể loại được thêm sau khi bộ trọng số trước đó đã được chấm, nên báo cáo ghi rõ cả hai bộ và hiệu số kèm KTC; trọng số luôn được chọn trên validation. | 4.3 |
| Vì sao H1 chỉ dùng 24 trên 53 người? | Quy tắc đã chốt trước: bài nghệ sĩ mới chỉ có nghĩa khi người thử có sở thích được kho cũ bao phủ. 29 người không có nghệ sĩ nào trong kho cũ được phân tích riêng. | 4.7 |
| p = 0,117 thì có nghĩa là hai bên như nhau? | Không. Đó là "chưa đủ bằng chứng"; KTC cho biết nếu nghệ sĩ mới tốt hơn thì không quá khoảng 1,1 điểm. | 4.7 |
| So với bài báo có công bằng không? | Bài báo không mô tả rõ vị trí cần dự đoán và tập ứng viên, nên nhóm báo cáo 4 phương án. Số người dùng và cách chọn Top-50K chưa trùng khớp hoàn toàn. Nhóm đã sửa hai lỗi cài đặt trước khi chấm trên tập kiểm tra. | 4.2, 7, 8.2 |
| Dữ liệu 2005–2009 thì có còn ý nghĩa? | Đây là hạn chế lớn nhất; thử nghiệm người dùng định lượng được ảnh hưởng (35 điểm). Ứng dụng bổ sung kho mới từ Deezer để bù. | 2.4, 4.7 |
| Popularity bias xử lý thế nào? | Hiệu chỉnh độ đo bằng IPS (thứ hạng không đổi); về gợi ý thì có chế độ 7 + 3 và 2 + 8 dành vị trí cho nghệ sĩ chưa biết. | 4.5, 5.4 |
| IPS lấy xác suất hiển thị từ đâu? | Dữ liệu không có nhật ký hiển thị, nên xấp xỉ $p_i \propto (n_i+1)^{\gamma}$ theo số người nghe; đây là giới hạn đã ghi trong báo cáo. | 4.5, 8.2 |
| Kho mới có được đánh giá offline không? | Không, vì chưa có lượt nghe; chỉ được đánh giá qua thử nghiệm người dùng. Kho này lệch về nhạc Pháp và có ít V-pop. | 5.5 |
| Lượt ♥ có đáng tin không? | Trung vị thời lượng mỗi lượt nghe thử là 3,4 giây và bài quen được ♥ nhiều hơn 16,8 điểm, nên ♥ đo mức nhận ra bài quen nhiều hơn mức khám phá; báo cáo đã nêu điều này. | 4.7 |
| Bám nội dung bài giảng ở đâu? | L3 lọc cộng tác phản hồi ngầm (ALS, BPR), L6 gợi ý theo phiên (ItemKNN, Markov), L7 lai ghép, L8 đánh giá (NDCG, IPS, thử nghiệm online). | 3, 4 |

## Việc cần làm trước buổi thuyết trình

- [ ] Cả nhóm duyệt draft này, chốt phân công và thời lượng.
- [ ] Sửa slide trong `md/Music_Recsys.pptx` theo draft đã duyệt.
- [ ] Chạy thử toàn bộ, bấm giờ ít nhất một lần.
- [ ] Thống nhất việc bật API và tunnel cho demo; chuẩn bị ảnh chụp hoặc video dự phòng.
- [ ] Kiểm tra lại mã lớp 172917 trên bìa báo cáo và slide.
