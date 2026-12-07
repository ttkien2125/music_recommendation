import { useState } from 'react'
import { api, type Mode, type ReasonType, type Song, type Target } from '../api'
import { useAsync } from '../hooks'
import SongSearch, { SongLabel } from './SongSearch'
import FeedbackButtons from './FeedbackButtons'
import Cover from './Cover'
import { PlayIcon, WaveIcon } from './Icons'
import { useTestMode } from '../testMode'
import { usePublishPlayer } from '../player'

export const MAX_SESSION = 9

const REASON_ICON: Record<ReasonType, string> = {
  artist: '🎤',
  session: '🎧',
  next: '⏭️',
  similar_users: '👥',
  time: '🕒',
  popular: '🔥',
}

const MODES: { value: Mode; label: string; hint: string }[] = [
  { value: 'accurate', label: 'Chính xác', hint: 'Bài bạn nhiều khả năng nghe nhất' },
  { value: 'explore', label: 'Khám phá', hint: 'Tối đa 2 bài của nghệ sĩ quen, mỗi nghệ sĩ mới 1 bài' },
]

/**
 * Gợi ý thay đổi theo phiên: mỗi lần "Nghe" một bài, bài đó vào cuối phiên và gợi ý được gọi lại
 * với toàn bộ phiên (sau 1, 2, 3... bài, không đợi đủ 3 bài). Đổi `target` (dùng `key`) là phiên mới.
 */
export default function SessionRecommender({ target }: { target: Target }) {
  const [session, setSession] = useState<Song[]>([])
  const [chosenMode, setMode] = useState<Mode>('accurate')
  const test = useTestMode()
  // Thử nghiệm: server tự trộn Chính xác và Khám phá; người thử không được biết bài từ danh sách nào.
  const mode: Mode = test.enabled ? 'interleave' : chosenMode
  const ids = session.map((s) => s.song_id)
  const full = session.length >= MAX_SESSION
  const nowPlaying = session[session.length - 1]

  const recs = useAsync(() => api.recommend(target, ids, mode), [JSON.stringify(target), ids.join(','), mode])
  const items = recs.data?.items ?? []
  const newArtists = items.filter((it) => !it.known_artist).length
  // Danh sách đang tải lại thì chưa cho "Tiếp", tránh nghe nhầm gợi ý của bài trước.
  const nextSong = !full && !recs.loading ? items[0] ?? null : null

  const listen = (song: Song) => {
    if (full || ids.includes(song.song_id)) return
    setSession([...session, { song_id: song.song_id, track: song.track, artist: song.artist }])
  }

  usePublishPlayer({
    song: nowPlaying ?? null,
    position: session.length,
    max: MAX_SESSION,
    next: nextSong,
    playNext: () => { if (nextSong) listen(nextSong) },
  })

  return (
    <div className="recommender">
      <section className={`panel recs ${recs.loading ? 'loading' : ''}`}>
        <div className="panel-head">
          <div>
            <h2>{session.length === 0 ? 'Gợi ý cho bạn' : `Gợi ý sau ${session.length} bài trong phiên`}</h2>
            {test.enabled
              ? (
                <p className="muted rec-meta">
                  Bấm 👍 nếu bạn muốn nghe bài này, 👎 nếu không.{recs.loading && ' Đang cập nhật…'}
                </p>
              ) : (
                <p className="muted rec-meta">
                  {MODES.find((m) => m.value === mode)?.hint}.{' '}
                  {items.length > 0 && <><strong>{newArtists}/{items.length}</strong> bài từ nghệ sĩ mới.</>}
                  {recs.loading && ' Đang cập nhật…'}
                </p>
              )}
          </div>
          {!test.enabled && (
            <div className="mode-switch" role="radiogroup" aria-label="Chế độ gợi ý">
              {MODES.map((m) => (
                <button
                  key={m.value}
                  role="radio"
                  aria-checked={mode === m.value}
                  className={mode === m.value ? 'active' : ''}
                  title={m.hint}
                  onClick={() => setMode(m.value)}
                >
                  {m.label}
                </button>
              ))}
            </div>
          )}
        </div>
        {recs.error && <p className="error">{recs.error}</p>}
        <ol className="rec-list">
          {items.map((it) => (
            <li key={it.song_id} className="rec" onDoubleClick={() => listen(it)}>
              <span className="rank">{it.rank}</span>
              <Cover seed={it.artist} size={44} />
              <div className="rec-body">
                <div className="rec-title">
                  <SongLabel song={it} />
                  {!test.enabled && !it.known_artist && <span className="badge new">Nghệ sĩ mới</span>}
                </div>
                {it.reasons.length > 0 && (
                  <span className="reason" title={it.reasons.map((r) => r.text).join('\n')}>
                    <span className="reason-icon">{REASON_ICON[it.reasons[0].type] ?? '•'}</span>
                    {it.reasons[0].text}
                    {it.reasons.slice(1).map((r, i) => (
                      <span key={i} className="reason-icon extra">{REASON_ICON[r.type] ?? '•'}</span>
                    ))}
                  </span>
                )}
              </div>
              <FeedbackButtons key={`${recs.data!.request_id}-${it.song_id}`} requestId={recs.data!.request_id} item={it} />
              <button className="play" onClick={() => listen(it)} disabled={full} aria-label={`Nghe ${it.track}`} title="Nghe">
                <PlayIcon />
              </button>
            </li>
          ))}
        </ol>
      </section>

      <aside className="panel queue">
        <h2>Phiên đang nghe <span className="muted">({session.length}/{MAX_SESSION})</span></h2>
        {nowPlaying
          ? (
            <div className="now-playing">
              <Cover seed={nowPlaying.artist} size={64} />
              <div className="np-text">
                <span className="eyebrow accent"><WaveIcon size={12} /> Đang nghe</span>
                <SongLabel song={nowPlaying} />
              </div>
            </div>
          ) : (
            <p className="muted">Chưa nghe bài nào: danh sách bên cạnh là gợi ý đầu phiên. Bấm ▶ để nghe một bài.</p>
          )}
        {session.length > 1 && (
          <>
            <p className="eyebrow">Đã nghe trước đó</p>
            <ol className="session-list">
              {session.slice(0, -1).reverse().map((s) => (
                <li key={s.song_id}>
                  <Cover seed={s.artist} size={32} />
                  <SongLabel song={s} />
                </li>
              ))}
            </ol>
          </>
        )}
        {full && <p className="muted">Phiên đã đủ {MAX_SESSION} bài. Bắt đầu phiên mới để nghe tiếp.</p>}
        <button className="pill outline" disabled={session.length === 0} onClick={() => setSession([])}>
          Bắt đầu phiên mới
        </button>
        <SongSearch
          placeholder="Tìm bài bất kỳ để nghe"
          actionLabel="▶ Nghe"
          onPick={listen}
          disabled={full}
          isPicked={(id) => ids.includes(id)}
        />
      </aside>
    </div>
  )
}
