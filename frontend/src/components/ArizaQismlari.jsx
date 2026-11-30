// Ariza bilan ishlash qismlari: mijozning "Arizalarim" sahifasi va usta kabineti bir xil komponentlardan
// foydalanadi — narx taklifi, rozilik, tarix, sharh. Shu sababli matn va xatti-harakat hamma joyda bir xil.
import { useState } from 'react'

import { api } from '../api/client'
import { vaqtMatni } from './arizaAmal'
import Belgi from './Belgi'
import { somda } from './utils'

// Qaytarib bo'lmaydigan amal uchun joyida tasdiqlash (window.confirm o'rniga): tugma o'rnida
// savol va ikki tugma chiqadi, fokus "Yo'q"ga o'tadi — tasodifiy Enter hech narsani o'chirmaydi.
export function TasdiqTugma({ matn, savol, tasdiq, bajar, band, className = 'tugma tugma--xavfli' }) {
  const [ochiq, setOchiq] = useState(false)
  if (!ochiq) {
    return <button type="button" className={className} disabled={band} onClick={() => setOchiq(true)}>{matn}</button>
  }
  return (
    <span className="tasdiq" role="group" aria-label={savol}>
      <span className="tasdiq__savol">{savol}</span>
      <button type="button" className="tugma tugma--xavfli" disabled={band}
        onClick={async () => { await bajar(); setOchiq(false) }}>{tasdiq}</button>
      <button type="button" className="tugma tugma--matn" autoFocus onClick={() => setOchiq(false)}>Yo'q</button>
    </span>
  )
}


// Ariza "Narx taklif qilindi" holatida: mijoz rozi bo'ladi yoki rad etadi, usta esa narxni o'zgartira oladi
export function NarxTaklifi({ ariza, ustamanmi, band, amal }) {
  const [rad, setRad] = useState(false)
  const [sabab, setSabab] = useState('')
  const [ozgartirish, setOzgartirish] = useState(false)

  return (
    <div className="taklif" role="region" aria-label="Narx taklifi">
      <p className="taklif__narx">
        <span>{ustamanmi ? 'Sizning taklifingiz' : 'Usta taklif qilgan narx'}</span>
        <strong>{somda(ariza.taklif_narx)}</strong>
      </p>
      {ariza.taklif_izoh && <p className="taklif__izoh">{ariza.taklif_izoh}</p>}

      {ustamanmi ? (
        ozgartirish ? (
          <NarxFormasi arizaId={ariza.id} band={band} boshlangich={ariza.taklif_narx} tugma="Yangi narxni yuborish"
            boshIzoh={ariza.taklif_izoh}
            yuborish={async (body) => (await amal('narx-taklif', body)) && setOzgartirish(false)}
            bekor={() => setOzgartirish(false)} />
        ) : (
          <div className="taklif__tugmalar">
            <p className="xira">Mijoz javobini kutyapsiz.</p>
            <button type="button" className="tugma tugma--matn" onClick={() => setOzgartirish(true)}>Narxni o'zgartirish</button>
          </div>
        )
      ) : rad ? (
        <form className="taklif__rad" onSubmit={async (e) => {
          e.preventDefault()
          if (await amal('narx-rad', { sabab: sabab.trim() })) setRad(false)
        }}>
          <label htmlFor={`sabab-${ariza.id}`}>Nega rozi emassiz? (ixtiyoriy, usta ko'radi)</label>
          <textarea id={`sabab-${ariza.id}`} rows={2} maxLength={400} value={sabab} onChange={(e) => setSabab(e.target.value)}
            placeholder="Masalan: qimmat, 300 000 so'mga kelisha olamizmi?" />
          <div className="taklif__tugmalar">
            <button type="submit" className="tugma tugma--xavfli" disabled={band}>Narxni rad etish</button>
            <button type="button" className="tugma tugma--matn" onClick={() => setRad(false)}>Ortga</button>
          </div>
        </form>
      ) : (
        <div className="taklif__tugmalar">
          <button type="button" className="tugma tugma--asosiy" disabled={band}
            onClick={() => amal('narx-rozi', { narx: ariza.taklif_narx })}>
            Roziman, ishni boshlasin
          </button>
          <button type="button" className="tugma tugma--chiziq" disabled={band} onClick={() => setRad(true)}>Rozi emasman</button>
        </div>
      )}
    </div>
  )
}

export function NarxFormasi({
  arizaId, band, yuborish, izoh, boshlangich, boshIzoh = '', tugma = 'Narx taklif qilish', bekor, autoFocus = false,
}) {
  const [narx, setNarx] = useState(boshlangich ? String(Math.round(Number(boshlangich))) : '')
  const [matn, setMatn] = useState(boshIzoh)
  const [xato, setXato] = useState('')

  const jonat = (e) => {
    e.preventDefault()
    if (!(Number(narx) > 0)) return setXato("Narxni so'mda kiriting.")
    setXato('')
    yuborish({ narx, izoh: matn.trim() })
  }

  return (
    <form className="narx-forma" onSubmit={jonat} noValidate>
      {izoh && <p className="xira narx-forma__izoh">{izoh}</p>}
      <div className="narx-forma__qator">
        <label className="sr-only" htmlFor={`narx-${arizaId}`}>Narx, so'm</label>
        <input id={`narx-${arizaId}`} type="number" inputMode="numeric" min="1" step="1000" placeholder="Narx, so'm"
          data-autofocus={autoFocus || undefined}
          value={narx} onChange={(e) => setNarx(e.target.value)} aria-invalid={xato ? true : undefined} />
        <label className="sr-only" htmlFor={`izoh-${arizaId}`}>Izoh</label>
        <input id={`izoh-${arizaId}`} maxLength={1000} placeholder="Izoh (ixtiyoriy): material narxi ichida, 1 kunda bitadi"
          value={matn} onChange={(e) => setMatn(e.target.value)} />
      </div>
      {xato && <small className="maydon__xato" role="alert">{xato}</small>}
      <div className="taklif__tugmalar">
        <button type="submit" className="tugma tugma--asosiy" disabled={band}>{tugma}</button>
        {bekor && <button type="button" className="tugma tugma--matn" onClick={bekor}>Ortga</button>}
      </div>
    </form>
  )
}

const tarixNomi = (t) => {
  if (!t.eski_status) return 'Ariza yuborildi'
  if (t.eski_status === t.yangi_status) return "Narx o'zgartirildi"
  return `${t.eski_status_nomi}: ${t.yangi_status_nomi.toLowerCase()}`
}

export function Tarix({ tarix }) {
  return (
    <details className="tarix">
      <summary>Ariza tarixi ({tarix.length})</summary>
      <ol className="tarix__royxat">
        {tarix.map((t) => (
          <li key={t.id} className={`tarix__qadam tarix__qadam--${t.yangi_status}`}>
            <span className="tarix__nomi">{tarixNomi(t)}</span>
            {t.izoh && <span className="tarix__izoh">{t.izoh}</span>}
            <span className="xira">
              <time dateTime={t.vaqt}>{vaqtMatni(t.vaqt)}</time>
              {t.kim && <> · {t.kim}</>}
            </span>
          </li>
        ))}
      </ol>
    </details>
  )
}

export function JavobFormasi({ arizaId, mavjud, tayyor }) {
  const [ochiq, setOchiq] = useState(false)
  const [matn, setMatn] = useState(mavjud || '')
  const [xato, setXato] = useState('')
  const [band, setBand] = useState(false)

  if (!ochiq) {
    return (
      <button type="button" className="tugma tugma--matn usta-javobi__tugma" onClick={() => setOchiq(true)}>
        {mavjud ? 'Javobni tahrirlash' : 'Sharhga javob yozish'}
      </button>
    )
  }

  const yuborish = async (e) => {
    e.preventDefault()
    if (band) return
    if (!matn.trim()) return setXato('Javob matnini yozing.')
    setBand(true)
    setXato('')
    try {
      tayyor(await api(`/arizalar/${arizaId}/sharh/javob/`, { method: 'POST', body: { matn: matn.trim() } }))
      setOchiq(false)
    } catch (err) {
      setXato(err.message)
    } finally {
      setBand(false)
    }
  }

  return (
    <form className="javob-forma" onSubmit={yuborish}>
      <label htmlFor={`javob-${arizaId}`}>Javobingiz (hamma ko'radi)</label>
      <textarea id={`javob-${arizaId}`} rows={2} maxLength={2000} value={matn} onChange={(e) => setMatn(e.target.value)}
        placeholder="Masalan: Rahmat! Yana murojaat qiling." />
      {xato && <p className="xabar xabar--xato" role="alert">{xato}</p>}
      <div className="javob-forma__tugmalar">
        <button type="submit" className="tugma tugma--ikkinchi" disabled={band}>{band ? 'Saqlanmoqda…' : 'Javobni saqlash'}</button>
        <button type="button" className="tugma tugma--matn" onClick={() => setOchiq(false)}>Bekor</button>
      </div>
    </form>
  )
}

const BAHO_NOMLARI = { 1: 'Juda yomon', 2: 'Yomon', 3: "O'rtacha", 4: 'Yaxshi', 5: "A'lo" }

export function SharhFormasi({ arizaId, tayyor }) {
  const [baho, setBaho] = useState(5)
  const [matn, setMatn] = useState('')
  const [xato, setXato] = useState('')
  const [band, setBand] = useState(false)

  const yuborish = async (e) => {
    e.preventDefault()
    if (band) return
    setBand(true)
    setXato('')
    try {
      tayyor(await api(`/arizalar/${arizaId}/sharh/`, { method: 'POST', body: { baho, matn: matn.trim() } }))
    } catch (err) {
      setXato(err.message)
      setBand(false)
    }
  }

  return (
    <form className="sharh-forma" onSubmit={yuborish}>
      <fieldset>
        <legend>Ustaning ishini baholang</legend>
        <div className="baho-tanlash">
          {[1, 2, 3, 4, 5].map((n) => (
            <label key={n} className={n <= baho ? 'faol' : ''} title={BAHO_NOMLARI[n]}>
              <input type="radio" name={`baho-${arizaId}`} value={n} checked={baho === n} onChange={() => setBaho(n)} />
              <Belgi nomi="yulduz" olcham={28} toldir />
              <span className="sr-only">{n} ball — {BAHO_NOMLARI[n]}</span>
            </label>
          ))}
          <span className="baho-tanlash__nomi" aria-hidden="true">{BAHO_NOMLARI[baho]}</span>
        </div>
      </fieldset>
      <label className="sr-only" htmlFor={`matn-${arizaId}`}>Izoh</label>
      <textarea id={`matn-${arizaId}`} rows={2} maxLength={2000} placeholder="Izoh (ixtiyoriy)" value={matn} onChange={(e) => setMatn(e.target.value)} />
      {xato && <p className="xabar xabar--xato" role="alert">{xato}</p>}
      <button type="submit" className="tugma tugma--ikkinchi" disabled={band}>{band ? 'Yuborilmoqda…' : 'Bahoni yuborish'}</button>
    </form>
  )
}
