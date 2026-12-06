import { useState } from 'react'
import { api, type Seeds, type Song } from '../api'
import { useAsync, useDebounced } from '../hooks'
import SessionRecommender from '../components/SessionRecommender'
import SongSearch, { SongLabel } from '../components/SongSearch'

const MIN_RECOMMENDED = 3

export default function NewUserScreen() {
  const [artists, setArtists] = useState<Map<number, string>>(new Map())
  const [songs, setSongs] = useState<Map<number, Song>>(new Map())
  const [seeds, setSeeds] = useState<Seeds | null>(null)
  const [runId, setRunId] = useState(0)

  const total = artists.size + songs.size

  const toggleArtist = (id: number, name: string) => {
    const next = new Map(artists)
    if (next.has(id)) next.delete(id)
    else next.set(id, name)
    setArtists(next)
  }
  const toggleSong = (s: Song) => {
    const next = new Map(songs)
    if (next.has(s.song_id)) next.delete(s.song_id)
    else next.set(s.song_id, s)
    setSongs(next)
  }

  const submit = () => {
    setSeeds({ artist_ids: [...artists.keys()], song_ids: [...songs.keys()] })
    setRunId(runId + 1)
  }

  if (seeds) {
    return (
      <div className="screen">
        <section className="panel">
          <div className="panel-head">
            <h2>Gợi ý cho user mới</h2>
            <button className="ghost" onClick={() => setSeeds(null)}>← Sửa lựa chọn</button>
          </div>
          <p className="muted">Bạn đã chọn:</p>
          <div className="chips">
            {[...artists.values()].map((a) => <span key={a} className="chip">{a}</span>)}
            {[...songs.values()].map((s) => <span key={s.song_id} className="chip song">{s.track} — {s.artist}</span>)}
          </div>
        </section>
        <SessionRecommender key={runId} target={{ seeds }} />
      </div>
    )
  }

  return (
    <div className="screen">
      <section className="panel">
        <div className="panel-head">
          <h2>Bạn thích nghe gì?</h2>
          <button disabled={total === 0} onClick={submit}>Nhận gợi ý ({total})</button>
        </div>
        <p className={total < MIN_RECOMMENDED ? 'hint' : 'muted'}>
          Chọn ít nhất {MIN_RECOMMENDED} nghệ sĩ hoặc bài hát để gợi ý chính xác hơn. Bấm vào tên bài dưới mỗi
          nghệ sĩ để chọn bài.
        </p>
        {total > 0 && (
          <div className="chips">
            {[...artists.entries()].map(([id, name]) => (
              <button key={id} className="chip removable" onClick={() => toggleArtist(id, name)}>
                {name} ✕
              </button>
            ))}
            {[...songs.values()].map((s) => (
              <button key={s.song_id} className="chip song removable" onClick={() => toggleSong(s)}>
                {s.track} — {s.artist} ✕
              </button>
            ))}
          </div>
        )}
      </section>

      <div className="two-col">
        <ArtistPicker selected={artists} onToggle={toggleArtist} selectedSongs={songs} onToggleSong={toggleSong} />
        <section className="panel">
          <h2>Chọn bài hát</h2>
          <SongSearch
            placeholder="Tìm bài theo tên bài hoặc nghệ sĩ…"
            actionLabel="+ Chọn"
            onPick={toggleSong}
            isPicked={(id) => songs.has(id)}
          />
        </section>
      </div>
    </div>
  )
}

interface PickerProps {
  selected: Map<number, string>
  onToggle: (id: number, name: string) => void
  selectedSongs: Map<number, Song>
  onToggleSong: (s: Song) => void
}

function ArtistPicker({ selected, onToggle, selectedSongs, onToggleSong }: PickerProps) {
  const [q, setQ] = useState('')
  const dq = useDebounced(q.trim())
  const res = useAsync(() => api.artists(dq, dq ? 20 : 40), [dq])

  return (
    <section className="panel">
      <h2>Chọn nghệ sĩ</h2>
      <input type="search" value={q} placeholder="Tìm nghệ sĩ…" onChange={(e) => setQ(e.target.value)} />
      {!dq && <p className="muted">Các nghệ sĩ có nhiều người nghe nhất:</p>}
      {res.error && <p className="error">{res.error}</p>}
      {res.data?.length === 0 && <p className="muted">Không tìm thấy nghệ sĩ nào</p>}
      <div className={`artist-grid ${res.loading ? 'loading' : ''}`}>
        {res.data?.map((a) => {
          const on = selected.has(a.artist_id)
          return (
            <div key={a.artist_id} className={`artist-card ${on ? 'active' : ''}`}>
              <button className="artist-name" onClick={() => onToggle(a.artist_id, a.artist)} title={a.artist}>
                {on ? '✓ ' : ''}{a.artist}
              </button>
              <span className="muted small-text">{a.listeners} người nghe</span>
              <ul>
                {a.top_tracks.slice(0, 3).map((t) => (
                  <li key={t.song_id}>
                    <button
                      className={`track-pick ${selectedSongs.has(t.song_id) ? 'active' : ''}`}
                      onClick={() => onToggleSong(t)}
                    >
                      <SongLabel song={{ ...t, artist: '' }} />
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )
        })}
      </div>
    </section>
  )
}
