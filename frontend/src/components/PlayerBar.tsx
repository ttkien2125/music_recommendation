import { useEffect, useState, type CSSProperties, type MouseEvent } from 'react'
import { usePlayerSource } from '../player'
import Cover from './Cover'
import { NextIcon, PauseIcon, PlayIcon, PrevIcon, VolumeIcon } from './Icons'

/** Độ dài giả nhưng cố định cho mỗi bài: 2:30–4:30. */
const durationOf = (songId: number) => 150 + (Math.imul(songId, 2654435761) >>> 0) % 121
const fmt = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`
const VOLUME_KEY = 'recsys-demo-volume'

export default function PlayerBar({ screen }: { screen: string }) {
  const src = usePlayerSource(screen)
  const song = src?.song ?? null
  const duration = song ? durationOf(song.song_id) : 0

  const [playing, setPlaying] = useState(false)
  // Tiến trình gắn với bài: đổi bài thì tiến trình về 0 ngay trong lần vẽ đầu tiên. Nếu reset bằng effect, kiểm tra
  // "hết bài" bên dưới còn thấy thời gian của bài trước và có thể bỏ qua luôn bài mới.
  const [prog, setProg] = useState<{ id: number; t: number } | null>(null)
  const elapsed = song && prog?.id === song.song_id ? prog.t : 0
  const setElapsed = (t: number) => { if (song) setProg({ id: song.song_id, t }) }
  const [volume, setVolume] = useState(() => Number(localStorage.getItem(VOLUME_KEY) ?? 70))
  const [muted, setMuted] = useState(false)

  // Bài mới (bấm Nghe, Tiếp, hoặc đổi màn) thì phát từ đầu.
  useEffect(() => {
    setPlaying(song !== null)
  }, [song?.song_id]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!playing || !song) return
    const id = song.song_id
    const t = setInterval(() => setProg((p) => ({ id, t: Math.min((p?.id === id ? p.t : 0) + 1, duration) })), 1000)
    return () => clearInterval(t)
  }, [playing, song, duration])

  // Hết bài: phát bài kế tiếp trong danh sách gợi ý (nghe thử không đổi danh sách); hết danh sách thì dừng.
  useEffect(() => {
    if (!song || elapsed < duration) return
    if (src?.next) src.playNext()
    else setPlaying(false)
  }, [elapsed, duration, song, src])

  useEffect(() => { localStorage.setItem(VOLUME_KEY, String(volume)) }, [volume])

  const seek = (e: MouseEvent<HTMLDivElement>) => {
    if (!song) return
    const r = e.currentTarget.getBoundingClientRect()
    setElapsed(Math.round(((e.clientX - r.left) / r.width) * duration))
  }

  const effVolume = muted ? 0 : volume
  const pct = duration ? (elapsed / duration) * 100 : 0

  return (
    <footer className="player" aria-label="Thanh phát nhạc">
      <div className="player-song">
        {song
          ? (
            <>
              <Cover seed={song.artist} size={56} />
              <span className="song-label" title={`${song.track} — ${song.artist}`}>
                <span className="track">{song.track}</span>
                <span className="artist">{song.artist}</span>
              </span>
            </>
          ) : <span className="muted">Chưa phát bài nào. Bấm ▶ ở một bài gợi ý để nghe.</span>}
      </div>

      <div className="player-center">
        <div className="player-controls">
          <button
            className="ctrl"
            disabled={!song}
            onClick={() => { setElapsed(0); setPlaying(true) }}
            aria-label="Phát lại từ đầu"
            title="Phát lại từ đầu"
          ><PrevIcon /></button>
          <button
            className="ctrl main"
            disabled={!song}
            onClick={() => {
              if (elapsed >= duration) setElapsed(0)
              setPlaying(!playing)
            }}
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
        <div className="player-progress">
          <span className="time">{fmt(elapsed)}</span>
          <div className={`bar ${song ? '' : 'disabled'}`} onClick={seek} role="slider" aria-label="Tiến trình"
            aria-valuemin={0} aria-valuemax={duration} aria-valuenow={elapsed}>
            <div className="bar-fill" style={{ width: `${pct}%` }} />
            <div className="bar-knob" style={{ left: `${pct}%` }} />
          </div>
          <span className="time">{song ? fmt(duration) : '0:00'}</span>
        </div>
      </div>

      <div className="player-right">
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
          title="Âm lượng (mô phỏng: dữ liệu không có file nhạc)"
          style={{ '--fill': `${effVolume}%` } as CSSProperties}
        />
      </div>
    </footer>
  )
}
