import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'

import { useAuth } from '../auth/AuthContext'
import {
  JavobFormasi, NarxFormasi, NarxTaklifi, SharhFormasi, Tarix, TasdiqTugma,
} from '../components/ArizaQismlari'
import { useArizaAmal } from '../components/arizaAmal'
import { Yulduzlar } from '../components/Reyting'
import { RasmlarGalereyasi } from '../components/RasmTanlash'
import Sahifalash from '../components/Sahifalash'
import StatusBelgi from '../components/StatusBelgi'
import TelegramBildirishnoma from '../components/TelegramBildirishnoma'
import UstaJavobi from '../components/UstaJavobi'
import Belgi from '../components/Belgi'
import { sana, somda } from '../components/utils'
import Yuklanmoqda, { XatoBlok } from '../components/Yuklanmoqda'
import { useSarlavha } from '../hooks/useSarlavha'
import { useSorov } from '../hooks/useSorov'

const STATUSLAR = [
  ['', 'Barcha holatlar'], ['yangi', 'Yangi'], ['narx_taklif', 'Narx taklif qilingan'], ['qabul', 'Qabul qilingan'],
  ['bajarildi', 'Bajarilgan'], ['bekor', 'Bekor qilingan'],
]

export default function Arizalarim() {
  useSarlavha('Arizalarim')
  const { user } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [params, setParams] = useSearchParams()
  const filtr = Object.fromEntries(params)
  const sahifa = Math.max(1, Number(filtr.page) || 1)
  // Bu sahifa — mijozning o'zi yuborgan arizalari. Ustaga kelganlari kabinetda (/kabinet/arizalar).
  const { data: natija, xato, yuklanmoqda, yangilanmoqda, ozgartir: natijaniOzgartir, qaytaYukla } =
    useSorov('/arizalar/', { ...filtr, rol: 'mijoz' })

  // "Ariza yuborildi" xabari bir marta ko'rsatiladi: sahifa yangilansa yoki orqaga qaytilsa qayta chiqmaydi
  const [xabar] = useState(location.state?.xabar)
  useEffect(() => {
    if (location.state?.xabar) navigate(location.pathname + location.search, { replace: true, state: null })
  }, [location, navigate])

  const ozgartir = (yangi) => {
    const k = { ...filtr, page: '', ...yangi }
    setParams(Object.fromEntries(Object.entries(k).filter(([, v]) => v !== '' && v != null)))
  }

  // Amal bajarilgach ro'yxatdagi bitta arizani javob bilan almashtiramiz — butun ro'yxatni qayta yuklamasdan
  const yangila = (ariza) =>
    natijaniOzgartir((n) => ({ ...n, results: n.results.map((a) => (a.id === ariza.id ? ariza : a)) }))

  const filtrBor = Boolean(filtr.status)

  return (
    <div className="arizalar-sahifa">
      <div className="sahifa-tepa">
        <h1>Arizalarim</h1>
        {user.telegram_ulangan && <TelegramBildirishnoma />}
      </div>
      {xabar && <p className="xabar xabar--ok" role="status">{xabar}</p>}
      {!user.telegram_ulangan && <TelegramBildirishnoma />}

      <div className="arizalar-sahifa__filtr">
        {user.usta_mi ? (
          <p className="xira">Siz yuborgan arizalar. Sizga kelgan arizalar <Link to="/kabinet/arizalar">kabinetda</Link>.</p>
        ) : <span />}
        <label>
          <span className="sr-only">Holat bo'yicha filtr</span>
          <select value={filtr.status ?? ''} onChange={(e) => ozgartir({ status: e.target.value })}>
            {STATUSLAR.map(([q, n]) => <option key={q} value={q}>{n}</option>)}
          </select>
        </label>
      </div>

      <XatoBlok xato={xato} qaytaUrinish={qaytaYukla} />
      {!natija && yuklanmoqda && <Yuklanmoqda matn="Arizalar yuklanmoqda…" />}

      {natija?.count === 0 && (
        <div className="bosh">
          {filtrBor ? (
            <>
              <p>Bu filtrga mos ariza yo'q.</p>
              <button type="button" className="tugma tugma--chiziq" onClick={() => setParams({})}>Filtrni tozalash</button>
            </>
          ) : (
            <>
              <p>Hozircha ariza yo'q.</p>
              <Link to="/" className="tugma tugma--asosiy">Usta topish</Link>
            </>
          )}
        </div>
      )}

      <ul className={`arizalar${yangilanmoqda ? ' ustalar--yangilanmoqda' : ''}`} aria-busy={yuklanmoqda}>
        {natija?.results.map((a) => <ArizaKartasi key={a.id} ariza={a} yangila={yangila} />)}
      </ul>
      {natija && <Sahifalash sahifa={sahifa} jami={natija.count} ozgartir={(p) => ozgartir({ page: p > 1 ? p : '' })} />}
    </div>
  )
}

function ArizaKartasi({ ariza, yangila }) {
  // Server arizada kimligimizni aytadi (rolim). Bu sahifa mijoz uchun, lekin karta ikkala rolni ham to'g'ri ko'rsatadi.
  const ustamanmi = ariza.rolim === 'usta'
  const { amal, band, xato } = useArizaAmal(ariza, yangila)

  const tugadi = ariza.status === 'bajarildi' || ariza.status === 'bekor'

  return (
    <li className="ariza">
      <div className="ariza__tepa">
        <h2>{ariza.kategoriya}</h2>
        <StatusBelgi status={ariza.status} nomi={ariza.status_nomi} />
      </div>
      <p className="ariza__tavsif">{ariza.tavsif}</p>
      <RasmlarGalereyasi rasmlar={ariza.rasmlar} />
      <dl className="ariza__malumot">
        <div><dt>Manzil</dt><dd>{ariza.manzil}</dd></div>
        {ustamanmi
          ? <div><dt>Mijoz</dt><dd>{ariza.mijoz.ism}{ariza.mijoz.telefon && <>, <a href={`tel:${ariza.mijoz.telefon}`}>{ariza.mijoz.telefon}</a></>}</dd></div>
          : (
            <div>
              <dt>Usta</dt>
              <dd>
                <Link to={`/ustalar/${ariza.usta.id}`}>{ariza.usta.ism || 'Usta'}</Link>
                {ariza.usta.telefon
                  ? <>, <a href={`tel:${ariza.usta.telefon}`}>{ariza.usta.telefon}</a></>
                  : <span className="xira ariza__yopiq"> <Belgi nomi="qulf" olcham={14} /> Raqam narx kelishilgach ochiladi</span>}
              </dd>
            </div>
          )}
        {ariza.kelishilgan_narx != null
          ? <div><dt>Kelishilgan narx</dt><dd>{somda(ariza.kelishilgan_narx)}</dd></div>
          : ariza.taklif_narx != null
            ? <div><dt>Taklif qilingan narx</dt><dd>{somda(ariza.taklif_narx)}</dd></div>
            : !tugadi && <div><dt>Narx</dt><dd className="xira">Usta hali narx aytmagan</dd></div>}
        <div><dt>Yuborilgan</dt><dd><time dateTime={ariza.yaratilgan}>{sana(ariza.yaratilgan)}</time></dd></div>
      </dl>

      {ariza.tarix?.length > 0 && <Tarix tarix={ariza.tarix} />}

      {xato && <p className="xabar xabar--xato" role="alert">{xato}</p>}

      {ariza.status === 'narx_taklif' && (
        <NarxTaklifi ariza={ariza} ustamanmi={ustamanmi} band={band} amal={amal} />
      )}

      {!tugadi && (
        <div className="ariza__amallar">
          {ustamanmi && ariza.status === 'yangi' && (
            <NarxFormasi arizaId={ariza.id} band={band} yuborish={(body) => amal('narx-taklif', body)}
              izoh="Tavsif va rasmlarni ko'rib, ish narxini yozing. Mijoz rozi bo'lsa, ish boshlanadi." />
          )}
          {!ustamanmi && ariza.status === 'yangi' && (
            <p className="xira ariza__izoh">Usta arizani ko'rib narx taklif qiladi. Narxga rozi bo'lsangiz, ish boshlanadi.</p>
          )}
          {ustamanmi && ariza.status === 'qabul' && (
            <button type="button" className="tugma tugma--asosiy" disabled={band} onClick={() => amal('bajarildi')}>
              Bajarildi deb belgilash
            </button>
          )}
          {!ustamanmi && ariza.status === 'qabul' && (
            <p className="xira ariza__izoh">Usta ishni tugatgach, arizani "Bajarildi" deb belgilaydi. Shundan keyin baho qo'yasiz.</p>
          )}
          <TasdiqTugma matn="Bekor qilish" savol="Arizani bekor qilasizmi? Ortga qaytarib bo'lmaydi."
            tasdiq="Ha, bekor qilish" band={band} bajar={() => amal('bekor')} />
        </div>
      )}

      {ariza.sharh && (
        <div className="ariza__sharh">
          <Yulduzlar baho={ariza.sharh.baho} />
          {ariza.sharh.matn && <p>{ariza.sharh.matn}</p>}
          {ariza.sharh.usta_javobi && <UstaJavobi matn={ariza.sharh.usta_javobi} vaqt={ariza.sharh.javob_vaqti} />}
          {ustamanmi && (
            <JavobFormasi
              arizaId={ariza.id}
              mavjud={ariza.sharh.usta_javobi}
              tayyor={(sharh) => yangila({ ...ariza, sharh })}
            />
          )}
        </div>
      )}

      {!ustamanmi && ariza.status === 'bajarildi' && !ariza.sharh && (
        <SharhFormasi arizaId={ariza.id} tayyor={(sharh) => yangila({ ...ariza, sharh })} />
      )}
    </li>
  )
}

