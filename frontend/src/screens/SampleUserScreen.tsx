import { useState } from 'react'
import { api, type HistoryEvent, type User } from '../api'
import { useAsync } from '../hooks'
import SessionRecommender from '../components/SessionRecommender'
import { SongLabel } from '../components/SongSearch'
import Cover, { hueOf } from '../components/Cover'

const fmtNum = (n: number) => n.toLocaleString('vi-VN')
/** `played_at` là giờ UTC không có hậu tố múi giờ: hiển thị nguyên giá trị đó. */
const fmtTime = (iso: string) => iso.replace('T', ' ').slice(0, 16)
const shortId = (id: string) => id.replace(/^user_0*/, '#')

export default function SampleUserScreen() {
  const users = useAsync(() => api.users(), [])
  const [selected, setSelected] = useState<User | null>(null)

  return (
    <div className="screen">
      <section>
        <h2 className="section-title">Chọn một user mẫu</h2>
        <p className="muted section-sub">8 người nghe thật, từ nghe ít đến nghe nhiều</p>
        {users.error && <p className="error">{users.error}</p>}
        <div className="user-grid">
          {users.data?.map((u) => (
            <button
              key={u.user_id}
              className={`user-card ${selected?.user_id === u.user_id ? 'active' : ''}`}
              onClick={() => setSelected(u)}
            >
              <Cover seed={u.user_id} label={u.top_artists[0] ?? u.user_id} size={96} round />
              <strong>{u.user_id}</strong>
              <span className="muted">{fmtNum(u.listening_events)} lượt nghe</span>
              <span className="top-artists" title={u.top_artists.join(', ')}>{u.top_artists.slice(0, 2).join(', ')}</span>
            </button>
          ))}
        </div>
      </section>

      {selected && (
        <>
          <UserHero user={selected} />
          <SessionRecommender key={selected.user_id} target={{ user_id: selected.user_id }} />
          <History userId={selected.user_id} />
        </>
      )}
    </div>
  )
}

function UserHero({ user }: { user: User }) {
  const h = hueOf(user.user_id)
  return (
    <section className="hero" style={{ background: `linear-gradient(180deg, hsl(${h} 45% 32%), transparent)` }}>
      <Cover seed={user.user_id} label={user.top_artists[0] ?? user.user_id} size={148} round className="hero-cover" />
      <div className="hero-text">
        <span className="eyebrow">Hồ sơ nghe nhạc · {shortId(user.user_id)}</span>
        <h1>{user.user_id}</h1>
        <p>
          <strong>{fmtNum(user.listening_events)}</strong> lượt nghe · <strong>{fmtNum(user.distinct_songs)}</strong> bài
          khác nhau · {user.first_played_at.slice(0, 10)} → {user.last_played_at.slice(0, 10)}
        </p>
        <div className="chips">
          <span className="muted">Hay nghe:</span>
          {user.top_artists.map((a) => <span key={a} className="chip">{a}</span>)}
        </div>
      </div>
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
      <h2>Nghe gần đây <span className="muted">· 50 lượt, giờ UTC</span></h2>
      {history.error && <p className="error">{history.error}</p>}
      <div className="history">
        {groups.map((g, i) => (
          <details key={`${g.sessionId}-${i}`} open={i === 0}>
            <summary>
              Phiên {fmtTime(g.events[g.events.length - 1].played_at)} <span className="muted">· {g.events.length} bài</span>
            </summary>
            <ul>
              {g.events.map((e) => (
                <li key={`${e.song_id}-${e.played_at}`} className="song-row">
                  <Cover seed={e.artist} size={36} />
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
