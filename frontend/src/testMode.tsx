import { createContext, useContext, useState, type ReactNode } from 'react'

/**
 * Chế độ thử nghiệm online (HANDOVER Mức 3), bật bằng `?test=1`: gán mã người thử tự động, gợi ý dùng
 * mode = "interleave", và ẩn mọi thứ cho biết bài đến từ danh sách nào (công tắc chế độ, nhãn
 * "Nghệ sĩ mới", trường `list`).
 *
 * Mã người thử:
 * - `?test=1&tester=nguoi-thu-05` dùng đúng mã đó (khi nhóm phát đường dẫn có đánh số);
 * - nếu không, mỗi trình duyệt được một mã ngẫu nhiên, lưu ở localStorage: tải lại trang hay mở tab mới
 *   vẫn là cùng một người thử;
 * - máy dùng chung: nút 🔄 (Người thử mới) cấp mã mới và bắt đầu lại từ đầu.
 */
interface TestMode {
  enabled: boolean
  tester: string | null
  newTester: () => void
}

const TestModeContext = createContext<TestMode>({ enabled: false, tester: null, newTester: () => {} })
export const useTestMode = () => useContext(TestModeContext)

const CODE_KEY = 'recsys-demo-tester'
const STARTED_KEY = 'recsys-demo-tester-started'
const params = new URLSearchParams(window.location.search)
const enabled = params.get('test') === '1'
const fromUrl = params.get('tester')?.trim() || null

// Không có 0/o, 1/l/i để đọc mã cho nhau không nhầm. 31^5 ≈ 28 triệu mã: 20 người thử gần như không thể trùng.
const ALPHABET = 'abcdefghjkmnpqrstuvwxyz23456789'

/** crypto.getRandomValues chạy cả trên http://192.168.x.x (randomUUID chỉ chạy trên HTTPS / localhost). */
function makeCode(): string {
  const bytes = new Uint8Array(5)
  crypto.getRandomValues(bytes)
  return 'nguoi-thu-' + Array.from(bytes, (b) => ALPHABET[b % ALPHABET.length]).join('')
}

function initialCode(): string | null {
  if (!enabled) return null
  const code = fromUrl ?? localStorage.getItem(CODE_KEY) ?? makeCode()
  localStorage.setItem(CODE_KEY, code)
  return code
}

export function TestModeProvider({ children }: { children: ReactNode }) {
  const [tester, setTester] = useState<string | null>(initialCode)
  // Đã bấm "Bắt đầu" với mã này chưa (tải lại trang thì không hiện lại màn chào).
  const [started, setStarted] = useState(() => tester !== null && localStorage.getItem(STARTED_KEY) === tester)

  const start = () => {
    if (tester) localStorage.setItem(STARTED_KEY, tester)
    setStarted(true)
  }
  const newTester = () => {
    const code = makeCode()
    localStorage.setItem(CODE_KEY, code)
    localStorage.removeItem(STARTED_KEY)
    setTester(code)
    setStarted(false)
    // Bỏ ?tester=... khỏi địa chỉ để tải lại trang không quay về mã cũ.
    if (fromUrl) window.history.replaceState(null, '', `${window.location.pathname}?test=1`)
  }

  if (enabled && tester && !started) return <TesterWelcome code={tester} onStart={start} />
  return <TestModeContext.Provider value={{ enabled, tester, newTester }}>{children}</TestModeContext.Provider>
}

function TesterWelcome({ code, onStart }: { code: string; onStart: () => void }) {
  return (
    <div className="tester-prompt">
      <div className="panel">
        <h2>Thử nghiệm gợi ý bài hát</h2>
        <p>Cảm ơn bạn đã tham gia!</p>
        <p className="muted">Mã người thử của bạn</p>
        <p className="tester-code">{code}</p>
        <p className="muted">
          Chọn vài nghệ sĩ hoặc bài hát bạn thích, nghe vài bài, và bấm 👍 nếu bạn muốn nghe bài được gợi ý,
          👎 nếu không. Cố gắng đánh giá ít nhất 10 bài.
        </p>
        <button className="pill primary" autoFocus onClick={onStart}>Bắt đầu</button>
      </div>
    </div>
  )
}
