import { useState } from 'react'
import { api } from './api'
import { useAsync } from './hooks'
import SampleUserScreen from './screens/SampleUserScreen'
import NewUserScreen from './screens/NewUserScreen'
import { TestModeProvider, useTestMode } from './testMode'

type Tab = 'sample' | 'new'

export default function App() {
  return <TestModeProvider><Shell /></TestModeProvider>
}

function Shell() {
  const test = useTestMode()
  const [tab, setTab] = useState<Tab>('sample')
  const health = useAsync(() => api.health(), [])

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <h1>Gợi ý bài hát mới</h1>
          <p className="muted">IT4613 Hệ gợi ý · Nhóm 3 · LastFM-1K (2005–2009)</p>
        </div>
        <nav className="tabs">
          <button className={tab === 'sample' ? 'active' : ''} onClick={() => setTab('sample')}>User mẫu</button>
          <button className={tab === 'new' ? 'active' : ''} onClick={() => setTab('new')}>User mới</button>
        </nav>
        <div className="backend">
          {test.enabled && (
            <span className="badge test">
              Thử nghiệm · {test.tester}{' '}
              <button className="link" onClick={test.changeTester}>đổi</button>
            </span>
          )}
          {health.error && <span className="badge bad" title={health.error}>API chưa chạy</span>}
          {health.data?.backend === 'mock' && <span className="badge warn">Dữ liệu giả</span>}
          {health.data?.backend === 'model' && <span className="badge ok">Mô hình thật</span>}
        </div>
      </header>

      {/* Giữ cả hai màn trong DOM để chuyển tab không mất phiên đang nghe. */}
      <main hidden={tab !== 'sample'}><SampleUserScreen /></main>
      <main hidden={tab !== 'new'}><NewUserScreen /></main>
    </div>
  )
}
