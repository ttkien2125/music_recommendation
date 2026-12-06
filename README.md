# Gợi ý bài hát mới từ lịch sử nghe nhạc — IT4613 Hệ gợi ý, nhóm 3

Gợi ý bài hát **người dùng chưa từng nghe**, dựa trên log nghe nhạc LastFM-1K (bộ MMMR-Data-LLM:
814 user, 4,21 triệu lượt nghe, 2005–2009). Mô hình lai gồm Implicit ALS, ưa thích nghệ sĩ theo ngữ cảnh,
độ mới, giờ nghe, ItemKNN theo phiên và Markov chuyển tiếp. Đánh giá theo 3 kịch bản: A đầu phiên, B giữa phiên,
C tái hiện protocol của bài báo gốc arXiv:2606.00125.

Báo cáo đầy đủ: [md/REPORT.md](md/REPORT.md) (bản HTML: `md/REPORT.html`).

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `scripts/bench/` | Dữ liệu, chia theo thời gian, truy vấn, mô hình, bộ chấm lai, đánh giá |
| `scripts/run_experiments.py` | Chạy các bước thí nghiệm (Bước 5–7) |
| `scripts/tests/` | Test tự động: chống rò rỉ tương lai, đúng định nghĩa đáp án, khớp ALS gốc |
| `scripts/*_statistics.py`, `*_report.py`, `build_report.py` | Thống kê dữ liệu và sinh báo cáo từ `md/results/*.json` |
| `scripts/app/` | API thật và server giả cho app demo, script sinh dữ liệu giả, phân tích thử nghiệm online |
| `frontend/` | Giao diện app demo (React + Vite): [frontend/README.md](frontend/README.md) |
| `docs/app/` | Bàn giao app demo: [HANDOVER.md](docs/app/HANDOVER.md), [API.md](docs/app/API.md), dữ liệu giả |
| `md/results/` | Kết quả thí nghiệm (JSON) và biểu đồ |
| `tasks/` | Kế hoạch, việc cần làm, lịch sử quyết định |
| `music_scraper.py` | Công cụ thu thập metadata YouTube Music (thử nghiệm ban đầu) |

## Chạy lại

Bộ dữ liệu không có trong repo. Đặt nó tại
`dataset/MMMR-Data-LLM/MMMR-Data-LLM/Completion Ratio/user_sessions_with_completion.csv`.

```
python -m venv .venv
.venv\Scripts\pip install -r requirements-benchmark.txt
.venv\Scripts\python -m scripts.bench.data              # tạo cache/dataset.pkl
.venv\Scripts\python -m pytest scripts/tests -q
.venv\Scripts\python -m scripts.run_experiments step5
.venv\Scripts\python -m scripts.run_experiments step6 A B C
.venv\Scripts\python -m scripts.run_experiments step7_tune A B C
.venv\Scripts\python -m scripts.build_report
```

`step7_test` chấm tập test và chỉ được chạy một lần; kết quả đã có trong `md/results/step7_test_*.json`.

Đánh giá bổ sung theo bài giảng L8 (báo cáo chương 2.4, 5.12–5.13, 6.4–6.10):

```
.venv\Scripts\python -m scripts.l8_eval ab c data        # metric L8 + bias (test: chạy lại mô hình đã chốt, chỉ đo)
.venv\Scripts\python -m scripts.session_curve            # gợi ý theo số bài đã nghe trong phiên (validation)
.venv\Scripts\python -m scripts.session_curve sens       # có cần tham số riêng theo độ dài phiên không
.venv\Scripts\python -m scripts.explore_curve            # đánh đổi của chế độ khám phá (validation)
.venv\Scripts\python -m scripts.app.interleave_report    # phân tích thử nghiệm online (sau khi có phản hồi)
```

API cho app demo (hợp đồng: [docs/app/API.md](docs/app/API.md)):

```
.venv\Scripts\python -m scripts.app.recommender         # học mô hình cho app một lần (~30 giây)
.venv\Scripts\python -m scripts.app.check_equivalence   # kiểm tra: điểm trùng bộ chấm benchmark (validation)
.venv\Scripts\python -m scripts.app.api_server          # API thật: http://localhost:8000/api/health
python scripts/app/mock_server.py                       # server giả, chỉ cần Python
```

Giao diện app demo (cần Node.js 20+; bật một trong hai API ở trên trước). Chi tiết, chế độ thử nghiệm `?test=1`,
bản build và cách cho người thử truy cập từ máy khác: [frontend/README.md](frontend/README.md).

```
cd frontend
npm install
npm run dev                                             # http://localhost:5173
```
