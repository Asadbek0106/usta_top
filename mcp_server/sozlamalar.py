"""MCP server sozlamalari: hammasi muhit o'zgaruvchilaridan (Claude Desktop config'dagi "env" bo'limi)."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Sozlamalar:
    api_url: str = 'http://127.0.0.1:8000'
    telefon: str = ''
    parol: str = ''
    timeout: float = 20.0

    @property
    def kirish_bor(self) -> bool:
        """Telefon va parol berilgan bo'lsa, shaxsiy (arizalar) tool'lari yoqiladi."""
        return bool(self.telefon and self.parol)

    @classmethod
    def muhitdan(cls) -> 'Sozlamalar':
        return cls(
            api_url=os.environ.get('USTA_API_URL', cls.api_url).rstrip('/'),
            telefon=os.environ.get('USTA_TELEFON', '').strip(),
            parol=os.environ.get('USTA_PAROL', ''),
            timeout=float(os.environ.get('USTA_TIMEOUT', cls.timeout)),
        )
