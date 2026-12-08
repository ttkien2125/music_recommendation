// Client cho hợp đồng trong docs/app/API.md. Server giả và API thật dùng cùng định dạng
// (server giả không có kho mới, kệ, nghe thử và /api/listen).

const BASE = import.meta.env.VITE_API_BASE ?? '/api'

export interface Song {
  song_id: number
  track: string
  artist: string
  listeners?: number
  /** "old" = kho LastFM 2005–2009, "new" = kho mới (Deezer). Chỉ có ở API thật. */
  catalog?: 'old' | 'new'
  cover?: string | null
  region?: string
  release_date?: string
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
  /** Nghệ sĩ kho cũ có `listeners`, nghệ sĩ kho mới có `fans` (số fan Deezer). */
  listeners?: number
  fans?: number
  catalog?: 'old' | 'new'
  top_tracks: Song[]
}

export type ReasonType =
  'artist' | 'session' | 'next' | 'similar_users' | 'similar_artist' | 'genre' | 'time' | 'popular'
/** pilot = buổi thử A/B: server dùng chế độ đã gán cho người thử. */
export type Mode = 'accurate' | 'balanced' | 'explore' | 'pilot'

/**
 * Một bài gợi ý. Ở `mode = "pilot"` server bỏ `reasons`, `known_artist`, `discover`, `score` và `list` của danh
 * sách chính, nên các trường này đều có thể thiếu.
 */
export interface RecItem extends Song {
  rank: number
  score?: number
  known_artist?: boolean
  discover?: boolean
  reasons?: { type: ReasonType | string; text: string }[]
  /** Chỉ có ở kệ: "model" / "popular". Không hiển thị; gửi lại trong /api/feedback. */
  list?: string
}

export interface RecResponse {
  request_id: string
  source: 'user' | 'cold_start'
  user_id: string | null
  mode: string
  session: Song[]
  mock?: boolean
  items: RecItem[]
  /** Kệ "Bài mới phát hành" (5 bài kho mới). Chỉ có ở API thật. */
  shelf?: RecItem[]
  /** Nghệ sĩ chỉ có ở kho mới → các nghệ sĩ kho cũ dùng thay. */
  translated_seeds?: Record<string, string[]>
}

export interface Seeds {
  artist_ids: number[]
  song_ids: number[]
}

/** Ai đang được gợi ý: user mẫu hoặc user mới (lựa chọn trong form). */
export type Target = { user_id: string } | { seeds: Seeds }

export interface RecommendBody {
  session: number[]
  disliked: number[]
  mode: Mode
  k?: number
  tester?: string | null
}

export interface Preview {
  song_id: number
  track: string
  artist: string
  preview_url: string | null
  cover?: string | null
  deezer_url?: string | null
  youtube_url: string
  attribution?: string
  /** Deezer lỗi hoặc quá tải lúc tìm: kết quả chưa chắc, app sẽ hỏi lại */
  retry?: boolean
}

export interface Feedback {
  request_id: string
  song_id: number
  action: 'like' | 'dislike'
  /** Chỉ với bài trên kệ: giá trị `shelf[].list`. */
  list?: string
  tester?: string
}

export interface ListenEvent {
  song_id: number
  event: 'play' | 'progress' | 'end'
  seconds?: number
  tester?: string
  request_id?: string
}

export type SurveyItem = 'satisfaction' | 'accuracy' | 'discovery' | 'intention'

export interface SurveyBody {
  tester: string
  answers?: Record<SurveyItem, number>
  comment?: string
  skipped?: boolean
}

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

const post = <T>(path: string, body: unknown) => request<T>(path, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

const qs = (params: Record<string, string | number>) => new URLSearchParams(
  Object.entries(params).map(([k, v]) => [k, String(v)]),
).toString()

/** Bỏ các trường rỗng (`tester: null`) trước khi gửi. */
const clean = <T extends object>(o: T) =>
  Object.fromEntries(Object.entries(o).filter(([, v]) => v !== null && v !== undefined)) as Partial<T>

const PREVIEW_TTL_MS = 10 * 60 * 1000
const previewCache = new Map<number, { at: number; p: Promise<Preview> }>()

export const api = {
  health: () => request<{ status: string; backend: 'mock' | 'model'; testers?: number }>('/health'),

  users: () => request<{ users: User[] }>('/users').then((r) => r.users),

  history: (userId: string, limit = 50) =>
    request<{ events: HistoryEvent[] }>(`/users/${encodeURIComponent(userId)}/history?${qs({ limit })}`)
      .then((r) => r.events),

  artists: (q = '', limit = 30) =>
    request<{ artists: Artist[] }>(`/artists?${qs({ q, limit })}`).then((r) => r.artists),

  songs: (q: string, limit = 20) =>
    request<{ songs: Song[] }>(`/songs?${qs({ q, limit })}`).then((r) => r.songs),

  recommend: (target: Target, body: RecommendBody) =>
    post<RecResponse>('/recommend', { ...target, k: 10, ...clean(body) }),

  feedback: (fb: Feedback) => post<{ ok: true }>('/feedback', clean(fb)),

  /** Mã người thử ẩn danh (tester_07). Server gán nhóm A/B cùng lúc, không trả về app. */
  register: () => post<{ tester: string; created: boolean }>('/register', {}),

  /** Đoạn nghe thử + ảnh bìa. Nhớ 10 phút (link Deezer hết hạn sau ~15 phút); `fresh` để xin lại khi link hỏng. */
  preview: (songId: number, fresh = false) => {
    const hit = previewCache.get(songId)
    if (!fresh && hit && Date.now() - hit.at < PREVIEW_TTL_MS) return hit.p
    const p = request<Preview>(`/preview/${songId}`)
    previewCache.set(songId, { at: Date.now(), p })
    // Deezer lỗi / quá tải (`retry`): không nhớ kết quả rỗng, lần bấm ▶ sau hỏi lại
    p.then((r) => { if (r.retry) previewCache.delete(songId) }, () => previewCache.delete(songId))
    return p
  },

  listen: (ev: ListenEvent) => post<{ ok: true }>('/listen', clean(ev)),

  /** Phiếu hài lòng cuối buổi thử (4 câu 1–5, góp ý tuỳ chọn) hoặc `skipped: true`. */
  survey: (s: SurveyBody) => post<{ ok: true }>('/survey', clean(s)),

  /** Gửi khi đóng trang (fetch thường có thể bị huỷ). */
  listenBeacon: (ev: ListenEvent) => {
    const blob = new Blob([JSON.stringify(clean(ev))], { type: 'application/json' })
    return navigator.sendBeacon?.(BASE + '/listen', blob) ?? false
  },
}

/** Link tìm trên YouTube khi không có đoạn nghe thử (server giả không có /api/preview). */
export const youtubeUrl = (s: Song) =>
  'https://www.youtube.com/results?search_query=' + encodeURIComponent(`${s.artist} ${s.track}`)
