import { createContext, useCallback, useContext, useRef, useState, type ReactNode } from 'react'
import { api, type Artist, type Mode, type Seeds, type Song, type SurveyItem } from './api'

/**
 * Chế độ thử nghiệm online (HANDOVER Mức 3–4), bật bằng `?test=1`. Mọi người thử mở cùng một link.
 *
 * Mã người thử: khi bấm "Bắt đầu" lần đầu, app gọi `POST /api/register` với `{}`, nhận mã ẩn danh (`tester_07`) và lưu ở localStorage;
 * tải lại trang hay mở tab mới vẫn là cùng người thử. Server gán nhóm A/B (Cân bằng / Khám phá) lúc đăng ký và không
 * trả nhóm về app; mọi `/api/recommend` dùng `mode = "pilot"` kèm `tester`.
 * Máy dùng chung: nút 🔄 (Người thử mới) xin mã mới và bắt đầu lại từ đầu.
 */
interface TestMode {
  enabled: boolean
  tester: string | null
  /** Người thử đã bấm "Kết thúc" hoặc xong 10 vòng. */
  finished: boolean
  finish: () => void
  newTester: () => void
  /** Server không biết mã này (`TESTER_NOT_FOUND`, ví dụ đổi thư mục log): xin mã mới, trả về mã đó. */
  reRegister: () => Promise<string>
  /**
   * Chế độ chọn tay (bộ chọn ẩn, chỉ nhóm biết: bấm 5 lần vào chữ "Sóng Nhạc"). Khác null thì app dùng chế độ này
   * thay cho `pilot` và **không ghi gì cho buổi thử**: không gửi `tester`, đánh giá, sự kiện nghe.
   */
  override: Exclude<Mode, 'pilot'> | null
  setOverride: (m: Exclude<Mode, 'pilot'> | null) => void
}

const TestModeContext = createContext<TestMode>({
  enabled: false, tester: null, finished: false, finish: () => {}, newTester: () => {},
  reRegister: () => Promise.reject(new Error('Không ở chế độ thử nghiệm')),
  override: null, setOverride: () => {},
})
export const useTestMode = () => useContext(TestModeContext)

export const ROUNDS = 10        // mục tiêu số vòng
export const MIN_ROUNDS = 5     // sau vòng này được bấm "Kết thúc"

const CODE_KEY = 'recsys-tester'
const STARTED_KEY = 'recsys-tester-started'
const DONE_KEY = 'recsys-tester-done'
const SURVEY_KEY = 'recsys-tester-survey'     // mã người thử đã gửi (hoặc bỏ qua) phiếu hài lòng
const OVERRIDE_KEY = 'recsys-mode-override'
const PILOT_KEY = 'recsys-pilot-state'

/** Trạng thái buổi thử lưu trong trình duyệt, để tải lại trang không mất lựa chọn và các vòng đã làm. */
export interface PilotState {
  tester: string
  artists?: Artist[]
  songs?: Song[]
  seeds?: Seeds
  chosen?: Song[]
  disliked?: number[]
}
export function loadPilot(tester: string | null): PilotState | null {
  if (!enabled || !tester) return null
  try {
    const s = JSON.parse(localStorage.getItem(PILOT_KEY) ?? 'null') as PilotState | null
    return s?.tester === tester ? s : null
  } catch {
    return null
  }
}
export function savePilot(tester: string | null, patch: Omit<PilotState, 'tester'>) {
  if (!enabled || !tester) return
  localStorage.setItem(PILOT_KEY, JSON.stringify({ ...(loadPilot(tester) ?? {}), ...patch, tester }))
}
const enabled = new URLSearchParams(window.location.search).get('test') === '1'

export function TestModeProvider({ children }: { children: ReactNode }) {
  const [tester, setTester] = useState<string | null>(() => (enabled ? localStorage.getItem(CODE_KEY) : null))
  const [error, setError] = useState<string | null>(null)
  // Đã bấm "Bắt đầu" / đã xong với mã này chưa (tải lại trang thì không hiện lại màn chào).
  const [started, setStarted] = useState(() => tester !== null && localStorage.getItem(STARTED_KEY) === tester)
  const [finished, setFinished] = useState(() => tester !== null && localStorage.getItem(DONE_KEY) === tester)
  const [surveyed, setSurveyed] = useState(() => tester !== null && localStorage.getItem(SURVEY_KEY) === tester)
  const pending = useRef<Promise<string> | null>(null)
  const [override, setOverrideState] = useState<TestMode['override']>(
    () => (localStorage.getItem(OVERRIDE_KEY) as TestMode['override']) || null)
  const setOverride = (m: TestMode['override']) => {
    if (m) localStorage.setItem(OVERRIDE_KEY, m)
    else localStorage.removeItem(OVERRIDE_KEY)
    setOverrideState(m)
  }

  const register = useCallback(() => {
    // Gọi một lần dù StrictMode chạy effect hai lần hoặc nhiều yêu cầu cùng gặp TESTER_NOT_FOUND.
    pending.current ??= api.register().then(
      ({ tester: code }) => {
        localStorage.setItem(CODE_KEY, code)
        // Xin mã mới giữa buổi (TESTER_NOT_FOUND): giữ trạng thái "đã bắt đầu" và lựa chọn cho mã mới.
        if (localStorage.getItem(STARTED_KEY)) localStorage.setItem(STARTED_KEY, code)
        const old = (() => { try { return JSON.parse(localStorage.getItem(PILOT_KEY) ?? 'null') } catch { return null } })()
        if (old) localStorage.setItem(PILOT_KEY, JSON.stringify({ ...old, tester: code }))
        setTester(code)
        setError(null)
        return code
      },
    ).catch((e: Error) => {
      setError(e.message)
      throw e
    }).finally(() => { pending.current = null })
    return pending.current
  }, [])

  // Chỉ đăng ký khi bấm "Bắt đầu": mở link rồi bỏ đi thì server không ghi người thử nào và không tốn một suất
  // trong cặp chia nhóm A/B.
  const [busy, setBusy] = useState(false)
  const start = async () => {
    setBusy(true)
    try {
      const code = tester ?? await register()
      localStorage.setItem(STARTED_KEY, code)
      setStarted(true)
    } catch {
      // lỗi đã hiện trên màn chào; bấm "Bắt đầu" lại để thử lại
    } finally {
      setBusy(false)
    }
  }
  const finish = () => {
    if (tester) localStorage.setItem(DONE_KEY, tester)
    setFinished(true)
  }
  const newTester = () => {
    for (const k of [CODE_KEY, STARTED_KEY, DONE_KEY, SURVEY_KEY, PILOT_KEY]) localStorage.removeItem(k)
    setOverride(null)            // máy dùng chung: người thử sau luôn được ghi
    setTester(null)
    setStarted(false)
    setFinished(false)
    setSurveyed(false)
  }
  const surveyDone = () => {
    if (tester) localStorage.setItem(SURVEY_KEY, tester)
    setSurveyed(true)
  }

  if (enabled && finished && tester && !surveyed) return <Survey code={tester} onDone={surveyDone} />
  if (enabled && finished) return <ThankYou code={tester} onNewTester={newTester} />
  if (enabled && (!tester || !started)) {
    return <TesterWelcome code={tester} error={error} busy={busy} onStart={start} />
  }
  return (
    <TestModeContext.Provider value={{ enabled, tester, finished, finish, newTester, reRegister: register, override, setOverride }}>
      {children}
    </TestModeContext.Provider>
  )
}

function TesterWelcome({ code, error, busy, onStart }: {
  code: string | null; error: string | null; busy: boolean; onStart: () => void
}) {
  return (
    <div className="tester-prompt">
      <div className="panel">
        <h2>Thử nghiệm gợi ý bài hát</h2>
        <p>Cảm ơn bạn đã tham gia! App không thu thông tin cá nhân.</p>
        {code && (
          <>
            <p className="muted">Mã người thử của bạn</p>
            <p className="tester-code">{code}</p>
          </>
        )}
        {error && <p className="error">{error} — bấm "Bắt đầu" để thử lại.</p>}
        <ol className="steps">
          <li>Chọn <strong>3 nghệ sĩ</strong> và <strong>3 bài hát</strong> bạn thích. Nếu có, nên chọn ít nhất
            <strong> 1 nghệ sĩ đã nổi tiếng trước 2010</strong> mà bạn thật sự thích: một phần gợi ý lấy từ kho nhạc
            2005–2009.</li>
          <li>Mỗi vòng có 10 gợi ý: bấm ♥ (thích) hoặc ⊘ (không thích) cho <strong>đủ 10 bài</strong>. Bài chưa biết thì bấm ▶ nghe thử.</li>
          <li>Bấm <strong>+</strong> ở một bài bạn muốn nghe tiếp: bài vào phiên và bạn nhận 10 gợi ý mới.</li>
          <li>Cố gắng làm <strong>{ROUNDS} vòng</strong>, ít nhất {MIN_ROUNDS}.</li>
        </ol>
        <p className="muted small-text">Dùng một trình duyệt, không mở tab ẩn danh (trình duyệt khác là người thử mới).</p>
        <button className="pill primary" autoFocus disabled={busy} onClick={onStart}>{busy ? "Đang bắt đầu…" : "Bắt đầu"}</button>
      </div>
    </div>
  )
}

/** 4 câu ResQue rút gọn (Pu, Chen & Hu 2011), thang đồng ý 1–5; mục M7 của báo cáo 5.13. */
const QUESTIONS: { key: SurveyItem; text: string }[] = [
  { key: 'satisfaction', text: 'Nhìn chung, tôi hài lòng với các bài được gợi ý.' },
  { key: 'accuracy', text: 'Các bài được gợi ý hợp với gu nhạc của tôi.' },
  { key: 'discovery', text: 'Tôi tìm được bài hát hoặc nghệ sĩ mới mà tôi thích.' },
  { key: 'intention', text: 'Tôi muốn dùng một ứng dụng gợi ý như thế này để tìm nhạc.' },
]

function Survey({ code, onDone }: { code: string; onDone: () => void }) {
  const [answers, setAnswers] = useState<Partial<Record<SurveyItem, number>>>({})
  const [comment, setComment] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const complete = QUESTIONS.every((q) => answers[q.key])
  const send = async (skipped: boolean) => {
    setBusy(true)
    setError(null)
    try {
      await api.survey(skipped ? { tester: code, skipped: true }
        : { tester: code, answers: answers as Record<SurveyItem, number>, comment: comment.trim() || undefined })
      onDone()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="tester-prompt">
      <div className="panel survey">
        <h2>Bạn thấy các gợi ý thế nào?</h2>
        <p className="muted">4 câu, mất khoảng 30 giây. 1 = hoàn toàn không đồng ý, 5 = hoàn toàn đồng ý.</p>
        {QUESTIONS.map((q, i) => (
          <fieldset key={q.key} className="likert">
            <legend>{i + 1}. {q.text}</legend>
            <div className="likert-scale" role="radiogroup" aria-label={q.text}>
              {[1, 2, 3, 4, 5].map((v) => (
                <button key={v} type="button" role="radio" aria-checked={answers[q.key] === v}
                  className={answers[q.key] === v ? 'likert-btn on' : 'likert-btn'}
                  onClick={() => setAnswers((a) => ({ ...a, [q.key]: v }))}>{v}</button>
              ))}
            </div>
          </fieldset>
        ))}
        <label className="likert">
          <span>Góp ý thêm (không bắt buộc)</span>
          <textarea rows={3} maxLength={1000} value={comment} onChange={(e) => setComment(e.target.value)} />
        </label>
        {error && <p className="error">{error} — thử gửi lại.</p>}
        <button className="pill primary" disabled={!complete || busy} onClick={() => send(false)}>
          {busy ? 'Đang gửi…' : complete ? 'Gửi' : 'Trả lời đủ 4 câu để gửi'}
        </button>
        <button className="link-btn muted" disabled={busy} onClick={() => send(true)}>Bỏ qua</button>
      </div>
    </div>
  )
}

function ThankYou({ code, onNewTester }: { code: string | null; onNewTester: () => void }) {
  return (
    <div className="tester-prompt">
      <div className="panel">
        <h2>Cảm ơn bạn!</h2>
        <p>Bạn đã hoàn thành buổi thử. Đánh giá của bạn đã được ghi lại.</p>
        {code && <p className="muted">Mã người thử: <code>{code}</code></p>}
        <button className="pill outline" onClick={onNewTester} title="Chỉ dùng khi nhiều người thử chung một máy">
          Người thử tiếp theo (máy dùng chung)
        </button>
      </div>
    </div>
  )
}
