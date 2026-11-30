import Portfoliom from '../../components/Portfoliom'
import Yuklanmoqda, { XatoBlok } from '../../components/Yuklanmoqda'
import { useSarlavha } from '../../hooks/useSarlavha'
import { useSorov } from '../../hooks/useSorov'

export default function KabinetPortfolio() {
  useSarlavha('Portfolio — kabinet')
  const profil = useSorov('/ustalar/men/')
  if (profil.xato) return <XatoBlok xato={profil.xato} qaytaUrinish={profil.qaytaYukla} />
  if (!profil.data) return <Yuklanmoqda />
  return (
    <>
      <header className="sahifa-tepa">
        <div>
          <h1>Portfolio</h1>
          <p className="xira">Bajargan ishlaringiz rasmlari. Majburiy emas, lekin mijoz ustani shunga qarab tanlaydi.</p>
        </div>
      </header>
      <Portfoliom xizmatlar={profil.data.xizmatlar} />
    </>
  )
}
