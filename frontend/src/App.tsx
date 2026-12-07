import { useRef, useState } from 'react'
import { api, type Mode } from './api'
import { useAsync } from './hooks'
import NewUserScreen from './screens/NewUserScreen'
import { TestModeProvider, useTestMode } from './testMode'
import { MusicIcon, WaveIcon } from './components/Icons'
import PlayerBar from './components/PlayerBar'
import { PlayerProvider, PlayerScreen } from './player'

export default function App() {
  return <TestModeProvider><PlayerProvider><Shell /></PlayerProvider></TestModeProvider>
}

const OVERRIDES: { value: Exclude<Mode, 'pilot'> | ''; label: string }[] = [
  { value: '', label: 'Tự động (A/B)' },
  { value: 'accurate', label: 'Chính xác 10 + 0' },
  { value: 'balanced', label: 'Cân bằng 7 + 3' },
  { value: 'explore', label: 'Khám phá 2 + 8' },
]

function Shell() {
  const test = useTestMode()
  // Bộ chọn chế độ ẩn (chỉ nhóm biết): bấm 5 lần liên tiếp vào chữ "Sóng Nhạc" để hiện / ẩn.
  const [unlocked, setUnlocked] = useState(false)
  const clicks = useRef<number[]>([])
  const onBrandClick = () => {
    if (!test.enabled) return
    const now = Date.now()
    clicks.current = [...clicks.current.filter((t) => now - t < 2000), now]
    if (clicks.current.length >= 5) {
      clicks.current = []
      setUnlocked((u) => !u)
    }
  }
  const health = useAsync(() => api.health(), [])
  // Chấm trạng thái trên logo: vàng = server giả, xanh = mô hình thật, đỏ = không kết nối được API.
  const status = health.error
    ? { cls: 'bad', label: `Không kết nối được API: ${health.error}` }
    : health.data?.backend === 'model'
      ? { cls: 'ok', label: 'Đang dùng mô hình thật' }
      : health.data?.backend === 'mock'
        ? { cls: 'warn', label: 'Đang dùng dữ liệu giả (server giả)' }
        : { cls: 'pending', label: 'Đang kiểm tra API…' }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand" onClick={onBrandClick}>
          <span className="brand-mark">
            <WaveIcon />
            <span className={`status-dot ${status.cls}`} role="status" aria-label={status.label} title={status.label} />
          </span>
          <strong>Sóng Nhạc</strong>
        </div>
        <nav className="tabs">
          <button className="active" aria-current="page">
            <MusicIcon /> Gợi ý theo gu của bạn
          </button>
        </nav>
        {test.enabled && (
          <div className="sidebar-foot">
            <div className="tester-chip">
              <span className="eyebrow">Mã của bạn</span>
              <span className="tester-row">
                <code title={test.tester ?? ''}>{test.tester}</code>
                <button
                  className="emoji-link"
                  onClick={() => {
                    if (confirm('Cấp mã mới cho người thử tiếp theo? Chỉ dùng khi nhiều người thử chung một máy.')) {
                      test.newTester()
                    }
                  }}
                  aria-label="Người thử mới"
                  title="Người thử mới: cấp mã mới cho người tiếp theo (máy dùng chung)"
                >🔄</button>
              </span>
            </div>
            {(unlocked || test.override) && (
              <label className="secret-mode" title="Chỉ nhóm dùng. Khác 'Tự động' thì không ghi gì cho buổi thử.">
                <select
                  value={test.override ?? ''}
                  onChange={(e) => test.setOverride((e.target.value || null) as typeof test.override)}
                  aria-label="Chế độ (chỉ nhóm)"
                >
                  {OVERRIDES.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
              </label>
            )}
          </div>
        )}
      </aside>

      <main className="content"><PlayerScreen id="taste"><NewUserScreen /></PlayerScreen></main>
      <PlayerBar screen="taste" />
    </div>
  )
}
