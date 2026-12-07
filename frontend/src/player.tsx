import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import type { Song } from './api'

/**
 * Thanh phát nhạc ở cuối màn hình. Mỗi màn (User mới / User mẫu) có phiên riêng; bảng gợi ý của màn đó
 * báo cho thanh phát biết bài đang nghe và cách "nghe bài tiếp theo". Thanh phát hiển thị nguồn của màn
 * đang mở. Không có âm thanh thật (dữ liệu không có file nhạc): tiến trình và âm lượng là mô phỏng.
 */
export interface PlayerSource {
  song: Song | null
  /** Số bài đã nghe trong phiên / tối đa. */
  position: number
  max: number
  /** Gợi ý số 1 hiện tại: nút "Tiếp" sẽ nghe bài này. */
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
  const { song, position, max, next } = src

  useEffect(() => {
    setSource(key, { song, position, max, next, playNext: () => latest.current.playNext() })
  }, [key, setSource, song?.song_id, position, max, next?.song_id]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => () => setSource(key, undefined), [key, setSource])
}
