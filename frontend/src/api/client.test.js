import { beforeEach, describe, expect, it, vi } from 'vitest'

import { api, ApiXato, ESKI_REFRESH_KALITI, KALITLAR, tokenlar, xatoMatni } from './client'

// fetch javobini yasaydi: Response obyekti jsdom'da bor
const javob = (status, data) => new Response(data === undefined ? null : JSON.stringify(data), {
  status, headers: { 'Content-Type': 'application/json' },
})

describe('tokenlar', () => {
  it("faqat access token saqlanadi, refresh localStorage'ga tushmaydi", () => {
    tokenlar.saqla({ access: 'a1', refresh: 'r1' })
    expect(localStorage.getItem(KALITLAR.access)).toBe('a1')
    expect(localStorage.getItem(ESKI_REFRESH_KALITI)).toBeNull()
  })

  it("tozalanganda eski versiyadan qolgan refresh ham o'chadi", () => {
    localStorage.setItem(ESKI_REFRESH_KALITI, 'eski')
    tokenlar.saqla({ access: 'a1' })
    tokenlar.tozala()
    expect(localStorage.length).toBe(0)
  })
})

describe('api', () => {
  let fetchMock
  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
  })

  it("token bo'lsa Authorization sarlavhasi qo'shiladi", async () => {
    tokenlar.saqla({ access: 'a1' })
    fetchMock.mockResolvedValueOnce(javob(200, { ok: 1 }))
    await api('/auth/me/')
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe('Bearer a1')
  })

  it('401 bo\'lsa cookie orqali token yangilanadi va so\'rov qaytariladi', async () => {
    tokenlar.saqla({ access: 'eskirgan' })
    fetchMock
      .mockResolvedValueOnce(javob(401, { detail: 'eskirgan' }))
      .mockResolvedValueOnce(javob(200, { access: 'yangi' }))
      .mockResolvedValueOnce(javob(200, { id: 7 }))

    expect(await api('/auth/me/')).toEqual({ id: 7 })

    const [yol, sozlama] = fetchMock.mock.calls[1]
    expect(yol).toBe('/api/v1/auth/refresh/')
    expect(sozlama.credentials).toBe('same-origin')
    expect(JSON.parse(sozlama.body)).toEqual({})  // refresh body'da emas, cookie'da
    expect(fetchMock.mock.calls[2][1].headers.Authorization).toBe('Bearer yangi')
    expect(tokenlar.access).toBe('yangi')
  })

  it("eski versiyadagi refresh bir marta yuboriladi va o'chiriladi (cookie'ga o'tish)", async () => {
    tokenlar.saqla({ access: 'eskirgan' })
    localStorage.setItem(ESKI_REFRESH_KALITI, 'eski-refresh')
    fetchMock
      .mockResolvedValueOnce(javob(401))
      .mockResolvedValueOnce(javob(200, { access: 'yangi', refresh: 'cookie-ga-ham-yozildi' }))
      .mockResolvedValueOnce(javob(200, {}))

    await api('/auth/me/')
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({ refresh: 'eski-refresh' })
    expect(localStorage.getItem(ESKI_REFRESH_KALITI)).toBeNull()
  })

  it('refresh ham ishlamasa sessiya tugaydi va ochiq so\'rov tokensiz qaytariladi', async () => {
    tokenlar.saqla({ access: 'eskirgan' })
    const chiqish = vi.fn()
    window.addEventListener('usta:chiqish', chiqish)
    fetchMock
      .mockResolvedValueOnce(javob(401))
      .mockResolvedValueOnce(javob(401, { detail: 'Sessiya tugagan' }))
      .mockResolvedValueOnce(javob(200, { results: [] }))

    expect(await api('/ustalar/')).toEqual({ results: [] })
    expect(chiqish).toHaveBeenCalledOnce()
    expect(tokenlar.access).toBeNull()
    expect(fetchMock.mock.calls[2][1].headers.Authorization).toBeUndefined()
    window.removeEventListener('usta:chiqish', chiqish)
  })

  it('bir vaqtdagi bir nechta 401 uchun token faqat bir marta yangilanadi', async () => {
    tokenlar.saqla({ access: 'eskirgan' })
    fetchMock.mockImplementation((url, sozlama) => {
      if (String(url).endsWith('/auth/refresh/')) return Promise.resolve(javob(200, { access: 'yangi' }))
      return Promise.resolve(sozlama.headers.Authorization === 'Bearer yangi' ? javob(200, {}) : javob(401))
    })
    await Promise.all([api('/auth/me/'), api('/arizalar/'), api('/sevimlilar/')])
    const yangilashlar = fetchMock.mock.calls.filter(([url]) => String(url).endsWith('/auth/refresh/'))
    expect(yangilashlar).toHaveLength(1)
  })

  it('backend xatosi ApiXato bo\'lib, maydon xatolari bilan keladi', async () => {
    fetchMock.mockResolvedValueOnce(javob(400, { password: ["Parol juda qisqa."] }))
    const xato = await api('/auth/register/', { method: 'POST', body: {} }).catch((e) => e)
    expect(xato).toBeInstanceOf(ApiXato)
    expect(xato.status).toBe(400)
    expect(xato.message).toBe('Parol juda qisqa.')
  })

  it("tarmoq uzilsa tushunarli xabar beriladi", async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    await expect(api('/ustalar/')).rejects.toMatchObject({ status: 0 })
  })
})

describe('xatoMatni', () => {
  it("DRF xatosini bitta matnga aylantiradi", () => {
    expect(xatoMatni({ detail: 'Topilmadi' })).toBe('Topilmadi')
    expect(xatoMatni({ telefon: ['Band.'], password: ['Qisqa.'] })).toBe('Band. Qisqa.')
    expect(xatoMatni(null)).toBe('')
  })
})
