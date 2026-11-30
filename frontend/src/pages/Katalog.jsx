import { useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext'
import Belgi from '../components/Belgi'
import Reyting from '../components/Reyting'
import Sahifalash from '../components/Sahifalash'
import SevimliTugma from '../components/SevimliTugma'
import TekshirilganBelgi from '../components/TekshirilganBelgi'
import Varaq from '../components/Varaq'
import { boshHarflar, somda, useMalumotnoma } from '../components/utils'
import { XatoBlok } from '../components/Yuklanmoqda'
import { useSarlavha } from '../hooks/useSarlavha'
import { useSorov } from '../hooks/useSorov'

const SARALASH = [
  { qiymat: '-reyting', nomi: 'Avval reytingi yuqori' },
  { qiymat: '-sharhlar_soni', nomi: "Avval sharhi ko'p" },
  { qiymat: 'eng_arzon', nomi: 'Avval arzonlari' },
  { qiymat: '-tajriba_yil', nomi: 'Avval tajribalilari' },
  { qiymat: '-yaratilgan', nomi: 'Avval yangilari' },
]
const NARXLAR = [100000, 200000, 300000, 500000]
// Bu kalitlar "filtr" hisoblanadi; page va ordering — yo'q (ular "tozalash" tugmasini chiqarmaydi)
const FILTR_KALITLARI = ['search', 'kategoriya', 'shahar', 'narx_max', 'reyting_min', 'ishlar_bor']

export default function Katalog() {
  useSarlavha(null)
  const { user } = useAuth()
  const [params, setParams] = useSearchParams()
  const shaharlar = useMalumotnoma('shaharlar')
  const kategoriyalar = useMalumotnoma('kategoriyalar')
  const filtr = Object.fromEntries(params)
  const sahifa = Math.max(1, Number(filtr.page) || 1)
  const { data: natija, xato, yuklanmoqda, yangilanmoqda, qaytaYukla, ozgartir: natijaniOzgartir } = useSorov('/ustalar/', filtr)
  const sevimliOzgardi = (id) => (qiymat) => natijaniOzgartir((n) => ({
    ...n, results: n.results.map((u) => (u.id === id ? { ...u, sevimli: qiymat } : u)),
  }))

  // Qidiruv maydoni URL bilan sinxron: "orqaga" bosilsa yoki filtr tozalansa matn ham yangilanadi
  const urlQidiruv = params.get('search') ?? ''
  const [qidiruv, setQidiruv] = useState(urlQidiruv)
  const [oldingiUrl, setOldingiUrl] = useState(urlQidiruv)
  if (urlQidiruv !== oldingiUrl) {
    setOldingiUrl(urlQidiruv)
    setQidiruv(urlQidiruv)
  }

  // Filtr o'zgarsa birinchi sahifaga qaytiladi; URL'da saqlanadi — havolani ulashish mumkin
  const ozgartir = (yangi, { sahifaniSaqla = false } = {}) => {
    const keyingi = { ...filtr, ...(sahifaniSaqla ? {} : { page: '' }), ...yangi }
    setParams(Object.fromEntries(Object.entries(keyingi).filter(([, v]) => v !== '' && v != null)))
  }

  const sahifaniOzgartir = (p) => {
    ozgartir({ page: p > 1 ? p : '' }, { sahifaniSaqla: true })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  // Qidiruvdan keyin natijalarga o'tkaziladi: telefonda katalog hero'dan ancha pastda
  const natijalarRef = useRef(null)
  const natijalargaOt = () => {
    const sekin = !window.matchMedia('(prefers-reduced-motion: reduce)').matches
    requestAnimationFrame(() => natijalarRef.current?.scrollIntoView({ behavior: sekin ? 'smooth' : 'auto', block: 'start' }))
  }
  const [filtrVaraq, setFiltrVaraq] = useState(false)

  const filtrBor = FILTR_KALITLARI.some((k) => filtr[k])
  // Qidiruv va shahar hero'da ko'rinib turadi — "Filtrlar" tugmasidagi son faqat yon paneldagilarni sanaydi
  const panelFiltrlariSoni = ['narx_max', 'reyting_min', 'ishlar_bor'].filter((k) => filtr[k]).length
  const tozalash = () => setParams(filtr.ordering ? { ordering: filtr.ordering } : {})

  const filtrMaydonlari = (p) => (
    <>
      <div className="filtr">
        <label htmlFor={`${p}narx_max`}>Narx</label>
        <select id={`${p}narx_max`} value={filtr.narx_max ?? ''} onChange={(e) => ozgartir({ narx_max: e.target.value })}>
          <option value="">Farqi yo'q</option>
          {NARXLAR.map((n) => <option key={n} value={n}>{somda(n)} gacha</option>)}
        </select>
      </div>

      <div className="filtr">
        <label htmlFor={`${p}reyting_min`}>Reyting</label>
        <select id={`${p}reyting_min`} value={filtr.reyting_min ?? ''} onChange={(e) => ozgartir({ reyting_min: e.target.value })}>
          <option value="">Har qanday</option>
          <option value="4.5">4.5 va yuqori</option>
          <option value="4">4.0 va yuqori</option>
        </select>
      </div>

      <div className="filtr filtr--keng">
        <label htmlFor={`${p}saralash`}>Tartib</label>
        <select id={`${p}saralash`} value={filtr.ordering ?? '-reyting'} onChange={(e) => ozgartir({ ordering: e.target.value })}>
          {SARALASH.map((s) => <option key={s.qiymat} value={s.qiymat}>{s.nomi}</option>)}
        </select>
      </div>

      <label className="belgilash filtr--keng">
        <input type="checkbox" checked={filtr.ishlar_bor === 'true'}
          onChange={(e) => ozgartir({ ishlar_bor: e.target.checked ? 'true' : '' })} />
        <span>Faqat ish rasmlari borlar</span>
      </label>
    </>
  )
  const tanlanganKategoriya = kategoriyalar.find((k) => k.slug === filtr.kategoriya)

  return (
    <>
      <section className="hero" aria-labelledby="hero-sarlavha">
        <div className="hero__ichki">
          <div className="hero__matn">
            <h1 id="hero-sarlavha">Uyingizdagi ishni kimga topshirasiz?</h1>
            <p className="hero__lid">
              Tekshirilgan santexnik, elektrik, kafelchi va boshqa ustalar. Ishning rasmini yuborasiz,
              usta narxini oldindan aytadi.
            </p>

            <form role="search" className="hero__qidiruv"
              onSubmit={(e) => { e.preventDefault(); ozgartir({ search: qidiruv.trim() }); natijalargaOt() }}>
              <label className="hero__maydon">
                <span>Usta yoki ish</span>
                <input id="qidiruv" type="search" value={qidiruv} onChange={(e) => setQidiruv(e.target.value)}
                  placeholder="Masalan, kran yoki Jasur" enterKeyHint="search" />
              </label>
              <label className="hero__maydon hero__maydon--shahar">
                <span>Shahar</span>
                <select value={filtr.shahar ?? ''} onChange={(e) => ozgartir({ shahar: e.target.value })}>
                  <option value="">Barcha shaharlar</option>
                  {shaharlar.map((s) => <option key={s.id} value={s.id}>{s.nomi}</option>)}
                </select>
              </label>
              <button type="submit" className="tugma tugma--asosiy hero__tugma">Usta topish</button>
            </form>

            <div className="kategoriyalar" role="group" aria-label="Ish turi">
              <button
                type="button"
                className={`chip${!filtr.kategoriya ? ' chip--tanlangan' : ''}`}
                aria-pressed={!filtr.kategoriya}
                onClick={() => ozgartir({ kategoriya: '' })}
              >
                Barcha ishlar
              </button>
              {kategoriyalar.map((k) => (
                <button
                  key={k.id}
                  type="button"
                  className={`chip${filtr.kategoriya === k.slug ? ' chip--tanlangan' : ''}`}
                  aria-pressed={filtr.kategoriya === k.slug}
                  onClick={() => ozgartir({ kategoriya: k.slug })}
                >
                  {k.nomi}
                </button>
              ))}
            </div>
          </div>

          <NarxTaklifiNamuna />
        </div>
        <div className="reflektor" aria-hidden="true" />
      </section>


      <section className="qadamlar" aria-labelledby="qadamlar-sarlavha">
        <h2 id="qadamlar-sarlavha">Qanday ishlaydi</h2>
        <ol className="qadamlar__royxat">
          <li>
            <h3>Ishni tasvirlang</h3>
            <p>Ustani tanlab, ishni yozasiz va 5 tagacha rasm biriktirasiz.</p>
          </li>
          <li>
            <h3>Narx oling</h3>
            <p>Usta rasmlarga qarab narx aytadi. To'g'ri kelmasa, boshqasini so'raysiz.</p>
          </li>
          <li>
            <h3>Rozi bo'ling</h3>
            <p>Narxni tasdiqlaganingizdan keyin usta ishni boshlaydi, narx o'zgarmaydi.</p>
          </li>
          <li>
            <h3>To'lang va baholang</h3>
            <p>Ish bajarilgach ustaga naqd yoki karta orqali to'laysiz va baho qo'yasiz.</p>
          </li>
        </ol>
      </section>

      <ul className="kafolatlar" aria-label="Nega Usta">
        <li><Belgi nomi="tasdiq" /><strong>Har bir usta tekshiriladi.</strong> Profil admin tasdiqlagandan keyingina katalogda chiqadi.</li>
        <li><Belgi nomi="tasdiq" /><strong>Narx oldindan kelishiladi.</strong> Usta rasmga qarab narx aytadi, rozi bo'lsangiz ish boshlanadi.</li>
        <li><Belgi nomi="tasdiq" /><strong>Baholar haqiqiy.</strong> Sharhni faqat ishi bajarilgan mijoz qoldira oladi.</li>
        <li><Belgi nomi="tasdiq" /><strong>Oldindan to'lov yo'q.</strong> Ish bajarilgach, ustaga naqd yoki karta orqali to'laysiz.</li>
      </ul>

      <div className="katalog" id="katalog">
        <aside className="filtrlar" aria-label="Filtrlar">
          <h2 className="filtrlar__sarlavha">Saralash</h2>
          {filtrMaydonlari('')}
          {filtrBor && (
            <button type="button" className="tugma tugma--matn filtrlar__tozalash" onClick={tozalash}>
              Filtrlarni tozalash
            </button>
          )}
        </aside>

        <section className="natijalar" ref={natijalarRef} aria-labelledby="natijalar-soni" aria-busy={yuklanmoqda}>
          <div className="natijalar__tepa">
            <h2 id="natijalar-soni" aria-live="polite">
              {natija ? `${natija.count} ta usta` : yuklanmoqda ? 'Qidirilmoqda…' : 'Ustalar'}
              {tanlanganKategoriya && natija && <span className="xira"> ({tanlanganKategoriya.nomi.toLowerCase()})</span>}
            </h2>
            <button type="button" className="tugma tugma--chiziq filtr-tugma" onClick={() => setFiltrVaraq(true)}
              aria-haspopup="dialog">
              <Belgi nomi="filtr" olcham={18} />
              Filtrlar{panelFiltrlariSoni > 0 && <span className="filtr-tugma__son">{panelFiltrlariSoni}</span>}
            </button>
          </div>

          <Varaq ochiq={filtrVaraq} yopish={() => setFiltrVaraq(false)} sarlavha="Filtrlar va tartib"
            pastki={
              <>
                {filtrBor && <button type="button" className="tugma tugma--matn" onClick={tozalash}>Tozalash</button>}
                <button type="button" className="tugma tugma--ikkinchi" onClick={() => setFiltrVaraq(false)}>
                  {natija ? `${natija.count} ta ustani ko'rsatish` : "Natijalarni ko'rsatish"}
                </button>
              </>
            }>
            <div className="filtrlar filtrlar--varaq">{filtrMaydonlari('v-')}</div>
          </Varaq>

          <XatoBlok xato={xato} qaytaUrinish={qaytaYukla} />
          {!natija && yuklanmoqda && <QatorSkeletlari />}

          {natija?.results.length === 0 && (
            <BoshNatija filtr={filtr} kategoriya={tanlanganKategoriya} tozalash={filtrBor ? tozalash : null} />
          )}

          {natija?.results.length > 0 && (
            <ol className={`ustalar${yangilanmoqda ? ' ustalar--yangilanmoqda' : ''}`}>
              {natija.results.map((u) => (
                <li key={u.id} className="usta-qator">
                  <span className="avatar" aria-hidden="true">{boshHarflar(u.ism)}</span>
                  <Link to={`/ustalar/${u.id}`} className="usta-qator__havola">
                    <span className="usta-qator__ism">
                      {u.ism || 'Ismsiz usta'}
                      <TekshirilganBelgi />
                    </span>
                    <span className="usta-qator__ish">{u.kategoriyalar.join(', ')}</span>
                    <span className="usta-qator__shahar">
                      {u.shahar}
                      {u.tajriba_yil > 0 && `, ${u.tajriba_yil} yil tajriba`}
                      {u.bajarilgan_soni > 0 && <span className="usta-qator__bajarilgan">{u.bajarilgan_soni} ta ish bajargan</span>}
                    </span>
                  </Link>
                  {u.muqovalar?.length > 0 && (
                    <span className="usta-qator__muqovalar" aria-hidden="true">
                      {u.muqovalar.map((m) => <img key={m} src={m} alt="" loading="lazy" />)}
                      {u.ishlar_soni > u.muqovalar.length && <span>+{u.ishlar_soni - u.muqovalar.length}</span>}
                    </span>
                  )}
                  <span className="usta-qator__narx">
                    {u.eng_arzon !== null && <><small>dan</small> {somda(u.eng_arzon)}</>}
                  </span>
                  <Reyting qiymat={u.reyting} soni={u.sharhlar_soni} />
                  {user && (
                    <SevimliTugma ixcham ustaId={u.id} sevimli={u.sevimli} ozgardi={sevimliOzgardi(u.id)} />
                  )}
                </li>
              ))}
            </ol>
          )}

          {natija && <Sahifalash sahifa={sahifa} jami={natija.count} ozgartir={sahifaniOzgartir} />}
        </section>
      </div>


      {!user?.usta_mi && (
        <section className="usta-chaqiruv" aria-labelledby="usta-chaqiruv-sarlavha">
          <div className="reflektor reflektor--ingichka" aria-hidden="true" />
          <div className="usta-chaqiruv__ichki">
            <div>
              <h2 id="usta-chaqiruv-sarlavha">Siz ustamisiz?</h2>
              <p>
                Profilingizni oching, xizmatlar va narxlaringizni kiriting. Mijozlar arizani rasmlari bilan yuboradi,
                siz esa ishni ko'rib narx aytasiz.
              </p>
            </div>
            <Link to="/usta-bolish" className="tugma tugma--ikkinchi tugma--katta">Usta sifatida qo'shilish</Link>
          </div>
        </section>
      )}
    </>
  )
}

// Bo'sh natija: nima uchun bo'sh ekanini aniq aytadi va bitta keyingi qadamni beradi
function BoshNatija({ filtr, kategoriya, tozalash }) {
  const shartlar = []
  if (filtr.search) shartlar.push(`«${filtr.search}» so'zi`)
  if (kategoriya) shartlar.push(kategoriya.nomi.toLowerCase())
  if (filtr.narx_max) shartlar.push(`${somda(filtr.narx_max)} gacha narx`)
  if (filtr.reyting_min) shartlar.push(`${filtr.reyting_min} dan yuqori reyting`)
  if (filtr.ishlar_bor) shartlar.push('ish rasmlari borlar')
  return (
    <div className="bosh">
      {shartlar.length > 0 ? (
        <>
          <p><strong>Mos usta topilmadi.</strong> Tanlangan shartlar: {shartlar.join(', ')}{filtr.shahar ? ', tanlangan shahar' : ''}.</p>
          <p className="xira">Shartlardan birini olib tashlang yoki hammasini tozalab, barcha ustalarni ko'ring.</p>
        </>
      ) : (
        <p>{filtr.shahar ? "Bu shaharda hozircha tasdiqlangan usta yo'q. Boshqa shaharni tanlab ko'ring." : "Hozircha tasdiqlangan usta yo'q."}</p>
      )}
      {tozalash && <button type="button" className="tugma tugma--ikkinchi" onClick={tozalash}>Filtrlarni tozalash</button>}
    </div>
  )
}

// Ro'yxat yuklanayotganda aylanuvchi belgi o'rniga qatorlar shakli: sahifa sakramaydi
function QatorSkeletlari() {
  return (
    <ol className="ustalar ustalar--skelet" aria-hidden="true">
      {[0, 1, 2, 3, 4].map((i) => (
        <li key={i} className="usta-qator">
          <span className="avatar skelet" />
          <span className="usta-qator__havola">
            <span className="skelet skelet--matn" style={{ width: '40%' }} />
            <span className="skelet skelet--matn" style={{ width: '60%' }} />
          </span>
          <span className="skelet skelet--matn" style={{ width: '6rem' }} />
        </li>
      ))}
    </ol>
  )
}

// Hero'dagi namuna: platformaning asosiy g'oyasi — narx ish boshlanishidan oldin kelishiladi.
// Bu haqiqiy ariza emas, faqat jarayonni ko'rsatadi (ekran o'quvchiga ham shunday aytiladi).
function NarxTaklifiNamuna() {
  return (
    <figure className="namuna" aria-label="Namuna: usta ariza rasmlariga qarab narx taklif qiladi">
      <div className="namuna__tepa">
        <span className="namuna__raqam">Ariza</span>
        <span className="status status--narx_taklif">Narx taklif qilindi</span>
      </div>
      <p className="namuna__ish">Oshxonadagi kran oqyapti, almashtirish kerak</p>
      <div className="namuna__rasmlar" aria-hidden="true">
        <span /><span /><span />
      </div>
      <div className="namuna__taklif">
        <span className="avatar avatar--kichik" aria-hidden="true">JK</span>
        <div>
          <p className="namuna__kim">Jasur Karimov taklifi</p>
          <p className="namuna__narx">180&nbsp;000&nbsp;so'm</p>
          <p className="namuna__izoh">Kran va shlang narxi ichida. Ertaga 10:00 da kela olaman.</p>
        </div>
      </div>
      <div className="namuna__tugmalar" aria-hidden="true">
        <span className="tugma tugma--asosiy">Roziman</span>
        <span className="tugma tugma--chiziq">Boshqa narx</span>
      </div>
      <figcaption>Narxni ko'rib, rozi bo'lgandan keyingina ish boshlanadi.</figcaption>
    </figure>
  )
}
