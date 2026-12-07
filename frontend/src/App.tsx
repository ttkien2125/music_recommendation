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

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark"><WaveIcon /></span>
          <div>
            <strong>Sóng Nhạc</strong>
            <span>Gợi ý bài hát mới · Nhóm 3</span>
          </div>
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
            {health.error && <span className="badge bad" title={health.error}>API chưa chạy</span>}
            {health.data?.backend === 'mock' && <span className="badge warn">Dữ liệu giả</span>}
            {health.data?.backend === 'model' && <span className="badge ok">Mô hình thật</span>}
          </div>
          <p>Dữ liệu: log nghe nhạc LastFM-1K, 814 người, 2005–2009</p>
        </div>
      </aside>

      {/* Giữ cả hai màn trong DOM để chuyển tab không mất phiên đang nghe. */}
      <main className="content" hidden={tab !== 'new'}><PlayerScreen id="new"><NewUserScreen /></PlayerScreen></main>
      <main className="content" hidden={tab !== 'sample'}><PlayerScreen id="sample"><SampleUserScreen /></PlayerScreen></main>
      <PlayerBar screen={tab} />
    </div>
  )
}
