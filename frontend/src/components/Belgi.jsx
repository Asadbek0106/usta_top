// Yagona ikonka to'plami: bitta chiziq qalinligi (2px), 24x24 grid. Unicode belgilar (‹ › × ↑ ↓ ♡)
// o'rniga ishlatiladi — ular shriftga qarab har xil chiqadi va ekran o'quvchi ularni noto'g'ri o'qiydi.
const YOLLAR = {
  chap: <path d="M15 18l-6-6 6-6" />,
  ong: <path d="M9 18l6-6-6-6" />,
  tepa: <path d="M12 19V5M5 12l7-7 7 7" />,
  past: <path d="M12 5v14M19 12l-7 7-7-7" />,
  yopish: <path d="M18 6L6 18M6 6l12 12" />,
  yurak: <path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z" />,
  telefon: <path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z" />,
  eslatma: <><path d="M12 20h9" /><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z" /></>,
  filtr: <path d="M22 3H2l8 9.5V19l4 2v-8.5z" />,
  rasm: <><rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" /><path d="M21 15l-5-5L5 21" /></>,
  joy: <><path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z" /><circle cx="12" cy="10" r="3" /></>,
  qulf: <><rect x="3" y="11" width="18" height="11" rx="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" /></>,
  bugun: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>,
  arizalar: <><rect x="3" y="4" width="5" height="16" rx="1" /><rect x="10" y="4" width="5" height="11" rx="1" /><rect x="17" y="4" width="4" height="7" rx="1" /></>,
  statistika: <path d="M4 20V10M10 20V4M16 20v-7M22 20H2" />,
  profil: <><circle cx="12" cy="8" r="4" /><path d="M4 21a8 8 0 0 1 16 0" /></>,
  portfolio: <><rect x="3" y="3" width="7" height="7" rx="1" /><rect x="14" y="3" width="7" height="7" rx="1" /><rect x="3" y="14" width="7" height="7" rx="1" /><rect x="14" y="14" width="7" height="7" rx="1" /></>,
  tortish: <><circle cx="9" cy="6" r="1" /><circle cx="15" cy="6" r="1" /><circle cx="9" cy="12" r="1" /><circle cx="15" cy="12" r="1" /><circle cx="9" cy="18" r="1" /><circle cx="15" cy="18" r="1" /></>,
  tasdiq: <path d="M20 6L9 17l-5-5" />,
  yulduz: <path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z" />,
  qoshish: <path d="M12 5v14M5 12h14" />,
}

export default function Belgi({ nomi, olcham = 20, className = '', toldir = false }) {
  return (
    <svg className={`belgi ${className}`.trim()} viewBox="0 0 24 24" width={olcham} height={olcham} fill={toldir ? 'currentColor' : 'none'}
      stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"
      focusable="false">
      {YOLLAR[nomi]}
    </svg>
  )
}
