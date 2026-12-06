import { createContext, useContext, useState, type FormEvent, type ReactNode } from 'react'

/**
 * Chế độ thử nghiệm online (HANDOVER Mức 3), bật bằng `?test=1`: hỏi mã người thử, gợi ý dùng
 * mode = "interleave", và ẩn mọi thứ cho biết bài đến từ danh sách nào (công tắc chế độ, nhãn
 * "Nghệ sĩ mới", trường `list`).
 */
interface TestMode {
  enabled: boolean
  tester: string | null
  changeTester: () => void
}

const TestModeContext = createContext<TestMode>({ enabled: false, tester: null, changeTester: () => {} })
export const useTestMode = () => useContext(TestModeContext)

const STORAGE_KEY = 'recsys-demo-tester'
const enabled = new URLSearchParams(window.location.search).get('test') === '1'

export function TestModeProvider({ children }: { children: ReactNode }) {
  // sessionStorage: tải lại trang không phải nhập lại, đóng tab thì người sau phải nhập mã của mình.
  const [tester, setTester] = useState<string | null>(() => (enabled ? sessionStorage.getItem(STORAGE_KEY) : null))

  const save = (code: string) => {
    sessionStorage.setItem(STORAGE_KEY, code)
    setTester(code)
  }
  const changeTester = () => {
    sessionStorage.removeItem(STORAGE_KEY)
    setTester(null)
  }

  if (enabled && !tester) return <TesterPrompt onSubmit={save} />
  return <TestModeContext.Provider value={{ enabled, tester, changeTester }}>{children}</TestModeContext.Provider>
}

function TesterPrompt({ onSubmit }: { onSubmit: (code: string) => void }) {
  const [code, setCode] = useState('')
  const clean = code.trim()
  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (clean) onSubmit(clean)
  }
  return (
    <div className="tester-prompt">
      <form className="panel" onSubmit={submit}>
        <h2>Thử nghiệm gợi ý bài hát</h2>
        <p>Cảm ơn bạn đã tham gia! Nhập mã người thử mà nhóm đưa cho bạn.</p>
        <input autoFocus value={code} placeholder="ví dụ: nguoi-thu-03" onChange={(e) => setCode(e.target.value)} />
        <p className="muted">
          Sau đó chọn một user mẫu hoặc điền form user mới, nghe vài bài, và bấm 👍 nếu bạn muốn nghe bài được gợi ý,
          👎 nếu không.
        </p>
        <button type="submit" disabled={!clean}>Bắt đầu</button>
      </form>
    </div>
  )
}
