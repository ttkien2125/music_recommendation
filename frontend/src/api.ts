// Client cho hợp đồng trong docs/app/API.md. Server giả và API thật dùng cùng định dạng.

const BASE = import.meta.env.VITE_API_BASE ?? '/api'

export interface Song {
  song_id: number
  track: string
  artist: string
  listeners?: number
}

export interface User {
  user_id: string
  listening_events: number
  distinct_songs: number
  first_played_at: string
  last_played_at: string
  top_artists: string[]
}

export interface HistoryEvent extends Song {
  played_at: string
  session_id: number
}

export interface Artist {
  artist_id: number
  artist: string
  listeners: number
  top_tracks: Song[]
}

export type ReasonType = 'artist' | 'session' | 'next' | 'similar_users' | 'time' | 'popular'
export type Mode = 'accurate' | 'explore' | 'interleave'

export interface RecItem extends Song {
  rank: number
  score: number
  known_artist: boolean
  reasons: { type: ReasonType; text: string }[]
  list?: 'accurate' | 'explore'
}

export interface RecResponse {
  request_id: string
  source: 'user' | 'cold_start'
  user_id: string | null
  mode: Mode
  session: Song[]
  mock?: boolean
  items: RecItem[]
}

export interface Seeds {
  artist_ids: number[]
  song_ids: number[]
}

/** Ai đang được gợi ý: user mẫu hoặc user mới (lựa chọn trong form). */
export type Target = { user_id: string } | { seeds: Seeds }

export class ApiError extends Error {
  code: string
  constructor(code: string, message: string) {
    super(message)
    this.code = code
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(BASE + path, init)
  } catch {
    throw new ApiError('NETWORK', 'Không kết nối được API. Server đã chạy chưa? (python scripts/app/mock_server.py)')
  }
  const body = await res.json().catch(() => null)
  if (!res.ok) {
    const err = body?.error
    throw new ApiError(err?.code ?? `HTTP_${res.status}`, err?.message ?? `Lỗi HTTP ${res.status}`)
  }
  return body as T
}

const qs = (params: Record<string, string | number>) => new URLSearchParams(
  Object.entries(params).map(([k, v]) => [k, String(v)]),
).toString()

export const api = {
  health: () => request<{ status: string; backend: 'mock' | 'model' }>('/health'),

  users: () => request<{ users: User[] }>('/users').then((r) => r.users),

  history: (userId: string, limit = 50) =>
    request<{ events: HistoryEvent[] }>(`/users/${encodeURIComponent(userId)}/history?${qs({ limit })}`)
      .then((r) => r.events),

  artists: (q = '', limit = 30) =>
    request<{ artists: Artist[] }>(`/artists?${qs({ q, limit })}`).then((r) => r.artists),

  songs: (q: string, limit = 20) =>
    request<{ songs: Song[] }>(`/songs?${qs({ q, limit })}`).then((r) => r.songs),

  recommend: (target: Target, session: number[], mode: Mode = 'accurate', k = 10) =>
    request<RecResponse>('/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...target, session, mode, k }),
    }),

  feedback: (fb: Feedback) =>
    request<{ ok: true }>('/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(fb),
    }),
}

export interface Feedback {
  request_id: string
  song_id: number
  action: 'like' | 'dislike'
  /** Chỉ có ở mode = "interleave": danh sách đã đóng góp bài này. */
  list?: 'accurate' | 'explore'
  tester?: string
}
