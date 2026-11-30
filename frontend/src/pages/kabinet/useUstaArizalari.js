import { useCallback } from 'react'

import { useSorov } from '../../hooks/useSorov'

// Ustaga kelgan arizalar. Kanban hammasini bir vaqtda ko'rsatadi, shuning uchun bitta katta sahifa
// so'raladi (API chegarasi — 100). Undan ko'p bo'lsa, eng yangi 100 tasi ko'rinadi va bu ochiq aytiladi.
export const KANBAN_CHEGARASI = 100

export function useUstaArizalari() {
  const sorov = useSorov('/arizalar/', { rol: 'usta', page_size: KANBAN_CHEGARASI })
  const { ozgartir } = sorov
  const almashtir = useCallback(
    (ariza) => ozgartir((n) => ({ ...n, results: n.results.map((a) => (a.id === ariza.id ? ariza : a)) })),
    [ozgartir],
  )
  return { ...sorov, arizalar: sorov.data?.results ?? null, jami: sorov.data?.count ?? 0, almashtir }
}
