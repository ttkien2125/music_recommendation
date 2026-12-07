import { useEffect, useRef, useState } from 'react'
import { api, ApiError, type Mode, type RecItem, type RecResponse, type Song, type Target } from '../api'
import { useAsync } from '../hooks'
import SongSearch, { SongLabel } from './SongSearch'
import FeedbackButtons, { type Rating } from './FeedbackButtons'
import Cover from './Cover'
import { PlayIcon, PlusIcon, WaveIcon } from './Icons'
import { MIN_ROUNDS, ROUNDS, loadPilot, savePilot, useTestMode } from '../testMode'
import { usePublishPlayer } from '../player'

const MODES: { value: Mode; label: string; hint: string }[] = [
  { value: 'accurate', label: 'Chính xác', hint: '10 bài của mô hình chính' },
  { value: 'balanced', label: 'Cân bằng', hint: '7 bài của mô hình chính + 3 bài của nghệ sĩ bạn chưa biết' },
  { value: 'explore', label: 'Khám phá', hint: '2 bài của mô hình chính + 8 bài của nghệ sĩ bạn chưa biết' },
]

const slim = (s: Song): Song => ({
  song_id: s.song_id, track: s.track, artist: s.artist, catalog: s.catalog, cover: s.cover,
})

type RatingState = { action?: Rating; sending?: boolean; error?: string | null }
const rkey = (requestId: string, songId: number) => `${requestId}:${songId}`

/**
 * Mỗi lượt có 10 gợi ý (chế độ thường: + kệ 5 bài mới ở API thật; pilot: 5 chính + 2 khám phá + 3 kho mới trộn lẫn, không kệ). ▶ chỉ nghe thử, 👍/👎 chỉ chấm: danh sách giữ nguyên.
 * + đưa bài vào phiên (kèm 👍 nếu chưa chấm) và lấy 10 gợi ý mới; bài bị 👎 gửi trong `disliked` ở lần gọi sau.
 * Chế độ thử nghiệm (HANDOVER Mức 4): `mode = "pilot"` + `tester`, không hiện lý do / nhãn / công tắc; nút + chỉ
 * bấm được khi đã chấm đủ 10/10; đếm vòng, sau vòng 5 được kết thúc, xong vòng 10 thì cảm ơn.
 * Đổi `target` (dùng `key`) là phiên mới.
 */
export default function SessionRecommender({ target }: { target: Target }) {
  const test = useTestMode()
  // Buổi thử: các bài đã chọn bằng + và các bài ⊘ được lưu, tải lại trang vẫn ở đúng vòng.
  const [chosen, setChosen] = useState<Song[]>(() => loadPilot(test.tester)?.chosen ?? [])
  const [playing, setPlaying] = useState<{ song: Song; requestId?: string; token: number } | null>(null)
  const [chosenMode, setMode] = useState<Mode>('balanced')
  const [ratings, setRatings] = useState<Record<string, RatingState>>({})
  const [adding, setAdding] = useState(false)
  // 👎 không đổi danh sách ngay: chỉ gửi trong `disliked` ở lần gọi sau (ref để không gọi lại API).
  const disliked = useRef(new Set<number>(loadPilot(test.tester)?.disliked ?? []))
  const persist = () => savePilot(test.tester, { chosen, disliked: [...disliked.current] })
  const [retry, setRetry] = useState(0)
  // Ảnh bìa cho mọi bài (cả kho cũ): lấy từ Deezer qua /api/preview khi danh sách hiện ra; nghe thử dùng lại kết quả.
  const [covers, setCovers] = useState<Record<number, string | null>>({})
  const coverOf = (s: Song) => s.cover ?? covers[s.song_id] ?? undefined
  const mode: Mode = test.enabled ? test.override ?? 'pilot' : chosenMode
  // Bộ chọn ẩn đang bật: nhóm tự xem một chế độ, không ghi gì vào dữ liệu buổi thử.
  const logging = !(test.enabled && test.override)

  const ids = chosen.map((s) => s.song_id)
  const chosenSet = new Set(ids)
  const done = test.enabled && chosen.length >= ROUNDS

  const recs = useAsync<RecResponse>(done ? null : async () => {
    const body = { session: ids, disliked: [...disliked.current], mode, tester: logging ? test.tester : null }
    try {
      return await api.recommend(target, body)
    } catch (e) {
      // Server không biết mã người thử (ví dụ đổi thư mục log): xin mã mới rồi thử lại một lần.
      if (test.enabled && logging && e instanceof ApiError && e.code === 'TESTER_NOT_FOUND') {
        return api.recommend(target, { ...body, tester: await test.reRegister() })
      }
      throw e
    }
  }, [JSON.stringify(target), ids.join(','), mode, done, retry])
  useEffect(persist, [chosen]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    const want = [...(recs.data?.items ?? []), ...chosen].filter((s) => !s.cover && !(s.song_id in covers))
    for (const s of want) {
      api.preview(s.song_id).then(
        (d) => setCovers((c) => ({ ...c, [s.song_id]: d.cover ?? null })),
        () => {},                                 // server giả không có /api/preview: giữ ảnh chữ cái
      )
    }
  }, [recs.data, chosen]) // eslint-disable-line react-hooks/exhaustive-deps

  const data = recs.data
  const items = data?.items ?? []
  const shelf = data?.shelf ?? []
  const requestId = data?.request_id ?? ''
  // Chỉ tính bài server đã nhận đánh giá (không tính bài đang gửi), để + không mở trước khi lưu xong.
  const rated = items.filter((it) => {
    const r = ratings[rkey(requestId, it.song_id)]
    return r?.action && !r.sending
  }).length
  const allRated = items.length > 0 && rated === items.length
  // Tải danh sách mới lỗi: danh sách cũ còn trên màn nhưng không cho + lần nữa (tránh chọn hai bài một vòng).
  const canAdvance = !recs.loading && !recs.error && !adding && (!test.enabled || allRated)

  const rate = async (it: RecItem, action: Rating) => {
    const k = rkey(requestId, it.song_id)
    const prev = ratings[k]?.action
    setRatings((r) => ({ ...r, [k]: { action, sending: true } }))
    try {
      if (logging) {
        await api.feedback({
          request_id: requestId, song_id: it.song_id, action,
          list: it.list, tester: test.tester ?? undefined,
        })
      }
      if (action === 'dislike') disliked.current.add(it.song_id)
      else disliked.current.delete(it.song_id)
      persist()
      setRatings((r) => ({ ...r, [k]: { action } }))
      return true
    } catch (e) {
      setRatings((r) => ({ ...r, [k]: { action: prev, error: (e as Error).message } }))
      return false
    }
  }

  /** + : đưa bài vào phiên. Bài từ danh sách gợi ý thì gửi 👍 trước nếu chưa 👍. */
  const choose = async (song: Song, fromList?: RecItem) => {
    if (chosenSet.has(song.song_id) || !canAdvance) return
    setAdding(true)
    try {
      if (fromList && ratings[rkey(requestId, fromList.song_id)]?.action !== 'like') {
        if (!(await rate(fromList, 'like'))) return
      }
      disliked.current.delete(song.song_id)
      setChosen((c) => [...c, slim(song)])
    } finally {
      setAdding(false)
    }
  }
  // Hết vòng 10: cảm ơn (kết thúc buổi thử).
  useEffect(() => { if (done) test.finish() }, [done]) // eslint-disable-line react-hooks/exhaustive-deps

  const play = (song: Song, rid?: string) =>
    setPlaying((p) => ({ song: slim(song), requestId: rid, token: (p?.token ?? 0) + 1 }))

  // "Tiếp": bài kế tiếp trong danh sách chính đang hiện; bài đang phát không nằm trong đó thì từ bài số 1.
  const idx = playing ? items.findIndex((it) => it.song_id === playing.song.song_id) : -1
  const next = idx === -1 ? items[0] ?? null : items[idx + 1] ?? null
  usePublishPlayer({
    song: playing?.song ?? null, requestId: playing?.requestId, token: playing?.token ?? 0, next,
    playNext: () => { if (next) play(next, requestId) },
  })

  const lockedTitle = test.enabled && !allRated
    ? `Chấm ♥/⊘ đủ ${items.length} bài trước (đã chấm ${rated}/${items.length})`
    : 'Chọn bài này và nhận 10 gợi ý mới'
  const addButton = (song: Song, fromList?: RecItem) => (
    <button
      className="add"
      onClick={() => choose(song, fromList)}
      disabled={chosenSet.has(song.song_id) || !canAdvance}
      aria-label={`Chọn ${song.track}`}
      title={lockedTitle}
    ><PlusIcon /></button>
  )
  const translated = Object.entries(data?.translated_seeds ?? {})

  return (
    <div className="recommender">
      <div className="rec-main">
        <section className={`panel recs ${recs.loading ? 'loading' : ''}`}>
          <div className="panel-head">
            <div>
              <h2>{chosen.length === 0 ? 'Gợi ý cho bạn' : `Gợi ý sau ${chosen.length} bài đã chọn`}</h2>
              {test.enabled && (
                <p className="progress-line">
                  <strong>Vòng {Math.min(chosen.length + 1, ROUNDS)}/{ROUNDS}</strong>
                  <span className={allRated ? 'ok-text' : ''}>Đã chấm {rated}/{items.length || 10}</span>
                  {allRated && <span className="muted">Bấm + ở một bài bạn muốn nghe tiếp</span>}
                </p>
              )}
              {test.enabled && !allRated && (
                <p className="listen-hint"><PlayIcon size={11} /> Chưa biết bài? Bấm ▶ nghe thử trước khi chấm.</p>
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
            {test.enabled && chosen.length >= MIN_ROUNDS && (
              <button className="pill outline" onClick={test.finish} title="Bạn đã làm đủ số vòng tối thiểu">
                Kết thúc
              </button>
            )}
          </div>
          {translated.length > 0 && !test.enabled && (
            <p className="muted small-text translated">
              {translated.map(([name, alts]) => (
                <span key={name}>Kho 2005–2009 chưa có {name}, gợi ý dựa trên: {alts.join(', ')}. </span>
              ))}
            </p>
          )}
          {recs.error && (
            <p className="error">
              {recs.error}{' '}
              <button className="pill outline" onClick={() => setRetry((n) => n + 1)}>Thử lại</button>
            </p>
          )}
          <ol className="rec-list">
            {items.map((it, i) => {
              const r = ratings[rkey(requestId, it.song_id)]
              const reasons = test.enabled ? [] : it.reasons ?? []
              const isPlaying = playing?.song.song_id === it.song_id
              return (
                <li key={it.song_id} className={`rec ${isPlaying ? 'playing' : ''}`} onDoubleClick={() => play(it, requestId)}>
                  <span className="rank">{isPlaying ? <WaveIcon size={14} /> : i + 1}</span>
                  <Cover seed={it.artist} src={coverOf(it)} size={44} />
                  <div className="rec-body">
                    <div className="rec-title">
                      <SongLabel
                        song={it}
                        title={[`${it.track} — ${it.artist}`, ...reasons.map((x) => `• ${x.text}`)].join('\n')}
                      />
                      {!test.enabled && it.known_artist === false && <span className="badge new">Nghệ sĩ mới</span>}
                    </div>
                    {reasons[0] && <span className="reason">{reasons[0].text}</span>}
                  </div>
                  <FeedbackButtons value={r?.action} sending={r?.sending} error={r?.error} onRate={(a) => rate(it, a)} />
                  <button className="play" onClick={() => play(it, requestId)} aria-label={`Nghe thử ${it.track}`} title="Nghe thử">
                    <PlayIcon />
                  </button>
                  {addButton(it, it)}
                </li>
              )
            })}
          </ol>
        </section>

        {shelf.length > 0 && (
          <section className="panel shelf">
            <div className="panel-head">
              <h2>Bài mới phát hành</h2>
              {test.enabled && <span className="muted small-text">Chấm nếu muốn</span>}
            </div>
            <ul className="shelf-list">
              {shelf.map((it) => {
                const r = ratings[rkey(requestId, it.song_id)]
                const reason = test.enabled ? undefined : it.reasons?.[0]?.text
                return (
                  <li key={it.song_id} className={`shelf-card ${playing?.song.song_id === it.song_id ? 'playing' : ''}`}>
                    <Cover seed={it.artist} src={it.cover} size={120} className="shelf-cover" />
                    <SongLabel song={it} title={reason ? `${it.track} — ${it.artist}\n• ${reason}` : undefined} />
                    <div className="shelf-actions">
                      <FeedbackButtons value={r?.action} sending={r?.sending} error={r?.error} onRate={(a) => rate(it, a)} compact />
                      <button className="play" onClick={() => play(it, requestId)} aria-label={`Nghe thử ${it.track}`} title="Nghe thử">
                        <PlayIcon />
                      </button>
                      {addButton(it, it)}
                    </div>
                  </li>
                )
              })}
            </ul>
          </section>
        )}
      </div>

      <aside className="panel queue">
        <h2>Phiên đang nghe</h2>
        {playing
          ? (
            <div className="now-playing">
              <Cover seed={playing.song.artist} src={coverOf(playing.song)} size={64} />
              <div className="np-text">
                <span className="eyebrow accent"><WaveIcon size={12} /> Đang nghe thử</span>
                <SongLabel song={playing.song} />
              </div>
            </div>
          ) : <p className="muted">Chưa phát bài nào.</p>}

        {chosen.length > 0 && (
          <>
            <p className="eyebrow">Đã chọn ({chosen.length})</p>
            <ol className="session-list played">
              {[...chosen].reverse().map((s) => (
                <li key={s.song_id}>
                  <Cover seed={s.artist} src={coverOf(s)} size={32} />
                  <SongLabel song={s} />
                </li>
              ))}
            </ol>
          </>
        )}

        {!test.enabled && (
          <>
            <button
              className="pill outline"
              disabled={chosen.length === 0 && !playing}
              onClick={() => { setChosen([]); setPlaying(null); disliked.current.clear() }}
            >
              Bắt đầu phiên mới
            </button>
            <SongSearch
              placeholder="Tìm bài bất kỳ"
              actionLabel={<PlayIcon size={12} />}
              actionTitle="Nghe thử"
              onPick={(s) => play(s)}
              isPicked={(id) => playing?.song.song_id === id}
              pickedLabel="Đang nghe"
              extra={(s) => addButton(s)}
            />
          </>
        )}
      </aside>
    </div>
  )
}
