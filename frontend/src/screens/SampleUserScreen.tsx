import { useState } from 'react'
import { api, type HistoryEvent, type User } from '../api'
import { useAsync } from '../hooks'
import SessionRecommender from '../components/SessionRecommender'
import { SongLabel } from '../components/SongSearch'

const fmtNum = (n: number) => n.toLocaleString('vi-VN')
/** `played_at` là giờ UTC không có hậu tố múi giờ: hiển thị nguyên giá trị đó. */
const fmtTime = (iso: string) => iso.replace('T', ' ').slice(0, 16)

export default function SampleUserScreen() {
  const users = useAsync(() => api.users(), [])
  const [selected, setSelected] = useState<User | null>(null)

  return (
    <div className="screen">
      <section className="panel">
        <h2>Chọn một user mẫu</h2>
        {users.error && <p className="error">{users.error}</p>}
        <div className="user-grid">
          {users.data?.map((u) => (
            <button
              key={u.user_id}
              className={`user-card ${selected?.user_id === u.user_id ? 'active' : ''}`}
              onClick={() => setSelected(u)}
            >
              <strong>{u.user_id}</strong>
              <span className="muted">{fmtNum(u.listening_events)} lượt nghe · {fmtNum(u.distinct_songs)} bài</span>
              <span className="top-artists" title={u.top_artists.join(', ')}>{u.top_artists.join(' · ')}</span>
            </button>
          ))}
        </div>
      </section>

      {selected && (
        <div className="two-col">
          <div>
            <UserSummary user={selected} />
            <History userId={selected.user_id} />
          </div>
          <SessionRecommender key={selected.user_id} target={{ user_id: selected.user_id }} />
        </div>
      )}
    </div>
  )
}

function UserSummary({ user }: { user: User }) {
  return (
    <section className="panel">
      <h2>{user.user_id}</h2>
      <p>
        <strong>{fmtNum(user.listening_events)}</strong> lượt nghe, <strong>{fmtNum(user.distinct_songs)}</strong> bài
        khác nhau, từ {user.first_played_at.slice(0, 10)} đến {user.last_played_at.slice(0, 10)}.
      </p>
      <p className="muted">Nghệ sĩ hay nghe nhất:</p>
      <div className="chips">{user.top_artists.map((a) => <span key={a} className="chip">{a}</span>)}</div>
    </section>
  )
}

/** Gom các lượt nghe liền nhau cùng `session_id` (lịch sử mới nhất đứng đầu). */
function groupBySession(events: HistoryEvent[]) {
  const groups: { sessionId: number; events: HistoryEvent[] }[] = []
  for (const e of events) {
    const last = groups[groups.length - 1]
    if (last && last.sessionId === e.session_id) last.events.push(e)
    else groups.push({ sessionId: e.session_id, events: [e] })
  }
  return groups
}

function History({ userId }: { userId: string }) {
  const history = useAsync(() => api.history(userId, 50), [userId])
  const groups = history.data ? groupBySession(history.data) : []

  return (
    <section className="panel">
      <h2>Lịch sử nghe gần đây <span className="muted">(50 lượt, giờ UTC)</span></h2>
      {history.error && <p className="error">{history.error}</p>}
      <div className="history">
        {groups.map((g, i) => (
          <details key={`${g.sessionId}-${i}`} open={i === 0}>
            <summary>
              Phiên {fmtTime(g.events[g.events.length - 1].played_at)} · {g.events.length} bài
            </summary>
            <ul>
              {g.events.map((e) => (
                <li key={`${e.song_id}-${e.played_at}`} className="song-row">
                  <SongLabel song={e} />
                  <span className="muted time">{fmtTime(e.played_at).slice(11)}</span>
                </li>
              ))}
            </ul>
          </details>
        ))}
      </div>
    </section>
  )
}
