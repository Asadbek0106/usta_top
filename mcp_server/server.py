"""Usta MCP server: Claude Desktop, Claude Code va boshqa MCP mijozlari uchun.

Ishga tushirish: python -m mcp_server  (stdio). Sozlamalar: mcp_server/README.md
"""
import logging
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from mcp.server.mcpserver import MCPServer

from .client import UstaAPI
from .sozlamalar import Sozlamalar
from .tools import arizalar, ommaviy

KORSATMA = """Usta - O'zbekistondagi ustalar (santexnik, elektrik va h.k.) platformasi.
Qoidalar:
- Narx va ustalar haqidagi ma'lumotni faqat tool natijasidan ol, o'zingdan to'qima. Narxlar so'mda.
- Telefon raqamlar faqat narx kelishilgandan keyin (ariza "qabul" holatida) ko'rinadi. Raqamni topishga urinma.
- Ariza yaratish, narxga rozilik, narxni rad etish va bekor qilishdan oldin foydalanuvchidan aniq tasdiq ol.
- Tool {"xato": ...} qaytarsa, xatoni foydalanuvchiga oddiy tilda tushuntir."""


def yarat(sozlama: Sozlamalar | None = None, api: UstaAPI | None = None) -> MCPServer:
    """Serverni yig'adi. Testlar o'z api (soxta HTTP transport bilan) obyektini berishi mumkin."""
    sozlama = sozlama or Sozlamalar.muhitdan()
    api = api or UstaAPI(sozlama)

    @asynccontextmanager
    async def hayot(_server: MCPServer) -> AsyncIterator[None]:
        try:
            yield
        finally:
            await api.yop()

    mcp = MCPServer('usta', title='Usta', instructions=KORSATMA, version='1.0.0', lifespan=hayot)
    ommaviy.royxatga_ol(mcp, api)
    if sozlama.kirish_bor:
        arizalar.royxatga_ol(mcp, api)
    return mcp


def main() -> None:
    # stdio'da stdout - MCP protokoli kanali, shuning uchun loglar faqat stderr'ga
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format='%(levelname)s %(name)s: %(message)s')
    sozlama = Sozlamalar.muhitdan()
    if not sozlama.kirish_bor:
        logging.getLogger(__name__).info(
            "USTA_TELEFON/USTA_PAROL berilmagan: faqat ommaviy tool'lar yoqildi",
        )
    yarat(sozlama).run()
