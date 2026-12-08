import { useState } from 'react'

import { api, formaXatolari, tokenlar } from '../api/client'
import Maydon, { UmumiyXato } from '../components/Maydon'
import { useSarlavha } from '../hooks/useSarlavha'

const BOSH = { eski_parol: '', password: '', password2: '' }

// Tizimga kirgan foydalanuvchi parolini o'zgartiradi. Boshqa qurilmalardagi sessiyalar yopiladi,
// shu qurilma uchun server yangi tokenlarni qaytaradi (refresh — cookie'da).
export default function ParolOzgartirish() {
  useSarlavha("Parolni o'zgartirish")
  const [forma, setForma] = useState(BOSH)
  const [xatolar, setXatolar] = useState(null)
  const [tayyor, setTayyor] = useState(false)
  const [kutilmoqda, setKutilmoqda] = useState(false)

  const ozgartir = (maydon) => (e) => setForma({ ...forma, [maydon]: e.target.value })

  const yuborish = async (e) => {
    e.preventDefault()
    if (kutilmoqda) return
    const mahalliy = {}
    if (!forma.eski_parol) mahalliy.eski_parol = 'Joriy parolni kiriting.'
    if (!forma.password) mahalliy.password = 'Yangi parolni kiriting.'
    if (forma.password && forma.password !== forma.password2) mahalliy.password2 = 'Parollar mos kelmadi.'
    if (Object.keys(mahalliy).length) return setXatolar(mahalliy)

    setKutilmoqda(true)
    setXatolar(null)
    setTayyor(false)
    try {
      const javob = await api('/auth/parol-ozgartirish/', { method: 'POST', body: forma })
      tokenlar.saqla(javob.tokens)
      setForma(BOSH)
      setTayyor(true)
    } catch (err) {
      if (err.status === 429) setXatolar({ detail: "Urinishlar juda ko'p. Bir daqiqadan keyin qaytadan urinib ko'ring." })
      else setXatolar(formaXatolari(err))
    } finally {
      setKutilmoqda(false)
    }
  }

  return (
    <div className="forma-sahifa">
      <h1>Parolni o'zgartirish</h1>
      {tayyor && (
        <p className="xabar xabar--ok" role="status">
          Parol o'zgartirildi. Boshqa qurilmalarda qaytadan kirish kerak bo'ladi.
        </p>
      )}
      <form onSubmit={yuborish} noValidate>
        <UmumiyXato xatolar={xatolar} />
        <Maydon nomi="eski_parol" yorliq="Joriy parol" xatolar={xatolar}>
          <input type="password" autoComplete="current-password" value={forma.eski_parol}
            onChange={ozgartir('eski_parol')} required />
        </Maydon>
        <Maydon nomi="password" yorliq="Yangi parol" xatolar={xatolar}
          izoh="Kamida 8 belgi, faqat raqamlardan iborat bo'lmasin.">
          <input type="password" autoComplete="new-password" value={forma.password}
            onChange={ozgartir('password')} required />
        </Maydon>
        <Maydon nomi="password2" yorliq="Yangi parolni takrorlang" xatolar={xatolar}>
          <input type="password" autoComplete="new-password" value={forma.password2}
            onChange={ozgartir('password2')} required />
        </Maydon>
        <button type="submit" className="tugma tugma--asosiy tugma--keng" disabled={kutilmoqda}>
          {kutilmoqda ? 'Saqlanmoqda…' : 'Parolni saqlash'}
        </button>
      </form>
    </div>
  )
}
