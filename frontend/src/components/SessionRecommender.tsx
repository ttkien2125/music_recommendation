import { useState } from 'react'
import { api, type Song, type Target } from '../api'
import { useAsync } from '../hooks'
import SongSearch, { SongLabel } from './SongSearch'

export const MAX_SESSION = 9

/**
 * Gợi ý thay đổi theo phiên: mỗi lần "Nghe" một bài, bài đó vào cuối phiên và gợi ý được gọi lại
 * với toàn bộ phiên (sau 1, 2, 3... bài, không đợi đủ 3 bài). Đổi `target` (dùng `key`) là phiên mới.
 */
export default function SessionRecommender({ target }: { target: Target }) {
  const [session, setSession] = useState<Song[]>([])
  const ids = session.map((s) => s.song_id)
  const full = session.length >= MAX_SESSION

  const recs = useAsync(() => api.recommend(target, ids), [JSON.stringify(target), ids.join(',')])

  const listen = (song: Song) => {
    if (full || ids.includes(song.song_id)) return
    setSession([...session, { song_id: song.song_id, track: song.track, artist: song.artist }])
  }

  return (
    <div className="recommender">
      <section className="panel">
        <div className="panel-head">
          <h2>Phiên đang nghe <span className="muted">({session.length}/{MAX_SESSION})</span></h2>
          <button className="ghost" disabled={session.length === 0} onClick={() => setSession([])}>
            Bắt đầu phiên mới
          </button>
        </div>
        {session.length === 0
          ? <p className="muted">Chưa nghe bài nào: gợi ý bên dưới là gợi ý đầu phiên.</p>
          : (
            <ol className="session-list">
              {session.map((s) => <li key={s.song_id}><SongLabel song={s} /></li>)}
            </ol>
          )}
        {full && <p className="muted">Phiên đã đủ {MAX_SESSION} bài. Bấm “Bắt đầu phiên mới” để nghe tiếp.</p>}
        <SongSearch
          placeholder="Tìm bài bất kỳ để nghe (tên bài hoặc nghệ sĩ)…"
          actionLabel="▶ Nghe"
          onPick={listen}
          disabled={full}
          isPicked={(id) => ids.includes(id)}
        />
      </section>

      <section className={`panel ${recs.loading ? 'loading' : ''}`}>
        <div className="panel-head">
          <h2>{session.length === 0 ? 'Gợi ý cho bạn' : `Gợi ý sau ${session.length} bài trong phiên`}</h2>
          {recs.loading && <span className="muted">Đang cập nhật…</span>}
        </div>
        {recs.error && <p className="error">{recs.error}</p>}
        <ol className="rec-list">
          {recs.data?.items.map((it) => (
            <li key={it.song_id} className="rec">
              <span className="rank">{it.rank}</span>
              <div className="rec-body">
                <SongLabel song={it} />
                {it.reasons[0] && <span className="reason">{it.reasons[0].text}</span>}
              </div>
              <button onClick={() => listen(it)} disabled={full}>▶ Nghe</button>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
