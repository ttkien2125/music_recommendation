import { BanIcon, HeartIcon } from './Icons'

export type Rating = 'like' | 'dislike'

/**
 * Thích (trái tim) / Không thích (vòng gạch chéo) cho một bài gợi ý; nút đã chọn được tô (xanh / đỏ). Chỉ chấm, không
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
  const size = compact ? 17 : 19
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
      ><HeartIcon size={size} filled={value === 'like'} /></button>
      <button
        className={`fb dislike ${value === 'dislike' ? 'chosen' : ''}`}
        disabled={sending}
        aria-pressed={value === 'dislike'}
        aria-label="Không thích bài này"
        title="Không thích"
        onClick={() => value !== 'dislike' && onRate('dislike')}
      ><BanIcon size={size} /></button>
      {error && <span className="error fb-error" title={error}>Lỗi, bấm lại</span>}
    </span>
  )
}
