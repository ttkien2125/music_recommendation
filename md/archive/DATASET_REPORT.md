<style>
  body, .vscode-dark, .vscode-high-contrast, .vscode-light, #vscode-markdown-preview {
    background-color: #ffffff !important;
    color: #0f172a !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
  }
  h1, h2, h3, h4, h5, h6 {
    color: #0f172a !important;
    border-bottom: 2px solid #f1f5f9 !important;
    padding-bottom: 0.3em !important;
    margin-top: 1.5em !important;
  }
  p, li, td, span, div {
    color: #1e293b !important;
    line-height: 1.65 !important;
  }
  strong, b {
    color: #000000 !important;
    font-weight: 700 !important;
  }
  blockquote {
    background-color: #f8fafc !important;
    color: #0f172a !important;
    border-left: 4px solid #4f46e5 !important;
    padding: 12px 18px !important;
    border-radius: 4px !important;
    margin: 1rem 0 !important;
  }
  blockquote p {
    color: #1e293b !important;
  }
  table {
    background-color: #ffffff !important;
    border-collapse: collapse !important;
    width: 100% !important;
    margin: 1.25rem 0 !important;
    border: 1px solid #cbd5e1 !important;
  }
  th {
    background-color: #f1f5f9 !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    padding: 10px 14px !important;
    font-weight: 700 !important;
  }
  td {
    background-color: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #e2e8f0 !important;
    padding: 10px 14px !important;
  }
  tr:nth-child(even) td {
    background-color: #f8fafc !important;
  }
  code {
    background-color: #f1f5f9 !important;
    color: #0f172a !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 4px !important;
    padding: 2px 6px !important;
    font-family: Consolas, "Courier New", monospace !important;
  }
  pre {
    background-color: #f8fafc !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 6px !important;
    padding: 12px !important;
  }
  pre code {
    background-color: transparent !important;
    border: none !important;
  }
  hr {
    border: none !important;
    border-top: 1px solid #e2e8f0 !important;
    margin: 1.8rem 0 !important;
  }
  a {
    color: #4f46e5 !important;
    text-decoration: underline !important;
  }
  .highlight-badge {
    background-color: #eef2ff;
    color: #4338ca;
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: 600;
    border: 1px solid #c7d2fe;
  }
</style>

# 🎵 BÁO CÁO TOÀN DIỆN VỀ DỮ LIỆU ĐỒ ÁN
### Hệ thống Gợi ý Âm nhạc Đa phương thức theo Phiên nghe (Multimodal Music Recommendation System using LLMs)

[![Dataset: Zenodo](https://img.shields.io/badge/Dataset-Zenodo%2010.5281-blue.svg)](https://doi.org/10.5281/zenodo.20431748)
[![Paper: arXiv 2606.00125](https://img.shields.io/badge/Paper-arXiv%3A2606.00125-red.svg)](https://arxiv.org/abs/2606.00125)
[![Status: Interaction statistics verified](https://img.shields.io/badge/Data%20Status-Interaction%20Stats%20Verified-brightgreen.svg)](INTERACTION_STATISTICS.html)

> [!NOTE]
> * **Bài báo tham chiếu:** *"Multimodal Music Recommendation System using LLMs"* (arXiv:2606.00125v1, công bố 28/05/2026).
> * **Nhóm tác giả:** Srikar Prabhas Kandagatla, Sreehitha R. Narayana (Đại học Massachusetts Amherst), Dolby Laboratories, Adobe Research, CISCO Research.
> * **Định danh dữ liệu chuẩn:** Zenodo DOI [`10.5281/zenodo.20431748`](https://doi.org/10.5281/zenodo.20431748).
> * **Đường dẫn dữ liệu hiện tại:** `D:\Project\music_recommendation\dataset\MMMR-Data-LLM\MMMR-Data-LLM\`.
> * **Kết quả đo trực tiếp ngày 08/10/2026:** [Báo cáo thống kê và giải thích](INTERACTION_STATISTICS.html), [bản Markdown](INTERACTION_STATISTICS.md).
> * ZIP đã đối chiếu MD5 với Zenodo. Chưa huấn luyện hay đánh giá mô hình.

---

## 1. Tổng quan Dữ liệu (Overview - Bản dịch & Diễn giải Chi tiết)

### 1.1. Bản dịch Tổng quan (Overview Translation)
Bộ dữ liệu này là một **phiên bản làm giàu đa phương thức (Multimodal Enrichment)** được xây dựng từ tập dữ liệu công khai **LastFM-1K**, chuyên dụng cho bài toán nghiên cứu **Gợi ý âm nhạc theo phiên nghe (Session-based Music Recommendation)**. 

Bộ dữ liệu kết hợp chặt chẽ giữa:
1. **Lịch sử nghe nhạc tuần tự của người dùng** (User listening histories).
2. **Vector nhúng âm thanh** (Audio embeddings).
3. **Vector nhúng lời bài hát** (Lyric embeddings).
4. **Metadata nhạc lý ngữ nghĩa do LLM sinh ra** (LLM-generated semantic metadata).
5. **Tín hiệu tương tác hành vi** (Engagement signals: Listening Completion Ratios).

Sự kết hợp này cho phép huấn luyện và đánh giá toàn diện các hệ thống gợi ý âm nhạc đa phương thức, giúp mô hình vượt qua giới hạn của phương pháp Collaborative Filtering truyền thống (chỉ dựa vào ID bài hát) để hiểu sâu sắc nội dung âm nhạc thực tế.

![Multimodal Feature Extraction Pipeline](./pipeline_figure1.png)
*Hình 1: Pipeline trích xuất đặc trưng đa phương thức (Figure 1 trong Paper arXiv:2606.00125)*

---

### 1.2. Thống kê đo trực tiếp trên bản tải về

Nguồn: `Completion Ratio/user_sessions_with_completion.csv`. Bài hát được định nghĩa
bằng cặp tên nghệ sĩ/tên bài sau bỏ khoảng trắng hai đầu và chuyển chữ thường.

| Đại lượng | Min | Trung vị | Trung bình | Max |
| --- | --- | --- | --- | --- |
| Số lượt nghe/user | 500 | 3.505 | 5.176,86 | 41.110 |
| Số bài khác nhau/user | 157 | 1.571,5 | 2.093,65 | 18.515 |
| Số lượt nghe/bài | 1 | 5 | 11,01 | 1.016 |
| Số user khác nhau/bài | 1 | 2 | 4,45 | 235 |

- **814 user**, **382.727 bài theo khóa tên chuẩn hóa**, **4.213.960 lượt nghe**.
- **1.704.234 cặp user–bài khác nhau** trên **311.539.778 ô**: mật độ **0,5470%**,
  độ thưa (Complement Ratio) **99,4530%**. Tử số là số cặp khác nhau, không phải số lượt.
- **59,56% lượt nghe vượt quá lần đầu** trên từng cặp user–bài. Mức lặp này giải thích
  vì sao nhiều lượt nghe vẫn có thể đi cùng một ma trận rất thưa.
- **151.875 bài (39,68%) chỉ có một người nghe**, đóng góp **12,58% lượt nghe**.
  Lọc bài có ≥2 user giữ 87,42% lượt và 60,32% số bài; ≥5 user giữ 67,08% lượt và
  22,50% số bài; ≥10 user giữ 50,82% lượt và 9,58% số bài.
- Không cần lọc user bằng ngưỡng nhỏ như 5/10/20 bài vì user ít nhất đã có 157 bài.
  Chưa tự động xóa dữ liệu hoặc xem bài hiếm là noise.

**Giải thích:** Trung bình số bài/user cao hơn trung vị vì một nhóm user nghe rất
nhiều bài. Trong khi đó, một bài có trung vị chỉ 2 người nghe; dữ liệu có nhiều bài
ít được chia sẻ giữa các user. Độ thưa phản ánh số ô chưa quan sát, không chứng minh
user không thích bài. Độ thưa giảm sau lọc không tự động chứng minh mô hình tốt hơn.

**Các khác biệt cần ghi nhận:** File có 382.728 khóa nghệ sĩ/tên trước chuẩn hóa và
383.674 `track_id` khác nhau; con số 295.957 trong mô tả nguồn chưa được tái hiện.
Catalog có 50.029 dòng nhưng 50.000 khóa tên khác nhau; ghép theo tên bao phủ 58,97%
lượt nghe của log. `track_index` trong log lên tới 110.000; index 0 gắn với một bài
có tên thật trong catalog, nên không tự động coi là padding. Tất cả 421.396 phiên
trong file có đúng 10 dòng; đây không phải phân bố độ dài phiên tự nhiên trước xử lý.

Xem [báo cáo đầy đủ](INTERACTION_STATISTICS.html) để đọc phân vị, biểu đồ, kiểm tra
bản ghi trùng và 10 kịch bản lọc. Bảng từng user/bài nằm trong `md/statistics/`.

#### Cần làm gì sau thống kê?

1. **Giữ log gốc và user hiện tại.** User ít nhất có 157 bài khác nhau; chưa cần
   lọc user bằng ngưỡng nhỏ. Bài ít người nghe chưa được xem là noise.
2. **Chốt benchmark theo thời gian trước khi huấn luyện.** Đề xuất gợi ý Top-10 cho
   phiên tiếp theo, cho phép nghe lại; quy định rõ nhãn mục tiêu, tập ứng viên,
   Recall@10/NDCG@10 và độ phủ. Tính popularity/ngưỡng lọc từ train.
3. **Chạy MostPopular và bài user thường nghe**, sau đó Implicit ALS trên cùng
   điều kiện. 59,56% lượt vượt lần đầu cho thấy cần kiểm tra baseline nghe lại,
   chưa chứng minh tỷ lệ nghe lại trong test hoặc xu hướng gần đây.
4. **Đánh giá lọc như một thí nghiệm.** Thử toàn bộ train và train giữ bài có ≥2
   user; thống kê lại mức giữ trên train. So sánh chất lượng trên phạm vi chung
   và báo cáo phần mất độ phủ; chưa chọn ≥5/≥10 chỉ vì ma trận bớt thưa.
5. **Sau baseline mới thử một yếu tố:** lịch sử gần đây hoặc một nguồn nội dung.
   Nếu giới hạn vào bài có lyrics/audio/metadata, baseline phải dùng cùng catalog
   để tránh nhầm lợi ích của nội dung với việc đổi tập đánh giá.

**Đầu ra tiếp theo:** Một quy định benchmark và một bảng kết quả baseline có metric,
độ phủ, điểm nghe lại/khám phá. Chi tiết lý do, tiêu chí và thứ tự nằm ở **mục 6**
của [báo cáo thống kê](INTERACTION_STATISTICS.html). Đây là kế hoạch đề xuất;
chưa chia train/test hoặc chạy mô hình trong đợt thống kê này.

### 1.3. Số liệu mô tả từ tài liệu nguồn

Các số liệu bên dưới được giữ lại để đối chiếu với mô tả ban đầu. Những chỉ số chưa
đo trong đợt thống kê này không được xem là đã kiểm chứng; nếu có khác biệt, dùng
kết quả và định nghĩa ở mục 1.2 cho bản tải về hiện tại.

| Chỉ số thống kê (Metric) | Số lượng / Giá trị | Ý nghĩa thực tế trong hệ thống |
| :--- | :--- | :--- |
| **Tổng số người dùng (Total Users)** | **814 users** | Người dùng tích cực có $\ge 1.000$ sự kiện nghe |
| **Tổng số sự kiện nghe (Listening Events / Scrobbles)** | **4,21 triệu** ($4.213.960$) | Khối lượng tương tác đủ lớn cho Deep Learning |
| **Tổng số phiên nghe (Total Sessions)** | **421.396 sessions** | Phiên nghe thực tế (tách khi ngừng nghe $> 20$ phút) |
| **Danh mục bài hát tuyển chọn (Top-50K Song Catalog)** | **50.029 bài** | Tập bài hát trọng tâm dùng huấn luyện đa phương thức |
| **Tổng số bài hát độc nhất (Unique Tracks)** | **295.957 bài** (trong log là 382.728) | Toàn bộ các bài xuất hiện trong lịch sử nghe |
| **Tổng số nghệ sĩ độc nhất (Unique Artists)** | **43.406 nghệ sĩ** | Độ phong phú về nghệ sĩ rất cao |
| **Tỷ lệ bài hát không phải tiếng Anh (Non-English)** | **27,1%** | Trải rộng trên **42 mã ngôn ngữ** khác nhau |
| **Số lượng thể loại âm nhạc độc nhất (Unique Genres)** | **81 thể loại** | Độ đa dạng phong cách âm nhạc cao |
| **Khoảng thời gian ghi nhận (Date Range)** | **02/2005 đến 06/2009** | 4 năm dữ liệu streaming thực tế từ Last.fm |

---

## 2. Cấu trúc Chi tiết Bộ Dữ liệu (Dataset Structure)

Bộ dữ liệu được tổ chức chuẩn hóa thành **3 thư mục lớn**:

```
MMMR-Data-LLM/
├── 1. Completion Ratio/  ──> Chứa lịch sử phiên nghe và tỷ lệ nghe hết bài
├── 2. Embeddings/        ──> Chứa các vector nhúng Audio và Lyrics (10 mô hình)
└── 3. Metadata/          ──> Chứa 50K bài hát và 57 thuộc tính nhạc lý do LLM chấm
```

---

### PHẦN 2.1: Thư mục `Completion Ratio/` (Tín hiệu Hành vi Tương tác)

* **Tệp dữ liệu:** `user_sessions_with_completion.csv` *(4.213.960 dòng)*
* **Quy tắc phân chia phiên nghe (Session Rule):** Hai bài hát nghe cách nhau $> 20$ phút không hoạt động sẽ bị ngắt thành 2 phiên khác nhau. Các phiên có $< 10$ bài hát bị loại bỏ.
* **Ý nghĩa từng cột dữ liệu (Column-by-Column Breakdown):**

| Tên cột | Kiểu dữ liệu | Diễn giải chi tiết |
| :--- | :--- | :--- |
| `user_id` | String | Mã định danh người dùng đã được ẩn danh (Anonymized user identifier) |
| `timestamp` | UTC Datetime | Thời điểm chính xác người dùng nghe bài hát (theo chuẩn UTC) |
| `session_id` | Integer / String | Mã định danh phiên nghe (mỗi session đại diện 1 lần ngồi nghe nhạc liên tục) |
| `artist_name` | String | Tên nghệ sĩ / ban nhạc trình diễn |
| `track_name` | String | Tên bài hát |
| `track_id` | String | Mã định danh chuẩn toàn cầu của bài hát trên hệ thống MusicBrainz |
| `track_index` | Integer | Index trong log thực tế có khoảng 0–110.000 và có giá trị thiếu; không mặc định là vị trí dòng trong catalog Top-50K |
| `song_duration_seconds` | Float | Tổng thời lượng của bài hát (tính bằng giây) |
| `user_listening_duration_seconds` | Float | Thời gian thực tế người dùng đã nghe bài hát trước khi chuyển bài (giây) |
| `completion_ratio` | Float ($0 \rightarrow 1$) | **Tỷ lệ hoàn thành** = Thời gian nghe / Tổng thời lượng |

> [!TIP]
> **Ý nghĩa đặc biệt của `completion_ratio` ($c_i$):**
> * Giá trị **`1.0`** (chiếm **78,57%**): Người dùng nghe trọn vẹn toàn bộ bài hát $\rightarrow$ Đây là **tín hiệu yêu thích thực sự** (Strong positive preference).
> * Giá trị **`< 0.20`** (chiếm **0,93%**): Người dùng bấm chuyển bài / skip chỉ sau vài giây $\rightarrow$ Đây là **tín hiệu không thích ngầm**. Hệ thống sẽ không đánh đồng lượt nghe này với một lượt nghe yêu thích.
> * Giá trị trống (Missing values): Bài hát không xác định được metadata thời lượng từ nguồn Last.fm.

---

### PHẦN 2.2: Thư mục `Embeddings/` (Không gian Biểu diễn Vector Đa phương thức)

Chứa các vector biểu diễn dày đặc (Dense vector representations) đã được trích xuất sẵn cho toàn bộ bài hát trong Top-50K catalog. Được phân loại thành 2 nhóm lớn:

#### A. Nhóm Audio Embeddings (Đặc trưng âm thanh):
1. **`audio_embeddings/encodec/`**: Trích xuất qua EnCodec neural audio codec *(bài báo chứng minh là mô hình âm thanh đem lại hiệu năng gợi ý cao nhất)*.
2. **`audio_embeddings/mert/`**: MERT (Music-specific self-supervised representation, **256 chiều**).
3. **`audio_embeddings/clap/`**: CLAP (Contrastive Language-Audio Pretraining, **512 chiều**).
4. **`audio_embeddings/music2vec/`**: Music2Vec (Contrastive self-supervised model trên âm thanh nhạc).
5. **`audio_embeddings/mfcc/`**: Handcrafted baseline trích xuất bằng Librosa (**63 chiều**: 40 MFCCs, 14 spectral contrast, 2 centroid, 2 rolloff, 2 RMS, 2 zero-crossing, 1 tempo).

#### B. Nhóm Lyrics Embeddings (Đặc trưng lời bài hát):
1. **`lyrics_embeddings/mpnet/`**: MPNet (**768 chiều**) *(bài báo chứng minh là mô hình lyric embedding cho độ chính xác ranking cao nhất)*.
2. **`lyrics_embeddings/minilm/`**: MiniLM (**384 chiều**).
3. **`lyrics_embeddings/bge_m3/`**: BGE-M3 (Đa ngôn ngữ, độ dài ngữ cảnh lớn).
4. **`lyrics_embeddings/multilingual/`**: Multilingual Sentence Encoder (MultiLG).
5. **`lyrics_embeddings/bert/`**: BERT chuẩn.

#### C. Quy cách Lưu trữ và Ánh xạ Embeddings:
* Mỗi thư mục chứa một tệp chỉ mục **`embeddings.csv`** gồm các cột:
  * `track_index`: Số thứ tự mapping với danh mục Top-50K.
  * `artist_name`: Tên ca sĩ.
  * `track_name`: Tên bài hát.
  * `lyrics_source`: Nguồn thu thập lời bài hát (ví dụ: `lrclib` hoặc phiên âm từ `whisper`).
* **Định dạng tệp vector:** Mỗi bài hát được lưu thành một tệp PyTorch Tensor (`.pt`), đặt tên theo `track_index` (ví dụ: `audio_clap_0.pt`).
* **Cơ chế nạp:** Nạp trực tiếp vào Python bằng lệnh `torch.load()`.
* **Kiểm chứng Index 0:** Trong bản tải về, catalog và chỉ mục embeddings gán index 0 cho *Such Great Heights — The Postal Service*. Không tự động coi index 0 là padding. Cần kiểm tra bảng ánh xạ của từng nguồn; log có index vượt phạm vi catalog. Phân tích ở mục 1.2 dùng khóa nghệ sĩ/tên bài để tránh gộp sai.
* **Khóa ghép nối đa phương thức (Join Key):**
  $$\text{Key} = \text{artist\_name.lower().strip()} + \text{"\|\|"} + \text{track\_name.lower().strip()}$$

---

### PHẦN 2.3: Thư mục `Metadata/` (Nhãn Nhạc lý do LLM sinh ra)

Chứa 2 tệp bảng tính cực kỳ quan trọng làm giàu thông tin cho bài hát:

#### 📄 Tệp 1: `annotations_no_meta_few_shot.csv` *(50.000 bài)*
Chứa **58 thuộc tính nhạc lý nhận thức MGPHot** (chấm điểm từ $0 \rightarrow 5$, chuẩn hóa về khoảng $[0, 1]$) qua 7 nhóm danh mục:
1. **Lyrics (Lời nhạc)**: Angry, Sad, Happy, Humorous, Love... (các chiều tâm trạng cảm xúc).
2. **Vocals (Giọng hát)**: Register (âm vực), Timbre Thin to Full (độ dày mỏng), Breathiness (độ thở), Smoothness (độ mượt), Grittiness, Nasality, Accompaniment.
3. **Harmony (Hòa âm)**: Minor/Major Key Tonality (giọng Trưởng/Thứ), Harmonic Sophistication (độ phức tạp hòa thanh).
4. **Rhythm (Tiết tấu)**: Tempo (nhịp độ), Swing Feel, Syncopation (nghịch phách), Danceability.
5. **Instrumentation (Nhạc cụ)**: Trống, Guitar điện, Guitar acoustic, Piano...
6. **Sonority (Âm hưởng)**: Live Recording (thu âm trực tiếp), Acoustic (mộc), Electric (điện tử).
7. **Composition (Cấu trúc sáng tác)**: Mức độ tập trung vào Giọng ca chính / Giai điệu / Lời hát.

> [!NOTE]
> **Phương pháp sinh dữ liệu MGPHot:** Tác giả dùng **Azure OpenAI GPT-5 Batch API** kết hợp **Few-shot Prompting** với 2 bài hát mốc (anchor tracks) đại diện cho 2 thái cực âm nhạc đối lập:
> * *Mrs. Robinson* (Simon & Garfunkel): Đại diện cho thể loại acoustic, mộc mạc, giọng hát rõ.
> * *Master of Puppets* (Metallica): Đại diện cho heavy metal, guitar điện dồn dập, nhịp độ mạnh.
> Sự đối lập này giúp mô hình LLM cân chỉnh chuẩn xác thang điểm từ 0 đến 5 mà không bị thiên lệch.

#### 📄 Tệp 2: `top_50k_full_augmented_v2.csv` *(50.029 bài - 24 cột)*
Chứa các thuộc tính âm học cấu trúc và các đặc trưng ngữ nghĩa mở rộng do **sự đồng thuận của 3 mô hình LLM** (`LLaMA-3.3-70B-Instruct`, `Qwen2.5-7B-Instruct`, `Mistral-Nemo-12B-Instruct`):
* **Cấu trúc lời bài hát (Lyric Structure)**: Rhyme scheme (vần điệu AABB/ABAB/tự do), mật độ gieo vần nội tại, độ giàu từ vựng (1–5), tỷ lệ lặp lại, mức độ từ ngữ thô tục (profanity intensity 0–4).
* **Tính tự sự (Narrative)**: Ngôi kể chủ đạo (ngôi thứ nhất, hai, ba), có chuyển đổi góc nhìn hay không (perspective shift).
* **Tính mới mẻ (Novelty)**: Điểm đảo nghịch thể loại (Genre subversion score 0–4), tính châm biếm/hài hước (0–2), tỷ lệ đọc/nói so với hát.
* **Thuộc tính âm thanh Spotify/ReccoBeats (Độ phủ 94,2% catalog - 47.113 bài)**:
  * `danceability`: Mức độ phù hợp để khiêu vũ.
  * `energy`: Cường độ và năng lượng âm thanh.
  * `valence`: Mức độ tươi vui tích cực của bài hát.
  * `tempo`: Nhịp độ bài hát (BPM).
  * `acousticness`, `instrumentalness`, `speechiness`, `liveness`.
  * `spotify_preview_url`: Link nghe thử 30 giây mp3 chính thức.

---
