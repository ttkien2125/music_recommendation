import { useState } from 'react'
import { api, type Feedback, type RecItem } from '../api'
import { useTestMode } from '../testMode'

type State = { status: 'idle' } | { status: 'sending'; action: Feedback['action'] } |
  { status: 'sent'; action: Feedback['action'] } | { status: 'error'; message: string }

/**
 * 👍 / 👎 cho một bài gợi ý. Bấm một lần thì cả hai nút bị khoá (HANDOVER Mức 3). Component được
 * gắn `key` theo request_id, nên danh sách mới (lượt gợi ý mới) có nút mới.
 */
export default function FeedbackButtons({ requestId, item }: { requestId: string; item: RecItem }) {
  const { tester } = useTestMode()
  const [state, setState] = useState<State>({ status: 'idle' })

  const send = async (action: Feedback['action']) => {
    setState({ status: 'sending', action })
    try {
      await api.feedback({
        request_id: requestId,
        song_id: item.song_id,
        action,
        ...(item.list ? { list: item.list } : {}),
        ...(tester ? { tester } : {}),
      })
      setState({ status: 'sent', action })
    } catch (e) {
      setState({ status: 'error', message: (e as Error).message })
    }
  }

  const locked = state.status === 'sending' || state.status === 'sent'
  const chosen = state.status === 'sending' || state.status === 'sent' ? state.action : null

  return (
    <span className="feedback">
      <button
        className={`fb ${chosen === 'like' ? 'chosen' : ''}`}
        disabled={locked}
        aria-label="Thích bài này"
        title="Thích"
        onClick={() => send('like')}
      >👍</button>
      <button
        className={`fb ${chosen === 'dislike' ? 'chosen' : ''}`}
        disabled={locked}
        aria-label="Không thích bài này"
        title="Không thích"
        onClick={() => send('dislike')}
      >👎</button>
      {state.status === 'error' && <span className="error fb-error" title={state.message}>Lỗi, bấm lại</span>}
    </span>
  )
}
