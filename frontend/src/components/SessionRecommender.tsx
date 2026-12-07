import { useState } from 'react'
import { api, type Mode, type Song, type Target } from '../api'
import { useAsync } from '../hooks'
import SongSearch, { SongLabel } from './SongSearch'
import FeedbackButtons from './FeedbackButtons'
import Cover from './Cover'
import { PlayIcon, PlusIcon, WaveIcon } from './Icons'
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
 * Mỗi lượt có 10 gợi ý. ▶ chỉ phát bài (nghe thử bao nhiêu bài cũng được, danh sách giữ nguyên).
 * + là lựa chọn cuối của lượt: bài đó vào phiên và 10 gợi ý mới được tính từ các bài đã chọn.
 * Phiên không giới hạn số bài; API chỉ nhận 9 bài gần nhất, nên bài chọn trước đó được lọc khỏi gợi ý ở đây.
 * Đổi `target` (dùng `key`) là phiên mới.
 */
export default function SessionRecommender({ target }: { target: Target }) {
  const [chosen, setChosen] = useState<Song[]>([])
  const [playing, setPlaying] = useState<Song | null>(null)
  const [chosenMode, setMode] = useState<Mode>('accurate')
  const test = useTestMode()
  // Thử nghiệm: server tự trộn Chính xác và Khám phá; người thử không được biết bài từ danh sách nào.
  const mode: Mode = test.enabled ? 'interleave' : chosenMode

  const ids = chosen.map((s) => s.song_id)
  const apiIds = ids.slice(-API_SESSION)
  const chosenSet = new Set(ids)

  // Bài ra khỏi cửa sổ 9 bài có thể được gợi ý lại: xin thêm bằng số bài đó rồi lọc.
  const k = Math.min(50, K + (ids.length - apiIds.length))
  const recs = useAsync(() => api.recommend(target, apiIds, mode, k), [JSON.stringify(target), ids.join(','), mode])
  const items = (recs.data?.items ?? []).filter((it) => !chosenSet.has(it.song_id)).slice(0, K)

  const play = (song: Song) => setPlaying(slim(song))
  const choose = (song: Song) => {
    if (chosenSet.has(song.song_id)) return
    setChosen((c) => [...c, slim(song)])
  }

  // "Tiếp": bài kế tiếp trong danh sách đang hiện; bài đang phát không nằm trong danh sách thì từ bài số 1.
  const idx = playing ? items.findIndex((it) => it.song_id === playing.song_id) : -1
  const next = idx === -1 ? items[0] ?? null : items[idx + 1] ?? null
  usePublishPlayer({ song: playing, next, playNext: () => { if (next) play(next) } })

  const chooseButton = (song: Song) => (
    <button
      className="add"
      onClick={() => choose(song)}
      disabled={chosenSet.has(song.song_id) || recs.loading}
      aria-label={`Chọn ${song.track}`}
      title="Chọn bài này và nhận 10 gợi ý mới"
    ><PlusIcon /></button>
  )

  return (
    <div className="recommender">
      <section className={`panel recs ${recs.loading ? 'loading' : ''}`}>
        <div className="panel-head">
          <h2>{chosen.length === 0 ? 'Gợi ý cho bạn' : `Gợi ý sau ${chosen.length} bài đã chọn`}</h2>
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
            <li
              key={it.song_id}
              className={`rec ${playing?.song_id === it.song_id ? 'playing' : ''}`}
              onDoubleClick={() => play(it)}
            >
              <span className="rank">{playing?.song_id === it.song_id ? <WaveIcon size={14} /> : i + 1}</span>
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
              <button className="play" onClick={() => play(it)} aria-label={`Nghe ${it.track}`} title="Nghe">
                <PlayIcon />
              </button>
              {chooseButton(it)}
            </li>
          ))}
        </ol>
      </section>

      <aside className="panel queue">
        <h2>Phiên đang nghe</h2>
        {playing
          ? (
            <div className="now-playing">
              <Cover seed={playing.artist} size={64} />
              <div className="np-text">
                <span className="eyebrow accent"><WaveIcon size={12} /> Đang nghe</span>
                <SongLabel song={playing} />
              </div>
            </div>
          ) : <p className="muted">Chưa phát bài nào.</p>}

        {chosen.length > 0 && (
          <>
            <p className="eyebrow">Đã chọn</p>
            <ol className="session-list played">
              {[...chosen].reverse().map((s) => (
                <li key={s.song_id}>
                  <Cover seed={s.artist} size={32} />
                  <SongLabel song={s} />
                </li>
              ))}
            </ol>
          </>
        )}

        <button
          className="pill outline"
          disabled={chosen.length === 0 && !playing}
          onClick={() => { setChosen([]); setPlaying(null) }}
        >
          Bắt đầu phiên mới
        </button>
        <SongSearch
          placeholder="Tìm bài bất kỳ"
          actionLabel={<PlayIcon size={12} />}
          actionTitle="Nghe"
          onPick={play}
          isPicked={(id) => playing?.song_id === id}
          pickedLabel="Đang nghe"
          extra={chooseButton}
        />
      </aside>
    </div>
  )
}
