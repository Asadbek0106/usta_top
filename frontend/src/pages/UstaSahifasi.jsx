import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { api, formaXatolari } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import IshGalereyasi from '../components/IshGalereyasi'
import Maydon, { UmumiyXato } from '../components/Maydon'
import RasmTanlash from '../components/RasmTanlash'
import { Yulduzlar } from '../components/Reyting'
import Sahifalash from '../components/Sahifalash'
import SevimliTugma from '../components/SevimliTugma'
import TekshirilganBelgi from '../components/TekshirilganBelgi'
import UstaJavobi from '../components/UstaJavobi'
import { boshHarflar, javobVaqtiMatni, oyYil, sana, somda } from '../components/utils'
import Yuklanmoqda, { XatoBlok } from '../components/Yuklanmoqda'
import { useSarlavha } from '../hooks/useSarlavha'
import { useSorov } from '../hooks/useSorov'

export default function UstaSahifasi() {
  const { id } = useParams()
  // key={id}: boshqa ustaga o'tilganda sahifa holati (sharhlar sahifasi, forma) to'liq yangilanadi
  return <UstaTafsiloti key={id} id={id} />
}

function UstaTafsiloti({ id }) {
  const { user } = useAuth()
  const { data: usta, xato, qaytaYukla, ozgartir } = useSorov(`/ustalar/${id}/`)
  const [sahifa, setSahifa] = useState(1)
  const sharhlar = useSorov(usta ? `/ustalar/${id}/sharhlar/` : null, { page: sahifa > 1 ? sahifa : '' })
  // Portfolio faqat bor bo'lsa so'raladi: ishi yo'q ustada bo'lim umuman ko'rinmaydi
  const ishlar = useSorov(usta?.ishlar_soni > 0 ? `/ustalar/${id}/ishlar/` : null)
  useSarlavha(usta?.ism ?? (xato?.status === 404 ? 'Usta topilmadi' : 'Usta'))

  if (xato?.status === 404) {
    return (
      <div className="bosh">
        <h1>Usta topilmadi</h1>
        <p>Bunday usta yo'q yoki uning profili hali tasdiqlanmagan.</p>
        <Link to="/" className="tugma tugma--asosiy">Ustalar ro'yxatiga qaytish</Link>
      </div>
    )
  }
  if (xato) return <XatoBlok xato={xato} qaytaUrinish={qaytaYukla} />
  if (!usta) return <Yuklanmoqda />

  const engArzon = usta.xizmatlar.length ? Math.min(...usta.xizmatlar.map((x) => Number(x.narx_dan))) : null
  const engKopTajriba = usta.xizmatlar.length ? Math.max(...usta.xizmatlar.map((x) => x.tajriba)) : 0
  const javobVaqti = javobVaqtiMatni(usta.javob_vaqti)

  return (
    <div className="usta-sahifa">
      <Link to="/" className="orqaga">Barcha ustalar</Link>

      <header className="usta-sahifa__tepa">
        <span className="avatar avatar--katta" aria-hidden="true">{boshHarflar(usta.ism)}</span>
        <div className="usta-sahifa__kim">
          <h1>{usta.ism || 'Ismsiz usta'}</h1>
          <p className="usta-sahifa__shahar">
            <TekshirilganBelgi matnli />
            <span>{usta.shahar.nomi}</span>
            <span>{usta.xizmatlar.map((x) => x.kategoriya.nomi).join(', ')}</span>
            {usta.yaratilgan && <span>{oyYil(usta.yaratilgan)}dan beri platformada</span>}
          </p>
          {javobVaqti && (
            <p className="usta-sahifa__javob">
              <span className="usta-sahifa__javob-nuqta" aria-hidden="true" />
              Odatda {javobVaqti} narx aytadi
            </p>
          )}
        </div>
        {user && user.telefon !== usta.telefon && (
          <div className="usta-sahifa__belgilar">
            <SevimliTugma ustaId={usta.id} sevimli={usta.sevimli} ozgardi={(v) => ozgartir((u) => ({ ...u, sevimli: v }))} />
          </div>
        )}
      </header>

      <dl className="korsatkichlar">
        <div>
          <dt>Reyting</dt>
          <dd>
            {usta.reyting !== null
              ? <>{Number(usta.reyting).toFixed(1)} <Yulduzlar baho={usta.reyting} /></>
              : 'Yangi usta'}
            {usta.sharhlar_soni > 0 && <small>{usta.sharhlar_soni} ta sharh</small>}
          </dd>
        </div>
        <div>
          <dt>Platformada bajargan</dt>
          <dd>{usta.bajarilgan_soni > 0 ? `${usta.bajarilgan_soni} ta ish` : 'Hali yo\'q'}</dd>
        </div>
        <div>
          <dt>Tajriba</dt>
          <dd>{engKopTajriba ? `${engKopTajriba} yil` : '1 yildan kam'}</dd>
        </div>
        <div>
          <dt>Narxlar</dt>
          <dd>{engArzon !== null ? `${somda(engArzon)} dan` : '—'}</dd>
        </div>
      </dl>

      <div className="usta-sahifa__ustunlar">
        <div>
          {usta.tavsif && (
            <section className="usta-bolim">
              <h2>Usta haqida</h2>
              <p className="usta-sahifa__tavsif">{usta.tavsif}</p>
            </section>
          )}

          {usta.ishlar_soni > 0 && (
            <section className="usta-bolim" aria-labelledby="ishlar-sarlavha">
              <h2 id="ishlar-sarlavha">Bajargan ishlari <span className="xira">({usta.ishlar_soni})</span></h2>
              <XatoBlok xato={ishlar.xato} qaytaUrinish={ishlar.qaytaYukla} />
              {ishlar.data ? <IshGalereyasi ishlar={ishlar.data} /> : !ishlar.xato && <IshlarSkeleti soni={usta.ishlar_soni} />}
            </section>
          )}

          <section className="usta-bolim">
            <h2>Xizmatlar va narxlar</h2>
            <ul className="xizmatlar-royxat">
              {usta.xizmatlar.map((x) => (
                <li key={x.id}>
                  <span className="xizmatlar-royxat__nomi">{x.kategoriya.nomi}</span>
                  <span className="xira">{x.tajriba ? `${x.tajriba} yil tajriba` : '1 yildan kam tajriba'}</span>
                  <strong>{somda(x.narx_dan)} dan</strong>
                </li>
              ))}
            </ul>
            <p className="xira xizmatlar-royxat__izoh">
              Bu boshlang'ich narx. Aniq narxni usta arizangiz va rasmlarga qarab aytadi.
            </p>
          </section>

          <section className="usta-bolim">
            <h2>Mijozlar fikri{usta.sharhlar_soni > 0 && <span className="xira"> ({usta.sharhlar_soni})</span>}</h2>
            <XatoBlok xato={sharhlar.xato} qaytaUrinish={sharhlar.qaytaYukla} />
            {sharhlar.data?.count === 0 && <p className="xira">Bu usta hali baholanmagan.</p>}
            <ul className={`sharhlar${sharhlar.yangilanmoqda ? ' ustalar--yangilanmoqda' : ''}`}>
              {sharhlar.data?.results.map((s) => (
                <li key={s.id}>
                  <div className="sharh__tepa">
                    <span className="avatar avatar--kichik avatar--och" aria-hidden="true">{boshHarflar(s.mijoz)}</span>
                    <span>
                      <strong>{s.mijoz || 'Mijoz'}</strong>
                      <small className="xira">{s.ish ? `${s.ish}, ` : ''}<time dateTime={s.yaratilgan}>{sana(s.yaratilgan)}</time></small>
                    </span>
                    <Yulduzlar baho={s.baho} />
                  </div>
                  <p className="sharh__tasdiq">Platforma orqali bajarilgan ish</p>
                  {s.matn && <p>{s.matn}</p>}
                  {s.usta_javobi && <UstaJavobi matn={s.usta_javobi} vaqt={s.javob_vaqti} />}
                </li>
              ))}
            </ul>
            {sharhlar.data && <Sahifalash sahifa={sahifa} jami={sharhlar.data.count} ozgartir={setSahifa} />}
          </section>
        </div>

        <ArizaFormasi usta={usta} />
      </div>
    </div>
  )
}

// ListField xatosi ro'yxat ({0: [...], 1: [...]}) yoki oddiy massiv ko'rinishida keladi
const rasmXatosi = (x) => (x ? [x].flat().flatMap((v) => (typeof v === 'object' ? Object.values(v).flat() : v)).join(' ') : '')

function ArizaFormasi({ usta }) {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [forma, setForma] = useState({ kategoriya: usta.xizmatlar[0]?.kategoriya.id ?? '', tavsif: '', manzil: '' })
  const [rasmlar, setRasmlar] = useState([])
  const [xatolar, setXatolar] = useState(null)
  const [yuborilmoqda, setYuborilmoqda] = useState(false)

  if (!user) {
    return (
      <aside className="ariza-forma">
        <h2>Ariza qoldirish</h2>
        <p className="ariza-forma__lid">Ishni tasvirlab, rasm biriktirasiz. Usta ularni ko'rib, narx aytadi.</p>
        <Link to="/kirish" state={{ keyin: `/ustalar/${usta.id}` }} className="tugma tugma--asosiy tugma--keng">Ariza yozish uchun kirish</Link>
        <p className="xira ariza-forma__past">Hisobingiz yo'qmi? <Link to="/royxatdan-otish">Ro'yxatdan o'ting</Link></p>
        <TolovIzohi />
      </aside>
    )
  }
  if (user.telefon === usta.telefon) {
    return (
      <aside className="ariza-forma">
        <h2>Bu sizning profilingiz</h2>
        <p>Mijozlar sizga shu sahifa orqali ariza qoldiradi.</p>
        <Link to="/usta-profilim" className="tugma tugma--ikkinchi">Profilni tahrirlash</Link>
      </aside>
    )
  }

  const ozgar = (e) => setForma({ ...forma, [e.target.name]: e.target.value })

  // Oddiy xatolarni serverga bormasdan ko'rsatamiz; qolganini (masalan, kategoriya mosligi) backend tekshiradi
  const tekshir = () => {
    const x = {}
    if (!forma.tavsif.trim()) x.tavsif = 'Qanday ish kerakligini yozing.'
    if (!forma.manzil.trim()) x.manzil = 'Manzilni kiriting.'
    return Object.keys(x).length ? x : null
  }

  const yuborish = async (e) => {
    e.preventDefault()
    if (yuborilmoqda) return
    const mahalliy = tekshir()
    setXatolar(mahalliy)
    if (mahalliy) return
    setYuborilmoqda(true)
    try {
      // Rasmlar bo'lgani uchun JSON emas, multipart/form-data yuboriladi
      const body = new FormData()
      body.append('usta', usta.id)
      body.append('kategoriya', forma.kategoriya)
      body.append('tavsif', forma.tavsif.trim())
      body.append('manzil', forma.manzil.trim())
      rasmlar.forEach((r) => body.append('rasmlar', r.fayl))
      await api('/arizalar/', { method: 'POST', body })
      navigate('/arizalarim', {
        state: { xabar: "Ariza yuborildi. Usta ishni ko'rib narx taklif qiladi — narxga rozi bo'lsangiz, ish boshlanadi." },
      })
    } catch (err) {
      setXatolar(err.status === 429 ? { detail: "Juda ko'p ariza yuborildi. Birozdan keyin urinib ko'ring." } : formaXatolari(err))
      setYuborilmoqda(false)
    }
  }

  return (
    <aside className="ariza-forma">
      <h2>Ariza qoldirish</h2>
      <form onSubmit={yuborish} noValidate>
        <UmumiyXato xatolar={xatolar} />
        <Maydon nomi="kategoriya" yorliq="Ish turi" xatolar={xatolar}>
          <select name="kategoriya" value={forma.kategoriya} onChange={ozgar}>
            {usta.xizmatlar.map((x) => <option key={x.kategoriya.id} value={x.kategoriya.id}>{x.kategoriya.nomi}</option>)}
          </select>
        </Maydon>
        <Maydon nomi="tavsif" yorliq="Nima qilish kerak?" xatolar={xatolar}>
          <textarea name="tavsif" rows={4} value={forma.tavsif} onChange={ozgar} maxLength={2000}
            placeholder="Masalan: oshxonadagi kran oqyapti, almashtirish kerak" required />
        </Maydon>
        <Maydon nomi="manzil" yorliq="Manzil" xatolar={xatolar}>
          <input name="manzil" value={forma.manzil} onChange={ozgar} maxLength={255} autoComplete="street-address"
            placeholder="Tuman, ko'cha, uy" required />
        </Maydon>
        <RasmTanlash rasmlar={rasmlar} ozgar={setRasmlar} xato={rasmXatosi(xatolar?.rasmlar)} />
        <button type="submit" className="tugma tugma--asosiy tugma--keng" disabled={yuborilmoqda}>
          {yuborilmoqda ? 'Yuborilmoqda…' : 'Ariza yuborish'}
        </button>
        <TolovIzohi />
      </form>
    </aside>
  )
}

// Ariza yuborishdan oldingi asosiy savollarga javob: qancha, qachon va qanday to'lanadi
function TolovIzohi() {
  return (
    <ul className="tolov-izohi">
      <li>Ariza yuborish bepul, hech narsa to'lamaysiz.</li>
      <li>Narxni usta aytadi, siz rozi bo'lmaguningizcha ish boshlanmaydi.</li>
      <li>To'lov ish bajarilgach, ustaga naqd yoki karta orqali.</li>
      <li>Manzilingizni faqat shu usta ko'radi.</li>
    </ul>
  )
}

function IshlarSkeleti({ soni }) {
  return (
    <ul className="ishlar" aria-hidden="true">
      {Array.from({ length: Math.min(soni, 3) }, (_, i) => (
        <li key={i}><span className="ish-karta"><span className="ish-karta__rasm skelet" /></span></li>
      ))}
    </ul>
  )
}
