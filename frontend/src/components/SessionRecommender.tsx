import { useState } from 'react'
import { api, type Mode, type Song, type Target } from '../api'
import { useAsync } from '../hooks'
import SongSearch, { SongLabel } from './SongSearch'
import FeedbackButtons from './FeedbackButtons'
import Cover from './Cover'
import { CloseIcon, PlayIcon, PlusIcon, WaveIcon } from './Icons'
import { useTestMode } from '../testMode'
import { usePublishPlayer } from '../player'

/** API nhận tối đa 9 bài trong phiên (mô hình được chọn tham số cho phiên 0–9 bài): gửi 9 bài gần nhất. */
const API_SESSION = 9
const K = 10

const MODES: { value: Mode; label: string; hint: string }[] = [
  { value: 'accurate', label: 'Chính xác', hint: 'Bài bạn nhiều khả năng nghe nhất' },
  { value: 'explore', label: 'Khám phá', hint: 'Tối đa 2 bài của nghệ sĩ quen, mỗi nghệ sĩ mới 1 bài' },
]

const slim = (s: Song): Song => ({ song_id: s.song_id, track: s.track, artist: s.artist })

/**
 * Gợi ý thay đổi theo phiên: bấm ▶ thì bài đó được phát và vào phiên, gợi ý được gọi lại ngay (sau 1, 2, 3...
 * bài). Bấm + thì bài vào hàng chờ, chưa tính vào phiên cho đến khi được phát. Phiên không giới hạn số bài;
 * API chỉ nhận 9 bài gần nhất, nên bài nghe trước đó được lọc khỏi gợi ý ở đây.
 * Đổi `target` (dùng `key`) là phiên mới.
 */
export default function SessionRecommender({ target }: { target: Target }) {
  const [session, setSession] = useState<Song[]>([])
  const [queue, setQueue] = useState<Song[]>([])
  const [chosenMode, setMode] = useState<Mode>('accurate')
  const test = useTestMode()
  // Thử nghiệm: server tự trộn Chính xác và Khám phá; người thử không được biết bài từ danh sách nào.
  const mode: Mode = test.enabled ? 'interleave' : chosenMode

  const ids = session.map((s) => s.song_id)
  const apiIds = ids.slice(-API_SESSION)
  const played = new Set(ids)
  const nowPlaying = session.length ? session[session.length - 1] : null

  // Bài ra khỏi cửa sổ 9 bài có thể được gợi ý lại: xin thêm bằng số bài đó rồi lọc.
  const k = Math.min(50, K + (ids.length - apiIds.length))
  const recs = useAsync(() => api.recommend(target, apiIds, mode, k), [JSON.stringify(target), ids.join(','), mode])
  const items = (recs.data?.items ?? []).filter((it) => !played.has(it.song_id)).slice(0, K)

  const play = (song: Song) => {
    if (nowPlaying?.song_id === song.song_id) return
    setQueue((q) => q.filter((x) => x.song_id !== song.song_id))
    setSession((s) => [...s, slim(song)])
  }
  const inQueue = (id: number) => queue.some((q) => q.song_id === id)
  const enqueue = (song: Song) => {
    if (inQueue(song.song_id) || nowPlaying?.song_id === song.song_id) return
    setQueue((q) => [...q, slim(song)])
  }
  const unqueue = (id: number) => setQueue((q) => q.filter((x) => x.song_id !== id))

  // "Tiếp": đầu hàng chờ, nếu trống thì gợi ý số 1 (chờ danh sách tải xong để không phát gợi ý cũ).
  const topRec = recs.loading ? null : items[0] ?? null
  const next = queue[0] ?? topRec
  usePublishPlayer({
    song: nowPlaying,
    next,
    nextFrom: queue[0] ? 'queue' : topRec ? 'recommendation' : null,
    playNext: () => { if (next) play(next) },
  })

  const addButton = (song: Song) => {
    const queued = inQueue(song.song_id)
    return (
      <button
        className="add"
        onClick={() => enqueue(song)}
        disabled={queued || nowPlaying?.song_id === song.song_id}
        aria-label={`Thêm ${song.track} vào hàng chờ`}
        title={queued ? 'Đã có trong hàng chờ' : 'Thêm vào hàng chờ'}
      ><PlusIcon /></button>
    )
  }

  return (
    <div className="recommender">
      <section className={`panel recs ${recs.loading ? 'loading' : ''}`}>
        <div className="panel-head">
          <h2>{session.length === 0 ? 'Gợi ý cho bạn' : `Gợi ý sau ${session.length} bài trong phiên`}</h2>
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
          {items.map((it, i) => (
            <li key={it.song_id} className="rec" onDoubleClick={() => play(it)}>
              <span className="rank">{i + 1}</span>
              <Cover seed={it.artist} size={44} />
              <div className="rec-body">
                <div className="rec-title">
                  {/* Lý do gợi ý: xem khi rê chuột vào tên bài. */}
                  <SongLabel
                    song={it}
                    title={[`${it.track} — ${it.artist}`, ...it.reasons.map((r) => `• ${r.text}`)].join('\n')}
                  />
                  {!test.enabled && !it.known_artist && <span className="badge new">Nghệ sĩ mới</span>}
                </div>
              </div>
              <FeedbackButtons key={`${recs.data!.request_id}-${it.song_id}`} requestId={recs.data!.request_id} item={it} />
              <button className="play" onClick={() => play(it)} aria-label={`Nghe ${it.track}`} title="Nghe ngay">
                <PlayIcon />
              </button>
              {addButton(it)}
            </li>
          ))}
        </ol>
      </section>

      <aside className="panel queue">
        <h2>Phiên đang nghe</h2>
        {nowPlaying
          ? (
            <div className="now-playing">
              <Cover seed={nowPlaying.artist} size={64} />
              <div className="np-text">
                <span className="eyebrow accent"><WaveIcon size={12} /> Đang nghe</span>
                <SongLabel song={nowPlaying} />
              </div>
            </div>
          ) : <p className="muted">Chưa phát bài nào.</p>}

        {queue.length > 0 && (
          <>
            <p className="eyebrow">Tiếp theo</p>
            <ol className="session-list up-next">
              {queue.map((s) => (
                <li key={s.song_id}>
                  <Cover seed={s.artist} size={32} />
                  <SongLabel song={s} />
                  <button className="mini" onClick={() => play(s)} aria-label={`Nghe ${s.track}`} title="Nghe ngay">
                    <PlayIcon size={12} />
                  </button>
                  <button className="mini" onClick={() => unqueue(s.song_id)} aria-label={`Bỏ ${s.track} khỏi hàng chờ`} title="Bỏ khỏi hàng chờ">
                    <CloseIcon />
                  </button>
                </li>
              ))}
            </ol>
          </>
        )}

        {session.length > 1 && (
          <>
            <p className="eyebrow">Đã nghe</p>
            <ol className="session-list played">
              {session.slice(0, -1).map((s, i) => ({ s, i })).reverse().map(({ s, i }) => (
                <li key={`${s.song_id}-${i}`}>
                  <Cover seed={s.artist} size={32} />
                  <SongLabel song={s} />
                </li>
              ))}
            </ol>
          </>
        )}

        <button
          className="pill outline"
          disabled={session.length === 0 && queue.length === 0}
          onClick={() => { setSession([]); setQueue([]) }}
        >
          Bắt đầu phiên mới
        </button>
        <SongSearch
          placeholder="Tìm bài bất kỳ để nghe"
          actionLabel={<PlayIcon size={12} />}
          actionTitle="Nghe ngay"
          onPick={play}
          isPicked={(id) => nowPlaying?.song_id === id}
          pickedLabel="Đang nghe"
          extra={addButton}
        />
      </aside>
    </div>
  )
}
