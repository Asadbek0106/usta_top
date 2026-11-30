import Statistika from '../../components/Statistika'
import { useSarlavha } from '../../hooks/useSarlavha'

export default function KabinetStatistika() {
  useSarlavha('Statistika — kabinet')
  return <Statistika asosiy />
}
