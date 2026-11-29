// Admin tasdiqlagan usta belgisi. Katalogda faqat tasdiqlangan ustalar chiqadi.
export default function TekshirilganBelgi({ matnli = false }) {
  return (
    <span className={`tekshirilgan${matnli ? ' tekshirilgan--matnli' : ''}`} title="Profil tekshirilgan">
      <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">
        <path d="M8 1l1.9 1.4 2.3-.1.7 2.2 1.9 1.4-.7 2.2.7 2.2-1.9 1.4-.7 2.2-2.3-.1L8 15l-1.9-1.4-2.3.1-.7-2.2L1.2 10.1 1.9 8l-.7-2.2 1.9-1.4.7-2.2 2.3.1z" fill="currentColor" />
        <path d="M5.2 8.2l1.9 1.9 3.8-3.9" fill="none" stroke="#fff" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      {matnli ? <span>Tekshirilgan</span> : <span className="sr-only">Tekshirilgan</span>}
    </span>
  )
}
