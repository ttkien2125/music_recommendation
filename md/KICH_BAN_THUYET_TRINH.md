# Kịch bản thuyết trình — Phê duyệt đề xuất BTL (nhóm 3)

Đi kèm slide `md/Music_Recsys.pptx` (22 slide). Thời lượng dự kiến **13–15 phút** cộng hỏi đáp.
Mọi con số được tính lại từ file gốc bằng `scripts/cf_statistics.py` (`md/statistics/cf/summary.json`).

Mỗi slide gồm:
- **Trên slide:** slide đang hiện gì, đọc biểu đồ / bảng thế nào.
- **Nói:** lời thoại gợi ý, nói tự nhiên, không cần đọc nguyên văn.
- **Giải thích từng con số:** con số nghĩa là gì bằng lời thường, ví dụ cụ thể, tính thế nào, và vì
  vậy nhóm quyết định gì.
- **Nếu bị hỏi:** câu hỏi dễ gặp và cách trả lời.

### Năm thuật ngữ cần nắm trước khi nói

| Thuật ngữ | Nói đơn giản | Ví dụ |
| --- | --- | --- |
| **Lượt nghe** | Một lần một người nghe một bài (một dòng trong log) | user_000001 nghe Idioteque lúc 14:59 ngày 13/8/2006 = 1 lượt |
| **Cặp user–bài** | Một người và một bài người đó *từng* nghe, bất kể nghe mấy lần | Nghe Idioteque 5 lần = 5 lượt nhưng chỉ 1 cặp |
| **Phản hồi ẩn** | Người dùng không chấm điểm; mình chỉ *suy ra* sở thích từ việc họ nghe | Không có "5 sao", chỉ biết "đã nghe 5 lần" |
| **Bài mới (với user)** | Bài user **chưa từng nghe trước đó** | Lần đầu nghe Idioteque vào 1/2009 → là bài mới lúc đó |
| **Trung vị** | Giá trị của người / bài **đứng giữa** khi xếp từ thấp đến cao | Xếp 814 user theo số bài đã nghe, người đứng giữa nghe 1.571 bài |

---

## Slide 1 — Bìa (5 giây)

Chuyển sang slide 2 ngay.

## Slide 2 — Tiêu đề (≈ 30 giây)

**Nói:**
> Em chào cô, nhóm 3 xin trình bày đề xuất bài tập lớn: *Gợi ý bài hát mới bằng lọc cộng tác trên
> phản hồi ẩn*. Nói ngắn gọn: hệ thống nhìn vào lịch sử nghe nhạc của mọi người để gợi ý cho mỗi
> người những bài họ **chưa từng nghe** nhưng nhiều khả năng sẽ thích. Mô hình chính là Implicit
> ALS, mô hình đối chứng là BPR — cả hai đều thuộc phần lọc cộng tác nâng cao (bài L3).

## Slide 3 — Thành viên (≈ 10 giây)

**Nói:**
> Nhóm gồm ba thành viên: Đỗ Đức Thành, Lưu Trọng Nghĩa và Trần Trung Kiên.

---

## Slide 4 — Bài toán và Input / Output (≈ 1 phút)

**Trên slide:** bên trái là mô tả bài toán; bên phải là sơ đồ 3 ô: Input → Mô hình → Output.

**Nói:**
> Một ứng dụng nghe nhạc có hàng trăm nghìn bài, nhưng mỗi người chỉ biết một phần rất nhỏ.
> Kịch bản cụ thể: khi một người mở ứng dụng để bắt đầu nghe, hệ thống đưa ra 10 bài người đó
> **chưa từng nghe**.
> Đầu vào: mã người dùng và toàn bộ lịch sử nghe của họ *trước thời điểm đó* — nghe bài gì, của ai,
> lúc nào. Đầu ra: danh sách 10 bài mới, xếp từ phù hợp nhất xuống.
> Theo góp ý của cô ở buổi trước, nhóm **chỉ gợi ý bài mới**: mọi bài người đó đã nghe đều bị loại
> khỏi danh sách.

**Ví dụ cụ thể:** user_000001 mở ứng dụng ngày 1/12/2008. Hệ thống xem toàn bộ lịch sử của người
này trước ngày đó (ví dụ đã nghe nhiều Radiohead, Muse), rồi đưa ra 10 bài người này chưa nghe bao
giờ. Sau đó nhóm kiểm tra: trong phiên nghe đó, người này *thật sự* đã nghe những bài mới nào, và
10 bài gợi ý trúng được mấy bài.

**Nếu bị hỏi:**
- *Vì sao không gợi ý lại bài cũ?* — Theo góp ý của cô: giúp người dùng khám phá có giá trị hơn.
  Gợi ý lại bài cũ thì chỉ cần đếm xem họ nghe bài nào nhiều nhất, không cần mô hình.
- *Không có điểm đánh giá thì học kiểu gì?* — Dùng phản hồi ẩn: nghe một bài nhiều lần cho thấy
  họ thích bài đó (bài L3, phần implicit feedback).
- *Tại sao Input cần nghệ sĩ, tên bài, thời điểm? Liên quan gì tới CF?* — CF chỉ học từ một bảng
  người × bài; ba trường đó là nguyên liệu để dựng bảng cho đúng:
  - **user_id → hàng** của bảng.
  - **Nghệ sĩ + tên bài → cột** (mã bài). CF không hiểu nghĩa của tên, chỉ dùng làm mã nhận diện. Cần
    cả hai vì tên bài trùng nhiều (*Hallelujah* của Leonard Cohen ≠ của Jeff Buckley); mã có sẵn thì
    thiếu (`track_index` trống 25%) hoặc không nhất quán (`track_id`). Nghệ sĩ **không** là đặc trưng
    của mô hình — dùng nghệ sĩ làm đặc trưng là gợi ý theo nội dung (L4).
  - **Đếm số dòng → giá trị ô** (số lần nghe).
  - **Thời điểm → dòng nào được đếm và bài nào là mới**: chỉ đếm lượt nghe *trước* thời điểm gợi ý
    (không nhìn trộm tương lai); bài "mới" = bài chưa nghe *trước thời điểm đó*; chia train /
    validation / test theo mốc 8/6/2008 và 30/11/2008.

**Ví dụ dòng thời gian để giải thích vai trò của thời điểm:**

```
3/2006        5/2007        │ 1/12/2008 (An mở app)       │   2/2009
nghe          nghe          │ phiên này An thực tế nghe:  │   nghe
Idioteque     Hysteria      │  • Karma Police (lần đầu)   │   Paranoid Android
                            │  • Idioteque (nghe lại)     │
───── QUÁ KHỨ (được học) ───┼──── TƯƠNG LAI (đáp án) ─────┼────────────
```

- **Học từ gì?** Chỉ Idioteque, Hysteria (trước 1/12/2008). Nếu cho học cả Karma Police thì mô hình
  đã biết trước đáp án — như học sinh xem đề thi trước → điểm ảo. Khi chạy thật hệ thống không biết
  tương lai, nên lúc kiểm tra cũng phải che tương lai.
- **Bài nào là mới?** Phụ thuộc thời điểm: Idioteque là bài *cũ* (nghe từ 2006) → không gợi ý;
  Karma Police là bài *mới* → là đáp án; Paranoid Android lúc này vẫn "chưa nghe" → được phép gợi ý
  nhưng không phải đáp án của phiên này.
- **Áp cho 814 người:** dùng hai mốc chung — trước 8/6/2008 để học, đến 30/11/2008 để chọn tham số,
  sau đó để chấm điểm.
- **Liên quan CF thế nào:** ALS không nhìn thấy ngày tháng, chỉ thấy bảng người × bài. Thời điểm là
  **cái kéo cắt log**: phần trước mốc thành bảng để học, phần sau mốc giữ làm đáp án. Mô hình đoán
  Karma Police vì những người có gu giống An đã nghe bài đó *trước mốc* → trúng thật, không nhờ nhìn
  trộm.

---

## Slide 5 — Nguồn dữ liệu và kiểm tra chất lượng (≈ 1 phút)

**Trên slide:** bên trái là nguồn dữ liệu; bên phải là bảng 4 dòng kiểm tra chất lượng; ô dưới
cùng giải thích cách nhóm định danh một bài hát.

**Nói:**
> Dữ liệu là MMMR-Data-LLM, công bố trên Zenodo, xây dựng từ tập LastFM-1K — lịch sử nghe nhạc thật
> của người dùng Last.fm từ 2005 đến 2009. Nhóm tải về và đối chiếu mã kiểm tra MD5 với bản gốc:
> khớp, tức file không bị lỗi khi tải.
> Trước khi thống kê, nhóm kiểm tra chất lượng: không dòng nào thiếu tên người dùng, nghệ sĩ hay tên
> bài; không có lượt nghe nào bị ghi hai lần. Vì vậy nhóm **giữ toàn bộ** 4,2 triệu lượt nghe.
> Một bài hát được nhận diện bằng **tên nghệ sĩ + tên bài**, đã đổi về chữ thường và bỏ khoảng trắng
> thừa — ví dụ "Radiohead" và "radiohead " được coi là cùng một nghệ sĩ.

**Giải thích từng con số:**

| Con số | Nghĩa là gì | Vì vậy nhóm… |
| --- | --- | --- |
| 0 dòng thiếu user / nghệ sĩ / tên bài | Dòng nào cũng biết *ai* nghe *bài gì* | Không phải bỏ dòng nào |
| 0 dòng trùng (user, thời điểm, bài) | Không có chuyện cùng một người, cùng một giây, cùng một bài bị ghi hai lần | Không phải lọc trùng |
| `track_index` trống 24,97% | Cột "số thứ tự bài" bị trống ở 1/4 số dòng (1.052.019 / 4.213.960) | Không dùng cột này để nhận diện bài |
| `completion_ratio` trống 32,36% | Cột "tỷ lệ nghe hết bài" trống ở 1/3 số dòng | Không dùng (giải thích ở slide 7) |
| 382.727 bài | Số bài khác nhau khi nhận diện bằng nghệ sĩ + tên bài | Đây là số cột của ma trận |

**Nếu bị hỏi:**
- *Hai cột thiếu nhiều như vậy thì dùng thế nào?* — Nhóm **không dùng** hai cột đó và cũng không
  cần: năm cột lọc cộng tác cần (user_id, timestamp, session_id, nghệ sĩ, tên bài) **không thiếu dòng
  nào**. Mỗi cột thiếu đã có cách thay bằng dữ liệu đầy đủ:
  - `track_index` (nhận diện bài) → thay bằng khóa **nghệ sĩ ‖ tên bài**, không thiếu dòng nào.
  - `completion_ratio` (mức độ thích) → thay bằng **số lần nghe lại**: đếm số dòng cùng người, cùng
    bài (ví dụ user_000001 có 5 dòng *Idioteque* → nghe 5 lần). Last.fm chỉ ghi một lượt khi đã nghe
    ít nhất nửa bài hoặc 4 phút, nên mỗi dòng vốn đã là một lần nghe tương đối trọn.
  - Nhóm **giữ nguyên dòng, chỉ bỏ cột** — không xóa dòng nào. Nếu xóa dòng thiếu completion_ratio sẽ
    mất 32% lượt nghe, phần lớn là bài ít phổ biến — đúng phần long tail cần gợi ý.
  - Giai đoạn 2: ghép metadata / embedding bằng khóa nghệ sĩ ‖ tên bài (ghép được 58,97% lượt); thời
    lượng bài đã có sẵn trong metadata (`duration_ms`).
- *Sao không dùng mã bài `track_id` có sẵn?* — Mã này không nhất quán: 1.014 bài (cùng nghệ sĩ +
  tên) mang nhiều mã khác nhau, và 96 mã lại trỏ tới nhiều tên khác nhau. Tên nghệ sĩ + tên bài
  nhất quán hơn và cũng là khóa dùng để ghép với file metadata.
- *Index 0 có phải là "không có bài" không?* — Không: index 0 là bài thật *Such Great Heights* của
  The Postal Service, nên không thể coi là giá trị rỗng.

---

## Slide 6 — Tập dữ liệu: thành phần và thống kê cơ bản (≈ 1 phút)

**Trên slide:** bảng trái là thống kê cơ bản; bảng phải là các thư mục / file trong bộ dữ liệu và
giai đoạn nào dùng đến.

**Nói:**
> Bộ dữ liệu có ba phần. Phần thứ nhất là **log nghe** — mỗi dòng là một lượt nghe — đây là phần
> nhóm dùng ở giai đoạn 1. Phần thứ hai là **metadata**: thông tin về bài hát như thể loại, năm,
> đặc trưng âm thanh, và 58 thuộc tính nhạc lý do mô hình ngôn ngữ lớn chấm điểm. Phần thứ ba là
> **embedding**: các vector biểu diễn âm thanh và lời bài hát, do 10 mô hình khác nhau tạo ra.
> Lưu ý: metadata và embedding chỉ có cho **50 nghìn bài phổ biến nhất**, chiếm khoảng 59% lượt
> nghe, nên nhóm để dành cho giai đoạn 2.
> Về quy mô: 814 người dùng, gần 383 nghìn bài của hơn 43 nghìn nghệ sĩ, 4,2 triệu lượt nghe, chia
> thành 421 nghìn phiên, trải dài hơn 4 năm.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (lời thường) | Vì vậy nhóm… |
| --- | --- | --- |
| 814 người dùng | Chỉ có 814 người, nhưng mỗi người nghe rất nhiều | Đủ để học sở thích từng người |
| 382.727 bài · 43.405 nghệ sĩ | Kho nhạc rất lớn so với số người | Bảng người × bài sẽ rất "dẹt" và gần như trống (slide 8) |
| 4.213.960 lượt nghe | Tổng số lần nghe của cả 814 người | Đủ lớn để huấn luyện mô hình |
| 421.396 phiên, 10 lượt / phiên | Mỗi "buổi nghe nhạc" được tác giả cắt đúng 10 bài | Không dùng để suy ra người ta thường nghe bao nhiêu bài một lần |
| 14/02/2005 – 19/06/2009 | Hơn 4 năm dữ liệu | Đủ dài để lấy quá khứ dạy mô hình, tương lai để kiểm tra (slide 12) |
| TB 5.177, trung vị 3.505 lượt / người | Một người "điển hình" nghe khoảng 3.500 lượt; vài người nghe cực nhiều nên trung bình cao hơn | Dùng trung vị khi mô tả "người điển hình" |
| Top-50K phủ 58,97% lượt | Chỉ khoảng 6/10 lượt nghe là bài có thông tin nội dung | Nội dung chưa đủ để làm hướng chính → dùng log nghe làm chính |

**Nếu bị hỏi:**
- *Metadata cụ thể có những gì?* — File top-50K có 24 cột: tag, năm, ngôn ngữ, đặc trưng âm thanh
  của Spotify như độ "nhảy được" (danceability), năng lượng (energy), độ vui (valence), nhịp độ
  (tempo). File annotations có 58 thuộc tính nhạc lý như âm vực giọng, có guitar điện không, lời
  buồn hay vui — mỗi thuộc tính chấm từ 0 đến 1.
- *Embedding là gì?* — Là một dãy số đại diện cho bài hát (ví dụ 768 số), sinh ra bởi mô hình học
  sâu từ file âm thanh hoặc lời bài hát; hai bài giống nhau thì hai dãy số gần nhau.

---

## Slide 7 — Một bản ghi lượt nghe gồm những gì? (≈ 1 phút)

**Trên slide:** bảng 10 cột của một dòng log, lấy ví dụ thật; các dòng nền hồng là cột nhóm không
dùng; dải đỏ dưới cùng chỉ ra điểm bất thường của dòng ví dụ.

**Nói:**
> Đây là một dòng thật trong log: người dùng user_000001 nghe bài *Idioteque* của Radiohead lúc 14
> giờ 59 phút 59 giây ngày 13/8/2006, trong phiên nghe số 2.
> Lọc cộng tác chỉ cần **năm cột đầu**: ai nghe, nghe lúc nào, trong phiên nào, và bài gì (nghệ sĩ
> + tên bài).
> Năm cột còn lại nhóm không dùng. Cô chú ý dòng ví dụ: bài dài 309 giây, nhưng "thời gian nghe" lại
> là 321 giây — dài hơn cả bài. Lý do là cột này **không đo thời gian nghe thật**, mà chỉ là khoảng
> cách từ lúc bắt đầu bài này đến lúc bắt đầu bài kế tiếp — nếu người dùng tạm dừng 12 giây thì cũng
> bị tính vào. Vì vậy tỷ lệ nghe hết bài bị chặn ở 1,0 và không cho biết người dùng có thật sự nghe
> hết hay không.

**Giải thích từng cột:**

| Cột | Giá trị ví dụ | Nghĩa là gì | Dùng? | Vì sao |
| --- | --- | --- | --- | --- |
| user_id | user_000001 | Mã người dùng, đã ẩn danh | Có | Mỗi người là một hàng của ma trận |
| timestamp | 2006-08-13T14:59:59 | Lúc bắt đầu nghe | Có | Để chia quá khứ / tương lai và biết bài nào là "nghe lần đầu" |
| session_id | 2 | Số thứ tự buổi nghe; nghỉ quá 20 phút thì tính là buổi mới | Có | Đơn vị dự đoán là "buổi nghe tiếp theo" |
| artist_name | Radiohead | Tên nghệ sĩ | Có | Cùng tên bài tạo thành mã bài |
| track_name | Idioteque | Tên bài | Có | Như trên |
| track_id | 1c0377bb-… | Mã bài trên MusicBrainz | Không | Không nhất quán (1.014 bài có nhiều mã) |
| track_index | 219 | Số thứ tự trong danh sách 50 nghìn bài | Không | Trống ở 1/4 số dòng |
| song_duration_seconds | 309,08 | Độ dài bài (giây) | Không | Trống ở 1/4 số dòng (bài ngoài 50 nghìn bài) |
| user_listening_duration_seconds | 321,0 | Khoảng cách tới lượt nghe kế tiếp | Không | Không phải thời gian nghe thật; trống ở bài cuối mỗi phiên |
| completion_ratio | 1,0 | min(1, thời gian nghe ÷ độ dài bài) | Không | Trống 32,36%; suy ra từ cột trên nên cũng sai |

**Nếu bị hỏi:**
- *Sao chắc cột thời gian nghe là khoảng cách giữa hai lượt?* — Nhóm đã kiểm tra trên toàn bộ log:
  với mọi dòng có giá trị, nó bằng đúng khoảng cách tới lượt kế tiếp trong cùng phiên (khớp 100%),
  và nó trống ở đúng 421.396 dòng — bằng đúng số phiên, tức bài cuối của mỗi phiên.
- *Crawl bù độ dài bài có cứu được completion ratio không?* — Không. Thiếu độ dài chỉ là một phần;
  vấn đề gốc là "thời gian nghe" không phải thời gian nghe thật (14% lượt có khoảng cách dài hơn 1,5
  lần độ dài bài). Ngoài ra Last.fm chỉ ghi một lượt nghe khi người dùng đã nghe ít nhất nửa bài hoặc
  4 phút, nên bài bị bỏ qua sớm vốn không có trong log. Thay vào đó nhóm dùng **số lần nghe lại**
  làm thước đo mức độ thích.

---

## Slide 8 — Tổng quan ma trận user × bài (≈ 1 phút)

**Trên slide:** hàng trên là 4 con số quy mô; ô đỏ là độ thưa 99,45%; ô xanh là tỷ lệ nghe lại
59,56%; dưới cùng là 3 ý nghĩa.

**Cách hình dung "ma trận user × bài":** một bảng khổng lồ, mỗi hàng là một người (814 hàng), mỗi
cột là một bài (382.727 cột). Ô nào người đó từng nghe bài đó thì đánh dấu.

**Nói:**
> Nếu xếp dữ liệu thành một bảng — mỗi hàng là một người, mỗi cột là một bài — thì bảng có hơn
> **311 triệu ô**. Nhưng chỉ có **1,7 triệu ô** được đánh dấu "đã nghe". Tức là **99,45% bảng là ô
> trống** — đây là độ thưa, hay Complement Ratio.
> Dễ hình dung hơn: mỗi người trung bình chỉ biết khoảng 2.100 bài trong số 383 nghìn bài, tức
> khoảng **0,5% kho nhạc** — giống như chỉ đọc 5 trang trong một cuốn sách 1.000 trang.
> Quan trọng: ô trống **không có nghĩa là không thích**, chỉ là *chưa nghe*. Nên nhóm cần loại mô
> hình dành cho phản hồi ẩn.
> Con số thứ hai: **59,56%** lượt nghe là nghe lại bài đã nghe — cứ 10 lần bấm nghe thì 6 lần là bài
> quen. Nghe lại nhiều chứng tỏ thích nhiều, nên nhóm giữ **số lần nghe** làm thông tin quan trọng.

**Giải thích từng con số:**

| Con số | Nghĩa là gì | Tính thế nào | Vì vậy nhóm… |
| --- | --- | --- | --- |
| 311.539.778 ô | Kích thước bảng người × bài | 814 × 382.727 | — |
| 1.704.234 cặp user–bài | Số ô được đánh dấu "đã nghe" | Đếm các cặp (người, bài) khác nhau | — |
| **99,45% độ thưa** | 99,45% ô trống; chỉ 0,55% có dữ liệu | 1 − 1.704.234 ÷ 311.539.778 | Chọn mô hình làm việc tốt với bảng gần như trống |
| **59,56% nghe lại** | 6/10 lượt là bài đã nghe trước đó | 4.213.960 lượt nhưng chỉ 1.704.234 cặp → 2.509.726 lượt là nghe lại → 2.509.726 ÷ 4.213.960 | Giữ số lần nghe để biết người dùng thích bài đến mức nào |

**Ví dụ nhỏ để giải thích độ thưa (nếu cô hỏi):** 3 người × 5 bài = 15 ô. Người A nghe bài 1 và 2;
người B nghe bài 2; người C nghe bài 5 → 4 ô có dấu, 11 ô trống → độ thưa = 11/15 = 73%. Dữ liệu
thật thưa hơn nhiều: 99,45%.

**Độ thưa 99,45% phản ánh điều gì (con số chính xác 99,453%):**
1. **Mỗi người chỉ biết ~0,55% kho nhạc** (TB ~2.094 / 382.727 bài) — với 99,45% bài còn lại mình
   không biết họ thích hay không.
2. **Ô trống = "chưa biết", không phải "không thích"** (có thể chỉ là chưa gặp) → cần mô hình phản
   hồi ẩn: ALS coi ô trống là "có lẽ không thích" với độ tin rất thấp (c = 1).
3. **Ô trống cũng là chỗ để gợi ý**: với mỗi người phải chọn 10 trong ~330 nghìn ô trống → bài toán
   khó, Recall@10 tuyệt đối sẽ thấp — bình thường với kho lớn.
4. **Thưa như vậy là bình thường**: các bộ dữ liệu trong bài giảng L3 (slide 38) còn thưa hơn —
   Amazon-Book 99,94%, Gowalla 99,92%, Yelp2018 99,87% — mà CF vẫn chạy tốt; dữ liệu nhóm (99,45%)
   còn dày hơn.
5. **Một con số che mất sự lệch hai phía**: phía người dùng dày (ai cũng ≥ 157 bài), phía bài rất
   thưa (một nửa số bài chỉ 1–2 người nghe) → xem slide 9, 10.

Không có nghĩa là "dữ liệu ít" (vẫn 4,2 triệu lượt, 1,7 triệu cặp) hay "người dùng không thích 99%
số bài". Dẫn tới: dùng mô hình phản hồi ẩn (ALS); dùng vector ẩn nối người–bài qua quan hệ bắc cầu
thay vì so láng giềng trực tiếp; đánh giá bằng Recall/NDCG@10.

**Nếu bị hỏi:**
- *Sao tính độ thưa bằng số cặp chứ không bằng số lượt?* — Một người nghe một bài 100 lần thì vẫn
  chỉ đánh dấu một ô. Dùng số lượt sẽ đếm một ô 100 lần và cho ra độ thưa sai.

---

## Slide 9 — Phân bố theo user, bài và cặp user–bài (≈ 1 phút)

**Trên slide:** bảng Min / Trung vị / TB / Max cho 4 đại lượng; bên phải là 3 thẻ ý nghĩa.

**Cách đọc bảng:** "Min" = người / bài thấp nhất; "Max" = cao nhất; "Trung vị" = người / bài đứng
giữa khi xếp hàng; "TB" = trung bình cộng.

**Nói:**
> Bảng này cho thấy hai phía của dữ liệu rất khác nhau.
> **Phía người dùng thì giàu dữ liệu**: người nghe ít nhất cũng đã nghe 157 bài khác nhau, người ở
> giữa nghe khoảng 1.570 bài. Nên không có người nào "quá ít dữ liệu" phải bỏ đi, và mỗi người đều
> có đủ lịch sử để học sở thích.
> **Phía bài hát thì nghèo dữ liệu**: bài ở giữa chỉ có **2 người** nghe. Muốn biết hai bài có giống
> nhau không bằng cách xem "những ai cùng nghe cả hai" thì gần như không có ai để so.
> Còn số lần nghe một bài của một người thì rất lệch: phần lớn chỉ nghe 1 lần, nhưng có người nghe
> một bài tới 172 lần.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (ví dụ) | Vì vậy nhóm… |
| --- | --- | --- |
| User: ít nhất **157** bài, trung vị 1.571,5 | Xếp 814 người theo số bài đã nghe: người cuối hàng nghe 157 bài, người đứng giữa nghe ~1.571 bài (",5" vì lấy trung bình của 2 người đứng giữa) | **Không lọc người dùng** nào |
| User: ít nhất 500 lượt, trung vị 3.505 | Ai cũng là người nghe nhạc thường xuyên | Như trên |
| Bài: trung vị **2** người, max 235 | Một nửa số bài chỉ có 1–2 người nghe; bài nhiều người nghe nhất (*Such Great Heights*) có 235 người | Không dựa vào việc "so bài qua người nghe chung" (phương pháp láng giềng) |
| Cặp: trung vị 1 lần, max 172 | 54,6% cặp chỉ nghe 1 lần; 33,1% nghe 2–4 lần; 12,3% nghe từ 5 lần | Khi dùng số lần nghe làm trọng số, **nén bằng log** để 172 lần không lấn át (slide 13) |
| Trung bình lớn hơn trung vị | Vài người / bài cực kỳ hoạt động kéo trung bình lên | Mô tả "người điển hình" bằng trung vị |

---

## Slide 10 — Long tail: số ít bài chiếm phần lớn lượt nghe (≈ 1,5 phút)

**Trên slide:** biểu đồ cột chia bài hát thành 5 nhóm theo số người nghe (trục ngang: 1 người,
2–4, 5–9, 10–49, từ 50 người trở lên). **Cột xanh** = nhóm đó chiếm bao nhiêu % *số bài*. **Cột đỏ**
= nhóm đó chiếm bao nhiêu % *lượt nghe*. Bên phải là 3 con số và ý nghĩa.

**Long tail là gì:** một số ít bài rất nổi tiếng chiếm phần lớn lượt nghe (gọi là "đầu"), còn rất
nhiều bài chỉ vài người biết (gọi là "đuôi dài").

**Nói:**
> Đây là hiện tượng long tail cô đã nhận xét. Cô nhìn nhóm đầu tiên, "1 người": cột xanh cao 39,7% —
> tức gần **40% số bài chỉ có đúng một người nghe** — nhưng cột đỏ chỉ 12,6% lượt nghe. Ngược lại,
> hai nhóm cuối — bài có từ 10 người nghe trở lên — chỉ chiếm chưa đến 10% số bài nhưng chiếm
> **hơn một nửa lượt nghe**.
> Nói cách khác: vài bài hit được nghe rất nhiều, còn phần lớn kho nhạc là bài ít người biết.
> Nhóm **không coi bài ít người nghe là nhiễu**, vì đó là phần lớn kho nhạc, và chính là những bài
> mới mà người dùng cần được giới thiệu. Nên nhóm **không lọc bỏ** chúng.
> Vấn đề là mô hình lọc cộng tác hay ưu tiên bài hit. Nhóm xử lý đơn giản: sau khi mô hình chấm
> điểm, **trừ bớt điểm theo độ phổ biến** của bài, rồi đo riêng xem mô hình gợi ý trúng bài ít phổ
> biến được bao nhiêu.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (ví dụ) | Tính thế nào | Vì vậy nhóm… |
| --- | --- | --- | --- |
| 39,7% bài / 12,6% lượt (nhóm "1 người") | 151.875 bài chỉ có đúng 1 người nghe; cộng lại chúng chỉ có 530.164 lượt | Đếm số người nghe mỗi bài rồi chia nhóm | — |
| **77,5% bài có 1–4 người nghe** | Cứ 4 bài thì 3 bài gần như "vô danh" | 39,68% + 37,82% | **Không lọc**; đo riêng kết quả cho nhóm này |
| **54,4% lượt từ top 10% bài** | Xếp bài theo lượt nghe, 38 nghìn bài đầu (10%) chiếm hơn nửa lượt nghe | Cộng dồn lượt nghe từ bài nhiều nhất xuống | Biết mô hình sẽ dễ bị kéo về bài hit |
| **Gini 0,64** | Thang đo "lượt nghe dồn vào ít bài" từ 0 đến 1: 0 = mọi bài được nghe đều nhau; 1 = mọi lượt nghe dồn vào đúng một bài. 0,64 là tập trung khá mạnh | Hệ số Gini trên số lượt nghe từng bài | Như trên |

**Gini 0,64 (lượt / bài) giải thích kỹ (nếu cô hỏi):**
- Gini đo mức "chia không đều" của **lượt nghe giữa các bài**: 0 = mọi bài được nghe đều nhau; 1 =
  mọi lượt dồn vào một bài (giống Gini đo bất bình đẳng thu nhập: bài hit là "người giàu").
- Ví dụ 4 bài, 100 lượt: 25–25–25–25 → 0; 10–20–30–40 → 0,25; 1–1–1–97 → 0,72; 0–0–0–100 → 0,75
  (mức tối đa với 4 bài; kho càng lớn tối đa càng gần 1). Kho của nhóm 0,64 → lệch mạnh.
- Trên dữ liệu thật: **50% số bài ít được nghe nhất chỉ chiếm 11,3% lượt nghe**; 80% số bài ít nhất
  chiếm 31,1%; **10% bài nhiều nhất chiếm 54,4%**.
- "Lượt / bài" = tính trên số lượt nghe của từng bài (Gini theo số người nghe mỗi bài là 0,60).
- Ý nghĩa: mô hình dễ đẩy bài hit lên đầu, trong khi chỉ 0,67% bài mới cần gợi ý là bài hit → trừ
  điểm theo độ phổ biến và đo riêng bài ít phổ biến; không lọc bỏ nửa kho nhạc ít được nghe.

**Cách xử lý long tail (đơn giản, giai đoạn 1) — ví dụ có số:**
- Công thức: `điểm mới = điểm mô hình − β × log(1 + số lượt nghe của bài trong train)`; β chọn trên
  tập validation; β = 0 nghĩa là giữ nguyên mô hình gốc.
- Ví dụ minh họa với β = 0,1: bài hit 1.000 lượt bị trừ 0,1 × log(1.001) ≈ 0,69; bài ít người nghe 5
  lượt chỉ bị trừ 0,1 × log(6) ≈ 0,18. Nếu mô hình chấm bài hit 0,80 và bài ít người nghe 0,60, sau
  khi trừ thành 0,11 và 0,42 → bài ít người nghe được đẩy lên trên.
- Nhóm sẽ báo cáo đánh đổi: tăng β thì độ chính xác giảm bao nhiêu, còn số bài ít phổ biến được gợi
  ý trúng tăng bao nhiêu.

**Nếu bị hỏi:**
- *Sao không lọc bài ít người nghe cho bảng bớt thưa?* — Lọc làm mất đúng những bài mới cần gợi ý:
  bỏ bài có dưới 5 người nghe thì chỉ còn 48,3% số bài mới trong test là gợi ý được (slide 13).
- *Xử lý long tail triệt để thì sao?* — Long tail có hai phần: bài *ít dữ liệu* và bài *chưa có dữ
  liệu*. Giai đoạn 1 xử lý phần thứ nhất bằng trừ điểm theo độ phổ biến — giống cách làm trong gợi ý
  tin tức, nơi tin mới luôn nằm ở đuôi. Phần thứ hai (22,24% bài mới trong test chưa từng có ai nghe
  trước đó) thì lọc cộng tác không thể xử lý, nên giai đoạn 2 dùng nội dung bài hát.

---

## Slide 11 — Thời gian, phiên nghe và xu hướng khám phá (≈ 1 phút)

**Trên slide:** đường đỏ theo từng tháng: **trong tháng đó, bao nhiêu % lượt nghe là bài người
nghe nghe lần đầu tiên**. Bên phải là 2 con số và 4 ý.

**Nói:**
> Đường đỏ trả lời câu hỏi: mỗi tháng, trong các lượt nghe, có bao nhiêu phần trăm là bài người đó
> **nghe lần đầu**? Đầu năm 2005 tỷ lệ rất cao vì lúc đó ai cũng mới bắt đầu dùng, bài nào cũng là
> lần đầu. Từ 2007 trở đi đường gần như nằm ngang ở khoảng **37–40%** — tức cứ 10 bài nghe thì 4 bài
> là bài mới với người đó. Nghĩa là người dùng **luôn tìm nghe bài mới** — bài toán gợi ý bài mới là
> nhu cầu có thật.
> Con số thứ hai: **0,157**. Nhóm so danh sách nghệ sĩ mà một người nghe trong giai đoạn trước tháng
> 6/2008 với giai đoạn sau tháng 12/2008: chỉ khoảng **16% trùng nhau**. Gu nghe nhạc thay đổi theo
> thời gian, nên nhóm phải chia dữ liệu **theo thời gian** — học quá khứ, kiểm tra tương lai — chứ
> không chia ngẫu nhiên.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (ví dụ) | Tính thế nào | Vì vậy nhóm… |
| --- | --- | --- | --- |
| **~37–40%** lượt là lần đầu nghe | Cứ 10 bài nghe trong tháng thì ~4 bài là lần đầu | Mỗi tháng: số lượt "nghe lần đầu" ÷ tổng lượt | Bài toán "chỉ gợi ý bài mới" có ý nghĩa thực tế |
| **0,157** (độ trùng nghệ sĩ) | Ví dụ: trước đây nghe {Radiohead, Muse, Coldplay, Blur}, sau này nghe {Radiohead, Arctic Monkeys, The Strokes, Interpol}. Chung 1 nghệ sĩ trên tổng 7 nghệ sĩ khác nhau → 1/7 ≈ 0,14 | Chỉ số Jaccard = số nghệ sĩ chung ÷ số nghệ sĩ khác nhau của cả hai giai đoạn; lấy trung vị của mọi người | Chia theo thời gian; xu hướng gần đây là hướng cải tiến sau |
| 421.396 phiên, mỗi phiên 10 bài, cách nhau > 20 phút | Mỗi "buổi nghe" được tác giả cắt cố định 10 bài | Đếm theo (người, mã phiên) | Không suy luận về độ dài buổi nghe thật |
| Trung vị 3 bài mới / phiên; 23,8% phiên không có bài mới | Buổi nghe điển hình có 3 bài lần đầu; gần 1/4 buổi chỉ nghe bài quen | Đếm bài chưa nghe trước buổi đó | Buổi không có bài mới thì không dùng để chấm điểm được |

**Nếu bị hỏi:**
- *Sao cuối đường đỏ tụt xuống?* — Các tháng cuối (2009) ít dữ liệu, và lúc đó người dùng đã có lịch
  sử dài nên tỷ lệ bài lần đầu thấp hơn; không ảnh hưởng cách chia dữ liệu.

---

## Slide 12 — Chia dữ liệu theo thời gian và mục tiêu "bài mới" (≈ 1,5 phút — slide quan trọng)

**Trên slide:** thanh trên chia dữ liệu theo thời gian thành 3 đoạn TRAIN / VALIDATION / TEST.
Biểu đồ cột: lấy **mọi bài mới mà người dùng nghe trong đoạn TEST**, rồi hỏi "**trong đoạn TRAIN,
đã có bao nhiêu người nghe bài này?**". Cột đỏ = chưa ai nghe. Bên phải là 3 con số.

**Nói:**
> Nhóm chia dữ liệu theo thời gian thành ba đoạn. Đoạn **train** từ đầu đến 8/6/2008 dùng để mô hình
> học. Đoạn **validation** đến 30/11/2008 dùng để chọn tham số. Đoạn **test** đến cuối 6/2009 dùng để
> chấm điểm cuối cùng. Mốc được chọn sao cho 70% buổi nghe nằm ở train, 15% ở validation, 15% ở test;
> không buổi nghe nào bị cắt đôi.
> Trong đoạn test có khoảng 229 nghìn lần người dùng nghe một bài mới với họ — đây là những bài mô
> hình cần đoán trúng. Biểu đồ hỏi: với mỗi bài đó, trong đoạn train đã có bao nhiêu người nghe?
> Cột đỏ là điểm quan trọng nhất: **22% bài chưa từng có ai nghe trong train**. Mô hình lọc cộng tác
> học từ lịch sử nghe, nên với bài chưa ai nghe thì nó **không biết gì** và không thể gợi ý. Nghĩa là
> lọc cộng tác chỉ có thể gợi ý tối đa khoảng **78%** số bài mới — đây là giới hạn, và là lý do nhóm
> có nhánh nội dung ở giai đoạn 2.
> Hai con số còn lại là tin tốt: **64%** bài mới thuộc nghệ sĩ mà người đó đã nghe trước đây — lịch
> sử nghe chứa nhiều thông tin; và chỉ **0,67%** bài mới là bài hit trong top-100 — nên gợi ý bài
> phổ biến gần như vô ích, phải cá nhân hóa.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (ví dụ) | Tính thế nào | Vì vậy nhóm… |
| --- | --- | --- | --- |
| T1 = 08/06/2008, T2 = 30/11/2008 | Hai mốc thời gian chung cho mọi người | Mốc tại vị trí 70% và 85% khi xếp các buổi nghe theo thời gian bắt đầu | Học quá khứ, kiểm tra tương lai — không "nhìn trộm" tương lai |
| Train 2.949.710 lượt · 706 người · 331.518 bài | Dữ liệu mô hình được học | Các buổi nghe kết thúc trước T1 | Đây là ma trận để huấn luyện (slide 13) |
| Validation 631.940 · Test 632.100 lượt | Dữ liệu chọn tham số / chấm điểm | Buổi nghe trong [T1, T2) và từ T2 | 21 buổi nghe vắt qua mốc bị bỏ (210 lượt) |
| 228.669 bài mới trong test | Ví dụ: user_000001 nghe bài X lần đầu vào 1/2009 → tính là 1 bài mới cần đoán | Đếm (người, buổi, bài) mà người đó chưa nghe trước buổi đó | Đây là "đáp án" để chấm mô hình |
| **22,24% chưa ai nghe trong train** | Trong 100 bài mới, 22 bài mô hình chưa từng thấy | Bài mới có 0 người nghe trong train | Lọc cộng tác tối đa gợi ý được ~**77,8%** → nhánh nội dung ở giai đoạn 2 |
| 10,48% chỉ 1 người nghe trong train | Rất ít dữ liệu để học về bài đó | Như trên | Thêm lý do không lọc bài hiếm |
| **64,4% cùng nghệ sĩ đã nghe** | Ví dụ: đã nghe nhiều Radiohead, sau đó nghe một bài Radiohead chưa nghe bao giờ | Bài mới thuộc nghệ sĩ người đó đã nghe trước buổi đó | Lịch sử nghe có tín hiệu → lọc cộng tác phù hợp |
| **0,67% thuộc top-100** | Trong 100 bài mới, chưa đến 1 bài là bài hit | Xếp hạng bài theo lượt nghe trong train (top-1.000: 4,45%) | Phải cá nhân hóa, không gợi ý bài phổ biến cho tất cả |
| 107 người trong test không có lịch sử train | Người mới xuất hiện sau mốc T1 | Có trong test nhưng không có trong train | Người dùng mới — báo cáo riêng, giai đoạn 2 làm form khảo sát |

**Thời điểm được chọn như thế nào (có hai loại, dễ lẫn):**

*(1) Hai mốc chia T1, T2 — chung cho cả 814 người:*
1. Lấy toàn bộ 421.396 buổi nghe, xếp theo thời điểm bắt đầu (2/2005 → 6/2009).
2. Buổi nghe ở vị trí 70% bắt đầu lúc **08/06/2008 → T1**; ở vị trí 85% bắt đầu lúc **30/11/2008 → T2**.
3. Train = buổi kết thúc trước T1 (294.971 buổi, 70%, ~3 năm 4 tháng); validation = bắt đầu từ T1 và
   kết thúc trước T2 (63.194 buổi, 15%, ~6 tháng); test = bắt đầu từ T2 (63.210 buổi, 15%, ~6,5 tháng);
   21 buổi vắt qua mốc bị bỏ (210 lượt).

Vì sao: tỷ lệ 70/15/15 phổ biến, phần học đủ lớn mà validation / test vẫn có hơn 600 nghìn lượt;
mốc **chung** để không có chuyện test của người A (2007) nằm trước train của người B (2008) — tức
học lẫn thông tin tương lai; không cắt đôi buổi nghe vì buổi nghe là đơn vị dự đoán; mốc chốt
**trước** khi chạy mô hình, không chỉnh theo kết quả.

*(2) Thời điểm gợi ý của từng người:* = lúc bắt đầu **buổi nghe đầu tiên trong đoạn test có ít nhất
một bài mới** của người đó. Ví dụ An: buổi đó bắt đầu 20:15 ngày 3/12/2008 →
- mô hình chỉ học từ train (trước 8/6/2008);
- lịch sử của An (để biết bài nào An đã nghe và loại khỏi gợi ý) = mọi lượt trước 20:15 ngày
  3/12/2008, kể cả đoạn validation;
- đáp án = các bài mới An nghe trong buổi đó.
Validation làm tương tự (buổi đầu tiên trong đoạn validation) để chọn tham số k, λ, α, β trước khi
chấm test.

**"22,24% mục tiêu ngoài train" — giải thích từng bước (nếu cô hỏi hoặc cần nói chậm):**
1. *Mục tiêu* = bài mới người dùng thật sự nghe trong đoạn **test** (12/2008 – 6/2009) — đáp án mô
   hình phải đoán trúng. Có 228.669 bài như vậy.
2. *Train* = đoạn **2005 – 8/6/2008**, phần duy nhất mô hình được học.
3. *Ngoài train* = bài đó **chưa từng có ai trong 814 người nghe** suốt đoạn train.
4. Ví dụ: tháng 1/2009 user_000001 nghe lần đầu bài X; nhìn lại 2005 – 6/2008 không ai nghe bài X
   (bài mới phát hành hoặc quá ít người biết) → bài X "ngoài train".
5. Lọc cộng tác gợi ý theo kiểu "người giống bạn đã nghe gì"; bài X chưa ai nghe nên mô hình **không
   biết gì về nó** — như hỏi bạn bè có thích một món mà chưa ai từng ăn.
6. Đếm được 50.858 bài như bài X → 50.858 ÷ 228.669 = **22,24%** → lọc cộng tác (cả ALS lẫn BPR) tối
   đa gợi ý được ~**78%**; 22% còn lại cần nội dung bài hát (giai đoạn 2).

**Phân biệt "user chưa nghe" và "chưa ai nghe" (dễ bị hiểu nhầm):**

| Trường hợp | CF gợi ý được? |
| --- | --- |
| Bài **user này chưa nghe** nhưng **người khác đã nghe** (~78% bài mới) | **Được** — đây chính là việc CF làm |
| Bài **chưa ai trong 814 người nghe** trong train (22,24% bài mới) | **Không** — cold-start bài hát, cần nội dung (giai đoạn 2) |

Ví dụ nói miệng: An và Bình cùng nghe *Idioteque* và *Hysteria* → gu giống nhau. Bình đã nghe *Karma
Police*, An thì chưa → gợi ý *Karma Police* cho An. ALS làm việc này tự động: học vector sở thích cho
mỗi người và vector cho mỗi bài, chấm điểm toàn bộ 331.518 bài trong train, bỏ bài An đã nghe, lấy 10
bài điểm cao nhất. Còn bài Y chưa ai nghe thì cột của Y trống hoàn toàn → không học được vector → không
bao giờ được gợi ý; giai đoạn 2 sẽ so nội dung (âm thanh, lời) của Y với các bài An thích.

**Nếu bị hỏi:**
- *Bài chưa ai nghe thì không gợi ý được à? Vậy bài user chưa nghe gợi ý thế nào?* — Xem bảng phân
  biệt ngay trên: CF gợi ý bài *user chưa nghe* bằng cách mượn lịch sử của *người có gu giống họ*; chỉ
  bài *chưa ai nghe* mới không gợi ý được.
- *78% có phải độ chính xác tối đa?* — Không hẳn. Đó là tỷ lệ bài mới *có thể* xuất hiện trong danh
  sách gợi ý. Độ chính xác thực tế thấp hơn nhiều vì mỗi lần chỉ gợi ý 10 bài trong hơn 330 nghìn
  bài.
- *Nếu đưa vào ứng dụng thật thì thời điểm chọn thế nào?* — Không cần T1, T2 nữa; thời điểm gợi ý
  = **"bây giờ"** (lúc người dùng mở app). Mô hình được **huấn luyện lại định kỳ** (ví dụ 2 giờ sáng
  mỗi ngày) trên toàn bộ log đến lúc đó. Khi An mở app lúc 20:15: lấy vector bài từ mô hình đêm qua,
  **tính lại vector của An** từ lịch sử đến 20:15 (ALS có công thức trực tiếp, vài mili giây, không
  phải học lại cả mô hình), loại mọi bài An đã nghe đến 20:15, trả 10 bài cao nhất. Bài mới phát hành
  sau lần học gần nhất → cold-start, dùng nhánh nội dung; người dùng mới → form khảo sát / bài phổ biến.
  Protocol offline mô phỏng đúng việc này: T1 ≈ lúc huấn luyện, đầu buổi nghe được chấm ≈ lúc mở app.
  Offline còn khắt khe hơn thực tế vì khoảng cách huấn luyện → gợi ý dài vài tháng thay vì một ngày.
- *Sao không chia ngẫu nhiên?* — Chia ngẫu nhiên thì mô hình được học cả những lượt nghe xảy ra sau
  thời điểm gợi ý — như cho xem trước đáp án; và nó bỏ qua việc gu thay đổi theo thời gian (độ trùng
  nghệ sĩ chỉ 0,157).

---

## Slide 13 — Biến đổi dữ liệu cho lọc cộng tác (≈ 1 phút)

**Trên slide:** 6 bước đánh số từ log nghe tới danh sách gợi ý; hai thẻ dưới là hai việc nhóm quyết
định *không* làm.

**Nói (đi qua từng bước bằng ví dụ Radiohead):**
> Nhóm theo dòng ví dụ user_000001 nghe *Idioteque* đi qua 6 bước.
> Bước 1: đổi tên về dạng chuẩn để nhận diện bài: "radiohead ‖ idioteque".
> Bước 2: lượt nghe này năm 2006, trước mốc T1, nên thuộc đoạn train.
> Bước 3: gộp mọi lượt nghe trong train thành một bảng 706 người × 331 nghìn bài; ô (user_000001,
> Idioteque) ghi số lần người này nghe bài đó — giả sử 5 lần.
> Bước 4: từ số lần nghe tạo hai thông tin: *có thích không* — p bằng 1 vì đã nghe; và *tin bao
> nhiêu* — c bằng 1 + α nhân log(1 + 5); nghe càng nhiều lần thì càng tin.
> Bước 5: huấn luyện ALS và BPR trên bảng này, chọn tham số trên đoạn validation.
> Bước 6: chấm điểm mọi bài cho người dùng, **bỏ những bài họ đã nghe**, lấy 10 bài điểm cao nhất.
> Hai việc nhóm không làm: không lọc bài hiếm — vì sẽ mất bài mới cần gợi ý; và không dùng tỷ lệ nghe
> hết bài — vì như slide 7, nó không đo thời gian nghe thật.

**Giải thích từng con số:**

| Con số | Nghĩa là gì (ví dụ) | Vì vậy nhóm… |
| --- | --- | --- |
| Bảng 706 × 331.518, 1.240.659 ô có dữ liệu | Bảng train rất thưa, lưu dạng "chỉ ghi ô có dữ liệu" (ma trận thưa CSR) | Đủ nhỏ để chạy trên máy cá nhân |
| c = 1 + α·log(1 + số lần nghe) | Với α = 10: nghe 1 lần → c ≈ 7,9; nghe 10 lần → c ≈ 25,0; nghe 172 lần → c ≈ 52,5; ô chưa nghe → c = 1 | Dùng log để người nghe 172 lần chỉ được "tin" gấp ~6,6 lần người nghe 1 lần, chứ không gấp 172 lần |
| Lọc bài ≥ 2 người: 77,8% → **67,3%** | Bỏ bài chỉ 1 người nghe thì số bài mới còn gợi ý được giảm từ 78% xuống 67% | **Không lọc** ở bản chính |
| Lọc bài ≥ 5 người: còn **48,3%** | Mất hơn một nửa số bài mới cần gợi ý | Như trên |
| Tỷ lệ nghe hết bài: thiếu 32%; lần đầu 0,939 ≈ nghe lại 0,941 | Nghe lần đầu và nghe lại có tỷ lệ gần như bằng nhau → con số không phân biệt được thích hay không | **Không dùng** |

**Nếu bị hỏi:**
- *Tỷ lệ 1,0 không phải là nghe hết, tức là thích sao?* — Cột "thời gian nghe" là khoảng cách tới
  bài kế tiếp, không phải thời gian nghe đo được; và bài bị bỏ qua sớm thì Last.fm không ghi vào log.
  Chỉ 0,93% lượt có tỷ lệ dưới 0,2. Con số này không phân biệt được người dùng thích hay không.

---

## Slide 14 — Vì sao đề xuất lọc cộng tác trên phản hồi ẩn? (≈ 1,5 phút — slide quan trọng)

**Trên slide:** 4 thẻ lý do; mỗi thẻ có tiêu đề, giải thích và một dòng in nghiêng là bằng chứng
số liệu; dải xanh dưới cùng là kết luận.

**Nói:**
> Từ các thống kê vừa rồi, nhóm đề xuất hướng **lọc cộng tác trên phản hồi ẩn** vì bốn lý do.
> **Một**, bài toán là giúp người dùng khám phá bài mới, và ý tưởng của lọc cộng tác chính là "trí
> tuệ đám đông": những người có gu giống nhau thì bài người này nghe là gợi ý tốt cho người kia.
> Dữ liệu ủng hộ điều đó: 64% bài mới người dùng nghe là của nghệ sĩ họ đã biết — tức sở thích có
> quy luật và có thể học được từ lịch sử.
> **Hai**, dữ liệu là hành vi nghe rất nhiều: 4,2 triệu lượt, người ít nhất cũng 157 bài — đủ để học
> sở thích từng người mà không cần ai phải chấm điểm.
> **Ba**, bài mới người dùng nghe gần như không phải bài hit — chỉ 0,67% thuộc top-100 — nên phải
> học sở thích *riêng* của từng người, không thể gợi ý bài phổ biến cho tất cả.
> **Bốn**, lọc cộng tác chỉ cần bảng ai-nghe-gì, mà bảng này có cho **toàn bộ** lượt nghe; còn thông
> tin nội dung chỉ có cho 50 nghìn bài, phủ 59% lượt nghe — nên nội dung là phần bổ sung ở giai
> đoạn 2.

**Lý do → bằng chứng:**

| Lý do | Nói đơn giản | Bằng chứng | Ở slide |
| --- | --- | --- | --- |
| Bài toán khám phá hợp "trí tuệ đám đông" | Người giống nhau gợi ý được cho nhau | 64,4% bài mới cùng nghệ sĩ đã nghe | 12 |
| Hành vi nghe dồi dào | Có đủ lịch sử cho mỗi người | 4,2 triệu lượt; mỗi người ≥ 157 bài | 6, 9 |
| Cần cá nhân hóa | Không thể gợi ý chung một danh sách hit | 0,67% bài mới thuộc top-100 | 12 |
| Dùng được toàn bộ dữ liệu | Không bỏ phí lượt nghe nào | Log phủ 100%; nội dung chỉ 58,97% | 6 |

**Nếu bị hỏi:**
- *Môn học có gợi ý theo phiên, sao không dùng?* — Gợi ý theo phiên đoán bài tiếp theo dựa trên các
  bài *đang nghe trong phiên*. Bài toán của nhóm là gợi ý lúc **vừa mở phiên mới**, khi chưa nghe
  bài nào, nên thông tin chính là sở thích lâu dài của người dùng — đúng thế mạnh của lọc cộng tác.
  Mô hình theo chuỗi là hướng mở rộng sau khi có kết quả cơ sở.

---

## Slide 15 — Vì sao đề xuất mô hình Implicit ALS? (≈ 1,5 phút — slide quan trọng)

**Trên slide:** 6 thẻ lý do có bằng chứng; dải đỏ dưới cùng nói vai trò của BPR.

**Nói:**
> Trong các mô hình lọc cộng tác, nhóm đề xuất **Implicit ALS** — chính là Weighted Matrix
> Factorization ở bài L3 — vì sáu lý do.
> **Một**, nó được thiết kế đúng cho dữ liệu kiểu "đã nghe": mỗi ô có hai thông tin — *có thích
> không* và *tin chắc bao nhiêu*.
> **Hai**, nó dùng được số lần nghe lại — gần 60% lượt nghe — để biết người dùng thích bài đến mức
> nào.
> **Ba**, nó hợp với bảng gần như trống: mỗi người và mỗi bài được tóm tắt thành vài chục con số
> "đặc trưng ẩn", nên dù một bài chỉ vài người nghe, nó vẫn được nối với người dùng khác qua những
> người nghe chung — gọi là quan hệ bắc cầu.
> **Bốn**, nó học từ cả các ô trống — coi là "có lẽ không thích" nhưng với độ tin rất thấp — nên
> không phải chọn mẫu ngẫu nhiên.
> **Năm**, mỗi bước có công thức tính trực tiếp, chỉ cần chỉnh ba tham số, chạy được trên máy tính
> thường.
> **Sáu**, ngay trong bài giảng L3, trên dữ liệu âm nhạc Amazon, eALS đạt điểm NDCG 0,374, ngang
> mô hình học sâu NeuMF 0,371.
> BPR được dùng làm **đối chứng**: nó cũng là mô hình vector ẩn nhưng chỉ biết "có nghe / không
> nghe", nên so sánh hai mô hình sẽ cho biết số lần nghe lại có thật sự giúp ích không.

**Lý do → bằng chứng:**

| Lý do | Nói đơn giản | Bằng chứng |
| --- | --- | --- |
| Thiết kế cho phản hồi ẩn | Mỗi ô: *có thích không* (p) + *tin bao nhiêu* (c) | Hu, Koren, Volinsky 2008; bài giảng L3 slide 40–41 |
| Tận dụng số lần nghe lại | Nghe 10 lần đáng tin hơn nghe 1 lần | 59,56% lượt là nghe lại; 45,4% cặp nghe từ 2 lần |
| Hợp bảng rất thưa | Nối bài với người qua người nghe chung | Độ thưa 99,45%; trung vị 2 người / bài |
| Học từ cả ô trống | Ô trống = "có lẽ không thích", tin rất ít | 311 triệu ô, chỉ 1,7 triệu ô có dữ liệu |
| Nhanh, ít tham số | Chỉ chỉnh k, λ, α | Bảng train 706 × 331.518 |
| Đã được kiểm chứng | Ngang mô hình học sâu trên dữ liệu nhạc | L3 slide 30, Amazon music: eALS 0,374 ≈ NeuMF 0,371 (ItemKNN 0,345) |

**Nếu bị hỏi:**
- *ALS khác MF ở bài L2 thế nào?* — MF ở L2 chỉ học trên các ô có điểm đánh giá. Với dữ liệu nghe
  nhạc, mọi ô có dữ liệu đều là "đã nghe", nên mô hình đó sẽ học ra "ai cũng thích mọi bài". ALS
  thêm cả ô trống với độ tin thấp và dùng số lần nghe làm độ tin.
- *Sao không dùng NeuMF / LightGCN cho mạnh hơn?* — Bài giảng cho thấy trên dữ liệu nhạc, eALS ngang
  NeuMF; nhóm cần kết quả cơ sở vững trước, mô hình học sâu là hướng mở rộng.

---

## Slide 16 — Mô hình chính: Implicit ALS (≈ 1 phút)

**Trên slide:** công thức hàm mục tiêu trong khung xanh; ký hiệu bên dưới; bên phải là cách áp dụng
và tham số sẽ thử.

**Nói:**
> Ý tưởng: mỗi người và mỗi bài được biểu diễn bằng một dãy k con số — gọi là vector ẩn. Điểm phù
> hợp giữa một người và một bài là tích của hai dãy số đó.
> Mô hình tìm các vector sao cho điểm dự đoán gần với "đã nghe hay chưa", và ô nào nghe nhiều lần
> thì phải dự đoán đúng hơn — đó là ý nghĩa của trọng số c trong công thức. Khác với MF thông thường,
> tổng chạy trên **mọi ô**, kể cả ô trống với trọng số thấp.
> ALS học bằng cách luân phiên: giữ cố định vector bài để tính vector người, rồi giữ vector người để
> tính vector bài; mỗi bước có công thức giải trực tiếp.

**Ví dụ trực giác về vector ẩn (k = 2):** giả sử hai con số mô hình tự học được tình cờ giống "độ
rock" và "độ điện tử". Người A = [0,9; 0,1] (thích rock). Bài X = [0,8; 0,2] → điểm = 0,9×0,8 +
0,1×0,2 = 0,74. Bài Y = [0,1; 0,9] → điểm = 0,18. Vậy gợi ý X trước Y. Thực tế k = 32 hoặc 64 và
các con số không có tên gọi rõ ràng — mô hình tự tìm ra.

**Ý nghĩa ký hiệu:**

| Ký hiệu | Nghĩa |
| --- | --- |
| x_u, y_i | Vector ẩn của người u và bài i |
| p_ui | 1 nếu người u đã nghe bài i, 0 nếu chưa |
| c_ui | Độ tin: 1 + α·log(1 + số lần nghe); ô chưa nghe c = 1 |
| λ | Hệ số phạt vector quá lớn, chống học vẹt (overfit) |
| k | Số con số trong mỗi vector |
| α | Một lần nghe được tin hơn một ô trống bao nhiêu |

**Nếu bị hỏi:**
- *Vì sao α quan trọng?* — α lớn thì mô hình bám sát những bài nghe nhiều; α nhỏ thì coi mọi bài đã
  nghe gần như ngang nhau. Nhóm thử α = 10 và 40 trên validation.

---

## Slide 17 — Mô hình đối chứng: BPR (≈ 45 giây)

**Trên slide:** công thức BPR; bảng so sánh ALS và BPR; ô đỏ là câu hỏi thực nghiệm.

**Nói:**
> BPR không cố đoán giá trị từng ô, mà học **thứ tự**: với mỗi người, bài đã nghe phải được xếp trên
> bài chưa nghe. Ví dụ: lấy user_000001, bài *Idioteque* (đã nghe) và một bài ngẫu nhiên người này
> chưa nghe — mô hình được dạy để điểm của Idioteque cao hơn. Lặp lại hàng triệu bộ ba như vậy.
> BPR chỉ biết có nghe hay không, không dùng số lần nghe. Vì cùng dạng vector ẩn với ALS, so sánh hai
> mô hình trả lời đúng một câu hỏi: **số lần nghe lặp có giúp gợi ý bài mới tốt hơn không?**

**Nếu bị hỏi:**
- *Nếu BPR tốt hơn ALS thì sao?* — Vẫn là kết quả có giá trị: cho thấy với bài toán bài mới, học
  thứ tự quan trọng hơn số lần nghe. Nhóm chỉ kết luận sau khi đo.

---

## Slide 18 — Lý do chọn mô hình dựa trên thống kê (≈ 45 giây — tóm tắt)

**Trên slide:** bảng 7 dòng: thống kê → hệ quả → quyết định.

**Nói:**
> Slide này tóm tắt lại: mỗi quyết định về mô hình đều đi từ một con số đã đo. Chỉ có lượt nghe và
> nghe lại nhiều → chọn mô hình phản hồi ẩn giữ số lần nghe, tức ALS. Bảng 99,45% trống → dùng vector
> ẩn. Bài mới hầu như không phải hit → phải cá nhân hóa. 64% bài mới cùng nghệ sĩ → lọc cộng tác đủ
> cho giai đoạn 1. Quy mô 706 × 331 nghìn → ALS và BPR chạy được trên máy thường. Số lần nghe lệch
> mạnh → dùng log. Mục tiêu là xếp hạng 10 bài → thêm BPR làm đối chứng.
> *(Nếu thiếu thời gian, có thể nói lướt hoặc bỏ qua slide này vì slide 14–15 đã trình bày đủ.)*

**Giải thích con số mới:**

| Con số | Nghĩa là gì | Tính thế nào |
| --- | --- | --- |
| Item-KNN ≈ 6,2 tỷ cặp | Muốn so mọi cặp bài qua người nghe chung thì phải xét khoảng 6,2 tỷ cặp — quá nặng cho máy cá nhân | Cộng (số bài của mỗi người)² trên toàn bộ người dùng — ước lượng thô |

---

## Slide 19 — Dữ liệu có phù hợp với lọc cộng tác không? (≈ 45 giây)

**Trên slide:** cột trái "Phù hợp", cột phải "Hạn chế → cách xử lý", dải xanh là kết luận.

**Nói:**
> Kết luận: dữ liệu **phù hợp** để gợi ý bài mới bằng lọc cộng tác trên phản hồi ẩn. Điểm mạnh: lịch
> sử nghe thật có thời gian, mỗi người nghe nhiều, dữ liệu lớn và sạch, có tín hiệu cộng tác.
> Hạn chế đều đã đo được và có cách xử lý: 22% bài mới chưa ai nghe trước đó → nhánh nội dung ở giai
> đoạn 2; long tail → trừ điểm theo độ phổ biến; 107 người dùng mới → form khảo sát; tỷ lệ nghe hết
> bài không tin cậy → không dùng.

**Nếu bị hỏi:**
- *814 người có ít quá không?* — Ít người nhưng mỗi người rất nhiều tương tác (ít nhất 157 bài), tổng
  1,24 triệu cặp trong train — đủ cho phân rã ma trận. Hạn chế là kết luận khó áp dụng cho người
  dùng hoàn toàn mới.

---

## Slide 20 — Đánh giá và kế hoạch (≈ 1 phút)

**Trên slide:** trái là cách đánh giá; phải là kế hoạch 2 giai đoạn.

**Nói:**
> Cách chấm điểm: với mỗi người có lịch sử train, nhóm lấy buổi nghe đầu tiên có bài mới trong đoạn
> validation / test, đưa ra 10 bài gợi ý, rồi xem trúng được bao nhiêu bài người đó thật sự nghe.
> Hai chỉ số chính là Recall@10 và NDCG@10; thêm các chỉ số cho long tail. Tham số chỉ được chọn trên
> validation; test chỉ chấm một lần để kết quả khách quan.
> Giai đoạn 1 sau buổi duyệt: chốt cách đánh giá, chia dữ liệu, huấn luyện ALS và BPR, xử lý long tail
> và lập bảng kết quả. Giai đoạn 2: thêm nhánh nội dung bài hát để gợi ý được bài chưa ai nghe, xu
> hướng nghe gần đây, và form khảo sát cho người dùng mới.

**Giải thích chỉ số bằng ví dụ:** buổi nghe tiếp theo, người dùng thật sự nghe **4 bài mới**. Hệ
thống gợi ý 10 bài, trong đó trúng **1 bài**.
- **Recall@10** = trúng ÷ số bài mới thật = 1 ÷ 4 = **0,25**.
- **NDCG@10** thưởng thêm nếu bài trúng nằm ở trên đầu danh sách: trúng ở vị trí 1 → NDCG ≈ **0,39**;
  trúng ở vị trí 10 → NDCG ≈ **0,11**. (Tính: điểm vị trí r là 1 ÷ log₂(r + 1); chia cho điểm tốt nhất
  có thể khi 4 bài trúng đứng ở 4 vị trí đầu ≈ 2,56.)
- **Độ phủ mục tiêu** = % bài mới có trong dữ liệu train (~78%) — cho biết lọc cộng tác tối đa làm
  được bao nhiêu.
- **Chỉ số long tail:** mô hình gợi ý được bao nhiêu bài khác nhau (độ phủ catalog), bài gợi ý trung
  bình phổ biến cỡ nào, và trúng được bao nhiêu bài ít người nghe.

**Nếu bị hỏi:**
- *Recall bao nhiêu là đạt?* — Nhóm không đặt ngưỡng tuyệt đối; tiêu chí là so sánh ALS với BPR trên
  cùng cách chấm, và giải thích được kết quả cùng giới hạn.

---

## Slide 21 — Tài liệu tham khảo (≈ 10 giây)

Lướt qua: bài báo gốc của ALS (Hu et al. 2008) và BPR (Rendle et al. 2009), bài giảng L2–L5, bộ dữ
liệu trên Zenodo.

## Slide 22 — Cảm ơn

> Nhóm em xin cảm ơn cô và mong nhận được góp ý của cô.

---

## Phụ lục — bảng tra nhanh số liệu

| Nhóm | Số liệu |
| --- | --- |
| Quy mô | 814 người · 382.727 bài · 43.405 nghệ sĩ · 4.213.960 lượt · 1.704.234 cặp · 421.396 phiên |
| Độ thưa | 99,45% (toàn bộ) · 99,47% (train) |
| Nghe lại | 59,56% lượt; 45,4% cặp nghe từ 2 lần |
| Người dùng | ít nhất 157 bài / 500 lượt; trung vị 1.571,5 bài / 3.505 lượt |
| Bài hát | trung vị 2 người nghe; 39,68% bài 1 người; 77,5% bài ≤ 4 người |
| Long tail | Gini 0,64; top 10% bài = 54,4% lượt |
| Thời gian | 14/02/2005 – 19/06/2009; T1 08/06/2008; T2 30/11/2008 |
| Khám phá | ~37–40% lượt là nghe lần đầu (từ 2007); độ trùng nghệ sĩ 0,157 |
| Bài mới trong test | 228.669; 22,24% chưa ai nghe trong train; 64,4% cùng nghệ sĩ; 0,67% thuộc top-100 |
| Lọc (theo train) | ≥ 2 người: còn 67,3% bài mới gợi ý được; ≥ 5: 48,3%; ≥ 10: 33,7% |
| Tỷ lệ nghe hết bài | thiếu 32,36%; 56,31% bằng 1; 0,93% dưới 0,2 |
| Người dùng mới | 107 người trong test không có lịch sử train |
| Bài giảng L3 (Amazon music) | NDCG: eALS 0,374 · NeuMF 0,371 · ItemKNN 0,345 |
