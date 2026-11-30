import { useState } from 'react'

import { api } from '../../api/client'
import { useArizaAmal, vaqtMatni } from '../../components/arizaAmal'
import {
  JavobFormasi, NarxFormasi, NarxTaklifi, Tarix, TasdiqTugma,
} from '../../components/ArizaQismlari'
import Belgi from '../../components/Belgi'
import { Yulduzlar } from '../../components/Reyting'
import { RasmlarGalereyasi } from '../../components/RasmTanlash'
import StatusBelgi from '../../components/StatusBelgi'
import UstaJavobi from '../../components/UstaJavobi'
import { sana, somda } from '../../components/utils'

// Kabinetdagi ariza varag'i: usta bitta joyda hamma narsani ko'radi va keyingi qadamni qiladi.
// Tartib — muhimlik bo'yicha: holat va keyingi amal tepada, tafsilot o'rtada, tarix pastda.
export default function ArizaTafsiloti({ ariza, yangila, narxgaFokus = false }) {
  const { amal, band, xato } = useArizaAmal(ariza, yangila)
  const tugadi = ariza.status === 'bajarildi' || ariza.status === 'bekor'

  return (
    <div className="tafsilot">
      <div className="tafsilot__holat">
        <StatusBelgi status={ariza.status} nomi={ariza.status_nomi} />
        <span className="xira">Yuborilgan: <time dateTime={ariza.yaratilgan}>{sana(ariza.yaratilgan)}</time></span>
      </div>

      {xato && <p className="xabar xabar--xato" role="alert">{xato}</p>}

      <section className="tafsilot__qadam" aria-label="Keyingi qadam">
        {ariza.status === 'yangi' && (
          <NarxFormasi arizaId={ariza.id} band={band} autoFocus={narxgaFokus}
            yuborish={(body) => amal('narx-taklif', body)}
            izoh="Tavsif va rasmlarni ko'rib, ish narxini yozing. Mijoz rozi bo'lsa, ish boshlanadi." />
        )}
        {ariza.status === 'narx_taklif' && <NarxTaklifi ariza={ariza} ustamanmi band={band} amal={amal} />}
        {ariza.status === 'qabul' && (
          <div className="tafsilot__qator">
            <p>Narx kelishilgan: <strong>{somda(ariza.kelishilgan_narx)}</strong>. Ish tugagach belgilang.</p>
            <TasdiqTugma className="tugma tugma--asosiy" matn="Bajarildi deb belgilash"
              savol="Ish tugadimi? Mijoz shundan keyin baho qo'ya oladi." tasdiq="Ha, bajarildi"
              band={band} bajar={() => amal('bajarildi')} />
          </div>
        )}
        {ariza.status === 'bajarildi' && (
          <p>Ish bajarilgan. Kelishilgan narx: <strong>{somda(ariza.kelishilgan_narx)}</strong>.</p>
        )}
        {ariza.status === 'bekor' && <p className="xira">Ariza bekor qilingan.</p>}
      </section>

      <section aria-labelledby={`ish-${ariza.id}`}>
        <h3 id={`ish-${ariza.id}`}>{ariza.kategoriya}</h3>
        <p className="tafsilot__tavsif">{ariza.tavsif}</p>
        <RasmlarGalereyasi rasmlar={ariza.rasmlar} />
        <dl className="ariza__malumot">
          <div><dt>Manzil</dt><dd>{ariza.manzil}</dd></div>
          <div>
            <dt>Mijoz</dt>
            <dd>
              {ariza.mijoz.ism}
              {ariza.mijoz.telefon ? (
                <a className="tafsilot__tel" href={`tel:${ariza.mijoz.telefon}`}>
                  <Belgi nomi="telefon" olcham={16} />{ariza.mijoz.telefon}
                </a>
              ) : (
                <span className="xira ariza__yopiq"><Belgi nomi="qulf" olcham={14} /> Raqam narx kelishilgach ochiladi</span>
              )}
            </dd>
          </div>
        </dl>
      </section>

      <Eslatma ariza={ariza} yangila={yangila} />

      {ariza.sharh && (
        <section className="ariza__sharh" aria-label="Mijoz sharhi">
          <Yulduzlar baho={ariza.sharh.baho} />
          {ariza.sharh.matn && <p>{ariza.sharh.matn}</p>}
          {ariza.sharh.usta_javobi && <UstaJavobi matn={ariza.sharh.usta_javobi} vaqt={ariza.sharh.javob_vaqti} />}
          <JavobFormasi arizaId={ariza.id} mavjud={ariza.sharh.usta_javobi}
            tayyor={(sharh) => yangila({ ...ariza, sharh })} />
        </section>
      )}

      {ariza.tarix?.length > 0 && <Tarix tarix={ariza.tarix} />}

      {!tugadi && (
        <div className="tafsilot__xavfli">
          <TasdiqTugma matn="Arizani bekor qilish" savol="Bekor qilinsinmi? Ortga qaytarib bo'lmaydi, mijozga xabar boradi."
            tasdiq="Ha, bekor qilish" band={band} bajar={() => amal('bekor')} />
        </div>
      )}
    </div>
  )
}

// Ichki eslatma: faqat usta ko'radi (mijozga ham, tarixga ham chiqmaydi). Bu chat emas —
// mijoz bilan yozishma yo'q; usta o'zi uchun "3-qavat, domofon ishlamaydi" kabi qaydlar qoldiradi.
function Eslatma({ ariza, yangila }) {
  const [matn, setMatn] = useState(ariza.usta_eslatmasi ?? '')
  const [holat, setHolat] = useState('') // '' | 'saqlanmoqda' | 'saqlandi'
  const [xato, setXato] = useState('')
  const ozgardi = matn !== (ariza.usta_eslatmasi ?? '')

  const saqla = async (e) => {
    e.preventDefault()
    if (holat === 'saqlanmoqda') return
    setHolat('saqlanmoqda')
    setXato('')
    try {
      const yangi = await api(`/arizalar/${ariza.id}/eslatma/`, { method: 'POST', body: { matn: matn.trim() } })
      yangila(yangi)
      setMatn(yangi.usta_eslatmasi)
      setHolat('saqlandi')
    } catch (err) {
      setXato(err.message)
      setHolat('')
    }
  }

  return (
    <form className="eslatma" onSubmit={saqla}>
      <label htmlFor={`eslatma-${ariza.id}`}>
        <Belgi nomi="eslatma" olcham={16} /> Ichki eslatma <span className="xira">— faqat siz ko'rasiz</span>
      </label>
      <textarea id={`eslatma-${ariza.id}`} rows={3} maxLength={2000} value={matn}
        onChange={(e) => { setMatn(e.target.value); setHolat('') }}
        placeholder="Masalan: 3-qavat, domofon ishlamaydi. Kran Grohe, mijozda bor." />
      {xato && <p className="xabar xabar--xato" role="alert">{xato}</p>}
      <div className="eslatma__pastki">
        <button type="submit" className="tugma tugma--chiziq" disabled={!ozgardi || holat === 'saqlanmoqda'}>
          {holat === 'saqlanmoqda' ? 'Saqlanmoqda…' : 'Eslatmani saqlash'}
        </button>
        <span className="xira" role="status">
          {holat === 'saqlandi' ? 'Saqlandi' : ariza.eslatma_yangilangan ? `Oxirgi o'zgarish: ${vaqtMatni(ariza.eslatma_yangilangan)}` : ''}
        </span>
      </div>
    </form>
  )
}
