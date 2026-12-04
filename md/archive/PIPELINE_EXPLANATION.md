# 🎼 Giải thích Chi tiết Pipeline & Toàn bộ Paper
### Multimodal Music Recommendation System using LLMs (Kandagatla et al., 2026)

![Multimodal Feature Extraction Pipeline](./pipeline_figure1.png)
*Hình 1: Pipeline trích xuất đặc trưng đa phương thức (Figure 1 trong Paper)*

---

## 1. Tổng quan Kiến trúc Pipeline (End-to-End Pipeline)

Hệ thống được thiết kế nhằm giải quyết điểm mù của các bộ gợi ý bài hát theo ID truyền thống bằng cách kết hợp **4 luồng thông tin đa phương thức** vào trong một không gian biểu diễn thống nhất:

```mermaid
flowchart TD
    Catalog["Top-50K Song Catalog (LastFM-1K)"]
    
    subgraph S1["1. Trích xuất Âm thanh (Audio)"]
        A_DL["Download bài hát (YouTube / yt-dlp)"]
        A_Enc["5 Audio Encoders (CLAP, MERT, MFCC, EnCodec, Music2Vec)"]
        A_Emb["Audio Embeddings (EnCodec tốt nhất)"]
    end
    
    subgraph S2["2. Trích xuất Lời nhạc (Lyrics)"]
        L_Scrape["Cào lời bài hát (Web-scraped Lyrics)"]
        L_Enc["5 Text Encoders (MiniLM, BGE-M3, MPNet, BERT, Multilingual)"]
        L_Emb["Lyrics Embeddings (MPNet tốt nhất)"]
    end
    
    subgraph S3["3. Nhạc lý Ngữ nghĩa (Metadata)"]
        M_Prompt["Prompting với Tên bài hát + Nghệ sĩ"]
        M_LLM["GPT-5 API / Consensus 3 LLMs (Few-shot với 2 Anchors)"]
        M_Attr["58 Thuộc tính MGPHot (7 Nhóm danh mục)"]
    end
    
    subgraph S4["4. Tín hiệu Hành vi (Engagement)"]
        CR["Completion Ratio c_i = d_observed / d_total"]
    end

    Catalog --> A_DL --> A_Enc --> A_Emb
    Catalog --> L_Scrape --> L_Enc --> L_Emb
    Catalog --> M_Prompt --> M_LLM --> M_Attr
    Catalog --> CR

    A_Emb --> Fusion["Multimodal Fusion (phi)\n(Concat / Weighted / Cross-Attn / FiLM)"]
    L_Emb --> Fusion
    M_Attr --> Fusion

    Fusion --> Proj["Linear Projection"]
    Proj --> ItemEmb["Multimodal Song Embedding (z_i)"]
    
    ItemEmb & CR --> Engage["Engagement-aware Item Representation (x_u,it)"]
    Engage --> Seq["Session Encoder R (SASRec / BERT4Rec / GRU4Rec)"]
    Seq --> LLM["LLM Backbone + LoRA (LLaMA-3-70B / LLaMA-2-13B / Qwen2.5)"]
    LLM --> Out["Top-K Next-Song Recommendation"]
```

---

## 2. Chi tiết 4 Luồng Trích xuất Đặc trưng (Feature Extraction Modalities)

### 🔊 1. Luồng Âm thanh (Audio Modality)
- **Tải dữ liệu:** Sử dụng `yt-dlp` tự động tìm kiếm và tải file âm thanh từ YouTube dựa trên `artist_name` và `track_name` trong catalog LastFM-1K.
- **Trích xuất đặc trưng:**
  - **Handcrafted baseline (63 chiều):** Dùng thư viện `Librosa` trích xuất 40 MFCCs (âm sắc), 2 spectral centroid (độ sáng), 14 spectral contrast, 2 spectral rolloff, 2 RMS energy, 2 zero-crossing rate, 1 tempo (BPM).
  - **Neural Audio Encoders:** CLAP (512-d), MERT (256-d), Music2Vec, và **EnCodec**.
- **Kết luận từ thực nghiệm:** **EnCodec** đạt hiệu năng gợi ý cao nhất trên toàn bộ các metric (Recall, NDCG, MRR), vượt trội so với các bộ mã hóa khác.

---

### 📝 2. Luồng Lời bài hát (Lyrics Modality)
- **Thu thập:** Cào lời bài hát từ web (LRCLIB, Genius) và đồng bộ theo danh mục Top-50k.
- **Trích xuất vector:** Sử dụng 5 mô hình Text Encoder: MiniLM, BGE-M3, MPNet, Multilingual Sentence Encoder (MultiLG), và BERT.
- **Kết luận từ thực nghiệm:** **MPNet** đạt độ chính xác xếp hạng (NDCG, MRR) cao nhất và ổn định nhất. Các mô hình như BERT hay BGE-M3 bị điểm thấp ở top đầu ($k \le 10$) do khoảng cách ngữ nghĩa chưa tối ưu cho ranking.

---

### 🧠 3. Luồng Siêu dữ liệu Nhạc lý từ LLM (Musicological Metadata)
- **Schema MGPHot (58 thuộc tính, 7 nhóm):**
  1. *Lyrics:* Angry, Sad, Happy, Humorous, Love...
  2. *Vocals:* Register (âm vực), Timbre (độ dày mỏng), Breathiness, Smoothness...
  3. *Harmony:* Minor/Major Key, Harmonic Sophistication.
  4. *Rhythm:* Tempo, Swing Feel, Syncopation, Danceability.
  5. *Instrumentation:* Trống, Guitar điện, Guitar acoustic, Piano...
  6. *Sonority:* Live recording, Acoustic, Electric.
  7. *Composition:* Focus on Vocal / Melody / Lyrics.
- **Kỹ thuật Few-shot Anchor Calibration:**
  - Dùng **Azure OpenAI GPT-5** và sự đồng thuận của 3 mô hình (`LLaMA-3.3-70B`, `Qwen2.5-7B`, `Mistral-Nemo-12B`).
  - Sử dụng **2 bài hát mốc đối cực** trong prompt để định cỡ dải điểm $0 \rightarrow 5$:
    - *"Mrs. Robinson"* (Simon & Garfunkel): Đại diện cho thể loại mộc mạc, Acoustic, Vocal nhẹ nhàng.
    - *"Master of Puppets"* (Metallica): Đại diện cho Heavy Metal, Guitar điện dồn dập, năng lượng cao.
  - Điểm sau đó chia cho 5 để chuẩn hóa liên tục về $[0, 1]$.

---

### ⏱️ 4. Luồng Hành vi Tương tác (Song Completion Ratio)
- Công thức tính:
  $$c_{u, i_t} = \frac{d_{i_t}^{\text{observed}}}{d_{i_t}^{\text{total}}} \in [0, 1]$$
- **Ý nghĩa:** Phân biệt bài hát người dùng nghe trọn vẹn ($c_i \approx 1.0$ — thể hiện sự yêu thích thực sự) với bài hát bị bỏ qua sau vài giây ($c_i < 0.2$ — skip do không thích), tránh việc mô hình đánh đồng mọi lượt click.

---

## 3. Cơ chế Dung hợp Đa phương thức & Mô hình Gợi ý (Modeling & Fusion)

### Biểu diễn bài hát đa phương thức
$$z_i = \phi(e_i^{id}, a_i, l_i, m_i)$$
Trong đó $e_i^{id}$ là ID embedding, $a_i$ là Audio, $l_i$ là Lyrics, $m_i$ là Metadata.

### 4 Chiến lược Fusion ($\phi$):
1. **Concatenation:** Nối các vector lại rồi chiếu qua tầng Linear Projection.
2. **Weighted Sum:** Mô hình tự học trọng số vô hướng cho từng modality.
3. **Cross-Attention:** Lấy $e^{id}$ làm **Query**, các vector nội dung làm **Key** và **Value** để chọn lọc đặc trưng phù hợp.
4. **FiLM (Feature-wise Linear Modulation):** Dùng vector nội dung sinh hệ số $\gamma, \beta$ để điều biến vector ID:
   $$\text{FiLM}(e^{id}) = \gamma \odot e^{id} + \beta$$

### Biểu diễn phiên nghe & LLM Backbone
- Kết hợp Completion Ratio: $x_{u, i_t} = g(z_i, c_{u, i_t})$.
- Mô hình tuần tự $R$ (SASRec / BERT4Rec / GRU4Rec) mã hóa chuỗi thành trạng thái người dùng $h_u^t$.
- Ánh xạ vào LLM Backbone (LLaMA-3-70B, LLaMA-2-13B, Qwen2.5-7B) qua **Linear Projection** theo kiến trúc **E4SRec** để sinh điểm xếp hạng toàn bộ bài hát ứng viên trong 1 lượt (Single-pass).

---

## 4. Bảng Kết quả Thực nghiệm Cốt lõi

| Mô hình & Cấu hình | Recall@5 | Recall@10 | Recall@20 | NDCG@10 | NDCG@20 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **SASRec (ID-only) [Zero-shot]** | 0.022 | 0.049 | 0.100 | 0.023 | 0.036 |
| **SASRec + Audio + Lyrics + Meta [Zero-shot]** | 0.024 | 0.053 | **0.119** | 0.025 | **0.042** |
| **BERT4Rec + Full Multimodal + CR [Zero-shot]** | **0.039** | **0.063** | **0.124** | **0.033** | **0.048** |
| **SASRec (ID-only) [Fine-tuned LLaMA-2-13B]** | 0.229 | 0.323 | 0.398 | 0.155 | 0.174 |
| **SASRec + Audio + Lyrics + Meta [Fine-tuned]** | 0.234 | 0.317 | **0.404** | 0.154 | **0.177** |
| **BERT4Rec + Full Multimodal + CR [Fine-tuned]** | **0.237** | **0.323** | **0.400** | **0.156** | **0.176** |

---

## 5. Kết luận & Bài học Rút ra (Key Insights)

1. **Hiệu quả Đa phương thức:** Bổ sung âm thanh, lời bài hát và siêu dữ liệu nhạc lý giúp vượt qua baseline ID-only lên tới **+95% Recall** và **+79% NDCG**.
2. **Fine-tuning là bắt buộc để dung hợp ổn định:** Trong chế độ Zero-shot, việc ghép đặc trưng thô dễ gây nhiễu; khi được tinh chỉnh thích nghi tham số (LoRA), mô hình học cách chắt lọc tín hiệu giữa các modal hiệu quả vượt trội.
3. **Cấu trúc dữ liệu quan trọng hơn số lượng:** Nhãn nhạc lý MGPHot (58 thuộc tính có ý nghĩa nhận thức âm nhạc rõ ràng) cho tín hiệu tốt hơn nhiều so với việc nhồi nhét hàng loạt chỉ số số học thuần túy từ Spotify API.
