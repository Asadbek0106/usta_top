// Rasmni yuborishdan oldin brauzerning o'zida kichraytirish.
// Telefon rasmi 4–12 MB bo'ladi; server baribir uni 1600px JPEG'ga aylantiradi (apps/core/rasmlar.py).
// Shuni oldinroq qilsak: 5 MB chegarasi tufayli rad etish yo'qoladi, sekin mobil internetda yuklash
// bir necha barobar tezlashadi, canvas esa EXIF'ni (GPS) yubormaydi — rasm qurilmadan "toza" chiqadi.

const MAKS_OLCHAM = 1600 // serverdagi KATTA_OLCHAM bilan bir xil
const SIFAT = 0.85
// Shundan kichik va o'lchami me'yorida bo'lgan JPEG'ga tegilmaydi — qayta siqish sifatni pasaytiradi xolos
const TEGMASLIK_CHEGARASI = 1.5 * 1024 * 1024

export async function rasmniKichraytir(fayl) {
  if (typeof createImageBitmap !== 'function') return fayl

  let bitmap
  try {
    // imageOrientation: 'from-image' — telefon EXIF'da yozgan burilish hisobga olinadi
    bitmap = await createImageBitmap(fayl, { imageOrientation: 'from-image' })
  } catch {
    return fayl // brauzer o'qiy olmadi — server o'zi tekshiradi va tushunarli xato qaytaradi
  }

  const { width, height } = bitmap
  const k = Math.min(1, MAKS_OLCHAM / Math.max(width, height))
  if (k === 1 && fayl.type === 'image/jpeg' && fayl.size <= TEGMASLIK_CHEGARASI) {
    bitmap.close()
    return fayl
  }

  const canvas = document.createElement('canvas')
  canvas.width = Math.round(width * k)
  canvas.height = Math.round(height * k)
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fff' // shaffof PNG fon JPEG'da qora bo'lib qolmasin
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height)
  bitmap.close()

  const blob = await new Promise((tayyor) => canvas.toBlob(tayyor, 'image/jpeg', SIFAT))
  if (!blob || blob.size >= fayl.size) return fayl
  const nomi = fayl.name.replace(/\.[^.]+$/, '') + '.jpg'
  return new File([blob], nomi, { type: 'image/jpeg', lastModified: fayl.lastModified })
}
