import { useState, type ReactNode } from 'react'
import { api, type Song } from '../api'
import { useAsync, useDebounced } from '../hooks'
import Cover from './Cover'
import { SearchIcon } from './Icons'

interface Props {
  placeholder: string
  /** Nút chính của mỗi kết quả (ví dụ "+ Chọn" trong form, hoặc nút phát). */
  actionLabel: ReactNode
  actionTitle?: string
  onPick: (song: Song) => void
  /** Bài đã chọn / đã nghe: nút chính bị mờ. */
  isPicked?: (songId: number) => boolean
  pickedLabel?: ReactNode
  /** Nút phụ bên phải nút chính, ví dụ "+" thêm vào hàng chờ. */
  extra?: (song: Song) => ReactNode
}

export default function SongSearch({ placeholder, actionLabel, actionTitle, onPick, isPicked, pickedLabel = 'Đã chọn', extra }: Props) {
  const [q, setQ] = useState('')
  const dq = useDebounced(q.trim())
  const res = useAsync(dq ? () => api.songs(dq, 8) : null, [dq])

  return (
    <div className="search">
      <label className="search-box">
        <SearchIcon />
        <input type="search" value={q} placeholder={placeholder} onChange={(e) => setQ(e.target.value)} />
      </label>
      {dq && (
        <ul className="search-results">
          {res.error && <li className="error">{res.error}</li>}
          {res.data?.length === 0 && <li className="muted">Không tìm thấy bài nào</li>}
          {res.data?.map((s) => {
            const picked = isPicked?.(s.song_id) ?? false
            return (
              <li key={s.song_id} className="song-row">
                <Cover seed={s.artist} src={s.cover} size={36} />
                <SongLabel song={s} />
                <button className="pill small" disabled={picked} onClick={() => onPick(s)} title={actionTitle}>
                  {picked ? pickedLabel : actionLabel}
                </button>
                {extra?.(s)}
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

/** Tên bài + nghệ sĩ. Bài kho mới (API thật) có nhãn nhỏ "mới", trừ khi `showCatalog = false` (ví dụ trên kệ). */
export function SongLabel({ song, title, showCatalog = true }: { song: Song; title?: string; showCatalog?: boolean }) {
  return (
    <span className="song-label" title={title ?? `${song.track} — ${song.artist}`}>
      <span className="track">
        {song.track}
        {showCatalog && song.catalog === 'new' && <span className="badge cat-new">mới</span>}
      </span>
      <span className="artist">{song.artist}</span>
    </span>
  )
}
