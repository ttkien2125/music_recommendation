# App demo — gợi ý bài hát mới

React + TypeScript + Vite. Gọi API theo hợp đồng [docs/app/API.md](../docs/app/API.md).

## Chạy

Cần Node.js 20+ và Python 3.9+. Luôn bật API trước, rồi mới bật app. Mở hai terminal tại thư mục gốc của repo.

**Terminal 1: API** (chọn một)

```
python scripts/app/mock_server.py                  # server giả: chỉ cần Python, dữ liệu gợi ý là luật đơn giản
.venv\Scripts\python -m scripts.app.api_server     # API thật: chỉ chạy được trên máy demo (cần bộ dữ liệu,
                                                   # .venv, cache/app_model.pkl; xem docs/app/API.md)
```

Cả hai nghe ở cổng 8000. Kiểm tra: `http://localhost:8000/api/health`.

**Terminal 2: app**

```
cd frontend
npm install                                        # lần đầu, hoặc khi package.json đổi
npm run dev                                        # http://localhost:5173
```

Chấm tròn ở góc logo cho biết trạng thái API (rê chuột để xem chi tiết): **vàng** = server giả, **xanh** = mô hình
thật, **đỏ** (nhấp nháy) = không kết nối được API.

App gọi `/api/...` trên chính cổng của nó; Vite chuyển tiếp sang `http://127.0.0.1:8000`, nên không cần cấu hình
CORS hay địa chỉ API trong code. API ở cổng khác:

```
API_TARGET=http://127.0.0.1:8001 npm run dev                     # bash / WSL
$env:API_TARGET="http://127.0.0.1:8001"; npm run dev            # PowerShell
```

### Các đường dẫn

| Địa chỉ | Dùng khi |
|---|---|
| `http://localhost:5173/` | Demo: chọn nghệ sĩ (bước 1) rồi bài hát (bước 2), nhận 10 gợi ý kèm lý do; ▶ nghe thử 30 giây (Deezer), 👍/👎 chỉ chấm, + đưa bài vào phiên và nhận 10 gợi ý mới; công tắc Chính xác / Cân bằng (mặc định) / Khám phá; kệ "Bài mới phát hành" (API thật) |
| `http://localhost:5173/?test=1` | Buổi thử A/B (HANDOVER Mức 3–4): app gọi `/api/register` lấy mã ẩn danh `tester_NN` (lưu localStorage), gợi ý `mode = "pilot"`; bắt buộc 3 nghệ sĩ + 3 bài; ẩn lý do, nhãn, công tắc; + chỉ bấm được khi đã chấm đủ 10/10; "Vòng x/10", sau vòng 5 có nút Kết thúc; ghi `/api/listen` (play / end + số giây) |

Server giả không có kho mới, kệ, nghe thử và `/api/listen`: ▶ khi đó hiện link YouTube. Buổi thử thật dùng API thật.

Phản hồi 👍 / 👎 được server ghi lại: server giả vào `docs/app/feedback_mock.jsonl`, API thật vào
`md/results/online_feedback.jsonl` (phân tích: `python -m scripts.app.interleave_report`).

### Bản build (hôm demo)

`npm run dev` đủ cho demo. Nếu muốn chạy bản đã tối ưu (tải nhanh hơn, không phụ thuộc chế độ dev):

```
npm run build                                      # kiểm tra kiểu + build vào frontend/dist/
npm run preview                                    # http://localhost:4173, vẫn chuyển /api sang cổng 8000
```

`dist/` chỉ là file tĩnh nhưng luôn gọi `/api` cùng địa chỉ, nên hãy phục vụ nó bằng `npm run preview` (đã có
chuyển tiếp). Nếu dùng server tĩnh khác, phải cấu hình chuyển `/api` sang API, hoặc build với
`VITE_API_BASE=http://localhost:8000/api npm run build` (API cho phép CORS mọi nguồn).

### Cho người thử dùng máy của họ

Mặc định app chỉ mở được trên chính laptop. Để 10–20 bạn thử trên điện thoại / laptop riêng (cùng Wi-Fi):

```
npm run dev -- --host                              # hoặc: npm run preview -- --host
```

Vite in ra địa chỉ `Network: http://192.168.x.x:5173/`; gửi cho người thử dạng `http://192.168.x.x:5173/?test=1`.
Chỉ cổng của app cần cho phép qua tường lửa: máy người thử chỉ gọi app, app tự chuyển `/api` sang API ngay trên
laptop, nên không cần mở cổng 8000. Windows có thể
hỏi quyền tường lửa cho Node.js lần đầu: chọn cho phép mạng riêng (Private). Mạng trường thường chặn các máy nhìn
thấy nhau; khi đó dùng điểm phát Wi-Fi từ điện thoại.

Người thử ở xa: `npm run build && npm run preview`, rồi `cloudflared tunnel --url http://localhost:4173`, gửi
`https://<địa chỉ in ra>/?test=1` (`vite.config.ts` đã cho phép `*.trycloudflare.com`; xem HANDOVER Mức 4).

### Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Chấm **đỏ** ở logo, mọi khối báo lỗi kết nối | Bật terminal 1 trước; kiểm tra `http://localhost:8000/api/health` |
| `Port 5173 is in use` | Vite tự chọn cổng kế tiếp; xem địa chỉ nó in ra, hoặc `npm run dev -- --port 5174` |
| Cổng 8000 bị chiếm | Chạy API với `--port 8001` và app với `API_TARGET` như trên |
| 👍 / 👎 hiện ô vuông | Máy thiếu font emoji; dùng Chrome / Edge trên Windows |

## Thư viện dùng lại (cho chương 8 báo cáo)

| Thư viện | Vai trò | Giấy phép |
|---|---|---|
| React 19, React DOM | Giao diện | MIT |
| Vite 8, @vitejs/plugin-react | Dev server, build | MIT |
| TypeScript | Kiểm tra kiểu | Apache-2.0 |
