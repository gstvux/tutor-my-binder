import cloudscraper
from bs4 import BeautifulSoup
import re
import asyncio
from typing import Optional

class LigaMagicPricing:
    def __init__(self):
        # User agent mobile (iPhone) para tentar pegar versão renderizada
        self.headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Mobile/15E148 Safari/604.1",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        self.scraper = cloudscraper.create_scraper()

    def _fetch_price_sync(self, card_name: str, is_foil: bool = False) -> Optional[float]:
        try:
            formatted_name = card_name.replace(" ", "+")
            url = f"https://www.ligamagic.com.br/?view=cards/card&card={formatted_name}"
            
            response = self.scraper.get(url, headers=self.headers, timeout=15)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Busca todos os textos que contenham "R$"
            # Se o marketplace mobile for diferente, procuramos por padrões de preço
            price_containers = soup.find_all("div", class_=re.compile("container-price|precos-main|price"))
            
            # Fallback: Se não achar pelo seletor, procura no texto bruto por "Menor:" ou similar
            type_label = "Foil" if is_foil else "Normal"
            
            # Procura pela estrutura sugerida pelo usuário
            target_price = None
            
            # Procura por todos os blocos que pareçam o marketplace
            # No mobile a estrutura pode ser diferente, então vamos ser amplos
            all_text = soup.get_text()
            if "Marketplace" in all_text:
                # Tenta encontrar o bloco de preço via BeautifulSoup primeiro
                containers = soup.find_all("div", class_="container-price-mkp")
                if not containers:
                    # Se não achar o container padrão, tenta buscar via Regex no HTML
                    # Padrão: Normal.*?R\$\s*([\d,.]+)
                    pattern = rf"{type_label}.*?R\$\s*([\d,]+)"
                    match = re.search(pattern, response.text, re.IGNORECASE | re.DOTALL)
                    if match:
                        price_str = match.group(1).replace('.', '').replace(',', '.')
                        return float(price_str)
                
                for container in containers:
                    indicator = container.find("div", class_=lambda x: x and ("extras_n" if not is_foil else "extras_f") in x)
                    if indicator:
                        price_el = container.find("div", class_="price")
                        if price_el:
                            price_text = price_el.get_text()
                            clean_price = re.sub(r'[^\d,]', '', price_text).replace(',', '.')
                            target_price = float(clean_price)
                            break
            
            return target_price

        except Exception:
            return None

    async def get_lowest_price(self, card_name: str, is_foil: bool = False) -> Optional[float]:
        return await asyncio.to_thread(self._fetch_price_sync, card_name, is_foil)

    def calculate_discounted_price(self, price: float, discount_percent: float) -> float:
        return round(price * (1 - discount_percent), 2)
