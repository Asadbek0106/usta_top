import { useState } from 'react'

import { api } from '../api/client'
import { sana } from './utils'

export const vaqtMatni = (iso) => {
  const d = new Date(iso)
  const soat = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  return `${sana(iso)}, ${soat}`
}

// Ariza amali (POST /arizalar/{id}/{nomi}/): band holati, xato va narx o'zgargan holatini boshqaradi.
// Muvaffaqiyatli bo'lsa yangi ariza obyektini qaytaradi, aks holda null.
export function useArizaAmal(ariza, yangila) {
  const [xato, setXato] = useState('')
  const [band, setBand] = useState(false)
  const amal = async (nomi, body) => {
    if (band) return null
    setBand(true)
    setXato('')
    try {
      const yangi = await api(`/arizalar/${ariza.id}/${nomi}/`, { method: 'POST', body: body ?? {} })
      yangila(yangi)
      return yangi
    } catch (e) {
      setXato(e.message)
      // Usta shu orada narxni o'zgartirgan: kartadagi narxni yangilab, mijozga yangisini ko'rsatamiz
      if (e.data?.code === 'narx_ozgargan') api(`/arizalar/${ariza.id}/`).then(yangila).catch(() => {})
      return null
    } finally {
      setBand(false)
    }
  }
  return { amal, band, xato, setXato }
}
