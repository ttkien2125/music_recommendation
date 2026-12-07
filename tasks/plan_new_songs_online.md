# Kế hoạch: mô hình v2, kho bài mới và đánh giá online — ĐÃ DUYỆT (bản 2)

Ngày lập: 07/12/2026. Hạn liên quan: đóng băng code tối 08/12, báo cáo 10/12.
Trạng thái: **đã duyệt 07/12** theo toàn bộ khuyên ở mục 10 (Q0 = a, Q11 = a). Nghe nhạc: đoạn 30 giây cộng nút
"Nghe đầy đủ" mở YouTube ở tab mới (không cần key).

**Thay đổi so với bản 1 (cùng ngày 07/12):**
- **Bỏ Last.fm, thay bằng Deezer.** Từ 01/12/2026, Last.fm bắt buộc tài khoản Pro (khoảng 5 USD/tháng) mới tạo
  được key và gọi các hàm cần dùng. API Deezer miễn phí, không cần key, đã gọi thử được từ máy này.
- **Thêm v2 cho mô hình chính:** nghệ sĩ tương tự (Deezer) và thể loại. Chọn tham số trên validation, chấm test
  một lần, có cổng quyết định (mục 2). Theo yêu cầu "bản test app là bản tốt nhất có thể".
- Nếu v2 qua cổng, **hai danh sách dùng chung một mô hình**, không còn cảnh "β = 0 ở danh sách chính".
- Đã chốt: H1–H3, H1 là câu chính (Q1); kho mới khoảng 200k bài, ưu tiên nghệ sĩ ngoài kho cũ (Q3, mục 11 bên dưới).
- Nghệ sĩ ngoài kho vào hồ sơ phiên như mọi nghệ sĩ khác (5.5). Form khảo sát tự tìm (6.1).

**Bổ sung sau khi duyệt lại hệ thống (07/12, đã duyệt) — các mục này thay thế chỗ mâu thuẫn ở phần dưới:**
1. **Luôn dùng v2.** v2 chứa v1 (β = 0, gen_w = 0 nằm trong grid) nên trên validation không kém v1. Cổng ở 2.4 chỉ
   còn dùng để báo cáo "cải thiện có ý nghĩa hay không", không quyết định app dùng gì.
2. **Vấn đề phát hiện khi chạy API thật:** người dùng mới (form) nhận 10/10 bài của chính nghệ sĩ đã chọn ở chế
   độ chính xác; nghe 1 bài Radiohead thì 10/10 là Radiohead. Nguyên nhân: nghệ sĩ chưa nghe bị trừ khoảng 46 điểm,
   tham số chọn cho người có lịch sử dài.
3. **Ba núm, chọn bằng số liệu, không đặt tay:** ε (giảm phạt nghệ sĩ chưa nghe, `log(độ_thích + ε)`, ε hiện
   1e-5); β và gen_w (tăng điểm nghệ sĩ giống); m (tối đa m bài mỗi nghệ sĩ trong top 10, có giá trị không giới
   hạn).
4. **Mô phỏng người dùng mới (A-mới, B-mới)** trên truy vấn validation/test có sẵn: giấu lịch sử, seed = 3 nghệ sĩ
   nghe nhiều nhất + 3 bài nghe lại nhiều nhất trước thời điểm cắt, đưa vào đúng cách app xử lý form. Đáp án như
   A/B. Ghi thêm số nghệ sĩ khác nhau trong top 10 và tỉ lệ nghệ sĩ chưa nghe. Biến thể kiểm tra độ vững: chọn
   ngẫu nhiên trong top 10, chỉ nghệ sĩ, 5 nghệ sĩ. Chọn **bộ tham số v2 riêng cho người mới**, chấm test một lần.
   Ưu tiên hơn giai đoạn 2 của 2.4 (giai đoạn 2 thu nhỏ grid nếu thiếu giờ).
5. **Form:** tự tìm 3–10 nghệ sĩ (bắt buộc ≥3) và 0–10 bài yêu thích (khuyến khích ≥3), cả hai đưa thẳng vào lịch
   sử nghe. Trọng số "một bài chọn = mấy lượt nghe" chọn bằng mô phỏng.
6. **Phiên không giới hạn số bài:** giao diện giữ mọi bài trong phiên hiện tại; mô hình dùng 9 bài gần nhất cho phần
   phiên (ItemKNN, Markov, fold-in phiên); bài cũ hơn vẫn tính vào độ thích nghệ sĩ và hồ sơ thể loại. Bỏ lỗi 400.
7. **👍/👎 có tác dụng:** 👎 loại bài khỏi phiên; 👍 tính như đã nghe. Thêm `/api/listen` (mã người thử) để server
   ghi sự kiện cho học dần giữa người thử.
8. **Tên nghệ sĩ:** không gộp trong mô hình (gộp là đổi dữ liệu học). Gộp ở lớp tìm kiếm/hiển thị theo mã Deezer
   (cùng mã = một nhóm; tên "feat." gom về nghệ sĩ chính); chọn nhóm thì seed mọi mã. Các tên cùng nhóm dùng chung
   danh sách tương tự và thể loại. Chỉ gộp khi khớp chặt; xuất 200 nhóm lớn nhất để soát.
9. **Pilot:** kệ (H1) là câu chính; interleaving danh sách chính là phụ. Kịch bản: mỗi lần hiện, bấm 👍/👎 ít nhất 2
   bài mỗi khu.
10. **Hạn chế offline → hướng multimodal (chương 10):** người dùng mới đánh giá offline được (mô phỏng); bài mới thì
    lọc cộng tác không đánh giá được. Lỗ hổng định lượng: 17,8% đáp án A chưa có dữ liệu học. Dữ liệu sẵn có:
    embedding âm thanh/lời (10 mô hình, top-50K), đặc trưng âm thanh, 58 thuộc tính LLM. Ghép thành một thành phần
    nội dung trong tổng có trọng số; đánh giá bằng item cold-start split; bài mới 2026 lấy embedding từ đoạn nghe
    thử 30 giây của Deezer.
11. **Kho mới và kệ (chốt chiều 07/12):** người thử 18–30 tuổi ít nghe nhạc 2005–2009, nên kho mới **khoảng 200k
    bài, phần lớn của nghệ sĩ ngoài kho cũ**. Hạn mức: nhóm A (nghệ sĩ kho cũ còn hoạt động) 30k; nhóm B US-UK/tiếng
    Anh 110k, V-pop 30k, K-pop 30k. Hạn mức thừa của A, V-pop, K-pop chuyển sang US-UK. Nghệ sĩ nhóm B lấy từ
    playlist Deezer theo từ khóa từng vùng và từ danh sách tương tự (thay bảng xếp hạng, vì `chart/{thể loại}` của
    Deezer trả cùng một danh sách). Vùng xét theo chữ viết (Hangul → K-pop, chữ Việt có dấu → V-pop, kana/Hán bỏ).
    **Kệ 5 bài.**
    - *Độ phổ biến:* mỗi vùng chia ba tầng theo số fan Deezer, ngưỡng riêng từng vùng vì Deezer nhỏ ở VN/KR (Sơn
      Tùng M-TP 26k fan, Billie Eilish 9,3 triệu): US-UK ≥300k / 20k–300k / 1k–20k; K-pop ≥200k / 10k–200k /
      500–10k; V-pop ≥5k / 1k–5k / 150–1k. Bài chia 40% / 35% / 25%; mỗi nghệ sĩ 25 / 15 / 8 bài, nên tầng ít phổ
      biến góp nhiều nghệ sĩ. Tầng thiếu ứng viên thì chuyển phần còn lại xuống tầng dưới.
    - *Gần đây:* còn phát hành từ 2022 **và** ra mắt (bản phát hành đầu tiên) từ 2010. Ngoại lệ: tầng nổi tiếng ra
      mắt trước 2010 (không có trong kho cũ, ví dụ Mỹ Tâm, Girls' Generation) vẫn vào nếu còn phát hành từ 2022,
      chỉ lấy bài từ 2015. Nhóm A cũng chỉ lấy nghệ sĩ kho cũ còn phát hành từ 2022.
    - Thêm từ khóa playlist nghệ sĩ mới nổi (fresh finds, rising artists, indie việt, korean indie, kpop rookies…).

---

## 0. Tóm tắt một trang

**Muốn gì:** người thử nghe được cả kho cũ (382.727 bài, 2005–2009) lẫn khoảng 200k bài mới, kể cả nghệ sĩ
không có trong dữ liệu. Gợi ý cập nhật sau mỗi bài, hệ thống học dần từ lượt nghe trong app. Bản app là bản tốt
nhất nhóm làm được.

**Ba phần việc:**

| Phần | Là gì | Đánh giá | Khi nào |
|---|---|---|---|
| **1. Mô hình v2** | v1 + nghệ sĩ tương tự (Deezer) + thể loại (bộ dữ liệu, Deezer bù) | Offline: chọn trên validation, chấm test **một lần**, báo cáo là thí nghiệm bổ sung | Hôm nay 07/12 |
| **2. Kho bài mới và kệ "Bài mới"** | khoảng 200k bài thu từ Deezer; kệ 5 bài dưới 10 gợi ý chính; vector bài học dần từ lượt nghe | Chỉ online | Thu dữ liệu chiều/tối 07/12; code sáng 08/12 |
| **3. Nghe nhạc và form** | Đoạn nghe thử 30 giây (Deezer, iTunes dự phòng); form tự tìm nghệ sĩ/bài trong hai kho | Phục vụ pilot | Tối 07/12 và 08/12 |

**Nguyên tắc giữ số liệu sạch:**
- v1 (test 19/11) vẫn là kết quả chính của báo cáo.
- v2 chỉ thay v1 trong app nếu hơn **trên validation**. Quyết định ghi vào HISTORY **trước** khi chấm test v2.
- Phần bài mới không có đánh giá offline (không có log), chỉ pilot online.

**Chi phí:** khoảng 1,5–2 ngày công backend (Claude), 2–3 giờ frontend (người làm app). Thu dữ liệu Deezer chạy
nền khoảng 3–4 giờ tổng (ước tính, đo lại khi chạy).

**Phương án lùi:** cờ cấu hình tắt kệ; v2 không qua cổng thì app chạy v1. Mỗi bước cắt (mục 9) đều để lại một
app chạy được.

**Cần từ nhóm:** duyệt bản này và các quyết định ở mục 10. **Không cần key nào nữa.**

---

## 1. Bối cảnh và giới hạn

### 1.1. Vấn đề
- Mô hình học từ log LastFM-1K 2005–2009. Người thử là sinh viên 2026.
- Mọi thành phần của v1 cần **một mối nối** giữa bài đang nghe và bài được gợi ý:

  | Thành phần | Mối nối |
  |---|---|
  | ALS | vector bài |
  | ItemKNN, Markov | số đếm trong log |
  | Ưa thích nghệ sĩ | cùng nghệ sĩ |

- Bài và nghệ sĩ mới không có mối nối nào nên không bao giờ được gợi ý (cold-start phía bài hát, một điểm cô đã
  nêu).
- Ngay trong kho cũ, nghệ sĩ người dùng chưa nghe bị trừ khoảng 46 điểm (art_w = 4 nhân log(1e-5)). Mô hình vì
  vậy rất ít đưa ra nghệ sĩ mới với người dùng (điểm cô hỏi về khám phá, long tail).

### 1.2. Hai nghĩa của "bài mới"
- **Mới với người nghe** (chưa từng nghe): bài toán chính của đề tài, v1 đã đánh giá; v2 cải thiện tiếp.
- **Mới phát hành / ngoài kho:** phần kệ bài mới, chỉ đánh giá online.

### 1.3. Vì sao Deezer, không Last.fm
- Last.fm: từ 01/12/2026 bắt buộc Pro cho key mới và cho các hàm nghệ sĩ tương tự, tag, bài nổi bật.
- Deezer (thử ngày 07/12, Radiohead): trả nghệ sĩ tương tự hợp lý (Jeff Buckley, Blur, Smashing Pumpkins, Thom
  Yorke, Muse…), bài nổi bật có đoạn nghe thử 30 giây, thể loại theo album ("Alternative").
- So với Last.fm, Deezer **thiếu**: điểm tương tự (chỉ có thứ hạng, tối đa 20 nghệ sĩ), tag chi tiết (chỉ có
  thể loại thô). Bù: tag chi tiết lấy từ bộ dữ liệu (2.3).
- Deezer **hơn**: có đoạn nghe thử; giới hạn khoảng 50 lần gọi mỗi 5 giây, nhanh hơn iTunes (khoảng 20 lần mỗi
  phút) khoảng 30 lần, nên thu 200k bài mất vài giờ thay vì cả đêm.

---

## 2. Mô hình v2 (làm hôm nay)

### 2.1. Công thức
v2 vẫn là tổng có trọng số như v1 (lai song song có trọng số), thêm hai thành phần:

```
điểm_v2(u, i) = điểm_v1(u, i)
              + art_w · [ log(độ_thích′(B) + ε) − log(độ_thích(B) + ε) ]      B = nghệ sĩ của bài i
              + gen_w · cos( hồ_sơ_thể_loại(u), thể_loại(B) )

độ_thích′(B)       = độ_thích(B) + β · Σ_A sim(A, B) · độ_thích(A)
hồ_sơ_thể_loại(u)  = Σ_A độ_thích(A) · thể_loại(A)
```

- `độ_thích(A)`: đúng thứ v1 đang tính (lịch sử có giảm dần, phiên gần nhất, **phiên hiện tại**). Vì vậy cả hai
  thành phần mới cập nhật sau mỗi bài nghe.
- `sim(A, B)`: từ danh sách nghệ sĩ tương tự của Deezer. Không có điểm nên suy từ thứ hạng:
  `sim = 1 − (hạng − 1)/20`, đối xứng hóa bằng cách lấy giá trị lớn hơn của hai chiều.
- `thể_loại(A)`: vector khoảng 20 thể loại chuẩn (2.3), chuẩn hóa độ dài 1.
- Ba tham số mới: β, gen_w; art_w được phép chỉnh lại trong 3 giá trị vì β tác động lên cùng thành phần. Mọi
  tham số khác giữ nguyên giá trị đã khóa.

**Ý nghĩa:**
- β: "bạn nghe A, mà B giống A". Nghệ sĩ chưa nghe nhưng giống gu được giảm phạt.
- gen_w: "bạn đang nghe indie/điện tử". Đẩy nghệ sĩ cùng thể loại, kể cả khi không có quan hệ tương tự trực tiếp.

### 2.2. Số đo khả thi (đo lúc 10:00 ngày 07/12)

| Việc | Đo được | Nghĩa là |
|---|---|---|
| Chấm một cấu hình trên validation | khoảng 7–10 giây (grid 243 cấu hình mất 28–41 phút) | Grid v2 khoảng 75 cấu hình mất khoảng 12 phút mỗi kịch bản |
| Chấm test | A, B khoảng 4–5 phút mỗi kịch bản | Chấm test v2 dưới 15 phút |
| Thể loại trong bộ dữ liệu (top-50K, cột `genre`, `tags`), gom theo nghệ sĩ | 4.200 nghệ sĩ, **phủ 80% lượt nghe**; 500 nghệ sĩ đầu phủ 100%, 2.000 đầu phủ 95% | Dùng được ngay |
| Nghệ sĩ cần lấy dữ liệu Deezer (≥5 người nghe) | 10.800 nghệ sĩ, khoảng 3 lần gọi mỗi người (tìm, tương tự, album lấy thể loại) | Khoảng 1 giờ chạy nền (ước tính) |
| Code chấm điểm | `scripts/bench/hybrid.py` 273 dòng, `scripts/app/recommender.py` 349 dòng, có `check_equivalence.py` | Thêm hai thành phần khoảng vài chục dòng mỗi file |

**Khớp tên với Deezer (đo 07/12, mẫu 60 nghệ sĩ mỗi nhóm, khớp chặt tên sau chuẩn hóa):**

| Nhóm nghệ sĩ (theo số người nghe) | Phủ lượt nghe | Khớp tên | Có danh sách tương tự | Có thể loại (album bài nổi bật nhất) |
|---|---|---|---|---|
| 1–500 | 46% | 59/60 (98%) | 56/60 | 54/60 |
| 501–2.000 | 26% | 59/60 (98%) | 58/60 | 47/60 |
| 2.001–10.800 | khoảng 20% | 56/60 (93%) | 50/60 | 16/60 |

- **Kết luận: khớp tốt, làm v2 đầy đủ (Q11 = a).** Tính theo lượt nghe, khoảng 97% lượt nghe của nghệ sĩ ≥5
  người nghe khớp được.
- Trượt là các trường hợp có lý do: ban nhạc đổi tên (British Sea Power → Sea Power), tên ghép "feat."/"with",
  tên tiếng Nhật (近藤浩治 → Koji Kondo). Có thể vớt thêm bằng cách bỏ phần "feat./with" khi tìm.
- **Điểm yếu: thể loại ở nhóm đuôi** (chỉ 27% có thể loại từ một album). Cách xử lý: thể loại lấy từ bộ dữ liệu
  trước, Deezer xét nhiều album thay vì một. Nghệ sĩ vẫn không có thể loại thì thành phần thể loại trung tính
  (bằng 0), không phạt.
- Rủi ro trùng tên khác người (ví dụ nghệ sĩ tên "D"): chọn kết quả nhiều fan nhất; ảnh hưởng nhỏ.

### 2.3. Thể loại: một bảng chung cho hai kho
- Bảng khoảng 20 thể loại chuẩn, bám theo danh mục thể loại của Deezer (Pop, Rock, Alternative, Electro, Dance,
  Rap/Hip Hop, R&B, Metal, Jazz, Folk, Soundtrack, K-pop/nhạc châu Á…). Danh mục cụ thể chốt sau khi xem dữ liệu.
- Kho cũ: map `genre`/`tags` của bộ dữ liệu sang bảng chuẩn (gộp "Rock"/"rock", "alternative rock"…). Nghệ sĩ
  thiếu thì lấy thể loại album trên Deezer.
- Kho mới: lấy thể loại album trên Deezer.
- Dùng chung một bảng thì hồ sơ thể loại của người thử áp được cho cả hai kho.

### 2.4. Đánh giá lại v2: chọn tham số và cổng quyết định
**Có đánh giá lại toàn bộ, nhưng không cần train lại các thành phần nền.** ALS, ItemKNN và Markov học từ log
với tham số riêng của chúng. Hai thành phần mới chỉ cộng vào tổng điểm, nên train lại sẽ ra y hệt. Thứ thay đổi
là **trọng số tối ưu của tổng**, nên mọi trọng số đều được chọn lại trên validation, theo hai giai đoạn.

Kịch bản A và B (hai bộ tham số app đang dùng). Kịch bản C (tái lập bài báo) giữ nguyên, không thêm v2.

1. **Giai đoạn 1** (giữ trọng số cũ): β ∈ {0; 0,25; 0,5; 1; 2} × gen_w ∈ {0; 0,5; 1; 2; 4} × biến thể thể loại
   {thô; thô + tag chi tiết} × art_w ∈ {3; 4; 5}, khoảng 150 cấu hình, khoảng 25 phút mỗi kịch bản.
2. **Giai đoạn 2** (chọn lại toàn bộ): grid quanh điểm tốt nhất của giai đoạn 1 trên **mọi** trọng số (als_w,
   art_w, art_recent/art_prefix, knn_w, mk_w, β, gen_w), cỡ tương đương grid 243 cấu hình đã chạy, khoảng 30–40
   phút mỗi kịch bản.
3. **Cổng:** v2 được dùng nếu NDCG@10 validation cao hơn v1 và khoảng tin cậy bootstrap theo user của chênh lệch
   nằm trên 0. Ghi kèm các chỉ số L8 (độ mới, độ phủ, long tail) để xem v2 có làm hẹp gợi ý không.
4. Ghi quyết định và tham số v2 vào HISTORY **trước** khi chấm test.
5. Chấm test v2 **một lần**. Báo cáo: "thí nghiệm bổ sung sau khi đã chấm test v1; tham số chỉ chọn trên
   validation".
6. Không qua cổng: giữ v1 trong app, báo cáo kết quả âm. Thể loại và nghệ sĩ tương tự vẫn dùng trong kệ bài mới
   (chỉ đánh giá online).

**Vì sao không "train lại từ đầu":** vấn đề không ở trọng số mô hình mà ở chỗ nhóm đã thấy kết quả test v1. Cách
xử lý đúng là chọn v2 chỉ dựa trên validation và chấm test một lần, như trên.

### 2.5. Rò rỉ thông tin (ghi trong báo cáo)
- Danh sách tương tự và thể loại của Deezer tính từ dữ liệu hiện tại, nên chứa liên hệ hình thành sau 2009 mà
  năm 2009 không thể biết.
- **Nhỏ hơn Last.fm:** LastFM-1K là log người dùng Last.fm, không phải Deezer, nên lượt nghe giai đoạn test của
  1.000 người này không nằm trong dữ liệu Deezer dùng để tính tương tự.
- Tag trong bộ dữ liệu cũng là tag hiện tại. Cùng loại hạn chế, mức nhỏ.

---

## 3. Nghe nhạc trong app

| Kho | Số bài | Nghe thế nào |
|---|---|---|
| Kho cũ | 382.727 bài, 43.405 nghệ sĩ | Tra khi bấm ▶: Deezer trước, iTunes dự phòng, không có thì link YouTube |
| Kho mới | khoảng 200k bài | Đã có mã bài Deezer từ lúc thu dữ liệu |

**Số đo iTunes ngày 07/12** (mẫu 120 bài, khớp chặt tên nghệ sĩ và tên bài): 77% bài mô hình thực sự gợi ý; 80%
bài ≥5 người nghe; 72% bài <5 người nghe. **Tỉ lệ của Deezer chưa đo**, sẽ đo cùng lúc với 2.2. Dùng cả hai
nguồn thì tỉ lệ nghe được chỉ có thể cao hơn.

**Cách làm:**
- Endpoint `/api/preview?song_id=` trả link nghe thử 30 giây và ảnh bìa, hoặc `null` kèm link YouTube.
- Link nghe thử của Deezer có hạn dùng, nên lưu **mã bài Deezer**, khi bấm ▶ mới lấy link mới (1 lần gọi), giữ
  trong bộ nhớ vài giờ.
- Tra sẵn bài cho buổi demo để ít phụ thuộc mạng.
- Bài bị chặn theo khu vực (Deezer trả `readable: false`) thì chuyển sang iTunes.

**Không tải file nhạc nào.** Nhạc phát từ máy chủ Deezer, Apple hoặc YouTube.

---

## 4. Kho bài mới (khoảng 200k bài; hạn mức theo vùng ở mục 11)

### 4.1. Hai nhóm bài

| Nhóm | Là gì | Mối nối ban đầu |
|---|---|---|
| A | Bài phát hành sau 2009 của nghệ sĩ **đã có** trong kho | Ưa thích nghệ sĩ, thể loại, nghệ sĩ tương tự |
| B | Bài của nghệ sĩ **ngoài kho** | Thể loại và nghệ sĩ tương tự |

### 4.2. Chọn nghệ sĩ nhóm B (bắc cầu ngay từ cách chọn)
1. **Mở rộng từ đồ thị tương tự:** từ các nghệ sĩ kho cũ nhiều người nghe, đi 1–2 bước theo danh sách tương tự
   của Deezer, lấy nghệ sĩ chưa có trong kho. Nhờ vậy nghệ sĩ nhóm B **luôn có ít nhất một đường nối** về kho cũ.
2. **Playlist Deezer theo vùng** (US-UK, V-pop, K-pop; thay bảng xếp hạng vì `chart/{thể loại}` hỏng): lấy nghệ sĩ nổi bật gần đây, kể cả các thể loại kho
   cũ thiếu như K-pop, V-pop. Những nghệ sĩ này có thể không nối được về kho cũ, nhưng nối được với nhau qua thể
   loại và danh sách tương tự trong kho mới.
3. **Tìm trực tiếp khi người thử tìm** (Q12): người thử tìm một nghệ sĩ không có trong cả hai kho thì server hỏi
   Deezer ngay, thêm nghệ sĩ và bài nổi bật vào kho mới.

### 4.3. Nguồn và cách thu
Chạy một lần rồi lưu file. Khi app chạy, chỉ gọi Deezer cho link nghe thử và tìm trực tiếp (Q12).

| Hàm Deezer | Dùng để |
|---|---|
| `search/artist` | Đối chiếu tên nghệ sĩ kho cũ |
| `artist/{id}/related` | Đồ thị nghệ sĩ tương tự |
| `artist/{id}/top`, `artist/{id}/albums` | Bài nổi bật, độ phổ biến (`rank`), ngày phát hành |
| `album/{id}` | Thể loại |
| `search/playlist`, `playlist/{id}/tracks` | Nghệ sĩ nổi bật cho nhóm B, theo vùng |

- Bài đã có trong kho cũ (trùng tên nghệ sĩ và tên bài sau chuẩn hóa) thì bỏ.
- Mỗi nghệ sĩ tối đa khoảng 15–20 bài nổi bật, để kho rộng về nghệ sĩ.
- Lưu dần sau mỗi nghệ sĩ, chạy tiếp được khi bị ngắt. Gọi chậm hơn giới hạn (khoảng 8 lần mỗi giây).

### 4.4. Cỡ và thời gian (ước tính, đo lại khi chạy)

| Phần thu | Lần gọi | Thời gian |
|---|---|---|
| 10.800 nghệ sĩ kho cũ (cho v2) | khoảng 32k | khoảng 1 giờ |
| khoảng 10.000 nghệ sĩ kho mới, 200k bài | khoảng 30–40k | khoảng 1,5–2 giờ |
| Thể loại album bù thêm | khoảng 10k | khoảng 20 phút |

Nếu Deezer chặn hoặc chậm hơn dự kiến: dùng phần đã thu (ví dụ 60–70k bài), không chặn việc khác.

---

## 5. Kệ bài mới

### 5.1. Cách tính điểm để xếp bài trên kệ
(Đây là tính điểm gợi ý lúc app chạy, không phải đánh giá mô hình. Đánh giá v2 ở mục 2.4.)
- Bài trên kệ được xếp theo cùng công thức v2 (mục 2), áp lên kho mới.
- Cổng ở 2.4 chỉ quyết định **10 gợi ý chính** dùng v1 hay v2. Kệ thì luôn dùng công thức v2, vì thiếu thể loại
  và nghệ sĩ tương tự thì bài mới không có điểm nào để xếp. Nếu v2 không qua cổng, kệ dùng tham số tốt nhất từ
  grid, và chỉ được đánh giá bằng pilot online.
- Thêm hai cơ chế học dần, chỉ áp cho bài mới (5.2, 5.3).

### 5.2. Vector ALS của bài mới học dần
- Ban đầu chưa có vector: phần ALS nhận điểm trung tính, như bài cũ chưa có vector hiện nay.
- Sau mỗi lượt nghe tích cực: fold-in phía bài hát. Vector bài là lời giải ALS từ vector của những người thử đã
  nghe, cùng hệ số điều chuẩn và độ tin cậy như ALS gốc (Hu, Koren & Volinsky 2008). Đối xứng với fold-in user
  mô hình đang dùng.
- Hiệu ứng: người có gu giống người đã nghe sẽ được gợi ý bài đó.

### 5.3. ItemKNN và Markov cộng dồn trực tuyến
- Giữ ma trận gốc, thêm ma trận "online" nhỏ ghi các cặp mới. Khi chấm, cộng hai phần.
- Tác dụng chủ yếu cho người thử sau.

### 5.4. Lượt nghe tích cực và thứ tự trong cùng nghệ sĩ
- Tích cực: nghe ≥15 giây trên đoạn 30 giây, hoặc bấm 👍. Nhất quán với `completion_ratio` của bộ dữ liệu.
  **[QUYẾT ĐỊNH Q5]**
- 👎: không tính là đã nghe; bài đó không gợi ý lại cho người đó trong phiên. Bấm ▶ rồi bỏ ngay: không tính.
- Trong cùng một nghệ sĩ mới, cộng một prior nhỏ theo log độ phổ biến Deezer (`rank`) để bài nổi bật lên trước.

### 5.5. Bài vừa nghe tác động tới đâu
Mọi bài trong phiên, cũ hay mới, nghệ sĩ trong kho hay ngoài kho, đều vào hồ sơ phiên (độ thích nghệ sĩ và hồ sơ
thể loại).

| Bài vừa nghe | Kệ bài mới | 10 gợi ý chính (nếu v2 qua cổng) | 10 gợi ý chính (nếu giữ v1) |
|---|---|---|---|
| Bài cũ | Có | Có | Có |
| Bài mới, nghệ sĩ trong kho | Có | Có | Có, qua ưa thích nghệ sĩ |
| Bài mới, nghệ sĩ ngoài kho | Có: bài khác của nghệ sĩ đó, nghệ sĩ tương tự, cùng thể loại | **Có**, qua thể loại và nghệ sĩ tương tự trong kho | Không (nghệ sĩ đó không có bài cũ nào) |

Để 10 gợi ý chính không bị "khựng" khi người thử nghe bài mới: Markov dùng bài **cũ** gần nhất trong phiên;
fold-in user bỏ qua bài mới.

---

## 6. Giao diện

- **10 gợi ý chính:** như hiện nay (chạy v2 nếu qua cổng). Thử nghiệm interleaving chính xác/khám phá giữ nguyên.
- **Kệ "Bài mới phát hành" (5 bài)** dưới 10 gợi ý chính: ▶, 👍/👎, ảnh bìa, lý do gợi ý. Cập nhật sau mỗi bài.
- **Tìm kiếm:** cả hai kho, nhãn "kho cũ"/"mới".
- **Ghi nguồn:** "Dữ liệu và nghe thử: Deezer, Apple" theo điều khoản sử dụng.
- **Hướng dẫn cho người thử:** kho chính là nhạc 2005–2009, kệ là nhạc gần đây.

### 6.1. Form khảo sát đầu phiên

**Phần 1: người thử tự tìm.**
- Ô tìm nghệ sĩ và ô tìm bài yêu thích, gợi ý khi gõ, tìm trong cả hai kho, ít nhất 3 lựa chọn.
- Mở rộng `/api/artists?q=` và `/api/songs?q=` sang kho mới, mỗi kết quả có cờ `in_catalog`.
- Không thấy trong cả hai kho: tìm trực tiếp trên Deezer (Q12); vẫn không có thì lưu lại để phân tích.

**Seed ngoài kho cho 10 gợi ý chính [QUYẾT ĐỊNH Q9]:**
- Nếu v2 qua cổng: seed ngoài kho đã tác động sẵn qua thể loại và nghệ sĩ tương tự.
- Nếu giữ v1: (a) dịch seed sang 2–3 nghệ sĩ trong kho gần nhất (danh sách tương tự Deezer; không có thì nghệ sĩ
  nổi bật cùng thể loại), hiện cho người thử thấy; (b) không dịch.
- **Khuyên (a)**, ghi log cả seed gốc và seed đã dịch.

**Phần 2: câu hỏi ngắn** (dưới 1 phút):

| Câu hỏi | Dạng | Dùng để |
|---|---|---|
| Nhóm tuổi | <18 / 18–22 / 23–30 / >30 | Chênh lệch thời gian với dữ liệu |
| Mức nghe nhạc | ít / vài lần mỗi tuần / hằng ngày | Chia nhóm |
| Hay nghe nhạc nào | Âu Mỹ, V-pop, K-pop, J-pop, khác | Đối chiếu khả năng bắc cầu |
| Biết nhạc 2005–2009 không | 1–5 | Giải thích kết quả 10 gợi ý chính |
| Thể loại thích | nhiều lựa chọn theo bảng thể loại chuẩn (2.3) | Seed hồ sơ thể loại (Q10) |
| Đồng ý ghi log ẩn danh | bắt buộc | Đạo đức |

**[QUYẾT ĐỊNH Q10]** Thể loại người thử chọn có đưa vào hồ sơ thể loại không. Giờ mô hình đã có thành phần thể
loại nên làm rất rẻ. **Khuyên có**, trọng số thấp hơn nghệ sĩ người thử tự chọn.

**Cuối phiên (tùy chọn, 3 câu, thang 1–5):** gợi ý đúng gu không; có phát hiện bài mới mình thích không; kệ bài
mới có hợp gu không.

**Frontend cần làm (người làm app):** nút ▶ và `<audio>`; kệ 5 bài; 👍/👎 trên kệ; gửi sự kiện nghe (bắt đầu,
thời lượng); form 6.1 với ô tìm có gợi ý; khảo sát cuối phiên. Chi tiết ghi trong API.md và HANDOVER.md.

---

## 7. Thiết kế thử nghiệm online

### 7.1. Câu hỏi (đã chốt 07/12)
- **H1, cá nhân hóa (câu chính, có kiểm định):** kệ theo mô hình có tốt hơn gợi ý chung cho mọi người không?
- **H2, học dần (mô tả):** kệ có tốt lên khi có thêm lượt nghe không?
- **H3, bài lạnh (mô tả):** bài chưa ai nghe, lên nhờ thể loại/nghệ sĩ tương tự, có được thích không?

### 7.2. H1: interleaving trong kệ
Kệ 5 bài trộn team-draft từ hai nguồn; server nhớ nguồn, người thử không biết.

| Đối chứng | Trả lời | Nhận xét |
|---|---|---|
| **Bài mới phổ biến nhất** (theo Deezer, giống nhau cho mọi người) | Có cá nhân hóa thật không | **Khuyên dùng.** Tương ứng MostPop offline |
| Bài mới ngẫu nhiên | Có hơn may rủi không | Quá dễ thắng |

**[QUYẾT ĐỊNH Q2]** Phân tích dùng lại `scripts/app/interleave_report.py` (credit = like − dislike, kiểm định
dấu, bootstrap theo người thử).

### 7.3. H2: hai đợt người thử
- Đợt 1: kho mới hoàn toàn lạnh. Đợt 2: bài mới đã có vector và số đếm từ đợt 1.
- So tỉ lệ 👍 của kệ giữa hai đợt và theo thứ tự bài trong phiên. Hai đợt là hai nhóm người khác nhau, nên chỉ
  là chỉ dấu. **[QUYẾT ĐỊNH Q6]**

### 7.4. H3: bài lạnh
Mỗi bài hiển thị ghi lạnh/ấm và điểm từng thành phần. So tỉ lệ 👍 của bài lạnh với bài ấm. Chỉ mô tả.

### 7.5. Cỡ mẫu
- 15 người × khoảng 10 lượt × 5 bài ≈ 750 lượt hiển thị, khoảng 150 lượt interleaving.
- Theo bảng power đã tính: chênh 65/35 phát hiện với xác suất 0,96; chênh 60/40 chỉ 0,66.
- Chênh nhỏ sẽ ra "không kết luận được", vẫn là kết quả hợp lệ.

### 7.6. Ứng viên của kệ
Vài trăm lượt nghe trải trên 200k bài thì gần như mọi bài vẫn lạnh, H2 khó thấy. Đề xuất: cả kho cho tìm và
nghe tự do, nhưng **ứng viên của kệ giới hạn khoảng 10k bài** phổ biến nhất của kho mới. **[QUYẾT ĐỊNH Q4]**

### 7.7. Kịch bản mỗi người thử (khoảng 15 phút)
1. Điền form 6.1.
2. Nghe ít nhất 8 bài, mỗi bài khoảng 15 giây, chọn từ đâu cũng được.
3. Bấm 👍/👎 các bài trên kệ sau mỗi lần kệ cập nhật.
4. Khảo sát cuối phiên.

### 7.8. Log

| Bảng | Trường |
|---|---|
| Hiển thị | request, người thử, đợt, danh sách (chính/kệ), vị trí, nguồn, bài, lạnh/ấm, số lượt nghe của bài lúc đó, điểm từng thành phần, phiên bản mô hình |
| Sự kiện | ▶ bắt đầu, thời lượng nghe, 👍, 👎, thời điểm |
| Người thử | câu trả lời form, seed gốc, seed đã dịch, khảo sát cuối phiên |

Kết quả ghi `md/results/online_new_songs.json`, sinh mục báo cáo tự động như các phần khác.

---

## 8. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Deezer khớp tên nghệ sĩ kho cũ thấp | Đo đầu tiên (2.2). Thấp thì v2 chỉ gồm thể loại từ bộ dữ liệu |
| v2 không qua cổng | Giữ v1 trong app, báo cáo kết quả âm. Kệ vẫn chạy |
| Deezer giới hạn hoặc chặn IP khi thu | Gọi chậm hơn giới hạn, lưu dần, chạy tiếp được. Dùng phần đã thu |
| Link nghe thử Deezer hết hạn | Lưu mã bài, lấy link khi bấm ▶; iTunes dự phòng |
| Mạng chậm hoặc mất lúc demo | Đồ thị nghệ sĩ, thể loại, metadata lưu file. Tra sẵn link cho bài trên kệ |
| Không kịp trước tối 08/12 | Thứ tự cắt mục 9 |
| Điều khoản Deezer/Apple | Chỉ lưu metadata và mã bài, không lưu file nhạc. Phi thương mại. Ghi nguồn trên giao diện và báo cáo |
| Bị hỏi "đây là mô hình mới à?" | Không. Thêm hai thành phần vào tổng có trọng số sẵn có để lấp lỗ hổng cụ thể (phạt nghệ sĩ chưa nghe, cold-start phía bài). Theo taxonomy: tri thức nội dung (L4) cộng lọc cộng tác (L2). Chọn trên validation, chấm test một lần |
| Bị hỏi về rò rỉ | Mục 2.5: có, nhỏ, nhỏ hơn Last.fm; đã ghi là hạn chế |
| Chồng việc với ghép app, PDF, slide | Lịch mục 9 |

---

## 9. Lịch và thứ tự cắt

Mốc T0 = lúc nhóm duyệt bản này.

| Khi | Việc |
|---|---|
| **T0 → T0+1h** | Đo khớp tên Deezer và tỉ lệ nghe thử (2.2, 3). Chốt bảng thể loại. Bắt đầu thu dữ liệu Deezer cho 10.800 nghệ sĩ kho cũ (chạy nền). Song song: code thể loại từ bộ dữ liệu, thêm β và gen_w vào `hybrid.py`, test tự động |
| **T0+1h → T0+3h** | Grid validation A, B, giai đoạn 1 và 2 (chọn lại toàn bộ trọng số). **Cổng quyết định**, ghi HISTORY, báo nhóm số liệu |
| **T0+2,5h → T0+3h** | Chấm test v2 một lần |
| **T0+3h → T0+6h** | Đưa v2 vào `recommender.py` và `check_equivalence.py`. Chạy lại L8. Cập nhật bảng và mục báo cáo. Chạy nền: thu kho mới 200k bài |
| **Tối 07/12** | `/api/preview`. Kiểm tra kho mới |
| **Thứ Ba 08/12 sáng** | Kho mới trong recommender. Fold-in phía bài, số đếm online. Kệ và interleaving trong kệ. Tìm hai kho, tìm trực tiếp Deezer (Q12), dịch seed (Q9), lưu form. Log. Test tự động |
| **Thứ Ba 08/12 chiều** | API.md, HANDOVER.md. Nối frontend. Chạy thử end-to-end trên máy demo |
| **Tối thứ Ba 08/12** | Đóng băng code. Nếu app ổn: chạy đợt 1 **[QUYẾT ĐỊNH Q7]** |
| **Thứ Tư 09/12** | Đợt 2 (nếu chạy). Phân tích. Mục báo cáo. PDF, slide, tập dượt |
| **Thứ Năm 10/12** | Báo cáo |

**Thứ tự cắt nếu thiếu thời gian** (mỗi bước vẫn để lại app chạy được):
1. Bỏ H2 (một đợt).
2. Bỏ tìm trực tiếp Deezer (Q12).
3. Bỏ nghệ sĩ ngoài kho (chỉ nhóm A).
4. Bỏ kệ; giữ v2 (nếu qua cổng) và nghe thử kho cũ.

---

## 10. Các quyết định cần chốt

| # | Quyết định | Lựa chọn | Tư vấn |
|---|---|---|---|
| **Q0** | Phạm vi trước 10/12 | (a) Cả ba phần: v2, kho mới và kệ, nghe thử + form · (b) v2 và nghe thử kho cũ, không kho mới · (c) Chỉ nghe thử kho cũ | **(a)**, theo yêu cầu bản tốt nhất; cắt theo mục 9 nếu trễ |
| **Q1** | Câu hỏi chính của pilot | H1 / H2 / H3 | ✅ Đã chốt: H1 |
| **Q2** | Đối chứng trong kệ | Phổ biến / Ngẫu nhiên | **Phổ biến** |
| **Q3** | Cỡ kho mới | 10k / 50k / 100k | ✅ Đã chốt: khoảng 200k, chia vùng (mục 11) |
| **Q4** | Ứng viên của kệ | Toàn bộ / Khoảng 10k phổ biến nhất | **Khoảng 10k** (7.6) |
| **Q5** | Lượt nghe tích cực | ≥15 giây hoặc 👍 / khác | **≥15 giây hoặc 👍** |
| **Q6** | Hai đợt cho H2 | Có / Không | **Có**, nếu đủ khoảng 16 người |
| **Q7** | Thời điểm pilot | Tối thứ Ba + sáng thứ Tư / Chỉ thứ Tư / Không chạy | **Tối thứ Ba + sáng thứ Tư** |
| **Q8** | V-pop, K-pop trong kho mới | Có / Không | **Có**, lấy từ bảng xếp hạng Deezer (4.2). Bắc cầu về kho cũ yếu nhưng nối với nhau được qua thể loại; ghi rõ trong báo cáo |
| **Q9** | Seed ngoài kho khi giữ v1 | (a) Dịch / (b) Không | **(a)** (6.1). Nếu v2 qua cổng thì không cần |
| **Q10** | Thể loại người thử chọn vào hồ sơ thể loại | Có / Không | **Có**, trọng số thấp |
| **Q11** | Làm v2 hôm nay | (a) Có, nghệ sĩ tương tự Deezer + thể loại / (b) Chỉ thể loại / (c) Hướng phát triển | ✅ **Đã chốt 07/12: (a).** Khớp tên Deezer 93–98% (2.2) |
| **Q12** | Tìm trực tiếp Deezer khi người thử tìm nghệ sĩ không có trong hai kho | Có / Không | **Có**, giới hạn 3 giây, lỗi thì bỏ qua; người thử thấy được đúng nghệ sĩ mình thích |

**Không cần key.** Duyệt xong thì việc đầu tiên là đo khớp tên Deezer (khoảng 1 phút; chỉ gửi tên nghệ sĩ lên
Deezer, không gửi gì về nhóm hay người dùng).

---

## 11. Báo cáo sẽ thêm gì

- **4.x Phương pháp:** hai thành phần v2 (nghệ sĩ tương tự, thể loại); fold-in phía bài hát và số đếm online
  cho kệ.
- **5.x Đánh giá:** quy trình v2 (chọn trên validation, cổng, chấm test một lần); thiết kế kệ bài mới (H1–H3,
  đối chứng, hai đợt, cỡ mẫu).
- **6.x Kết quả:** bảng v1 và v2 trên validation và test, chỉ số L8; kết quả online sinh tự động nếu có pilot.
- **7 Hệ thống:** kệ bài mới, nghe thử, form.
- **8 Dùng lại:** Deezer API, iTunes Search API, metadata top-50K của bộ dữ liệu.
- **10 Hạn chế và hướng phát triển:**
  - chênh lệch thời gian và văn hóa giữa người thử và dữ liệu;
  - rò rỉ nhỏ từ dữ liệu tương tự và thể loại hiện tại;
  - v2 là thí nghiệm sau khi đã chấm test v1;
  - phần bài mới chỉ có bằng chứng online, cỡ mẫu nhỏ;
  - Last.fm thu phí từ 12/2026 nên không dùng.
