# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Mijoz** — uyida ta'mir ishi chiqqan odam (kran oqyapti, rozetka ishlamayapti, kafel kerak). Ko'pincha telefondan, shoshilib qidiradi. Vazifasi: ishonchli usta topish, narxni oldindan bilish va ishni topshirish.
- **Usta** — santexnik, elektrik, kafelchi, konditsioner ustasi, mebelchi. Ko'pincha ish ustida, telefondan. Vazifasi: yangi arizani tez ko'rib narx aytish, kelishilgan ishlarni bajarish, obro' (reyting, portfolio) to'plash.
- **Admin** — platforma egasi. Ustalarni tasdiqlaydi, portfolio va arizalarni nazorat qiladi (Django admin).

## Product Purpose

Mijozni tekshirilgan usta bilan bog'lash va narxni ish boshlanishidan oldin kelishib olish. Muvaffaqiyat: mijoz ariza qoldiradi, usta tez narx aytadi, narx kelishiladi, ish bajariladi va baho qo'yiladi.

## Positioning

- Har bir usta admin tomonidan tekshiriladi, profil tasdiqlangandan keyin katalogda chiqadi.
- Usta ish rasmlariga qarab narx aytadi; mijoz rozi bo'lmaguncha ish boshlanmaydi va kelishilgan narx o'zgarmaydi.
- Sharhni faqat ishi platforma orqali bajarilgan mijoz qoldiradi; portfolioda "Platforma orqali bajarilgan" belgisi faqat bajarilgan arizaga bog'langan ishda.

## Operating Context

- Ariza jarayoni: yangi → narx taklif → qabul → bajarildi (yoki bekor). Har o'tish ArizaTarixi'ga yoziladi.
- Telegram bot: telefon raqamni tasdiqlash, parolni tiklash, ariza holati o'zgarganda xabar.
- Telefon raqamlar mijoz va ustaga **faqat narx kelishilgandan keyin** ochiladi (tasdiqlangan qaror, 2026-11-30). Ungacha muloqot ariza orqali.
- Usta arizaga ichki eslatma yoza oladi; mijoz uni ko'rmaydi.

## Capabilities and Constraints

- Stack: Django + DRF API, React + Vite frontend, PostgreSQL, Render (master'dan avtomatik deploy).
- To'lov platforma orqali o'tmaydi: mijoz ustaga naqd yoki karta orqali o'zi to'laydi. "Daromad" — bajarilgan arizalarning kelishilgan narxlari yig'indisi, hisob-kitob emas.
- **Hali qurilmagan, to'qilmasin:** komissiya, usta balansi, onlayn to'lov, chat, tuman bo'yicha qidiruv (keyingi bosqich), rus tili.
- Rasmlar: ariza uchun 5 tagacha, portfolio ishiga 10 tagacha; EXIF/GPS tozalanadi.

## Brand Commitments

- Nomi: **Usta**. Til: o'zbekcha (lotin).
- Ish kiyimi indigosi va xavfsizlik jileti sarig'i; jiletdagi sariq-kumush reflektor tasma — brend belgisi.
- Shriftlar: Unbounded (sarlavha), Golos Text (matn).
- Ovoz: oddiy, aniq, va'da bermaydigan; foydalanuvchi so'zlari bilan ("ariza", "narx", "usta").

## Evidence on Hand

- Haqiqiy foydalanuvchi soni, mukofot, hamkor yoki matbuot **yo'q** — to'qilmasin.
- Reyting, sharhlar, bajarilgan ishlar soni, javob tezligi faqat API'dan olinadi.
- Demo ma'lumotlar (`demo_data`) faqat lokal sinov uchun; portfolio rasmlari kod bilan chizilgan namunalar.

## Product Principles

1. Narx — ishonchning markazi: har ekranda narx qaysi bosqichda ekani aniq ko'rinsin.
2. Faqat haqiqat: API bermagan raqam, sharh yoki belgini ko'rsatma.
3. Telefondan, bir qo'l bilan: asosiy harakat doim yetib boriladigan joyda.
4. Usta vaqti qimmat: avval javob kutayotgan ariza, keyin qolgani.
5. Yo'q imkoniyatni soxta tugma bilan yashirma.

## Accessibility & Inclusion

WCAG 2.2 AA: matn kontrasti 4.5:1 (yirik 3:1), klaviatura bilan to'liq ishlash, ko'rinadigan fokus, muhim touch nishonlar 44×44 px, `prefers-reduced-motion` hurmat qilinadi.
