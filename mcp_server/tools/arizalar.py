"""Shaxsiy tool'lar: USTA_TELEFON va USTA_PAROL bilan kirgan foydalanuvchi nomidan arizalar.

Har bir amal REST API orqali bajariladi, shuning uchun backend'dagi ruxsatlar (faqat o'z arizalari,
faqat ariza ustasi narx taklif qiladi va h.k.), status o'tishlari, validatsiya va cheklovlar o'z-o'zidan ishlaydi.
"""
from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from .. import xavfsizlik
from ..client import APIXatosi, UstaAPI

OQISH = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)
YOZISH = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)
BUZUVCHI = ToolAnnotations(read_only_hint=False, destructive_hint=True, idempotent_hint=False, open_world_hint=True)

Status = Literal['yangi', 'narx_taklif', 'qabul', 'bajarildi', 'bekor']


def royxatga_ol(mcp: MCPServer, api: UstaAPI) -> None:
    async def amal(ariza_id: int, nomi: str, body: dict | None = None) -> dict:
        try:
            data = await api.sorov('POST', f'/arizalar/{int(ariza_id)}/{nomi}/', json=body or {})
        except APIXatosi as e:
            return e.dict()
        return {'ariza': xavfsizlik.ariza(data, batafsil=True)}

    async def kategoriya_id(qiymat: str) -> int | None:
        qiymat = qiymat.strip().lower()
        royxat = await api.ommaviy('/kategoriyalar/')
        for shart in (
            lambda k: k['slug'].lower() == qiymat or k['nomi'].lower() == qiymat,
            lambda k: qiymat in k['slug'].lower() or qiymat in k['nomi'].lower(),
        ):
            topildi = [k for k in royxat if shart(k)]
            if topildi:
                return topildi[0]['id']
        return None

    @mcp.tool(annotations=OQISH)
    async def mening_arizalarim(
        status: Status | None = None,
        rol: Literal['mijoz', 'usta'] | None = None,
        sahifa: int = 1,
    ) -> dict:
        """Foydalanuvchining arizalari (yangilari birinchi), sahifasiga 20 tadan.

        "Arizalarim qanday?", "usta javob berdimi?" kabi savollarda chaqir.

        Args:
            status: Faqat shu holatdagilar: yangi, narx_taklif (usta narx aytdi, javob kutilmoqda),
                qabul (narx kelishildi), bajarildi, bekor.
            rol: "mijoz" - men yuborgan arizalar, "usta" - menga kelgan arizalar. Berilmasa ikkalasi.
            sahifa: Sahifa raqami (1 dan).
        """
        try:
            data = await api.sorov('GET', '/arizalar/', params={'status': status, 'rol': rol, 'page': sahifa})
        except APIXatosi as e:
            return e.dict()
        return {
            'jami': data.get('count'),
            'keyingi_sahifa_bor': bool(data.get('next')),
            'arizalar': [xavfsizlik.ariza(a) for a in data.get('results', [])],
        }

    @mcp.tool(annotations=OQISH)
    async def ariza_holati(ariza_id: int) -> dict:
        """Bitta ariza haqida batafsil: holati, usta taklif qilgan narx, kelishilgan narx va to'liq tarixi.

        Narxga rozilik berishdan oldin taklif qilingan narxni aynan shu tool bilan tekshir.
        """
        try:
            data = await api.sorov('GET', f'/arizalar/{int(ariza_id)}/')
        except APIXatosi as e:
            return e.dict()
        return {'ariza': xavfsizlik.ariza(data, batafsil=True)}

    @mcp.tool(annotations=YOZISH)
    async def ariza_yaratish(usta_id: int, kategoriya: str, tavsif: str, manzil: str) -> dict:
        """Ustaga yangi ariza (buyurtma) yuboradi. Usta uni ko'rib narx taklif qiladi.

        Faqat foydalanuvchi aniq so'raganda chaqir. Yuborishdan oldin usta, ish tavsifi va manzilni
        foydalanuvchiga ko'rsatib tasdiqlat. Rasm biriktirib bo'lmaydi: rasm kerak bo'lsa, foydalanuvchiga
        saytdan qo'shishni ayt.

        Args:
            usta_id: ustalarni_qidir yoki usta_haqida natijasidagi id.
            kategoriya: Xizmat turi slug'i yoki nomi; usta shu xizmatni ko'rsatishi kerak.
            tavsif: Muammo nima, qachon kerak, qo'shimcha talablar - foydalanuvchi so'zlari bilan.
            manzil: Ish bajariladigan manzil (tuman, ko'cha).
        """
        try:
            kat_id = await kategoriya_id(kategoriya)
            if kat_id is None:
                return {'xato': f"'{kategoriya}' kategoriyasi topilmadi. kategoriyalar_royxati ni chaqirib ko'r."}
            data = await api.sorov('POST', '/arizalar/', json={
                'usta': int(usta_id), 'kategoriya': kat_id, 'tavsif': tavsif.strip(), 'manzil': manzil.strip(),
            })
        except APIXatosi as e:
            return e.dict()
        return {'ariza': xavfsizlik.ariza(data, batafsil=True)}

    @mcp.tool(annotations=YOZISH)
    async def narxga_rozilik(ariza_id: int, kutilgan_narx: int) -> dict:
        """Usta taklif qilgan narxga rozilik beradi: narx kelishiladi, ariza "qabul" holatiga o'tadi
        va shundan keyin usta telefon raqami ochiladi.

        Bu pul bilan bog'liq majburiyat. Chaqirishdan OLDIN ariza_holati bilan narxni ko'rsat va
        foydalanuvchidan aniq "ha" ol. O'zing qaror qilma.

        Args:
            ariza_id: Ariza id si.
            kutilgan_narx: Foydalanuvchi rozi bo'lgan narx, so'mda. Usta shu orada narxni o'zgartirgan bo'lsa,
                server rad etadi (kod: narx_ozgargan) - unda yangi narxni foydalanuvchiga qayta ko'rsat.
        """
        return await amal(ariza_id, 'narx-rozi', {'narx': int(kutilgan_narx)})

    @mcp.tool(annotations=BUZUVCHI)
    async def narxni_rad_etish(ariza_id: int, sabab: str = '') -> dict:
        """Usta taklif qilgan narxni rad etadi: ariza "yangi" holatiga qaytadi, usta boshqa narx aytishi mumkin.

        Faqat foydalanuvchi so'raganda chaqir. sabab ixtiyoriy, masalan "byudjetim 300 ming".
        """
        return await amal(ariza_id, 'narx-rad', {'sabab': sabab.strip()})

    @mcp.tool(annotations=BUZUVCHI)
    async def arizani_bekor_qilish(ariza_id: int) -> dict:
        """Tugamagan arizani bekor qiladi. Bu amalni qaytarib bo'lmaydi.

        Chaqirishdan oldin foydalanuvchidan aniq tasdiq ol.
        """
        return await amal(ariza_id, 'bekor')

    @mcp.tool(annotations=YOZISH)
    async def narx_taklif_qilish(ariza_id: int, narx: int, izoh: str = '') -> dict:
        """(Usta uchun) Menga kelgan arizaga narx taklif qiladi. Mijoz javob bermaguncha narxni o'zgartirish ham shu.

        Faqat foydalanuvchi o'zi usta bo'lsa va narxni o'zi aytgan bo'lsa chaqir.

        Args:
            narx: So'mda, butun son.
            izoh: Ixtiyoriy, masalan "material narxi ichida, 2 kunda bitadi".
        """
        return await amal(ariza_id, 'narx-taklif', {'narx': int(narx), 'izoh': izoh.strip()})

    @mcp.tool(annotations=YOZISH)
    async def bajarildi_deb_belgilash(ariza_id: int) -> dict:
        """(Usta uchun) Narxi kelishilgan ishni bajarildi deb belgilaydi. Faqat foydalanuvchi so'raganda chaqir."""
        return await amal(ariza_id, 'bajarildi')
