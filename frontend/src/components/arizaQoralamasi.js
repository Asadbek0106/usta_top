// Mehmon ariza formasini to'ldirib "Yuborish"ni bossa, ma'lumot yo'qolmasligi kerak:
// kirish/ro'yxatdan o'tishdan keyin forma aynan shu holatda qaytadi.
// - Matn sessionStorage'da (sahifa yangilansa ham saqlanadi, brauzer yopilsa o'chadi)
// - Rasmlar (File obyektlari) faqat xotirada: SPA ichida o'tish paytida saqlanadi, sahifa yangilansa yo'qoladi
//   (bu holat foydalanuvchiga aytiladi)
const fayllar = new Map()
const kalit = (ustaId) => `usta.ariza-qoralama.${ustaId}`

export function qoralamaniSaqla(ustaId, forma, rasmlar) {
  fayllar.set(String(ustaId), rasmlar.map((r) => r.fayl))
  try {
    sessionStorage.setItem(kalit(ustaId), JSON.stringify({ forma, rasmSoni: rasmlar.length }))
  } catch {
    // Maxfiy rejim yoki to'lgan xotira: faqat xotiradagi nusxa qoladi
  }
}

// { forma, rasmlar: File[], yoqolganRasm: number } yoki null
export function qoralamaniOl(ustaId) {
  let saqlangan
  try {
    saqlangan = JSON.parse(sessionStorage.getItem(kalit(ustaId)) ?? 'null')
  } catch {
    saqlangan = null
  }
  if (!saqlangan?.forma) return null
  const rasmlar = fayllar.get(String(ustaId)) ?? []
  return { forma: saqlangan.forma, rasmlar, yoqolganRasm: Math.max(0, (saqlangan.rasmSoni ?? 0) - rasmlar.length) }
}

export function qoralamaniOchir(ustaId) {
  fayllar.delete(String(ustaId))
  try {
    sessionStorage.removeItem(kalit(ustaId))
  } catch {
    // e'tiborsiz
  }
}
