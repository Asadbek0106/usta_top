# DESIGN.md — Usta dizayn tizimi

Bu hujjat `frontend/src/styles.css` dagi haqiqiy tokenlar va komponentlarni tavsiflaydi. Yangi ekran qo'shganda avval shu yerga qarang, so'ng token ishlating — rang yoki o'lchamni qo'lda yozmang.

## 1. Tamoyillar

1. **Bitta asosiy harakat.** Har ekranda bitta ustun tugma (CTA). Qolganlari ikkilamchi.
2. **Faqat haqiqiy narsa.** Uydirma raqam, soxta tugma, ishlamaydigan funksiya yo'q. Demo ma'lumot `Demo` belgisi bilan ko'rsatiladi.
3. **Holat rang bilan emas, matn va belgi bilan ham ifodalanadi.**
4. **Klaviatura va sensorli ekran teng.** Sichqonchasiz ham, sudrab-tashlamasiz ham hamma ish bajariladi.
5. **Qaytarib bo'lmaydigan amal tasdiq so'raydi** (`TasdiqTugma`).

## 2. Brend ranglari (o'zgarmagan)

| Token | Vazifa |
|---|---|
| `--indigo` | asosiy brend, havolalar, fokus halqasi |
| `--sariq` | urg'u; faqat to'q fonda fokus halqasi |
| `--kumush` | betaraf sirt va chegaralar |

Shriftlar: **Unbounded** (sarlavhalar), **Golos Text** (asosiy matn).

## 3. Semantik tokenlar

Komponentlar xom rangni emas, vazifa nomini ishlatadi: sirt (surface), matn (text), urg'u (accent), chegara (border), holat (status), oraliq (spacing), soya (shadow), harakat (motion).

- **Holat ranglari:** yangi, narx taklif qilingan, kelishilgan, bajarildi, bekor. `--holat-bajarildi` = `#17663f` (oq fonda 5.9:1).
- **Fokus:** `--fokus` indigo (11.6:1); to'q bloklarda sariq.
- **Harakat:** `prefers-reduced-motion: reduce` bo'lsa animatsiya o'chadi.

## 4. Kontrast qoidalari

- Oddiy matn ≥ 4.5:1, katta matn va interfeys elementlari ≥ 3:1.
- Footer matni `#b9c4d6` (to'q fonda).
- Yangi rang qo'shsangiz kontrastni o'lchang, ko'z bilan baholamang.

## 5. Tipografiya va oraliq

- Uzun matnda `text-wrap: pretty`.
- Satr uzunligi ~80 belgidan oshmasin.
- Oraliqlar tokenlardan; tasodifiy `px` yozmang.

## 6. Komponentlar

| Komponent | Fayl | Qachon ishlatiladi |
|---|---|---|
| `Belgi` | `components/Belgi.jsx` | Yagona SVG ikonlar. `nomi`, `olcham`, `toldir` props. Emoji ishlatilmaydi. |
| `Varaq` | `components/Varaq.jsx` | `<dialog>` asosida: ≤640 px da pastki varaq (bottom sheet), kattaroqda o'ng panel. `Esc` yopadi, fokus ochgan elementga qaytadi, `data-autofocus` birinchi maydonni tanlaydi. |
| `TasdiqTugma` | `components/ArizaQismlari.jsx` | Ikki bosqichli tasdiq (o'chirish, "Bajarildi"). |
| `NarxTaklifi` / `NarxFormasi` | `ArizaQismlari.jsx` | Narx kelishuvi. |
| `Tarix`, `JavobFormasi`, `SharhFormasi` | `ArizaQismlari.jsx` | Ariza kartasi qismlari. |
| Kanban | `pages/kabinet/KabinetArizalar.jsx` | Faqat OTISHLAR (ruxsat etilgan o'tishlar) bo'yicha. HTML5 DnD **va** har kartada tugma muqobili. Server rad etsa karta joyiga qaytadi. |
| `Statistika` | `components/Statistika.jsx` | Davr tanlagich (3/6/12 oy), birliklar, skelet, `Demo` belgisi. |

## 7. URL — holat manbai

Ulashish va "orqaga" ishlashi uchun holat URL da: `?ariza=ID&qadam=narx&bekor=1&davr=12`, katalog filtrlari (`?reyting_min=4.5`).

## 8. Moslashuvchanlik va qulaylik

- Tekshiriladigan kenglik: 390 / 768 / 1440 px.
- Bosiladigan joy ≥ 44 px. Istisnolar: `.kkarta__och` (`::after` bilan butun kartaga cho'zilgan) va bosh sahifa qidiruv maydonlari (32 px) — qayd etilgan cheklov.
- Har interaktiv elementda ko'rinadigan fokus.

## 9. Qilmaslik kerak

- Karta ichida karta; yon chiziqli ("side-stripe") bezak.
- Uydirma statistika yoki soxta tugma.
- Komissiya, balans, to'lov tugmalari (hozircha qurilmagan).
- Ranglarni komponentda qo'lda yozish.
