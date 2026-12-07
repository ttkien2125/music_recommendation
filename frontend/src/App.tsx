import { useState } from 'react'
import { api } from './api'
import { useAsync } from './hooks'
import SampleUserScreen from './screens/SampleUserScreen'
import NewUserScreen from './screens/NewUserScreen'
import { TestModeProvider, useTestMode } from './testMode'
import { UserIcon, UserPlusIcon, WaveIcon } from './components/Icons'
import PlayerBar from './components/PlayerBar'
import { PlayerProvider, PlayerScreen } from './player'

type Tab = 'sample' | 'new'

export default function App() {
  return <TestModeProvider><PlayerProvider><Shell /></PlayerProvider></TestModeProvider>
}

function Shell() {
  const test = useTestMode()
  const [tab, setTab] = useState<Tab>('new')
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
        <div className="brand">
          <span className="brand-mark">
            <WaveIcon />
            <span className={`status-dot ${status.cls}`} role="status" aria-label={status.label} title={status.label} />
          </span>
          <strong>Sóng Nhạc</strong>
        </div>
        <nav className="tabs">
          <button className={tab === 'new' ? 'active' : ''} onClick={() => setTab('new')}>
            <UserPlusIcon /> User mới
          </button>
          <button className={tab === 'sample' ? 'active' : ''} onClick={() => setTab('sample')}>
            <UserIcon /> User mẫu
          </button>
        </nav>
        <div className="sidebar-foot">
          <div className="backend">
            {test.enabled && (
              <span className="badge test">
                Thử nghiệm · {test.tester}{' '}
                <button className="link" onClick={test.newTester} title="Máy dùng chung: cấp mã mới cho người tiếp theo">
                  người thử mới
                </button>
              </span>
            )}
          </div>
        </div>
      </aside>

      {/* Giữ cả hai màn trong DOM để chuyển tab không mất phiên đang nghe. */}
      <main className="content" hidden={tab !== 'new'}><PlayerScreen id="new"><NewUserScreen /></PlayerScreen></main>
      <main className="content" hidden={tab !== 'sample'}><PlayerScreen id="sample"><SampleUserScreen /></PlayerScreen></main>
      <PlayerBar screen={tab} />
    </div>
  )
}
