# Usta MCP server

Usta platformasini [MCP (Model Context Protocol)](https://modelcontextprotocol.io) orqali AI ilovalarga ulaydi:
Claude Desktop, Claude Code, Cursor va boshqalar ustalarni qidira oladi, foydalanuvchi nomidan ariza yuboradi
va arizalar holatini kuzatadi.

```
Claude Desktop ──stdio──> mcp_server ──HTTPS + JWT──> Usta API (/api/v1/) ──> baza
```

Server bazaga to'g'ridan-to'g'ri kirmaydi, hamma narsa REST API orqali ishlaydi. Shuning uchun:
- lokal `runserver` bilan ham, Render'dagi production bilan ham bir xil ishlaydi (faqat `USTA_API_URL` o'zgaradi);
- ruxsatlar, status o'tishlari, validatsiya va so'rov cheklovlari backend'da, ularni chetlab o'tib bo'lmaydi;
- qidiruv mantig'i Telegram bot bilan bitta: `apps/yordamchi/asboblar.py` (`/api/v1/yordamchi/...` orqali).

## O'rnatish

Loyiha papkasida, virtual muhit yoqilgan holda:

```powershell
pip install -r requirements/mcp.txt
```

Python 3.12+ va MCP Python SDK 2.x (`MCPServer`) kerak.

## Sozlamalar (muhit o'zgaruvchilari)

| O'zgaruvchi | Majburiy | Tavsif |
|---|---|---|
| `USTA_API_URL` | yo'q | API manzili, sukut bo'yicha `http://127.0.0.1:8000`. Production: `https://<sizning-domen>` |
| `USTA_TELEFON` | yo'q | Kimning nomidan ishlash: platformadagi telefon raqam |
| `USTA_PAROL` | yo'q | O'sha akkaunt paroli |
| `USTA_TIMEOUT` | yo'q | So'rov kutish vaqti, soniya (sukut 20) |

Telefon va parol berilmasa, faqat ommaviy (o'qish) tool'lar yoqiladi.

Bu o'zgaruvchilarni loyiha `.env` fayliga emas, MCP mijoz sozlamasiga (`env` bo'limi) yozing. Parol faqat
kompyuteringizdagi config faylida turadi. Server tokenni faqat xotirada saqlaydi va hech qayerga yozmaydi.
Login backend'da cheklangan (daqiqasiga 5, bitta raqamga soatiga 10 urinish), shuning uchun server bir marta
kiradi va keyin tokenni yangilab turadi.

## Claude Desktop'ga ulash (Windows)

`%APPDATA%\Claude\claude_desktop_config.json` fayliga qo'shing (Claude Desktop: Settings → Developer → Edit Config):

```json
{
  "mcpServers": {
    "usta": {
      "command": "D:\\KURS_ISHI_LOYHASI\\usta\\.venv\\Scripts\\python.exe",
      "args": ["-m", "mcp_server"],
      "env": {
        "PYTHONPATH": "D:\\KURS_ISHI_LOYHASI\\usta",
        "USTA_API_URL": "http://127.0.0.1:8000",
        "USTA_TELEFON": "+998901234567",
        "USTA_PAROL": "parolingiz"
      }
    }
  }
}
```

- `command`: aynan shu loyihaning venv'idagi `python.exe` ga to'liq yo'l.
- `PYTHONPATH`: `mcp_server` paketi topilishi uchun loyiha papkasi.
- Lokal API bilan ishlasangiz, `python manage.py runserver` ishlab turgan bo'lishi kerak.

Claude Desktop'ni to'liq yopib, qayta oching. Chatda "Toshkentda santexnik kerak" deb yozib tekshiring.

Claude Code uchun:

```powershell
claude mcp add usta --env USTA_API_URL=http://127.0.0.1:8000 -- D:\KURS_ISHI_LOYHASI\usta\.venv\Scripts\python.exe -m mcp_server
```

## MCP Inspector bilan tekshirish

Node.js (LTS) kerak. Loyiha papkasida:

```powershell
npx @modelcontextprotocol/inspector .venv\Scripts\python.exe -m mcp_server
```

Brauzerda Inspector ochiladi: Tools bo'limida tool'larni ko'rib, qo'lda chaqirish mumkin.

## Tool'lar

**Ommaviy (kirishsiz, faqat o'qish)**

| Tool | Nima qiladi |
|---|---|
| `kategoriyalar_royxati` | Xizmat turlari: id, nomi, slug |
| `shaharlar_royxati` | Shaharlar |
| `ustalarni_qidir(kategoriya, shahar?, narx_max?, saralash?)` | Eng mos 5 ta tasdiqlangan usta |
| `usta_haqida(usta_id)` | Xizmatlar va narxlar, tavsif, oxirgi sharhlar |

**Shaxsiy (`USTA_TELEFON` + `USTA_PAROL` bilan)**

| Tool | Kim | Nima qiladi |
|---|---|---|
| `mening_arizalarim(status?, rol?, sahifa?)` | hamma | Arizalar ro'yxati |
| `ariza_holati(ariza_id)` | hamma | Batafsil holat va tarix |
| `ariza_yaratish(usta_id, kategoriya, tavsif, manzil)` | mijoz | Yangi ariza (rasmsiz) |
| `narxga_rozilik(ariza_id, kutilgan_narx)` | mijoz | Narxni qabul qilish; usta narxni o'zgartirgan bo'lsa rad etiladi |
| `narxni_rad_etish(ariza_id, sabab?)` | mijoz | Ariza "yangi" holatiga qaytadi |
| `arizani_bekor_qilish(ariza_id)` | mijoz, usta | Bekor qilish (qaytarib bo'lmaydi) |
| `narx_taklif_qilish(ariza_id, narx, izoh?)` | usta | Narx taklif qilish yoki o'zgartirish |
| `bajarildi_deb_belgilash(ariza_id)` | usta | Ishni yakunlash |

**Resurslar:** `usta://kategoriyalar`, `usta://shaharlar`.
**Prompt:** `usta_tanlash(muammo, shahar?)` muammoga mos kategoriyani topadi va 2-3 ustani taqqoslaydi.

Har bir tool xatoda yiqilmaydi, `{"xato": "...", "kod": "..."}` qaytaradi.

## Xavfsizlik

- **Telefon raqamlar** (usta ham, mijoz ham) ariza `qabul` yoki `bajarildi` holatiga yetmaguncha hech qaysi
  natijada chiqmaydi. API qaytarsa ham, `xavfsizlik.py` ularni olib tashlaydi.
- Begona arizalarni ko'rish va o'zgartirish mumkin emas (API `404` qaytaradi, testlar bilan tekshirilgan).
- Pul va qaytarib bo'lmaydigan amallar (`narxga_rozilik`, `arizani_bekor_qilish`, `narxni_rad_etish`)
  MCP annotation'lari bilan belgilangan va tavsifida modelga avval foydalanuvchidan tasdiq olish buyurilgan.
- Token va parol log'ga yoki tool natijasiga chiqmaydi. Loglar faqat stderr'ga yoziladi
  (stdout MCP protokoli kanali).

## Testlar

```powershell
pytest mcp_server
```

- `test_client.py`: login bir marta, parallel so'rovlar, refresh rotatsiyasi, qayta login, xato matnlari.
- `test_xavfsizlik.py`: telefon qoidasi har bir status uchun.
- `test_integratsiya.py`: MCP mijoz → server → haqiqiy Django API (test bazasi). Ariza yaratish,
  narx kelishish, begona arizaga kirib bo'lmasligi, mijoz narx taklif qila olmasligi.
- `test_stdio.py`: `python -m mcp_server` stdio orqali ishga tushadi.

## Tuzilma

```
mcp_server/
├── __main__.py      # python -m mcp_server
├── server.py        # MCPServer, ko'rsatmalar, tool'larni ro'yxatdan o'tkazish
├── client.py        # httpx: JWT login/refresh, xatolar
├── sozlamalar.py    # muhit o'zgaruvchilari
├── xavfsizlik.py    # telefonni yashirish, javobni ixchamlash
├── tools/
│   ├── ommaviy.py   # qidiruv, resurslar, prompt
│   └── arizalar.py  # shaxsiy amallar
└── tests/
```
