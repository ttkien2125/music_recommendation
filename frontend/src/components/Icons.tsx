// Icon SVG nhỏ, vẽ tay (không dùng thư viện, không phụ thuộc font emoji).

type P = { size?: number }

export const PlayIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M4 2.5v11l9-5.5z" /></svg>
)

export const UserIcon = ({ size = 20 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2">
    <circle cx="12" cy="8" r="4" /><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" />
  </svg>
)

export const UserPlusIcon = ({ size = 20 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2">
    <circle cx="10" cy="8" r="4" /><path d="M2 21c0-4.4 3.6-7 8-7 1.6 0 3 .3 4.2.9M19 14v6M16 17h6" />
  </svg>
)

export const SearchIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2.5">
    <circle cx="11" cy="11" r="7" /><path d="m20 20-4-4" />
  </svg>
)

export const CheckIcon = ({ size = 14 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="3.5">
    <path d="m5 12 5 5 9-10" />
  </svg>
)

export const WaveIcon = ({ size = 22 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
    <rect x="3" y="9" width="3" height="6" rx="1.5" /><rect x="8" y="5" width="3" height="14" rx="1.5" />
    <rect x="13" y="2" width="3" height="20" rx="1.5" /><rect x="18" y="7" width="3" height="10" rx="1.5" />
  </svg>
)

export const PauseIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
    <rect x="3" y="2.5" width="3.5" height="11" rx="1" /><rect x="9.5" y="2.5" width="3.5" height="11" rx="1" />
  </svg>
)

export const PrevIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
    <rect x="2.5" y="2.5" width="2" height="11" rx="0.8" /><path d="M13.5 2.8v10.4L5.5 8z" />
  </svg>
)

export const NextIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
    <rect x="11.5" y="2.5" width="2" height="11" rx="0.8" /><path d="M2.5 2.8v10.4L10.5 8z" />
  </svg>
)

export const VolumeIcon = ({ size = 18, level = 2 }: P & { level?: 0 | 1 | 2 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
    <path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor" stroke="none" />
    {level === 0 && <path d="m16 9 6 6m0-6-6 6" />}
    {level >= 1 && <path d="M16.5 9.5a3.5 3.5 0 0 1 0 5" />}
    {level >= 2 && <path d="M19 7a7 7 0 0 1 0 10" />}
  </svg>
)

export const PlusIcon = ({ size = 16 }: P) => (
  <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
    <path d="M8 3v10M3 8h10" />
  </svg>
)

export const MusicIcon = ({ size = 20 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M9 18V5l11-2v13" /><circle cx="6" cy="18" r="3" /><circle cx="17" cy="16" r="3" />
  </svg>
)

/** Thích: trái tim, tô kín khi đã chọn. */
export const HeartIcon = ({ size = 18, filled = false }: P & { filled?: boolean }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill={filled ? 'currentColor' : 'none'}
    stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 20.5s-7.5-4.6-9.3-9.2C1.5 8.2 3.4 4.5 7 4.5c2 0 3.4 1.1 5 3 1.6-1.9 3-3 5-3 3.6 0 5.5 3.7 4.3 6.8-1.8 4.6-9.3 9.2-9.3 9.2z" />
  </svg>
)

/** Không thích: vòng tròn gạch chéo ("đừng gợi ý bài này"). */
export const BanIcon = ({ size = 18 }: P) => (
  <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" fill="none"
    stroke="currentColor" strokeWidth="2" strokeLinecap="round">
    <circle cx="12" cy="12" r="9" /><path d="M5.6 5.6l12.8 12.8" />
  </svg>
)
