import requests
from bs4 import BeautifulSoup
import sys

url = "https://www.ligamagic.com.br/?view=cards/card&card=Riverpyre+Verge"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}

print(f"Testando URL: {url}")
try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status: {response.status_code}")
    
    if "container-price-mkp" in response.text:
        print("✅ Seletor 'container-price-mkp' encontrado no HTML!")
        soup = BeautifulSoup(response.text, 'html.parser')
        prices = soup.find_all("div", class_="container-price-mkp")
        print(f"Encontrados {len(prices)} blocos de preço.")
    else:
        print("❌ Seletor não encontrado. Possível bloqueio ou mudança de estrutura.")
        # Salva o HTML para inspeção
        with open("debug_liga.html", "w") as f:
            f.write(response.text)
        print("HTML salvo em debug_liga.html para inspeção.")

except Exception as e:
    print(f"Erro: {e}")
