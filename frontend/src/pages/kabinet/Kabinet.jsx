import { useEffect, useRef } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'

import Belgi from '../../components/Belgi'

// Usta kabineti: bitta uzun sahifa o'rniga 5 ta aniq bo'lim. Keng ekranda chapda menyu,
// telefonda tepada gorizontal tablar (barmoq bilan suriladi). Har bo'lim alohida URL — havola ulashsa bo'ladi.
const BOLIMLAR = [
  { yol: '/kabinet', nomi: 'Bugun', belgi: 'bugun', end: true },
  { yol: '/kabinet/arizalar', nomi: 'Arizalar', belgi: 'arizalar' },
  { yol: '/kabinet/statistika', nomi: 'Statistika', belgi: 'statistika' },
  { yol: '/kabinet/profil', nomi: 'Profil va xizmatlar', belgi: 'profil' },
  { yol: '/kabinet/portfolio', nomi: 'Portfolio', belgi: 'portfolio' },
]

export default function Kabinet() {
  const { pathname } = useLocation()
  const royxat = useRef(null)
  // Telefonda tablar suriladi: faol bo'lim har doim ko'rinadigan joyga keladi (sahifa vertikal sakramaydi)
  useEffect(() => {
    const ul = royxat.current
    const faol = ul?.querySelector('a.active')
    if (!ul || !faol || ul.scrollWidth <= ul.clientWidth) return
    ul.scrollLeft = faol.offsetLeft - (ul.clientWidth - faol.offsetWidth) / 2
  }, [pathname])

  return (
    <div className="kabinet">
      <nav className="kabinet__menyu" aria-label="Kabinet bo'limlari">
        <p className="kabinet__nomi">Usta kabineti</p>
        <ul ref={royxat}>
          {BOLIMLAR.map((b) => (
            <li key={b.yol}>
              <NavLink to={b.yol} end={b.end}>
                <Belgi nomi={b.belgi} olcham={18} />
                <span>{b.nomi}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <div className="kabinet__tana">
        <Outlet />
      </div>
    </div>
  )
}
