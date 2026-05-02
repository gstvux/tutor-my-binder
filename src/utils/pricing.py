import requests
from bs4 import BeautifulSoup
import re
import json
import asyncio
import random
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class PriceResult:
    """Resultado de uma busca de preço na LigaMagic."""
    price: Optional[float]
    ligamagic_id: Optional[int]
    source: str  # "json" ou "scrape"


# Pool de User-Agents reais para rotação (Scientific Anti-Bot Path)
_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


class LigaMagicPricing:
    def __init__(self):
        self.session = requests.Session()

    def _get_headers(self) -> dict:
        """Header Mimicry: simula navegador real com UA rotativo."""
        return {
            "User-Agent": random.choice(_USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Referer": "https://www.ligamagic.com.br/",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }

    def _extract_inline_json(self, html: str, edition_code: str, is_foil: bool) -> PriceResult:
        """
        Path A — Extrai preços do JSON inline `cards_editions` embutido no HTML.
        
        Estrutura esperada:
          var cards_editions = [{..., "idcard": 76716, "code": "dft", 
            "price": {"0": {"p": "118.00"}, "2": {"p": "117.89"}} }, ...];
          var param = {"card": {"id": "76716"}};
        """
        ligamagic_id = None
        
        # Extrair var param para pegar o idcard global
        param_match = re.search(r'var\s+param\s*=\s*(\{.*?\});', html, re.DOTALL)
        if param_match:
            try:
                param_data = json.loads(param_match.group(1))
                ligamagic_id = int(param_data.get("card", {}).get("id", 0)) or None
            except (json.JSONDecodeError, ValueError, TypeError):
                pass

        # Extrair var cards_editions
        editions_match = re.search(r'var\s+cards_editions\s*=\s*(\[.*?\]);', html, re.DOTALL)
        if not editions_match:
            return PriceResult(price=None, ligamagic_id=ligamagic_id, source="json")

        try:
            editions = json.loads(editions_match.group(1))
        except json.JSONDecodeError:
            return PriceResult(price=None, ligamagic_id=ligamagic_id, source="json")

        if not editions:
            return PriceResult(price=None, ligamagic_id=ligamagic_id, source="json")

        # Chave de preço: "0" = Normal, "2" = Foil
        price_key = "2" if is_foil else "0"

        # Tentar match exato pela sigla da edição (case-insensitive)
        target_edition = None
        for ed in editions:
            if ed.get("code", "").lower() == edition_code.lower():
                target_edition = ed
                break

        # Se não achou a edição exata, pegar a edição padrão (primeira com preço)
        if target_edition is None:
            for ed in editions:
                if price_key in ed.get("price", {}):
                    target_edition = ed
                    break

        # Última tentativa: qualquer edição com qualquer preço
        if target_edition is None and editions:
            target_edition = editions[0]

        if target_edition is None:
            return PriceResult(price=None, ligamagic_id=ligamagic_id, source="json")

        # Extrair idcard da edição se não temos ainda
        if ligamagic_id is None:
            ligamagic_id = target_edition.get("idcard")

        # Extrair preço
        price_data = target_edition.get("price", {})
        
        if price_key in price_data:
            try:
                price = float(price_data[price_key]["p"])
                return PriceResult(price=price, ligamagic_id=ligamagic_id, source="json")
            except (ValueError, KeyError, TypeError):
                pass
        
        # Fallback: se pediu Foil mas não tem, tentar Normal e vice-versa
        fallback_key = "0" if is_foil else "2"
        if fallback_key in price_data:
            try:
                price = float(price_data[fallback_key]["p"])
                return PriceResult(price=price, ligamagic_id=ligamagic_id, source="json")
            except (ValueError, KeyError, TypeError):
                pass

        return PriceResult(price=None, ligamagic_id=ligamagic_id, source="json")

    def _extract_html_fallback(self, html: str, is_foil: bool) -> PriceResult:
        """
        Path B — Fallback: tenta extrair preço e ID diretamente do HTML bruto.
        Usado quando o JSON inline não está presente (página diferente, edge case).
        """
        ligamagic_id = None
        
        # Tentar extrair idcard de links lig.ae/c1/<id>
        id_match = re.search(r'lig\.ae/c1/(\d+)', html)
        if id_match:
            ligamagic_id = int(id_match.group(1))

        # Tentar extrair de onclick: mpcard.priceAlertInit(1, 76716, ...)
        if ligamagic_id is None:
            onclick_match = re.search(r'priceAlertInit\(\d+,\s*(\d+)', html)
            if onclick_match:
                ligamagic_id = int(onclick_match.group(1))

        # Tentar extrair preço via regex no texto bruto
        soup = BeautifulSoup(html, 'html.parser')
        all_text = soup.get_text()

        type_label = "Foil" if is_foil else "Normal"
        pattern = rf"{type_label}.*?R\$\s*([\d.,]+)"
        match = re.search(pattern, all_text, re.IGNORECASE | re.DOTALL)
        if match:
            try:
                price_str = match.group(1).replace('.', '').replace(',', '.')
                price = float(price_str)
                return PriceResult(price=price, ligamagic_id=ligamagic_id, source="scrape")
            except ValueError:
                pass

        return PriceResult(price=None, ligamagic_id=ligamagic_id, source="scrape")

    def _fetch_price_sync(self, card_name: str, edition_code: str, is_foil: bool = False) -> PriceResult:
        """Busca síncrona de preço com Dual-Path (JSON inline + HTML fallback)."""
        import subprocess
        try:
            formatted_name = card_name.replace(" ", "+")
            url = f"https://www.ligamagic.com.br/?view=cards/card&card={formatted_name}"
            if edition_code:
                url += f"&ed={edition_code}"

            ua = random.choice(_USER_AGENTS)
            result = subprocess.run(
                ["curl", "-sL", "--max-time", "20",
                 "-H", f"User-Agent: {ua}",
                 "-H", "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                 "-H", "Accept-Language: pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
                 "-H", "Referer: https://www.ligamagic.com.br/",
                 "-H", "DNT: 1",
                 url],
                capture_output=True, text=True, timeout=25
            )
            
            if result.returncode != 0 or not result.stdout:
                return PriceResult(price=None, ligamagic_id=None, source="error:curl")

            html = result.stdout

            # Path A: Inline JSON extraction (rota primária)
            json_result = self._extract_inline_json(html, edition_code, is_foil)
            if json_result.price is not None:
                return json_result

            # Path B: HTML scraping fallback
            fallback = self._extract_html_fallback(html, is_foil)
            # Preservar ligamagic_id do Path A se o fallback não encontrou
            if fallback.ligamagic_id is None and json_result.ligamagic_id is not None:
                fallback.ligamagic_id = json_result.ligamagic_id
            return fallback

        except Exception as e:
            return PriceResult(price=None, ligamagic_id=None, source=f"error:{e}")

    async def get_price_data(self, card_name: str, edition_code: str, is_foil: bool = False) -> PriceResult:
        """
        Busca assíncrona de preço com Behavioral Jitter.
        Retorna PriceResult com preço, ligamagic_id e source.
        """
        # Behavioral Jitter: 2-5s de espera aleatória antes da requisição
        jitter = random.uniform(2.0, 5.0)
        await asyncio.sleep(jitter)
        return await asyncio.to_thread(self._fetch_price_sync, card_name, edition_code, is_foil)

    async def get_lowest_price(self, card_name: str, is_foil: bool = False) -> Optional[float]:
        """Compatibilidade retroativa: retorna apenas o preço."""
        result = await self.get_price_data(card_name, "", is_foil)
        return result.price

    def calculate_discounted_price(self, price: float, discount_percent: float) -> float:
        """Aplica PRICE_DISCOUNT sobre o menor valor MKP."""
        return round(price * (1 - discount_percent), 2)
