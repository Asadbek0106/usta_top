import { useCallback, useEffect, useRef, useState } from 'react'

import TekshirilganBelgi from './TekshirilganBelgi'
import { sana, somda } from './utils'
import Belgi from './Belgi'

// Usta sahifasidagi "Bajargan ishlari": kartochkalar to'ri va bosilganda to'liq ekranli ko'rish.
export default function IshGalereyasi({ ishlar }) {
  const [ochiq, setOchiq] = useState(null) // { ish, rasm: indeks }

  return (
    <>
      <ul className="ishlar">
        {ishlar.map((ish) => (
          <li key={ish.id}>
            <button type="button" className="ish-karta" onClick={() => setOchiq({ ish, rasm: 0 })}>
              <span className="ish-karta__rasm">
                <img src={ish.rasmlar[0]?.kichik} alt="" loading="lazy" width="640" height="480" />
                {ish.rasmlar.length > 1 && (
                  <span className="ish-karta__soni">{ish.rasmlar.length} ta rasm</span>
                )}
              </span>
              <span className="ish-karta__matn">
                <span className="ish-karta__sarlavha">{ish.sarlavha}</span>
                <span className="ish-karta__meta">
                  {ish.kategoriya.nomi}
                  {ish.narx !== null && <>, {somda(ish.narx)}</>}
                </span>
                {ish.tasdiqlangan && (
                  <span className="ish-karta__tasdiq"><TekshirilganBelgi /> Platforma orqali bajarilgan</span>
                )}
              </span>
            </button>
          </li>
        ))}
      </ul>
      {ochiq && (
        <IshKorish ish={ochiq.ish} boshi={ochiq.rasm} yopish={() => setOchiq(null)} />
      )}
    </>
  )
}

// Bitta ishni to'liq ko'rish. Native <dialog>: fokus ichida ushlanadi, Esc yopadi, orqa fon bosilmaydi.
function IshKorish({ ish, boshi, yopish }) {
  const dialogRef = useRef(null)
  const [i, setI] = useState(boshi)
  const soni = ish.rasmlar.length
  const rasm = ish.rasmlar[i]
  const surish = useRef(null)

  const oldingi = useCallback(() => setI((x) => (x - 1 + soni) % soni), [soni])
  const keyingi = useCallback(() => setI((x) => (x + 1) % soni), [soni])

  useEffect(() => {
    const dialog = dialogRef.current
    if (!dialog.open) dialog.showModal()
    // Fon sahifa aylanmasin
    const eski = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    // Yopishda dialog.close() chaqirilmaydi: u "close" hodisasini chiqaradi va StrictMode'dagi
    // ikkinchi ishga tushirishda oyna darhol yopilib qolardi. Element DOM'dan o'chirilganda o'zi yo'qoladi.
    return () => { document.body.style.overflow = eski }
  }, [])

  const tugma = (e) => {
    if (soni < 2) return
    if (e.key === 'ArrowLeft') { e.preventDefault(); oldingi() }
    if (e.key === 'ArrowRight') { e.preventDefault(); keyingi() }
  }

  // Telefonda barmoq bilan surish
  const tegdi = (e) => { surish.current = e.touches[0].clientX }
  const qoydi = (e) => {
    if (surish.current === null || soni < 2) return
    const farq = e.changedTouches[0].clientX - surish.current
    surish.current = null
    if (Math.abs(farq) > 50) (farq > 0 ? oldingi : keyingi)()
  }

  return (
    <dialog ref={dialogRef} className="ish-korish" aria-labelledby="ish-korish-sarlavha"
      onClose={yopish} onKeyDown={tugma}
      onClick={(e) => { if (e.target === dialogRef.current) dialogRef.current.close() }}>
      <div className="ish-korish__ichki">
        <figure className="ish-korish__sahna" onTouchStart={tegdi} onTouchEnd={qoydi}>
          <img key={rasm.id} src={rasm.rasm} alt={`${ish.sarlavha}, ${i + 1}-rasm`} />
          {soni > 1 && (
            <>
              <button type="button" className="ish-korish__strelka ish-korish__strelka--chap"
                onClick={oldingi} aria-label="Oldingi rasm"><Belgi nomi="chap" olcham={28} /></button>
              <button type="button" className="ish-korish__strelka ish-korish__strelka--ong"
                onClick={keyingi} aria-label="Keyingi rasm"><Belgi nomi="ong" olcham={28} /></button>
              <figcaption className="ish-korish__hisob" aria-live="polite">{i + 1} / {soni}</figcaption>
            </>
          )}
        </figure>

        <div className="ish-korish__malumot">
          <button type="button" className="ish-korish__yopish" onClick={() => dialogRef.current.close()}
            aria-label="Yopish"><Belgi nomi="yopish" /></button>
          <h2 id="ish-korish-sarlavha">{ish.sarlavha}</h2>
          {ish.tasdiqlangan && (
            <p className="ish-karta__tasdiq"><TekshirilganBelgi /> Platforma orqali bajarilgan ish</p>
          )}
          <dl className="ish-korish__dl">
            <div><dt>Ish turi</dt><dd>{ish.kategoriya.nomi}</dd></div>
            {ish.narx !== null && (
              <div><dt>{ish.tasdiqlangan ? 'Kelishilgan narx' : 'Narxi'}</dt><dd>{somda(ish.narx)}</dd></div>
            )}
            <div><dt>Sana</dt><dd><time dateTime={ish.sana}>{sana(ish.sana)}</time></dd></div>
          </dl>
          {ish.tavsif && <p className="ish-korish__tavsif">{ish.tavsif}</p>}

          {soni > 1 && (
            <ul className="ish-korish__kichiklar" aria-label="Rasmlar">
              {ish.rasmlar.map((r, j) => (
                <li key={r.id}>
                  <button type="button" onClick={() => setI(j)} aria-current={j === i}
                    aria-label={`${j + 1}-rasm`}>
                    <img src={r.kichik} alt="" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </dialog>
  )
}
