"""`python -m mcp_server` haqiqatan stdio orqali ishga tushadi (Claude Desktop shunday ulaydi)."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

LOYIHA = Path(__file__).resolve().parents[2]


def test_stdio_orqali_tool_lar_va_chaqiruv():
    muhit = {**os.environ, 'USTA_API_URL': 'http://127.0.0.1:9', 'USTA_TELEFON': '', 'USTA_PAROL': ''}
    parametr = StdioServerParameters(command=sys.executable, args=['-m', 'mcp_server'], cwd=str(LOYIHA), env=muhit)

    async def ishga_tushir():
        async with Client(parametr) as mijoz:
            nomlar = {t.name for t in (await mijoz.list_tools()).tools}
            javob = await mijoz.call_tool('kategoriyalar_royxati', {})
            return nomlar, json.loads(javob.content[0].text)

    nomlar, javob = asyncio.run(ishga_tushir())
    assert nomlar == {'kategoriyalar_royxati', 'shaharlar_royxati', 'ustalarni_qidir', 'usta_haqida'}
    assert 'xato' in javob  # server o'chiq: yiqilmaydi, tushunarli xato qaytaradi
