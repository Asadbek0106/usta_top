import { Link } from 'react-router-dom'

import { useAuth } from '../../auth/AuthContext'
import Belgi from '../../components/Belgi'
import TelegramBildirishnoma from '../../components/TelegramBildirishnoma'
import { somda } from '../../components/utils'
import Yuklanmoqda, { XatoBlok } from '../../components/Yuklanmoqda'
import { useSarlavha } from '../../hooks/useSarlavha'
import { useSorov } from '../../hooks/useSorov'
import { useUstaArizalari } from './useUstaArizalari'

// "Bugun": kabinetga kirgan usta birinchi navbatda nima qilishi kerakligini ko'radi.
// Raqamlar dashboardi emas — harakat ro'yxati. Statistika alohida bo'limda.
export default function KabinetBugun() {
  useSarlavha('Kabinet')
  const { user } = useAuth()
  const { arizalar, xato, qaytaYukla } = useUstaArizalari()
  const profil = useSorov('/ustalar/men/')
  const stat = useSorov('/ustalar/men/statistika/', { oylar: 3 })
  const telegram = useSorov('/auth/telegram/')
  // Profil katalogda ko'rinadimi: ommaviy sahifa faqat tasdiqlangan ustaga ochiladi
  const ommaviy = useSorov(profil.data ? `/ustalar/${profil.data.id}/` : null)
  const kutilmoqda = ommaviy.xato?.status === 404

  if (xato) return <XatoBlok xato={xato} qaytaUrinish={qaytaYukla} />
  if (!arizalar) return <Yuklanmoqda matn="Kabinet yuklanmoqda…" />

  const yangilar = arizalar.filter((a) => a.status === 'yangi')
    .sort((a, b) => new Date(a.yaratilgan) - new Date(b.yaratilgan))
  const ishda = arizalar.filter((a) => a.status === 'qabul')
  const javobKutilmoqda = arizalar.filter((a) => a.status === 'narx_taklif').length
  const shuOy = stat.data?.shu_oy

  return (
    <div className="bugun">
      <header className="sahifa-tepa">
        <div>
          <h1>Salom{user.first_name ? `, ${user.first_name}` : ''}</h1>
          <p className="xira">
            {yangilar.length > 0
              ? `${yangilar.length} ta ariza narxingizni kutyapti.`
              : "Narx kutayotgan ariza yo'q."}
            {javobKutilmoqda > 0 && ` ${javobKutilmoqda} ta taklifingizga mijoz javobi kutilmoqda.`}
          </p>
        </div>
        {profil.data && !kutilmoqda && (
          <Link to={`/ustalar/${profil.data.id}`} className="tugma tugma--chiziq">Mijozlar ko'radigan sahifam</Link>
        )}
      </header>

      {kutilmoqda && (
        <p className="xabar xabar--kutish" role="status">Admin tekshirgandan keyin profilingiz katalogda ko'rinadi.</p>
      )}

      <section className="bugun__blok" aria-labelledby="bugun-narx">
        <div className="bugun__blok-tepa">
          <h2 id="bugun-narx">Narx aytish kerak</h2>
          <Link to="/kabinet/arizalar">Barcha arizalar</Link>
        </div>
        {yangilar.length === 0 ? (
          <p className="xira">Yangi ariza kelganda shu yerda chiqadi{user.telegram_ulangan ? ' va Telegramga xabar boradi' : ''}.</p>
        ) : (
          <ul className="bugun__royxat">
            {yangilar.slice(0, 5).map((a) => (
              <li key={a.id}>
                <span>
                  <strong>{a.kategoriya}</strong> <span className="xira">· {a.mijoz.ism}</span>
                  <span className="bugun__tavsif">{a.tavsif}</span>
                </span>
                <Link className="tugma tugma--asosiy" to={`/kabinet/arizalar?ariza=${a.id}&qadam=narx`}>Narx aytish</Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="bugun__blok" aria-labelledby="bugun-ishda">
        <h2 id="bugun-ishda">Ishdagi ishlar</h2>
        {ishda.length === 0 ? (
          <p className="xira">Hozir bajarilayotgan ish yo'q.</p>
        ) : (
          <ul className="bugun__royxat">
            {ishda.map((a) => (
              <li key={a.id}>
                <span>
                  <strong>{a.kategoriya}</strong> <span className="xira">· {a.mijoz.ism}, {somda(a.kelishilgan_narx)}</span>
                  <span className="bugun__tavsif">{a.manzil}</span>
                </span>
                <Link className="tugma tugma--chiziq" to={`/kabinet/arizalar?ariza=${a.id}`}>Ochish</Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      <div className="bugun__ikki">
        <section className="bugun__blok" aria-labelledby="bugun-oy">
          <div className="bugun__blok-tepa">
            <h2 id="bugun-oy">Shu oy {stat.data?.demo && <span className="demo-belgi">Demo</span>}</h2>
            <Link to="/kabinet/statistika">Statistika</Link>
          </div>
          {stat.xato ? (
            <XatoBlok xato={stat.xato} qaytaUrinish={stat.qaytaYukla} />
          ) : !shuOy ? (
            <p className="xira" aria-busy="true">Yuklanmoqda…</p>
          ) : (
            <dl className="bugun__raqamlar">
              <div><dt>Arizalar</dt><dd>{shuOy.arizalar} ta</dd></div>
              <div><dt>Bajarilgan</dt><dd>{shuOy.bajarildi} ta</dd></div>
              <div><dt>Daromad</dt><dd>{somda(shuOy.daromad)}</dd></div>
            </dl>
          )}
        </section>

        <div className="bugun__yon">
          {telegram.data?.havola
            ? <TelegramBildirishnoma />
            : (
              <section className="bugun__blok" aria-labelledby="bugun-sozlama">
                <h2 id="bugun-sozlama">Bildirishnomalar</h2>
                <p className="xira">Yangi arizalar shu kabinetda ko'rinadi. Telegram xabarnomalari serverda sozlanmagan.</p>
              </section>
            )}
          {profil.data?.ishlar_soni === 0 && (
            <p className="bugun__maslahat">
              <Belgi nomi="portfolio" olcham={18} />
              <span>Portfolioda hali ish yo'q. Ish rasmlari bor ustalarni mijozlar osonroq tanlaydi.{' '}
                <Link to="/kabinet/portfolio">Ish qo'shish</Link></span>
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
