import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { sana, somda } from './utils'
import { XatoBlok } from './Yuklanmoqda'
import { useSorov } from '../hooks/useSorov'
import Belgi from './Belgi'

const KORSATKICHLAR = {
  arizalar: { nomi: 'Arizalar', format: (v) => `${v} ta` },
  daromad: { nomi: 'Daromad', format: somda },
}

const DAVRLAR = [3, 6, 12]

// Ustaning shaxsiy statistikasi. Davr (3/6/12 oy) URL'da saqlanadi: ?davr=12.
// Kartalar va grafik bir xil davrni ko'rsatadi; "butun vaqt" raqamlari alohida, kichikroq beriladi.
export default function Statistika({ asosiy = false }) {
  const Sarlavha = asosiy ? 'h1' : 'h2'
  const [params, setParams] = useSearchParams()
  const davr = DAVRLAR.includes(Number(params.get('davr'))) ? Number(params.get('davr')) : 6
  const { data: s, xato, qaytaYukla, yangilanmoqda } = useSorov('/ustalar/men/statistika/', { oylar: davr })
  const davrniTanla = (d) => {
    const p = new URLSearchParams(params)
    if (d === 6) p.delete('davr')
    else p.set('davr', d)
    setParams(p, { replace: true })
  }

  const tepa = (
    <div className="statistika__tepa">
      <Sarlavha id="statistika-sarlavha">
        Statistika {s?.demo && <span className="demo-belgi" title="demo_data buyrug'i yaratgan sinov ma'lumotlari">Demo</span>}
      </Sarlavha>
      <div className="segment" role="radiogroup" aria-label="Davr">
        {DAVRLAR.map((d) => (
          <button key={d} type="button" role="radio" aria-checked={davr === d}
            className={`segment__tugma${davr === d ? ' segment__tugma--tanlangan' : ''}`} onClick={() => davrniTanla(d)}>
            {d} oy
          </button>
        ))}
      </div>
    </div>
  )

  if (xato) return <section className="statistika" aria-labelledby="statistika-sarlavha">{tepa}<XatoBlok xato={xato} qaytaUrinish={qaytaYukla} /></section>
  if (!s) {
    return (
      <section className="statistika" aria-labelledby="statistika-sarlavha" aria-busy="true">
        {tepa}
        <div className="stat-kartalar" aria-hidden="true">
          {[0, 1, 2, 3].map((i) => <div key={i} className="stat-karta"><span className="skelet skelet--matn" /><span className="skelet skelet--katta" /></div>)}
        </div>
      </section>
    )
  }

  const d = s.davr
  return (
    <section className={`statistika${yangilanmoqda ? ' ustalar--yangilanmoqda' : ''}`} aria-labelledby="statistika-sarlavha"
      aria-busy={yangilanmoqda}>
      {tepa}
      {s.demo && (
        <p className="xabar xabar--kutish">Bu raqamlar demo ma'lumotlardan (faqat lokal sinov uchun). Haqiqiy ustada o'z arizalaringiz ko'rinadi.</p>
      )}
      <p className="xira statistika__davr">
        {sana(d.boshi)} dan bugungacha, ariza yuborilgan sana bo'yicha
      </p>
      <div className="stat-kartalar">
        <StatKarta nomi="Arizalar" qiymat={`${d.arizalar} ta`} izoh={`Butun vaqt: ${s.jami_arizalar} ta`} />
        <StatKarta nomi="Bajarilgan" qiymat={`${d.bajarildi} ta`} izoh={`Bekor qilingan: ${d.bekor} ta`} />
        <StatKarta nomi="Daromad" qiymat={somda(d.daromad)} izoh="Bajarilgan ishlarning kelishilgan narxi" />
        <StatKarta nomi="Bajarish ulushi" qiymat={d.bajarish_foizi === null ? "Ma'lumot yo'q" : `${d.bajarish_foizi}%`}
          izoh="Yakunlangan arizalardan bajarilgani" />
      </div>

      <div className="statistika__ustunlar">
        <OylarGrafigi oylar={s.oylar} />
        <Baholar baholar={s.baholar} reyting={s.reyting} soni={s.sharhlar_soni} />
      </div>

      {s.kategoriyalar.length > 1 && (
        <p className="xira statistika__kategoriyalar">
          Eng ko'p so'ralgan: {s.kategoriyalar.slice(0, 3).map((k) => `${k.nomi} (${k.soni} ta)`).join(', ')}
        </p>
      )}
    </section>
  )
}

function StatKarta({ nomi, qiymat, izoh }) {
  return (
    <div className="stat-karta">
      <p className="stat-karta__nomi">{nomi}</p>
      <p className="stat-karta__qiymat">{qiymat}</p>
      {izoh && <p className="stat-karta__izoh">{izoh}</p>}
    </div>
  )
}

function OylarGrafigi({ oylar }) {
  const [korsatkich, setKorsatkich] = useState('arizalar')
  const { nomi, format } = KORSATKICHLAR[korsatkich]
  const eng = Math.max(...oylar.map((o) => o[korsatkich]), 0)

  return (
    <figure className="grafik">
      <div className="grafik__tepa">
        <figcaption>{nomi} oylar bo'yicha, {korsatkich === 'daromad' ? "so'm" : 'ta'}</figcaption>
        <div className="tablar" role="group" aria-label="Ko'rsatkich">
          {Object.entries(KORSATKICHLAR).map(([kalit, k]) => (
            <button key={kalit} type="button" aria-pressed={korsatkich === kalit}
              className={`chip chip--kichik${korsatkich === kalit ? ' chip--tanlangan' : ''}`} onClick={() => setKorsatkich(kalit)}>
              {k.nomi}
            </button>
          ))}
        </div>
      </div>

      {eng === 0 ? (
        <p className="xira grafik__bosh">Bu davrda ma'lumot yo'q.</p>
      ) : (
        <ol className={`grafik__ustunlar${oylar.length > 6 ? ' grafik__ustunlar--kop' : ''}`}>
          {oylar.map((o) => {
            const qiymat = o[korsatkich]
            const matn = format(qiymat)
            return (
              <li key={o.oy} className="grafik__oy" tabIndex={0}
                aria-label={`${o.nomi} ${o.oy.slice(0, 4)}: ${matn}, bajarilgan ${o.bajarildi} ta`}>
                <span className="grafik__maydon" aria-hidden="true">
                  <span className="grafik__ustun" style={{ height: `${(qiymat / eng) * 100}%` }} />
                </span>
                <span className="grafik__yorliq" aria-hidden="true">{o.nomi}</span>
                <span className="grafik__tooltip" role="tooltip">
                  <b>{o.nomi} {o.oy.slice(0, 4)}</b>
                  <span>{matn}</span>
                  <span className="xira">Bajarilgan: {o.bajarildi} ta</span>
                </span>
              </li>
            )
          })}
        </ol>
      )}

      <details className="grafik__jadval">
        <summary>Jadval ko'rinishida</summary>
        <table className="jadval">
          <thead><tr><th scope="col">Oy</th><th scope="col">Arizalar</th><th scope="col">Bajarilgan</th><th scope="col">Daromad</th></tr></thead>
          <tbody>
            {oylar.map((o) => (
              <tr key={o.oy}><td>{o.nomi} {o.oy.slice(0, 4)}</td><td>{o.arizalar}</td><td>{o.bajarildi}</td><td>{somda(o.daromad)}</td></tr>
            ))}
          </tbody>
        </table>
      </details>
    </figure>
  )
}

function Baholar({ baholar, reyting, soni }) {
  const eng = Math.max(...Object.values(baholar), 0)
  return (
    <figure className="baholar">
      <figcaption>
        Baholar (butun vaqt){reyting !== null && <span className="xira">: o'rtacha {reyting.toFixed(1)}, {soni} ta sharh</span>}
      </figcaption>
      {soni === 0 ? (
        <p className="xira grafik__bosh">Hali baho qo'yilmagan.</p>
      ) : (
        <ul className="baholar__royxat">
          {[5, 4, 3, 2, 1].map((b) => (
            <li key={b} aria-label={`${b} yulduz: ${baholar[b]} ta`}>
              <span className="baholar__baho" aria-hidden="true">{b} <Belgi nomi="yulduz" olcham={14} toldir /></span>
              <span className="baholar__chiziq" aria-hidden="true">
                <span style={{ width: eng ? `${(baholar[b] / eng) * 100}%` : 0 }} />
              </span>
              <span className="baholar__soni" aria-hidden="true">{baholar[b]}</span>
            </li>
          ))}
        </ul>
      )}
    </figure>
  )
}
