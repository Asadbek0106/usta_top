import { useState } from 'react'

import { api } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import { useSorov } from '../hooks/useSorov'

const YASHIRISH_KALITI = 'usta.telegram-taklif-yashirilgan'

function yashirilganmi() {
  try { return localStorage.getItem(YASHIRISH_KALITI) === '1' } catch { return false }
}

// Arizalar sahifasida: Telegram ulanmagan bo'lsa — ulashga taklif, ulangan bo'lsa — yoqish/o'chirish.
// Bot sozlanmagan bo'lsa (lokal ishlab chiqish) hech narsa ko'rsatilmaydi.
export default function TelegramBildirishnoma() {
  const { user, meniYangila } = useAuth()
  const { data: sozlama } = useSorov('/auth/telegram/')
  const [band, setBand] = useState(false)
  const [xato, setXato] = useState('')
  const [tekshirildi, setTekshirildi] = useState(false)
  const [yashirin, setYashirin] = useState(yashirilganmi)

  if (!sozlama?.havola) return null

  if (user.telegram_ulangan) {
    const yoqilgan = user.bildirishnomalar
    const almashtir = async () => {
      setBand(true)
      setXato('')
      try {
        await api('/auth/me/', { method: 'PATCH', body: { bildirishnomalar: !yoqilgan } })
        await meniYangila()
      } catch (e) {
        setXato(e.message)
      } finally {
        setBand(false)
      }
    }
    return (
      <div className="tg-sozlama">
        <Qongiroq />
        <span className="tg-sozlama__matn" id="tg-sozlama-nomi">
          Telegram xabarlari
          <small>{yoqilgan ? 'Ariza holati o\'zgarganda botga xabar keladi' : 'O\'chirilgan: xabar kelmaydi'}</small>
        </span>
        <button type="button" role="switch" aria-checked={yoqilgan} aria-labelledby="tg-sozlama-nomi"
          className="almashtirgich" disabled={band} onClick={almashtir}>
          <span aria-hidden="true" />
        </button>
        {xato && <small className="maydon__xato" role="alert">{xato}</small>}
      </div>
    )
  }

  if (yashirin) return null

  const tekshir = async () => {
    setBand(true)
    const men = await meniYangila()
    setBand(false)
    setTekshirildi(!men?.telegram_ulangan)
  }
  const yashir = () => {
    try { localStorage.setItem(YASHIRISH_KALITI, '1') } catch { /* xotira yopiq bo'lsa, faqat shu safar yashiriladi */ }
    setYashirin(true)
  }

  return (
    <section className="tg-taklif" aria-labelledby="tg-taklif-sarlavha">
      <Qongiroq katta />
      <div className="tg-taklif__matn">
        <h2 id="tg-taklif-sarlavha">{user.usta_mi ? 'Yangi arizalarni darhol ko\'ring' : 'Narx taklifini darhol biling'}</h2>
        <p>
          Botga Telegram raqamingizni yuboring. {user.usta_mi ? 'Yangi ariza kelganda' : 'Usta narx aytganda'}, narx
          kelishilganda va ish bajarilganda xabar keladi.
        </p>
        {tekshirildi && (
          <p className="tg-taklif__izoh" role="status">
            Hali ulanmagan. Botda <b>📱 Raqamni yuborish</b> tugmasini bosganingizga ishonch hosil qiling.
          </p>
        )}
        <div className="tg-taklif__tugmalar">
          <a href={sozlama.havola} target="_blank" rel="noopener noreferrer" className="tugma tugma--ikkinchi">
            Telegram'da ulash
          </a>
          <button type="button" className="tugma tugma--chiziq" onClick={tekshir} disabled={band}>
            {band ? 'Tekshirilmoqda…' : 'Ulanganini tekshirish'}
          </button>
          <button type="button" className="tugma tugma--matn" onClick={yashir}>Keyinroq</button>
        </div>
      </div>
    </section>
  )
}

function Qongiroq({ katta = false }) {
  return (
    <span className={`tg-belgi${katta ? ' tg-belgi--katta' : ''}`} aria-hidden="true">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2"
        strokeLinecap="round" strokeLinejoin="round">
        <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
        <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
      </svg>
    </span>
  )
}
