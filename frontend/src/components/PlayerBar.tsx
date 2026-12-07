import { useEffect, useRef, useState, type CSSProperties, type MouseEvent } from 'react'
import { api, youtubeUrl, type ListenEvent, type Preview } from '../api'
import { usePlayerSource } from '../player'
import { useTestMode } from '../testMode'
import Cover from './Cover'
import { NextIcon, PauseIcon, PlayIcon, PrevIcon, VolumeIcon } from './Icons'

const fmt = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`
const VOLUME_KEY = 'recsys-demo-volume'

type PreviewState = { key: string; status: 'loading' | 'ready' | 'none'; data: Preview | null; retried: boolean }

/** Một lần nghe một bài: cộng dồn số giây thật sự phát (không tính tua), để gửi `end` cho /api/listen. */
interface Listen { song_id: number; request_id?: string; seconds: number; last: number | null; open: boolean; sentPlay: boolean }

/**
 * Phát đoạn nghe thử 30 giây (Deezer) của bài đang chọn. Bấm ▶ ở bài khác thì chuyển bài; hết đoạn thì dừng
 * (không tự phát bài kế tiếp, để số giây nghe phản ánh việc người dùng chủ động nghe). Ở chế độ thử nghiệm ghi
 * /api/listen: `play` khi bắt đầu phát, `end` kèm số giây đã nghe khi dừng, hết đoạn, chuyển bài hoặc đóng trang.
 */
export default function PlayerBar({ screen }: { screen: string }) {
  const src = usePlayerSource(screen)
  const song = src?.song ?? null
  const test = useTestMode()
  const testRef = useRef(test)
  testRef.current = test

  const audio = useRef<HTMLAudioElement>(null)
  const rec = useRef<Listen | null>(null)
  const [preview, setPreview] = useState<PreviewState | null>(null)
  const [playing, setPlaying] = useState(false)
  const [time, setTime] = useState({ cur: 0, dur: 30 })
  const [volume, setVolume] = useState(() => Number(localStorage.getItem(VOLUME_KEY) ?? 70))
  const [muted, setMuted] = useState(false)

  const send = (ev: Omit<ListenEvent, 'tester'>, beacon = false) => {
    const { enabled, tester, override } = testRef.current
    if (!enabled || !tester || override) return      // bộ chọn ẩn đang bật: không ghi
    const body = { ...ev, tester }
    if (beacon) api.listenBeacon(body)
    else api.listen(body).catch(() => {})
  }
  const closeListen = (beacon = false) => {
    const r = rec.current
    if (!r || !r.open) return
    r.open = false
    send({ song_id: r.song_id, event: 'end', seconds: Math.round(r.seconds * 10) / 10, request_id: r.request_id }, beacon)
  }

  const key = song ? `${song.song_id}:${src?.requestId ?? ''}:${src?.token ?? 0}` : ''

  const load = (k: string, songId: number, retried: boolean) => {
    setPreview({ key: k, status: 'loading', data: null, retried })
    api.preview(songId).then(
      (data) => setPreview((p) => (p?.key === k ? { key: k, status: data.preview_url ? 'ready' : 'none', data, retried } : p)),
      () => setPreview((p) => (p?.key === k ? { key: k, status: 'none', data: null, retried } : p)),
    )
  }

  // Bài mới (bấm ▶, Tiếp, hoặc đổi màn): kết thúc lượt nghe cũ, xin link nghe thử mới.
  useEffect(() => {
    closeListen()
    setPlaying(false)
    setTime({ cur: 0, dur: 30 })
    rec.current = song
      ? { song_id: song.song_id, request_id: src?.requestId, seconds: 0, last: null, open: false, sentPlay: false }
      : null
    if (song) load(key, song.song_id, false)
    else setPreview(null)
  }, [key]) // eslint-disable-line react-hooks/exhaustive-deps

  // Đóng trang giữa chừng: vẫn gửi `end`.
  useEffect(() => {
    const onHide = () => closeListen(true)
    window.addEventListener('pagehide', onHide)
    // Gỡ thanh phát (bấm "Kết thúc", xong vòng 10): cũng gửi `end` cho lượt nghe đang mở.
    return () => { window.removeEventListener('pagehide', onHide); closeListen() }
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { localStorage.setItem(VOLUME_KEY, String(volume)) }, [volume])
  useEffect(() => { if (audio.current) audio.current.volume = (muted ? 0 : volume) / 100 }, [volume, muted, preview])

  const onPlay = () => {
    setPlaying(true)
    const r = rec.current
    if (!r) return
    r.open = true
    r.last = audio.current?.currentTime ?? 0
    if (!r.sentPlay) {
      r.sentPlay = true
      send({ song_id: r.song_id, event: 'play', request_id: r.request_id })
    }
  }
  const onStop = () => {
    setPlaying(false)
    closeListen()
  }
  const onTime = () => {
    const a = audio.current
    const r = rec.current
    if (!a) return
    if (r && r.last !== null && !a.paused) {
      const d = a.currentTime - r.last
      if (d > 0 && d < 2) r.seconds += d
    }
    if (r) r.last = a.currentTime
    setTime({ cur: a.currentTime, dur: Number.isFinite(a.duration) ? a.duration : 30 })
  }
  const onError = () => {
    // Link Deezer hết hạn sau khoảng 15 phút: xin lại một lần.
    if (song && preview && !preview.retried) load(key, song.song_id, true)
    else setPreview((p) => (p ? { ...p, status: 'none' } : p))
  }

  const toggle = () => {
    const a = audio.current
    if (!a) return
    if (a.paused) a.play().catch(() => setPlaying(false))
    else a.pause()
  }
  const restart = () => {
    const a = audio.current
    if (!a) return
    a.currentTime = 0
    if (rec.current) rec.current.last = 0
    a.play().catch(() => setPlaying(false))
  }
  const seek = (e: MouseEvent<HTMLDivElement>) => {
    const a = audio.current
    if (!a || preview?.status !== 'ready') return
    const r = e.currentTarget.getBoundingClientRect()
    a.currentTime = ((e.clientX - r.left) / r.width) * time.dur
    if (rec.current) rec.current.last = a.currentTime
  }

  const ready = preview?.status === 'ready' && preview.key === key
  const effVolume = muted ? 0 : volume
  const pct = ready && time.dur ? (time.cur / time.dur) * 100 : 0
  // Buổi thử ẩn ảnh bìa (chỉ bài kho mới có, lộ nguồn bài), kể cả ảnh Deezer trả kèm nghe thử.
  const cover = test.enabled ? undefined : song?.cover ?? preview?.data?.cover

  return (
    <footer className="player" aria-label="Thanh phát nhạc">
      {ready && (
        <audio
          ref={audio}
          src={preview.data!.preview_url!}
          autoPlay
          onPlay={onPlay}
          onPause={onStop}
          onEnded={onStop}
          onTimeUpdate={onTime}
          onLoadedMetadata={onTime}
          onSeeked={() => { if (rec.current && audio.current) rec.current.last = audio.current.currentTime }}
          onError={onError}
        />
      )}
      <div className="player-song">
        {song
          ? (
            <>
              <Cover seed={song.artist} src={cover} size={56} />
              <span className="song-label" title={`${song.track} — ${song.artist}`}>
                <span className="track">{song.track}</span>
                <span className="artist">{song.artist}</span>
              </span>
            </>
          ) : <span className="muted">Chưa phát bài nào. Bấm ▶ ở một bài để nghe thử.</span>}
      </div>

      <div className="player-center">
        <div className="player-controls">
          <button className="ctrl" disabled={!ready} onClick={restart} aria-label="Phát lại từ đầu" title="Phát lại từ đầu">
            <PrevIcon />
          </button>
          <button
            className="ctrl main"
            disabled={!ready}
            onClick={toggle}
            aria-label={playing ? 'Tạm dừng' : 'Phát'}
            title={playing ? 'Tạm dừng' : 'Phát'}
          >{playing ? <PauseIcon /> : <PlayIcon />}</button>
          <button
            className="ctrl"
            disabled={!src?.next}
            onClick={() => src?.playNext()}
            aria-label="Bài tiếp theo"
            title={src?.next ? `Tiếp: ${src.next.track} — ${src.next.artist}` : 'Chưa có bài tiếp theo'}
          ><NextIcon /></button>
        </div>
        {song && preview?.status === 'none'
          ? (
            <div className="player-note">
              Bài này không có đoạn nghe thử.{' '}
              <a href={preview.data?.youtube_url ?? youtubeUrl(song)} target="_blank" rel="noreferrer">Mở YouTube</a>
            </div>
          ) : (
            <div className="player-progress">
              <span className="time">{fmt(ready ? time.cur : 0)}</span>
              <div className={`bar ${ready ? '' : 'disabled'}`} onClick={seek} role="slider" aria-label="Tiến trình"
                aria-valuemin={0} aria-valuemax={Math.round(time.dur)} aria-valuenow={Math.round(time.cur)}>
                <div className="bar-fill" style={{ width: `${pct}%` }} />
                <div className="bar-knob" style={{ left: `${pct}%` }} />
              </div>
              <span className="time">{preview?.status === 'loading' ? '…' : fmt(ready ? time.dur : 0)}</span>
            </div>
          )}
      </div>

      <div className="player-right">
        {ready && <span className="attribution">{preview.data?.attribution ?? 'Nghe thử: Deezer'}</span>}
        <button
          className="ctrl"
          onClick={() => setMuted(!muted)}
          aria-label={muted ? 'Bật tiếng' : 'Tắt tiếng'}
          title={muted ? 'Bật tiếng' : 'Tắt tiếng'}
        ><VolumeIcon level={effVolume === 0 ? 0 : effVolume < 50 ? 1 : 2} /></button>
        <input
          className="volume"
          type="range"
          min={0}
          max={100}
          value={effVolume}
          onChange={(e) => { setVolume(Number(e.target.value)); setMuted(false) }}
          aria-label="Âm lượng"
          title="Âm lượng"
          style={{ '--fill': `${effVolume}%` } as CSSProperties}
        />
      </div>
    </footer>
  )
}
