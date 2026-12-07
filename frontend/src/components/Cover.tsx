/**
 * Ảnh bìa giả: dữ liệu không có ảnh, nên tạo một ô màu cố định theo tên (cùng nghệ sĩ → cùng màu)
 * kèm chữ cái đầu. `round` cho avatar nghệ sĩ / user.
 */
export function hueOf(seed: string): number {
  let h = 0
  for (let i = 0; i < seed.length; i++) h = (h * 31 + seed.charCodeAt(i)) >>> 0
  return h % 360
}

export function coverBackground(seed: string): string {
  const h = hueOf(seed)
  return `linear-gradient(135deg, hsl(${h} 65% 52%), hsl(${(h + 45) % 360} 60% 28%))`
}

function initials(text: string): string {
  const words = text.replace(/^the\s+/i, '').split(/\s+/).filter(Boolean)
  return (words.length > 1 ? words[0][0] + words[1][0] : (words[0] ?? '?').slice(0, 2)).toUpperCase()
}

interface Props {
  seed: string
  label?: string
  size?: number
  round?: boolean
  className?: string
  /** Ảnh bìa thật (bài kho mới có `cover`); không có thì dùng ô màu. */
  src?: string | null
}

export default function Cover({ seed, label, size = 40, round = false, className = '', src }: Props) {
  if (src) {
    return (
      <img
        className={`cover ${round ? 'round' : ''} ${className}`}
        src={src}
        width={size}
        height={size}
        alt=""
        loading="lazy"
        style={{ width: size, height: size, objectFit: 'cover' }}
      />
    )
  }
  return (
    <span
      className={`cover ${round ? 'round' : ''} ${className}`}
      style={{ width: size, height: size, background: coverBackground(seed), fontSize: size * 0.36 }}
      aria-hidden="true"
    >
      {initials(label ?? seed)}
    </span>
  )
}
