import { useEffect, useId, useRef } from 'react'

import Belgi from './Belgi'

// Varaq (bottom sheet / yon panel): telefonda pastdan chiqadi, keng ekranda o'ngdan.
// Mahalliy <dialog> ishlatiladi — fokus ichkarida ushlanadi, Esc yopadi, orqa fon "inert" bo'ladi.
// Yopilganda fokus varaqni ochgan tugmaga qaytariladi (klaviatura foydalanuvchisi joyini yo'qotmaydi).
export default function Varaq({ ochiq, yopish, sarlavha, children, pastki, keng = false }) {
  const ref = useRef(null)
  const qaytish = useRef(null)
  const sarlavhaId = useId()

  useEffect(() => {
    const d = ref.current
    if (!d) return
    if (ochiq && !d.open) {
      qaytish.current = document.activeElement
      d.showModal()
      // React'ning autoFocus'i dialog ochilishidan oldin ishlaydi — shuning uchun belgilangan maydon shu yerda fokuslanadi
      d.querySelector('[data-autofocus]')?.focus()
      document.documentElement.classList.add('varaq-ochiq')
    } else if (!ochiq && d.open) {
      d.close()
    }
  }, [ochiq])

  // StrictMode'da effect ikki marta ishlaydi — shuning uchun tozalashda close() chaqirilmaydi,
  // faqat sahifa aylanishi qaytariladi.
  useEffect(() => () => document.documentElement.classList.remove('varaq-ochiq'), [])

  const yopildi = () => {
    document.documentElement.classList.remove('varaq-ochiq')
    const q = qaytish.current
    if (q && typeof q.focus === 'function' && document.contains(q)) q.focus()
    if (ochiq) yopish()
  }

  return (
    <dialog ref={ref} className={`varaq${keng ? ' varaq--keng' : ''}`} aria-labelledby={sarlavhaId}
      onClose={yopildi}
      onClick={(e) => { if (e.target === ref.current) ref.current.close() }}>
      <div className="varaq__ichki">
        <header className="varaq__tepa">
          <h2 id={sarlavhaId}>{sarlavha}</h2>
          <button type="button" className="tugma-belgi" onClick={() => ref.current.close()} aria-label="Yopish">
            <Belgi nomi="yopish" />
          </button>
        </header>
        <div className="varaq__tana">{ochiq && children}</div>
        {pastki && ochiq && <footer className="varaq__pastki">{pastki}</footer>}
      </div>
    </dialog>
  )
}
