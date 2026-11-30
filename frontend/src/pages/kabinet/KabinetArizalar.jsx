import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { api } from '../../api/client'
import Belgi from '../../components/Belgi'
import Varaq from '../../components/Varaq'
import { somda } from '../../components/utils'
import Yuklanmoqda, { XatoBlok } from '../../components/Yuklanmoqda'
import { useSarlavha } from '../../hooks/useSarlavha'
import ArizaTafsiloti from './ArizaTafsiloti'
import { KANBAN_CHEGARASI, useUstaArizalari } from './useUstaArizalari'

// Ustunlar — ariza holatlari (backend OTISHLAR). Yangi ustun yaratilmaydi: faqat mavjud holatlar.
const USTUNLAR = [
  { status: 'yangi', nomi: 'Yangi', izoh: 'Narx aytishingiz kerak' },
  { status: 'narx_taklif', nomi: 'Narx aytilgan', izoh: 'Mijoz javobini kutyapti' },
  { status: 'qabul', nomi: 'Ishda', izoh: 'Narx kelishilgan' },
  { status: 'bajarildi', nomi: 'Bajarildi', izoh: 'Yakunlangan ishlar' },
]

// Usta o'zi qila oladigan o'tishlar. narx_taklif → qabul faqat mijoz roziligi bilan bo'ladi,
// bekor qilish esa sudrab emas, varaqdagi tugma va tasdiq orqali (tasodifan bo'lib qolmasin).
const USTA_OTISHLARI = { yangi: 'narx_taklif', qabul: 'bajarildi' }
const ruxsatmi = (dan, ga) => USTA_OTISHLARI[dan] === ga

const kutishMatni = (iso) => {
  const daqiqa = Math.max(0, Math.round((Date.now() - new Date(iso)) / 60000))
  if (daqiqa < 60) return `${daqiqa} daqiqa`
  const soat = Math.round(daqiqa / 60)
  return soat < 48 ? `${soat} soat` : `${Math.round(soat / 24)} kun`
}

export default function KabinetArizalar() {
  useSarlavha('Arizalar — kabinet')
  const [params, setParams] = useSearchParams()
  const { arizalar, jami, xato, yuklanmoqda, qaytaYukla, almashtir } = useUstaArizalari()
  const [sudralgan, setSudralgan] = useState(null)
  const [ustida, setUstida] = useState(null)
  const [yakunlash, setYakunlash] = useState(null) // sudrab "Bajarildi"ga tashlangan ariza — tasdiq kutilmoqda
  const [band, setBand] = useState(false)
  const [amalXato, setAmalXato] = useState('')
  const [elon, setElon] = useState('') // ekran o'quvchi uchun: "Ariza Ishda ustuniga o'tdi"

  // Tanlangan ariza URL'da: havola orqali to'g'ridan-to'g'ri ochiladi, "orqaga" varaqni yopadi
  const tanlanganId = Number(params.get('ariza')) || null
  const narxgaFokus = params.get('qadam') === 'narx'
  const bekorKorinadi = params.get('bekor') === '1'
  const tanlangan = arizalar?.find((a) => a.id === tanlanganId) ?? null

  const och = (ariza, qadam) => {
    const p = new URLSearchParams(params)
    p.set('ariza', ariza.id)
    if (qadam) p.set('qadam', qadam)
    else p.delete('qadam')
    setParams(p)
  }
  const yop = () => {
    const id = tanlanganId
    const p = new URLSearchParams(params)
    p.delete('ariza')
    p.delete('qadam')
    setParams(p)
    // Varaq havola yoki sudrash orqali ochilgan bo'lsa, fokus qaytadigan tugma yo'q — kartaning o'ziga qaytamiz
    requestAnimationFrame(() => {
      if (document.activeElement === document.body) document.querySelector(`[data-ariza="${id}"]`)?.focus()
    })
  }
  const bekorniAlmashtir = () => {
    const p = new URLSearchParams(params)
    if (bekorKorinadi) p.delete('bekor')
    else p.set('bekor', '1')
    setParams(p, { replace: true })
  }

  const yangilandi = (ariza) => {
    almashtir(ariza)
    setElon(`${ariza.kategoriya}: ${ariza.status_nomi.toLowerCase()}`)
  }

  // Optimistik yakunlash: karta darhol "Bajarildi"ga o'tadi, server rad etsa joyiga qaytadi
  const bajarildiDeb = async (ariza) => {
    setBand(true)
    setAmalXato('')
    almashtir({ ...ariza, status: 'bajarildi', status_nomi: 'Bajarildi' })
    try {
      yangilandi(await api(`/arizalar/${ariza.id}/bajarildi/`, { method: 'POST', body: {} }))
    } catch (e) {
      almashtir(ariza)
      setAmalXato(`«${ariza.kategoriya}» o'tkazilmadi: ${e.message}`)
    } finally {
      setBand(false)
      setYakunlash(null)
    }
  }

  const tashlandi = (status) => {
    const ariza = sudralgan
    setSudralgan(null)
    setUstida(null)
    if (!ariza || !ruxsatmi(ariza.status, status)) return
    if (status === 'narx_taklif') och(ariza, 'narx') // narxsiz taklif bo'lmaydi — forma ochiladi
    if (status === 'bajarildi') setYakunlash(ariza)
  }

  if (xato) return <XatoBlok xato={xato} qaytaUrinish={qaytaYukla} />
  if (!arizalar && yuklanmoqda) return <Yuklanmoqda matn="Arizalar yuklanmoqda…" />

  const guruh = (status) => {
    const r = arizalar.filter((a) => a.status === status)
    // Yangi arizalar — eng uzoq kutayotgani birinchi; qolganlari — oxirgi o'zgarish bo'yicha
    return status === 'yangi'
      ? r.sort((a, b) => new Date(a.yaratilgan) - new Date(b.yaratilgan))
      : r.sort((a, b) => new Date(b.yangilangan) - new Date(a.yangilangan))
  }
  const bekorlar = guruh('bekor')

  return (
    <div className="kanban-sahifa">
      <header className="sahifa-tepa">
        <div>
          <h1>Arizalar</h1>
          <p className="xira">Kartani keyingi ustunga sudrang yoki kartadagi tugmani bosing.</p>
        </div>
        <button type="button" className="tugma tugma--chiziq" aria-pressed={bekorKorinadi} onClick={bekorniAlmashtir}>
          {bekorKorinadi ? 'Bekor qilinganlarni yashirish' : `Bekor qilinganlar (${bekorlar.length})`}
        </button>
      </header>

      {jami > KANBAN_CHEGARASI && (
        <p className="xabar xabar--kutish">Eng yangi {KANBAN_CHEGARASI} ta ariza ko'rsatilmoqda (jami {jami} ta).</p>
      )}
      {amalXato && <p className="xabar xabar--xato" role="alert">{amalXato}</p>}
      <p className="sr-only" role="status" aria-live="polite">{elon}</p>

      {arizalar.length === 0 ? (
        <div className="bosh">
          <p><strong>Hozircha ariza yo'q.</strong> Mijoz sizga ariza yuborganda shu yerda «Yangi» ustunida chiqadi.</p>
          <p className="xira">Ish rasmlari bor ustalarni mijozlar ko'proq tanlaydi — portfolioga ish qo'shishingiz mumkin.</p>
        </div>
      ) : (
        <div className={`kanban${sudralgan ? ' kanban--sudralmoqda' : ''}`}>
          {[...USTUNLAR, ...(bekorKorinadi ? [{ status: 'bekor', nomi: 'Bekor qilingan', izoh: '' }] : [])].map((u) => {
            const kartalar = u.status === 'bekor' ? bekorlar : guruh(u.status)
            const mumkin = sudralgan && ruxsatmi(sudralgan.status, u.status)
            return (
              <section key={u.status} aria-labelledby={`ustun-${u.status}`}
                className={`kanban__ustun${mumkin ? ' kanban__ustun--mumkin' : ''}${ustida === u.status && mumkin ? ' kanban__ustun--ustida' : ''}${sudralgan && !mumkin && sudralgan.status !== u.status ? ' kanban__ustun--yopiq' : ''}`}
                onDragOver={(e) => { if (mumkin) { e.preventDefault(); setUstida(u.status) } }}
                onDragLeave={() => setUstida((x) => (x === u.status ? null : x))}
                onDrop={(e) => { e.preventDefault(); tashlandi(u.status) }}>
                <header className="kanban__tepa">
                  <h2 id={`ustun-${u.status}`}>
                    <span className={`nuqta nuqta--${u.status}`} aria-hidden="true" />
                    {u.nomi} <span className="kanban__soni">{kartalar.length}</span>
                  </h2>
                  {u.izoh && <p className="xira">{u.izoh}</p>}
                </header>
                {kartalar.length === 0 ? (
                  <p className="kanban__bosh">{mumkin ? 'Shu yerga tashlang' : "Bo'sh"}</p>
                ) : (
                  <ul className="kanban__royxat">
                    {kartalar.map((a) => (
                      <KanbanKarta key={a.id} ariza={a} band={band} och={och} setYakunlash={setYakunlash}
                        sudrash={(e) => { e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', String(a.id)); setSudralgan(a) }}
                        tugadi={() => { setSudralgan(null); setUstida(null) }} />
                    ))}
                  </ul>
                )}
              </section>
            )
          })}
        </div>
      )}

      <Varaq ochiq={Boolean(tanlangan)} yopish={yop} keng sarlavha={tanlangan ? `Ariza: ${tanlangan.kategoriya}` : ''}>
        {tanlangan && <ArizaTafsiloti key={tanlangan.id} ariza={tanlangan} yangila={yangilandi} narxgaFokus={narxgaFokus} />}
      </Varaq>

      <Varaq ochiq={Boolean(yakunlash)} yopish={() => setYakunlash(null)} sarlavha="Ish bajarildimi?"
        pastki={
          <>
            <button type="button" className="tugma tugma--matn" onClick={() => setYakunlash(null)}>Yo'q</button>
            <button type="button" className="tugma tugma--asosiy" disabled={band} onClick={() => bajarildiDeb(yakunlash)}>
              Ha, bajarildi
            </button>
          </>
        }>
        {yakunlash && (
          <p>«{yakunlash.kategoriya}» ({yakunlash.mijoz.ism}) bajarildi deb belgilanadi. Bu qaytarilmaydi,
            mijoz shundan keyin baho qo'ya oladi.</p>
        )}
      </Varaq>
    </div>
  )
}

function KanbanKarta({ ariza, band, och, setYakunlash, sudrash, tugadi }) {
  const keyingi = USTA_OTISHLARI[ariza.status]
  const narx = ariza.kelishilgan_narx ?? ariza.taklif_narx
  return (
    <li className="kkarta" draggable={Boolean(keyingi)} onDragStart={sudrash} onDragEnd={tugadi}>
      {keyingi && <Belgi nomi="tortish" olcham={16} className="kkarta__tutqich" />}
      <h3 className="kkarta__nomi">
        {/* Butun karta shu tugma orqali ochiladi (::after bilan cho'zilgan), ichki tugmalar ustida turadi */}
        <button type="button" className="kkarta__och" data-ariza={ariza.id} onClick={() => och(ariza)}>{ariza.kategoriya}</button>
      </h3>
      <p className="kkarta__tavsif">{ariza.tavsif}</p>
      <p className="kkarta__meta">
        <span>{ariza.mijoz.ism}</span>
        {narx != null && <strong>{somda(narx)}</strong>}
      </p>
      <p className="kkarta__belgilar xira">
        {ariza.status === 'yangi' && <span><Belgi nomi="bugun" olcham={14} /> {kutishMatni(ariza.yaratilgan)} kutmoqda</span>}
        {ariza.rasmlar.length > 0 && <span><Belgi nomi="rasm" olcham={14} /> {ariza.rasmlar.length}</span>}
        {ariza.usta_eslatmasi && <span><Belgi nomi="eslatma" olcham={14} /> eslatma</span>}
      </p>
      {ariza.status === 'yangi' && (
        <button type="button" className="tugma tugma--asosiy kkarta__amal" onClick={() => och(ariza, 'narx')}>Narx aytish</button>
      )}
      {ariza.status === 'qabul' && (
        <button type="button" className="tugma tugma--chiziq kkarta__amal" disabled={band} onClick={() => setYakunlash(ariza)}>
          Bajarildi deb belgilash
        </button>
      )}
    </li>
  )
}
