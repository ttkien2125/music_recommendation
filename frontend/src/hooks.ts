import { useEffect, useState } from 'react'

/** Giá trị trễ `ms` mili giây sau lần đổi cuối, dùng cho ô tìm kiếm. */
export function useDebounced<T>(value: T, ms = 250): T {
  const [v, setV] = useState(value)
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms)
    return () => clearTimeout(t)
  }, [value, ms])
  return v
}

interface AsyncState<T> {
  data: T | undefined
  error: string | null
  loading: boolean
}

/**
 * Gọi `fn` mỗi khi `deps` đổi. Kết quả của lần gọi cũ về muộn bị bỏ qua, và dữ liệu cũ được giữ
 * trong lúc chờ để danh sách không nháy trắng.
 */
export function useAsync<T>(fn: (() => Promise<T>) | null, deps: unknown[]): AsyncState<T> {
  const [state, setState] = useState<AsyncState<T>>({ data: undefined, error: null, loading: false })
  useEffect(() => {
    if (!fn) {
      setState({ data: undefined, error: null, loading: false })
      return
    }
    let stale = false
    setState((s) => ({ ...s, loading: true }))
    fn().then(
      (data) => { if (!stale) setState({ data, error: null, loading: false }) },
      (e: Error) => { if (!stale) setState((s) => ({ ...s, error: e.message, loading: false })) },
    )
    return () => { stale = true }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
  return state
}
