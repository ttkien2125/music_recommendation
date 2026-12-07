import { ThumbDownIcon, ThumbUpIcon } from './Icons'

export type Rating = 'like' | 'dislike'

/**
 * 👍 / 👎 cho một bài gợi ý: một cụm hai nút, nút đã chọn được tô (thích = xanh, không thích = đỏ). Chỉ chấm, không
 * đổi danh sách. Bấm nút kia để đổi ý (HANDOVER Mức 4); trạng thái do bảng gợi ý giữ (để đếm "Đã chấm 7/10" và gửi
 * `disliked`), việc gọi /api/feedback cũng do bảng gợi ý làm.
 */
export default function FeedbackButtons({ value, sending, error, onRate, compact = false }: {
  value: Rating | undefined
  sending?: boolean
  error?: string | null
  onRate: (r: Rating) => void
  /** Thẻ nhỏ trên kệ. */
  compact?: boolean
}) {
  const size = compact ? 15 : 17
  return (
    <span className={`feedback ${compact ? 'compact' : ''} ${value ? 'rated' : ''} ${sending ? 'sending' : ''}`}
      role="group" aria-label="Đánh giá bài này">
      <button
        className={`fb like ${value === 'like' ? 'chosen' : ''}`}
        disabled={sending}
        aria-pressed={value === 'like'}
        aria-label="Thích bài này"
        title="Thích"
        onClick={() => value !== 'like' && onRate('like')}
      ><ThumbUpIcon size={size} filled={value === 'like'} /></button>
      <span className="fb-sep" aria-hidden="true" />
      <button
        className={`fb dislike ${value === 'dislike' ? 'chosen' : ''}`}
        disabled={sending}
        aria-pressed={value === 'dislike'}
        aria-label="Không thích bài này"
        title="Không thích"
        onClick={() => value !== 'dislike' && onRate('dislike')}
      ><ThumbDownIcon size={size} filled={value === 'dislike'} /></button>
      {error && <span className="error fb-error" title={error}>Lỗi, bấm lại</span>}
    </span>
  )
}
