import { useState } from 'react'
import { api, type Song } from '../api'
import { useAsync, useDebounced } from '../hooks'

interface Props {
  placeholder: string
  actionLabel: string
  onPick: (song: Song) => void
  disabled?: boolean
  /** Bài đã chọn hoặc đã nghe: nút bị mờ. */
  isPicked?: (songId: number) => boolean
}

export default function SongSearch({ placeholder, actionLabel, onPick, disabled, isPicked }: Props) {
  const [q, setQ] = useState('')
  const dq = useDebounced(q.trim())
  const res = useAsync(dq ? () => api.songs(dq, 8) : null, [dq])

  return (
    <div className="search">
      <input type="search" value={q} placeholder={placeholder} onChange={(e) => setQ(e.target.value)} />
      {dq && (
        <ul className="search-results">
          {res.error && <li className="error">{res.error}</li>}
          {res.data?.length === 0 && <li className="muted">Không tìm thấy bài nào</li>}
          {res.data?.map((s) => {
            const picked = isPicked?.(s.song_id) ?? false
            return (
              <li key={s.song_id} className="song-row">
                <SongLabel song={s} />
                <button className="small" disabled={disabled || picked} onClick={() => onPick(s)}>
                  {picked ? 'Đã chọn' : actionLabel}
                </button>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

export function SongLabel({ song }: { song: Song }) {
  return (
    <span className="song-label" title={`${song.track} — ${song.artist}`}>
      <span className="track">{song.track}</span>
      <span className="artist">{song.artist}</span>
    </span>
  )
}
