export type Rating = 'like' | 'dislike'

/**
 * 👍 / 👎 cho một bài gợi ý. Chỉ chấm, không đổi danh sách. Bấm nút kia để đổi ý (HANDOVER Mức 4); trạng thái do
 * bảng gợi ý giữ (để đếm "Đã chấm 7/10" và gửi `disliked`), việc gọi /api/feedback cũng do bảng gợi ý làm.
 */
export default function FeedbackButtons({ value, sending, error, onRate }: {
  value: Rating | undefined
  sending?: boolean
  error?: string | null
  onRate: (r: Rating) => void
}) {
  return (
    <span className="feedback">
      <button
        className={`fb ${value === 'like' ? 'chosen' : ''}`}
        disabled={sending}
        aria-pressed={value === 'like'}
        aria-label="Thích bài này"
        title="Thích"
        onClick={() => value !== 'like' && onRate('like')}
      >👍</button>
      <button
        className={`fb ${value === 'dislike' ? 'chosen' : ''}`}
        disabled={sending}
        aria-pressed={value === 'dislike'}
        aria-label="Không thích bài này"
        title="Không thích"
        onClick={() => value !== 'dislike' && onRate('dislike')}
      >👎</button>
      {error && <span className="error fb-error" title={error}>Lỗi, bấm lại</span>}
    </span>
  )
}
