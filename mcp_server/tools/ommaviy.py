"""Ommaviy tool'lar: kirishsiz, faqat o'qish. Ma'lumot backend'dagi apps/yordamchi/asboblar.py dan keladi."""
import json
from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from ..client import APIXatosi, UstaAPI

OQISH = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)


def royxatga_ol(mcp: MCPServer, api: UstaAPI) -> None:
    async def kategoriyalar() -> list[dict]:
        return [{'id': k['id'], 'nomi': k['nomi'], 'slug': k['slug']} for k in await api.ommaviy('/kategoriyalar/')]

    async def shaharlar() -> list[str]:
        return [s['nomi'] for s in await api.ommaviy('/shaharlar/')]

    @mcp.tool(annotations=OQISH)
    async def kategoriyalar_royxati() -> dict:
        """Platformadagi barcha xizmat turlari (kategoriyalar): id, nomi, slug.

        Foydalanuvchi qanday usta kerakligini aytganda uni aniq kategoriyaga moslash uchun
        yoki "qanday xizmatlar bor?" degan savolga javob berish uchun chaqir.
        """
        try:
            return {'kategoriyalar': await kategoriyalar()}
        except APIXatosi as e:
            return e.dict()

    @mcp.tool(annotations=OQISH)
    async def shaharlar_royxati() -> dict:
        """Ustalar ishlaydigan shaharlar ro'yxati. Foydalanuvchi shahrini aniqlashtirish kerak bo'lsa chaqir."""
        try:
            return {'shaharlar': await shaharlar()}
        except APIXatosi as e:
            return e.dict()

    @mcp.tool(annotations=OQISH)
    async def ustalarni_qidir(
        kategoriya: str,
        shahar: str | None = None,
        narx_max: int | None = None,
        saralash: Literal['reyting', 'arzon', 'tajriba'] = 'reyting',
    ) -> dict:
        """Tasdiqlangan ustalarni qidiradi va eng mos 5 tasini qaytaradi.

        Natijada: id, ism, shahar, reyting, sharhlar soni, shu xizmat uchun boshlang'ich narx (so'm),
        tajriba (yil) va saytdagi sahifa. Telefon raqamlar qaytarilmaydi: ular faqat ariza qoldirilib,
        narx kelishilgandan keyin ochiladi.

        Args:
            kategoriya: Kategoriya slug'i yoki nomi, masalan "santexnik". Aniq bilmasang,
                avval kategoriyalar_royxati ni chaqir.
            shahar: Shahar nomi. Foydalanuvchi aytmagan bo'lsa berma.
            narx_max: So'mdagi eng yuqori boshlang'ich narx, faqat foydalanuvchi byudjet aytgan bo'lsa.
            saralash: "reyting" (sukut), "arzon" yoki "tajriba".
        """
        try:
            return await api.ommaviy('/yordamchi/ustalarni-qidir/', {
                'kategoriya': kategoriya, 'shahar': shahar, 'narx_max': narx_max, 'saralash': saralash,
            })
        except APIXatosi as e:
            return e.dict()

    @mcp.tool(annotations=OQISH)
    async def usta_haqida(usta_id: int) -> dict:
        """Bitta usta haqida batafsil: xizmatlari va narxlari (so'm), tavsifi, oxirgi sharhlar.

        Foydalanuvchi qidiruv natijasidagi aniq usta haqida so'raganda yoki ariza qoldirishdan oldin
        ustani tekshirish uchun chaqir. usta_id ni ustalarni_qidir natijasidan ol.
        """
        try:
            return await api.ommaviy(f'/yordamchi/ustalar/{int(usta_id)}/')
        except APIXatosi as e:
            return e.dict()

    @mcp.resource('usta://kategoriyalar', name='kategoriyalar', mime_type='application/json',
                  description="Faol xizmat turlari: id, nomi, slug")
    async def kategoriyalar_resursi() -> str:
        return json.dumps(await kategoriyalar(), ensure_ascii=False)

    @mcp.resource('usta://shaharlar', name='shaharlar', mime_type='application/json',
                  description="Ustalar ishlaydigan shaharlar")
    async def shaharlar_resursi() -> str:
        return json.dumps(await shaharlar(), ensure_ascii=False)

    @mcp.prompt(title="Usta tanlash")
    def usta_tanlash(muammo: str, shahar: str = '') -> str:
        """Muammo tavsifidan kelib chiqib mos ustani topish va 2-3 tasini taqqoslash."""
        joy = f" Shahar: {shahar}." if shahar else " Shaharni bilmasang, foydalanuvchidan so'ra."
        return (
            f"Muammo: {muammo}.{joy}\n\n"
            "1. kategoriyalar_royxati orqali muammoga mos kategoriyani aniqla.\n"
            "2. ustalarni_qidir bilan ustalarni top (byudjet aytilgan bo'lsa narx_max ber).\n"
            "3. Eng yaxshi 2-3 ustani usta_haqida bilan tekshir va jadvalda taqqosla: reyting, sharhlar soni, "
            "boshlang'ich narx, tajriba, oxirgi sharhlar mazmuni.\n"
            "4. Qaysi biri nima uchun mos ekanini qisqa tushuntir. Ariza qoldirishni faqat foydalanuvchi "
            "so'rasa taklif qil."
        )
