import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { tokenlar } from '../api/client'
import ParolOzgartirish from './ParolOzgartirish'

const javob = (status, data) => new Response(JSON.stringify(data), {
  status, headers: { 'Content-Type': 'application/json' },
})

async function toldir(foydalanuvchi, { eski = 'Eski-Parol-1', yangi = 'Yangi-Parol-22', takror = yangi } = {}) {
  await foydalanuvchi.type(screen.getByLabelText('Joriy parol'), eski)
  await foydalanuvchi.type(screen.getByLabelText('Yangi parol'), yangi)
  await foydalanuvchi.type(screen.getByLabelText('Yangi parolni takrorlang'), takror)
  await foydalanuvchi.click(screen.getByRole('button', { name: 'Parolni saqlash' }))
}

describe('ParolOzgartirish', () => {
  let fetchMock
  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    tokenlar.saqla({ access: 'joriy' })
  })

  it('parollar mos kelmasa serverga yuborilmaydi', async () => {
    render(<ParolOzgartirish />)
    await toldir(userEvent.setup(), { takror: 'Boshqa-Parol-3' })
    expect(screen.getByText('Parollar mos kelmadi.')).toBeTruthy()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it("muvaffaqiyatda yangi access saqlanadi va xabar chiqadi", async () => {
    fetchMock.mockResolvedValueOnce(javob(200, { detail: 'ok', tokens: { access: 'yangi', refresh: 'r' } }))
    render(<ParolOzgartirish />)
    await toldir(userEvent.setup())

    const [yol, sozlama] = fetchMock.mock.calls[0]
    expect(String(yol)).toContain('/api/v1/auth/parol-ozgartirish/')
    expect(JSON.parse(sozlama.body)).toEqual({
      eski_parol: 'Eski-Parol-1', password: 'Yangi-Parol-22', password2: 'Yangi-Parol-22',
    })
    expect(await screen.findByRole('status')).toBeTruthy()
    expect(tokenlar.access).toBe('yangi')
    expect(localStorage.getItem('usta.refresh')).toBeNull()
  })

  it("server xatosi tegishli maydon ostida ko'rsatiladi", async () => {
    fetchMock.mockResolvedValueOnce(javob(400, { eski_parol: ["Joriy parol noto'g'ri."] }))
    render(<ParolOzgartirish />)
    await toldir(userEvent.setup())
    expect(await screen.findByText("Joriy parol noto'g'ri.")).toBeTruthy()
  })
})
