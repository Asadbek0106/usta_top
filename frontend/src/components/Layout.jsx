import { Suspense, useEffect, useRef } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext'
import { boshHarflar } from './utils'
import XatoChegarasi from './XatoChegarasi'
import Yuklanmoqda from './Yuklanmoqda'

// Yangi sahifaga o'tilganda tepaga qaytish va fokusni asosiy qismga ko'chirish.
// Faqat filtr (?search=...) o'zgarganda sahifa sakramaydi.
function useSahifaAlmashuvi() {
  const { pathname } = useLocation()
  const asosiyRef = useRef(null)
  const birinchi = useRef(true)

  useEffect(() => {
    if (birinchi.current) {
      birinchi.current = false
      return
    }
    window.scrollTo(0, 0)
    asosiyRef.current?.focus({ preventScroll: true })
  }, [pathname])

  return asosiyRef
}

export default function Layout() {
  const { user, chiqish } = useAuth()
  const navigate = useNavigate()
  const { pathname } = useLocation()
  const asosiyRef = useSahifaAlmashuvi()
  // Bosh sahifada sarlavha hero bilan bitta indigo maydonga qo'shilib ketadi
  const boshSahifa = pathname === '/'

  const chiqishniBosish = async () => {
    await chiqish()
    navigate('/', { replace: true })
  }

  return (
    <>
      <a href="#asosiy" className="otish-havolasi">Asosiy qismga o'tish</a>
      <header className={`sarlavha${boshSahifa ? ' sarlavha--bosh' : ''}`}>
        <div className="sarlavha__ichki">
          <Link to="/" className="logo" aria-label="Usta — bosh sahifa">
            <span className="logo__belgi" aria-hidden="true" />
            usta
          </Link>
          <nav className="menyu" aria-label="Asosiy menyu">
            <NavLink to="/" end>Ustalar</NavLink>
            {user && <NavLink to="/arizalarim">Arizalarim</NavLink>}
            {user && <NavLink to="/sevimlilar">Sevimlilar</NavLink>}
            {user?.usta_mi && <NavLink to="/usta-profilim">Usta profilim</NavLink>}
          </nav>
          <div className="foydalanuvchi">
            {!user?.usta_mi && (
              <Link to="/usta-bolish" className="sarlavha__usta">Usta bo'lish</Link>
            )}
            {user ? (
              <>
                <Link to="/parol-ozgartirish" className="foydalanuvchi__ism" title="Parolni o'zgartirish">
                  <span className="avatar avatar--kichik" aria-hidden="true">
                    {boshHarflar(`${user.first_name ?? ''} ${user.last_name ?? ''}`)}
                  </span>
                  {user.first_name || user.telefon}
                </Link>
                <button type="button" className="tugma tugma--matn" onClick={chiqishniBosish}>Chiqish</button>
              </>
            ) : (
              <>
                <Link to="/kirish" className="tugma tugma--matn">Kirish</Link>
                <Link to="/royxatdan-otish" className="tugma tugma--asosiy">Ro'yxatdan o'tish</Link>
              </>
            )}
          </div>
        </div>
      </header>
      <main id="asosiy" className={`asosiy${boshSahifa ? ' asosiy--bosh' : ''}`} ref={asosiyRef} tabIndex={-1}>
        <XatoChegarasi kalit={pathname}>
          <Suspense fallback={<Yuklanmoqda />}>
            <Outlet />
          </Suspense>
        </XatoChegarasi>
      </main>
      <footer className="pastki">
        <div className="pastki__ichki">
          <div className="pastki__brend">
            <Link to="/" className="logo">
              <span className="logo__belgi" aria-hidden="true" />
              usta
            </Link>
            <p>Shahringizdagi tekshirilgan ustalar. Narx ish boshlanishidan oldin kelishiladi.</p>
          </div>
          <nav className="pastki__ustun" aria-label="Mijozlar uchun">
            <h2>Mijozlarga</h2>
            <Link to="/">Usta topish</Link>
            <Link to="/arizalarim">Arizalarim</Link>
            <Link to="/sevimlilar">Saqlangan ustalar</Link>
            {user && <Link to="/parol-ozgartirish">Parolni o'zgartirish</Link>}
          </nav>
          <nav className="pastki__ustun" aria-label="Ustalar uchun">
            <h2>Ustalarga</h2>
            <Link to="/usta-bolish">Usta sifatida qo'shilish</Link>
            <Link to="/usta-profilim">Usta kabineti</Link>
          </nav>
        </div>
        <p className="pastki__huquq">© {new Date().getFullYear()} Usta</p>
      </footer>
    </>
  )
}
