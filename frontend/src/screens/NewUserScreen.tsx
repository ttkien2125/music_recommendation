import { useState } from 'react'
import { api, type Artist, type Seeds, type Song } from '../api'
import { useAsync, useDebounced } from '../hooks'
import SessionRecommender from '../components/SessionRecommender'
import SongSearch, { SongLabel } from '../components/SongSearch'
import Cover from '../components/Cover'
import { CheckIcon, SearchIcon } from '../components/Icons'
import { loadPilot, savePilot, useTestMode } from '../testMode'

const MIN_RECOMMENDED = 3
type Step = 'artists' | 'songs'

export default function NewUserScreen() {
  // Buổi thử: bắt buộc đủ 3 nghệ sĩ và 3 bài (HANDOVER Mức 4); dùng bình thường chỉ khuyến khích.
  const test = useTestMode()
  const minPick = test.enabled ? MIN_RECOMMENDED : 1
  // Buổi thử: tải lại trang thì lấy lại lựa chọn đã lưu (không phải chọn lại, không về vòng 1).
  const saved = loadPilot(test.tester)
  const [artists, setArtists] = useState<Map<number, Artist>>(
    () => new Map((saved?.artists ?? []).map((a) => [a.artist_id, a])))
  const [songs, setSongs] = useState<Map<number, Song>>(() => new Map((saved?.songs ?? []).map((s) => [s.song_id, s])))
  const [seeds, setSeeds] = useState<Seeds | null>(saved?.seeds ?? null)
  const [runId, setRunId] = useState(0)
  const [step, setStep] = useState<Step>('artists')

  const goTo = (s: Step) => {
    setStep(s)
    window.scrollTo({ top: 0 })
  }

  const toggleArtist = (a: Artist) => {
    const next = new Map(artists)
    if (next.has(a.artist_id)) next.delete(a.artist_id)
    else next.set(a.artist_id, a)
    setArtists(next)
  }
  const toggleSong = (s: Song) => {
    const next = new Map(songs)
    if (next.has(s.song_id)) next.delete(s.song_id)
    else next.set(s.song_id, s)
    setSongs(next)
  }

  const submit = () => {
    const s = { artist_ids: [...artists.keys()], song_ids: [...songs.keys()] }
    savePilot(test.tester, { artists: [...artists.values()], songs: [...songs.values()], seeds: s, chosen: [], disliked: [] })
    setSeeds(s)
    setRunId(runId + 1)
  }

  if (seeds) {
    return (
      <div className="screen">
        <section className="hero" style={{ background: 'linear-gradient(180deg, hsl(162 40% 26%), transparent)' }}>
          {/* Ảnh ghép 2×2 khi có từ 4 nghệ sĩ; ít hơn thì một ảnh lớn (tránh ô trống). */}
          <div className={`hero-collage ${artists.size < 4 ? 'single' : ''}`}>
            {artists.size < 4
              ? <Cover seed={[...artists.values()][0]?.artist ?? '?'} size={148} />
              : [...artists.values()].slice(0, 4).map((a) => <Cover key={a.artist_id} seed={a.artist} size={74} />)}
          </div>
          <div className="hero-text">
            <span className="eyebrow">Gu của bạn</span>
            <h1>Gợi ý từ lựa chọn của bạn</h1>
            <div className="chips">
              {[...artists.values()].map((a) => <span key={a.artist_id} className="chip">{a.artist}</span>)}
              {[...songs.values()].map((s) => <span key={s.song_id} className="chip song">{s.track} — {s.artist}</span>)}
            </div>
            {!test.enabled && (
              <button className="pill outline" onClick={() => { setSeeds(null); goTo('artists') }}>← Sửa lựa chọn</button>
            )}
          </div>
        </section>
        <SessionRecommender key={runId} target={{ seeds }} />
      </div>
    )
  }

  // Bước 1: nghệ sĩ. Khuyến khích chọn ít nhất 3 trước khi sang bước 2.
  if (step === 'artists') {
    return (
      <div className="screen with-cta">
        <section>
          <span className="eyebrow">Bước 1/2</span>
          <h1 className="page-title">Bạn thích nghe ai?</h1>
          <p className="muted section-sub">Chọn ít nhất {MIN_RECOMMENDED} nghệ sĩ để gợi ý chính xác hơn.</p>
          {/* Buổi thử: kho cũ 2005–2009 không có phần lớn nghệ sĩ V-pop/K-pop hiện nay; ít nhất 1 nghệ sĩ có ở đó thì
              7/10 gợi ý bám gu thật thay vì bám nghệ sĩ "dịch" sang (phân tích tách nhóm theo số nghệ sĩ này). */}
          {test.enabled && (
            <p className="muted section-sub">Nếu có, nên có ít nhất 1 nghệ sĩ đã nổi tiếng trước 2010 mà bạn thật sự thích.</p>
          )}
        </section>

        <ArtistPicker selected={artists} onToggle={toggleArtist} />

        <div className="cta-bar">
          <div className="chips">
            {artists.size === 0 && <span className="muted">Chưa chọn nghệ sĩ nào</span>}
            {[...artists.values()].map((a) => (
              <button key={a.artist_id} className="chip removable" onClick={() => toggleArtist(a)}>{a.artist} ✕</button>
            ))}
          </div>
          <span className={artists.size < MIN_RECOMMENDED ? 'hint' : 'muted'}>{artists.size}/{MIN_RECOMMENDED}+</span>
          <button className="pill primary" disabled={artists.size < minPick} onClick={() => goTo('songs')}>
            Tiếp tục ({artists.size})
          </button>
        </div>
      </div>
    )
  }

  // Bước 2: bài hát (bài nổi bật của nghệ sĩ đã chọn, hoặc tìm). Khuyến khích chọn ít nhất 3.
  const pickedTracks = [...artists.values()].flatMap((a) => a.top_tracks.slice(0, 4))

  return (
    <div className="screen with-cta">
      <section>
        <span className="eyebrow">Bước 2/2</span>
        <h1 className="page-title">Bạn thích bài nào?</h1>
        <p className="muted section-sub">Chọn ít nhất {MIN_RECOMMENDED} bài hát để gợi ý chính xác hơn.</p>
      </section>

      <div className="two-col">
        <section className="panel">
          <h2>Bài nổi bật của nghệ sĩ bạn chọn</h2>
          <ul className="track-picks">
            {pickedTracks.map((t) => (
              <li key={t.song_id}>
                <button
                  className={`track-pick ${songs.has(t.song_id) ? 'active' : ''}`}
                  onClick={() => toggleSong(t)}
                >
                  <Cover seed={t.artist} src={t.cover} size={36} />
                  <SongLabel song={t} />
                  <span className="tick">{songs.has(t.song_id) && <CheckIcon />}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
        <section className="panel">
          <h2>Tìm bài hát</h2>
          <SongSearch
            placeholder="Tên bài hoặc nghệ sĩ"
            actionLabel="+ Chọn"
            onPick={toggleSong}
            isPicked={(id) => songs.has(id)}
          />
        </section>
      </div>

      <div className="cta-bar">
        <button className="pill outline" onClick={() => goTo('artists')}>← Nghệ sĩ</button>
        <div className="chips">
          {songs.size === 0 && <span className="muted">Chưa chọn bài nào</span>}
          {[...songs.values()].map((s) => (
            <button key={s.song_id} className="chip song removable" onClick={() => toggleSong(s)}>
              {s.track} ✕
            </button>
          ))}
        </div>
        <span className={songs.size < MIN_RECOMMENDED ? 'hint' : 'muted'}>{songs.size}/{MIN_RECOMMENDED}+</span>
        <button className="pill primary" disabled={songs.size < minPick} onClick={submit}>
          {test.enabled ? 'Bắt đầu' : 'Nhận gợi ý'} ({songs.size})
        </button>
      </div>
    </div>
  )
}

interface PickerProps {
  selected: Map<number, Artist>
  onToggle: (a: Artist) => void
}

function ArtistPicker({ selected, onToggle }: PickerProps) {
  const [q, setQ] = useState('')
  const dq = useDebounced(q.trim())
  const res = useAsync(() => api.artists(dq, dq ? 24 : 36), [dq])

  return (
    <section>
      <label className="search-box wide">
        <SearchIcon />
        <input type="search" value={q} placeholder="Tìm nghệ sĩ" onChange={(e) => setQ(e.target.value)} />
      </label>
      {res.error && <p className="error">{res.error}</p>}
      {res.data?.length === 0 && <p className="muted">Không tìm thấy nghệ sĩ nào</p>}
      <div className={`artist-grid ${res.loading ? 'loading' : ''}`}>
        {res.data?.map((a) => {
          const on = selected.has(a.artist_id)
          return (
            <button
              key={a.artist_id}
              className={`artist-card ${on ? 'active' : ''}`}
              onClick={() => onToggle(a)}
              aria-pressed={on}
              title={a.artist}
            >
              <span className="avatar-wrap">
                <Cover seed={a.artist} size={104} round />
                {on && <span className="check"><CheckIcon size={16} /></span>}
              </span>
              {/* Chỉ hiện tên (nhóm chốt 08/12: không số người nghe, không số fan, không nhãn kho). */}
              <span className="artist-name">{a.artist}</span>
            </button>
          )
        })}
      </div>
    </section>
  )
}
