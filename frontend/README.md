# App demo — gợi ý bài hát mới

React + TypeScript + Vite. Gọi API theo hợp đồng [docs/app/API.md](../docs/app/API.md).

## Chạy

Cần Node.js 20+ và Python 3.9+. Mở hai terminal tại thư mục gốc của repo:

```
python scripts/app/mock_server.py          # server giả, cổng 8000 (máy demo: API thật, xem API.md)
```

```
cd frontend
npm install
npm run dev                                # http://localhost:5173
```

Vite chuyển `/api/*` sang `http://127.0.0.1:8000`. API ở cổng khác:
`API_TARGET=http://127.0.0.1:8001 npm run dev` (PowerShell: `$env:API_TARGET="http://127.0.0.1:8001"; npm run dev`).

Nhãn góc phải cho biết đang dùng **Dữ liệu giả** (server giả) hay **Mô hình thật**.

## Thư viện dùng lại (cho chương 8 báo cáo)

| Thư viện | Vai trò | Giấy phép |
|---|---|---|
| React 19, React DOM | Giao diện | MIT |
| Vite 8, @vitejs/plugin-react | Dev server, build | MIT |
| TypeScript | Kiểm tra kiểu | Apache-2.0 |
