import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import type { Song } from './api'

/**
 * Thanh phát nhạc ở cuối màn hình. Mỗi màn có phiên riêng; bảng gợi ý của màn đó báo cho thanh phát biết bài
 * đang nghe (kèm `request_id` của danh sách chứa bài, để ghi /api/listen) và cách "nghe bài tiếp theo". Thanh phát
 * hiển thị nguồn của màn đang mở. Âm thanh là đoạn nghe thử 30 giây của Deezer (`GET /api/preview/{song_id}`).
 */
export interface PlayerSource {
  song: Song | null
  /** request_id của danh sách gợi ý chứa bài đang phát (không có nếu bài lấy từ ô tìm). */
  requestId?: string
  /** Mỗi lần bấm ▶ tăng lên, để bấm lại cùng một bài thì phát lại từ đầu. */
  token: number
  /** Bài "Tiếp" sẽ phát: bài kế tiếp trong danh sách gợi ý đang hiện (không đổi danh sách). */
  next: Song | null
  playNext: () => void
}

interface PlayerCtx {
  sources: Record<string, PlayerSource | undefined>
  setSource: (key: string, src: PlayerSource | undefined) => void
}

const Ctx = createContext<PlayerCtx>({ sources: {}, setSource: () => {} })
const ScreenKey = createContext<string>('')

export function PlayerProvider({ children }: { children: ReactNode }) {
  const [sources, setSources] = useState<PlayerCtx['sources']>({})
  const setSource = useCallback((key: string, src: PlayerSource | undefined) => {
    setSources((s) => ({ ...s, [key]: src }))
  }, [])
  return <Ctx.Provider value={{ sources, setSource }}>{children}</Ctx.Provider>
}

/** Đánh dấu một màn để bảng gợi ý bên trong biết mình thuộc màn nào. */
export function PlayerScreen({ id, children }: { id: string; children: ReactNode }) {
  return <ScreenKey.Provider value={id}>{children}</ScreenKey.Provider>
}

export const usePlayerSource = (key: string) => useContext(Ctx).sources[key]

/** Bảng gợi ý gọi hook này để báo bài đang nghe cho thanh phát. */
export function usePublishPlayer(src: PlayerSource) {
  const key = useContext(ScreenKey)
  const { setSource } = useContext(Ctx)
  const latest = useRef(src)
  latest.current = src
  const { song, next, requestId, token } = src

  useEffect(() => {
    setSource(key, { song, next, requestId, token, playNext: () => latest.current.playNext() })
  }, [key, setSource, song?.song_id, next?.song_id, requestId, token]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => () => setSource(key, undefined), [key, setSource])
}
