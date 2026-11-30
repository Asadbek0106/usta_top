import { useState } from 'react'

import { api, formaXatolari } from '../api/client'
import { useSorov } from '../hooks/useSorov'
import Maydon, { UmumiyXato } from './Maydon'
import RasmTanlash from './RasmTanlash'
import { rasmniKichraytir } from './rasmKichraytirish'
import TekshirilganBelgi from './TekshirilganBelgi'
import { sana, somda } from './utils'
import Yuklanmoqda, { XatoBlok } from './Yuklanmoqda'
import Belgi from './Belgi'

// Backend bilan bir xil (config/settings/base.py: PORTFOLIO_ISH_SONI, PORTFOLIO_RASM_SONI)
const ISH_SONI = 30
const RASM_SONI = 10

// Usta profilidagi "Ishlarim": portfolio boshqaruvi. Majburiy emas — bo'sh holatda faqat taklif ko'rsatiladi.
export default function Portfoliom({ xizmatlar, ozgardi }) {
  const { data: ishlar, xato, qaytaYukla, ozgartir } = useSorov('/ishlarim/')
  const [rejim, setRejim] = useState(null) // null | 'yangi' | ish.id (tahrirlash)
  const [ochirish, setOchirish] = useState(null)
  const [band, setBand] = useState(false)
  const [amalXatosi, setAmalXatosi] = useState('')

  const sarlavha = (
    <div className="bolim-tepa">
      <div>
        <h2 id="portfolio-sarlavha">Ishlarim</h2>
        <p className="xira">Mijozlar usta tanlashda bajargan ishlaringiz rasmlariga qaraydi. Qo'shish majburiy emas.</p>
      </div>
      {ishlar?.length > 0 && rejim === null && ishlar.length < ISH_SONI && (
        <button type="button" className="tugma tugma--ikkinchi" onClick={() => setRejim('yangi')}>Ish qo'shish</button>
      )}
    </div>
  )

  if (xato) return <section className="portfolio-boshqar">{sarlavha}<XatoBlok xato={xato} qaytaUrinish={qaytaYukla} /></section>
  if (!ishlar) return <section className="portfolio-boshqar">{sarlavha}<Yuklanmoqda /></section>

  const amal = async (fn) => {
    if (band) return
    setBand(true)
    setAmalXatosi('')
    try {
      await fn()
    } catch (e) {
      setAmalXatosi(e.message)
    } finally {
      setBand(false)
    }
  }

  const surish = (indeks, yonalish) => amal(async () => {
    const yangi = [...ishlar]
    const [ish] = yangi.splice(indeks, 1)
    yangi.splice(indeks + yonalish, 0, ish)
    ozgartir(yangi) // darhol ko'rinadi; server rad etsa, javobdagi tartib qaytadi
    try {
      ozgartir(await api('/ishlarim/tartib/', { method: 'POST', body: { idlar: yangi.map((x) => x.id) } }))
    } catch (e) {
      qaytaYukla()
      throw e
    }
  })

  const ochir = (ish) => amal(async () => {
    await api(`/ishlarim/${ish.id}/`, { method: 'DELETE' })
    ozgartir((r) => r.filter((x) => x.id !== ish.id))
    setOchirish(null)
    ozgardi?.(-1)
  })

  const saqlandi = (ish, yangiMi) => {
    ozgartir((r) => (yangiMi ? [ish, ...r] : r.map((x) => (x.id === ish.id ? ish : x))))
    if (yangiMi) ozgardi?.(1)
    setRejim(null)
  }

  return (
    <section className="portfolio-boshqar" aria-labelledby="portfolio-sarlavha">
      {sarlavha}
      {amalXatosi && <p className="xabar xabar--xato" role="alert">{amalXatosi}</p>}

      {rejim === 'yangi' && (
        <IshFormasi xizmatlar={xizmatlar} saqlandi={(ish) => saqlandi(ish, true)} bekor={() => setRejim(null)} />
      )}

      {ishlar.length === 0 && rejim === null && (
        <div className="portfolio-bosh">
          <div className="portfolio-bosh__rasmlar" aria-hidden="true"><span /><span /><span /></div>
          <div>
            <h3>Birinchi ishingizni qo'shing</h3>
            <p>
              Oldin bajargan 2–3 ta ishingizning rasmini joylang: mijoz sizning ishingiz sifatini oldindan ko'radi.
              Platformada bajargan arizangizni tanlasangiz, ish <b>"Platforma orqali bajarilgan"</b> belgisini oladi.
            </p>
            <button type="button" className="tugma tugma--asosiy" onClick={() => setRejim('yangi')}>Ish qo'shish</button>
          </div>
        </div>
      )}

      {ishlar.length > 0 && (
        <ol className="portfolio-royxat">
          {ishlar.map((ish, i) => (
            <li key={ish.id} className={`portfolio-qator${ish.yashirilgan ? ' portfolio-qator--yashirin' : ''}`}>
              {rejim === ish.id ? (
                <IshTahriri ish={ish} xizmatlar={xizmatlar} saqlandi={(x) => saqlandi(x, false)}
                  yangilandi={(x) => ozgartir((r) => r.map((y) => (y.id === x.id ? x : y)))}
                  bekor={() => setRejim(null)} />
              ) : (
                <>
                  <img src={ish.rasmlar[0]?.kichik} alt="" className="portfolio-qator__rasm" loading="lazy" />
                  <div className="portfolio-qator__matn">
                    <span className="portfolio-qator__sarlavha">{ish.sarlavha}</span>
                    <span className="xira">
                      {ish.kategoriya.nomi}, {ish.rasmlar.length} ta rasm
                      {ish.narx !== null && <>, {somda(ish.narx)}</>}
                    </span>
                    {ish.tasdiqlangan && (
                      <span className="ish-karta__tasdiq"><TekshirilganBelgi /> Platforma orqali bajarilgan</span>
                    )}
                    {ish.yashirilgan && (
                      <span className="portfolio-qator__yashirin">Admin yashirgan: mijozlarga ko'rinmaydi</span>
                    )}
                  </div>
                  {ochirish === ish.id ? (
                    <div className="portfolio-qator__amallar" role="group" aria-label="O'chirishni tasdiqlash">
                      <span>O'chirilsinmi?</span>
                      <button type="button" className="tugma tugma--xavfli" disabled={band} onClick={() => ochir(ish)}>
                        Ha, o'chirish
                      </button>
                      <button type="button" className="tugma tugma--matn" onClick={() => setOchirish(null)}>Yo'q</button>
                    </div>
                  ) : (
                    <div className="portfolio-qator__amallar">
                      <span className="portfolio-qator__surish">
                        <button type="button" className="tugma tugma--chiziq tugma--belgi" disabled={band || i === 0}
                          onClick={() => surish(i, -1)} aria-label={`«${ish.sarlavha}»ni yuqoriga surish`}><Belgi nomi="tepa" olcham={18} /></button>
                        <button type="button" className="tugma tugma--chiziq tugma--belgi"
                          disabled={band || i === ishlar.length - 1}
                          onClick={() => surish(i, 1)} aria-label={`«${ish.sarlavha}»ni pastga surish`}><Belgi nomi="past" olcham={18} /></button>
                      </span>
                      <button type="button" className="tugma tugma--matn" disabled={rejim !== null}
                        onClick={() => setRejim(ish.id)}>Tahrirlash</button>
                      <button type="button" className="tugma tugma--matn tugma--matn-xavfli"
                        onClick={() => setOchirish(ish.id)}>O'chirish</button>
                    </div>
                  )}
                </>
              )}
            </li>
          ))}
        </ol>
      )}
      {ishlar.length >= ISH_SONI && (
        <p className="xira">Portfolioda {ISH_SONI} ta ish bor — bu eng ko'p miqdor. Yangisini qo'shish uchun eskisini o'chiring.</p>
      )}
    </section>
  )
}

const ariza_nomi = (a) => `${a.kategoriya.nomi}: ${a.tavsif.slice(0, 50)}${a.tavsif.length > 50 ? '…' : ''} (${sana(a.sana)})`

// Matn maydonlari: yaratish va tahrirlashda bir xil
function IshMaydonlari({ forma, setForma, xatolar, xizmatlar, arizalar }) {
  const ozgar = (maydon) => (e) => setForma((f) => ({ ...f, [maydon]: e.target.value }))
  const tanlanganAriza = arizalar?.find((a) => String(a.id) === forma.ariza_id)

  const arizaTanlandi = (e) => {
    const ariza = arizalar.find((a) => String(a.id) === e.target.value)
    setForma((f) => ({
      ...f,
      ariza_id: e.target.value,
      ...(ariza && {
        kategoriya_id: String(ariza.kategoriya.id),
        narx: f.narx || (ariza.kelishilgan_narx ? String(Math.round(Number(ariza.kelishilgan_narx))) : ''),
      }),
    }))
  }

  return (
    <>
      {arizalar?.length > 0 && (
        <Maydon nomi="ariza_id" yorliq="Bu ish platformada bajarilganmi?" xatolar={xatolar}
          izoh={'Arizani tanlasangiz, ish "Platforma orqali bajarilgan" belgisini oladi — mijoz uchun eng ishonchli dalil.'}>
          <select value={forma.ariza_id} onChange={arizaTanlandi}>
            <option value="">Yo'q, o'zim yuklayman</option>
            {arizalar.map((a) => <option key={a.id} value={a.id}>{ariza_nomi(a)}</option>)}
          </select>
        </Maydon>
      )}
      <div className="ikki-ustun">
        <Maydon nomi="kategoriya_id" yorliq="Ish turi" xatolar={xatolar}
          izoh={tanlanganAriza ? 'Arizadan olindi' : undefined}>
          <select value={forma.kategoriya_id} onChange={ozgar('kategoriya_id')} disabled={Boolean(tanlanganAriza)}>
            <option value="">Tanlang</option>
            {tanlanganAriza && !xizmatlar.some((x) => x.kategoriya.id === tanlanganAriza.kategoriya.id) && (
              <option value={tanlanganAriza.kategoriya.id}>{tanlanganAriza.kategoriya.nomi}</option>
            )}
            {xizmatlar.map((x) => <option key={x.kategoriya.id} value={x.kategoriya.id}>{x.kategoriya.nomi}</option>)}
          </select>
        </Maydon>
        <Maydon nomi="narx" yorliq="Narxi, so'm (ixtiyoriy)" xatolar={xatolar}
          izoh={tanlanganAriza ? 'Kelishilgan narx' : 'Mijoz narxni taxmin qilishi uchun'}>
          <input type="number" inputMode="numeric" min="0" step="1000" value={forma.narx} onChange={ozgar('narx')} />
        </Maydon>
      </div>
      <Maydon nomi="sarlavha" yorliq="Sarlavha" xatolar={xatolar}>
        <input value={forma.sarlavha} onChange={ozgar('sarlavha')} maxLength={120}
          placeholder="Masalan: hammomni to'liq kafel bilan qoplash" />
      </Maydon>
      <Maydon nomi="tavsif" yorliq="Nima qilindi? (ixtiyoriy)" xatolar={xatolar}>
        <textarea rows={3} value={forma.tavsif} onChange={ozgar('tavsif')} maxLength={1000}
          placeholder="Ish hajmi, qancha vaqt ketdi, qanday material ishlatildi" />
      </Maydon>
    </>
  )
}

function useBoglanadiganArizalar(joriy) {
  const { data } = useSorov('/ishlarim/arizalar/')
  // Tahrirlashda ishga allaqachon bog'langan ariza ro'yxatda yo'q (u band), lekin tanlangan bo'lib turishi kerak
  if (!data || !joriy) return data
  return data.some((a) => a.id === joriy.id) ? data : [joriy, ...data]
}

function tekshir(forma, rasmlar) {
  const x = {}
  if (!forma.kategoriya_id) x.kategoriya_id = 'Ish turini tanlang.'
  if (!forma.sarlavha.trim()) x.sarlavha = 'Ishni bir-ikki so\'z bilan nomlang.'
  if (rasmlar !== null && rasmlar.length === 0) x.rasmlar = 'Kamida bitta rasm qo\'shing.'
  return Object.keys(x).length ? x : null
}

function IshFormasi({ xizmatlar, saqlandi, bekor }) {
  const arizalar = useBoglanadiganArizalar(null)
  const [forma, setForma] = useState({
    ariza_id: '', kategoriya_id: xizmatlar.length === 1 ? String(xizmatlar[0].kategoriya.id) : '',
    sarlavha: '', tavsif: '', narx: '',
  })
  const [rasmlar, setRasmlar] = useState([])
  const [xatolar, setXatolar] = useState(null)
  const [yuborilmoqda, setYuborilmoqda] = useState(false)
  // Foydalanuvchi maydonni tuzatishni boshlashi bilan eski xato yo'qoladi
  const formaOzgardi = (fn) => { setForma(fn); setXatolar(null) }
  const rasmlarOzgardi = (r) => { setRasmlar(r); setXatolar(null) }

  const yubor = async (e) => {
    e.preventDefault()
    if (yuborilmoqda) return
    const mahalliy = tekshir(forma, rasmlar)
    setXatolar(mahalliy)
    if (mahalliy) return
    setYuborilmoqda(true)
    try {
      const body = new FormData()
      body.append('sarlavha', forma.sarlavha.trim())
      body.append('tavsif', forma.tavsif.trim())
      if (forma.ariza_id) body.append('ariza_id', forma.ariza_id)
      else body.append('kategoriya_id', forma.kategoriya_id)
      if (forma.narx !== '') body.append('narx', forma.narx)
      rasmlar.forEach((r) => body.append('rasmlar', r.fayl))
      saqlandi(await api('/ishlarim/', { method: 'POST', body }))
    } catch (err) {
      setXatolar(formaXatolari(err))
      setYuborilmoqda(false)
    }
  }

  return (
    <form className="ish-forma" onSubmit={yubor} noValidate aria-labelledby="ish-forma-sarlavha">
      <h3 id="ish-forma-sarlavha">Yangi ish</h3>
      <UmumiyXato xatolar={xatolar} />
      <RasmTanlash id="ish-rasmlari" rasmlar={rasmlar} ozgar={rasmlarOzgardi} soni={RASM_SONI}
        xato={[xatolar?.rasmlar, xatolar?.rasmlar_fayllar].flat().filter(Boolean).join(' ')}
        yorliq="Rasmlar" izoh="Birinchi rasm muqova bo'ladi. Ishdan oldin va keyingi rasmlar ayniqsa yaxshi ishlaydi." />
      <IshMaydonlari forma={forma} setForma={formaOzgardi} xatolar={xatolar} xizmatlar={xizmatlar} arizalar={arizalar} />
      <div className="ish-forma__tugmalar">
        <button type="submit" className="tugma tugma--asosiy" disabled={yuborilmoqda}>
          {yuborilmoqda ? 'Yuklanmoqda…' : 'Ishni qo\'shish'}
        </button>
        <button type="button" className="tugma tugma--matn" onClick={bekor} disabled={yuborilmoqda}>Bekor qilish</button>
      </div>
    </form>
  )
}

function IshTahriri({ ish, xizmatlar, saqlandi, yangilandi, bekor }) {
  const joriyAriza = ish.ariza_id ? {
    id: ish.ariza_id, kategoriya: ish.kategoriya, tavsif: ish.sarlavha, kelishilgan_narx: ish.narx, sana: ish.sana,
  } : null
  const arizalar = useBoglanadiganArizalar(joriyAriza)
  const [forma, setForma] = useState({
    ariza_id: ish.ariza_id ? String(ish.ariza_id) : '', kategoriya_id: String(ish.kategoriya.id),
    sarlavha: ish.sarlavha, tavsif: ish.tavsif, narx: ish.narx === null ? '' : String(Math.round(Number(ish.narx))),
  })
  const [xatolar, setXatolar] = useState(null)
  const [band, setBand] = useState(false)
  const [rasmXatosi, setRasmXatosi] = useState('')
  const formaOzgardi = (fn) => { setForma(fn); setXatolar(null) }

  const saqla = async (e) => {
    e.preventDefault()
    if (band) return
    const mahalliy = tekshir(forma, null)
    setXatolar(mahalliy)
    if (mahalliy) return
    setBand(true)
    try {
      const body = {
        sarlavha: forma.sarlavha.trim(), tavsif: forma.tavsif.trim(),
        narx: forma.narx === '' ? null : forma.narx,
        ariza_id: forma.ariza_id ? Number(forma.ariza_id) : null,
        ...(!forma.ariza_id && { kategoriya_id: forma.kategoriya_id }),
      }
      saqlandi(await api(`/ishlarim/${ish.id}/`, { method: 'PATCH', body }))
    } catch (err) {
      setXatolar(formaXatolari(err))
      setBand(false)
    }
  }

  const rasmAmal = async (fn) => {
    setBand(true)
    setRasmXatosi('')
    try {
      yangilandi(await fn())
    } catch (err) {
      setRasmXatosi(err.message)
    } finally {
      setBand(false)
    }
  }

  const rasmQosh = async (e) => {
    const fayllar = [...e.target.files]
    e.target.value = ''
    if (!fayllar.length) return
    const body = new FormData()
    // Telefon rasmlari yuborishdan oldin kichraytiriladi (tezroq yuklanadi, 5 MB chegarasiga urilmaydi)
    for (const f of await Promise.all(fayllar.map(rasmniKichraytir))) body.append('rasmlar', f)
    rasmAmal(() => api(`/ishlarim/${ish.id}/rasmlar/`, { method: 'POST', body }))
  }

  const rasmOchir = (rasm) => rasmAmal(() => api(`/ishlarim/${ish.id}/rasmlar/${rasm.id}/`, { method: 'DELETE' }))

  return (
    <form className="ish-forma ish-forma--tahrir" onSubmit={saqla} noValidate aria-label={`«${ish.sarlavha}»ni tahrirlash`}>
      <UmumiyXato xatolar={xatolar} />
      <div className="maydon">
        <span className="rasm-tanlash__yorliq" id={`ish-${ish.id}-rasmlar`}>Rasmlar</span>
        <small className="maydon__izoh">O'zgarishlar darhol saqlanadi. Kamida bitta rasm qolishi kerak.</small>
        <ul className="rasm-tanlash__royxat" aria-labelledby={`ish-${ish.id}-rasmlar`}>
          {ish.rasmlar.map((r, i) => (
            <li key={r.id}>
              <img src={r.kichik} alt={`${i + 1}-rasm`} />
              {ish.rasmlar.length > 1 && (
                <button type="button" className="rasm-tanlash__ochir" disabled={band} onClick={() => rasmOchir(r)}
                  aria-label={`${i + 1}-rasmni o'chirish`}><Belgi nomi="yopish" olcham={16} /></button>
              )}
            </li>
          ))}
        </ul>
        {ish.rasmlar.length < RASM_SONI && (
          <>
            <input id={`ish-${ish.id}-fayl`} type="file" accept="image/jpeg,image/png,image/webp" multiple
              className="sr-only" onChange={rasmQosh} disabled={band} />
            <label htmlFor={`ish-${ish.id}-fayl`} className="tugma tugma--chiziq rasm-tanlash__tugma">
              {band ? 'Yuklanmoqda…' : 'Rasm qo\'shish'}
            </label>
          </>
        )}
        {rasmXatosi && <small className="maydon__xato" role="alert">{rasmXatosi}</small>}
      </div>
      <IshMaydonlari forma={forma} setForma={formaOzgardi} xatolar={xatolar} xizmatlar={xizmatlar} arizalar={arizalar} />
      <div className="ish-forma__tugmalar">
        <button type="submit" className="tugma tugma--asosiy" disabled={band}>Saqlash</button>
        <button type="button" className="tugma tugma--matn" onClick={bekor}>Bekor qilish</button>
      </div>
    </form>
  )
}
