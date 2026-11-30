import { lazy } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import Himoyalangan from './auth/Himoyalangan'
import Layout from './components/Layout'
import Katalog from './pages/Katalog'

// Bosh sahifa darhol yuklanadi, qolganlari kerak bo'lganda alohida fayl sifatida keladi:
// mehmon foydalanuvchi profil va arizalar kodini umuman yuklab olmaydi
const UstaSahifasi = lazy(() => import('./pages/UstaSahifasi'))
const Kirish = lazy(() => import('./pages/Kirish'))
const RoyxatdanOtish = lazy(() => import('./pages/RoyxatdanOtish'))
const Arizalarim = lazy(() => import('./pages/Arizalarim'))
const UstaBolish = lazy(() => import('./pages/UstaBolish'))
const UstaProfilim = lazy(() => import('./pages/UstaProfilim'))
const Kabinet = lazy(() => import('./pages/kabinet/Kabinet'))
const KabinetBugun = lazy(() => import('./pages/kabinet/KabinetBugun'))
const KabinetArizalar = lazy(() => import('./pages/kabinet/KabinetArizalar'))
const KabinetStatistika = lazy(() => import('./pages/kabinet/KabinetStatistika'))
const KabinetPortfolio = lazy(() => import('./pages/kabinet/KabinetPortfolio'))
const Sevimlilar = lazy(() => import('./pages/Sevimlilar'))
const ParolTiklash = lazy(() => import('./pages/ParolTiklash'))
const Topilmadi = lazy(() => import('./pages/Topilmadi'))

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Katalog />} />
        <Route path="ustalar/:id" element={<UstaSahifasi />} />
        <Route path="kirish" element={<Kirish />} />
        <Route path="royxatdan-otish" element={<RoyxatdanOtish />} />
        <Route path="parol-tiklash" element={<ParolTiklash />} />
        <Route path="arizalarim" element={<Himoyalangan><Arizalarim /></Himoyalangan>} />
        <Route path="sevimlilar" element={<Himoyalangan><Sevimlilar /></Himoyalangan>} />
        <Route path="usta-bolish" element={<Himoyalangan><UstaBolish /></Himoyalangan>} />
        <Route path="kabinet" element={<Himoyalangan faqatUsta><Kabinet /></Himoyalangan>}>
          <Route index element={<KabinetBugun />} />
          <Route path="arizalar" element={<KabinetArizalar />} />
          <Route path="statistika" element={<KabinetStatistika />} />
          <Route path="profil" element={<UstaProfilim />} />
          <Route path="portfolio" element={<KabinetPortfolio />} />
        </Route>
        {/* Eski havola (Telegram xabarlari, xatcho'plar) yangi kabinetga olib boradi */}
        <Route path="usta-profilim" element={<Navigate to="/kabinet/profil" replace />} />
        <Route path="*" element={<Topilmadi />} />
      </Route>
    </Routes>
  )
}
